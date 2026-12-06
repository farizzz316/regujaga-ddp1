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


def run(browser, app, origin, output, record=False):
    errors, external, timings = [], [], []
    context = browser.new_context(viewport={"width": 1366, "height": 768},
                                  record_video_dir=str(output) if record else None)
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
    expect(page.locator("h1 .split-line-mask").first).to_be_visible()
    page.wait_for_function("document.documentElement.classList.contains('lenis')")
    page.evaluate("document.fonts.ready")
    page.wait_for_function("window.lab.lcp !== null")
    timings.append(dict(view="panduan", **page.evaluate("window.lab")))
    page.get_by_role("radio", name="Kursi 2").check()
    expect(page.get_by_role("radio", name="Kursi 2")).to_be_checked()
    page.get_by_role("link", name="Hitung contoh pemulihan").click()
    page.get_by_role("button", name="Deteksi").click()
    expect(page.get_by_role("heading", name="Setelah Bima batal")).to_be_visible()
    page.get_by_role("button", name="Pulihkan").click()
    expect(page.get_by_role("heading", name="Usulan pemulihan")).to_be_visible()
    page.screenshot(path=str(output / "welcome-scroll.png"))
    page.emulate_media(reduced_motion="reduce")
    expect(page.locator(".split-line-mask")).to_have_count(0)
    page.wait_for_function("!document.documentElement.classList.contains('lenis')")
    with app.app_context():
        assert not store.list_events()
    page.get_by_role("button", name="Buat acara demo").click()
    base = page.url
    with app.app_context():
        assert len(store.list_events()) == 1
    page.emulate_media(reduced_motion="no-preference")
    page.reload()
    expect(page.locator(".coverage-figure [data-target]")).to_have_attribute("data-target", "60.0")
    page.wait_for_function("window.lab.lcp !== null")
    timings.append(dict(view="pusat operasi", **page.evaluate("window.lab")))
    page.get_by_role("button", name="Ciutkan bilah samping").click()
    page.reload()
    expect(page.get_by_role("button", name="Perluas bilah samping")).to_have_attribute("aria-expanded", "false")
    page.get_by_role("button", name="Perluas bilah samping").click()
    page.get_by_role("link", name="Buka jadwal sesi 08:00–09:30").click()
    expect(page.locator(".shift-block")).to_have_count(4)
    highlight = page.get_by_role("combobox", name="Sorot waktu bersamaan")
    highlight.select_option(index=1)
    expect(page.locator(".lane.pivot")).to_have_count(1)
    expect(page.locator(".overlap-tools output")).to_contain_text("3 posisi lain")
    highlight.select_option("")
    expect(page.locator(".lane.overlap")).to_have_count(0)
    page.locator(".shift-block").first.click()
    page.get_by_role("link", name="Kembali ke papan jadwal").click()
    expect(page.get_by_role("combobox", name="Sesi", exact=True)).to_have_value("08:00–09:30")
    page.locator(".time-range summary").click()
    page.get_by_label("Mulai", exact=True).fill("08:30")
    page.get_by_label("Sampai", exact=True).fill("09:30")
    page.get_by_role("button", name="Tampilkan", exact=True).click()
    expect(page.locator(".shift-block")).to_have_count(4)
    page.locator(".shift-block").first.click()
    page.get_by_role("link", name="Kembali ke papan jadwal").click()
    expect(page.get_by_label("Mulai", exact=True)).to_have_value("08:30")
    page.goto(base + "matrix")
    page.locator("#bukti-matching summary").click()
    graph = page.locator("[data-graph-seat]")
    graph.select_option(index=1)
    assert page.locator("line.is-dimmed").count() > 0
    graph.select_option("")
    expect(page.locator("line.is-dimmed")).to_have_count(0)
    page.goto(base + "lab")
    page.get_by_role("button", name="Jalankan jejak").click()
    page.get_by_role("button", name="Langkah 3 ·", exact=False).click()
    expect(page.locator("[data-step-index]")).to_have_value("3")
    page.get_by_role("button", name="Ke awal").click()
    expect(page.locator("[data-step-index]")).to_have_value("1")
    page.get_by_label("Tempo").select_option(label="Cepat")
    page.get_by_role("button", name="Putar jejak").click()
    expect(page.locator("[data-step-index]")).to_have_value("2", timeout=5000)
    page.get_by_role("button", name="Jeda jejak").click()
    expect(page.locator("[data-play]")).to_have_attribute("aria-pressed", "false")
    page.goto(base + "planning")
    page.get_by_role("button", name="Uji ketahanan N−1").click()
    scenario = page.locator("[data-scenario-link]").first
    row = page.locator(scenario.get_attribute("href"))
    page.locator("[data-outcome-filter]").select_option("unattempted")
    scenario.click()
    expect(row).to_be_visible()
    expect(row).to_be_focused()
    page.locator("[name=vid]").select_option("V001")
    page.locator("[name=reserve_vid]").select_option("V001")
    page.get_by_role("button", name="Bandingkan cadangan").click()
    expect(page.locator("#hasil-cadangan")).to_contain_text("Interpretasi")
    page.goto(base + "incidents")
    page.locator("[name=vid]").select_option("V001")
    page.get_by_role("button", name="Bandingkan rencana").click()
    page.locator("[data-recovery-choice]").select_option("global")
    expect(page.locator("[data-recovery-impact]")).to_contain_text("Penjadwalan global")
    page.locator("[data-plan-detail]").first.click()
    expect(page.locator("#rincian-minimal")).to_have_attribute("open", "")
    replay = page.locator("#rincian-minimal [data-replay]")
    expect(replay.locator("[data-step-count]")).to_contain_text("1")
    if replay.locator(".replay-step").count() > 1:
        replay.locator("[data-next]").click()
        expect(replay.locator("[data-step-count]")).to_contain_text("Perubahan 2")
        replay.locator("[data-prev]").click()
        replay.locator("[data-run]").click()
        expect(replay.locator("[data-run]")).to_have_text("Jeda")
        replay.locator("[data-run]").click()
    expect(page.locator("#rincian-minimal .exchange-map a.current")).to_have_count(1)
    replay.locator("[data-all]").click()
    expect(page.locator("#rincian-minimal .exchange-map a.current")).to_have_count(0)
    expect(replay.locator(".replay-step").first).to_be_visible()
    page.screenshot(path=str(output / "handover.png"))
    context.close()

    # Both animation-bundle failure and fully script-free operation preserve native actions.
    for mode in ("blocked", "no-js"):
        static = browser.new_context(java_script_enabled=mode != "no-js", viewport={"width": 360, "height": 800})
        if mode == "blocked":
            static.route("**/static/motion/**", lambda r: r.abort())
        tab = static.new_page()
        tab.goto(origin + "/panduan")
        expect(tab.get_by_role("heading", level=1)).to_have_text("Jika satu relawan batal hadir?")
        tab.get_by_role("link", name="Buka ruang acara").click()
        tab.get_by_role("link", name="Buka acara", exact=True).first.click()
        expect(tab.get_by_role("heading", name="Keterampilan Langka")).to_be_visible()
        tab.get_by_text("Navigasi halaman", exact=True).click()
        tab.locator(".fallback-menu").get_by_role("link", name="Papan jadwal").click()
        expect(tab.get_by_role("heading", name="Papan jadwal")).to_be_visible()
        static.close()
    assert not errors and not external, (errors, external)
    return dict(browser=browser.version, timings=timings, page_errors=errors, external_requests=external)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium")
    parser.add_argument("--record", action="store_true")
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
            result = run(browser, app, f"http://127.0.0.1:{server.server_port}", args.output, args.record)
            print(json.dumps(result, indent=2))
            (args.output / "motion.json").write_text(json.dumps(result, indent=2))
            browser.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    main()
