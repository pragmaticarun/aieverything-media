"""Render faceless Reels (1080x1920, 30fps) from content/reels.json.

Each scene is drawn as a few states (text reveals), encoded to one mp4 per
scene with the concat demuxer, then scenes are joined with -c copy and an
original synthesized music bed is added.
"""
import json, html, subprocess, sys, os, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "reels"
WORK = ROOT / "work" / "reels"
HANDLE = "@aieverything2027"
FPS = 30
ENC = ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px}
body{font-family:'DM Sans','Noto Color Emoji',sans-serif;color:#F4F6FB;overflow:hidden;position:relative;
 background:radial-gradient(1300px 1100px at 90% -5%,#2A2470 0%,rgba(42,36,112,0) 60%),
            radial-gradient(1000px 900px at -15% 105%,#0E3B4A 0%,rgba(14,59,74,0) 60%),#0A0E1F}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:60px 60px}
.brand{position:absolute;top:150px;left:84px;display:flex;align-items:center;gap:16px;font-weight:700;letter-spacing:.16em;font-size:28px;color:#9AA3C7}
.dot{width:20px;height:20px;border-radius:50%;background:#D4FF3A;box-shadow:0 0 26px #D4FF3A}
.stage{position:absolute;left:84px;right:150px;top:260px;bottom:420px;display:flex;flex-direction:column;justify-content:center;gap:44px}
h1{font-family:'Poppins','Noto Color Emoji';font-weight:800;line-height:1.05;letter-spacing:-.02em}
h1 em{font-style:normal;color:#D4FF3A}
.hook h1{font-size:118px}
.big h1{font-size:104px}
.sub{font-size:50px;line-height:1.3;color:#C8CEE6;font-weight:500}
.hidden{visibility:hidden}
.num{font-family:'Poppins';font-weight:800;font-size:220px;line-height:.9;color:transparent;-webkit-text-stroke:4px #8B7CFF}
.step h1{font-size:96px}
.label{align-self:flex-start;font-weight:700;font-size:46px;padding:12px 26px;border-radius:999px;background:#D4FF3A;color:#0A0E1F}
.label.bad{background:#FF6B6B;color:#1A0A0A}
.bubble{font-size:50px;line-height:1.4;padding:30px 36px;border-radius:34px;max-width:100%}
.user{align-self:flex-end;background:#8B7CFF;color:#0A0E1F;font-weight:600;border-bottom-right-radius:10px;min-height:118px}
.ai{align-self:flex-start;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.12);border-bottom-left-radius:10px;min-width:60%}
.ai div{margin:4px 0}
.typing{font-size:70px;letter-spacing:.2em;color:#9AA3C7;line-height:1}
.note{font-size:52px;font-weight:700;color:#D4FF3A}
.note.bad{color:#FF8E8E}
.cursor{display:inline-block;width:4px;height:52px;background:#0A0E1F;vertical-align:-6px;margin-left:4px}
.follow{align-self:flex-start;background:#D4FF3A;color:#0A0E1F;border-radius:26px;padding:30px 40px;font-family:'Poppins';font-weight:800;font-size:50px}
.cta h1{font-size:104px;line-height:1.1}
.cta .small{font-size:40px;color:#9AA3C7}
"""

def page(cls, inner):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body class="{cls}"><div class="grid"></div><div class="brand"><div class="dot"></div>AI EVERYTHING</div>'
            f'<div class="stage">{inner}</div></body></html>')

def vis(show):
    return "" if show else " hidden"

def states(sc):
    """Return list of (html, seconds) for one scene."""
    t, d = sc["type"], sc["dur"]
    sub = sc.get("sub", "")
    out = []
    if t in ("hook", "big"):
        reveal = 0.7
        def h(show_sub):
            s = f'<div class="sub{vis(show_sub)}">{html.escape(sub)}</div>' if sub else ""
            # optional pill above the title, e.g. "⚠️ SCAM ALERT" (visible from frame 0)
            tag = f'<div class="label{" bad" if sc.get("tag_bad") else ""}">{html.escape(sc["tag"])}</div>' if sc.get("tag") else ""
            return page(t, f'{tag}<h1>{sc["title"]}</h1>{s}')
        if sub:
            out += [(h(False), reveal), (h(True), d - reveal)]
        else:
            out += [(h(False), d)]
    elif t == "step":
        reveal = 0.6
        def h(show_sub):
            return page("step", f'<div class="num">{sc["n"]}</div><h1>{html.escape(sc["title"])}</h1>'
                                f'<div class="sub{vis(show_sub)}">{html.escape(sub)}</div>')
        out += [(h(False), reveal), (h(True), d - reveal)]
    elif t == "chat":
        bad = sc.get("bad", False)
        label = f'<div class="label{" bad" if bad else ""}">{html.escape(sc["label"])}</div>'
        user_full = sc["user"]
        def h(user_txt, cursor, ai_mode, ai_n, note):
            u = f'<div class="bubble user">{html.escape(user_txt)}{"<span class=cursor></span>" if cursor else ""}</div>'
            if ai_mode == "none":
                a = '<div class="bubble ai hidden"><div>&nbsp;</div></div>'
            elif ai_mode == "dots":
                a = '<div class="bubble ai"><div class="typing">•••</div></div>'
            else:
                lines = "".join(f'<div{"" if i < ai_n else " class=hidden"}>{html.escape(l)}</div>' for i, l in enumerate(sc["ai"]))
                a = f'<div class="bubble ai">{lines}</div>'
            n = f'<div class="note{" bad" if bad else ""}{vis(note)}">{html.escape(sc["note"])}</div>'
            return page("chat", label + u + a + n)
        used = 0.0
        chunks = 6
        words = user_full.split(" ")
        for k in range(1, chunks + 1):
            txt = " ".join(words[: max(1, round(len(words) * k / chunks))])
            out.append((h(txt, True, "none", 0, False), 0.18)); used += 0.18
        out.append((h(user_full, False, "dots", 0, False), 0.5)); used += 0.5
        for i in range(1, len(sc["ai"]) + 1):
            out.append((h(user_full, False, "lines", i, False), 0.32)); used += 0.32
        out.append((h(user_full, False, "lines", len(sc["ai"]), True), max(0.8, d - used)))
    elif t == "cta":
        def h(show):
            return page("cta", f'<h1>{sc["title"]}</h1><div class="follow{vis(show)}">Follow {HANDLE}</div>'
                               f'<div class="small{vis(show)}">Save · Share · Follow</div>')
        out += [(h(False), 0.5), (h(True), d - 0.5)]
    else:
        raise ValueError(t)
    return out

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr); raise SystemExit(1)

def make_music(path, seconds):
    """Original, royalty-free soft beat (numpy synthesis): pad chords, kick, hats."""
    import numpy as np, wave
    sr = 44100; n = int(sr * seconds); t = np.arange(n) / sr
    bpm = 100; beat = 60 / bpm
    out = np.zeros(n)
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    bar = beat * 4
    for ci in range(int(seconds / bar) + 1):
        s = int(ci * bar * sr); e = min(n, int((ci + 1) * bar * sr))
        if s >= n: break
        tt = t[s:e] - ci * bar
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.3)
        for f in chords[ci % 4]:
            out[s:e] += 0.06 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt))
    for bi in range(int(seconds / beat) + 1):
        s = int(bi * beat * sr)
        if s >= n: break
        L = min(int(0.25 * sr), n - s); tt = np.arange(L) / sr
        if bi % 2 == 0:  # kick
            out[s:s+L] += 0.35 * np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
        h = s + int(beat / 2 * sr)  # offbeat hat
        if h < n:
            Lh = min(int(0.05 * sr), n - h)
            out[h:h+Lh] += 0.05 * np.random.default_rng(bi).standard_normal(Lh) * np.exp(-np.arange(Lh) / sr * 80)
    fade = int(1.0 * sr); out[-fade:] *= np.linspace(1, 0, fade)
    out = out / max(1e-9, np.abs(out).max()) * 0.6
    pcm = (out * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

def build(reel, pg, preview_only=False):
    rid = reel["id"]; wd = WORK / rid
    shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
    scene_files = []
    for si, sc in enumerate(reel["scenes"]):
        st = states(sc)
        lst = wd / f"s{si:02d}.txt"
        lines = []
        for k, (h, sec) in enumerate(st):
            img = wd / f"s{si:02d}_{k:02d}.jpg"
            pg.set_content(h, wait_until="networkidle")
            pg.screenshot(path=str(img), type="jpeg", quality=92)
            lines.append(f"file '{img.name}'\nduration {sec:.3f}")
        if preview_only:
            continue
        lines.append(f"file '{img.name}'")  # concat demuxer: repeat last frame
        lst.write_text("\n".join(lines) + "\n")
        tmp = wd / f"s{si:02d}.tmp.mp4"; fin = wd / f"s{si:02d}.mp4"
        total = sum(s for _, s in st)
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"fps={FPS},format=yuv420p",
             "-t", f"{total:.3f}", *ENC, str(tmp)])
        tmp.rename(fin); scene_files.append(fin)
    if preview_only:
        return
    cl = wd / "scenes.txt"; cl.write_text("".join(f"file '{f.name}'\n" for f in scene_files))
    silent = wd / "silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(cl), "-c", "copy", str(silent)])
    dur = sum(s["dur"] for s in reel["scenes"])
    music = wd / "music.wav"; make_music(music, dur)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / f"{rid}.tmp.mp4"
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(music), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest", "-movflags", "+faststart", str(tmp)])
    tmp.rename(OUT / f"{rid}.mp4")
    print("built", rid, f"{dur:.1f}s")

def main():
    preview = "--preview" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    reels = json.loads((ROOT / "content" / "reels.json").read_text())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for r in reels:
            if only and r["id"] not in only: continue
            build(r, pg, preview)
        b.close()

if __name__ == "__main__":
    main()
