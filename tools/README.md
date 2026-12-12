# Tools

- `scripts/render_carousels.py` renders `content/carousels.json` to 1080x1350 JPEG slides (Playwright + Pillow).
- `scripts/render_reels.py` renders `content/reels.json` to 1080x1920 30fps MP4 Reels with an original synthesized music bed (Playwright + ffmpeg + numpy).
- Run from a folder containing `content/`, `scripts/`; output goes to `out/`.
- Reel `hook` scenes accept optional `"tag"` (pill above the title, visible from frame 0) and `"tag_bad": true` (red pill). Reel covers are the frame at 1.5s.
- `content/weekNN.json` holds each week's slots and captions.

## queue.json statuses
`pending_approval` → `approved` (only Arun can approve, in chat) → `posted` / `failed`.
The daily posting task publishes only `approved` items whose slot date is today (IST).

`scheduled`: approved by Arun for an exact date and time (`slot`). Each one is published by its own one-off scheduled task at that time, to Instagram and (if connected) the Facebook Page using `fb_caption`. The daily posting task never publishes these.
