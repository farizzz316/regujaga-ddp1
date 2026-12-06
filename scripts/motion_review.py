"""Verifikasi demo, motion, preferensi sistem dan alur lintas halaman pada database sementara."""
import argparse
import json
import logging
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.web import create_app, store


# Pengamat hanya ada di browser uji. Waktu dalam milidetik sejak awal navigasi.
OBSERVE = """
window.lab = {lcp: null, cls: 0};
new PerformanceObserver(list => {
  for (const entry of list.getEntries()) window.lab.lcp = entry.startTime;
}).observe({type:'largest-contentful-paint', buffered:true});
new PerformanceObserver(list => {
  for (const entry of list.getEntries()) if (!entry.hadRecentInput) window.lab.cls += entry.value;
}).observe({type:'layout-shift', buffered:true});
"""


def run(browser, app, origin, output):
    errors, external, timings = [], [], []
    context = browser.new_context(viewport={"width": 1366, "height": 768})
    context.add_init_script(OBSERVE)

    def local_only(route):
        if urlsplit(route.request.url).netloc != urlsplit(origin).netloc:
            external.append(route.request.url)
            route.abort()
        else:
            route.continue_()

    context.route("**/*", local_only)
    page = context.new_page()
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(origin + "/panduan")
    expect(page.locator("h1 .reveal-word")).to_have_count(4)
    page.wait_for_function("document.documentElement.classList.contains('lenis')")
    page.evaluate("document.fonts.ready")
    page.wait_for_function("getComputedStyle(document.querySelector('h1 span:last-child')).opacity === '1'")
    timings.append(dict(view="panduan", **page.evaluate("window.lab")))
    page.get_by_role("link", name="Telusuri contoh").click()
    page.wait_for_function("getComputedStyle(document.querySelector('#contoh h2 span:last-child')).opacity === '1'")
    page.screenshot(path=str(output / "welcome-scroll.png"))
    page.emulate_media(reduced_motion="reduce")
    expect(page.locator(".reveal-word")).to_have_count(0)
    page.wait_for_function("!document.documentElement.classList.contains('lenis')")
    expect(page.get_by_role("heading", name="Tiga kursi, satu interpreter.")).to_be_visible()
    with app.app_context():
        assert not store.list_events()
    page.get_by_role("button", name="Buat acara demo").click()
    base = page.url
    with app.app_context():
        assert len(store.list_events()) == 1
    page.emulate_media(reduced_motion="no-preference")
    page.reload()
    expect(page.locator("[data-coverage]")).to_have_text("60")
    page.wait_for_function("window.lab.lcp !== null")
    timings.append(dict(view="pusat operasi", **page.evaluate("window.lab")))
    page.get_by_role("button", name="Ringkas navigasi").click()
    page.reload()
    expect(page.get_by_role("button", name="Perluas navigasi")).to_have_attribute("aria-pressed", "true")
    page.get_by_role("button", name="Perluas navigasi").click()
    page.get_by_role("link", name="Buka jadwal sesi 08:00–09:30").click()
    expect(page.locator(".shift-block")).to_have_count(4)
    page.locator(".shift-block").first.click()
    page.get_by_role("link", name="Kembali ke papan jadwal").click()
    expect(page.get_by_role("combobox", name="Sesi", exact=True)).to_have_value("08:00–09:30")
    page.goto(base + "matrix")
    page.locator("#bukti-matching summary").click()
    graph = page.locator("[data-graph-seat]")
    graph.select_option(index=1)
    assert page.locator("line.unrelated").count() > 0
    graph.select_option("")
    expect(page.locator("line.unrelated")).to_have_count(0)
    page.goto(base + "lab")
    page.get_by_role("button", name="Jalankan jejak").click()
    page.get_by_role("button", name="Putar jejak").click()
    expect(page.locator("[data-step-index]")).to_have_value("2", timeout=5000)
    page.get_by_role("button", name="Jeda jejak").click()
    expect(page.locator("[data-play]")).to_have_attribute("aria-pressed", "false")
    page.goto(base + "incidents")
    page.locator("[name=vid]").select_option("V001")
    page.get_by_role("button", name="Bandingkan rencana").click()
    page.locator("[data-recovery-choice]").select_option("global")
    expect(page.locator("[data-recovery-impact]")).to_contain_text("Penjadwalan global")
    page.locator("[data-plan-detail]").first.click()
    expect(page.locator("#rincian-minimal")).to_have_attribute("open", "")
    page.screenshot(path=str(output / "handover.png"))
    context.close()

    # Both animation-bundle failure and fully script-free operation preserve native actions.
    for mode in ("blocked", "no-js"):
        static = browser.new_context(java_script_enabled=mode != "no-js", viewport={"width": 360, "height": 800})
        if mode == "blocked":
            static.route("**/static/motion/**", lambda r: r.abort())
        tab = static.new_page()
        tab.goto(origin + "/panduan")
        expect(tab.get_by_role("heading", level=1)).to_have_text("Siapa menjaga shift berikutnya?")
        tab.get_by_role("link", name="Buka ruang acara").click()
        tab.get_by_role("link", name="Buka acara", exact=True).first.click()
        expect(tab.get_by_role("heading", name="Keterampilan Langka")).to_be_visible()
        if mode == "no-js":
            tab.get_by_text("Navigasi halaman", exact=True).click()
            tab.locator(".fallback-menu").get_by_role("link", name="Papan jadwal").click()
            expect(tab.get_by_role("heading", name="Papan jadwal")).to_be_visible()
        static.close()
    assert not errors and not external, (errors, external)
    return dict(browser=browser.version, timings=timings, page_errors=errors, external_requests=external)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        app = create_app({"DATABASE": str(Path(folder) / "test.sqlite")})
        server = make_server("127.0.0.1", 0, app, threaded=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            browser = pw.chromium.launch(executable_path=args.chromium)
            result = run(browser, app, f"http://127.0.0.1:{server.server_port}", args.output)
            print(json.dumps(result, indent=2))
            (args.output / "motion.json").write_text(json.dumps(result, indent=2))
            browser.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    main()
