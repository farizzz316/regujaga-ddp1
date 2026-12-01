"""Mulai aplikasi web lokal dari checkout proyek."""
from pathlib import Path
import argparse
import sys
import threading
import webbrowser

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from regujaga.web import create_app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--open", action="store_true", help="Buka browser setelah startup")
    args = parser.parse_args()
    app = create_app({"DATABASE": str(Path(__file__).resolve().parent / "instance" / "regujaga.sqlite3")})
    if args.open:
        threading.Timer(1.0, webbrowser.open, (f"http://127.0.0.1:{args.port}/",)).start()
    app.run(host="127.0.0.1", port=args.port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
