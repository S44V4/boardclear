# Stage 2 · BoardClear plan

**First validation user: a teacher or institution publishing a study pack from an existing recording.** Can they approve an accurate, shareable pack without exposing the source lecture? Check both publisher effort and whether a student can find the derivation and its spoken qualification.

The [Stage 1 addendum](01-understand.md#owner-addendum--1-january-2027) updates the original hypotheses. The measured studio clips still motivate per-stroke evaluation. A hand can hide a symbol even when little of the board is covered. Mark unrecoverable regions as gaps. Phone clips are secondary robustness tests only.

## Release boundaries

| Tier | Include | Safe cut |
| --- | --- | --- |
| 1 · Required | Teacher upload, private processing (1–8), read-only preview, explicit approval, publish/share link, approved slides PDF, public viewer and preprocessed CC BY-NC-SA demo pack | Works without speech, AI or OCR. A teacher can reject and discard an unsatisfactory draft. No automatic publication. |
| 2 | Transcription and grounded notes (9–11), Review & Edit screen, annotated PDF | Edit or delete notes, reorder or merge slides and set title and subject. If disabled, keep Tier 1 approval with a neutral default title and no subject. |
| 3 · Only if ahead | Course pages, authorized click-to-seek polish, OCR/search and Malayalam-to-English notes | Course pages and search list only approved publications. Translation needs Tier 2. Never expose a raw recording for seeking. |

No live streams, digital pens, handwriting-to-LaTeX or simultaneous multi-board reconstruction.

## Owner decisions

### Ownership, audience and flow

- **Labels.** Use Owner decisions and Owner defaults throughout the evidence because the owner sets product scope and can override validation assumptions.
- **Publishers first.** Colleges, tuition centres and coaching institutes have the original recordings and a duty to check distribution quality. Give authorized teachers and institutional publishers upload and approval rights. Students consume the published pack without login and have no upload role.
- **Teacher upload → processing → private review and editing → explicit publish → public share link and PDF.** A generated draft may contain wrong equations or speech. Require approval of the exact revision, including the PDF, before exposing it. Keep raw inputs for at most 24 hours to limit exposure. Persist only teacher-approved packs until teacher deletion so links remain useful after processing.
- **Tier cuts.** Ship the complete publish path in Tier 1 before the full editor and notes in Tier 2. Defer course organization, seeking, search and translation to Tier 3. The publisher can distribute a checked PDF without AI. Seat-phone footage stresses the system but does not define the launch workflow.

### Worker hosting

**Select Modal Starter** for a Python 3.11 background Function with 4 physical CPU cores and 8 GiB RAM. Hugging Face [requires a paid plan for new Docker Spaces](https://huggingface.co/docs/hub/spaces-overview). Modal gives us monthly compute credits, a configurable Linux image, no VM to maintain and a direct [GitHub Actions deployment](https://modal.com/docs/guide/continuous-deployment). The other options can run a container but add deployment or operational work.

Official pricing checked 1 January 2027. Monthly grants are shared allowances. No host guarantees throughput or a zero bill.

| Option | Free compute and fit | Operational trade-off |
| --- | --- | --- |
| [Modal Starter](https://modal.com/pricing) | $30 monthly compute credits. $0.0000131 per physical core-second and $0.00000222 per GiB-second. [Request CPU and RAM](https://modal.com/docs/guide/resources) per invocation. | Use a protected deployment job and Modal credentials. Cold starts, platform coupling, egress and storage costs require monitoring. |
| [Google Cloud Run Jobs](https://cloud.google.com/run/pricing) | 240,000 vCPU-s and 450,000 GiB-s monthly at the US central reference rates for jobs. [2 vCPU can use 8 GiB](https://cloud.google.com/run/docs/configuring/jobs/memory-limits). | Good portable alternative. Build and push an image, configure billing and IAM, deploy and invoke a Job from a separate control API. |
| [Oracle Cloud Always Free](https://www.oracle.com/cloud/free/) | [A1 allocation](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) of 1,500 OCPU-hours and 9,000 GB-hours monthly, equivalent to 2 Arm OCPUs and 12 GB. | Home-region capacity can be scarce. Verify Arm MediaPipe compatibility and maintain a VM, updates and GitHub deployment access. |
| [Azure Container Apps Jobs](https://azure.microsoft.com/en-us/pricing/details/container-apps/) | Consumption grant of 180,000 vCPU-s and 360,000 GiB-s monthly. [4 vCPU with 8 GiB](https://learn.microsoft.com/en-us/azure/container-apps/containers) fits. | Requires an environment, identity, registry and job invocation wiring. Check log and storage costs separately. |

**Cost hypothesis.** At exactly the requested allocation, 600 × (4 × $0.0000131 + 8 × $0.00000222) ≈ **$0.0421 per ten-minute job**. Ten such jobs cost about $0.42 before credits. Cold starts, retries, burst use, API traffic, database, durable pack storage, model calls and egress are extra. Use a short-upload pilot, admission quotas and a credit budget check before dispatch. Stop new work before exhausting the approved allowance. No paid plan or live deployment is authorized by this document.

Build an [image](https://modal.com/docs/guide/images) with FFmpeg/ffprobe, headless OpenCV, NumPy and compatible MediaPipe wheels. Verify imports and CPU inference in the image. Deploy with `modal deploy` from a protected main workflow after CI. Spawn a job with a 1,200 s [function timeout](https://modal.com/docs/guide/timeouts) and return 202. [HTTP requests time out at 150 s](https://modal.com/docs/guide/webhook-timeouts), so poll job status. Pass an opaque job ID rather than user content in provider invocation records.

**Acceptance test at C and T.** Time three 10-minute 720p jobs, cold and warm, from accepted upload to private slide PDF. Target about 600 seconds per run, report queue time, decode, masks, fusion, export, peak RSS, retries and actual credits. Profile the 15-minute and 500 MB upper bounds separately, enforce any smaller live pilot limit in the UI and API, and never silently relax quality. These are targets, not measured results. Keep the judges' demo preprocessed even if no worker is available.

### Public demo and licensing

Use **Newtonian mechanics, Classical Physics L02, 10:00–15:00** for the noncommercial judges' demo. It had the strongest measured occlusion, with 104 of 264 usable observations above 20% and a 53.9% peak. Serve the preprocessed manifest and assets independently of the worker so opening the demo cannot trigger a cold start. Follow the [demo notice](../data/SOURCES.md#public-demo) on every slide, PDF page, timelapse and screenshot. Keep the source link, visible credit, changes and CC BY-NC-SA mark together. The MIT code license is separate. This decision covers the public demo only. The Stage 8 nightly corpus still needs its own verified CC BY-SA sources.

### Product framing

Prioritize a complete study pack of readable slides and grounded notes. Occlusion is intermittent in the [studio measurements](01-understand.md#measured-problem), and cleanup cannot capture a spoken caveat. Tier 1 remains independently useful. Validate the phone-recording hypothesis separately with consent.

### Calendar and cuts

The planning window starts **27 December 2026**. Submission is expected around **19 January 2027**. Protect time for evidence and review even when optional features slip.

| Deadline | Deliverable | If time slips |
| --- | --- | --- |
| 7 January 2027 | Finish and deploy Tier 1 (A–P and R–T), including J1/J2 for approval and public sharing, the credited demo, PDF, evaluation and deployment checks. | Drop Tier 3 (W, X, Y) immediately. Reallocate 8–13 January to Tier 1 first. Keep privacy, tests and deployment checks. Report any missed deadline. |
| 13 January | Finish Tier 2 (Q, U, V), including V1 for Review & Edit and cited notes in the PDF. | Cut the optional lecture summary first. If consent, retention or quality gates still fail, defer Q/U/V/V1 together and ship the tested slide pack. |
| Only while ahead, before 14 January | W for course pages and seek polish, X for OCR/search and Y for translation, with dependencies satisfied. | Cut Y, then X, then W. Cancel all three on a missed tier deadline. |
| 14–18 January | Freeze features. Resolve review findings, finish docs, compile evidence and record the attributed demo video. Verify Stage 8 automation (Z) with an eligible corpus. | Keep CI and the release checks. Document a blocked real benchmark if the corpus is unavailable. Never substitute synthetic results for measured real results. |
| Around 19 January | Submit the verified release and evidence. | Confirm the actual submission deadline with the organizer. |

### Stage 1 answers

These defaults answer the [original questions](01-understand.md#clarifying-questions). They are decisions for validation, not interview findings or permission to record.

| Question | Decision | Reason |
| --- | --- | --- |
| 1. Who validates first? | **Owner default (may be overridden)** — First validation user: a teacher or institution publishing a study pack from an existing recording. | Publishers hold source files and need to check quality before distribution. |
| 2. Can we record and publish? | **Owner default (may be overridden)** — Treat consent as pending. Get explicit recording permission from the teacher and identifiable participants. Obtain separate permission for public excerpts. Measure one off-axis phone clip when available. | A classroom recording can identify people by face and voice. A private trial does not grant publication rights. |
| 3. What if a line never appears? | **Owner default (may be overridden)** — Mark the gap and timestamp. Link to the original interval only in the private teacher preview before expiry. | Teachers can check evidence without exposing the original to learners. |
| 4. How should mixed speech read? | **Owner default (may be overridden)** — Preserve Malayalam-English code-switching and citations. Offer English alongside the original only in Tier 3. | Translation can change technical terms or negations. |
| 5. What counts as useful? | **Owner default (may be overridden)** — Compare time to find a specified step with and without the pack. Require correct retrieval with no increase in missed spoken qualifications. Record rewinds secondarily. | Faster lookup matters only when the student also recovers the explanation accurately. |

## Architecture and deployment

```mermaid
flowchart LR
  T["Signed-in teacher or institute"] --> W["Next.js App Router on Vercel"]
  W --> A["FastAPI control API on Modal"]
  T -->|"scoped upload parts"| E["Private temporary storage"]
  A -->|"job ID"| J["Modal CPU Function"]
  J --> E
  J --> F["FFmpeg and MediaPipe adapters"]
  J --> C["Pure boardclear_core"]
  J -.->|"optional consented Tier 2"| O["OpenAI speech and notes"]
  A --> M["Durable metadata and role checks"]
  A -->|"publish approved snapshot"| P["Durable private pack assets"]
  S["Student, no login"] --> V["Share viewer and PDF"]
  V -->|"published revision only"| A
  V -->|"demo"| D["Static credited demo pack"]
```

Upload parts directly using narrow, short-lived grants to private storage. Keep large bodies off [Vercel Functions](https://vercel.com/docs/functions/limitations). Stream bounded batches, reducing resolution and rate before retention. Worker adapters own I/O, native resources, secrets, clocks and retries. Core functions operate on typed arrays and explicit state. Durable metadata and object storage must survive worker shutdown. Select and budget those services before milestone J. Never use the container filesystem as the published store.

### Data and retention

```mermaid
flowchart TD
  U["Teacher video"] --> J["Job · 24 h deadline from reservation"]
  J --> F["Temporary frames, audio, masks"]
  F --> B["Clean draft slides"]
  F -.->|"opt-in audio only"| O["Transcription"]
  O --> X["Private timed transcript"]
  X -.->|"slide-local text"| N["Validated notes"]
  B --> R["Private draft and preview PDF"]
  N --> R
  R -->|"teacher approves exact revision"| P["Copy clean slides, approved notes and PDF"]
  P --> L["Published pack and share URL"]
  L -->|"teacher deletes"| Z["Revoke link and purge publication"]
  J --> H["Purge within 24 h"]
  F --> H
  X --> H
  R --> H
```

- Use authenticated publisher sessions and server-side membership and ownership checks. A student link is read-only. Keep credentials out of URLs, logs and analytics. Allowlist CORS origins and enforce object authorization independently. Disable content tracing and private caching.
- Enforce expiry no later than 24 hours after reservation on video, audio, frames, transcripts, masks, draft notes, intermediate slides, drafts, previews, temporary PDF and timelapse. Release buffers promptly. Deny reads and new work at expiry. Use independent scheduled cleanup and storage lifecycle rules, including abandoned multipart uploads, failed copies, stale workers and crash recovery. Retries never extend expiry. No backups of raw media.
- A published snapshot consists only of sanitized reconstructed slides, approved metadata, approved notes if present, timestamps and their matching PDF. It persists until the teacher deletes it. No raw frame, voice, face, transcript, private job path, source link or unapproved version may leak through assets, PDF metadata or client payloads. Require inspection of gaps and residual faces. Use private objects served after a live publication check and no-store responses. Revoke the link immediately on deletion, remove every stored revision and retry failed purges. Downloaded copies cannot be recalled.
- Publication must finish before draft expiry. Stage and verify all approved copies independently of the job, then atomically check ownership, approval, revision and deadline and switch the public pointer. Keep the old approved revision visible until success. Purge failed staged copies and superseded versions. Job cleanup must never break a published pack.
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

Expiry or explicit deletion supersedes every state. Reject stale completions by job revision. After loss, deletion or restart, the client clears its job reference and offers re-upload. No transition may revive deleted data. Show stage name, completed units, total if known, warnings and expiry. Poll with backoff while visible. Show indeterminate progress for unknown totals. Do not report completion before export verification.

| Method and route | Request → response and safeguards |
| --- | --- |
| POST `/v1/jobs` | Publisher session, consent, byte count, options, idempotency key → 201 with private job ID, scoped upload grant, chunk size and expiry. Reject missing consent, >500,000,000 bytes or saturated queue. |
| PUT `/v1/jobs/{id}/parts/{n}` | Bounded binary part with content range and digest → 204. Count bytes independently. Identical repeats succeed, conflicting or overlapping parts fail. |
| POST `/v1/jobs/{id}/complete` | Final digest → validate coverage, probe actual format, duration ≤900,000 ms and decodability. Reject incomplete, zero-length or invalid streams. Enqueue once and return 202. |
| GET `/v1/jobs/{id}` | Current state, revision, stage progress, expiry and safe error codes. If paused, return oriented preview reference and candidate quad. |
| PUT `/v1/jobs/{id}/corners` | Revision, shot ID and normalized quad → 202 resume. Reject stale revision, wrong shot or invalid geometry. |
| GET `/v1/jobs/{id}/manifest` | Versioned slide windows, source times, warning flags, validated optional notes and artifact IDs. No local paths or secrets. |
| GET `/v1/jobs/{id}/artifacts/{asset}` | Allowlisted opaque ID → authorized 200 or 206 range read for preview, original, clean view, PDF or MP4. No arbitrary paths. |
| DELETE `/v1/jobs/{id}` | Cancel work, revoke capability and remove files. Idempotent 204 for authorized deletion. |
| GET `/healthz` | Process readiness only. No job details. |

Use 404 for unavailable or unauthorized IDs, 409 for state conflicts, 413 for size, 422 for malformed media or invalid duration, and 429 with retry guidance for backpressure. Reject media by measured stream properties even if the extension looks valid. No provider secrets in client bundles.

### Private jobs and durable packs

- **jobs** — ID, institution and publisher IDs, revision, state, progress, input metadata, private object prefix, consent and options, created and expiry times, safe error code. Remove job content and metadata at expiry. A finished job creates a private draft only.
- **packs** — ID, owner and institution, nullable source job ID (set null on expiry), title, subject, edit revision, state, published revision pointer, unique random share slug, approval actor and time, publication and deletion times. Draft → approved and published → deleted. No public lookup succeeds until publication. Use tombstones without personal data only while purge is pending.
- **pack revisions and assets** — keyed by pack and revision, with ordered stable slide IDs, constituent time windows, sanitized object keys and digests, note IDs, validated source spans, approval and PDF digest. A draft edit never mutates a published snapshot. A replacement draft has its own expiry within 24 hours and needs new approval. Preserve disjoint windows on merges. Never extend a citation across a gap. Invalidate approval and regenerate the PDF on any edit.
- Teacher authorization requires an active publisher role and matching tenant and owner or explicit delegation. Repeat checks on every operation. Students access only the two public routes below and their allowlisted published assets.

| Method and route | Contract |
| --- | --- |
| GET `/v1/packs/{id}` | Owner-only draft or published snapshot, edit revision and private PDF preview. |
| PATCH `/v1/packs/{id}` | Tier 2 owner edits with If-Match. Set title and subject, edit or delete notes, reorder or merge slides. Revalidate citation bounds and references. Reject stale, foreign or invalid IDs. |
| POST `/v1/packs/{id}/publish` | Owner sends exact preview digest, revision and explicit approval. Atomically activate that snapshot, returning a share URL. An idempotent retry cannot publish a different revision. |
| DELETE `/v1/packs/{id}` | Owner revokes sharing and purges the pack independently of the source job. Return 204. |
| GET `/v1/public/packs/{slug}` | Public viewer data for the active approved revision only. Return 404 for unknown, unpublished or deleted packs. |
| GET `/v1/public/packs/{slug}/assets/{key}` | Public read of an approved slide or the matching PDF only. Resolve opaque keys against the active revision on every request. |

**Web routes.** Signed-in publishers use `/upload`, `/jobs/{id}` and `/packs/{id}/review`. Tier 1 presents a preview and approve/discard choice. Tier 2 adds the full editor. Original versus cleaned comparison and click-to-seek are teacher-only while raw media exists. After expiry, show timestamps without playback. Students use `/p/{slug}` with a mobile slide strip, approved notes panel and PDF download. No login, upload or draft controls. `/demo` opens the same viewer with static approved assets. Course pages may group active published packs in Tier 3.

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
- **Web.** Verify a student cannot upload or read drafts. Test wrong-tenant access, stale approval, edits and merged citations, PDF version parity, unchanged public access after job expiry, immediate deletion and denied direct asset requests. Playwright on desktop and phone widths opens the static demo with no login, upload, worker or API requests. Check strip navigation, side-by-side or stacked comparison, cited ranges, missing optional panels, keyboard access, PDF headers, attribution, partial result and expiry. Add upload progress, corners, cancellation and later click-to-seek tests as routes land.

## Milestones and reasoning effort

Each ID is a PR sized for one Codex task. Tasks with satisfied dependencies and disjoint files may run concurrently. Give one task ownership of any shared contract or lockfile change. Review and merge each dependency before integrating its callers.

| ID and deliverable | Depends on | Can run alongside | Effort and reason |
| --- | --- | --- | --- |
| P0 · This plan, workspace locks, placeholder CI and contributor rules | Stage 1 | — | High. Reconcile evidence, privacy, licensing and deployment constraints. |
| A · Tier 1 contract fixtures, time map and manifest v1 | P0 | B, C | High. Time and validity semantics affect every artifact. |
| B · Rights check and credited CC BY-NC-SA Newtonian mechanics demo | P0 | A, C | Medium. Verify permission and provenance before publication. |
| C · Modal image, credit budget and 720p capacity test | P0 | A, B | High. Verify access and capacity before scheduling deployment. |
| D · Seeded synthetic generator and truth tests | A | E, F | High. Truth errors can reward broken reconstruction. |
| E · FFmpeg adapter, probe and frame mapping | A | D, F | High. Variable timestamps and bounded decoding matter. |
| F · Mobile teacher preview and student pack viewer on fixtures | A | D, E | Medium. Exercise optional fields and accessible navigation. |
| G · Metric harness and scenario recipes | D | H, J | High. Prevent denominator and alignment bias. |
| H · Quad detection and corner override contract | D, E | G, J | Medium. Bound ambiguity with a manual choice. |
| I · Stabilization and rectification | H | J | High. Reject unstable geometry and handle re-anchoring. |
| J · Publisher auth, private upload, job progress and expiry | A, C, E | G, H, I | High. Enforce capacity, isolation and cleanup. |
| J1 · Drafts, versioned approval and durable publication | J, O | K, L | High. Decouple publication from the expiring job. |
| J2 · Teacher preview and publish, public share URL and PDF | J1, F | M, N | High. Enforce owner approval and public asset isolation. |
| K · MediaPipe adapter and motion mask | I | L, N | High. Stationary presenters invalidate motion-only masks. |
| L · Surface classification and enhancement | I | K, N | Medium. Preserve colored strokes and faint chalk. |
| M · Temporal fusion and local invalidation | K | N, O | High. Prevent invented content and ghost writing. |
| N · Upload UI, stage progress and manual corners | F, H, J | K, L, M | Medium. Cover touch interactions and recovery. |
| O · PDF, manifest and timelapse writers on fixtures | A, E | M, N | Medium. Keep exports independent of model APIs. |
| P · Erase detection, slide selection and pipeline integration | L, M, O | Q | High. Handle partial resets and final-slide boundaries. |
| Q · Grounded note schema and mocked validators, optional | A | P | High. Isolate citation validation from providers. |
| R · Baseline and PR quality gate | G, P | S | High. Calibrate tolerances on both systems. |
| S · Credited static demo, viewer integration and Playwright | B, F, J2, N, P | R | Medium. Prove the zero-login path without a worker. |
| T · Tier 1 review, documentation and deployment checks | R, S, C | — | High. Verify maximum inputs and privacy before release. |
| U · Tier 2 transcription and alignment | T, Q, consent and retention gate | W, X | High. Preserve code-switching and timing. |
| V · Tier 2 notes, PDF notes and optional summary | U | W, X | High. Enforce citations and safe fallback. |
| V1 · Private Review & Edit, title, subject, notes and slide changes | V, J2 | W, X | High. Preserve timing and require fresh approval after edits. |
| W · Tier 3 course pages and teacher-only precise seeking | T | U, X | Medium. Match original timestamps across encodes. |
| X · Tier 3 OCR and search | T | U, W | Medium. Index reliable spans only. |
| Y · Tier 3 Malayalam-to-English notes | V | W, X | High. Preserve negations and source ranges. |
| Z · Stage 8 nightly benchmark and issue automation | T, approved real corpus | Optional tiers | Medium. Distinguish regressions from unavailable media. |

**Review checkpoints.** At the end of each PR, record the task, reasoning effort, corrections and links in the [effort ledger](effort-ledger.md). Ask for `@codex review`, resolve findings with tests and wait for both OS jobs before a merge decision. Each PR lists the assumptions it tests. P0 checks tooling only. R is the first point where CI may claim pipeline quality.

Follow the [dated milestones and cuts](#calendar-and-cuts). The scaffold itself makes no model calls and contains no deployment or quality baseline.
