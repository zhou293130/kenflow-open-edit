#!/usr/bin/env python3
"""KenFlow Open Edit v0.16 - 真人口播长停顿/气口自动检测与可选粗剪脚本（FFmpeg）"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def probe_duration(video: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        text=True,
    ).strip()
    return float(out or 0.0)


def main():
    ap = argparse.ArgumentParser(description="Detect long silences in talking-head video & export speech keep segments")
    ap.add_argument("--input", required=True, help="原始口播视频或音频路径")
    ap.add_argument("--out", required=True, help="输出粗剪时间段 JSON 路径")
    ap.add_argument("--noise-db", type=float, default=-34.0, help="静音检测阈值 dB，默认 -34")
    ap.add_argument("--min-silence", type=float, default=0.65, help="判定为拖沓气口的最短静音秒数，默认 0.65s")
    ap.add_argument("--pad", type=float, default=0.08, help="字头字尾安全保留缓冲秒数，默认 0.08s")
    ap.add_argument("--export-preview", default="", help="可选：直接输出去气口后的粗剪成片 MP4 路径")
    args = ap.parse_args()

    src = Path(args.input).resolve()
    if not src.exists():
        print(f"[ERR] 输入文件不存在: {src}")
        sys.exit(1)

    total = probe_duration(src)
    p = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(src),
            "-af", f"silencedetect=noise={args.noise_db}dB:d={args.min_silence}",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )

    silences = []
    cur_start = None
    for line in p.stderr.splitlines():
        m1 = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m1:
            cur_start = float(m1.group(1))
        m2 = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m2 and cur_start is not None:
            silences.append((cur_start, float(m2.group(1))))
            cur_start = None
    if cur_start is not None:
        silences.append((cur_start, total))

    # 反推出保留的说话区间（前后保留安全缓冲 pad，防止吞字头尾音）
    keeps = []
    cursor = 0.0
    for s_start, s_end in silences:
        seg_end = min(total, s_start + args.pad)
        if seg_end - cursor >= 0.25:
            keeps.append({"start": round(cursor, 3), "end": round(seg_end, 3), "duration": round(seg_end - cursor, 3)})
        cursor = max(0.0, s_end - args.pad)
    if total - cursor >= 0.25:
        keeps.append({"start": round(cursor, 3), "end": round(total, 3), "duration": round(total - cursor, 3)})

    kept_dur = sum(k["duration"] for k in keeps)
    result = {
        "source": str(src),
        "original_duration": round(total, 3),
        "kept_duration": round(kept_dur, 3),
        "saved_seconds": round(max(0.0, total - kept_dur), 3),
        "silence_count": len(silences),
        "keep_segments": keeps,
    }
    out_json = Path(args.out).resolve()
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("=== 口播气口检测完成 ===")
    print(f"原片时长: {total:.2f}s | 检测到拖沓气口: {len(silences)} 处 | 保留有效口播: {kept_dur:.2f}s（省去 {result['saved_seconds']:.2f}s）")
    print(f"分段清单已写入: {out_json}")

    if args.export_preview and keeps:
        preview = Path(args.export_preview).resolve()
        preview.parent.mkdir(parents=True, exist_ok=True)
        v_parts, a_parts, concat_in = [], [], []
        for idx, seg in enumerate(keeps):
            v_parts.append(f"[0:v]trim=start={seg['start']}:end={seg['end']},setpts=PTS-STARTPTS[v{idx}]")
            a_parts.append(f"[0:a]atrim=start={seg['start']}:end={seg['end']},asetpts=PTS-STARTPTS[a{idx}]")
            concat_in.append(f"[v{idx}][a{idx}]")
        fc = ";".join(v_parts + a_parts) + f";{''.join(concat_in)}concat=n={len(keeps)}:v=1:a=1[vout][aout]"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                str(preview),
            ],
            check=True,
        )
        print(f"粗剪视频已导出: {preview}")


if __name__ == "__main__":
    main()
