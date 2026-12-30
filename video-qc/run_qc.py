#!/usr/bin/env python3
"""视频成品稽审硬闸

用法:
  python3 run_qc.py <成片.mp4> --type real    [--dark] [--title "标题"] [--text 文案文件...]
  python3 run_qc.py <成片.mp4> --type diagram [--dark] [--title "标题"] [--text 文案文件...]

分型阈值（试跑校准）:
  real 真视频(抖音): 前5秒平均帧差>=10、全片>=10、钩子单秒>=3、连续2秒帧差<1判死屏 -> 全硬闸
  diagram 图解/终端卡(油管Shorts/X): 前5秒>=2.5、全片>=3 只警告; 连续2秒死屏硬拦
  暗底加 --dark: 死黑占比只报告不拦
退出码: 0通过 / 2硬闸不过 / 1运行错误
报告与联系表落 reports/<成片名>-qc-<时间>.md/.jpg
"""
import argparse, datetime, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--type", choices=["real", "diagram"], required=True)
    p.add_argument("--dark", action="store_true", help="暗底视频")
    p.add_argument("--title", default="")
    p.add_argument("--text", nargs="*", default=[], help="标题/文案/首评文本文件, 跑lint词库")
    a = p.parse_args()
    if not os.path.isfile(a.video):
        print(f"FAIL: 成片不存在 {a.video}"); return 1

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    base = os.path.splitext(os.path.basename(a.video))[0]
    rep_dir = os.path.join(HERE, "reports"); os.makedirs(rep_dir, exist_ok=True)
    sheet = os.path.join(rep_dir, f"{base}-qc-{stamp}-联系表.jpg")
    report = os.path.join(rep_dir, f"{base}-qc-{stamp}.md")

    if a.type == "real":
        hook_avg_min, overall_min = 10.0, 10.0
    else:  # diagram: 动量只警告 -> 阈值压到警告线以下不硬拦, 警告由下方解析数值判定
        hook_avg_min, overall_min = 0.0, 0.0

    hook_min = "3.0" if a.type == "real" else "0.0"  # diagram钩子动量只警告
    cmd = [sys.executable, os.path.join(HERE, "motion_diff_audit.py"), a.video,
           "--hook-min", hook_min, "--body-min", "1.0",
           "--hook-avg-min", str(hook_avg_min), "--overall-min", str(overall_min),
           "--save-sheet", sheet]
    if a.dark:
        cmd.append("--allow-dark")
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout + r.stderr
    print(out)

    warnings = []
    m = re.search(r"First-5s motion: ([\d.]+).*Overall motion: ([\d.]+)", out)
    if a.type == "diagram" and m:
        hook, overall = float(m.group(1)), float(m.group(2))
        if hook < 2.5: warnings.append(f"前5秒动量{hook:.2f}<2.5 警告线(图解类只警告)")
        if overall < 3.0: warnings.append(f"全片动量{overall:.2f}<3 警告线(图解类只警告)")
    for w in warnings: print("[WARN]", w)

    lint_out, lint_fail = "", False
    if a.title or a.text:
        lcmd = [sys.executable, os.path.join(HERE, "lint_subtitles.py")]
        if a.title: lcmd += ["--title", a.title]
        if a.text: lcmd += ["--compliance"] + a.text
        lr = subprocess.run(lcmd, capture_output=True, text=True)
        lint_out = lr.stdout + lr.stderr
        print(lint_out)
        lint_fail = "[RISK]" in lint_out

    hard_fail = (r.returncode != 0) or lint_fail
    verdict = "不通过(硬闸)——打回重做" if hard_fail else ("通过(带警告)" if warnings else "通过")
    with open(report, "w", encoding="utf-8") as f:
        f.write(f"# 视频质检报告 {base}\n\n- 时间: {stamp}\n- 成片: {a.video}\n- 类型: {a.type} 暗底: {a.dark}\n- 结论: **{verdict}**\n")
        if warnings: f.write("- 警告: " + "; ".join(warnings) + "\n")
        f.write(f"- 联系表: {os.path.basename(sheet)}\n\n## 帧差质检\n```\n{out}\n```\n")
        if lint_out: f.write(f"\n## lint词库扫描\n```\n{lint_out}\n```\n")
    print(f"结论: {verdict}\n报告: {report}\n联系表: {sheet}")
    return 2 if hard_fail else 0

if __name__ == "__main__":
    sys.exit(main())
