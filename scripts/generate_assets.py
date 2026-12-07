"""Generate bespoke Organic Intelligence raster illustrations locally via Chromium Canvas2D."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ASSETS_DIR = Path(__file__).resolve().parents[1] / "src" / "regujaga" / "web" / "static" / "assets"
CHROMIUM = r"C:\Users\User\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"

CANOPY_HTML = """<!doctype html>
<html><body style="margin:0;background:#0C2B1D;">
<canvas id="c" width="1280" height="460"></canvas>
<script>
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const W = cv.width, H = cv.height;

let seed = 314159;
function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
function rand(a, b) { return a + rnd() * (b - a); }

const bg = ctx.createRadialGradient(W * 0.78, H * 0.14, 20, W * 0.65, H * 0.45, W * 0.85);
bg.addColorStop(0, '#5a8a3a');
bg.addColorStop(0.28, '#28543a');
bg.addColorStop(0.65, '#133724');
bg.addColorStop(1, '#092216');
ctx.fillStyle = bg;
ctx.fillRect(0, 0, W, H);

ctx.save();
ctx.globalCompositeOperation = 'screen';
for (let i = 0; i < 11; i++) {
  const xTop = rand(W * 0.40, W * 1.05);
  const xBot = xTop - rand(180, 440);
  const g = ctx.createLinearGradient(xTop, 0, xBot, H);
  g.addColorStop(0, `rgba(222, 248, 138, ${rand(0.08, 0.16)})`);
  g.addColorStop(0.55, `rgba(185, 230, 50, ${rand(0.03, 0.07)})`);
  g.addColorStop(1, 'rgba(185, 230, 50, 0)');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(xTop - rand(25, 70), 0);
  ctx.lineTo(xTop + rand(25, 70), 0);
  ctx.lineTo(xBot + rand(70, 150), H);
  ctx.lineTo(xBot - rand(70, 150), H);
  ctx.closePath();
  ctx.fill();
}
ctx.restore();

function drawLeaf(x, y, len, wid, angle, color, alpha, veinColor) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angle);
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.bezierCurveTo(len * 0.3, -wid, len * 0.72, -wid * 0.85, len, 0);
  ctx.bezierCurveTo(len * 0.72, wid * 0.85, len * 0.3, wid, 0, 0);
  ctx.fill();
  if (veinColor) {
    ctx.strokeStyle = veinColor;
    ctx.lineWidth = Math.max(0.6, len * 0.022);
    ctx.beginPath();
    ctx.moveTo(len * 0.08, 0);
    ctx.quadraticCurveTo(len * 0.5, -wid * 0.05, len * 0.9, 0);
    ctx.stroke();
  }
  ctx.restore();
}

function drawBranchCluster(cx, cy, count, radius, palette, baseAlpha, scale) {
  for (let i = 0; i < count; i++) {
    const a = rand(0, Math.PI * 2);
    const r = Math.sqrt(rnd()) * radius;
    const lx = cx + Math.cos(a) * r;
    const ly = cy + Math.sin(a) * r * 0.72;
    const len = rand(26, 62) * scale;
    const wid = len * rand(0.28, 0.44);
    const rot = a + rand(-0.65, 0.65);
    const col = palette[Math.floor(rnd() * palette.length)];
    drawLeaf(lx, ly, len, wid, rot, col, rand(baseAlpha * 0.7, baseAlpha), 'rgba(245,242,232,0.12)');
  }
}

const deepPalette = ['#0b2619', '#0f3120', '#163d28', '#1d4930'];
for (let i = 0; i < 40; i++) {
  const x = rand(-40, W + 40), y = rand(-30, H + 30);
  const r = rand(40, 120);
  const g = ctx.createRadialGradient(x, y, 4, x, y, r);
  g.addColorStop(0, deepPalette[i % deepPalette.length]);
  g.addColorStop(1, 'rgba(12, 43, 29, 0)');
  ctx.globalAlpha = 0.74;
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
}
ctx.globalAlpha = 1;

const midPalette = ['#133925', '#1b4a30', '#245838', '#2e653d', '#3a7141'];
for (let i = 0; i < 28; i++) {
  drawBranchCluster(rand(0, W), rand(0, H), 28, rand(75, 130), midPalette, 0.74, rand(0.85, 1.3));
}

const litPalette = ['#3f743b', '#55873c', '#6e9d40', '#8bb649', '#b0d55e'];
for (let i = 0; i < 25; i++) {
  const cx = rand(W * 0.34, W * 1.02);
  const cy = rand(-20, H * 0.85);
  drawBranchCluster(cx, cy, 22, rand(55, 105), litPalette, 0.68, rand(0.75, 1.15));
}

for (let i = 0; i < 105; i++) {
  const x = rand(W * 0.45, W + 20);
  const y = rand(-10, H * 0.78);
  const len = rand(34, 82);
  const isHot = rnd() > 0.55 && x > W * 0.64 && y < H * 0.58;
  const col = isHot ? '#c7e96d' : (rnd() > 0.4 ? '#4b7e3c' : '#1b472f');
  drawLeaf(x, y, len, len * 0.34, rand(1.7, 3.3), col, isHot ? 0.55 : 0.78, 'rgba(255,255,235,0.18)');
}

ctx.save();
ctx.globalCompositeOperation = 'screen';
for (let i = 0; i < 45; i++) {
  const x = rand(W * 0.40, W * 0.98);
  const y = rand(10, H * 0.80);
  const r = rand(4, 24);
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(226, 248, 150, ${rand(0.18, 0.42)})`);
  g.addColorStop(1, 'rgba(212, 244, 122, 0)');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
}
ctx.restore();

const leftFade = ctx.createLinearGradient(0, 0, W * 0.36, 0);
leftFade.addColorStop(0, 'rgba(10, 34, 22, 0.82)');
leftFade.addColorStop(1, 'rgba(10, 34, 22, 0)');
ctx.fillStyle = leftFade;
ctx.fillRect(0, 0, W, H);
</script></body></html>"""

VENUE_HTML = """<!doctype html>
<html><body style="margin:0;background:#103221;">
<canvas id="v" width="1280" height="720"></canvas>
<script>
const cv = document.getElementById('v');
const ctx = cv.getContext('2d');
const W = cv.width, H = cv.height;

let seed = 774411;
function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
function rand(a, b) { return a + rnd() * (b - a); }

// 1. Rich meadow turf & forest border
const ground = ctx.createRadialGradient(W * 0.52, H * 0.46, 50, W * 0.52, H * 0.48, W * 0.72);
ground.addColorStop(0, '#6a9448');
ground.addColorStop(0.38, '#4a753a');
ground.addColorStop(0.72, '#244e2e');
ground.addColorStop(1, '#0e2b1d');
ctx.fillStyle = ground;
ctx.fillRect(0, 0, W, H);

// Subtle lawn mowing texture & sunlit meadow clearings
ctx.save();
ctx.strokeStyle = 'rgba(180, 220, 100, 0.05)';
ctx.lineWidth = 18;
for (let i = -H; i < W + H; i += 38) {
  ctx.beginPath();
  ctx.moveTo(i, 0);
  ctx.lineTo(i - H * 0.75, H);
  ctx.stroke();
}
ctx.restore();

for (let i = 0; i < 24; i++) {
  const x = rand(W * 0.14, W * 0.86);
  const y = rand(H * 0.16, H * 0.86);
  const rx = rand(85, 220), ry = rx * rand(0.45, 0.65);
  const g = ctx.createRadialGradient(x, y, 8, x, y, rx);
  g.addColorStop(0, i % 2 === 0 ? 'rgba(165, 210, 84, 0.24)' : 'rgba(105, 152, 66, 0.22)');
  g.addColorStop(1, 'rgba(67, 110, 56, 0)');
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rand(-0.25, 0.25));
  ctx.scale(1, ry / rx);
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(0, 0, rx, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

// 2. Botanical pond / reflecting basin in left-foreground garden
ctx.save();
ctx.translate(215, 595);
ctx.rotate(-0.18);
ctx.scale(1, 0.56);
const pondRim = ctx.createRadialGradient(0, 0, 58, 0, 0, 96);
pondRim.addColorStop(0, '#143d32');
pondRim.addColorStop(0.75, '#1d5544');
pondRim.addColorStop(0.92, '#7d8f72');
pondRim.addColorStop(1, '#365839');
ctx.fillStyle = pondRim;
ctx.beginPath(); ctx.arc(0, 0, 96, 0, Math.PI * 2); ctx.fill();
ctx.strokeStyle = 'rgba(212, 244, 122, 0.28)';
ctx.lineWidth = 2;
ctx.beginPath(); ctx.arc(-10, -8, 52, 0.4, 2.3); ctx.stroke();
ctx.restore();

// 3. Organic full-bleed walkways & stone courtyard plazas
function strokePath(drawFn, width, color) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.lineWidth = width;
  ctx.strokeStyle = color;
  ctx.beginPath();
  drawFn();
  ctx.stroke();
  ctx.restore();
}

const roads = [
  // Main South-West Entrance to Central Plaza to North-East
  () => { ctx.moveTo(-40, 740); ctx.bezierCurveTo(220, 610, 420, 505, 625, 445); ctx.bezierCurveTo(840, 382, 1080, 460, 1340, 590); },
  // North-West Grove to Central Plaza to South-East Arrival
  () => { ctx.moveTo(-30, 190); ctx.bezierCurveTo(250, 270, 440, 360, 625, 445); ctx.bezierCurveTo(790, 520, 880, 630, 960, 760); },
  // Plaza loop north around Main Stage (seamlessly joins NW and NE avenues)
  () => { ctx.moveTo(395, 345); ctx.bezierCurveTo(465, 250, 785, 250, 860, 355); },
  // East culinary promenade
  () => { ctx.moveTo(625, 445); ctx.bezierCurveTo(790, 385, 960, 290, 1320, 220); }
];
for (const r of roads) strokePath(r, 40, 'rgba(13, 36, 22, 0.28)');
for (const r of roads) strokePath(r, 34, '#c0b89f');
for (const r of roads) strokePath(r, 27, '#eae4d4');
for (const r of roads) strokePath(r, 12, 'rgba(255, 252, 244, 0.55)');

// Timber boardwalk footbridge over the reflecting pond
ctx.save();
ctx.translate(215, 595);
ctx.rotate(-0.49);
ctx.fillStyle = '#6f5138';
ctx.fillRect(-52, -17, 104, 34);
ctx.strokeStyle = '#9c7858';
ctx.lineWidth = 2;
for (let px = -46; px <= 46; px += 10) {
  ctx.beginPath(); ctx.moveTo(px, -16); ctx.lineTo(px, 16); ctx.stroke();
}
ctx.strokeStyle = '#d9ccb2';
ctx.lineWidth = 2.2;
ctx.beginPath(); ctx.moveTo(-52, -17); ctx.lineTo(52, -17); ctx.stroke();
ctx.beginPath(); ctx.moveTo(-52, 17); ctx.lineTo(52, 17); ctx.stroke();
ctx.restore();

// Paved stone arrival terrace at bottom-right (Parking / Entry zone)
ctx.save();
ctx.translate(1075, 595);
ctx.rotate(-0.22);
ctx.fillStyle = 'rgba(14, 38, 24, 0.25)';
ctx.beginPath(); ctx.roundRect(-130, -68, 260, 144, 24); ctx.fill();
const padGrad = ctx.createLinearGradient(-120, -65, 120, 65);
padGrad.addColorStop(0, '#dad3be');
padGrad.addColorStop(1, '#bcb39a');
ctx.fillStyle = padGrad;
ctx.beginPath(); ctx.roundRect(-124, -64, 248, 134, 20); ctx.fill();
ctx.strokeStyle = 'rgba(255, 252, 244, 0.45)';
ctx.lineWidth = 2;
for (let bx = -92; bx <= 92; bx += 36) {
  ctx.beginPath(); ctx.moveTo(bx, -52); ctx.lineTo(bx, -16); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(bx, 18); ctx.lineTo(bx, 54); ctx.stroke();
}
ctx.restore();

// Central amphitheater lawn & courtyard plaza
function drawPlaza(cx, cy, rx, ry) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(1, ry / rx);
  // Outer manicured hedge ring
  ctx.fillStyle = '#2a5a34';
  ctx.beginPath(); ctx.arc(0, 0, rx + 12, 0, Math.PI * 2); ctx.fill();
  const pg = ctx.createRadialGradient(-rx * 0.25, -rx * 0.25, 10, 0, 0, rx);
  pg.addColorStop(0, '#f5f1e4');
  pg.addColorStop(0.75, '#dfd8c2');
  pg.addColorStop(1, '#b8b098');
  ctx.fillStyle = pg;
  ctx.beginPath(); ctx.arc(0, 0, rx, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = 'rgba(120, 112, 88, 0.28)';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(0, 0, rx * 0.7, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 0, rx * 0.4, 0, Math.PI * 2); ctx.stroke();
  ctx.restore();
}
drawPlaza(625, 445, 124, 68);

// 4. Detailed Isometric Stage Pavilion & Canopy Tents (placed cleanly beside paths)
function drawCanopyTent(cx, cy, s, accent = '#b3a45b') {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(s, s);
  // Ground shadow
  ctx.fillStyle = 'rgba(9, 28, 17, 0.36)';
  ctx.beginPath();
  ctx.moveTo(-48, 10); ctx.lineTo(-8, 30); ctx.lineTo(38, 14); ctx.lineTo(-2, -6); ctx.closePath();
  ctx.fill();
  // Warm interior glow peeking out
  ctx.fillStyle = '#ded8c6';
  ctx.beginPath();
  ctx.moveTo(-36, 4); ctx.lineTo(0, 22); ctx.lineTo(0, 2); ctx.lineTo(-36, -14); ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#c2baa6';
  ctx.beginPath();
  ctx.moveTo(0, 22); ctx.lineTo(36, 4); ctx.lineTo(36, -14); ctx.lineTo(0, 2); ctx.closePath();
  ctx.fill();
  // Doorway warm light
  ctx.fillStyle = '#e7b95c';
  ctx.beginPath();
  ctx.moveTo(-14, 15); ctx.lineTo(-4, 20); ctx.lineTo(-4, 4); ctx.lineTo(-14, -1); ctx.closePath();
  ctx.fill();
  // Crisp roof facets
  ctx.fillStyle = '#f8f5ec';
  ctx.beginPath(); ctx.moveTo(0, -36); ctx.lineTo(-42, -13); ctx.lineTo(0, 4); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.beginPath(); ctx.moveTo(0, -36); ctx.lineTo(42, -13); ctx.lineTo(0, 4); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#e6e0ce';
  ctx.beginPath(); ctx.moveTo(0, -36); ctx.lineTo(-42, -13); ctx.lineTo(0, -25); ctx.closePath(); ctx.fill();
  // Roof ridge trim & finial
  ctx.strokeStyle = 'rgba(130, 122, 98, 0.35)';
  ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(0, -36); ctx.lineTo(0, 4); ctx.stroke();
  ctx.fillStyle = accent;
  ctx.beginPath(); ctx.arc(0, -37, 3, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

function drawMainStage(cx, cy, s) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(s, s);
  ctx.fillStyle = 'rgba(8, 24, 15, 0.44)';
  ctx.beginPath();
  ctx.moveTo(-98, 20); ctx.lineTo(-16, 62); ctx.lineTo(84, 22); ctx.lineTo(-4, -18); ctx.closePath();
  ctx.fill();
  // Timber deck
  ctx.fillStyle = '#5c432f';
  ctx.beginPath();
  ctx.moveTo(-74, 8); ctx.lineTo(0, 44); ctx.lineTo(74, 8); ctx.lineTo(74, -4); ctx.lineTo(0, 32); ctx.lineTo(-74, -4); ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#8d694b';
  ctx.beginPath();
  ctx.moveTo(-74, -4); ctx.lineTo(0, 32); ctx.lineTo(74, -4); ctx.lineTo(0, -36); ctx.closePath();
  ctx.fill();
  // Acoustic backdrop
  ctx.fillStyle = '#1b2620';
  ctx.beginPath();
  ctx.moveTo(-54, -12); ctx.lineTo(0, -37); ctx.lineTo(54, -12); ctx.lineTo(54, -48); ctx.lineTo(0, -70); ctx.lineTo(-54, -48); ctx.closePath();
  ctx.fill();
  // Stage lighting glow
  const glow = ctx.createRadialGradient(0, -26, 4, 0, -26, 58);
  glow.addColorStop(0, 'rgba(255, 224, 134, 0.85)');
  glow.addColorStop(0.5, 'rgba(185, 230, 50, 0.25)');
  glow.addColorStop(1, 'rgba(27, 38, 32, 0)');
  ctx.fillStyle = glow;
  ctx.fillRect(-56, -68, 112, 74);
  // Columns
  ctx.strokeStyle = '#dfd0b3';
  ctx.lineWidth = 3.5;
  for (const [px, py1, py2] of [[-64, -6, -48], [64, -6, -48], [0, 28, -24]]) {
    ctx.beginPath(); ctx.moveTo(px, py1); ctx.lineTo(px, py2); ctx.stroke();
  }
  // Curved architectural canopy roof
  ctx.fillStyle = '#234733';
  ctx.beginPath(); ctx.moveTo(-78, -46); ctx.quadraticCurveTo(0, -88, 78, -46); ctx.lineTo(0, -14); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#386849';
  ctx.beginPath(); ctx.moveTo(0, -68); ctx.quadraticCurveTo(42, -68, 78, -46); ctx.lineTo(0, -14); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#d4f47a';
  ctx.lineWidth = 1.8;
  ctx.beginPath(); ctx.moveTo(-78, -46); ctx.quadraticCurveTo(0, -88, 78, -46); ctx.stroke();
  ctx.restore();
}

drawMainStage(625, 238, 1.15);

// Left-North cluster (Registration / Culinary tents)
drawCanopyTent(255, 235, 0.94);
drawCanopyTent(355, 200, 0.88);
drawCanopyTent(220, 318, 0.86);

// Right-North cluster (Community / Media tents)
drawCanopyTent(900, 235, 0.96);
drawCanopyTent(1015, 265, 0.90);
drawCanopyTent(960, 355, 0.88);

// South-West entrance gate tents
drawCanopyTent(315, 505, 0.92);
drawCanopyTent(425, 565, 0.88);

// South-East logistics tents near arrival terrace
drawCanopyTent(745, 585, 0.92);
drawCanopyTent(905, 488, 0.86);

// 5. Warm golden festoon string lights linking tents and courtyard
ctx.save();
const garlands = [
  [360, 205, 545, 222],
  [705, 222, 895, 238],
  [395, 545, 595, 455],
  [655, 455, 865, 500],
];
for (const [x1, y1, x2, y2] of garlands) {
  ctx.strokeStyle = 'rgba(235, 224, 172, 0.45)';
  ctx.lineWidth = 1.1;
  ctx.beginPath();
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 + 20;
  ctx.moveTo(x1, y1);
  ctx.quadraticCurveTo(mx, my, x2, y2);
  ctx.stroke();
  for (let t = 0.08; t <= 0.92; t += 0.12) {
    const bx = (1 - t) * (1 - t) * x1 + 2 * (1 - t) * t * mx + t * t * x2;
    const by = (1 - t) * (1 - t) * y1 + 2 * (1 - t) * t * my + t * t * y2;
    const lg = ctx.createRadialGradient(bx, by, 0, bx, by, 7);
    lg.addColorStop(0, '#fff9d2');
    lg.addColorStop(0.4, 'rgba(212, 244, 122, 0.65)');
    lg.addColorStop(1, 'rgba(212, 244, 122, 0)');
    ctx.fillStyle = lg;
    ctx.beginPath(); ctx.arc(bx, by, 7, 0, Math.PI * 2); ctx.fill();
  }
}
ctx.restore();

// 6. Rich Multi-Foliage Botanical Trees (textured leaf clusters, not circles!)
function drawBotanicalTree(x, y, r) {
  // Cast ground shadow
  ctx.fillStyle = 'rgba(7, 22, 14, 0.34)';
  ctx.beginPath();
  ctx.ellipse(x - r * 0.42, y + r * 0.32, r * 1.05, r * 0.62, -0.25, 0, Math.PI * 2);
  ctx.fill();

  // Base dark canopy silhouette
  ctx.fillStyle = '#113522';
  ctx.beginPath();
  ctx.arc(x, y, r * 0.9, 0, Math.PI * 2);
  ctx.fill();

  // Layered stippled foliage tufts
  const tuftPalette = ['#153c27', '#1d4d30', '#2b6138', '#3c743d', '#588c42', '#7ba849'];
  const tufts = Math.floor(14 + r * 0.35);
  for (let i = 0; i < tufts; i++) {
    const a = rand(0, Math.PI * 2);
    const d = Math.sqrt(rnd()) * r * 0.74;
    const tx = x + Math.cos(a) * d;
    const ty = y + Math.sin(a) * d * 0.85;
    const tr = rand(r * 0.22, r * 0.44);
    // Bias lit colors toward upper-right
    const sunBias = (tx - x) * 0.4 - (ty - y) * 0.6;
    const idx = Math.min(tuftPalette.length - 1, Math.max(0, Math.floor((sunBias / r + 0.65) * 3.8 + rnd() * 1.6)));
    ctx.fillStyle = tuftPalette[idx];
    ctx.globalAlpha = 0.88;
    ctx.beginPath();
    ctx.arc(tx, ty, tr, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
  // Crisp sunlit rim leaves
  for (let i = 0; i < 6; i++) {
    const lx = x + rand(-r * 0.1, r * 0.55);
    const ly = y - rand(0, r * 0.55);
    ctx.fillStyle = 'rgba(202, 236, 108, 0.42)';
    ctx.beginPath();
    ctx.arc(lx, ly, rand(r * 0.1, r * 0.18), 0, Math.PI * 2);
    ctx.fill();
  }
}

const treeSpots = [
  [48, 55, 58], [135, 42, 54], [230, 62, 50], [335, 48, 56], [445, 65, 46], [530, 44, 42],
  [735, 46, 44], [835, 58, 50], [945, 48, 58], [1055, 64, 54], [1160, 48, 62], [1240, 108, 56],
  [48, 165, 56], [110, 215, 44], [58, 330, 60], [115, 415, 46], [52, 520, 64],
  [92, 650, 52], [350, 675, 48], [520, 685, 46], [645, 675, 50], [770, 690, 46],
  [1185, 665, 62], [1240, 490, 54], [1205, 345, 50], [1235, 220, 58],
  [475, 162, 32], [775, 165, 34], [525, 545, 28], [735, 490, 26], [155, 330, 32], [1105, 225, 36]
];
treeSpots.sort((a, b) => a[1] - b[1]);
for (const [tx, ty, tr] of treeSpots) drawBotanicalTree(tx, ty, tr);

// 7. Sunbeams & depth framing
ctx.save();
ctx.globalCompositeOperation = 'screen';
const sun = ctx.createRadialGradient(W * 0.86, H * 0.08, 20, W * 0.72, H * 0.25, W * 0.85);
sun.addColorStop(0, 'rgba(225, 246, 148, 0.22)');
sun.addColorStop(0.5, 'rgba(185, 230, 50, 0.06)');
sun.addColorStop(1, 'rgba(185, 230, 50, 0)');
ctx.fillStyle = sun;
ctx.fillRect(0, 0, W, H);
ctx.restore();

const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.34, W * 0.5, H * 0.5, W * 0.74);
vig.addColorStop(0, 'rgba(12, 43, 29, 0)');
vig.addColorStop(1, 'rgba(9, 28, 19, 0.42)');
ctx.fillStyle = vig;
ctx.fillRect(0, 0, W, H);
</script></body></html>"""

with sync_playwright() as pw:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    browser = pw.chromium.launch(executable_path=CHROMIUM)
    p1 = browser.new_page(viewport={"width": 1280, "height": 460})
    p1.on("pageerror", lambda err: print("CANOPY ERROR:", err))
    p1.set_content(CANOPY_HTML)
    p1.locator("#c").screenshot(path=str(ASSETS_DIR / "forest-canopy.png"))

    p2 = browser.new_page(viewport={"width": 1280, "height": 720})
    p2.on("pageerror", lambda err: print("VENUE ERROR:", err))
    p2.set_content(VENUE_HTML)
    p2.locator("#v").screenshot(path=str(ASSETS_DIR / "venue-map.png"))
    browser.close()
print("Assets regenerated.")
