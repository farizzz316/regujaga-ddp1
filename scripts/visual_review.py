"""Audit render antarmuka pada data sintetis. Playwright dan axe-core (opsional)."""
import argparse
import json
import logging
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.datasets import demo_state
from regujaga.web import create_app, store

PAGES = {"dashboard": "", "agenda": "board?view=timeline", "seat": "board/seat?pid=P001",
         "capacity": "matrix", "people": "volunteers", "shifts": "positions", "settings": "settings",
         "import": "import", "history": "history", "reports": "reports", "backup": "backup",
         "attendance": "attendance", "lab": "lab", "simulation": "simulate", "incidents": "incidents",
         "planning": "planning", "events": "/events", "welcome": "/panduan",
         "person-form": "volunteers?new=1", "shift-form": "positions?new=1",
         "profile": "volunteers?profile=V001", "empty-search": "board?q=TanpaKecocokan"}
VIEWPORTS = {360: 800, 390: 844, 768: 1024, 1024: 768, 1366: 768, 1440: 900, 1920: 1080}
CAPTURES = {"welcome", "dashboard", "agenda", "n1", "recovery", "graph"}
AXE_PAGES = {"welcome", "dashboard", "agenda", "n1", "recovery", "people", "import", "lab", "attendance", "csv", "person-form", "shift-form", "graph"}


def audit(page, name, width, args, results):
    page.evaluate("document.fonts.ready")
    overflow = page.evaluate("Math.max(0,document.documentElement.scrollWidth-innerWidth)")
    row = dict(view=name, width=width, height=page.viewport_size["height"], overflow=overflow, headings=page.locator("main h1").count())
    if name == "dashboard":
        row["dom_ready_ms"] = page.evaluate("performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd")
    if name in CAPTURES and (width == 1440 or (width == 360 and name in {"welcome", "dashboard"})):
        page.screenshot(path=str(args.output / f"{name}-{width}.png"), animations="disabled")
    if args.axe and name in AXE_PAGES and width in (360, 1440):
        page.add_script_tag(path=str(args.axe))
        row["violations"] = page.evaluate("""async () => {
          const result = await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});
          return result.violations.map(v => ({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}));
        }""")
    results.append(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chromium")
    parser.add_argument("--axe", type=Path, help="Path lokal ke axe.min.js untuk audit otomatis.")
    parser.add_argument("--widths", type=int, nargs="+", default=list(VIEWPORTS))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results, errors = [], []
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        app = create_app({"DATABASE": str(Path(tmp) / "visual.sqlite")})
        with app.app_context():
            eid = store.create_event(demo_state("langka", 8, 42))
        server = make_server("127.0.0.1", 0, app, threaded=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            origin = f"http://127.0.0.1:{server.server_port}"
            base = f"{origin}/e/{eid}/"
            browser = pw.chromium.launch(executable_path=args.chromium)
            page = browser.new_page(reduced_motion="reduce")
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(f"{msg.location.get('url', '')}: {msg.text}") if msg.type == "error" else None)
            for width in args.widths:
                page.set_viewport_size({"width": width, "height": VIEWPORTS.get(width, 900)})
                for name, route in PAGES.items():
                    response = page.goto(origin + route if route.startswith("/") else base + route)
                    if not response.ok:
                        raise RuntimeError(f"{route}: HTTP {response.status}")
                    audit(page, name, width, args, results)
                page.goto(base + "matrix")
                detail = page.locator("#bottleneck details")
                graph = page.locator("#bukti-matching details")
                witness = graph if graph.count() else detail.first
                witness.locator("summary").click()
                witness.evaluate("el => el.scrollIntoView({block: 'center'})")
                audit(page, "graph", width, args, results)
                page.goto(base + "import")
                fmt = page.locator("[data-format-choice] select")
                if fmt.count():
                    fmt.select_option("csv")
                audit(page, "csv", width, args, results)
                page.goto(base + "planning")
                page.get_by_role("button", name="Uji ketahanan N−1").click()
                page.locator("#hasil-n1").wait_for()
                page.locator("#hasil-n1").evaluate("el=>el.scrollIntoView()")
                audit(page, "n1", width, args, results)
                page.goto(base + "incidents")
                page.locator('[name=vid]').select_option("V001")
                page.get_by_role("button", name="Bandingkan rencana").click()
                page.get_by_role("button", name="Setujui dan terapkan").wait_for()
                audit(page, "recovery", width, args, results)
            browser.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()
    (args.output / "results.json").write_text(json.dumps({"views": results, "js_errors": errors}, indent=2))
    issues = [row for row in results if row["overflow"] or row["headings"] != 1 or row.get("violations")]
    print(f"{len(results)} tampilan, {len(issues)} tampilan dengan temuan, {len(errors)} error JS.")
    return bool(issues or errors)


if __name__ == "__main__":
    sys.exit(main())
