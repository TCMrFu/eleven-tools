# video-qc 视频成品稽审硬闸

来源：bianhai-111/ai-video-workflow-v2 的04反PPT质检模块（MIT，LICENSE同目录），
本目录为其派生版，校准了分型阈值并接入标题/文案 lint。

## 调用
```bash
# 真视频（暗底加 --dark）
python3 run_qc.py <成片.mp4> --type real --dark --title "<标题>"
# 图解/终端卡
python3 run_qc.py <成片.mp4> --type diagram --dark --title "<标题>"
# 附文案文本跑lint词库
python3 run_qc.py <成片.mp4> --type real --text <文案文件>
```
退出码 0通过 / 2硬闸不过 / 1运行错误。报告+联系表落 `reports/`。

## 分型阈值（试跑校准）
- real 真视频：前5秒平均帧差≥10、全片≥10、钩子单秒≥3、连续2秒帧差<1判死屏，全硬闸。
- diagram 图解/终端卡：前5秒≥2.5、全片≥3只警告；连续2秒死屏硬拦。
- 暗底一律 `--dark`，死黑占比只报告不拦。
- lint_subtitles.py：标题≤30字、极限词/暴富诱导/导流词库扫描，命中[RISK]算硬闸不过。

依赖：python3 + numpy + PIL + ffmpeg。
