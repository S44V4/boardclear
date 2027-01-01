"""Bounded FFmpeg adapters. Timing and image analysis belong in boardclear_core."""

import json
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from threading import Timer

import numpy as np
from boardclear_core.timeline import DecodeError, Frame, Stamp, select_frames

# Owner upload limits, plus CPU and pipe bounds for local analysis.
MAX_BYTES, MAX_MS = 500_000_000, 900_000
MAX_PIXELS = 3840 * 2160  # reject inputs larger than UHD for this decoder
MAX_FPS = 120  # bounds timestamp table size, including high-rate phone footage
MAX_FRAMES = MAX_MS * MAX_FPS // 1000
PROBE_TIMEOUT, DECODE_TIMEOUT = 180, 1200  # seconds per process
# Disallow playlists and network protocols. FFmpeg auto-detects these local containers.
FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi"


@dataclass(frozen=True)
class Probe:
    width: int
    height: int
    duration_ms: int
    time_base: Fraction
    frame_count: int
    stamps: tuple[Stamp, ...]


def _input(path: Path) -> list[str]:
    try:
        if not path.is_file() or not 0 < path.stat().st_size <= MAX_BYTES:
            raise DecodeError("Missing, empty or oversized video")
        return [
            "-protocol_whitelist",
            "file",
            "-format_whitelist",
            FORMATS,
            "-threads",
            "1",
            "-i",
            str(path.resolve(strict=True)),
        ]
    except OSError:
        raise DecodeError("Cannot access local video") from None


def _inspect(path: Path, args: list[str]) -> dict[str, object]:
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", *args, "-of", "json", *_input(path)]
    try:
        data = subprocess.run(
            cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=PROBE_TIMEOUT, check=True
        )
        if data.stderr:
            raise DecodeError("Corrupt video stream")
        result = json.loads(data.stdout)
        if not isinstance(result, dict):
            raise DecodeError("Invalid video metadata")
        return result
    except FileNotFoundError:
        raise DecodeError("ffprobe is required on PATH") from None
    except subprocess.TimeoutExpired:
        raise DecodeError("Video probe timed out") from None
    except (subprocess.CalledProcessError, OSError, json.JSONDecodeError):
        raise DecodeError("Unsupported or corrupt video") from None


def probe(path: Path, fps: int) -> Probe:
    if not 0 < fps <= MAX_FPS:
        raise DecodeError("Invalid target frame rate")
    info = _inspect(path, ["-show_entries", "stream=width,height,time_base:format=duration"])
    try:
        streams, container = info["streams"], info["format"]
        if not isinstance(streams, list) or not streams or not isinstance(container, dict):
            raise DecodeError("No video stream")
        stream = streams[0]
        width, height = int(stream["width"]), int(stream["height"])
        duration = Fraction(container["duration"]) * 1000
        time_base = Fraction(stream["time_base"])
        if min(width, height) <= 0 or width * height > MAX_PIXELS or not 0 < duration <= MAX_MS:
            raise DecodeError("Video exceeds resolution or duration limits")
        pictures = _inspect(
            path,
            [
                "-read_intervals",
                f"%+#{MAX_FRAMES + 1}",
                "-show_entries",
                "frame=best_effort_timestamp",
            ],
        )["frames"]
        if not isinstance(pictures, list) or not 0 < len(pictures) <= MAX_FRAMES:
            raise DecodeError("Missing or excessive video frames")
        pts = [int(frame["best_effort_timestamp"]) for frame in pictures]
        if (pts[-1] - pts[0]) * time_base * 1000 > MAX_MS:
            raise DecodeError("Video timeline exceeds duration limit")
        stamps = select_frames(pts, time_base, fps)
        return Probe(width, height, round(duration), time_base, len(pts), stamps)
    except DecodeError:
        raise
    except (KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError):
        raise DecodeError("Corrupt or incomplete video timing metadata") from None


def decode(path: Path, fps: int, size: tuple[int, int]) -> Iterator[Frame]:
    """Stream RGB frames, retaining the original picture timestamps, even for VFR."""
    width, height = size
    if min(size) <= 0 or width * height > MAX_PIXELS:
        raise DecodeError("Invalid output dimensions")
    meta = probe(path, fps)
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        *_input(path),
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-dn",
        "-filter_threads",
        "1",
        "-vf",
        f"scale={width}:{height}:flags=area",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        raise DecodeError("FFmpeg is required on PATH") from None
    watchdog = Timer(DECODE_TIMEOUT, proc.kill)
    watchdog.start()
    try:
        assert proc.stdout is not None
        selected = {s.index: s for s in meta.stamps}
        n = width * height * 3
        for i in range(meta.frame_count):
            data = proc.stdout.read(n)
            if len(data) != n:
                raise DecodeError("Corrupt or truncated frame stream")
            if i in selected:
                yield Frame(selected[i], np.frombuffer(data, np.uint8).reshape(height, width, 3))
        if proc.stdout.read(1) or proc.wait():
            raise DecodeError("Frame count mismatch or decoder failure")
    finally:
        watchdog.cancel()
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        if proc.stdout:
            proc.stdout.close()
