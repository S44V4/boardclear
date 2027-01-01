import cv2
import numpy as np
import pytest
from boardclear_core.synthetic import (
    FPS,
    FULL_MS,
    HOLD_START,
    PARTIAL_MS,
    RELEASE,
    SECONDS,
    STEP_MS,
    Scene,
    Surface,
    generate,
    strokes,
)


@pytest.mark.parametrize("surface", ["white", "green", "black"])
def test_truth_timeline(surface: Surface) -> None:
    scene = Scene(surface, 7)
    frames = {f.time_ms: f for f in generate(scene)}
    assert len(frames) == SECONDS * FPS
    assert scene.slide_count == 3
    assert [(e.time_ms, e.kind) for e in scene.erases] == [(5000, "partial"), (9000, "full")]
    before, after = frames[PARTIAL_MS - STEP_MS], frames[PARTIAL_MS]
    assert 0 < after.ink.sum() < before.ink.sum()
    assert frames[FULL_MS - STEP_MS].ink.any()
    assert not frames[FULL_MS].ink.any()
    assert frames[max(frames)].ink.any()
    for frame in frames.values():
        gray = np.asarray(cv2.cvtColor(frame.clean, cv2.COLOR_RGB2GRAY), dtype=np.uint8)
        assert np.array_equal(strokes(surface, gray), frame.ink)
        assert np.all(frame.recoverable[~frame.board_person])


def test_new_stroke_remains_hidden_until_reveal() -> None:
    frames = {f.time_ms: f for f in generate(Scene("green", 14))}
    start, end = frames[HOLD_START], frames[RELEASE - STEP_MS]
    assert not np.array_equal(frames[0].board_person, start.board_person)
    assert np.array_equal(start.board_person, end.board_person)
    pixel = (62, 128)
    assert not start.ink[pixel] and end.ink[pixel]
    assert end.board_person[pixel] and not end.recoverable[pixel]
    assert frames[8000].ink[pixel] and frames[8000].recoverable[pixel]


def test_seed_and_camera() -> None:
    a, b = generate(Scene("white", 3)), generate(Scene("white", 3))
    first = next(a)
    assert np.array_equal(first.camera, next(b).camera)
    assert not np.array_equal(first.camera, next(generate(Scene("white", 4))).camera)
    assert not np.allclose(first.transform, np.eye(3))
    for x, y in zip(a, b, strict=True):
        assert not np.array_equal(x.transform, first.transform)
        assert np.array_equal(x.camera, y.camera)
        assert np.array_equal(x.camera_person, y.camera_person)
