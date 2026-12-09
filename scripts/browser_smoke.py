"""Uji alur browser di database sementara. Memerlukan Playwright dan Chromium."""
import argparse
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from openpyxl import load_workbook
from PIL import Image
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.engine import validate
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
    row = result.locator("tr[data-outcome]").filter(has=page.locator("details")).first
    # Filter a verdict that actually exists in this run, then follow its scenario.
    verdict = row.get_attribute("data-outcome")
    result.locator("[data-outcome-filter]").select_option(verdict)
    assert set(result.locator("tr[data-outcome]:visible").evaluate_all(
        "rows => rows.map(r => r.dataset.outcome)")) == {verdict}
    row.locator("summary").click()
    link = row.locator("[data-try-absence]")
    expected_id = link.get_attribute("data-try-absence")
    link.click()
    assert page.get_by_label("Relawan yang absen").input_value() == expected_id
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


def check_event_map(page, app, event, folder):
    """Exercise the map editor and verify its image and marker reach SQLite."""
    page.goto(event)
    image = page.locator("[data-map-preview-img]")
    image.evaluate("img => img.decode()")
    assert image.evaluate("img => img.naturalWidth > 0")

    page.get_by_role("button", name="Atur peta & penanda").click()
    selector = page.locator("[data-marker-select]")
    zone = selector.locator("option").first.get_attribute("value")
    selector.select_option(zone)
    x_input = page.locator("[data-marker-x]")
    original_x = float(x_input.input_value())
    page.get_by_role("button", name="Geser kanan").click()
    changed_x = float(x_input.input_value())
    assert changed_x > original_x

    upload = folder / "map-smoke.png"
    Image.new("RGB", (64, 40), (34, 76, 52)).save(upload, format="PNG")
    page.locator("[data-map-file-input]").set_input_files(upload)
    page.get_by_text("Pratinjau siap: map-smoke.png", exact=False).wait_for()
    page.get_by_role("button", name="Simpan peta & penanda").click()
    page.locator("[data-map-preview-img]").wait_for()

    with app.app_context():
        state, _ = get_event(1)
    config = state["map_config"]
    assert config["mode"] == "custom"
    assert config["markers"][zone]["x"] == changed_x
    response = page.request.get(event + "map-image")
    assert response.status == 200
    assert response.headers["content-type"].startswith("image/png")
    assert response.body().startswith(b"\x89PNG\r\n\x1a\n")


def check_import_and_draft(page, app, event, folder):
    """Use the downloadable template and verify when the active schedule changes."""
    page.goto(event + "import")
    fmt = page.get_by_label("Format unggahan")
    fmt.select_option("csv")
    assert page.locator("[name=volunteers]").is_visible() and page.locator("[name=workbook]").is_disabled()
    fmt.select_option("xlsx")
    with page.expect_download() as download:
        page.get_by_role("link", name="Unduh templat Excel").click()
    source = folder / "peserta.xlsx"
    download.value.save_as(source)
    book = load_workbook(source)
    book["volunteers"].append(["V1", "Dini", "Bahasa:2", "08:00-12:00", 1])
    book["positions"].append(["P1", "Interpreter", "Aula", "08:00", "09:00", "Bahasa:2", "", "Critical"])
    book.save(source)
    book.close()
    page.locator("[name=workbook]").set_input_files(source)
    page.get_by_role("button", name="Pratinjau impor").click()
    page.get_by_text("1 relawan dan 1 posisi akan ditambahkan.").wait_for()
    with app.app_context():
        assert not get_event(2)[0]["volunteers"]
    page.get_by_role("button", name="Simpan hasil impor").click()

    page.goto(event + "volunteers")
    page.get_by_role("link", name="Edit", exact=True).click()
    page.get_by_label("Nama", exact=True).fill("")
    page.get_by_role("button", name="Simpan relawan").click()
    assert page.locator('[name=name][aria-invalid=true]').is_visible()
    page.locator("[name=name]").fill("Dini Demo")
    assert not page.locator("[name=name]").get_attribute("aria-invalid")
    page.get_by_role("button", name="Simpan relawan").click()
    page.get_by_role("checkbox", name="Pilih Dini Demo").check()
    assert "1 relawan dipilih" in page.locator("[data-selected-count]").inner_text()
    page.goto(event + "positions")
    page.get_by_role("link", name="Edit", exact=True).click()
    page.get_by_label("Lokasi", exact=True).fill("Aula Utama")
    page.get_by_role("button", name="Simpan posisi").click()
    with app.app_context():
        state, _ = get_event(2)
        assert state["volunteers"]["V1"]["name"] == "Dini Demo"
        assert state["positions"]["P1"]["location"] == "Aula Utama"

    page.goto(event + "lab")
    page.get_by_role("button", name="Jalankan jejak").click()
    slider = page.get_by_role("slider", name="Langkah")
    slider.focus()
    page.keyboard.press("End")
    assert slider.input_value() == slider.get_attribute("max")
    assert page.get_by_role("button", name="Berikutnya").is_disabled()
    page.keyboard.press("Home")
    assert page.get_by_role("button", name="Sebelumnya").is_disabled()
    page.get_by_role("button", name="Bandingkan algoritma").click()
    expect(page.locator("#hasil tbody tr")).to_have_count(5)
    page.get_by_role("button", name="Tinjau draf nominal").click()
    with app.app_context():
        assert not get_event(2)[0]["assignments"]
    page.get_by_role("button", name="Setujui draf ini").click()
    with app.app_context():
        state, _ = get_event(2)
        assert state["assignments"] == {"P1": "V1"} and not validate(state, state["assignments"])

    page.goto(event + "board?view=timeline&q=Interpreter&status=filled")
    page.locator(".shift-block").click()
    page.get_by_role("button", name="Kunci penugasan").click()
    page.get_by_role("link", name="Kembali ke papan jadwal").click()
    assert page.locator("[name=q]").input_value() == "Interpreter"
    assert "Terkunci" in page.locator(".shift-block").inner_text()
    page.goto(event + "history")
    assert "perubahan kunci" in page.locator(".diff-summary").inner_text()


def check_backup_and_attendance(page, app, event, folder):
    page.goto(event + "backup")
    with page.expect_download() as download:
        page.get_by_role("link", name="Unduh cadangan revisi").click()
    backup = folder / "acara.json"
    download.value.save_as(backup)
    page.goto(event + "attendance")
    search = page.get_by_label("Cari petugas atau posisi")
    search.fill("Tidak ada petugas ini")
    assert page.locator("[data-attendance-row]:visible").count() == 0
    search.fill("Dini")
    page.get_by_role("button", name="Check-in").click()
    page.get_by_role("button", name="Check-out").click()
    with app.app_context():
        checked, rev = get_event(2)
        assert checked["attendance"][-1]["check_out"]
    page.goto(event + "backup")
    page.get_by_label("Berkas cadangan").set_input_files(backup)
    page.get_by_role("button", name="Periksa berkas").click()
    assert "shift selesai" in page.locator(".error-panel").inner_text().lower()
    with app.app_context():
        assert get_event(2) == (checked, rev)

    # Restore a backup that includes the completed shift, after changing only a note.
    page.goto(event + "backup")
    with page.expect_download() as download:
        page.get_by_role("link", name="Unduh cadangan revisi").click()
    download.value.save_as(backup)
    saved = json.loads(backup.read_text(encoding="utf-8"))["event"]
    page.goto(event + "volunteers?edit=V1")
    page.get_by_label("Catatan operasional").fill("Catatan setelah cadangan")
    page.get_by_role("button", name="Simpan relawan").click()
    with app.app_context():
        edited, rev = get_event(2)
        assert edited["volunteers"]["V1"]["notes"] != saved["volunteers"]["V1"]["notes"]
    page.goto(event + "backup")
    page.get_by_label("Berkas cadangan").set_input_files(backup)
    page.get_by_role("button", name="Periksa berkas").click()
    page.get_by_role("heading", name="Pratinjau pemulihan").wait_for()
    with app.app_context():
        assert get_event(2) == (edited, rev)
    page.get_by_role("button", name="Gunakan cadangan ini").click()
    with app.app_context():
        restored, new_rev = get_event(2)
        assert restored["attendance"] == saved["attendance"] and new_rev == rev + 1
        assert restored["assignments"] == saved["assignments"]
        assert restored["volunteers"]["V1"]["notes"] == saved["volunteers"]["V1"]["notes"]


def check(browser, app, origin):
    page = browser.new_page(viewport={"width": 1366, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    def capture_console_error(message):
        if message.type != "error":
            return
        # The backup rejection flow intentionally renders a 400 response; the
        # browser reports that expected document navigation as a resource error.
        if message.text == "Failed to load resource: the server responded with a status of 400 (BAD REQUEST)":
            return
        errors.append(message.text)

    page.on("console", capture_console_error)
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(origin)
    page.get_by_role("button", name="Muat acara demo").click()
    page.get_by_role("heading", name="Seminar Kampus").wait_for()
    event = page.url
    assert event.endswith("/e/1/")
    check_planning(page, app, event)
    with TemporaryDirectory() as tmp:
        check_event_map(page, app, event, Path(tmp))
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
    page.emulate_media(media="print")
    assert page.locator(".report-sheet").is_visible()
    assert not page.locator(".rail").is_visible()
    assert not page.locator("button[data-print]").is_visible()
    page.emulate_media(media="screen")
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
    page.set_viewport_size({"width": 1366, "height": 768})
    with TemporaryDirectory() as tmp:
        empty_event = page.url
        check_import_and_draft(page, app, empty_event, Path(tmp))
        check_backup_and_attendance(page, app, empty_event, Path(tmp))
    assert not errors, errors
    print("Lulus: buat demo, optimasi, Event Map (unggah denah, geser penanda, simpan dan baca media), pratinjau dan penerapan insiden, simulasi, N−1, kebutuhan cadangan, panduan setup, CSV/cetak, keyboard seluler, impor XLSX, edit relawan dan shift, jejak, benchmark, draf, kunci, riwayat, check-in/out, restore JSON, dan console tanpa error.")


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
