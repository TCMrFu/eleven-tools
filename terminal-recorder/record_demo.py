#!/usr/bin/env python3
"""Render real terminal commands into a shareable mp4 (typing effect).

Runs each command for real, captures output, redacts email-like strings,
and renders frames with Pillow + ffmpeg. Never put secrets in commands:
output is recorded verbatim apart from the email redaction.

Usage:
  python3 record_demo.py --title "Demo" --subtitle "what it shows" \
      --cmd "python3 --version" --cmd "ls" --note "# done" --out demo.mp4

Requires: Pillow, ffmpeg. Fonts: DejaVu Sans Mono + a CJK font if present,
otherwise Pillow's default font.
"""
import argparse, os, pathlib, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG, FG, GREEN, CYAN = (13, 17, 23), (201, 209, 217), (63, 185, 80), (88, 166, 255)
FPS = 10

def font(candidates, size):
    for c in candidates:
        if pathlib.Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

MONO = font(["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"], 19)
CJK = font(["/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"], 44)
CJKS = font(["/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"], 26)

class Recorder:
    def __init__(self, header):
        self.header = header
        self.frames, self.lines = [], []

    def snap(self, hold=1):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 44], fill=(22, 27, 34))
        d.text((18, 10), self.header, font=MONO, fill=CYAN)
        y = 60
        for ln, col in self.lines[-30:]:
            d.text((24, y), ln[:108], font=MONO, fill=col); y += 21
        for _ in range(hold):
            self.frames.append(img.copy())

    def title(self, main, sub, hold=25):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        d.text((W // 2, H // 2 - 70), main, font=CJK, fill=(240, 246, 252), anchor="mm")
        if sub:
            d.text((W // 2, H // 2 + 10), sub, font=CJKS, fill=CYAN, anchor="mm")
        for _ in range(hold):
            self.frames.append(img.copy())

    def note(self, text, hold=14):
        self.lines.append((text, CYAN)); self.snap(hold)

    def run(self, cmd, pause=8, timeout=60):
        for i in range(0, len(cmd) + 1, 4):
            self.lines.append(("$ " + cmd[:i], GREEN)); self.snap(1); self.lines.pop()
        self.lines.append(("$ " + cmd, GREEN)); self.snap(4)
        out = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                             timeout=timeout)
        txt = re.sub(r"\x1b\[[0-9;]*m", "", out.stdout + out.stderr)
        txt = re.sub(r"[\w.]+@[\w.]+", "[redacted]", txt)
        for ln in txt.splitlines():
            if ln.strip():
                self.lines.append((ln.rstrip(), FG)); self.snap(1)
        self.lines.append(("", FG)); self.snap(pause)

    def render(self, out_mp4):
        with tempfile.TemporaryDirectory() as td:
            for i, f in enumerate(self.frames):
                f.save(f"{td}/f{i:05d}.png")
            subprocess.run(
                ["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{td}/f%05d.png",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", out_mp4],
                check=True, capture_output=True, text=True)
        print(f"frames {len(self.frames)} -> {out_mp4}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--title", default="Terminal Demo")
    p.add_argument("--subtitle", default="")
    p.add_argument("--header", default="terminal")
    p.add_argument("--cmd", action="append", default=[], help="command to run (repeatable)")
    p.add_argument("--note", action="append", default=[], help="note line shown after commands")
    p.add_argument("--end-title", default="")
    p.add_argument("--end-subtitle", default="")
    p.add_argument("--out", default="demo.mp4")
    a = p.parse_args()
    if not a.cmd:
        p.error("give at least one --cmd")
    r = Recorder(a.header)
    r.title(a.title, a.subtitle)
    for c in a.cmd:
        r.run(c)
    for n in a.note:
        r.note(n)
    if a.end_title:
        r.title(a.end_title, a.end-subtitle, hold=30)
    r.render(a.out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
