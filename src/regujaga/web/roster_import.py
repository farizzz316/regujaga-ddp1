"""Impor data v1 dan interval dari CSV UTF-8 atau workbook XLSX berisi dua sheet."""
import csv
import io
import re
from datetime import time
from zipfile import ZipFile

from flask import send_file
from openpyxl import Workbook, load_workbook

from ..csv_io import P_COLUMNS, V_COLUMNS
from .roster_fields import availability, choice, clock, integer, items, parse_skills, timespan

TABLES = ("volunteers", "positions")
NATIVE = {
    "volunteers": ("id", "name", "skills", "availability", "max_tasks", "division", "preferences",
                   "max_minutes", "rest", "status", "reserve", "notes"),
    "positions": ("id", "name", "location", "start", "end", "skills", "division", "priority", "category", "notes"),
}
REQUIRED = {"volunteers": NATIVE["volunteers"][:5], "positions": NATIVE["positions"][:6]}
OLD = {"volunteers": V_COLUMNS, "positions": P_COLUMNS}
ROW_LIMIT = 1000
CELL_LIMIT = 2000


def lines_as_pairs(text):
    result = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        left, separator, right = line.partition("=")
        left, right = left.strip(), right.strip()
        if not separator or not left or not right or left in result:
            raise ValueError("Pemetaan harus satu pasangan unik sumber=tujuan per baris.")
        result[left] = right
    return result


def normalized_table(table, rows, aliases):
    """Batasi tabel sebelum pembentukan model dan deteksi header atau ID ganda."""
    raw = next(rows, ())
    header = [aliases.get(x.strip(), x.strip()) for x in raw]
    if set(aliases) - {x.strip() for x in raw}:
        raise ValueError(f"{table}: kolom sumber pemetaan tidak ditemukan.")
    if not header or len(header) != len(set(header)) or "" in header:
        raise ValueError(f"{table}: header kosong atau ganda.")
    legacy = set(header) == set(OLD[table])
    if not legacy and not (set(REQUIRED[table]) <= set(header) <= set(NATIVE[table])):
        raise ValueError(f"{table}: header tidak cocok. Unduh templat interval atau gunakan skema CSV v1.")
    records = {}
    for index, values in enumerate(rows, 2):
        if index > ROW_LIMIT + 1:
            raise ValueError(f"{table}: maksimum {ROW_LIMIT} baris.")
        if not any(x.strip() for x in values):
            continue
        if len(values) != len(header) or any(len(x) > CELL_LIMIT for x in values):
            raise ValueError(f"{table} baris {index}: jumlah kolom atau panjang isi tidak sesuai.")
        row = dict(zip(header, (x.strip() for x in values)))
        key = row["id"]
        if not key or key in records or not row.get("name", row.get("role", "")).strip():
            raise ValueError(f"{table} baris {index}: ID ganda atau ID/nama kosong.")
        records[key] = (index, row)
    return legacy, records


def spreadsheet_values(sheet):
    # Abaikan dimensi tersimpan yang bisa salah pada file dari aplikasi pihak ketiga.
    sheet.reset_dimensions()
    for index, row in enumerate(sheet.iter_rows(), 1):
        if index > ROW_LIMIT + 1 or len(row) > 32:
            raise ValueError(f"Sheet {sheet.title}: ukuran tabel melampaui batas.")
        values = []
        for cell in row:
            val = cell.value
            if cell.data_type in ("f", "e"):
                raise ValueError(f"{sheet.title} baris {index}: gunakan nilai biasa, tanpa rumus atau sel error.")
            if isinstance(val, time):
                if val.second or val.microsecond:
                    raise ValueError(f"{sheet.title} baris {index}: waktu harus tepat dalam menit.")
                val = val.strftime("%H:%M")
            values.append("" if val is None else str(val))
        yield values


def read_tables(files, aliases):
    workbook = files.get("workbook")
    if workbook:
        if any(files.get(t) for t in TABLES) or not workbook.filename.lower().endswith(".xlsx"):
            raise ValueError("Pilih satu XLSX atau sepasang CSV.")
        # Request dibatasi 2 MiB. BytesIO menyediakan seekable() untuk zipfile
        # juga pada Python 3.10, termasuk bila unggahan Flask memakai spool.
        stream = io.BytesIO(workbook.read())
        try:
            with ZipFile(stream) as archive:
                members = archive.infolist()
                if len(members) > 150 or sum(m.file_size for m in members) > 8 * 1024 * 1024:
                    raise ValueError("Workbook terlalu besar setelah dibuka (maksimum 8 MiB, 150 bagian).")
                if any(m.filename.lower().endswith("vbaproject.bin") for m in members):
                    raise ValueError("Workbook bermakro tidak didukung.")
            stream.seek(0)
            book = load_workbook(stream, read_only=True, data_only=False, keep_links=False)
            try:
                if set(book.sheetnames) != set(TABLES):
                    raise ValueError("Workbook memerlukan tepat dua sheet: volunteers dan positions.")
                result = {}
                for table in TABLES:
                    rows = spreadsheet_values(book[table])
                    header = next(rows, ())
                    def padded_rows():
                        yield header
                        for row in rows:
                            yield row + [""] * max(0, len(header) - len(row))
                    result[table] = normalized_table(table, padded_rows(), aliases[table])
                return result
            finally:
                book.close()
        except ValueError:
            raise
        except Exception as exc:
            # Parser ZIP/XML dan openpyxl dapat mengangkat tipe exception berbeda pada workbook rusak.
            raise ValueError("Workbook XLSX rusak atau tidak didukung.") from exc
    result = {}
    for table in TABLES:
        upload = files.get(table)
        if not upload or not upload.filename.lower().endswith(".csv"):
            raise ValueError("Unggah kedua CSV, atau gunakan satu workbook XLSX.")
        try:
            text = upload.read().decode("utf-8-sig")
            result[table] = normalized_table(table, csv.reader(io.StringIO(text, newline=""), strict=True), aliases[table])
        except (UnicodeError, csv.Error) as exc:
            raise ValueError(f"{table}: gunakan CSV UTF-8 berpemisah koma dengan kutip seimbang.") from exc
    return result


def slot_mapping(state, slots, overrides):
    existing = state.get("legacy_slots", {})
    explicit = state.get("legacy_slots_manual", bool((state["positions"] or state["volunteers"]) and not existing))
    mapping = {s: list(v) for s, v in existing.items()}
    if overrides.keys() - slots:
        raise ValueError("Ada nama slot dalam pemetaan yang tidak ada pada berkas.")
    for slot, start_text in overrides.items():
        start = clock(start_text)
        span = [start, start + 60]
        if slot in existing and span != existing[slot]:
            raise ValueError(f"Waktu tersimpan untuk {slot} tidak dapat diubah melalui impor.")
        if slot not in mapping and any(start < end and begin < span[1] for begin, end in mapping.values()):
            raise ValueError(f"Slot {slot} bertabrakan dengan pemetaan slot lain.")
        mapping[slot] = span
    missing = slots - mapping.keys()
    if explicit and missing:
        raise ValueError("Acara berisi data tanpa pemetaan lama yang lengkap. Isi jam mulai setiap slot baru: "
                         + ", ".join(sorted(missing)) + ".")
    def order(label):
        return tuple((0, int(s)) if s.isdecimal() else (1, s) for s in re.split(r"(\d+)", label)), label
    cursor = state["opens"]
    for slot in sorted(missing, key=order):
        while any(cursor < b and a < cursor + 60 for a, b in mapping.values()):
            cursor += 60
        mapping[slot] = [cursor, cursor + 60]
        cursor += 60
    for slot in slots:
        start,end = mapping[slot]
        if start < state["opens"] or end > state["closes"]:
            raise ValueError(f"Interval slot {slot} di luar jam operasional saat ini.")
    return {s: mapping[s] for s in sorted(slots, key=order)}, explicit


def convert_row(table, row, legacy, mapping):
    if table == "volunteers":
        if legacy:
            for column in ("roles", "available_slots"):
                if any(not x.strip() for x in row[column].split(";")):
                    raise ValueError(f"{column} mengandung item kosong.")
            skills = dict.fromkeys(items(row["roles"]), 1)
            windows = [mapping[s] for s in items(row["available_slots"])]
        else:
            skills, windows = parse_skills(row["skills"]), availability(row["availability"])
        reserve = choice((row.get("reserve") or "no").lower(), ("yes","no","true","false"), "Status cadangan")
        return dict(id=row["id"], name=row["name"], skills=skills, availability=windows,
                    division=row.get("division",""), preferences=items(row.get("preferences","")),
                    max_tasks=integer(row["max_tasks"],0,10000,"Batas tugas"),
                    max_minutes=integer(row.get("max_minutes") or "1440",0,1440,"Batas durasi"),
                    rest=integer(row.get("rest") or "0",0,1440,"Istirahat"), reserve=reserve in ("yes","true"),
                    status=choice(row.get("status") or "active", ("active","present","late","absent","cancelled"),"Kehadiran"),
                    notes=row.get("notes",""))
    if not row["location"] or (legacy and not row["slot"]):
        raise ValueError("Lokasi dan slot wajib diisi.")
    start,end = mapping[row["slot"]] if legacy else timespan(row["start"], row["end"])
    return dict(id=row["id"], name=row["role"] if legacy else row["name"], division=row.get("division",""),
                category=row.get("category",""), location=row["location"], start=start, end=end,
                skills={row["role"]: 1} if legacy else parse_skills(row["skills"]),
                priority=choice(row.get("priority") or "Normal", ("Critical","High","Normal"),"Prioritas"),
                notes=row.get("notes",""))


def parse_files(state, files, form):
    aliases = {t: lines_as_pairs(form.get(t+"_columns", "")) for t in TABLES}
    tables = read_tables(files, aliases)
    legacy, people = tables["volunteers"]
    old_seats, seats = tables["positions"]
    if legacy != old_seats or not (people or seats):
        raise ValueError("Kedua tabel harus memakai skema yang sama dan minimal satu berisi data.")
    mapping = {}
    manual = False
    if legacy:
        slots = {s for _,p in people.values() for s in items(p["available_slots"])}
        slots.update(p["slot"] for _,p in seats.values() if p["slot"])
        mapping, manual = slot_mapping(state, slots, lines_as_pairs(form.get("slot_times","")))
    result = dict(mapping=mapping, manual=manual)
    for table, (_, records) in tables.items():
        result[table] = {}
        for key, (index, row) in records.items():
            try:
                if key in state[table]:
                    raise ValueError(f"ID {key} sudah dipakai dalam acara ini.")
                value = convert_row(table, row, legacy, mapping)
                if table == "positions" and not state["opens"] <= value["start"] < value["end"] <= state["closes"]:
                    raise ValueError("Shift berada di luar jam operasional.")
                result[table][key] = value
            except ValueError as exc:
                raise ValueError(f"{table} baris {index}: {exc}") from exc
    return result


def template_download(kind):
    if kind == "xlsx":
        book = Workbook()
        book.remove(book.active)
        for table in TABLES:
            book.create_sheet(table).append(NATIVE[table])
        out = io.BytesIO()
        book.save(out)
        book.close()
        out.seek(0)
        return send_file(out, as_attachment=True, download_name="regujaga.xlsx",
                         mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if kind not in TABLES:
        raise LookupError("Templat tidak tersedia.")
    out = (",".join(NATIVE[kind]) + "\r\n").encode("utf-8-sig")
    return send_file(io.BytesIO(out), as_attachment=True, download_name=kind+".csv", mimetype="text/csv")
