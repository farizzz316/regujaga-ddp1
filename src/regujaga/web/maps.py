"""Konfigurasi peta skematis acara, 7+ ilustrasi kategori, dan penanda koordinat relatif."""
import hashlib
from math import isfinite

from .media import MAP_MAX_BYTES, MAP_MAX_DIM, decode_data_uri

MAP_PRESETS = {
    "festival": {
        "id": "festival",
        "label": "Festival",
        "caption": "Area festival terbuka, panggung utama, stan UMKM, dan jalur pengunjung",
        "file": "assets/maps/festival.jpg",
        "aspect": "16 / 9",
        "anchors": [(22, 76), (22, 46), (50, 16), (70, 46), (72, 80), (50, 52)],
    },
    "seminar": {
        "id": "seminar",
        "label": "Seminar",
        "caption": "Gedung auditorium pleno, lobi registrasi, ruang kelas, dan sekretariat",
        "file": "assets/maps/seminar.jpg",
        "aspect": "16 / 9",
        "anchors": [(26, 70), (24, 30), (54, 24), (72, 44), (70, 72), (46, 54)],
    },
    "konser": {
        "id": "konser",
        "label": "Konser",
        "caption": "Panggung konser, area penonton, pos FOH, belakang panggung, dan gerbang tiket",
        "file": "assets/maps/konser.jpg",
        "aspect": "16 / 9",
        "anchors": [(50, 82), (20, 48), (50, 18), (72, 24), (72, 54), (50, 58)],
    },
    "olahraga": {
        "id": "olahraga",
        "label": "Kompetisi olahraga",
        "caption": "Stadion lintasan lari, lapangan utama, tribun penonton, dan pos medis",
        "file": "assets/maps/olahraga.jpg",
        "aspect": "16 / 9",
        "anchors": [(70, 74), (26, 30), (50, 46), (68, 28), (72, 54), (28, 62)],
    },
    "pameran": {
        "id": "pameran",
        "label": "Pameran",
        "caption": "Aula pameran, lorong stan, atrium tengah, fojer informasi, dan area logistik",
        "file": "assets/maps/pameran.jpg",
        "aspect": "16 / 9",
        "anchors": [(22, 74), (28, 36), (50, 48), (70, 24), (72, 66), (48, 70)],
    },
    "kampus": {
        "id": "kampus",
        "label": "Kegiatan kampus",
        "caption": "Kompleks kampus, aula utama, plaza pusat, perpustakaan, dan sekretariat",
        "file": "assets/maps/kampus.jpg",
        "aspect": "16 / 9",
        "anchors": [(70, 78), (24, 62), (34, 22), (72, 36), (50, 52), (20, 34)],
    },
    "sosial": {
        "id": "sosial",
        "label": "Kegiatan sosial",
        "caption": "Pos registrasi warga, jalur distribusi bantuan, gudang logistik, dan tenda layanan",
        "file": "assets/maps/sosial.jpg",
        "aspect": "16 / 9",
        "anchors": [(50, 78), (28, 28), (52, 48), (72, 34), (22, 62), (72, 72)],
    },
}

_KEYWORDS = (
    ("konser", ("konser", "musik", "panggung musik", "pertunjukan")),
    ("olahraga", ("olahraga", "turnamen", "kompetisi", "liga", "stadion", "lari", "atletik")),
    ("pameran", ("pameran", "expo", "bazar", "ekshibisi", "galeri")),
    ("sosial", ("sosial", "bakti", "donasi", "bantuan", "donor", "komunitas")),
    ("festival", ("festival", "karnaval", "fest", "pekan raya")),
    ("seminar", ("seminar", "simposium", "kuliah umum", "konferensi", "workshop")),
    ("kampus", ("kampus", "mahasiswa", "orientasi", "wisuda", "universitas")),
)


def infer_preset(state):
    """Tentukan kategori ilustrasi awal secara deterministik bila belum disimpan."""
    text = " ".join([
        str(state.get("name", "")),
        str(state.get("description", "")),
        str(state.get("location", "")),
        " ".join(state.get("categories", []) or []),
    ]).casefold()
    for preset_id, words in _KEYWORDS:
        if any(word in text for word in words):
            return preset_id
    return "kampus"


def validate_map_config(cfg):
    """Validasi objek opsional `map_config` pada snapshot acara."""
    if cfg is None:
        return
    if not isinstance(cfg, dict):
        raise ValueError("Konfigurasi peta harus berupa objek.")
    mode = cfg.get("mode", "preset")
    if mode not in ("preset", "custom"):
        raise ValueError("Mode peta harus 'preset' atau 'custom'.")
    preset = cfg.get("preset")
    if preset is not None and preset not in MAP_PRESETS:
        raise ValueError("Kategori ilustrasi peta tidak dikenali.")
    if mode == "preset" and not preset:
        raise ValueError("Pilih salah satu kategori ilustrasi peta.")
    custom_image = cfg.get("custom_image")
    if mode == "custom":
        if not custom_image:
            raise ValueError("Unggahan denah acara wajib disertakan untuk mode khusus.")
        decode_data_uri(custom_image, max_bytes=MAP_MAX_BYTES, max_dim=MAP_MAX_DIM)
    elif custom_image is not None:
        decode_data_uri(custom_image, max_bytes=MAP_MAX_BYTES, max_dim=MAP_MAX_DIM)
    if "custom_name" in cfg and cfg["custom_name"] is not None:
        if not isinstance(cfg["custom_name"], str) or len(cfg["custom_name"]) > 120:
            raise ValueError("Nama berkas denah tidak valid.")
    for dim_key in ("width", "height"):
        if dim_key in cfg and cfg[dim_key] is not None:
            val = cfg[dim_key]
            if type(val) is not int or not (1 <= val <= MAP_MAX_DIM):
                raise ValueError("Dimensi denah peta tidak valid.")
    markers = cfg.get("markers", {})
    if not isinstance(markers, dict):
        raise ValueError("Penanda zona peta harus berupa objek.")
    for loc, coord in markers.items():
        if not isinstance(loc, str) or not loc.strip():
            raise ValueError("Nama lokasi penanda peta harus berupa teks.")
        if not isinstance(coord, dict):
            raise ValueError("Koordinat penanda harus berupa objek {x, y}.")
        for axis in ("x", "y"):
            val = coord.get(axis)
            if type(val) not in (int, float) or not isfinite(val) or not (0.0 <= val <= 100.0):
                raise ValueError("Koordinat relatif penanda harus berada pada rentang 0–100%.")


def resolve_map_config(eid, state):
    """Kembalikan konfigurasi peta terpadu khusus untuk acara `eid`."""
    raw = state.get("map_config") or {}
    preset_id = raw.get("preset") if raw.get("preset") in MAP_PRESETS else infer_preset(state)
    preset = MAP_PRESETS[preset_id]
    mode = raw.get("mode", "preset")
    custom_uri = raw.get("custom_image") if mode == "custom" else None
    if custom_uri:
        tag = hashlib.sha256(custom_uri.encode("ascii")).hexdigest()[:10]
        image_url = f"/e/{eid}/map-image?v={tag}"
        w = raw.get("width")
        h = raw.get("height")
        aspect = f"{w} / {h}" if (w and h) else "16 / 9"
        label = raw.get("custom_name") or "Denah unggahan koordinator"
    else:
        mode = "preset"
        image_url = f"/static/{preset['file']}"
        aspect = preset["aspect"]
        label = preset["label"]
    markers = {}
    for loc, coord in (raw.get("markers") or {}).items():
        if isinstance(coord, dict) and "x" in coord and "y" in coord:
            markers[loc] = {
                "x": round(min(96.0, max(4.0, float(coord["x"]))), 2),
                "y": round(min(96.0, max(4.0, float(coord["y"]))), 2),
            }
    return {
        "mode": mode,
        "preset": preset_id,
        "label": label,
        "caption": preset["caption"] if mode == "preset" else "Denah skematis unggahan khusus acara ini",
        "image_url": image_url,
        "aspect_ratio": aspect,
        "anchors": preset["anchors"],
        "markers": markers,
        "has_custom": bool(raw.get("custom_image")),
    }
