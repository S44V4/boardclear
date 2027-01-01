"""Full-reference metrics for canonical 8-bit board planes."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import median

import cv2
import numpy as np
from numpy.typing import NDArray
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from .synthetic import Erase, Image, Mask

# Standard SSIM stabilizers and Gaussian window for 8-bit luminance.
PEAK = 255.0
WINDOW, SIGMA = 11, 1.5
C1, C2 = (0.01 * PEAK) ** 2, (0.03 * PEAK) ** 2
# One canonical pixel of Euclidean registration tolerance, including exact matches.
NEIGHBORS = ((0, 0), (-1, 0), (0, -1), (1, 0), (0, 1))
# Stage 2 allows a two-second wipe interval at reduced sampling rates.
ERASE_TOLERANCE_MS = 2000


def _mask(mask: Mask, shape: tuple[int, ...]) -> None:
    if mask.dtype != bool or mask.ndim != 2 or mask.shape != shape or not mask.size:
        raise ValueError("Expected matching nonempty binary planes")


def _domain(ref: Image, actual: Image, valid: Mask | None) -> Mask:
    if ref.shape != actual.shape or ref.dtype != np.uint8 or actual.dtype != np.uint8:
        raise ValueError("Expected matching uint8 images")
    mask = np.ones_like(ref, dtype=bool) if valid is None else valid
    _mask(mask, ref.shape)
    if not mask.any():
        raise ValueError("Empty evaluation region")
    return mask


def psnr(ref: Image, actual: Image, valid: Mask | None = None) -> float:
    domain = _domain(ref, actual, valid)
    diff = ref[domain].astype(float) - actual[domain]
    mse = float(np.mean(diff**2))
    return math.inf if mse == 0 else 10 * math.log10(PEAK**2 / mse)


def ssim(ref: Image, actual: Image, valid: Mask | None = None) -> float:
    domain = _domain(ref, actual, valid)
    kernel = np.ones((WINDOW, WINDOW), np.uint8)
    use = cv2.erode(
        domain.astype(np.uint8), kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0
    ).astype(bool)
    if not use.any():
        raise ValueError("No complete SSIM window")

    def blur(z: NDArray[np.float64]) -> NDArray[np.float64]:
        return np.asarray(cv2.GaussianBlur(z, (WINDOW, WINDOW), SIGMA), dtype=np.float64)

    x, y = ref.astype(np.float64), actual.astype(np.float64)
    a, b = blur(x), blur(y)
    vx, vy = blur(x * x) - a * a, blur(y * y) - b * b
    cov = blur(x * y) - a * b
    score = ((2 * a * b + C1) * (2 * cov + C2)) / ((a * a + b * b + C1) * (vx + vy + C2))
    return float(score[use].mean())


@dataclass(frozen=True)
class StrokeCounts:
    matched: int
    predicted: int
    true: int


def stroke_counts(ref: Mask, actual: Mask) -> StrokeCounts:
    """Maximum one-to-one assignment, so thick predictions cannot reuse one true pixel."""
    _mask(ref, actual.shape)
    _mask(actual, ref.shape)
    n, m = int(ref.sum()), int(actual.sum())
    if not n or not m:
        return StrokeCounts(0, m, n)
    ids = np.full(ref.shape, -1, dtype=np.int32)
    ids[ref] = np.arange(n)
    # Sentinel border prevents wraparound at the edges.
    padded = np.pad(ids, 1, constant_values=-1)
    y, x = np.nonzero(actual)
    targets = np.stack([padded[y + dy + 1, x + dx + 1] for dy, dx in NEIGHBORS])
    offset, rows = np.nonzero(targets >= 0)
    cols = targets[offset, rows]
    graph = csr_matrix((np.ones(len(cols), dtype=np.uint8), (rows, cols)), shape=(m, n))
    pairs = maximum_bipartite_matching(graph, perm_type="column")
    return StrokeCounts(int(np.count_nonzero(pairs >= 0)), m, n)


def stroke_precision(counts: StrokeCounts) -> float:
    return counts.matched / counts.predicted if counts.predicted else float(counts.true == 0)


def stroke_recall(counts: StrokeCounts) -> float:
    return counts.matched / counts.true if counts.true else 1.0


def residual_occluder(contaminated: Mask, valid: Mask) -> float:
    """Percentage with at least one person-sourced channel on the evaluation domain."""
    _mask(contaminated, valid.shape)
    _mask(valid, contaminated.shape)
    size = int(valid.sum())
    if not size:
        raise ValueError("Empty evaluation region")
    return 100.0 * int(np.count_nonzero(contaminated & valid)) / size


@dataclass(frozen=True)
class Timing:
    matched: int
    missed: int
    extra: int
    precision: float
    recall: float
    f1: float
    median_ms: float | None
    worst_ms: int | None


def erase_timing(
    ref: Sequence[Erase], actual: Sequence[Erase], tolerance_ms: int = ERASE_TOLERANCE_MS
) -> Timing:
    """Match by kind, maximizing pairs before minimizing total error."""
    if tolerance_ms < 0 or any(e.time_ms < 0 for e in (*ref, *actual)):
        raise ValueError("Times and tolerance must be nonnegative")
    n, m = len(ref), len(actual)
    # One forbidden edge costs more than all admissible errors together.
    penalty = min(n, m) * tolerance_ms + 1
    costs = np.full((n, m), penalty, dtype=np.int64)
    for i, a in enumerate(ref):
        for j, b in enumerate(actual):
            delta = abs(a.time_ms - b.time_ms)
            if a.kind == b.kind and delta <= tolerance_ms:
                costs[i, j] = delta
    rows, cols = linear_sum_assignment(costs)
    errors = [int(x) for x in costs[rows, cols] if x < penalty]
    k = len(errors)
    return Timing(
        k,
        n - k,
        m - k,
        k / m if m else float(n == 0),
        k / n if n else 1.0,
        2 * k / (n + m) if n + m else 1.0,
        float(median(errors)) if k else None,
        max(errors, default=None),
    )
