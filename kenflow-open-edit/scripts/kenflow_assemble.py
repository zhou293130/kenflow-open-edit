#!/usr/bin/env python3
"""KenFlow Open Edit - FFmpeg 自动拼片 + 口播音轨同步 + BGM 挖频闪避混音 + 可选 SRT 字幕压制"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def run_ff(args):
    res = subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if res.returncode != 0:
        print("[ERR] FFmpeg:", res.stderr)
        sys.exit(1)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out or 0.0)


def esc_sub_path(p: Path) -> str:
    return p.resolve().as_posix().replace(":", "\\:").replace("'", "\\'")


def main():
    ap = argparse.ArgumentParser(description="Assemble rendered clips + optional voice/BGM/SRT into final MP4")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--clips", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    plan_path = Path(args.plan).resolve()
    clips_dir = Path(args.clips).resolve()
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    manifest_path = clips_dir / "rendered_manifest.json"
    if not manifest_path.exists():
        print("[ERR] 未找到 rendered_manifest.json，请先运行 kenflow_render.mjs")
        sys.exit(1)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    concat_file = clips_dir / "concat_list.txt"
    lines = []
    for item in manifest:
        p = Path(item["file"]).resolve().as_posix().replace("'", "'\\''")
        lines.append(f"file '{p}'")
    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    video_only = clips_dir / "_concat_video.mp4"
    run_ff(["-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(video_only)])

    # 若配置了 SRT 字幕，自动压制清晰黑描边字幕
    sub_rel = str(plan.get("subtitles", "") or "").strip()
    sub_path = (plan_path.parent / sub_rel).resolve() if sub_rel else None
    video_for_mux = video_only
    if sub_path and sub_path.exists():
        sub_video = clips_dir / "_subtitled_video.mp4"
        style = "FontName=Microsoft YaHei,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Shadow=1,MarginV=34"
        run_ff([
            "-i", str(video_only),
            "-vf", f"subtitles='{esc_sub_path(sub_path)}':force_style='{style}'",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-an",
            str(sub_video),
        ])
        video_for_mux = sub_video

    voice_rel = str(plan.get("voiceover", "") or "").strip()
    bgm_rel = str(plan.get("bgm", "") or "").strip()
    voice_path = (plan_path.parent / voice_rel).resolve() if voice_rel else None
    bgm_path = (plan_path.parent / bgm_rel).resolve() if bgm_rel else None
    has_voice = bool(voice_path and voice_path.exists())
    has_bgm = bool(bgm_path and bgm_path.exists())

    vid_dur = probe_duration(video_for_mux)
    if has_voice:
        vox_dur = probe_duration(voice_path)
        if vox_dur > vid_dur + 0.5:
            pad_sec = round(vox_dur - vid_dur + 0.3, 2)
            print(f"[INFO] 检测到口播音轨 ({vox_dur:.1f}s) 长于画面 ({vid_dur:.1f}s)，自动补齐尾帧 {pad_sec}s 防止截断人声...")
            padded_video = clips_dir / "_padded_video.mp4"
            run_ff([
                "-i", str(video_for_mux),
                "-vf", f"tpad=stop_mode=clone:stop_duration={pad_sec}",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-an",
                str(padded_video),
            ])
            video_for_mux = padded_video

    if has_voice and has_bgm:
        # 清晰人声 + BGM 2400Hz 挖频避让人声 + 侧链呼吸感 + 防爆音峰值保护
        fc = (
            "[1:a]highpass=f=95,loudnorm=I=-13.5:TP=-1.5:LRA=7[v];"
            "[2:a]aloop=loop=-1:size=2e+09,equalizer=f=420:t=q:w=1.0:g=-2.0,"
            "equalizer=f=2400:t=q:w=0.7:g=-4.5,loudnorm=I=-21.0:TP=-2.0:LRA=5[b];"
            "[b][v]sidechaincompress=threshold=0.04:ratio=3.2:attack=25:release=240:makeup=1.0[bd];"
            "[v][bd]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            "alimiter=level=0:limit=0.90:attack=4:release=45[aout]"
        )
        run_ff([
            "-i", str(video_for_mux), "-i", str(voice_path), "-i", str(bgm_path),
            "-filter_complex", fc,
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(out_path),
        ])
    elif has_voice:
        run_ff([
            "-i", str(video_for_mux), "-i", str(voice_path),
            "-af", "highpass=f=95,loudnorm=I=-13.5:TP=-1.5:LRA=7,alimiter=level=0:limit=0.90",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(out_path),
        ])
    elif has_bgm:
        run_ff([
            "-i", str(video_for_mux), "-stream_loop", "-1", "-i", str(bgm_path),
            "-af", "loudnorm=I=-16.0:TP=-1.5:LRA=7",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(out_path),
        ])
    else:
        run_ff([
            "-i", str(video_for_mux), "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
            str(out_path),
        ])

    print(f"=== 成片合成完成: {out_path} ({out_path.stat().st_size // 1024} KB) ===")


if __name__ == "__main__":
    main()
