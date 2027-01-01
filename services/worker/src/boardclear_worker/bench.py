"""Run a seeded suite or a saved synthetic MKV with matching truth."""

import argparse
import json
import subprocess
import tempfile
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

import numpy as np
from boardclear_core.benchmark import evaluate, suite
from boardclear_core.quality import compare
from boardclear_core.synthetic import FPS, HEIGHT, WIDTH, Scene, generate
from boardclear_core.timeline import DecodeError

from .decode import decode

# Report version changes on any scoring or generator change.
VERSION = 1
DEFAULT_OUT = Path("outputs/benchmark.json")


def render(scene: Scene, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{scene.surface}.mkv"
    truth = path.with_suffix(".truth.json")
    planes = path.with_suffix(".truth.npz")
    if any(p.exists() for p in (path, truth, planes)):
        raise ValueError("Choose an empty clip destination")
    samples = list(generate(scene))
    # Lossless RGB round trip allows exact truth validation with no codec tolerance.
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-pix_fmt",
        "bgr0",
        "-c:v",
        "ffv1",
        "-f",
        "matroska",
        str(path.resolve()),
    ]
    subprocess.run(
        cmd,
        input=b"".join(s.camera.tobytes() for s in samples),
        stderr=subprocess.DEVNULL,
        timeout=60,
        check=True,
    )
    np.savez_compressed(
        planes,
        clean=np.stack([s.clean for s in samples]),
        ink=np.stack([s.ink for s in samples]),
        person=np.stack([s.camera_person for s in samples]),
        recoverable=np.stack([s.recoverable for s in samples]),
        transform=np.stack([s.transform for s in samples]),
        time_ms=np.array([s.time_ms for s in samples]),
    )
    truth.write_text(
        json.dumps(
            {
                "version": VERSION,
                **asdict(scene),
                "fps": FPS,
                "erases": [asdict(e) for e in scene.erases],
                "slide_count": scene.slide_count,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def load_scene(path: Path) -> Scene:
    meta = path.with_suffix(".truth.json")
    if path.suffix.lower() != ".mkv" or not meta.is_file():
        raise ValueError("Need a synthetic MKV with its .truth.json sidecar")
    info = json.loads(meta.read_text(encoding="utf-8"))
    if not isinstance(info, dict) or info.get("version") != VERSION:
        raise ValueError("Unsupported truth format")
    for preset in suite():
        if preset.surface == info.get("surface"):
            seed = info.get("seed")
            if type(seed) is int and seed >= 0:
                return Scene(preset.surface, seed)
    raise ValueError("Invalid truth recipe")


def report(rows: list[dict[str, object]]) -> dict[str, object]:
    return {
        "version": VERSION,
        "estimator": "unmasked temporal RGB median",
        "codec": "FFV1",
        "scenarios": rows,
    }


def table(rows: list[dict[str, object]]) -> str:
    fields = (
        "surface",
        "ssim",
        "psnr_db",
        "precision",
        "recall",
        "residual_pct",
        "erase_f1",
        "median_ms",
        "slides",
    )

    def display(value: object) -> str:
        if value is None:
            return "n/a"
        return f"{value:.4f}" if isinstance(value, float) else str(value)

    lines = ["| " + " | ".join(fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
    for row in rows:
        timing = row["erases"]
        assert isinstance(timing, dict)
        view = {
            **row,
            "erase_f1": timing["f1"],
            "median_ms": timing["median_ms"],
            "slides": f"{row['slides_predicted']}/{row['slides_expected']}",
        }
        lines.append("| " + " | ".join(display(view[k]) for k in fields) + " |")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="suite, white, green, black, or a generated .mkv")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument(
        "--save-clips", type=Path, help="Keep MKV and exact truth in a fresh folder"
    )
    parser.add_argument("--seed", type=int, help="Override seed for a named scene")
    parser.add_argument(
        "--check", action="store_true", help="Verify pinned suite scores and input hashes"
    )
    args = parser.parse_args(argv)
    baseline = Path("benchmarks/baselines.json")
    if args.output.resolve() == baseline.resolve():
        parser.error("The committed baseline is read-only")
    if args.check and args.target != "suite":
        parser.error("--check requires the complete suite")
    cases = [s for s in suite() if args.target in ("suite", s.surface)]
    if args.seed is not None:
        if len(cases) != 1 or args.seed < 0:
            parser.error("Use a nonnegative seed with a single named surface")
        cases = [Scene(cases[0].surface, args.seed)]
    if args.output.suffix.lower() != ".json" or args.output.name.lower().endswith(".truth.json"):
        parser.error("Use a JSON report separate from the input and truth")
    if not cases and args.save_clips:
        parser.error("Use --save-clips with a named scene or suite")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            directory = args.save_clips or Path(tmp)
            if cases:
                inputs = [(s, render(s, directory)) for s in cases]
            else:
                path = Path(args.target)
                inputs = [(load_scene(path), path)]
            rows = [evaluate(s, decode(p, FPS, (WIDTH, HEIGHT))) for s, p in inputs]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report(rows), indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        print(table(rows))
        if args.check:
            reference = json.loads(baseline.read_text(encoding="utf-8"))
            if reference.get("version") != VERSION:
                raise ValueError("Wrong baseline version")
            checks = compare(rows, reference["scenarios"])
            print("\n| Scene | Metric | Baseline | Actual | Limit | Delta | Result |")
            print("|---|---|---:|---:|---:|---:|---|")
            for c in checks:
                print(
                    f"| {c.surface} | {c.metric} | {c.reference:.6f} | {c.value:.6f} | "
                    f"{c.cutoff:.6f} | {c.value - c.reference:+.6f} | "
                    f"{'PASS' if c.passed else 'FAIL'} |"
                )
            if not all(c.passed for c in checks):
                return 1
    except DecodeError as exc:
        parser.error(str(exc))
    except (OSError, ValueError, subprocess.SubprocessError):
        parser.error("Benchmark failed. Check FFmpeg, synthetic clip, truth and output location.")
    return 0
