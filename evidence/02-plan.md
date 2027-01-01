# Stage 2 · BoardClear plan

**Decision to test.** Can a student read the last complete version of a derivation, see which pieces are missing and replay the explanation without searching the entire recording?

[Stage 1](01-understand.md) governs the evidence rules. Newtonian mechanics exceeded 20% occlusion in 104 of 264 usable observations. Neither Fluid Mechanics clip exceeded it, yet a lecturer still hid part of an equation. Measure stroke recovery as well as area. A mark hidden until erasure remains unknown. Never infer it from a later equation.

## Release boundaries

| Tier | Include | Safe cut |
| --- | --- | --- |
| 1 · Required | Mobile upload, consent, stage progress, steps 1–8, deterministic slide manifest, Cornell-style slide PDF, cleaned timelapse, basic comparison viewer and instant preprocessed CC BY-NC-SA demo | Works offline from AI providers. Empty notes column is available for handwriting. No paid API key, speech track, OCR or translation required. |
| 2 · Optional | Steps 9–11, timestamped Malayalam/English transcription, supported notes and citations in viewer and PDF | Feature flag off or provider failure leaves Tier 1 files downloadable. Optional lecture summary has a separate opt-in. |
| 3 · Optional | Click-to-seek refinements, OCR, text search, Malayalam-to-English notes | Independent switches. Seek and OCR can run with Tier 1. Translation needs Tier 2. Original citations survive translation. |

Live streams, digital pens, handwriting-to-LaTeX and simultaneous multi-board reconstruction remain outside v1.

## Decisions

### Worker hosting

Target a **Hugging Face Docker Space on CPU Basic**. Decoding, segmentation and the API must share resources. [Render Free](https://render.com/docs/compute-plans) offers only 0.1 CPU and 512 MB and [spins down after 15 minutes without inbound traffic](https://render.com/docs/free). That leaves too little margin for this workload.

Verified on 1 January 2027 against the [Spaces hardware table and sleep policy](https://huggingface.co/docs/hub/spaces-gpus) and [Spaces overview](https://huggingface.co/docs/hub/spaces-overview). CPU Basic provides 2 vCPUs, 16 GB RAM, 50 GB of nonpersistent disk, no GPU and no hourly hardware charge. It sleeps after 48 hours of inactivity and a visit wakes it. Creating a new Docker Space requires a paid plan (PRO for personal accounts or Team/Enterprise for organizations). Confirm existing access at milestone C before promising an entirely free deployment. No purchase is authorized. If access is unavailable, flag the blocked deployment and keep the local Docker workflow and static demo available.

### Public demo and licensing

Use **Newtonian mechanics, Classical Physics L02, 10:00–15:00** for the noncommercial judges' demo. It had the strongest measured occlusion, with 104 of 264 usable observations above 20% and a 53.9% peak. Serve the preprocessed manifest and assets independently of the worker so opening the demo cannot trigger a cold start. Follow the [demo notice](../data/SOURCES.md#public-demo) on every slide, PDF page, timelapse and screenshot. Keep the source link, visible credit, changes and CC BY-NC-SA mark together. The MIT code license is separate. This decision covers the public demo only. The Stage 8 nightly corpus still needs its own verified CC BY-SA sources.

### Product framing

Prioritize a complete study pack of readable slides and grounded notes. Occlusion is intermittent in the [studio measurements](01-understand.md#measured-problem), and cleanup cannot capture a spoken caveat. Tier 1 remains independently useful. Validate the phone-recording hypothesis separately with consent.

### Calendar and cuts

The planning window starts **27 December 2026**. Submission is expected around **19 January 2027**. Protect time for evidence and review even when optional features slip.

| Deadline | Deliverable | If time slips |
| --- | --- | --- |
| 7 January 2027 | Finish and deploy Tier 1 (A–P and R–T), including the credited preprocessed demo, PDF, evaluation and deployment checks. | Drop Tier 3 (W, X, Y) immediately. Reallocate 8–13 January to Tier 1 first. Keep privacy, tests and deployment checks. Report any missed deadline. |
| 13 January | Finish Tier 2 (Q, U, V), including cited notes in the PDF. | Cut the optional lecture summary first. If consent, retention or quality gates still fail, defer Q/U/V together and ship the tested slide pack. |
| Only while ahead, before 14 January | W for seek polish, X for OCR/search and Y for translation, with dependencies satisfied. | Cut Y, then X, then W. Cancel all three on a missed tier deadline. |
| 14–18 January | Freeze features. Resolve review findings, finish docs, compile evidence and record the attributed demo video. Verify Stage 8 automation (Z) with an eligible corpus. | Keep CI and the release checks. Document a blocked real benchmark if the corpus is unavailable. Never substitute synthetic results for measured real results. |
| Around 19 January | Submit the verified release and evidence. | Confirm the actual submission deadline with the organizer. |

### Stage 1 answers

These defaults answer the [original questions](01-understand.md#clarifying-questions). They are decisions for validation, not interview findings or permission to record.

| Question | Decision | Reason |
| --- | --- | --- |
| 1. Who validates first? | **Coordinator default (may be overridden)** — Start with a student revising a class they attended. | They can check whether the recovered step and its spoken explanation match what they remember. |
| 2. Can we record and publish? | **Coordinator default (may be overridden)** — Treat consent as pending. Get explicit recording permission from the teacher and identifiable participants. Obtain separate permission for public excerpts. Measure one off-axis phone clip when available. | A classroom recording can identify people by face and voice. A private trial does not grant publication rights. |
| 3. What if a line never appears? | **Coordinator default (may be overridden)** — Mark the gap and link to the original interval. Display the timestamp even if the recording expires. | Students can check the source without mistaking an invented line for evidence. |
| 4. How should mixed speech read? | **Coordinator default (may be overridden)** — Preserve Malayalam-English code-switching and citations. Offer English alongside the original only in Tier 3. | Translation can change technical terms or negations. |
| 5. What counts as useful? | **Coordinator default (may be overridden)** — Compare time to find a specified step with and without the pack. Require correct retrieval with no increase in missed spoken qualifications. Record rewinds secondarily. | Faster lookup matters only when the student also recovers the explanation accurately. |

## Architecture and deployment

```mermaid
flowchart LR
  B["Mobile or desktop browser"] -->|"pages and static assets"| W["Vercel · Next.js App Router · Tailwind · shadcn/ui"]
  B -->|"Try a sample lecture"| D["Static CC BY-NC-SA bundle · immutable manifest and media"]
  B -->|"direct HTTPS chunks, status and downloads"| A["Hugging Face Spaces · Docker · Python 3.11 · FastAPI"]
  A --> J["One active job · bounded task queue"]
  J --> F["FFmpeg and ffprobe adapters"]
  J --> S["Local MediaPipe inference"]
  J --> C["boardclear_core · pure OpenCV and NumPy transforms"]
  J --> X["ReportLab, manifest and MP4 writers"]
  J -.->|"Tier 2 only"| O["OpenAI transcription and Responses APIs"]
  A --> E["Private expiring job directory"]
  J --> E
  T["Deadline cleanup and restart sweep"] --> E
```

Use the [Docker Spaces configuration](https://huggingface.co/docs/hub/spaces-sdks-docker) with the FastAPI worker on port 7860. Keep private processing files in temporary storage and treat restart as job loss.

Use one Uvicorn process, a responsive API loop and one bounded CPU executor. Stream upload parts to disk. Limit decoder threads, downsample before retaining frames and use rolling tile buffers. At 2 fps, 900 s yields 1,800 analysis frames. Just the RGB pixels at 640 × 360 would exceed 1.2 GB. A nine-frame window takes about 6.2 MB before masks and overhead. Re-decode selected timestamps for export. Do not retain the full sequence in memory. These are starting budgets, not measured capacity.

**Deployment gate.** On the target tier profile a 900 s, 500 MB variable-rate input, including cold start, storage, progress latency, CPU time, RSS of all processes, restart and expiry. Require no OOM, bounded disk, responsive cancellation and cleanup, and peak RSS below the 16 GB host limit with measured headroom for concurrent API requests. Measure completion time with and without the viewer connected. Capacity on the target hardware remains untested. If the gate fails, keep the static demo and local Docker workflow, report the constraint and ask before changing the host, price or limits. No artificial keepalive. A lost job requires a new upload.

### Data and retention

```mermaid
flowchart TD
  U["Browser · explicit consent"] -->|"video parts directly to worker"| V["Private upload · deadline starts at reservation"]
  V --> P["Probe and stream decode"]
  P --> R["Reduced frames, masks and timestamps in RAM"]
  R --> G["Clean slides, validity maps and time windows"]
  P -.->|"optional"| A["Short PCM chunks in RAM"]
  A -.->|"audio only"| ASR["OpenAI transcription"]
  ASR -.-> T["Timed transcript in private job"]
  G --> B["Slide-local board text if available"]
  T -.-> N["One slide evidence packet"]
  B -.-> N
  N -.->|"text only"| L["OpenAI strict JSON"]
  L -.-> Q["Local validation and at most one retry"]
  G --> X["Manifest, PDF, timelapse"]
  Q -.-> X
  X --> H["Authorized viewer and downloads"]
  V -->|"range reads"| H
  R --> M["Release buffers after use"]
  A --> M
  V --> Z["Erase on delete or deadline within 24 h"]
  T --> Z
  G --> Z
  X --> Z
  N --> Z
```

- Reserve an opaque job ID and independent high-entropy bearer capability. Return the secret once, keep it in tab memory or session storage, never in URLs, analytics or logs. Authenticate original range requests through a browser-controlled fetch with the same authorization. Use TLS, an exact origin allowlist, per-client quotas, no public listing and private no-store responses. Disable request body tracing, raw exception capture and media caching. Revoke object URLs and clear tab state on expiry.
- Send chunks directly to the worker. [Vercel Function request limits](https://vercel.com/docs/functions/limitations) are too small for a 500 MB video. Only the web shell and separately licensed demo are publicly cached. No runtime sample upload or login.
- The worker owns I/O, subprocesses, model loading, deterministic input ordering, clock, secrets, retries and file deletion. Core accepts typed arrays, configuration, time maps, explicit state and injected inference results. It returns new values. No paths, network, filesystem, clocks, global state or implicit RNG in core.
- Set a hard UTC deadline at reservation plus 24 hours, never extended by retries or access. Interrupt work and revoke access at expiry. Schedule deletion at the deadline, sweep orphans on startup and audit failed cleanup with counts only. Remove temporary chunks and files promptly on error, cancellation or explicit delete. Delete local transcript, notes, thumbnails, previews, source, exports and job metadata together. No backups. Restart or spin-down can remove artifacts earlier. Downloads already saved by users are outside this boundary. Test loss, cleanup failure and restart with an injected clock.
- No training on user data. Tier 2 needs explicit third-party processing consent. Never send video or frame pixels to the model. Use foreground requests, `store:false` for Responses and no persistent files or threads. [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data) list no default abuse-log retention for audio transcription but up to 30 days for Responses. Disabling application storage alone cannot guarantee 24-hour deletion. Require confirmed compatible retention controls such as approved Zero Data Retention for real-user notes. Otherwise disable those calls and keep Tier 1 available. Synthetic mocks remain available for tests.

## Pipeline contracts

These are design contracts only. Time is integer milliseconds on the original presentation timeline. Every interval is half-open `[start_ms, end_ms)`. Use source PTS and stream time base, including audio offset and rotation. Source indices break timestamp ties. `Frame` carries RGB uint8 pixels, index, PTS and shot ID. A `Quad` has four finite normalized points in TL, TR, BR, BL order. A `Canvas` carries pixels, validity mask and inverse mapping. A `Slide` has stable ID, window, representative time, evidence map, image reference and warnings. Streams below are bounded batches with explicit prior and next state, never a requirement to materialize all frames.

| Step | Typed input → output | Processing rule and failure case |
| --- | --- | --- |
| 1. Decode | Upload stream + DecodeConfig → Probe, Frame batches, TimeMap | Worker probes FFmpeg streams, checks actual duration and decoded bounds, rejects corrupt or oversized media, samples reduced resolution and fps and preserves source timestamps for seeking. Missing audio is allowed. |
| 2. Locate | Frame + optional Quad → BoardRegion or NeedsCorners | Rank plausible board quadrilaterals by area after shape and surface checks. Reject degeneracy, crossing edges and low confidence. The UI lets users drag four corners on an oriented preview. Never silently select an adjacent projector. |
| 3. Stabilize | Frame + BoardRegion + AnchorState → Transform, AnchorState, quality | Match ORB descriptors, fall back to AKAZE, fit RANSAC homography on stable board features. Test inlier spread, reprojection error and drift. Re-anchor with reliable overlap. On a cut or slide-panel switch start a new shot and reset history. Request corners if recovery fails. |
| 4. Rectify | Frame + Transform + CanvasSpec → Canvas | Warp to one fixed aspect and scale per board. Preserve inverse coordinates and a mask for cropped or invalid pixels. Never fill out-of-frame content. |
| 5. Mask | Canvas + person probability map + previous aligned view → Mask, MotionState | Worker supplies MediaPipe scores through an injected boundary. Core combines person mask with localized temporal change and dilation. Keep stationary people masked. Separate persistent new chalk and coherent erases from transient movement. |
| 6. Reconstruct | Canvas + Mask + FusionState → BoardEstimate, FusionState | Use a bounded running median of visible, valid samples per pixel with evidence times and confidence. Keep a stable new stroke on first reliable reveal. Do not backdate it. Unknown pixels get a gap marker. Reset corrected tiles after a confirmed local change and flush the whole state after full erase. |
| 7. Enhance | BoardEstimate + EnhanceConfig → BoardType, EnhancedBoard, StrokeMask | Estimate white, green or black surface from visible background. Use polarity-aware CLAHE and adaptive threshold on luminance. Preserve colored diagrams in color mode. Retain unenhanced evidence for comparison. |
| 8. Segment | Timed enhanced estimates + stroke masks + validity → Slide list, EraseEvent list, mass trace | Track visible stroke mass globally and per tile on comparable regions. Confirm sustained losses after reveal. Ignore people and camera motion. Emit the most complete valid pre-erase view, tie-break by latest time then frame index. Close the last nonblank state at EOF. |
| 9. Transcribe | Audio chunks + TimeMap + speech config → TimedUtterance list | Worker extracts mono audio and cuts short, silence-aware chunks bounded by slide edges and provider size limits. Keep English, Malayalam and mixed speech in the original language. Anchor chunk times to source samples. No audio yields an explicit unavailable state. |
| 10. Align | TimedUtterances + Slide windows → SlideEvidence list | Assign by actual support within each window. Split at known word boundaries or re-transcribe clipped audio. Never attach the full text of a cross-boundary utterance to both slides. |
| 11. Generate notes | One SlideEvidence + schema version → ValidatedNotes or NotesUnavailable | Worker calls the model. Pure validation checks schema, evidence IDs, window and support. Retry once, then omit invalid notes and retain slide output. See below. |
| 12. OCR · optional | EnhancedBoard + valid mask → BoardText spans with boxes and confidence | Worker provides OCR candidates. Core discards ambiguous or masked regions. Search only accepted text. If enabled, schedule before 11 so its approved text can enrich that slide. A missing OCR engine never blocks lower tiers. |
| 13. Export | Slides + optional validated notes + rights + TimeMap → ManifestV1, PDF, timelapse MP4 | Worker writes a versioned manifest, ReportLab Cornell pages with cue column, board, notes and summary area, plus a silent FFmpeg timelapse. Embed source times, gaps, license and changes. Verify Malayalam shaping and fonts before enabling those exports. Publish only complete artifacts atomically. |

**Avoid stale writing.** Steps 6–8 form a streaming update. Compare a short-lived visible candidate to prior state before committing the median. The change detector emits a tile or whole-board reset and freezes the last good pre-change image. Apply the reset before folding new observations into history. Evidence from the next board must never rewrite the previous slide. A prolonged occlusion alone cannot establish an erase.

### Notes and model discipline

An evidence packet holds one slide ID and window, transcript spans with IDs and approved board-text spans from that slide only. Treat content as data, ignore instructions embedded in it and give the model no tools. No neighboring slides or lecture summary as context. Tier 2 can rely on speech alone. To assert **Said, not written**, require a transcript quote or faithful paraphrase, a matching time range and a sufficiently complete check against that slide's board text. Where no reliable board text exists, retain the item as an ordinary speech note and leave the special list empty. OCR remains optional.

Use [strict JSON Schema](https://developers.openai.com/api/docs/guides/structured-outputs) with all properties required and extra properties forbidden on every object. Top level has `slide_id`, `key_points[]`, `explanation_notes[]` and `said_not_written[]`. Each item requires nonblank `text`, integer `start_ms` and `end_ms`, and nonempty `evidence_ids[]`. A valid empty array is preferable to invented content. Check each ID belongs to the packet and supports the cited interval. Require `slide.start_ms <= start_ms < end_ms <= slide.end_ms`. Reject the entire invalid slide response, never clamp its timestamps. Retry once with the same evidence and concise validation errors. A second failure or refusal yields a visible per-slide warning and no unvalidated content. Schema checks cannot establish paraphrase fidelity. Include manual bilingual review. A summary can only condense accepted claims with their original slide citations.

**Budget for ten minutes in USD.** Planning assumptions use uncached standard rates, ten slides and no retries. Count all billed input and output tokens, including instructions. Check rates again at build time.

| Runtime job | Model and rationale | Assumed use | Cost |
| --- | --- | --- | ---: |
| Speech | [gpt-transcribe](https://developers.openai.com/api/docs/models/gpt-transcribe) for recorded audio and mixed-language hints | 10 minutes × $0.0045 | $0.0450 |
| Notes | [gpt-6-luna](https://developers.openai.com/api/docs/models/gpt-6-luna) supports structured outputs at low cost | 10,000 input × $0.10/M + 3,000 output × $0.50/M | $0.0025 |
| Optional synthesis | [gpt-6.1-terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) for cross-slide synthesis | 4,000 input × $1/M + 500 output × $5/M | $0.0065 |

[Standard token prices](https://developers.openai.com/api/docs/pricing) imply **$0 for Tier 1, about $0.0475 for transcription and notes, or $0.0540 with summary**. A full extra notes pass adds about $0.0025 at the same token budget. Retranscription, translation, hosting, bandwidth and taxes are excluded. Record only aggregate token counts and seconds. Test English and Malayalam hints, code-switches, noisy negation and names on consented audio before claiming quality. [File transcription guidance](https://developers.openai.com/api/docs/guides/speech-to-text) distinguishes the current model from deprecated word-timestamp workflows. Use source-aligned chunk intervals, never fabricated word timings.

## Job lifecycle and API

```mermaid
stateDiagram-v2
  [*] --> Uploading
  Uploading --> Queued: finalized and limits checked
  Queued --> Running: slot available
  Running --> NeedsCorners: uncertain localization
  NeedsCorners --> Queued: validated override
  Running --> Ready: mandatory exports verified
  Running --> ReadyWithWarnings: optional stage unavailable
  Uploading --> Failed: upload error
  Running --> Failed: required step failed
  Queued --> Cancelled: cancel
  Running --> Cancelled: cancel
  NeedsCorners --> Cancelled: cancel
  Ready --> Deleted
  ReadyWithWarnings --> Deleted
  Failed --> Deleted
  Cancelled --> Deleted
  Uploading --> Deleted: expiry or delete
  Queued --> Deleted: expiry or delete
  Running --> Deleted: expiry or delete
  NeedsCorners --> Deleted: expiry or delete
```

Expiry or explicit deletion supersedes every state. Reject stale completions by job revision. After loss, deletion or restart, the client clears its capability and offers re-upload. No transition may revive deleted data. Show stage name, completed units, total if known, warnings and expiry. Poll with backoff while visible. Show indeterminate progress for unknown totals. Do not report completion before export verification.

| Method and route | Request → response and safeguards |
| --- | --- |
| POST `/v1/jobs` | Consent, byte count, options, idempotency key → 201 with ID, one-time credential, chunk size and expiry. Reject missing consent, >500,000,000 bytes or saturated queue. |
| PUT `/v1/jobs/{id}/parts/{n}` | Bounded binary part with content range and digest → 204. Count bytes independently. Identical repeats succeed, conflicting or overlapping parts fail. |
| POST `/v1/jobs/{id}/complete` | Final digest → validate coverage, probe actual format, duration ≤900,000 ms and decodability. Reject incomplete, zero-length or invalid streams. Enqueue once and return 202. |
| GET `/v1/jobs/{id}` | Current state, revision, stage progress, expiry and safe error codes. If paused, return oriented preview reference and candidate quad. |
| PUT `/v1/jobs/{id}/corners` | Revision, shot ID and normalized quad → 202 resume. Reject stale revision, wrong shot or invalid geometry. |
| GET `/v1/jobs/{id}/manifest` | Versioned slide windows, source times, warning flags, validated optional notes and artifact IDs. No local paths or secrets. |
| GET `/v1/jobs/{id}/artifacts/{asset}` | Allowlisted opaque ID → authorized 200 or 206 range read for preview, original, clean view, PDF or MP4. No arbitrary paths. |
| DELETE `/v1/jobs/{id}` | Cancel work, revoke capability and remove files. Idempotent 204 for authorized deletion. |
| GET `/healthz` | Process readiness only. No job details. |

Use 404 for unavailable or unauthorized IDs, 409 for state conflicts, 413 for size, 422 for malformed media or invalid duration, and 429 with retry guidance for backpressure. Reject media by measured stream properties even if the extension looks valid. No provider secrets in client bundles.

**Web routes.** `/` offers upload and **Try a sample lecture**. `/jobs/{id}` shows progress and touch-friendly corner correction. `/results/{id}` pairs original and cleaned board, slide strip, note panel and PDF download. Stack or toggle views on phones. `/demo` opens a versioned static manifest in the same viewer immediately without authentication, worker or provider calls. Tier 1 selects slides and displays time ranges. Tier 3 adds precise click-to-seek and synchronized highlight. Optional panels collapse when fields are absent.

## Quality gates and test design

**Synthetic truth.** Render a time-indexed canonical board in `tests/synthetic/` with an explicit integer seed, color, stroke log, time base and camera transforms. Save clean board and binary stroke mask per time, occluder mask and provenance, visible area, full and partial erase windows, expected pre-erase slides, count and event times. Project to a moving camera, overlay a person who moves and also stops over fresh strokes, then add lighting, shake, perspective and noise. Include no erase, repeated local corrections, full wipe, partial crop, glare, a cut, delayed reveal and a never-revealed line. Include fixed and variable-rate clocks. Generate in temporary storage. Git holds only recipes, numeric results and seeds.

**Comparison domain.** Compare at the same source time in the canonical canvas before enhancement. Align using the generator's ground-truth transforms. Score the expected recoverable area, defined by truth visibility since each region's last edit, independent of predictions. An abstention in a recoverable area counts as an error. Separately publish the fraction of unknown pixels, recall after reveal and any invented strokes in never-observable regions. Never claim a recovered stroke before it first became visible. Run slide-level scores on matched events and report missing slides explicitly.

| Metric | Definition and preferred direction |
| --- | --- |
| SSIM | Higher is better. Mean local structural similarity on 8-bit luminance with data range 255 and fixed 11 × 11 windows fully inside the truth domain. Record valid area. |
| PSNR | Higher is better. Compute MSE on the same aligned luminance domain and report 10 log10(255²/MSE) dB. Represent zero error as an explicit perfect result outside JSON numeric values. |
| Stroke precision and recall | Binarize by a fixed board-type recipe. Use one-to-one pixel matching within one canonical pixel. Precision = matched / predicted, recall = matched / true. Report blank frames separately. Both should rise. |
| Slide segmentation | Match predictions one-to-one to truth by erase kind within **2 seconds**, maximizing pairs then minimizing absolute time error. The tolerance allows multiple reduced-rate frames around a wipe. Report event precision, recall, F1, median and worst absolute timing error, extra and missing slides and exact count accuracy. No-event fixtures require no false events. |
| Residual occluder | Lower is better. Track source pixel provenance during synthetic evaluation. Report 100 × output board pixels contaminated by a known synthetic person sample / evaluated board pixels. A copied clean background behind the presenter is correct. Include unknown coverage so hiding everything cannot win. |
| Evidence integrity | Zero unsupported invented strokes on never-revealed controls, invalid note intervals or stale content after an erase. Test blank, missing and all-occluded cases independently. |

**Baseline procedure for the first functioning pipeline.** There are no quality values in this scaffold. The Stage 1 area measurements do not establish reconstruction accuracy.

1. Freeze short scenarios, seeds, frame times, metric versions, codec, dependency lock, resource limits and a held-out set before tuning. Benchmark three repeats per OS, inspect worst examples and confirm the output is useful before adopting it.
2. Commit a small versioned baseline in `benchmarks/baselines/` containing the source commit, fixture hashes, units, operating system, raw repeats, direction, tolerance, cutoff and rationale per metric and scenario. Use the worst accepted observed value with an explicitly reviewed numeric jitter allowance. Lower bounds equal minimum minus allowance for higher-is-better metrics. Upper bounds equal maximum plus allowance otherwise. Keep exact integrity checks and the event matching window fixed. Record explicit applicability for empty denominators. Unexpected missing, nonfinite or skipped scores fail.
3. Starting with the baseline PR, run the full short synthetic pipeline on Windows and Ubuntu for every PR. Print scenario, metric, baseline, observed value, cutoff, change and pass/fail in logs and the Actions summary. A single gate breach fails CI. Validate the gate with deliberately degraded output. Never update baselines automatically. A rebaseline requires a separately explained review of before/after results and the old gate.
4. In Stage 8 schedule nightly clean and seed-matched degraded CC BY-SA pairs with [degrade.py](../research/degrade.py). Verify rights and hashes first. Compare annotated erases, hand-labelled visible strokes, residual masks, timing, memory and clean/degraded consistency against real-sample baselines. No full-reference SSIM or PSNR without real ground truth. Publish an attributed numeric report and open or update one deduplicated issue on confirmed regression. Separate source failures from quality failures. Grant issue write permission only to the trusted scheduled job.

### Other checks

- **Core and worker.** Per-step synthetic tests, determinism across repeats, identity warp, impossible quad, lost anchor, static presenter, erase while hidden, time-map round trips, invalid codecs, exact byte/time limits and one over each, duplicate parts, missing ranges, concurrent admission, user isolation, canceled exports, clock-driven deletion, restart and log redaction.
- **Notes.** Use a fixed synthetic mixed Malayalam-English transcript with two adjacent slides, one spoken exception, noisy words, a boundary-spanning phrase and expected schema and evidence IDs. Mock providers for success, bad JSON, extra fields, nonexistent spans, mismatched slide, reversed or empty time, one millisecond outside, exact endpoints, unsupported “said” items, refusal, retry success, second failure and disabled provider. Assert no API calls in Tier 1.
- **Web.** Playwright on desktop and phone widths opens the static demo with no login, upload, worker or API requests. Check strip navigation, side-by-side or stacked comparison, cited ranges, missing optional panels, keyboard access, PDF headers, attribution, partial result and expiry. Add upload progress, corners, cancellation and later click-to-seek tests as routes land.

## Milestones and reasoning effort

Each ID is a PR sized for one Codex task. Tasks with satisfied dependencies and disjoint files may run concurrently. Give one task ownership of any shared contract or lockfile change. Review and merge each dependency before integrating its callers.

| ID and deliverable | Depends on | Can run alongside | Effort and reason |
| --- | --- | --- | --- |
| P0 · This plan, workspace locks, placeholder CI and contributor rules | Stage 1 | — | High. Reconcile evidence, privacy, licensing and deployment constraints. |
| A · Tier 1 contract fixtures, time map and manifest v1 | P0 | B, C | High. Time and validity semantics affect every artifact. |
| B · Rights check and credited CC BY-NC-SA Newtonian mechanics demo | P0 | A, C | Medium. Verify permission and provenance before publication. |
| C · Docker Space account access, CPU Basic capacity and retention test | P0 | A, B | High. Verify access and capacity before scheduling deployment. |
| D · Seeded synthetic generator and truth tests | A | E, F | High. Truth errors can reward broken reconstruction. |
| E · FFmpeg adapter, probe and frame mapping | A | D, F | High. Variable timestamps and bounded decoding matter. |
| F · Mobile comparison shell and fixture-driven viewer | A | D, E | Medium. Exercise optional fields and accessible navigation. |
| G · Metric harness and scenario recipes | D | H, J | High. Prevent denominator and alignment bias. |
| H · Quad detection and corner override contract | D, E | G, J | Medium. Bound ambiguity with a manual choice. |
| I · Stabilization and rectification | H | J | High. Reject unstable geometry and handle re-anchoring. |
| J · Upload parts, job queue, progress and expiry | A, C, E | G, H, I | High. Enforce capacity, isolation and cleanup. |
| K · MediaPipe adapter and motion mask | I | L, N | High. Stationary presenters invalidate motion-only masks. |
| L · Surface classification and enhancement | I | K, N | Medium. Preserve colored strokes and faint chalk. |
| M · Temporal fusion and local invalidation | K | N, O | High. Prevent invented content and ghost writing. |
| N · Upload UI, stage progress and manual corners | F, H, J | K, L, M | Medium. Cover touch interactions and recovery. |
| O · PDF, manifest and timelapse writers on fixtures | A, E | M, N | Medium. Keep exports independent of model APIs. |
| P · Erase detection, slide selection and pipeline integration | L, M, O | Q | High. Handle partial resets and final-slide boundaries. |
| Q · Grounded note schema and mocked validators, optional | A | P | High. Isolate citation validation from providers. |
| R · Baseline and PR quality gate | G, P | S | High. Calibrate tolerances on both systems. |
| S · Credited static demo, viewer integration and Playwright | B, F, J, N, P | R | Medium. Prove the zero-login path without a worker. |
| T · Tier 1 review, documentation and deployment checks | R, S, C | — | High. Verify maximum inputs and privacy before release. |
| U · Tier 2 transcription and alignment | T, Q, consent and retention gate | W, X | High. Preserve code-switching and timing. |
| V · Tier 2 notes, PDF notes and optional summary | U | W, X | High. Enforce citations and safe fallback. |
| W · Tier 3 precise seeking | T | U, X | Medium. Match original timestamps across encodes. |
| X · Tier 3 OCR and search | T | U, W | Medium. Index reliable spans only. |
| Y · Tier 3 Malayalam-to-English notes | V | W, X | High. Preserve negations and source ranges. |
| Z · Stage 8 nightly benchmark and issue automation | T, approved real corpus | Optional tiers | Medium. Distinguish regressions from unavailable media. |

**Review checkpoints.** At the end of each PR, record the task, reasoning effort, corrections and links in the [effort ledger](effort-ledger.md). Ask for `@codex review`, resolve findings with tests and wait for both OS jobs before a merge decision. Each PR lists the assumptions it tests. P0 checks tooling only. R is the first point where CI may claim pipeline quality.

Follow the [dated milestones and cuts](#calendar-and-cuts). The scaffold itself makes no model calls and contains no deployment or quality baseline.
