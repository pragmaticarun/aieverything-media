# Tools

The look since 2 Jan 2027, chosen by Arun for every week: bright colors, a different pattern and palette for every post, a big 3D picture on every slide, and a drawn "Start learning free" button with ai-everything.org at the end. Don't go back to the old dark navy look.

- `scripts/render_carousels.py <id> ...` renders posts from `content/carousels.json` to 1080x1350 JPEG slides in `out/carousels/<id>/`.
- `scripts/render_reels.py <id> ...` renders Reels from `content/reels.json` to 1080x1920 30fps MP4, plus `cover.jpg` (the frame at 1.5s), in `out/reels/<id>/`, with an original synthesized music bed.
- `scripts/look.py` holds the shared drawing code, palettes and button text.
- They need Pillow, numpy and ffmpeg. No browser. Fonts are in `assets/fonts` (Open Font License), Hindi included.
- Run from a copy of this `tools` folder. Always name the ids, and run several Reels as separate processes at once.
- After rendering, look at every slide and a few frames of each Reel. `OVERFLOW` means too much text: shorten it. `no emoji set` means a picture is missing.

## Fields

- `"style"` on each post or Reel: one of `blobs`, `rays`, `dots`, `stripes`, `waves`, `confetti`, `check`. Give all 7 posts of a week a different one, and don't put the same style on the same weekday two weeks running. `"colors"` (4 to 6 hex colors) replaces the style's palette when a topic needs its own.
- `"emoji"` on every slide and every scene: a name from `assets/emoji.json`, or a code such as `1f355`. Pick one that shows what the slide is about, and don't repeat one within a post.
- Titles of `cover`, `cta`, `hook` and `big`: put `*stars*` around the words to highlight.
- The last slide (`cta`) and last scene (`cta`) draw the button, the address and "First module free, no card needed" by themselves. Write only the title, and for slides a one-line `sub` of up to about 45 characters. Ask people to send it to a named kind of person, or to save it. Every Reel asks people to send it.
- For a series, `"series"` on the post replaces "AI EVERYTHING" at the top (for example `INSIDE AN AI AGENT · PART 7 OF 9`). A `tip` slide with a `kicker` in place of `n` shows that label in place of the number, and `label` renames "TRY THIS PROMPT". A last slide of type `recap` lists `items` above the button. See ia7 to ia9.
- Text takes no emoji on slides: put them in the caption.
- The seven posts of week 2027-01 (c17 to c20, r13 to r15) are the examples to follow.

## Captions

- End every `caption`, before the hashtags, with: `🎓 New to AI? Start learning free at ai-everything.org (link in bio). The first module is free, no card needed.`
- Also write `fb_caption` for every post: the same text, with that line as `🎓 New to AI? Start learning free: https://ai-everything.org` and `The first module is free, no card needed.` under it, because links can be tapped on Facebook.
- Before using the free-module line, check on ai-everything.org that it is still true.
- Instagram has no tappable button on normal posts, so never write "tap the button".
- `content/weekYYYY-WW.json` holds each week's slots and captions (ISO week numbers; 2026 files are named `weekNN.json`).

## queue.json statuses
`pending_approval` → `approved` (only Arun can approve, in chat) → `posted` / `failed`.
The daily posting task publishes only `approved` items whose slot date is today (IST).

`scheduled`: approved by Arun for an exact date and time (`slot`). Each one is published by its own one-off scheduled task at that time, to Instagram and (if connected) the Facebook Page using `fb_caption`. The daily posting task never publishes these.

Facebook Page "AI everything" (facebook_organic account 1478936471974893) is connected since 2026-12-17. The daily posting task publishes each due entry to Instagram and then to the Page (carousel → multi-photo post, reel → Facebook Reel), using `fb_caption` if present, else `caption`, and records `fb_post_id` / `fb_error`.
