"""Salin basis data ReguJaga lengkap ke file baru dengan SQLite Online Backup API."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.web.store import validate_database_schema


def backup(source, destination):
    if not source.is_file():
        raise ValueError("Berkas sumber tidak ditemukan.")
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as src:
        validate_database_schema(src)
        # Reservasi eksklusif agar file milik pengguna tidak pernah tertimpa.
        with destination.open("xb"):
            pass
        try:
            with closing(sqlite3.connect(destination)) as target:
                src.backup(target)
                validate_database_schema(target)
                if (target.execute("PRAGMA quick_check").fetchone()[0] != "ok"
                        or target.execute("PRAGMA foreign_key_check").fetchone()):
                    raise ValueError("Pemeriksaan integritas salinan gagal.")
        except BaseException:
            destination.unlink(missing_ok=True)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        backup(args.source, args.destination)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Cadangan gagal: {exc}\n")
    print(f"Cadangan tersimpan di {args.destination}")
