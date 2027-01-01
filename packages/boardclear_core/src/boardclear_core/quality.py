"""Compare immutable scene recipes and benchmark observations without I/O."""

import math
from dataclasses import dataclass

# Only allow rounding noise between CPU implementations of SSIM/log10.
FLOAT_EPS = 1e-6
HIGHER = ("ssim", "psnr_db", "precision", "recall", "reveal_recall", "erase_f1")
LOWER = ("residual_pct", "unsupported_ink_pixels", "missing_slides", "extra_slides")
RECIPE = (
    "surface",
    "seed",
    "frames",
    "fps",
    "duration_s",
    "rgb_sha256",
    "slides_expected",
    "valid_pixels",
    "unknown_pct",
    "blank_frames",
)


@dataclass(frozen=True)
class Comparison:
    surface: str
    metric: str
    reference: float
    value: float
    cutoff: float
    passed: bool


def _number(row: dict[str, object], key: str) -> float:
    if key == "erase_f1":
        timing = row.get("erases")
        if not isinstance(timing, dict):
            raise ValueError("Missing event metrics")
        value = timing.get("f1")
    else:
        value = row.get(key)
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
        raise ValueError(f"Missing or non-finite {key}")
    return float(value)


def compare(
    rows: list[dict[str, object]], expected: list[dict[str, object]], targets: tuple[str, ...] = ()
) -> list[Comparison]:
    """Empty targets reproduce the control. Candidates must improve in every scene."""
    if not rows or len(rows) != len(expected) or not set(targets) <= set(HIGHER + LOWER):
        raise ValueError("Invalid suite or target metrics")
    checks = []
    for row, ref in zip(rows, expected, strict=True):
        if any(key not in ref or row.get(key) != ref[key] for key in RECIPE):
            raise ValueError("Source clip, domain or recipe mismatch")
        improved = False
        for key in HIGHER + LOWER:
            x, b = _number(row, key), _number(ref, key)
            direction = 1 if key in HIGHER else -1
            margin = (x - b) * direction
            eps = FLOAT_EPS if isinstance(ref.get(key), float) else 0.0
            passed = margin >= -eps if targets else abs(margin) <= eps
            improved |= key in targets and margin > eps
            checks.append(Comparison(str(row["surface"]), key, b, x, b - direction * eps, passed))
        if targets and not improved:
            raise ValueError(f"No target improvement for {row['surface']}")
    return checks
