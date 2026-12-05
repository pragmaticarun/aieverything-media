# Tools

- `scripts/render_carousels.py` renders `content/carousels.json` to 1080x1350 JPEG slides (Playwright + Pillow).
- `scripts/render_reels.py` renders `content/reels.json` to 1080x1920 30fps MP4 Reels with an original synthesized music bed (Playwright + ffmpeg + numpy).
- Run from a folder containing `content/`, `scripts/`; output goes to `out/`.

## queue.json statuses
`pending_approval` → `approved` (only Arun can approve, in chat) → `posted` / `failed`.
The daily posting task publishes only `approved` items whose slot date is today (IST).
