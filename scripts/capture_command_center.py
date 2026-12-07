"""Capture high-resolution Command Center renders at 1586x992 for visual critique."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.datasets import demo_state
from regujaga.operations import record_recovery, recovery
from regujaga.web import create_app, store

DEFAULT_CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
CHROMIUM = os.environ.get("REGUJAGA_CHROMIUM") or (str(DEFAULT_CHROME) if DEFAULT_CHROME.exists() else None)
OUT = Path(__file__).resolve().parents[1] / "docs" / "ui" / "review"


def build_rich_festival_state():
    state = demo_state("festival", 14, 42)
    state["name"] = "Festival Mahasiswa Lestari"
    state["location"] = "Taman Kota Kampus"
    locs = ["Pintu Masuk", "Kuliner & UMKM", "Panggung Utama", "Area Komunitas", "Area Parkir"]
    for idx, pos in enumerate(state["positions"].values()):
        pos["location"] = locs[idx % len(locs)]
    # Trigger one realistic incident & recovery so the Incident Feed is rich too
    _, preview = recovery(state, {"type": "cancel", "vid": "V002"})
    state = record_recovery(state, {"type": "cancel", "vid": "V002"}, preview["plans"]["minimal"]["assignment"], "minimal", 1)
    return state


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        app = create_app({"DATABASE": str(Path(tmp) / "cc.sqlite3")})
        with app.app_context():
            eid1 = store.create_event(demo_state("langka", 8, 42))
            eid2 = store.create_event(build_rich_festival_state())
        server = make_server("127.0.0.1", 0, app, threaded=True)
        t = Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            origin = f"http://127.0.0.1:{server.server_port}"
            with sync_playwright() as pw:
                launch_args = {"executable_path": CHROMIUM} if CHROMIUM else {}
                browser = pw.chromium.launch(**launch_args)
                page = browser.new_page(viewport={"width": 1586, "height": 992})
                page.goto(f"{origin}/e/{eid2}/")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(750)
                page.screenshot(path=str(OUT / "command-center-1586-festival.png"))
                page.goto(f"{origin}/e/{eid1}/")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(750)
                page.screenshot(path=str(OUT / "command-center-1586-langka.png"))
                page.set_viewport_size({"width": 390, "height": 844})
                page.goto(f"{origin}/e/{eid2}/")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(500)
                page.screenshot(path=str(OUT / "command-center-mobile-390.png"))
                browser.close()
        finally:
            server.shutdown()
            t.join()
            server.server_close()
    print("Captured Command Center review screenshots in", OUT)


if __name__ == "__main__":
    main()
