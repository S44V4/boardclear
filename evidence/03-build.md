# Stage 3 · Build

## Part 1 · Synthetic test foundation

Milestones D, E and G establish a reproducible comparison for later board reconstruction. The viewer shell is a separate task. All results below describe a deliberately weak control, with no learned segmentation, deployment or real lecture quality claim.

### Reproduce the control

From the repository root, follow [AGENTS.md](../AGENTS.md) to select the separate uv environment. Install FFmpeg and ffprobe on PATH.

```text
uv sync --locked --all-packages
uv run --locked pytest -q
uv run --locked boardclear-bench suite --check
```

The command prints a Markdown table, writes `outputs/benchmark.json` and returns a failing exit code on a changed recipe or failed comparison. See [the frozen observations](../benchmarks/baselines.json). The optional clip export writes an FFV1 MKV, a JSON recipe with erase times and slide count, and an NPZ containing every clean RGB frame, stroke plane, camera-space person mask, recoverability plane, transform and timestamp. A saved MKV is accepted only if decoded samples match the regenerated scene. Keep all media local.

### Measurements

Three runs on Windows using Python 3.11.18, FFmpeg 9.1 and the locked dependencies at [fee7e33](https://github.com/S44V4/boardclear/commit/fee7e33) produced byte-identical JSON. Each clip has 60 frames at 5 fps, 256 × 144, over 12 seconds. These small cases support fast regression testing. They do not measure the 720p hosting target.

| Board | Seed | SSIM ↑ | PSNR dB ↑ | Stroke precision ↑ | Recall ↑ | Residual person % ↓ | Erase F1 ↑ | Slides |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| White | 101 | 0.8137 | 16.0650 | 0.1458 | 0.4331 | 7.6125 | 0 | 1 / 3 |
| Green | 202 | 0.8533 | 20.7237 | 0.7270 | 0.2327 | 15.3286 | 0 | 1 / 3 |
| Black | 303 | 0.8214 | 18.4988 | 0.7315 | 0.2166 | 7.5179 | 0 | 1 / 3 |

The median misses the partial erase at 5 s and full wipe at 9 s in all three clips. With no matched event, median and worst timing errors are undefined and encoded as JSON null. Six of nine expected slides are missing. Green has the best SSIM and the highest person residue, so a single fidelity score would hide a failure.

### Method and limitations

- **Scenes.** Strokes grow over time. A person walks in, stays over fresh writing from 2 to 7 seconds and moves away. A perspective transform, seeded jitter and sensor noise perturb the camera. Truth retains the unobstructed board, including content the camera has yet to see.
- **Decode.** FFprobe extracts actual presentation ticks. Core selects the first picture in each occupied target-rate bucket using rational time. An adapter streams resized RGB and associates each sample with its original picture index, tick and milliseconds relative to the first picture. Tests cover irregular timing, redacted failures and unsupported inputs. File probing and subprocesses stay outside core.
- **Control.** Compute a single per-channel median over all camera frames without masks. It deliberately uses future samples. The evaluator alone uses known camera transforms to project that output into each canonical time step. Stable rank order identifies contributing inputs, including both central ranks for even sample counts. Residual percentage counts pixels with any person-sourced channel. Ties reflect the selected source index, not visual certainty.
- **Scoring.** Evaluate recoverable truth since the last edit. Mean 11 × 11 SSIM uses fully valid windows. PSNR pools luminance squared errors. Stroke precision and recall pool one-to-one assignments within one pixel. Erase matching maximizes same-kind matches within two seconds and then minimizes total timing error. The tests include exact identity, a constant ten-level offset, duplicates, blank boards, false positives and missed events.
- **Gate.** Reproduce the fixed inputs and control within 0.000001 absolute floating-point tolerance and exact integer counts. This allows numerical rounding only. A future stage must declare target metrics, strictly improve at least one of them per scene beyond tolerance and avoid regression on all others. Use the core comparator with nonempty targets. Do not overwrite this control with candidate output. Separate milestone R still requires held-out cases, end-to-end baselines and measured tolerances for the real pipeline.
