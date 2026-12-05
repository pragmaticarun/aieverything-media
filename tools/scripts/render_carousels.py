"""Render carousel slides (1080x1350) from content/carousels.json to JPEG."""
import json, html, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "carousels"
HANDLE = "@aieverything2027"

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html,body { width:1080px; height:1350px; }
body {
  font-family: 'DM Sans', 'Noto Color Emoji', sans-serif; color:#F4F6FB;
  background: radial-gradient(1200px 900px at 85% -10%, #2A2470 0%, rgba(42,36,112,0) 60%),
              radial-gradient(900px 700px at -10% 110%, #0E3B4A 0%, rgba(14,59,74,0) 60%),
              #0A0E1F;
  position:relative; overflow:hidden;
}
.grid { position:absolute; inset:0;
  background-image: linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
  background-size: 60px 60px; }
.frame { position:absolute; inset:0; padding:96px 88px 120px; display:flex; flex-direction:column; }
.top { display:flex; justify-content:space-between; align-items:center; font-weight:700; letter-spacing:.14em; font-size:24px; color:#9AA3C7; }
.brand { display:flex; align-items:center; gap:14px; }
.dot { width:18px; height:18px; border-radius:50%; background:#D4FF3A; box-shadow:0 0 24px #D4FF3A; }
.count { font-family:'DejaVu Sans Mono', monospace; letter-spacing:0; font-weight:400; }
.foot { position:absolute; left:88px; right:88px; bottom:64px; display:flex; justify-content:space-between; font-size:26px; color:#7E87AD; }
.foot b { color:#D4FF3A; font-weight:700; }
h1 { font-family:'Poppins','Noto Color Emoji'; font-weight:800; line-height:1.04; letter-spacing:-.02em; }
.kicker { display:inline-block; font-weight:700; font-size:26px; letter-spacing:.18em; color:#0A0E1F; background:#D4FF3A; padding:10px 20px; border-radius:8px; }
.cover .mid { flex:1; display:flex; flex-direction:column; justify-content:center; gap:44px; }
.cover h1 { font-size:116px; }
h1 em { font-style:normal; color:#D4FF3A; }
.cover .sub { font-size:42px; color:#C8CEE6; font-weight:500; }
.tip .mid, .tool .mid { flex:1; display:flex; flex-direction:column; justify-content:center; gap:34px; }
.num { font-family:'Poppins'; font-weight:800; font-size:150px; line-height:1; color:transparent; -webkit-text-stroke:3px #8B7CFF; }
.tip h1, .tool h1 { font-size:80px; }
.body { font-size:42px; line-height:1.38; color:#D3D8EE; }
.prompt { margin-top:14px; background:rgba(255,255,255,.06); border:2px solid rgba(212,255,58,.55); border-radius:24px; padding:34px 36px 36px; }
.prompt .lbl { font-weight:700; font-size:24px; letter-spacing:.16em; color:#D4FF3A; margin-bottom:16px; }
.prompt .txt { font-family:'DejaVu Sans Mono', monospace; font-size:33px; line-height:1.45; color:#F4F6FB; }
.best { display:inline-block; align-self:flex-start; font-weight:700; font-size:30px; color:#0A0E1F; background:#8B7CFF; padding:10px 22px; border-radius:999px; }
.cta .mid { flex:1; display:flex; flex-direction:column; justify-content:center; align-items:flex-start; gap:40px; }
.cta h1 { font-size:100px; }
.cta .sub { font-size:40px; color:#C8CEE6; line-height:1.35; }
.follow { display:flex; align-items:center; gap:22px; margin-top:20px; background:#D4FF3A; color:#0A0E1F; border-radius:22px; padding:26px 34px; font-weight:800; font-size:40px; font-family:'Poppins'; }
.icons { display:flex; gap:28px; font-size:30px; color:#9AA3C7; font-weight:700; }
"""

def esc(s):
    return html.escape(s)

def emph(title):
    # highlight last word(s) of the title in the accent colour
    words = title.split(" ")
    if len(words) < 3:
        return esc(title)
    k = 2 if len(words) > 5 else 1
    return esc(" ".join(words[:-k])) + " <em>" + esc(" ".join(words[-k:])) + "</em>"

def slide_html(s, i, total):
    top = f'<div class="top"><div class="brand"><div class="dot"></div>AI EVERYTHING</div><div class="count">{i:02d}/{total:02d}</div></div>'
    foot = f'<div class="foot"><span>{HANDLE}</span><span>{"Swipe <b>→</b>" if i < total else "<b>Save</b> · Share · Follow"}</span></div>'
    t = s["type"]
    if t == "cover":
        mid = f'<div class="mid"><div><span class="kicker">{esc(s["kicker"])}</span></div><h1>{emph(s["title"])}</h1><div class="sub">{esc(s["sub"])}</div></div>'
    elif t == "tip":
        p = f'<div class="prompt"><div class="lbl">TRY THIS PROMPT</div><div class="txt">{esc(s["prompt"])}</div></div>' if s.get("prompt") else ""
        mid = f'<div class="mid"><div class="num">{s["n"]}</div><h1>{esc(s["title"])}</h1><div class="body">{esc(s["body"])}</div>{p}</div>'
    elif t == "tool":
        mid = f'<div class="mid"><div class="num">{s["n"]}</div><h1>{esc(s["title"])}</h1><span class="best">Best for: {esc(s["best"])}</span><div class="body">{esc(s["body"])}</div></div>'
    elif t == "cta":
        mid = (f'<div class="mid"><h1>{emph(s["title"])}</h1><div class="sub">{esc(s["sub"])}</div>'
               f'<div class="follow">Follow {HANDLE}</div>'
               '</div>')
    else:
        raise ValueError(t)
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{t}"><div class="grid"></div><div class="frame">{top}{mid}</div>{foot}</body></html>'

def main(only=None):
    data = json.loads((ROOT / "content" / "carousels.json").read_text())
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for c in data:
            if only and c["id"] != only:
                continue
            d = OUT / c["id"]; d.mkdir(parents=True, exist_ok=True)
            n = len(c["slides"])
            for i, s in enumerate(c["slides"], 1):
                pg.set_content(slide_html(s, i, n), wait_until="networkidle")
                # overflow guard: content must fit inside the frame
                over = pg.evaluate("() => { const f=document.querySelector('.frame'); return f.scrollHeight > f.clientHeight + 1; }")
                if over:
                    print(f"WARNING overflow: {c['id']} slide {i}", file=sys.stderr)
                png = d / f"{i:02d}.png"
                pg.screenshot(path=str(png))
                Image.open(png).convert("RGB").save(d / f"{i:02d}.jpg", "JPEG", quality=92, optimize=True)
                png.unlink()
            print("rendered", c["id"], n, "slides")
        b.close()

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
