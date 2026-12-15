#!/usr/bin/env python3
"""Step 0 helper: quantify a commercial reference video into shot overview & transition strips."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:
    sys.stderr.write(f"ERROR: Pillow (PIL) is required: {exc}\n")
    sys.exit(2)


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def probe_video(video: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate",
        "-of",
        "json",
        str(video),
    ]
    res = run_cmd(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {video}: {res.stderr.strip()}")
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v_stream:
        raise RuntimeError(f"No video stream found in {video}")
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fps_raw = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "25/1"
    num, den = (fps_raw.split("/") + ["1"])[:2]
    fps = float(num) / float(den) if float(den) else 25.0
    duration = float(data.get("format", {}).get("duration") or 0.0)
    if duration <= 0:
        raise RuntimeError(f"Invalid video duration ({duration}) for {video}")
    return {
        "width": int(v_stream["width"]),
        "height": int(v_stream["height"]),
        "fps": round(fps, 3),
        "duration_sec": round(duration, 3),
        "has_audio": a_stream is not None,
    }


def detect_cuts(video: Path, threshold: float, duration: float) -> list[float]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video),
        "-vf",
        f"select='gt(scene,{threshold})',showinfo",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd)
    times: list[float] = []
    for match in re.finditer(r"pts_time:([0-9]+(?:\.[0-9]+)?)", res.stderr):
        t = float(match.group(1))
        if 0.25 < t < duration - 0.25:
            if not times or (t - times[-1]) >= 0.4:
                times.append(round(t, 3))
    return times


def extract_frame(video: Path, timestamp: float, dst: Path, max_w: int = 420) -> Image.Image:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        f"{max(0.0, timestamp):.3f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-vf",
        f"scale='min({max_w},iw)':-2",
        str(dst),
    ]
    res = run_cmd(cmd)
    if res.returncode != 0 or not dst.is_file():
        raise RuntimeError(f"Failed to extract frame at {timestamp:.3f}s: {res.stderr.strip()}")
    return Image.open(dst).convert("RGB")


def build_grid(images: list[tuple[Image.Image, str]], cols: int, out_path: Path, bg=(18, 20, 26)) -> None:
    if not images:
        return
    w = max(im.width for im, _ in images)
    h = max(im.height for im, _ in images)
    pad = 12
    label_h = 28
    rows = (len(images) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + label_h + pad) + pad), bg)
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for idx, (im, label) in enumerate(images):
        r, c = divmod(idx, cols)
        x = pad + c * (w + pad)
        y = pad + r * (h + label_h + pad)
        canvas.paste(im, (x, y + label_h))
        draw.rectangle([x, y, x + w, y + label_h - 2], fill=(32, 36, 46))
        draw.text((x + 6, y + 7), label, fill=(240, 244, 250), font=font)
    canvas.save(out_path, quality=92)


def main() -> int:
    parser = argparse.ArgumentParser(description="Quantify a reference TVC video into shot overview and transition strips.")
    parser.add_argument("--video", required=True, help="Path to reference .mp4 video")
    parser.add_argument("--output-dir", required=True, help="Directory to save overview, strips, and JSON")
    parser.add_argument("--scene-threshold", type=float, default=0.30, help="FFmpeg scene cut threshold (default 0.30)")
    parser.add_argument("--max-transitions", type=int, default=4, help="Number of transition zoom strips to render")
    args = parser.parse_args()

    video = Path(args.video).expanduser().resolve()
    if not video.is_file():
        sys.stderr.write(f"ERROR: reference video not found: {video}\n")
        return 1

    out_dir = Path(args.output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        meta = probe_video(video)
    except Exception as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 1

    cuts = detect_cuts(video, args.scene_threshold, meta["duration_sec"])
    boundaries = [0.0] + cuts + [meta["duration_sec"]]
    segments = [
        {
            "index": i + 1,
            "start_sec": round(boundaries[i], 3),
            "end_sec": round(boundaries[i + 1], 3),
            "duration_sec": round(boundaries[i + 1] - boundaries[i], 3),
        }
        for i in range(len(boundaries) - 1)
    ]

    # Pick 9 representative timestamps for the 3x3 overview grid
    if len(segments) >= 9:
        step = len(segments) / 9.0
        overview_ts = [
            round((segments[int(i * step)]["start_sec"] + segments[int(i * step)]["end_sec"]) / 2.0, 3)
            for i in range(9)
        ]
    else:
        dur = meta["duration_sec"]
        overview_ts = [round(dur * (i + 0.5) / 9.0, 3) for i in range(9)]

    fps = meta["fps"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        overview_imgs = []
        for idx, ts in enumerate(overview_ts, 1):
            im = extract_frame(video, ts, tmp_path / f"ov_{idx}.png", max_w=360)
            frame_no = int(round(ts * fps))
            overview_imgs.append((im, f"S{idx} {ts:.2f}s (f{frame_no})"))
        overview_path = out_dir / "overview_9shots.jpg"
        build_grid(overview_imgs, cols=3, out_path=overview_path)

        transition_files: list[str] = []
        for idx, cut_t in enumerate(cuts[: args.max_transitions], 1):
            strip_imgs = []
            for offset in (-0.20, -0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15, 0.20):
                t = max(0.0, min(meta["duration_sec"] - 0.02, cut_t + offset))
                im = extract_frame(video, t, tmp_path / f"tr_{idx}_{offset:+.2f}.png", max_w=220)
                fno = int(round(t * fps))
                strip_imgs.append((im, f"f{fno} {t:.2f}s"))
            tr_path = out_dir / f"transition_{idx:02d}_at_{cut_t:.2f}s.jpg"
            build_grid(strip_imgs, cols=9, out_path=tr_path)
            transition_files.append(tr_path.name)

    summary = {
        "video_name": video.name,
        "meta": meta,
        "detected_cuts_sec": cuts,
        "segments": segments,
        "overview_9shots": overview_path.name,
        "transition_strips": transition_files,
    }
    summary_path = out_dir / "analysis_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: analyzed {video.name} ({meta['width']}x{meta['height']} @ {meta['fps']}fps, {meta['duration_sec']}s, {len(cuts)} cuts)")
    print(f"SUMMARY: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
