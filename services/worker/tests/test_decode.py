import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from boardclear_core.timeline import DecodeError, select_frames
from boardclear_worker.decode import decode, probe


def test_irregular_pts_ties_and_offset() -> None:
    ticks = [40, 40, 120, 435, 560, 1700]
    frames = select_frames(ticks, Fraction(1, 1000), 2)
    assert [(s.index, s.pts, s.time_ms) for s in frames] == [
        (0, 40, 0),
        (4, 560, 520),
        (5, 1700, 1660),
    ]
    with pytest.raises(DecodeError):
        select_frames([50, 49], Fraction(1, 1000), 3)
    with pytest.raises(DecodeError):
        select_frames([], Fraction(1, 1000), 3)


def test_scale_decimate_and_decode(tmp_path: Path) -> None:
    path = tmp_path / "board (a & b).mkv"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=red:size=64x48:rate=5:d=2",
            "-c:v",
            "ffv1",
            str(path),
        ],
        check=True,
    )
    meta = probe(path, 2)
    assert (meta.width, meta.height, meta.duration_ms, meta.frame_count) == (64, 48, 2000, 10)
    frames = list(decode(path, 2, (32, 24)))
    assert [f.stamp.time_ms for f in frames] == [0, 600, 1000, 1600]
    assert [f.stamp.index for f in frames] == [0, 3, 5, 8]
    assert frames[0].rgb.shape == (24, 32, 3)
    assert np.allclose(frames[0].rgb[0, 0], [255, 0, 0], atol=3)


def test_real_variable_timestamps(tmp_path: Path) -> None:
    path = tmp_path / "vfr.mkv"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc=size=64x48:rate=5:d=2",
            "-vf",
            r"select=not(eq(n\,2)+eq(n\,3))",
            "-fps_mode",
            "vfr",
            "-c:v",
            "ffv1",
            str(path),
        ],
        check=True,
    )
    assert [f.stamp.time_ms for f in decode(path, 5, (64, 48))] == [
        0,
        200,
        800,
        1000,
        1200,
        1400,
        1600,
        1800,
    ]


@pytest.mark.parametrize("payload", [b"", b"broken mp4", b"#EXTM3U\nhttp://example.invalid"])
def test_corrupt_or_unsupported_is_redacted(tmp_path: Path, payload: bytes) -> None:
    path = tmp_path / "private-student-name.mp4"
    path.write_bytes(payload)
    with pytest.raises(DecodeError) as exc:
        list(decode(path, 2, (32, 24)))
    assert "private" not in str(exc.value)
    assert str(tmp_path) not in str(exc.value)


def test_reject_invalid_settings(tmp_path: Path) -> None:
    with pytest.raises(DecodeError, match="dimensions"):
        list(decode(tmp_path, 1, (0, 10)))
    with pytest.raises(DecodeError, match="rate"):
        probe(tmp_path, 0)
