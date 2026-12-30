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

## 中文说明

AI 内容产线里的小工具，每个都能单独跑。

- **douyin-collector**：无 cookie、无登录采集抖音分享页公开
  元数据（数据、时长、音乐、封面），可选下载原片与封面作
  内部学习素材，限速。只作研究素材，不转载他人视频。
- **terminal-recorder**：把真实终端命令录成带打字效果的 mp4，
  输出实时捕获，邮箱样式字符串自动打码。需要 Pillow + ffmpeg。
- **video-qc**：视频质检硬闸——真实视频查帧差/钩子/死屏，
  图解视频低动态只警告、死屏硬拦。改编自
  bianhai-111/ai-video-workflow-v2 的 04 质检模块（MIT，
  上游署名与许可证保留在 `video-qc/` 内）。

## 使用

```bash
git clone https://github.com/TCMrFu/eleven-tools.git
python3 eleven-tools/douyin-collector/collect.py --help
python3 eleven-tools/terminal-recorder/record_demo.py --help
python3 eleven-tools/video-qc/run_qc.py --help
```

配套技能在
[eleven-skills](https://github.com/TCMrFu/eleven-skills)。

MIT License（video-qc 见其目录内上游 MIT）。
