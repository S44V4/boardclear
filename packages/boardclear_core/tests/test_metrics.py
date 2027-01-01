import math

import numpy as np
import pytest
from boardclear_core.metrics import (
    erase_timing,
    psnr,
    residual_occluder,
    ssim,
    stroke_counts,
    stroke_precision,
    stroke_recall,
)
from boardclear_core.synthetic import Erase


def test_identity_and_known_constant_offset() -> None:
    a = np.zeros((21, 23), np.uint8)
    assert ssim(a, a) == 1
    assert math.isinf(psnr(a, a))
    b = a + 10
    assert psnr(a, b) == pytest.approx(28.1308036087)
    assert ssim(a, b) == pytest.approx(6.5025 / (100 + 6.5025))


def test_domain_and_empty_windows() -> None:
    ref = np.full((24, 24), 200, np.uint8)
    actual = ref.copy()
    actual[:10] = 0
    mask = actual != 0
    assert ssim(ref, actual) < 1
    assert ssim(ref, actual, mask) == pytest.approx(1)
    assert math.isinf(psnr(ref, actual, mask))
    with pytest.raises(ValueError):
        ssim(ref[:8], actual[:8])
    with pytest.raises(ValueError):
        psnr(ref, actual, ~np.ones_like(mask))
    with pytest.raises(ValueError):
        ssim(ref, actual[:10])


def test_one_to_one_edge_and_miss() -> None:
    ref = np.array([[1, 0, 0, 0, 0, 1, 0, 0, 0]], dtype=bool)
    pred = np.array([[1, 1, 0, 0, 0, 0, 0, 0, 1]], dtype=bool)
    result = stroke_counts(ref, pred)
    assert stroke_precision(result) == pytest.approx(1 / 3)
    assert stroke_recall(result) == 0.5
    assert stroke_precision(stroke_counts(ref, ref)) == 1
    assert stroke_recall(stroke_counts(ref, ref)) == 1
    assert stroke_counts(ref, np.roll(ref, 1)).matched == 2
    assert stroke_counts(ref, np.roll(ref, 2)).matched == 0


def test_blank_boards_and_false_ink() -> None:
    zero = np.zeros((2, 3), bool)
    assert stroke_precision(stroke_counts(zero, zero)) == 1
    assert stroke_precision(stroke_counts(zero, ~zero)) == 0
    assert stroke_recall(stroke_counts(~zero, zero)) == 0
    with pytest.raises(ValueError):
        stroke_counts(zero, zero[:1])


def test_residual_uses_only_valid_board() -> None:
    valid = np.array([[1, 1, 0], [1, 1, 0]], dtype=bool)
    person = np.array([[1, 0, 1], [0, 0, 1]], dtype=bool)
    assert residual_occluder(person, valid) == 25
    assert residual_occluder(~valid, valid) == 0
    assert residual_occluder(valid, valid) == 100
    with pytest.raises(ValueError):
        residual_occluder(person, valid & ~valid)


def test_event_matching_and_boundary() -> None:
    events = [Erase(3000, "partial"), Erase(6000, "full")]
    assert erase_timing(events, events).worst_ms == 0
    t = erase_timing(events, [Erase(5000, "partial"), Erase(6200, "full")])
    assert (t.median_ms, t.worst_ms, t.f1) == (1100, 2000, 1)
    t = erase_timing(events, [Erase(5001, "partial"), Erase(3000, "full")])
    assert (t.missed, t.extra, t.median_ms) == (2, 2, None)
    assert erase_timing([], []).f1 == 1
    assert erase_timing(events, []).f1 == 0
    assert erase_timing([], events).f1 == 0


def test_global_assignment_beats_nearest_greedy() -> None:
    truth = [Erase(3000, "partial"), Erase(4500, "partial")]
    guesses = [Erase(1000, "partial"), Erase(3100, "partial"), Erase(3100, "partial")]
    result = erase_timing(truth, guesses)
    assert (result.matched, result.missed, result.extra) == (2, 0, 1)
    assert result.f1 == pytest.approx(0.8)
    assert result.median_ms == 750  # Both duplicates can serve distinct true events.
    constrained = erase_timing(truth, guesses[:2])
    assert constrained.matched == 2
    assert constrained.median_ms == 1700
