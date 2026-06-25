#!/usr/bin/env python3
"""Conservative MiMo-compatible ASR helper.

Credentials must be provided at runtime through MIMO_API_KEY or API_KEY.
Check current provider limits before using this script.
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import math
import os
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path


def require_tool(name: str) -> None:
    if not shutil.which(name):
        raise SystemExit(f"{name} not found. Install FFmpeg first.")


def media_duration(path: Path) -> float:
    require_tool("ffprobe")
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.strip() or "ffprobe failed")
    return float(proc.stdout.strip())


def extract_segment(src: Path, dst: Path, start: float, duration: float) -> None:
    require_tool("ffmpeg")
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        f"{start:.3f}",
        "-t",
        f"{duration:.3f}",
        "-i",
        str(src),
        "-vn",
        "-acodec",
        "libmp3lame",
        "-b:a",
        "96k",
        str(dst),
    ]
    proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "ffmpeg segment extraction failed")


def build_segments(total: float, segment_seconds: int, overlap_seconds: int) -> list[dict]:
    if segment_seconds <= overlap_seconds:
        raise SystemExit("segment-seconds must be greater than overlap-seconds")
    segments = []
    step = segment_seconds - overlap_seconds
    start = 0.0
    index = 0
    while start < total:
        end = min(total, start + segment_seconds)
        segments.append({"index": index, "start": start, "end": end, "duration": end - start})
        index += 1
        if end >= total:
            break
        start += step
    return segments


def post_json(url: str, api_key: str, body: dict, timeout: int) -> dict:
    payload = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_text(response: dict) -> str:
    choices = response.get("choices") or []
    if not choices:
        return ""
    message = choices[0].get("message") or {}
    content = message.get("content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                parts.append(str(item.get("text") or item.get("content") or ""))
            else:
                parts.append(str(item))
        return "\n".join(part for part in parts if part).strip()
    return str(content).strip()


def transcribe_one(args: argparse.Namespace, segment: dict, audio_path: Path) -> dict:
    data = base64.b64encode(audio_path.read_bytes()).decode("ascii")
    b64_mb = len(data.encode("ascii")) / (1024 * 1024)
    if b64_mb > args.max_base64_mb:
        raise RuntimeError(
            f"segment {segment['index']} base64 size {b64_mb:.2f} MB exceeds "
            f"configured {args.max_base64_mb:.2f} MB"
        )

    body = {
        "model": args.model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请逐字转写这段中文音频，保留主要口语内容。"},
                    {
                        "type": "input_audio",
                        "input_audio": {
                            "data": f"data:audio/mpeg;base64,{data}",
                            "format": "mp3",
                        },
                    },
                ],
            }
        ],
        "asr_options": {"language": args.language},
    }

    url = args.base_url.rstrip("/") + "/chat/completions"
    delay = args.initial_backoff
    last_error = None
    for attempt in range(args.retries + 1):
        try:
            response = post_json(url, args.api_key, body, args.timeout)
            return {
                **segment,
                "audio_path": str(audio_path),
                "base64_mb": round(b64_mb, 3),
                "finish_reason": (response.get("choices") or [{}])[0].get("finish_reason"),
                "text": extract_text(response),
                "raw_response": response if args.keep_raw else None,
            }
        except urllib.error.HTTPError as exc:
            status = exc.code
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            last_error = f"HTTP {status}: {detail}"
            if status == 429:
                time.sleep(delay)
                delay *= 2
                continue
            if 500 <= status < 600:
                time.sleep(delay)
                delay *= 2
                continue
            break
        except Exception as exc:  # noqa: BLE001 - preserve failure details for rerun.
            last_error = repr(exc)
            time.sleep(delay)
            delay *= 2
    return {**segment, "audio_path": str(audio_path), "error": last_error, "text": ""}


def write_outputs(out_dir: Path, results: list[dict]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "segments.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    lines = []
    for item in sorted(results, key=lambda x: x["index"]):
        start = item["start"]
        end = item["end"]
        text = item.get("text", "").strip()
        error = item.get("error")
        lines.append(f"[{start:07.2f}-{end:07.2f}]")
        lines.append(text if text else f"[TRANSCRIPTION_FAILED: {error}]")
        lines.append("")
    (out_dir / "transcript.txt").write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Local audio or video file")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--base-url", default=os.environ.get("MIMO_BASE_URL", ""))
    parser.add_argument("--api-key", default=os.environ.get("MIMO_API_KEY") or os.environ.get("API_KEY", ""))
    parser.add_argument("--model", default="mimo-v2.5-asr")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--segment-seconds", type=int, default=150)
    parser.add_argument("--overlap-seconds", type=int, default=2)
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--max-base64-mb", type=float, default=9.5)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--initial-backoff", type=int, default=15)
    parser.add_argument("--keep-segments", action="store_true")
    parser.add_argument("--keep-raw", action="store_true")
    args = parser.parse_args()

    if not args.base_url:
        raise SystemExit("Missing --base-url or MIMO_BASE_URL")
    if not args.api_key:
        raise SystemExit("Missing --api-key or MIMO_API_KEY/API_KEY")
    if args.concurrency < 1 or args.concurrency > 3:
        raise SystemExit("Use conservative concurrency between 1 and 3")

    media = args.media.expanduser().resolve()
    if not media.exists():
        raise SystemExit(f"File not found: {media}")

    total = media_duration(media)
    segments = build_segments(total, args.segment_seconds, args.overlap_seconds)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    temp_parent = args.output_dir / "segments" if args.keep_segments else Path(tempfile.mkdtemp())
    temp_parent.mkdir(parents=True, exist_ok=True)

    audio_paths = []
    try:
        for segment in segments:
            audio_path = temp_parent / f"segment_{segment['index']:04d}.mp3"
            extract_segment(media, audio_path, segment["start"], segment["duration"])
            audio_paths.append(audio_path)

        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            futures = [
                pool.submit(transcribe_one, args, segment, audio_path)
                for segment, audio_path in zip(segments, audio_paths)
            ]
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                results.append(result)
                status = "ok" if result.get("text") else "failed"
                print(f"segment {result['index']} {status}", flush=True)

        write_outputs(args.output_dir, results)
        failures = [item for item in results if not item.get("text")]
        if failures:
            raise SystemExit(f"{len(failures)} segment(s) failed; see segments.json")
    finally:
        if not args.keep_segments and temp_parent.exists():
            for child in temp_parent.glob("*"):
                child.unlink(missing_ok=True)
            temp_parent.rmdir()


if __name__ == "__main__":
    main()
