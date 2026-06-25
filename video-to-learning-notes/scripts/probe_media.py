#!/usr/bin/env python3
"""Probe a local audio/video file with ffprobe and print compact JSON."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def run_ffprobe(path: Path) -> dict:
    if not shutil.which("ffprobe"):
        raise SystemExit("ffprobe not found. Install FFmpeg first.")

    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        str(path),
    ]
    proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.strip() or "ffprobe failed")
    return json.loads(proc.stdout)


def compact_probe(path: Path, raw: dict) -> dict:
    fmt = raw.get("format", {})
    streams = []
    for stream in raw.get("streams", []):
        streams.append(
            {
                "index": stream.get("index"),
                "type": stream.get("codec_type"),
                "codec": stream.get("codec_name"),
                "duration": stream.get("duration"),
                "width": stream.get("width"),
                "height": stream.get("height"),
                "sample_rate": stream.get("sample_rate"),
                "channels": stream.get("channels"),
            }
        )
    return {
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "format_name": fmt.get("format_name"),
        "duration_seconds": float(fmt["duration"]) if fmt.get("duration") else None,
        "bit_rate": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
        "streams": streams,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Local audio or video file")
    parser.add_argument("--raw", action="store_true", help="Print raw ffprobe JSON")
    args = parser.parse_args()

    media = args.media.expanduser().resolve()
    if not media.exists():
        raise SystemExit(f"File not found: {media}")
    if not media.is_file():
        raise SystemExit(f"Not a file: {media}")

    raw = run_ffprobe(media)
    data = raw if args.raw else compact_probe(media, raw)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
