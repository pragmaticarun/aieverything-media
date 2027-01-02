# Tools

- `scripts/render_carousels.py` renders `content/carousels.json` to 1080x1350 JPEG slides (Playwright + Pillow).
- `scripts/render_reels.py` renders `content/reels.json` to 1080x1920 30fps MP4 Reels with an original synthesized music bed (Playwright + ffmpeg + numpy).
- Run from a folder containing `content/`, `scripts/`; output goes to `out/`.
- Reel `hook` scenes accept optional `"tag"` (pill above the title, visible from frame 0) and `"tag_bad": true` (red pill). Reel covers are the frame at 1.5s.
- `content/weekNN.json` holds each week's slots and captions.
- From 2027 the week files are named `content/weekYYYY-WW.json` (e.g. `week2027-01.json`) so ISO week numbers don't clash with earlier years. Reels with Hindi text need the Noto Sans Devanagari font installed (from github.com/google/fonts).

## queue.json statuses
`pending_approval` → `approved` (only Arun can approve, in chat) → `posted` / `failed`.
The daily posting task publishes only `approved` items whose slot date is today (IST).

`scheduled`: approved by Arun for an exact date and time (`slot`). Each one is published by its own one-off scheduled task at that time, to Instagram and (if connected) the Facebook Page using `fb_caption`. The daily posting task never publishes these.

Facebook Page "AI everything" (facebook_organic account 1478936471974893) is connected since 2026-12-17. The daily posting task publishes each due entry to Instagram and then to the Page (carousel → multi-photo post, reel → Facebook Reel), using `fb_caption` if present, else `caption`, and records `fb_post_id` / `fb_error`.
