"""Comprehensive Browser QA, interactive E2E, WCAG 2.2 AA (axe-core), performance, and final visual capture using Headless Chromium + CDP."""
import base64
import io
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time
from urllib.request import urlopen

from PIL import Image
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from regujaga.datasets import demo_state
from regujaga.engine import solve
from regujaga.operations import record_recovery, recovery
from regujaga.web import create_app, store

OUT = ROOT / "docs" / "ui" / "final"
AXE_PATH = ROOT / "node_modules" / "axe-core" / "axe.min.js"


def detect_chrome() -> str:
    env = os.environ.get("REGUJAGA_CHROMIUM")
    if env and Path(env).exists():
        return env
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
    ]
    for cand in candidates:
        if Path(cand).exists():
            return cand
    for name in ("chromium", "chromium-browser", "google-chrome", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("Chrome/Chromium executable not found. Set REGUJAGA_CHROMIUM.")


class CDPClient:
    """Minimal RFC6455 WebSocket client for Chrome DevTools Protocol (localhost only)."""

    def __init__(self, ws_url: str):
        assert ws_url.startswith("ws://")
        rest = ws_url[5:]
        host_port, path = rest.split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=20)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {host_port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._extra = buf.split(b"\r\n\r\n", 1)[1]
        self._msg_id = 0
        self.console_errors = []
        self.failed_requests = []

    def _recv_exact(self, n: int) -> bytes:
        out = bytearray()
        if self._extra:
            take = min(n, len(self._extra))
            out.extend(self._extra[:take])
            self._extra = self._extra[take:]
        while len(out) < n:
            chunk = self.sock.recv(n - len(out))
            if not chunk:
                raise EOFError("WebSocket closed")
            out.extend(chunk)
        return bytes(out)

    def _recv_frame(self) -> str:
        msg = bytearray()
        while True:
            b1, b2 = self._recv_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            payload = self._recv_exact(length)
            if opcode == 0x8:
                raise EOFError("WebSocket closed by remote")
            if opcode == 0x9:
                self._send_frame(payload, opcode=0xA)
                continue
            msg.extend(payload)
            if fin:
                return msg.decode("utf-8", errors="replace")

    def _send_frame(self, data: bytes, opcode: int = 0x1):
        mask = os.urandom(4)
        header = bytearray([0x80 | opcode])
        n = len(data)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(header) + masked)

    def call(self, method: str, params: dict | None = None) -> dict:
        self._msg_id += 1
        mid = self._msg_id
        self._send_frame(json.dumps({"id": mid, "method": method, "params": params or {}}).encode())
        while True:
            raw = self._recv_frame()
            obj = json.loads(raw)
            if obj.get("id") == mid:
                if "error" in obj:
                    raise RuntimeError(f"CDP error on {method}: {obj['error']}")
                return obj.get("result", {})
            evt = obj.get("method")
            if evt == "Runtime.exceptionThrown":
                desc = obj.get("params", {}).get("exceptionDetails", {}).get("text", "Exception")
                self.console_errors.append(desc)
            elif evt == "Log.entryAdded":
                entry = obj.get("params", {}).get("entry", {})
                if entry.get("level") == "error":
                    self.console_errors.append(f"{entry.get('source')}: {entry.get('text')}")
            elif evt == "Network.loadingFailed":
                p = obj.get("params", {})
                if not p.get("canceled"):
                    self.failed_requests.append(p.get("errorText", "loadingFailed"))

    def eval(self, expr: str):
        res = self.call("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True})
        if "exceptionDetails" in res:
            raise RuntimeError(res["exceptionDetails"])
        return res.get("result", {}).get("value")

    def set_viewport(self, w: int, h: int, mobile: bool = False):
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile},
        )

    def set_file(self, selector: str, file_path: Path):
        doc = self.call("DOM.getDocument", {"depth": -1})
        node = self.call("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": selector})
        if not node.get("nodeId"):
            raise RuntimeError(f"Selector not found for set_file: {selector}")
        self.call("DOM.setFileInputFiles", {"nodeId": node["nodeId"], "files": [str(file_path)]})

    def drag(self, x1: float, y1: float, x2: float, y2: float):
        self.call("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x1, "y": y1, "button": "left", "clickCount": 1, "buttons": 1})
        for step in range(1, 6):
            ix = x1 + (x2 - x1) * (step / 5)
            iy = y1 + (y2 - y1) * (step / 5)
            self.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": ix, "y": iy, "button": "left", "buttons": 1})
            time.sleep(0.02)
        self.call("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x2, "y": y2, "button": "left", "clickCount": 1, "buttons": 0})

    def goto(self, url: str, wait_ms: int = 550):
        self.call("Page.navigate", {"url": url})
        time.sleep(0.35)
        self.eval("document.fonts.ready.then(() => true)")
        time.sleep(wait_ms / 1000.0)

    def screenshot(self, path: Path):
        data = self.call("Page.captureScreenshot", {"format": "png"})["data"]
        path.write_bytes(base64.b64decode(data))

    def run_axe(self, axe_src: str) -> list:
        self.eval(f"if (!window.axe) {{ {axe_src} }}; true;")
        return self.eval("""
            (async () => {
                const res = await axe.run(document, {
                    runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }
                });
                return res.violations.map(v => ({
                    id: v.id,
                    impact: v.impact,
                    help: v.help,
                    count: v.nodes.length,
                    targets: v.nodes.slice(0, 3).map(n => n.target)
                }));
            })()
        """)

    def close(self):
        self.sock.close()


def build_rich_festival_state():
    state = demo_state("festival", 14, 42)
    state["name"] = "Festival Mahasiswa Lestari"
    state["location"] = "Taman Kota Kampus"
    locs = ["Pintu Masuk", "Kuliner & UMKM", "Panggung Utama", "Area Komunitas", "Area Parkir"]
    for idx, pos in enumerate(state["positions"].values()):
        pos["location"] = locs[idx % len(locs)]
    state["assignments"] = solve(state, method="optimized", max_nodes=4000, time_limit=1.0)["assignment"]
    _, preview = recovery(state, {"type": "cancel", "vid": "V002"})
    state = record_recovery(
        state,
        {"type": "cancel", "vid": "V002"},
        preview["plans"]["minimal"]["assignment"],
        "minimal",
        1,
    )
    return state


def launch_browser(chrome_exe: str, user_dir: Path):
    proc = subprocess.Popen(
        [
            chrome_exe,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--remote-debugging-port=0",
            f"--user-data-dir={user_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    port_file = user_dir / "DevToolsActivePort"
    for _ in range(60):
        if port_file.exists():
            break
        time.sleep(0.1)
    port = int(port_file.read_text().splitlines()[0])
    targets = json.loads(urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5).read())
    ws_url = next(t["webSocketDebuggerUrl"] for t in targets if t.get("type") == "page")
    cdp = CDPClient(ws_url)
    for dom in ("Page", "Runtime", "Log", "Network", "DOM"):
        cdp.call(f"{dom}.enable")
    return proc, cdp


def run_qa():
    OUT.mkdir(parents=True, exist_ok=True)
    chrome_exe = detect_chrome()
    axe_src = AXE_PATH.read_text(encoding="utf-8") if AXE_PATH.is_file() else ""
    results = {
        "chrome": chrome_exe,
        "viewport_checks": [],
        "interactive_checks": [],
        "accessibility": [],
        "performance": [],
        "console_errors": [],
        "failed_requests": [],
    }

    with TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db_path = tmp_path / "qa.sqlite3"

        # Prepare valid & corrupt test image files on disk for real file input testing
        valid_avatar_png = tmp_path / "valid-avatar.png"
        Image.new("RGB", (128, 128), (23, 85, 52)).save(valid_avatar_png, format="PNG")
        valid_map_jpg = tmp_path / "valid-map.jpg"
        Image.new("RGB", (1280, 720), (28, 72, 48)).save(valid_map_jpg, format="JPEG", quality=90)
        corrupt_png = tmp_path / "corrupt-avatar.png"
        corrupt_png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"CORRUPT_PAYLOAD" * 8)

        app = create_app({"DATABASE": str(db_path), "CSRF_ENABLED": True})
        with app.app_context():
            eid_langka = store.create_event(demo_state("langka", 8, 42))
            eid_fest = store.create_event(build_rich_festival_state())

        server = make_server("127.0.0.1", 0, app, threaded=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"

        user_dir = tmp_path / "chrome-prof"
        user_dir.mkdir(exist_ok=True)
        proc, cdp = launch_browser(chrome_exe, user_dir)
        try:
            # 1. Command Center 1586x992 (Festival)
            cdp.set_viewport(1586, 992)
            cdp.goto(f"{origin}/e/{eid_fest}/", 850)
            cdp.screenshot(OUT / "command-center.png")

            # Critical sparkline & zone switcher checks
            spark_info = cdp.eval("""({
                hasSpark: Boolean(document.querySelector('.cc-sparkline polyline, .cc-sparkline path')),
                critPoints: document.querySelectorAll('.cc-sparkline circle title').length,
                avatars: document.querySelectorAll('.cc-avatar-stack .rj-avatar').length,
                brokenImgs: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).length
            })""")
            results["interactive_checks"].append({"name": "command_center_metrics", **spark_info})

            for mode in ("density", "need", "coverage"):
                txt = cdp.eval(f"""
                    document.querySelector('[data-zone-mode="{mode}"]').click();
                    ({{
                        mode: "{mode}",
                        metric: document.querySelector('[data-zone-metric]')?.textContent || '',
                        note: document.querySelector('[data-zone-mode-note]')?.textContent || ''
                    }})
                """)
                results["interactive_checks"].append({"name": f"zone_mode_{mode}", **txt})

            # Command Palette Ctrl+K test
            palette_ok = cdp.eval("""
                document.getElementById('find-menu').click();
                const open = document.getElementById('menu-dialog').open;
                document.getElementById('menu-query').value = 'matriks';
                document.getElementById('menu-query').dispatchEvent(new Event('input'));
                const visible = [...document.querySelectorAll('#menu-dialog .menu-list a:not([hidden])')].length;
                document.getElementById('menu-dialog').close();
                ({open, visible});
            """)
            results["interactive_checks"].append({"name": "command_palette", **palette_ok})

            # 2. Dynamic Event Map Editor: drag marker + keyboard move + custom upload + capture + save
            cdp.eval("document.querySelector('[data-map-editor-toggle]').click()")
            time.sleep(0.3)
            cdp.set_file("[data-map-file-input]", valid_map_jpg)
            time.sleep(0.4)
            cdp.screenshot(OUT / "command-center-map-editor.png")

            # Drag first marker + keyboard nudge
            marker_box = cdp.eval("""(() => {
                const m = document.querySelector('[data-zone-marker]');
                const r = m.getBoundingClientRect();
                return {x: r.left + r.width/2, y: r.top + r.height/2, origX: m.dataset.x, origY: m.dataset.y};
            })()""")
            cdp.drag(marker_box["x"], marker_box["y"], marker_box["x"] + 50, marker_box["y"] - 30)
            time.sleep(0.15)
            after_drag = cdp.eval("""(() => {
                const m = document.querySelector('[data-zone-marker]');
                m.focus();
                m.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowRight', bubbles: true}));
                return {x: m.dataset.x, y: m.dataset.y};
            })()""")
            results["interactive_checks"].append({"name": "map_drag_and_keyboard", "before": marker_box, "after": after_drag})

            # Submit map form (with valid custom map + updated marker coordinates)
            cdp.eval("document.querySelector('[data-map-form] button[value=\"save\"]').click()")
            time.sleep(1.2)
            cdp.eval("document.fonts.ready.then(() => true)")
            map_persisted = cdp.eval("""(() => {
                const m = document.querySelector('[data-zone-marker]');
                const img = document.querySelector('[data-map-preview-img]');
                return {x: m.dataset.x, y: m.dataset.y, src: img.getAttribute('src'), naturalWidth: img.naturalWidth};
            })()""")
            results["interactive_checks"].append({"name": "map_saved_and_persisted", **map_persisted})

            # Event switching isolation check (Langka must still use its own preset, NOT Festival's custom map/markers)
            cdp.goto(f"{origin}/e/{eid_langka}/", 750)
            langka_map = cdp.eval("""({
                src: document.querySelector('[data-map-preview-img]')?.getAttribute('src'),
                naturalWidth: document.querySelector('[data-map-preview-img]')?.naturalWidth || 0
            })""")
            results["interactive_checks"].append({"name": "event_isolation_langka_map", **langka_map})
            cdp.screenshot(OUT / "command-center-switched-event.png")

            # Click zone marker on Festival -> navigates to Schedule Board filtered by location
            cdp.goto(f"{origin}/e/{eid_fest}/", 550)
            cdp.eval("document.querySelector('[data-zone-marker]').click()")
            time.sleep(0.6)
            board_from_marker = cdp.eval("({path: location.pathname + location.search, rows: document.querySelectorAll('.lane[data-seat]').length})")
            results["interactive_checks"].append({"name": "marker_click_to_board", **board_from_marker})

            # 3. Volunteer Profile Drawer: open, reject corrupt PNG client-side, upload valid PNG, persist, delete
            cdp.goto(f"{origin}/e/{eid_fest}/volunteers", 550)
            cdp.screenshot(OUT / "volunteers.png")
            cdp.eval("document.querySelector('[data-volunteer-drawer]').click()")
            time.sleep(0.5)
            cdp.screenshot(OUT / "volunteer-profile-drawer.png")

            # Reject corrupt PNG on drawer file input
            cdp.set_file("[data-drawer-file]", corrupt_png)
            time.sleep(0.3)
            corrupt_err = cdp.eval("({err: document.querySelector('[data-drawer-photo-error]')?.textContent || '', disabled: document.querySelector('[data-drawer-save-photo]')?.disabled})")
            results["interactive_checks"].append({"name": "avatar_corrupt_rejected_client", **corrupt_err})

            # Upload valid PNG on drawer file input and submit
            cdp.set_file("[data-drawer-file]", valid_avatar_png)
            time.sleep(0.35)
            cdp.eval("document.querySelector('[data-drawer-save-photo]').click()")
            time.sleep(0.8)
            avatar_saved = cdp.eval("({imgs: [...document.querySelectorAll('.rj-avatar img')].filter(i => i.complete && i.naturalWidth > 0).length})")
            results["interactive_checks"].append({"name": "avatar_uploaded_in_drawer", **avatar_saved})

            # 4. Restart Flask server (re-open same SQLite DB) and verify avatar + custom map + marker persistence!
            server.shutdown()
            thread.join()
            server.server_close()

            restarted_app = create_app({"DATABASE": str(db_path), "CSRF_ENABLED": True})
            server = make_server("127.0.0.1", 0, restarted_app, threaded=True)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            origin = f"http://127.0.0.1:{server.server_port}"

            cdp.goto(f"{origin}/e/{eid_fest}/", 600)
            after_restart = cdp.eval("""({
                x: document.querySelector('[data-zone-marker]')?.dataset.x,
                y: document.querySelector('[data-zone-marker]')?.dataset.y,
                mapSrc: document.querySelector('[data-map-preview-img]')?.getAttribute('src'),
                mapW: document.querySelector('[data-map-preview-img]')?.naturalWidth || 0
            })""")
            results["interactive_checks"].append({"name": "restart_persistence_check", **after_restart})

            # 5. Capture all required pages at 1440x900
            cdp.set_viewport(1440, 900)
            cdp.goto(f"{origin}/panduan?contoh=langka", 750)
            cdp.screenshot(OUT / "welcome.png")

            cdp.goto(f"{origin}/e/{eid_fest}/board?view=timeline", 650)
            cdp.screenshot(OUT / "board-timeline.png")

            cdp.goto(f"{origin}/e/{eid_fest}/board/seat?pid=P001&view=timeline", 500)
            cdp.screenshot(OUT / "bottleneck-seat.png")

            cdp.goto(f"{origin}/e/{eid_langka}/matrix?witness=1", 650)
            cdp.screenshot(OUT / "matrix-witness.png")

            cdp.goto(f"{origin}/e/{eid_langka}/incidents", 500)
            cdp.eval("document.querySelector('[data-ops-form] button.primary').click()")
            time.sleep(1.1)
            cdp.eval("document.fonts.ready.then(() => true)")
            cdp.screenshot(OUT / "incidents-recovery.png")

            cdp.goto(f"{origin}/e/{eid_fest}/planning", 500)
            cdp.eval("document.querySelector('[data-planning-form] button.primary').click()")
            time.sleep(1.4)
            cdp.eval("document.fonts.ready.then(() => true)")
            cdp.screenshot(OUT / "resilience-n1.png")

            cdp.goto(f"{origin}/e/{eid_fest}/planning", 500)
            cdp.eval("document.querySelector('#profil-cadangan button.primary').click()")
            time.sleep(1.4)
            cdp.eval("document.fonts.ready.then(() => true)")
            cdp.screenshot(OUT / "reserve-planning.png")

            cdp.goto(f"{origin}/e/{eid_langka}/lab", 500)
            cdp.eval("document.querySelector('#jejak form button').click()")
            time.sleep(1.0)
            cdp.eval("document.fonts.ready.then(() => true)")
            cdp.screenshot(OUT / "optimization-lab.png")

            cdp.goto(f"{origin}/e/{eid_fest}/simulate", 500)
            cdp.eval("document.querySelector('[data-ops-form] button.primary').click()")
            time.sleep(1.0)
            cdp.eval("document.fonts.ready.then(() => true)")
            cdp.screenshot(OUT / "what-if-simulator.png")

            cdp.goto(f"{origin}/e/{eid_fest}/attendance", 500)
            cdp.screenshot(OUT / "attendance.png")

            cdp.goto(f"{origin}/e/{eid_fest}/reports", 500)
            cdp.screenshot(OUT / "reports.png")

            # 6. Performance metrics on fresh navigation at 1440x900
            for label, route in [
                ("welcome", "/panduan"),
                ("command-center", f"/e/{eid_fest}/"),
                ("board-timeline", f"/e/{eid_fest}/board?view=timeline"),
                ("volunteers", f"/e/{eid_fest}/volunteers"),
                ("matrix", f"/e/{eid_langka}/matrix"),
                ("lab", f"/e/{eid_langka}/lab"),
            ]:
                cdp.goto(f"{origin}{route}", 450)
                perf = cdp.eval("""(() => {
                    const nav = performance.getEntriesByType('navigation')[0];
                    const res = performance.getEntriesByType('resource');
                    const jsBytes = res.filter(r => r.initiatorType === 'script').reduce((a, r) => a + (r.encodedBodySize || 0), 0);
                    const cssBytes = res.filter(r => r.initiatorType === 'link').reduce((a, r) => a + (r.encodedBodySize || 0), 0);
                    const imgBytes = res.filter(r => r.initiatorType === 'img').reduce((a, r) => a + (r.encodedBodySize || 0), 0);
                    return {
                        dcl_ms: nav ? Math.round(nav.domContentLoadedEventEnd) : null,
                        load_ms: nav ? Math.round(nav.loadEventEnd) : null,
                        resources: res.length,
                        js_bytes: jsBytes,
                        css_bytes: cssBytes,
                        img_bytes: imgBytes
                    };
                })()""")
                results["performance"].append({"route": label, **perf})

            # 7. Accessibility (axe-core WCAG 2.2 AA) at 1440x900 and 360x800
            if axe_src:
                axe_routes = [
                    ("welcome", "/panduan"),
                    ("command-center", f"/e/{eid_fest}/"),
                    ("board-timeline", f"/e/{eid_fest}/board?view=timeline"),
                    ("volunteers", f"/e/{eid_fest}/volunteers"),
                    ("matrix", f"/e/{eid_langka}/matrix?witness=1"),
                    ("planning", f"/e/{eid_fest}/planning"),
                    ("incidents", f"/e/{eid_langka}/incidents"),
                    ("lab", f"/e/{eid_langka}/lab"),
                    ("attendance", f"/e/{eid_fest}/attendance"),
                    ("reports", f"/e/{eid_fest}/reports"),
                ]
                for vw, vh, mob in [(1440, 900, False), (360, 800, True)]:
                    cdp.set_viewport(vw, vh, mobile=mob)
                    for label, route in axe_routes:
                        cdp.goto(f"{origin}{route}", 350)
                        violations = cdp.run_axe(axe_src)
                        results["accessibility"].append({
                            "viewport": f"{vw}x{vh}",
                            "route": label,
                            "violation_count": len(violations),
                            "violations": violations,
                        })

            # 8. Multi-viewport layout & broken-image audit across all 7 viewports
            audit_routes = [
                ("/panduan?contoh=langka", "welcome"),
                (f"/e/{eid_fest}/", "command-center"),
                (f"/e/{eid_fest}/board?view=timeline", "board"),
                (f"/e/{eid_fest}/volunteers", "volunteers"),
                (f"/e/{eid_langka}/matrix", "matrix"),
                (f"/e/{eid_fest}/planning", "planning"),
                (f"/e/{eid_langka}/lab", "lab"),
                (f"/e/{eid_fest}/incidents", "incidents"),
            ]
            viewports = [
                (1920, 1080, False),
                (1586, 992, False),
                (1440, 900, False),
                (1280, 800, False),
                (768, 1024, True),
                (390, 844, True),
                (360, 800, True),
            ]
            for vw, vh, mob in viewports:
                cdp.set_viewport(vw, vh, mobile=mob)
                for route, label in audit_routes:
                    cdp.goto(f"{origin}{route}", 340)
                    metrics = cdp.eval("""({
                        sw: document.documentElement.scrollWidth,
                        cw: document.documentElement.clientWidth,
                        brokenImgs: [...document.images].filter(i => {
                            if (i.hidden || i.closest('[hidden], dialog:not([open])')) return false;
                            return !i.complete || i.naturalWidth === 0;
                        }).length,
                        h1Count: document.querySelectorAll('.workspace h1, main h1').length
                    })""")
                    results["viewport_checks"].append({
                        "viewport": f"{vw}x{vh}",
                        "route": label,
                        "overflow": metrics["sw"] > metrics["cw"] + 1,
                        "scrollWidth": metrics["sw"],
                        "clientWidth": metrics["cw"],
                        "brokenImgs": metrics["brokenImgs"],
                        "h1Count": metrics["h1Count"],
                    })
                    if vw == 390 and label in ("command-center", "welcome", "board"):
                        cdp.screenshot(OUT / f"mobile-{label}.png")

            # 9. Mobile drawer + Reduced motion toggle check
            cdp.set_viewport(390, 844, mobile=True)
            cdp.goto(f"{origin}/e/{eid_fest}/", 400)
            drawer_ok = cdp.eval("""
                document.getElementById('toggle-nav').click();
                const opened = document.getElementById('sidebar').classList.contains('open');
                document.querySelector('[data-motion-toggle]').click();
                const mode = document.documentElement.dataset.motion;
                document.getElementById('close-nav').click();
                ({opened, mode});
            """)
            results["interactive_checks"].append({"name": "mobile_drawer_and_reduced_motion", **drawer_ok})

            results["console_errors"] = cdp.console_errors
            results["failed_requests"] = cdp.failed_requests
            cdp.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            server.shutdown()
            thread.join()
            server.server_close()

    (OUT / "qa-results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    overflows = [c for c in results["viewport_checks"] if c["overflow"]]
    broken = [c for c in results["viewport_checks"] if c["brokenImgs"]]
    bad_h1 = [c for c in results["viewport_checks"] if c["h1Count"] != 1]
    axe_hits = [a for a in results["accessibility"] if a["violation_count"] > 0]
    print(
        f"ViewportChecks: {len(results['viewport_checks'])}, Overflows: {len(overflows)}, "
        f"BrokenImgs: {len(broken)}, BadH1: {len(bad_h1)}, "
        f"AxePagesWithViolations: {len(axe_hits)}/{len(results['accessibility'])}, "
        f"ConsoleErrs: {len(results['console_errors'])}, FailedReqs: {len(results['failed_requests'])}"
    )
    if overflows:
        print("OVERFLOWS:", overflows)
    if axe_hits:
        print("AXE VIOLATIONS:", json.dumps(axe_hits, indent=2))
    if results["console_errors"] or results["failed_requests"]:
        print("ERRORS:", results["console_errors"], results["failed_requests"])


if __name__ == "__main__":
    run_qa()
