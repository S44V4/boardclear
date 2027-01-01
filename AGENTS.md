# BoardClear contributor guide

BoardClear aims to turn physical-board lecture recordings into readable slides and grounded timestamped notes. Read [Stage 1](evidence/01-understand.md) for evidence and privacy constraints and [Stage 2](evidence/02-plan.md) for contracts, dependencies and release gates. Stage 3a implements the synthetic test foundation, decoder and trivial comparison baseline. No viewer or network endpoint is included.

## Repo map

- `apps/web` owns the mobile Next.js App Router viewer, publisher upload, approval, editing, student share links, static demo and downloads. Tailwind and shadcn/ui are planned for the first web feature PR.
- `services/worker` owns FastAPI, Docker, FFmpeg, MediaPipe model resources, job lifecycle, AI clients, expiry and exports.
- `packages/boardclear_core` owns pure typed vision transforms. Read [its local instructions](packages/boardclear_core/AGENTS.md) before making changes.
- `tests/synthetic` exercises the core generator. `tests/fixtures` reserves space for text fixtures. `benchmarks/baselines.json` holds the frozen numeric control. Co-locate unit tests with each workspace.
- `research` uses an independent [Stage 1 environment](research/README.md). [Source rights](data/SOURCES.md) govern its samples. `evidence` holds lifecycle records, the effort ledger and existing credited figures. `.github/workflows/ci.yml` runs both OS checks.

## Commands from the repo root

Install FFmpeg and ffprobe on PATH with FFV1 and lavfi support. Use Node 24.11.1, npm 11, uv 0.14.0 and CPython 3.11.18. The workspace pins the runtimes and commits both lockfiles. On Windows use `npm.cmd` in place of `npm` if PowerShell blocks npm.ps1. Before running uv in each shell, select a dedicated environment to preserve the independent Python 3.14 research environment in `.venv`.

| Shell | Set once per session |
| --- | --- |
| PowerShell | `$env:UV_PROJECT_ENVIRONMENT = ".local/stage2"` |
| Linux shell | `export UV_PROJECT_ENVIRONMENT=.local/stage2` |

| Task | Exact command |
| --- | --- |
| Install Python workspace and locked tooling | `uv sync --locked --all-packages` |
| Install Node workspace | `npm ci` |
| Python lint | `uv run --locked ruff check packages services tests benchmarks` |
| Strict Python types | `uv run --locked mypy` |
| All Python checks in pytest | `uv run --locked pytest -q` |
| Core tests | `uv run --locked pytest -q packages/boardclear_core/tests` |
| Worker tests | `uv run --locked pytest -q services/worker/tests` |
| Web lint | `npm run lint` |
| Web typecheck | `npm run typecheck` |
| Web unit tests | `npm test` |
| Intentional Python dependency change | `uv lock` then `uv sync --locked --all-packages` |
| Intentional web dependency change | `npm install --package-lock-only` then `npm ci` |

### Synthetic benchmark

- `uv run --locked pytest -q tests/synthetic` checks the pure generator.
- `uv run --locked boardclear-bench suite --check` compares the three scenarios with the frozen control and writes `outputs/benchmark.json`. Use `white`, `green` or `black` instead of `suite` without `--check` for one clip.
- `uv run --locked boardclear-bench green --seed 17 --save-clips outputs/trial --output outputs/green.json` saves a lossless MKV, truth arrays and recipe. Use a fresh destination.
- `uv run --locked boardclear-bench outputs/trial/green.mkv --output outputs/replay.json` regenerates the reference from its adjacent truth recipe and checks the decoded RGB and timing. Unpaired real lectures cannot be scored against synthetic truth.
- Keep generated files in ignored output directories. Do not refresh baseline values in CI. See [the scoring protocol](evidence/03-build.md) before comparing a real stage.

**Reserved commands for the feature milestones.** These entry points are planned for later milestones. Implement and verify each on Windows and Linux in its owning PR. Never turn a missing benchmark or empty suite into a passing quality gate.

| Milestone | Command to provide |
| --- | --- |
| Web dev server (F) | `npm run dev --workspace @boardclear/web` |
| Worker dev server (J) | `uv run --locked uvicorn boardclear_worker.main:app --app-dir services/worker/src --port 8000` |
| Authorized nightly comparison (Z) | `uv run --locked python -m benchmarks.run --suite real --degraded --check` |
| Browser demo test (S) | `npm run e2e --workspace @boardclear/web` |

## Engineering and privacy

- **Privacy rule — never log frame data, transcripts or user video paths.** This includes exceptions, subprocess output, telemetry, CI artifacts and screenshots. Use synthetic fixtures. Do not log raw filenames, bearer tokens or model payloads. Obtain recording and processing consent, never train on user data, keep keys server-side and delete private inputs, intermediates and drafts within 24 hours. Only the approved sanitized publication persists until its teacher deletes it. Check provider retention before enabling notes.
- **Repository rule — never commit media files.** Keep videos, images, audio, models and generated outputs out of commits. Preserve existing credited evidence. Use manifests, hashes, aggregate metrics and licensed external links. CC BY-NC-SA research samples cannot be relabelled as CC BY-SA. Check license, changes and attribution on every derivative.
- **Purity rule — boardclear_core has no I/O, network, global state, implicit randomness, model downloads or clock reads.** Pass arrays, source times, immutable configuration, model outputs and explicit prior state. Worker adapters own all effects.
- Use strict TypeScript and typed Python. Use integer source milliseconds and half-open intervals. Keep unknown regions explicit. No note may cite evidence outside its slide. Reject a bad response, retry once and retain Tier 1 output after a second failure.
- Prefer platform-neutral paths and package commands. Avoid shell-specific logic in scripts. Keep media and dependencies outside source directories. Do not mix research requirements into the product lock.
- Open focused PRs with dependencies, verification, limitations and evidence updates. Use named thresholds with rationale. Baseline changes require independent review.

## Review guidelines

- Flag any logging of frame data, transcripts, audio or user video paths, including exception messages and CI output. Apply [the security checklist](SECURITY.md) to data handling.
- Flag any change in `packages/boardclear_core` that adds I/O, network access or global state.
- Flag thresholds and magic numbers unless they have a named constant and a comment explaining the value and units.
- Flag any pipeline change missing either a synthetic test or a quality metric for the changed behavior.
- Flag runtime OpenAI calls without a documented model choice and cost estimate, including the assumed usage per lecture.

## Definition of done

Both OS jobs pass lint, type checks and the relevant tests with frozen installs. Include failure cases and privacy checks. Each new vision step adds synthetic truth and a metric. Report actual quality deltas when a benchmark exists. Verify affected browser flows once available. Review staged paths and logs for secrets and media. Update this guide whenever commands change, and update the stage evidence and effort ledger. Placeholder checks establish tooling only.
