"""Aturan masukan untuk formulir roster dan tabel impor."""
import re


def items(text):
    return list(dict.fromkeys(x.strip() for x in text.split(";") if x.strip()))


def integer(text, minimum, maximum, label):
    try:
        value = int(text)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{label} harus bilangan bulat.") from exc
    if not minimum <= value <= maximum:
        raise ValueError(f"{label} harus berada dalam rentang {minimum}–{maximum}.")
    return value


def clock(text):
    if text == "24:00":
        return 1440
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", text):
        raise ValueError("Gunakan format waktu HH:MM (misalnya 08:30).")
    hour, minute = map(int, text.split(":"))
    return hour * 60 + minute


def timespan(start, end):
    pair = [clock(start.strip()), clock(end.strip())]
    if pair[0] >= pair[1]:
        raise ValueError("Waktu selesai harus sesudah waktu mulai pada hari yang sama.")
    return pair


def parse_skills(text):
    skills = {}
    for token in items(text):
        name, sep, level = token.rpartition(":")
        if not sep:
            name, level = token, "1"
        name = name.strip()
        if not name or name in skills:
            raise ValueError("Nama keterampilan wajib terisi dan unik.")
        skills[name] = integer(level, 1, 5, "Tingkat keterampilan")
    return skills


def availability(text):
    intervals = []
    for token in items(text):
        parts = token.split("-")
        if len(parts) != 2:
            raise ValueError("Contoh ketersediaan: 08:00-11:00; 13:00-17:00.")
        intervals.append(timespan(*parts))
    # Normalisasi gabungan interval, termasuk interval yang bersebelahan.
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def choice(value, allowed, label):
    if value not in allowed:
        raise ValueError(f"{label} tidak dikenal.")
    return value
