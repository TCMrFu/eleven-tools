# eleven-tools

Small tools from our AI content pipeline. Each runs standalone.

## douyin-collector

Collect public Douyin share-page metadata (stats, duration, music,
cover) with no cookies and no login. Optionally download originals and
covers for internal learning material. Rate-limited.

```bash
python3 douyin-collector/collect.py --out ./material --ids <aweme_id> [...]
python3 douyin-collector/collect.py --out ./material --ids-file ids.txt --download --cover
```

Respect platform terms and copyright: research material only, do not
re-upload other creators' videos.

## terminal-recorder

Render real terminal commands into a shareable mp4 with a typing
effect. Output is captured live; email-like strings are redacted.
Requires Pillow + ffmpeg.

```bash
python3 terminal-recorder/record_demo.py --title "Demo" --subtitle "what it shows" \
    --cmd "python3 --version" --cmd "ls" --out demo.mp4
```

Never put secrets in recorded commands.

## video-qc

Hard quality gate for finished videos: frame-difference motion audit
(hook motion, dead-screen detection), contact sheet, subtitle/title
compliance lint. Exit 0 pass / 2 hard fail / 1 error.

```bash
python3 video-qc/run_qc.py <video.mp4> --type real    [--dark] [--title "标题"]
python3 video-qc/run_qc.py <video.mp4> --type diagram [--dark]
```

Derivative of [bianhai-111/ai-video-workflow-v2](https://github.com/bianhai-111/ai-video-workflow-v2)
04 QC module (MIT, upstream LICENSE kept in `video-qc/`), with
calibrated per-type thresholds: real video is fully gated, diagram /
terminal-card videos only warn on low motion but still hard-fail on
2s of dead screen.

MIT License (video-qc keeps upstream MIT).
