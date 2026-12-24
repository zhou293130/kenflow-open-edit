#!/usr/bin/env python3
"""KenFlow Open Edit - 成片抽帧与防死停/黑屏自动核验脚本"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(description="Inspect final video for frozen stretches, black frames & generate 3x3 contact sheet")
    ap.add_argument("--video", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    vid = Path(args.video).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not vid.exists():
        print(f"[FAIL] 视频不存在: {vid}")
        sys.exit(1)

    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(vid)],
        text=True,
    ).strip()
    dur = float(dur_str or 0)

    # 1. 检测黑屏(>0.4s)与静止死停(>2.6s)
    detect = subprocess.run(
        ["ffmpeg", "-i", str(vid), "-vf", "blackdetect=d=0.4:pix_th=0.10,freezedetect=n=0.002:d=2.6", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    blacks = re.findall(r"black_duration:([0-9.]+)", detect.stderr)
    freezes = re.findall(r"freeze_duration:([0-9.]+)", detect.stderr)

    # 2. 生成 3x3 审看拼图 contact_sheet.jpg 供 AI 和创作者一眼验收
    fps_sample = max(0.2, 9.0 / max(dur, 1.0))
    sheet = out_dir / "contact_sheet.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(vid),
        "-vf", f"fps={fps_sample:.4f},scale=480:-1,tile=3x3:padding=6:color=0x0b1018",
        "-frames:v", "1", "-q:v", "3", str(sheet),
    ], check=True)

    print(f"=== KenFlow 成片视觉自检报告 ===")
    print(f"文件: {vid.name} | 总时长: {dur:.2f}s | 黑屏段: {len(blacks)} | >2.6s 死停段: {len(freezes)}")
    print(f"审看拼图已生成: {sheet}")
    if freezes:
        print(f"  [WARN] 检测到较长静止画面段 ({freezes})，建议拆分镜头或加入推进动效。")
    else:
        print("  [PASS] 零长死停、节奏流畅，符合 KenFlow 去 PPT 感标准！")

if __name__ == "__main__":
    main()
