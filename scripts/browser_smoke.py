"""Uji alur browser di database sementara. Memerlukan Playwright dan Chromium."""
import argparse
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.web import create_app
from regujaga.web.store import get_event


def check_planning(page, app, event):
    with app.app_context():
        original, rev = get_event(1)
    active = [vid for vid, v in original["volunteers"].items() if v["status"] not in ("absent", "cancelled")]
    critical = sum(p["priority"] == "Critical" for p in original["positions"].values())
    page.locator(".setup-checks summary").click()
    page.get_by_role("link", name="Uji rencana cadangan", exact=True).click()
    page.get_by_role("button", name="Uji ketahanan N−1").click()
    result = page.locator("#hasil-n1")
    result.get_by_role("heading", name="Hasil uji N−1").wait_for()
    assert result.locator("tbody tr").count() == len(active)
    assert sum(int(t) for t in result.locator("dd").all_text_contents()) == len(active)
    page.get_by_label("Relawan yang absen").select_option(active[0])
    page.get_by_label("Profil cadangan hipotetis").select_option(active[-1])
    page.get_by_label("Batas cadangan tambahan").select_option("2")
    page.get_by_role("button", name="Bandingkan cadangan").click()
    result = page.locator("#hasil-cadangan")
    result.get_by_role("heading", name="Dampak satu cadangan").wait_for()
    crit = result.get_by_role("row").filter(has_text="Kritis terisi").first.locator("td")
    assert crit.count() == 2
    assert all(t.endswith(f"/{critical}") for t in crit.all_text_contents())
    assert result.get_by_role("heading", name="Jumlah salinan untuk seluruh kursi kritis").is_visible()
    for width in (320, 375, 768, 1280):
        page.set_viewport_size({"width": width, "height": 812})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    with app.app_context():
        assert get_event(1) == (original, rev), "Pratinjau mengubah snapshot acara"
    page.goto(event)


def check_mobile_drawer(page):
    page.set_viewport_size({"width": 375, "height": 812})
    toggle = page.get_by_role("button", name="Buka navigasi")
    toggle.focus()
    page.keyboard.press("Enter")
    assert page.evaluate("document.querySelector('.workspace').inert")
    count = page.locator("#sidebar a[href], #sidebar button").count()
    for direction in ("Tab", "Shift+Tab"):
        for _ in range(count + 1):
            page.keyboard.press(direction)
            assert page.evaluate("!!document.activeElement.closest('#sidebar')")
    page.keyboard.press("Escape")
    assert page.evaluate("document.activeElement.id === 'toggle-nav' && !document.querySelector('.workspace').inert")
    toggle.click()
    page.locator('#sidebar a[href$="/board"]').click()
    page.get_by_role("heading", name="Papan jadwal").wait_for()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check(browser, app, origin):
    page = browser.new_page(viewport={"width": 1366, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(origin)
    page.get_by_role("button", name="Muat acara demo").click()
    page.get_by_role("heading", name="Seminar Kampus").wait_for()
    event = page.url
    assert event.endswith("/e/1/")
    check_planning(page, app, event)
    page.get_by_role("link", name="Optimalkan jadwal").click()
    page.locator('[name="method"]').select_option("optimized")
    page.get_by_role("button", name="Optimalkan jadwal").click()
    page.wait_for_url("**/board", timeout=20000)
    with app.app_context():
        before, rev = get_event(1)
    assert before["assignments"] and before["last_run"]["method"] == "optimized"
    volunteer = next(iter(before["assignments"].values()))
    page.goto(event + "incidents")
    page.locator('[name="type"]').select_option("cancel")
    page.locator('[name="vid"]').select_option(volunteer)
    page.get_by_role("button", name="Bandingkan rencana").click()
    page.get_by_role("button", name="Setujui dan terapkan").wait_for()
    with app.app_context():
        assert get_event(1) == (before, rev)
    page.get_by_role("button", name="Setujui dan terapkan").click()
    with app.app_context():
        active, new_rev = get_event(1)
    assert new_rev == rev + 1 and volunteer not in active["assignments"].values()
    page.goto(event + "simulate")
    page.locator('[name="repeat"]').fill("2")
    page.get_by_role("button", name="Jalankan simulasi").click()
    page.get_by_role("heading", name="Hasil 2 percobaan").wait_for()
    with app.app_context():
        assert get_event(1) == (active, new_rev)
    page.goto(event + "reports")
    with page.expect_download() as download:
        page.locator('a[href*="format=csv"]').first.click()
    with open(download.value.path(), encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    assert len(rows) == 1 + len(active["positions"])
    for route in ("", "settings", "volunteers", "positions", "board", "matrix", "import", "lab",
                  "attendance", "history", "backup"):
        response = page.goto(event + route)
        assert response.status == 200, (route, response.status)
    page.goto(event)
    check_mobile_drawer(page)
    page.goto(origin + "events")
    page.get_by_label("Nama acara", exact=True).fill("Acara baru untuk pengujian")
    page.get_by_role("button", name="Buat acara kosong").click()
    page.get_by_role("link", name="Lengkapi identitas acara").wait_for()
    assert not errors, errors
    print("Lulus: buat demo, optimasi, pratinjau dan penerapan insiden, simulasi, N−1, kebutuhan cadangan, panduan setup, CSV, keyboard seluler.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="Path browser Chromium yang sudah terpasang")
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        app = create_app({"DATABASE": str(Path(folder) / "test.sqlite")})
        server = make_server("127.0.0.1", 0, app, threaded=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=args.chromium)
                check(browser, app, f"http://127.0.0.1:{server.server_port}/")
                browser.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    main()
