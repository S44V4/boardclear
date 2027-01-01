import json
from pathlib import Path

import pytest
from boardclear_core.quality import compare


def test_control_and_quality_gate() -> None:
    root = Path(__file__).resolve().parents[3]
    rows = json.loads((root / "benchmarks/baselines.json").read_text())["scenarios"]
    assert all(c.passed for c in compare(rows, rows))
    worse = [{**r, "ssim": r["ssim"] - 0.1} for r in rows]
    assert sum(not c.passed for c in compare(worse, rows)) == 3
    with pytest.raises(ValueError, match="improvement"):
        compare(rows, rows, ("ssim",))
    better = [{**r, "ssim": r["ssim"] + 0.01} for r in rows]
    assert all(c.passed for c in compare(better, rows, ("ssim",)))
    better[0]["recall"] = 0
    assert not all(c.passed for c in compare(better, rows, ("ssim",)))
    for key, val in [("recall", float("nan")), ("seed", 0), ("ssim", None)]:
        with pytest.raises(ValueError):
            compare([{**rows[0], key: val}], rows[:1])
    with pytest.raises(ValueError):
        compare(rows[:1], rows)
