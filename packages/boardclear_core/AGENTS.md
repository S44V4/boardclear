# Pure vision package

Read the [root guide](../../AGENTS.md) and [pipeline contracts](../../evidence/02-plan.md#pipeline-contracts).

1. Keep every transformation separately testable with typed input, output and explicit state. No global mutable state, filesystem, network, environment, process, time, external service calls or hidden model initialization. Inject decoded arrays, masks and timestamps. Leave FFmpeg, model assets and output encoding to the worker.
2. Use deterministic seeds for synthetic motion, noise, features and sampling. Pass local generators or deterministic correspondences. Never set process-wide RNG state in core. Specify stable tie breaks, channel order, dtype, mask semantics and coordinate space. Preserve the caller's arrays.
3. Every new step gets synthetic tests plus a metric. Include a known-good example, an adversarial or missing-data case and repeatability checks. Check module changes with `uv run --locked pytest -q packages/boardclear_core/tests` after the root environment setup.
4. No thresholds without a named constant and a comment explaining units, rationale and calibration source. Distinguish an algorithm setting from a measured CI threshold. Never weaken a baseline to pass a PR.
5. No evidence means unknown. Never copy across an erase, a shot boundary or an invalid region. Keep original source milliseconds and provenance. Score missing output against truth so masking everything cannot improve quality.
6. Never log pixels or write test media to Git. Return small numeric diagnostics for test assertions.
