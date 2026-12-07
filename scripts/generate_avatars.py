"""Generate cohesive editorial synthetic volunteer avatars (256x256 PNG) locally via Chromium."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
AVATARS_DIR = ROOT / "src" / "regujaga" / "web" / "static" / "assets" / "avatars"
CHROMIUM = r"C:\Users\User\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"

# Editorial gouache/vector character specs (strictly fictional non-real characters)
CHARACTERS = [
    {
        "file": "avatar-01.png",
        "bg": "#EFECE0",
        "blob": "#D9E4C4",
        "skin": "#D79A6C",
        "skin_shadow": "#BC7E52",
        "hair": "#212925",
        "hair_style": "bob",
        "top": "#28543A",
        "collar": "#F8F6EE",
        "lanyard": "#D4F47A",
        "glasses": "round",
    },
    {
        "file": "avatar-02.png",
        "bg": "#F4F1E6",
        "blob": "#DFD5AE",
        "skin": "#C9895B",
        "skin_shadow": "#AD6F44",
        "hair": "#1C2420",
        "hair_style": "wavy_short",
        "top": "#173D28",
        "collar": "#D4F47A",
        "lanyard": "#B5A65C",
        "glasses": None,
    },
    {
        "file": "avatar-04.png",
        "bg": "#ECEFE3",
        "blob": "#E3D6BC",
        "skin": "#DFAA7E",
        "skin_shadow": "#C38D62",
        "hair": "#282422",
        "hair_style": "ponytail",
        "top": "#9E5C3E",
        "collar": "#173D28",
        "lanyard": None,
        "glasses": None,
    },
    {
        "file": "avatar-05.png",
        "bg": "#F6F3E8",
        "blob": "#CFE0BF",
        "skin": "#CE8F61",
        "skin_shadow": "#B37449",
        "hair": "#1B221E",
        "hair_style": "layered_short",
        "top": "#557A39",
        "collar": "#F8F6EE",
        "lanyard": None,
        "glasses": None,
    },
    {
        "file": "avatar-06.png",
        "bg": "#E9EFE0",
        "blob": "#D4DFC5",
        "skin": "#B97A4E",
        "skin_shadow": "#9D6139",
        "hair": "#181E1B",
        "hair_style": "side_part",
        "top": "#1E3328",
        "collar": "#EFECE0",
        "lanyard": "#D4F47A",
        "glasses": "rect",
    },
    {
        "file": "avatar-07.png",
        "bg": "#F7F1DE",
        "blob": "#E6D4A7",
        "skin": "#D49567",
        "skin_shadow": "#B97A4E",
        "hair": "#EFECE0",
        "hair_style": "hijab",
        "hijab": "#28543A",
        "top": "#173D28",
        "collar": "#F8F6EE",
        "lanyard": "#B5A65C",
        "glasses": None,
    },
    {
        "file": "avatar-08.png",
        "bg": "#F5F2E8",
        "blob": "#D7E4C8",
        "skin": "#C48458",
        "skin_shadow": "#A86B41",
        "hair": "#202521",
        "hair_style": "curly",
        "top": "#3B6B46",
        "collar": "#D4F47A",
        "lanyard": None,
        "glasses": None,
    },
]

HTML_TEMPLATE = """<!doctype html>
<html><body style="margin:0;background:transparent;">
<canvas id="c" width="256" height="256"></canvas>
<script>
function drawChar(spec) {
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, 256, 256);

  // Paper background + subtle warm vignette
  ctx.fillStyle = spec.bg;
  ctx.fillRect(0, 0, 256, 256);

  // Organic gouache brush shape behind portrait
  ctx.save();
  ctx.fillStyle = spec.blob;
  ctx.globalAlpha = 0.85;
  ctx.beginPath();
  ctx.moveTo(48, 120);
  ctx.bezierCurveTo(38, 62, 102, 34, 152, 42);
  ctx.bezierCurveTo(212, 52, 226, 114, 212, 166);
  ctx.bezierCurveTo(198, 212, 114, 224, 62, 198);
  ctx.bezierCurveTo(34, 184, 54, 148, 48, 120);
  ctx.fill();
  ctx.restore();

  // Back hair layer
  ctx.fillStyle = spec.hair;
  if (spec.hair_style === 'bob') {
    ctx.beginPath();
    ctx.ellipse(128, 122, 62, 70, 0, 0, Math.PI * 2);
    ctx.fill();
  } else if (spec.hair_style === 'ponytail') {
    ctx.beginPath();
    ctx.ellipse(128, 92, 54, 52, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(174, 122, 20, 38, -0.35, 0, Math.PI * 2);
    ctx.fill();
  } else if (spec.hair_style === 'layered_short') {
    ctx.beginPath();
    ctx.ellipse(128, 108, 58, 60, 0, 0, Math.PI * 2);
    ctx.fill();
  } else if (spec.hair_style === 'curly') {
    for (const [cx, cy, r] of [[84,84,24],[106,62,26],[134,58,28],[162,68,25],[176,94,22],[78,108,20],[178,112,19]]) {
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
    }
  }

  // Shoulders & shirt/jacket (extends cleanly to y=256)
  ctx.fillStyle = spec.top;
  ctx.beginPath();
  ctx.moveTo(28, 256);
  ctx.quadraticCurveTo(36, 196, 86, 186);
  ctx.lineTo(170, 186);
  ctx.quadraticCurveTo(220, 196, 228, 256);
  ctx.closePath();
  ctx.fill();

  // Inner collar / tee
  ctx.fillStyle = spec.collar;
  ctx.beginPath();
  ctx.moveTo(98, 184);
  ctx.lineTo(128, 220);
  ctx.lineTo(158, 184);
  ctx.closePath();
  ctx.fill();

  // Lanyard strap
  if (spec.lanyard) {
    ctx.strokeStyle = spec.lanyard;
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(100, 186);
    ctx.lineTo(124, 256);
    ctx.moveTo(156, 186);
    ctx.lineTo(132, 256);
    ctx.stroke();
  }

  // Neck + shadow
  ctx.fillStyle = spec.skin_shadow;
  ctx.beginPath();
  ctx.roundRect(108, 146, 40, 48, 16);
  ctx.fill();
  ctx.fillStyle = spec.skin;
  ctx.beginPath();
  ctx.roundRect(110, 144, 36, 36, 14);
  ctx.fill();

  // Hijab drape if applicable
  if (spec.hair_style === 'hijab') {
    ctx.fillStyle = spec.hijab;
    ctx.beginPath();
    ctx.ellipse(128, 114, 62, 70, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(68, 145);
    ctx.quadraticCurveTo(128, 232, 188, 145);
    ctx.quadraticCurveTo(175, 225, 128, 236);
    ctx.quadraticCurveTo(81, 225, 68, 145);
    ctx.fill();
  }

  // Ears
  if (spec.hair_style !== 'hijab') {
    ctx.fillStyle = spec.skin_shadow;
    ctx.beginPath();
    ctx.ellipse(80, 118, 9, 13, 0, 0, Math.PI * 2);
    ctx.ellipse(176, 118, 9, 13, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Face
  ctx.fillStyle = spec.skin;
  ctx.beginPath();
  ctx.moveTo(84, 102);
  ctx.bezierCurveTo(84, 60, 172, 60, 172, 102);
  ctx.bezierCurveTo(172, 146, 152, 166, 128, 166);
  ctx.bezierCurveTo(104, 166, 84, 146, 84, 102);
  ctx.fill();

  // Subtle warm cheek blush
  ctx.fillStyle = 'rgba(186, 98, 72, 0.16)';
  ctx.beginPath(); ctx.ellipse(101, 130, 11, 7, 0, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(155, 130, 11, 7, 0, 0, Math.PI * 2); ctx.fill();

  // Eyes & eyebrows
  ctx.fillStyle = '#1d2420';
  ctx.beginPath();
  ctx.ellipse(108, 112, 4.5, 5.2, 0, 0, Math.PI * 2);
  ctx.ellipse(148, 112, 4.5, 5.2, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  ctx.arc(109.5, 110.2, 1.5, 0, Math.PI * 2);
  ctx.arc(149.5, 110.2, 1.5, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = '#2d241e';
  ctx.lineWidth = 3.2;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(98, 101); ctx.quadraticCurveTo(108, 97, 118, 100);
  ctx.moveTo(138, 100); ctx.quadraticCurveTo(148, 97, 158, 101);
  ctx.stroke();

  // Nose & gentle smile
  ctx.strokeStyle = spec.skin_shadow;
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  ctx.moveTo(128, 114); ctx.quadraticCurveTo(132, 124, 126, 128);
  ctx.stroke();

  ctx.strokeStyle = '#6f3e2e';
  ctx.lineWidth = 2.8;
  ctx.beginPath();
  ctx.moveTo(116, 141);
  ctx.quadraticCurveTo(128, 150, 140, 141);
  ctx.stroke();

  // Front hair / fringe
  if (spec.hair_style !== 'hijab') {
    ctx.fillStyle = spec.hair;
    ctx.beginPath();
    if (spec.hair_style === 'wavy_short' || spec.hair_style === 'side_part') {
      ctx.moveTo(80, 108);
      ctx.bezierCurveTo(76, 54, 140, 44, 174, 72);
      ctx.bezierCurveTo(180, 88, 176, 104, 171, 108);
      ctx.bezierCurveTo(164, 84, 134, 82, 112, 86);
      ctx.bezierCurveTo(96, 89, 86, 98, 80, 108);
    } else if (spec.hair_style === 'curly') {
      ctx.moveTo(82, 104);
      ctx.bezierCurveTo(86, 72, 170, 72, 174, 104);
      ctx.bezierCurveTo(154, 86, 102, 86, 82, 104);
    } else {
      ctx.moveTo(80, 108);
      ctx.bezierCurveTo(78, 52, 178, 52, 176, 108);
      ctx.bezierCurveTo(158, 84, 136, 80, 126, 82);
      ctx.bezierCurveTo(106, 82, 92, 92, 80, 108);
    }
    ctx.fill();
  }

  // Glasses
  if (spec.glasses === 'round') {
    ctx.strokeStyle = '#3b4a3e';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(108, 113, 14, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(148, 113, 14, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(122, 113); ctx.lineTo(134, 113);
    ctx.stroke();
  } else if (spec.glasses === 'rect') {
    ctx.strokeStyle = '#173D28';
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.roundRect(92, 101, 31, 22, 6);
    ctx.roundRect(133, 101, 31, 22, 6);
    ctx.moveTo(123, 111); ctx.lineTo(133, 111);
    ctx.stroke();
  }

  // Subtle paper grain dots
  ctx.fillStyle = 'rgba(20, 39, 27, 0.025)';
  for (let i = 0; i < 420; i++) {
    const x = (i * 73) % 256;
    const y = (i * 137) % 256;
    ctx.fillRect(x, y, 1.5, 1.5);
  }
}
</script></body></html>"""


def main():
    AVATARS_DIR.mkdir(parents=True, exist_ok=True)
    art_av3 = Path(r"C:\Users\User\.gemini\antigravity\brain\e390ac0d-fb5c-426d-83ab-c2d12f4a5703\avatar_03_1796625702425.jpg")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM, headless=True)
        page = browser.new_page(viewport={"width": 256, "height": 256})
        page.set_content(HTML_TEMPLATE)
        for spec in CHARACTERS:
            page.evaluate("spec => drawChar(spec)", spec)
            out = AVATARS_DIR / spec["file"]
            page.locator("#c").screenshot(path=str(out))
            print(f"Wrote {out}")
        # Also crop & convert avatar-03 cleanly (zoom 1.15x centered to eliminate corner vignette)
        if art_av3.exists():
            b64 = base64.b64encode(art_av3.read_bytes()).decode("ascii")
            page.set_content(
                f"""<!doctype html><html><body style="margin:0;overflow:hidden;">
                <canvas id="c" width="256" height="256"></canvas>
                <script>
                window._done = new Promise(res => {{
                  const img = new Image();
                  img.onload = () => {{
                    const ctx = document.getElementById('c').getContext('2d');
                    const s = img.width * 0.78;
                    const sx = (img.width - s) / 2;
                    const sy = (img.height - s) / 2 - img.height * 0.02;
                    ctx.drawImage(img, sx, sy, s, s, 0, 0, 256, 256);
                    res(true);
                  }};
                  img.src = "data:image/jpeg;base64,{b64}";
                }});
                </script></body></html>"""
            )
            page.evaluate("() => window._done")
            out3 = AVATARS_DIR / "avatar-03.png"
            page.locator("#c").screenshot(path=str(out3))
            print(f"Wrote {out3}")
        browser.close()


if __name__ == "__main__":
    main()
