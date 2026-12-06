"""Capture ten review states from a checkout, using only a temporary synthetic event."""
import argparse
import json
import logging
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server


def measure(browser, origin, routes, output):
    """Three cold Chromium contexts per route. These are lab samples."""
    rows = []
    for name, route in routes:
        for run in range(3):
            context = browser.new_context(viewport={"width": 1440, "height": 900})
            context.add_init_script("""
                window.vitals = {lcp: null, cls: 0};
                new PerformanceObserver(list => {
                  for (const e of list.getEntries()) window.vitals.lcp = e.startTime;
                }).observe({type: 'largest-contentful-paint', buffered: true});
                new PerformanceObserver(list => {
                  for (const e of list.getEntries()) if (!e.hadRecentInput) window.vitals.cls += e.value;
                }).observe({type: 'layout-shift', buffered: true});
            """)
            page = context.new_page()
            page.goto(origin + route)
            page.evaluate("document.fonts.ready")
            page.wait_for_function("window.vitals.lcp !== null")
            page.wait_for_timeout(1500)  # fixed sampling window after first reported LCP
            sample = page.evaluate("""() => ({...window.vitals,
              asset_bytes: performance.getEntriesByType('resource').reduce((n, e) => n + e.encodedBodySize, 0)})""")
            rows.append(dict(view=name, run=run + 1, **sample))
            context.close()
    (output / "timings.json").write_text(json.dumps(rows, indent=2))


def capture(checkout, output, chromium, timings_only=False):
    sys.path.insert(0, str(checkout.resolve() / "src"))
    from regujaga.datasets import demo_state
    from regujaga.web import create_app, store
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        app = create_app({"DATABASE": str(Path(folder) / "qa.sqlite")})
        with app.app_context():
            eid = store.create_event(demo_state("langka", 8, 42))
        server = make_server("127.0.0.1", 0, app, threaded=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            browser = pw.chromium.launch(executable_path=chromium)
            page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            origin = f"http://127.0.0.1:{server.server_port}"
            base = f"{origin}/e/{eid}/"
            def shot(name):
                page.evaluate("document.fonts.ready")
                page.screenshot(path=str(output / f"{name}.png"), animations="disabled")
            intro = any(rule.rule == "/panduan" for rule in app.url_map.iter_rules())
            if timings_only:
                measure(browser, origin, [("welcome", "/panduan" if intro else "/events"),
                                           ("dashboard", f"/e/{eid}/")], output)
                browser.close()
                return
            for name, route in [("welcome", origin + ("/panduan" if intro else "/events")),
                                ("dashboard", base), ("volunteers", base + "volunteers"), ("board", base + "board?view=timeline")]:
                assert page.goto(route).ok
                shot(name)
            page.goto(base + "planning")
            page.get_by_role("button", name="Uji ketahanan N−1").click()
            page.locator("#hasil-n1").evaluate("el=>el.scrollIntoView()")
            shot("resilience")
            page.locator("[name=vid]").select_option("V001")
            page.locator("[name=reserve_vid]").select_option("V001")
            page.get_by_role("button", name="Bandingkan cadangan").click()
            page.locator("#hasil-cadangan").evaluate("el=>el.scrollIntoView()")
            shot("reserves")
            page.goto(base + "matrix")
            details = page.locator("#bukti-matching details")
            details.locator("summary").click()
            details.evaluate("el=>el.scrollIntoView()")
            shot("graph")
            page.goto(base + "incidents")
            page.locator("[name=vid]").select_option("V001")
            page.get_by_role("button", name="Bandingkan rencana").click()
            page.locator(".handover-chain").first.evaluate("el=>{el.closest('details').open=true;el.scrollIntoView({block:'center'})}")
            shot("recovery")
            page.goto(base + "lab")
            page.get_by_role("button", name="Jalankan jejak").click()
            page.locator("#jejak").evaluate("el=>el.scrollIntoView()")
            shot("lab")
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(base)
            shot("mobile")
            browser.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chromium", default=None)
    parser.add_argument("--timings-only", action="store_true")
    args = parser.parse_args()
    capture(args.checkout, args.output, args.chromium, args.timings_only)
