#!/usr/bin/env python3
"""Gate 1 / 2 / 3 deterministic inspection suite for neon-flow-tvc.

Subcommands:
  dark-check    Composite transparent cutout PNGs on dark backdrop & measure edge halo risk.
  strip12       Extract 12 evenly spaced frames from a Flow clip (optionally side-by-side with hero cutout).
  audio-check   Screen Flow clip audio tracks for silence vs tonal/music contamination.
  lint-project  Scan project config & optional code dir for stale brand residue, WCAG contrast & prompt suffixes.
  contact9      Build a 3x3 final QA contact sheet from a draft or final video.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:
    sys.stderr.write(f"ERROR: Pillow (PIL) is required: {exc}\n")
    sys.exit(2)


STALE_BRAND_TOKENS = [
    "喜茶",
    "HEYTEA",
    "瑞幸",
    "luckin",
    "霸王茶姬",
    "CHAGEE",
    "茶百道",
    "ChaPanda",
    "Manner",
    "好利来",
    "Holiland",
    "杨枝甘露",
    "西米",
    "海盐坚果",
    "太妃榛香",
    "初雪苹果糖",
    "半熟芝士",
]


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    s = hex_color.strip().lstrip("#")
    if len(s) != 6 or not re.fullmatch(r"[0-9A-Fa-f]{6}", s):
        raise ValueError(f"Invalid hex color: {hex_color}")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def wcag_contrast(hex_a: str, hex_b: str) -> float:
    la = relative_luminance(hex_to_rgb(hex_a))
    lb = relative_luminance(hex_to_rgb(hex_b))
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def probe_duration(video: Path) -> float:
    res = run_cmd([
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video),
    ])
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError(f"ffprobe failed for {video}: {res.stderr.strip()}")
    dur = float(res.stdout.strip())
    if dur <= 0:
        raise RuntimeError(f"Non-positive duration for {video}")
    return dur


def extract_frame(video: Path, ts: float, dst: Path, max_w: int = 360) -> Image.Image:
    res = run_cmd([
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        f"{max(0.0, ts):.3f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-vf",
        f"scale='min({max_w},iw)':-2",
        str(dst),
    ])
    if res.returncode != 0 or not dst.is_file():
        raise RuntimeError(f"Frame extraction failed at {ts:.2f}s: {res.stderr.strip()}")
    return Image.open(dst).convert("RGB")


def cmd_dark_check(args: argparse.Namespace) -> int:
    tiles: list[tuple[Image.Image, str]] = []
    warnings: list[str] = []
    dark_bg = (14, 17, 24)
    tile_w, tile_h = 480, 480

    for raw in args.inputs:
        p = Path(raw).expanduser().resolve()
        if not p.is_file():
            sys.stderr.write(f"ERROR: cutout file not found: {p}\n")
            return 1
        im = Image.open(p).convert("RGBA")
        # Measure bright semi-transparent boundary pixels (white halo risk)
        px = im.load()
        w, h = im.size
        step = max(1, min(w, h) // 160)
        edge_total = 0
        bright_halo = 0
        for y in range(0, h, step):
            for x in range(0, w, step):
                r, g, b, a = px[x, y]
                if 15 < a < 235:
                    edge_total += 1
                    if (r + g + b) / 3.0 > 225:
                        bright_halo += 1
        halo_pct = (bright_halo / edge_total * 100.0) if edge_total else 0.0
        flag = "HALO_WARN" if halo_pct > 25.0 else "OK"
        if flag == "HALO_WARN":
            warnings.append(f"{p.name}: bright edge halo {halo_pct:.1f}%")

        # Fit cutout into dark tile
        im.thumbnail((tile_w - 32, tile_h - 32))
        tile = Image.new("RGB", (tile_w, tile_h), dark_bg)
        ox = (tile_w - im.width) // 2
        oy = (tile_h - im.height) // 2
        tile.paste(im, (ox, oy), mask=im.split()[3])
        tiles.append((tile, f"{p.name} | edgeHalo={halo_pct:.1f}% [{flag}]"))

    cols = min(3, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    pad, label_h = 14, 30
    canvas = Image.new("RGB", (cols * (tile_w + pad) + pad, rows * (tile_h + label_h + pad) + pad), (8, 10, 14))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for idx, (tile, label) in enumerate(tiles):
        r, c = divmod(idx, cols)
        x = pad + c * (tile_w + pad)
        y = pad + r * (tile_h + label_h + pad)
        canvas.paste(tile, (x, y + label_h))
        draw.rectangle([x, y, x + tile_w, y + label_h - 2], fill=(28, 32, 42))
        draw.text((x + 8, y + 8), label, fill=(242, 245, 250), font=font)

    out = Path(args.output).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=92)
    print(f"OK: wrote dark-check board -> {out} ({len(tiles)} cutouts, {len(warnings)} halo warnings)")
    for w_msg in warnings:
        print(f"WARN: {w_msg}")
    return 0


def cmd_strip12(args: argparse.Namespace) -> int:
    video = Path(args.video).expanduser().resolve()
    if not video.is_file():
        sys.stderr.write(f"ERROR: video not found: {video}\n")
        return 1
    try:
        dur = probe_duration(video)
    except Exception as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 1

    ref_im = None
    if args.ref_image:
        rp = Path(args.ref_image).expanduser().resolve()
        if not rp.is_file():
            sys.stderr.write(f"ERROR: ref-image not found: {rp}\n")
            return 1
        ref_raw = Image.open(rp).convert("RGBA")
        bg = Image.new("RGB", ref_raw.size, (22, 26, 34))
        bg.paste(ref_raw, (0, 0), mask=ref_raw.split()[3])
        ref_im = bg

    times = [round(dur * (i + 0.5) / 12.0, 2) for i in range(12)]
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        frames = [(extract_frame(video, t, tmp_path / f"f{i:02d}.png", max_w=280), f"#{i:02d} {t:.2f}s") for i, t in enumerate(times, 1)]

    fw = max(im.width for im, _ in frames)
    fh = max(im.height for im, _ in frames)
    pad, label_h = 10, 24
    cols, rows = 4, 3
    grid_w = cols * (fw + pad) + pad
    grid_h = rows * (fh + label_h + pad) + pad
    ref_panel_w = (fw + pad * 2) if ref_im is not None else 0

    canvas = Image.new("RGB", (ref_panel_w + grid_w, grid_h), (14, 16, 22))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    if ref_im is not None:
        ref_copy = ref_im.copy()
        ref_copy.thumbnail((fw, grid_h - label_h - pad * 2))
        rx = pad + (fw - ref_copy.width) // 2
        ry = label_h + pad + (grid_h - label_h - pad * 2 - ref_copy.height) // 2
        draw.rectangle([pad, pad, pad + fw, pad + label_h - 2], fill=(42, 54, 74))
        draw.text((pad + 6, pad + 6), "REF HERO STILL", fill=(255, 255, 255), font=font)
        canvas.paste(ref_copy, (rx, ry))

    for idx, (im, label) in enumerate(frames):
        r, c = divmod(idx, cols)
        x = ref_panel_w + pad + c * (fw + pad)
        y = pad + r * (fh + label_h + pad)
        draw.rectangle([x, y, x + fw, y + label_h - 2], fill=(28, 32, 42))
        draw.text((x + 6, y + 6), label, fill=(240, 244, 250), font=font)
        canvas.paste(im, (x, y + label_h))

    out = Path(args.output).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=92)
    print(f"OK: wrote 12-frame strip -> {out} (duration={dur:.2f}s)")
    return 0


def analyze_wav_purity(wav_path: Path) -> dict:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    if nframes < sr // 4:
        return {"status": "NEAR_SILENT", "rms_db": -99.0, "active_ratio": 0.0, "tonal_window_ratio": 0.0}

    samples = [s[0] / 32768.0 for s in struct.iter_unpack("<h", raw)]
    rms = math.sqrt(sum(x * x for x in samples) / len(samples))
    rms_db = 20.0 * math.log10(max(rms, 1e-6))

    # Split into 0.25s windows; inspect sustained energy & zero-crossing stability (proxy for music/piano vs dry impulsive foley)
    win = max(1, sr // 4)
    active_wins = 0
    tonal_wins = 0
    total_wins = max(1, len(samples) // win)
    for i in range(total_wins):
        chunk = samples[i * win : (i + 1) * win]
        w_rms = math.sqrt(sum(x * x for x in chunk) / len(chunk))
        if w_rms > 0.015:
            active_wins += 1
            # Low zero-crossing rate with steady envelope often indicates melodic piano/synth pad
            zcr = sum(1 for a, b in zip(chunk, chunk[1:]) if (a >= 0) != (b >= 0)) / len(chunk)
            peak = max(abs(x) for x in chunk)
            crest = peak / max(w_rms, 1e-6)
            if zcr < 0.14 and crest < 4.5:
                tonal_wins += 1

    active_ratio = round(active_wins / total_wins, 3)
    tonal_ratio = round(tonal_wins / max(1, active_wins), 3) if active_wins else 0.0
    if rms_db < -42.0 or active_ratio < 0.05:
        status = "NEAR_SILENT"
    elif tonal_ratio >= 0.55 and active_ratio >= 0.45:
        status = "POSSIBLE_MUSIC_CONTAMINATION_LISTEN_CHECK"
    else:
        status = "CLEAN_FOLEY_CANDIDATE"
    return {
        "status": status,
        "rms_db": round(rms_db, 2),
        "active_ratio": active_ratio,
        "tonal_window_ratio": tonal_ratio,
    }


def cmd_audio_check(args: argparse.Namespace) -> int:
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for idx, raw in enumerate(args.videos, 1):
            vp = Path(raw).expanduser().resolve()
            if not vp.is_file():
                sys.stderr.write(f"ERROR: video not found: {vp}\n")
                return 1
            probe = run_cmd([
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a",
                "-show_entries",
                "stream=codec_name",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(vp),
            ])
            if not probe.stdout.strip():
                results.append({"video": vp.name, "status": "NO_AUDIO"})
                continue
            wav_dst = tmp_path / f"a{idx}.wav"
            ex = run_cmd([
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(vp),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(wav_dst),
            ])
            if ex.returncode != 0 or not wav_dst.is_file():
                results.append({"video": vp.name, "status": "AUDIO_EXTRACT_FAILED"})
                continue
            metrics = analyze_wav_purity(wav_dst)
            results.append({"video": vp.name, **metrics})

    out = Path(args.output).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    for item in results:
        print(f"{item['video']}: {item['status']} (rms={item.get('rms_db', 'n/a')} dB, tonal={item.get('tonal_window_ratio', 'n/a')})")
    return 0


def cmd_lint_project(args: argparse.Namespace) -> int:
    cfg_path = Path(args.config).expanduser().resolve()
    if not cfg_path.is_file():
        sys.stderr.write(f"ERROR: config file not found: {cfg_path}\n")
        return 1
    try:
        cfg_text = cfg_path.read_text(encoding="utf-8")
        cfg = json.loads(cfg_text)
    except Exception as exc:
        sys.stderr.write(f"ERROR: invalid JSON config: {exc}\n")
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    current_brand = (args.brand or cfg.get("brand_name") or "").strip()
    sku_names = " ".join(str(s.get("name", "")) for s in cfg.get("skus", []))
    allowed_context = f"{current_brand} {sku_names}".lower()

    # 1. Check stale brand residue in config and optional code dir
    targets: list[tuple[str, str]] = [(cfg_path.name, cfg_text)]
    if args.code_dir:
        cdir = Path(args.code_dir).expanduser().resolve()
        if not cdir.is_dir():
            errors.append(f"code-dir does not exist: {cdir}")
        else:
            for p in sorted(cdir.rglob("*")):
                if p.is_file() and p.suffix.lower() in {".ts", ".tsx", ".js", ".jsx", ".json", ".css", ".py", ".md"}:
                    targets.append((str(p.relative_to(cdir)), p.read_text(encoding="utf-8", errors="ignore")))

    for label, text in targets:
        lower_text = text.lower()
        for tok in STALE_BRAND_TOKENS:
            if tok.lower() in allowed_context:
                continue
            if tok.lower() in lower_text:
                errors.append(f"Stale brand/ingredient residue '{tok}' found in {label}")

    # 2. Check palette & scene WCAG contrast
    pal = cfg.get("palette", {})
    if pal.get("primary_text_hex") and pal.get("background_hex"):
        try:
            ratio = wcag_contrast(pal["primary_text_hex"], pal["background_hex"])
            if ratio < 3.0:
                errors.append(f"Palette primary_text_hex vs background_hex contrast too low: {ratio}:1 (< 3.0)")
            elif ratio < 4.5:
                warnings.append(f"Palette contrast {ratio}:1 is only suitable for large display text (< 4.5)")
        except ValueError as exc:
            errors.append(str(exc))

    for sc in cfg.get("scenes", []):
        if sc.get("text_hex") and sc.get("bg_hex"):
            try:
                ratio = wcag_contrast(sc["text_hex"], sc["bg_hex"])
                if ratio < 3.0:
                    errors.append(f"Scene {sc.get('id', '?')} text contrast too low: {ratio}:1 (< 3.0)")
                elif ratio < 4.5:
                    warnings.append(f"Scene {sc.get('id', '?')} contrast {ratio}:1 (< 4.5)")
            except ValueError as exc:
                errors.append(str(exc))

    # 3. Check Flow clip prompts, I2V first frames & trim windows
    for clip in cfg.get("flow_clips", []):
        slot = clip.get("slot", "?")
        prompt = str(clip.get("prompt_en", ""))
        lower_p = prompt.lower()
        if "no music" not in lower_p and "no background music" not in lower_p:
            errors.append(f"Flow clip {slot} prompt_en missing audio-suppression suffix ('NO background music / NO music')")
        if "foley" not in lower_p and "asmr" not in lower_p:
            warnings.append(f"Flow clip {slot} prompt_en does not specify dry ASMR/foley audio")
        if clip.get("mode") == "I2V" and not clip.get("first_frame_png"):
            errors.append(f"Flow clip {slot} set to I2V but missing first_frame_png")
        t0, t1 = clip.get("trim_start_sec", 0), clip.get("trim_end_sec", 0)
        if t1 <= t0:
            errors.append(f"Flow clip {slot} has invalid trim window [{t0}, {t1}]")

    if args.check_files:
        base = cfg_path.parent
        paths_to_check = []
        for s in cfg.get("skus", []):
            if s.get("hero_cutout_png"):
                paths_to_check.append(("sku.hero_cutout_png", s["hero_cutout_png"]))
        if cfg.get("assets", {}).get("overhead_90deg_bg"):
            paths_to_check.append(("assets.overhead_90deg_bg", cfg["assets"]["overhead_90deg_bg"]))
        for rel in paths_to_check:
            fp = Path(rel[1])
            if not fp.is_absolute():
                fp = (base / fp).resolve()
            if not fp.is_file():
                errors.append(f"Missing asset file for {rel[0]}: {rel[1]}")

    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"LINT FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"LINT PASSED: 0 error(s), {len(warnings)} warning(s)")
    return 0


def cmd_contact9(args: argparse.Namespace) -> int:
    video = Path(args.video).expanduser().resolve()
    if not video.is_file():
        sys.stderr.write(f"ERROR: video not found: {video}\n")
        return 1
    try:
        dur = probe_duration(video)
    except Exception as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 1

    if args.timestamps:
        times = [float(x.strip()) for x in args.timestamps.split(",") if x.strip()]
        if len(times) != 9:
            sys.stderr.write(f"ERROR: expected 9 timestamps, got {len(times)}\n")
            return 1
    else:
        times = [round(dur * (i + 0.5) / 9.0, 2) for i in range(9)]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        frames = [(extract_frame(video, t, tmp_path / f"c{i}.png", max_w=360), f"#{i} {t:.2f}s") for i, t in enumerate(times, 1)]

    fw = max(im.width for im, _ in frames)
    fh = max(im.height for im, _ in frames)
    pad, label_h = 12, 26
    canvas = Image.new("RGB", (3 * (fw + pad) + pad, 3 * (fh + label_h + pad) + pad), (14, 16, 22))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for idx, (im, label) in enumerate(frames):
        r, c = divmod(idx, 3)
        x = pad + c * (fw + pad)
        y = pad + r * (fh + label_h + pad)
        draw.rectangle([x, y, x + fw, y + label_h - 2], fill=(30, 34, 44))
        draw.text((x + 6, y + 6), label, fill=(242, 246, 252), font=font)
        canvas.paste(im, (x, y + label_h))

    out = Path(args.output).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=92)
    print(f"OK: wrote 9-grid contact sheet -> {out}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Gate 1/2/3 inspection CLI for neon-flow-tvc")
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("dark-check", help="Check transparent cutout PNGs on dark backdrop")
    p1.add_argument("--inputs", nargs="+", required=True)
    p1.add_argument("--output", required=True)

    p2 = sub.add_parser("strip12", help="Extract 12-frame QA strip from Flow clip")
    p2.add_argument("--video", required=True)
    p2.add_argument("--ref-image")
    p2.add_argument("--output", required=True)

    p3 = sub.add_parser("audio-check", help="Screen Flow clip audio tracks for tonal music contamination")
    p3.add_argument("--videos", nargs="+", required=True)
    p3.add_argument("--output", required=True)

    p4 = sub.add_parser("lint-project", help="Lint project config and code for stale residue and contrast")
    p4.add_argument("--config", required=True)
    p4.add_argument("--brand", default="")
    p4.add_argument("--code-dir")
    p4.add_argument("--check-files", action="store_true")

    p5 = sub.add_parser("contact9", help="Create 3x3 final QA contact sheet")
    p5.add_argument("--video", required=True)
    p5.add_argument("--timestamps", help="Optional 9 comma-separated timestamps in seconds")
    p5.add_argument("--output", required=True)

    args = parser.parse_args()
    dispatch = {
        "dark-check": cmd_dark_check,
        "strip12": cmd_strip12,
        "audio-check": cmd_audio_check,
        "lint-project": cmd_lint_project,
        "contact9": cmd_contact9,
    }
    return dispatch[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
