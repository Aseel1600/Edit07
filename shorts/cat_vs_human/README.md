# 🐱🥊 Cat vs Human — Viral Short

A 37-second vertical (1080×1920) YouTube Shorts / TikTok / Reels video built entirely
with AI-generated assets and ffmpeg.

## Watch

**`cat_vs_human_SHORT.mp4`** — 37s · 1080×1920 @ 30fps · H.264 + AAC · ~10 MB

## Story

| # | Scene | Narration | Caption |
|---|-------|-----------|---------|
| 1 | Hook — the death stare | "This cat... has chosen violence." | HE HAS CHOSEN VIOLENCE |
| 2 | Backstory — boxing stance | "For three years, he tolerated the human..." | 3 YEARS OF PATIENCE |
| 3 | Western standoff | "But last Tuesday... the treat was five minutes late." | THE TREAT WAS 5 MIN LATE |
| 4 | The attack | "Negotiations... have failed." | NEGOTIATIONS HAVE FAILED |
| 5 | Victory | "The human never stood a chance." | WINNER: WHISKERS |
| 6 | Outro / CTA | "Follow for part two." | PART 2? |

## Folder contents

- `scenes/` — 6 AI-generated cinematic stills (768×1376)
- `vox/` — 6 narrator voice clips (mp3)
- `caps/` — caption overlay PNGs (rendered with Pillow; the bundled ffmpeg
  static build lacks `drawtext`, so captions are composited via `overlay`)
- `build.py` — assembles everything with ffmpeg (zoompan, overlays, fades,
  tension-drone bed, loudnorm to -14 LUFS)
- `make_caps.py` — regenerates the caption PNGs

## Rebuild

```bash
pip install imageio-ffmpeg pillow
python make_caps.py   # from this directory (writes caps/)
python build.py       # rewrites cat_vs_human_SHORT.mp4
```

`build.py` locates ffmpeg via `imageio_ffmpeg.get_ffmpeg_exe()`, so no system
ffmpeg install is needed.
