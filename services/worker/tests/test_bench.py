import json
from pathlib import Path

import numpy as np
import pytest
from boardclear_core.benchmark import median_board, median_sources
from boardclear_worker.bench import main


def test_unmasked_median_and_provenance() -> None:
    frames = [np.full((1, 2, 3), k, np.uint8) for k in (1, 101, 10, 20)]
    masks = [np.zeros((1, 2), bool) for _ in frames]
    masks[2][0, 0] = True
    masks[0][0, 1] = True  # visible in an input, but not a source of the median
    assert np.all(median_board(frames) == 15)
    assert median_sources(frames, masks).tolist() == [[True, False]]
    assert np.all(median_board(frames[:3]) == 10)
    with pytest.raises(ValueError):
        median_board([])


def test_save_reload_and_detect_wrong_recipe(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    report = tmp_path / "report.json"
    args = ["--output", str(report)]
    assert main(["green", "--seed", "4", "--save-clips", str(tmp_path), *args]) == 0
    data = json.loads(report.read_text())
    row = data["scenarios"][0]
    assert row["slides_expected"] == 3 and row["slides_predicted"] == 1
    assert row["erases"]["missed"] == 2 and row["erases"]["median_ms"] is None
    assert "ssim" in capsys.readouterr().out
    with np.load(tmp_path / "green.truth.npz", allow_pickle=False) as truth:
        assert truth["clean"].shape == (60, 144, 256, 3)
        assert truth["time_ms"].tolist() == list(range(0, 12000, 200))
    clip = tmp_path / "green.mkv"
    meta = tmp_path / "green.truth.json"
    source = json.loads(meta.read_text())
    assert source["erases"] == [
        {"time_ms": 5000, "kind": "partial"},
        {"time_ms": 9000, "kind": "full"},
    ]
    assert main([str(clip), *args]) == 0
    assert json.loads(report.read_text()) == data
    source["seed"] = 5
    meta.write_text(json.dumps(source))
    with pytest.raises(SystemExit):
        main([str(clip), *args])
    assert str(tmp_path) not in capsys.readouterr().err


def test_no_reference_no_scores(tmp_path: Path) -> None:
    output = tmp_path / "result.json"
    with pytest.raises(SystemExit):
        main([str(tmp_path / "private.mkv"), "--output", str(output)])
    assert not output.exists()
