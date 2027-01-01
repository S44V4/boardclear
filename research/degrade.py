"""Synthetic seat-camera stress test. Visual track only."""
import argparse
import json
import subprocess
import tempfile

from fetch_samples import MANIFEST, digest
from pathlib import Path

import cv2 as cv
import numpy as np


def phone_frame(frame, t, rng, width):
    h, w = frame.shape[:2]
    # Project the board onto an off-axis plane, then apply camera motion.
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    quad = np.float32([[.02, .02], [.965, .145], [.99, .89], [.01, .985]]) * [w, h]
    centre = np.array([w / 2, h / 2])
    zoom = 1.04 + .07 * np.sin(t / 9)
    drift = [.035 * w * np.sin(t / 5), .024 * h * np.cos(t / 7)]
    shake = rng.normal(0, [.0035 * w, .004 * h])
    dst = (quad - centre) * zoom + centre + drift + shake
    H = cv.getPerspectiveTransform(src, dst.astype(np.float32))
    view = cv.warpPerspective(frame, H, (w, h), borderMode=cv.BORDER_REPLICATE)
    target = (width, max(2, round(h * width / w / 2) * 2))
    small = cv.resize(view, target, interpolation=cv.INTER_AREA)
    noisy = np.clip(small.astype(np.float32) + rng.normal(0, 5, small.shape), 0, 255)
    ok, encoded = cv.imencode(".jpg", noisy.astype(np.uint8), [cv.IMWRITE_JPEG_QUALITY, 48])
    if not ok:
        raise RuntimeError("JPEG encoding failed")
    return cv.imdecode(encoded, cv.IMREAD_COLOR)


def degrade(source, out, seed, width):
    if out.exists() or out.suffix.lower() != ".mp4":
        raise ValueError("Use a new .mp4 output path")
    checksum = digest(source)
    credit = "BoardClear simulated phone view"
    for row in json.loads(MANIFEST.read_text(encoding="utf-8"))["approved"]:
        if row.get("sha256") == checksum:
            credit += " | " + " | ".join(row[key] for key in ("attribution", "license", "url"))
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        video = Path(tmp) / "phone.mp4"
        count = render(source, video, seed, width)
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-c", "copy",
                        "-metadata", "comment=" + credit, str(out)], check=True)
        return count


def render(source, out, seed, width):
    if out.exists() or out.suffix.lower() != ".mp4":
        raise ValueError("Use a new .mp4 output path")
    cap = cv.VideoCapture(str(source))
    fps = cap.get(cv.CAP_PROP_FPS)
    if not cap.isOpened() or not fps > 0:
        raise ValueError("Unreadable input")
    width = min(width, int(cap.get(cv.CAP_PROP_FRAME_WIDTH)) * 2 // 3)
    width -= width % 2
    if width < 2:
        raise ValueError("Invalid output width")
    out.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    writer = None
    count = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            result = phone_frame(frame, count / fps, rng, width)
            if writer is None:
                writer = cv.VideoWriter(str(out), cv.VideoWriter_fourcc(*"mp4v"),
                                        fps, result.shape[1::-1])
                if not writer.isOpened():
                    raise RuntimeError("MP4 encoder unavailable")
            writer.write(result)
            count += 1
    finally:
        cap.release()
        if writer is not None:
            writer.release()
    if not count:
        raise ValueError("No frames decoded")
    return count


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--width", type=int, default=640)
    args = p.parse_args()
    print(degrade(args.input, args.output, args.seed, args.width), "frames")
