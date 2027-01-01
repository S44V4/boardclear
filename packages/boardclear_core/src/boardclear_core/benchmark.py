"""A deliberately static reference estimator and separate truth-based evaluation."""

import hashlib
import math
from collections.abc import Iterator, Sequence
from dataclasses import asdict

import cv2
import numpy as np

from .metrics import (
    PEAK,
    StrokeCounts,
    erase_timing,
    residual_occluder,
    ssim,
    stroke_counts,
    stroke_precision,
    stroke_recall,
)
from .synthetic import (
    FPS,
    HEIGHT,
    SECONDS,
    WIDTH,
    Image,
    Mask,
    Scene,
    generate,
    strokes,
)
from .timeline import Frame


def suite() -> tuple[Scene, ...]:
    # Different reproducible camera paths for the three surface polarities.
    return (Scene("white", 101), Scene("green", 202), Scene("black", 303))


def median_board(frames: Sequence[Image]) -> Image:
    """One board for the entire video, with no access to masks or geometry."""
    if not frames:
        raise ValueError("No frames")
    return np.asarray(np.median(np.stack(frames), axis=0), dtype=np.uint8)


def median_sources(frames: Sequence[Image], people: Sequence[Mask]) -> Mask:
    """Evaluate provenance separately. Break equal-value ties by earliest picture."""
    if not frames or len(people) != len(frames):
        raise ValueError("Missing source masks")
    order = np.argsort(np.stack(frames), axis=0, kind="stable")
    n = len(frames)
    ranks = order[(n - 1) // 2 : n // 2 + 1]
    # Either middle input contributes to an even-sized per-channel median.
    masks = np.stack(people)[..., None]
    return np.asarray(np.any(np.take_along_axis(masks, ranks, axis=0), axis=(0, 3)), dtype=bool)


def gray(frame: Image) -> Image:
    return np.asarray(cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY), dtype=np.uint8)


def evaluate(scene: Scene, decoded: Iterator[Frame]) -> dict[str, object]:
    """Use only the small fixed-size synthetic clips. Verify the lossless truth pairing."""
    samples = list(generate(scene))
    images = []
    digest = hashlib.sha256()
    for sample, frame in zip(samples, decoded, strict=True):
        if frame.stamp.time_ms != sample.time_ms or not np.array_equal(frame.rgb, sample.camera):
            raise ValueError("Decoded frames differ from the synthetic truth")
        images.append(frame.rgb)
        digest.update(frame.rgb.tobytes())
    board = median_board(images)
    people = median_sources(images, [s.camera_person for s in samples])
    structural, residual, squared = 0.0, 0.0, 0.0
    observed = matched = predicted = actual = blank = 0
    reveal_hits = reveal_total = unsupported = 0
    hidden = np.zeros((HEIGHT, WIDTH), bool)
    for sample in samples:
        # The evaluator alone uses the exact camera transform. Warp to board coordinates
        # using nearest neighbors so source labels follow the same sampled pixel.
        flags = cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP
        size = (WIDTH, HEIGHT)
        view = cv2.warpPerspective(board, sample.transform, size, flags=flags)
        person = cv2.warpPerspective(people.astype(np.uint8), sample.transform, size, flags=flags)
        ref = gray(sample.clean)
        result = gray(np.asarray(view, dtype=np.uint8))
        valid = sample.recoverable
        structural += ssim(ref, result, valid)
        residual += residual_occluder(person.astype(bool), valid)
        squared += float(np.sum((ref[valid].astype(float) - result[valid]) ** 2))
        observed += int(valid.sum())
        ink = strokes(scene.surface, result)
        counts = stroke_counts(sample.ink & valid, ink & valid)
        matched += counts.matched
        predicted += counts.predicted
        actual += counts.true
        blank += int(counts.true == 0)
        # A first reveal is scored only when a hidden stroke survives into view.
        revealed = hidden & sample.ink & valid
        if revealed.any():
            first = stroke_counts(revealed, ink & valid)
            reveal_hits += first.matched
            reveal_total += first.true
        hidden = sample.ink & ~valid
        unsupported += int((ink & ~valid & ~sample.ink).sum())
    total = WIDTH * HEIGHT * len(images)
    aggregate = StrokeCounts(matched, predicted, actual)
    timing = erase_timing(scene.erases, [])  # a single static image makes no erase predictions
    return {
        "surface": scene.surface,
        "seed": scene.seed,
        "frames": len(images),
        "rgb_sha256": digest.hexdigest(),
        "fps": FPS,
        "duration_s": SECONDS,
        "ssim": structural / len(images),
        "psnr_db": 10 * math.log10(PEAK**2 * observed / squared) if squared else "perfect",
        "precision": stroke_precision(aggregate),
        "recall": stroke_recall(aggregate),
        "residual_pct": residual / len(images),
        "valid_pixels": observed,
        "unknown_pct": 100 * (1 - observed / total),
        "blank_frames": blank,
        "reveal_recall": reveal_hits / reveal_total if reveal_total else None,
        "unsupported_ink_pixels": unsupported,
        "erases": asdict(timing),
        "slides_expected": scene.slide_count,
        "slides_predicted": 1,
        "slide_count_correct": scene.slide_count == 1,
        "missing_slides": max(0, scene.slide_count - 1),
        "extra_slides": 0,
    }
