"""Validasi, dekode penuh, sanitasi metadata, dan penyajian aman media relawan dan denah acara."""
import base64
import binascii
import hashlib
import io
from pathlib import Path
import re
import warnings

from PIL import Image, ImageFile, ImageOps, UnidentifiedImageError

ImageFile.LOAD_TRUNCATED_IMAGES = False

AVATAR_MAX_BYTES = 512 * 1024
MAP_MAX_BYTES = 3 * 1024 * 1024
AVATAR_MAX_DIM = 2048
MAP_MAX_DIM = 4096
MAX_DECODED_PIXELS = 16_777_216

ALLOWED_MIMES = {
    "image/png": (".png",),
    "image/jpeg": (".jpg", ".jpeg"),
    "image/webp": (".webp",),
}
_FORMAT_TO_MIME = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "WEBP": "image/webp",
}
_SAFE_INFO_KEYS = frozenset({
    "aspect",
    "background",
    "chromaticity",
    "compression",
    "dpi",
    "duration",
    "gamma",
    "interlace",
    "jfif",
    "jfif_density",
    "jfif_unit",
    "jfif_version",
    "loop",
    "srgb",
    "timestamp",
    "transparency",
})
AVATAR_PRESETS = tuple(f"avatar-{i:02d}" for i in range(1, 9))
_DATA_URI_RE = re.compile(r"^data:(image/(?:png|jpeg|webp));base64,([A-Za-z0-9+/=]+)$")
_TONES = 4


def _format_limit_label(max_bytes):
    limit_kb = max_bytes // 1024
    return f"{limit_kb // 1024} MB" if limit_kb >= 1024 else f"{limit_kb} KB"


def _magic_mime(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("Format gambar harus PNG, JPEG, atau WebP yang sah.")


def _has_trailing_bytes(mime, raw):
    if mime == "image/png":
        end_idx = raw.find(b"\x00\x00\x00\x00IEND\xaeB`\x82")
        return end_idx != -1 and end_idx + 12 < len(raw)
    if mime == "image/jpeg":
        eoi_idx = raw.rfind(b"\xff\xd9")
        return eoi_idx == -1 or eoi_idx + 2 < len(raw)
    return False


def _needs_metadata_strip(img, mime, raw):
    if _has_trailing_bytes(mime, raw):
        return True
    if img.getexif():
        return True
    info_keys = set(img.info.keys())
    if info_keys - _SAFE_INFO_KEYS:
        return True
    return False


def _decode_with_pillow(raw, *, expected_mime, max_dim):
    pixel_cap = min(MAX_DECODED_PIXELS, max_dim * max_dim)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as probe:
                fmt = (probe.format or "").upper()
                mime = _FORMAT_TO_MIME.get(fmt)
                if mime != expected_mime:
                    raise ValueError("Isi biner gambar tidak sesuai dengan tipe formatnya.")
                if getattr(probe, "is_animated", False) or getattr(probe, "n_frames", 1) > 1:
                    raise ValueError("Gambar animasi tidak didukung. Gunakan PNG, JPEG, atau WebP statis.")
                width, height = probe.size
                if not (1 <= width <= max_dim and 1 <= height <= max_dim):
                    raise ValueError(f"Dimensi gambar harus antara 1×1 dan {max_dim}×{max_dim} piksel.")
                if width * height > pixel_cap:
                    raise ValueError("Resolusi piksel gambar melebihi batas aman pemrosesan.")
                probe.verify()

            with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as decoded:
                decoded.load()
                if decoded.size != (width, height):
                    raise ValueError("Dimensi gambar tidak konsisten saat didekode.")
                return fmt, width, height, _needs_metadata_strip(decoded, mime, raw)
    except ValueError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValueError("Ukuran piksel gambar terdeteksi terlalu besar dan berisiko.") from exc
    except (UnidentifiedImageError, OSError, SyntaxError, EOFError, MemoryError) as exc:
        raise ValueError("Berkas gambar rusak, terpotong, atau tidak dapat didekode.") from exc


def _reencode_clean(raw, *, fmt, max_bytes, max_dim):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw), formats=(fmt,)) as img:
                img.load()
                transposed = ImageOps.exif_transpose(img)
                if fmt == "JPEG" and transposed.mode not in ("RGB", "L"):
                    transposed = transposed.convert("RGB")
                elif fmt in ("PNG", "WEBP") and transposed.mode not in ("RGB", "RGBA", "L", "LA", "P"):
                    transposed = transposed.convert("RGBA")
                out = io.BytesIO()
                save_kwargs = {"format": fmt}
                if fmt == "JPEG":
                    save_kwargs.update(quality=90, optimize=True)
                elif fmt == "WEBP":
                    save_kwargs.update(quality=90, method=4)
                elif fmt == "PNG":
                    save_kwargs.update(optimize=True)
                transposed.save(out, **save_kwargs)
                cleaned = out.getvalue()
    except (Image.DecompressionBombError, Image.DecompressionBombWarning, UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError("Gagal membersihkan metadata gambar yang diunggah.") from exc
    if len(cleaned) > max_bytes:
        raise ValueError(f"Ukuran gambar melebihi batas maksimum {_format_limit_label(max_bytes)}.")
    return inspect_image_bytes(cleaned, max_bytes=max_bytes, max_dim=max_dim)


def inspect_image_bytes(raw, *, max_bytes, max_dim):
    """Periksa magic bytes, ukuran, dimensi, dan lakukan dekode penuh PNG/JPEG/WebP."""
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise ValueError("Berkas gambar kosong.")
    raw = bytes(raw)
    if len(raw) > max_bytes:
        raise ValueError(f"Ukuran gambar melebihi batas maksimum {_format_limit_label(max_bytes)}.")
    mime = _magic_mime(raw)
    _, width, height, _ = _decode_with_pillow(raw, expected_mime=mime, max_dim=max_dim)
    return mime, width, height, raw


def parse_uploaded_image(file_storage, *, max_bytes, max_dim):
    """Validasi unggahan gambar dengan dekode penuh, sanitasi EXIF/metadata, dan kembalikan data URI kanonik."""
    if not file_storage or not getattr(file_storage, "filename", ""):
        raise ValueError("Pilih berkas gambar terlebih dahulu.")
    ext = Path(file_storage.filename).suffix.lower()
    allowed_exts = {e for exts in ALLOWED_MIMES.values() for e in exts}
    if ext not in allowed_exts:
        raise ValueError("Ekstensi gambar harus .png, .jpg, .jpeg, atau .webp.")
    stream = file_storage.stream
    stream.seek(0)
    raw = stream.read(max_bytes + 1)
    if not raw:
        raise ValueError("Berkas gambar kosong.")
    if len(raw) > max_bytes:
        raise ValueError(f"Ukuran gambar melebihi batas maksimum {_format_limit_label(max_bytes)}.")
    mime = _magic_mime(raw)
    if ext not in ALLOWED_MIMES[mime]:
        raise ValueError("Isi berkas gambar tidak sesuai dengan ekstensi berkas.")
    fmt, width, height, strip_meta = _decode_with_pillow(raw, expected_mime=mime, max_dim=max_dim)
    if strip_meta:
        mime, width, height, clean = _reencode_clean(raw, fmt=fmt, max_bytes=max_bytes, max_dim=max_dim)
    else:
        clean = raw
    encoded = base64.b64encode(clean).decode("ascii")
    return {
        "data_uri": f"data:{mime};base64,{encoded}",
        "mime": mime,
        "width": width,
        "height": height,
        "bytes": clean,
    }


def decode_data_uri(uri, *, max_bytes, max_dim):
    """Validasi dan dekode penuh data URI gambar yang disimpan dalam snapshot."""
    if not isinstance(uri, str):
        raise ValueError("Data gambar tidak valid.")
    match = _DATA_URI_RE.match(uri)
    if not match:
        raise ValueError("Format penyimpanan gambar tidak dikenali.")
    mime_declared, b64 = match.groups()
    try:
        raw = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Payload base64 gambar rusak.") from exc
    mime, width, height, clean = inspect_image_bytes(raw, max_bytes=max_bytes, max_dim=max_dim)
    if mime != mime_declared:
        raise ValueError("Tipe MIME gambar tidak cocok dengan isi biner.")
    return mime, width, height, clean


def validate_avatar_value(value):
    """Validasi nilai opsional field `avatar` pada objek relawan."""
    if value is None or value == "":
        return
    if not isinstance(value, str):
        raise ValueError("Nilai foto profil harus berupa teks.")
    if value.startswith("preset:"):
        key = value.split(":", 1)[1]
        if key not in AVATAR_PRESETS:
            raise ValueError("Preset foto profil sintetis tidak dikenali.")
        return
    decode_data_uri(value, max_bytes=AVATAR_MAX_BYTES, max_dim=AVATAR_MAX_DIM)


def volunteer_initials(name, vid=""):
    parts = [w[0].upper() for w in str(name or "").split() if w]
    if parts:
        return "".join(parts[:2])
    return str(vid or "?")[:2].upper()


def volunteer_tone(vid):
    digest = hashlib.sha256(str(vid or "").encode("utf-8")).digest()
    return digest[0] % _TONES


def avatar_info(eid, volunteer):
    """Bangun metadata tampilan avatar yang konsisten untuk semua area UI."""
    vid = volunteer.get("id", "")
    name = volunteer.get("name", vid)
    raw = volunteer.get("avatar") or ""
    src = None
    is_preset = False
    if raw.startswith("preset:"):
        key = raw.split(":", 1)[1]
        if key in AVATAR_PRESETS:
            src = f"/static/assets/avatars/{key}.png"
            is_preset = True
    elif raw.startswith("data:image/"):
        tag = hashlib.sha256(raw.encode("ascii")).hexdigest()[:10]
        src = f"/e/{eid}/volunteers/{vid}/avatar?v={tag}"
    return {
        "id": vid,
        "name": name,
        "initials": volunteer_initials(name, vid),
        "tone": volunteer_tone(vid),
        "has_photo": bool(src),
        "is_preset": is_preset,
        "is_custom": bool(src and not is_preset),
        "src": src,
    }
