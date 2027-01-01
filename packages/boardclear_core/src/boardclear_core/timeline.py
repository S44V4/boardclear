"""Map decoded picture indices to source PTS without assuming constant frame rate."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from .synthetic import Image


class DecodeError(ValueError):
    """Safe diagnostic. Never include paths, raw tool output or payloads."""


@dataclass(frozen=True)
class Stamp:
    index: int
    pts: int
    time_ms: int


@dataclass(frozen=True)
class Frame:
    stamp: Stamp
    rgb: Image
    shot_id: int = 0  # A single shot until the stabilization stage identifies cuts.


def select_frames(pts: Sequence[int], time_base: Fraction, fps: int) -> tuple[Stamp, ...]:
    """Take the first source picture in each occupied target bucket, without duplication."""
    if not pts or time_base <= 0 or fps <= 0:
        raise DecodeError("Missing timestamps or invalid time base or target rate")
    last_bucket = -1
    selected = []
    for i, tick in enumerate(pts):
        if i and tick < pts[i - 1]:
            raise DecodeError("Nonmonotonic presentation timeline")
        elapsed = (tick - pts[0]) * time_base
        bucket = int(elapsed * fps)
        if bucket != last_bucket:
            selected.append(Stamp(i, tick, round(elapsed * 1000)))
            last_bucket = bucket
    return tuple(selected)
