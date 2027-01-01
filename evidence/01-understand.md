# Stage 1 · Understand the problem

A student filming a derivation from a back row may never get a single clear picture of the whole board. The teacher covers one line while writing the next. A phone sees a skewed rectangle, faint chalk on a greenboard or blackboard, or reflections on a whiteboard. Even a perfectly legible screenshot misses a spoken qualification such as “only when friction is negligible”. Colleges, tuition centres and coaching institutes face the same retrieval problem across entire recorded classes.

The question for BoardClear is whether a learner can recover what was visible **and** find what was said at that point. A stroke covered until it is erased is missing evidence. We must leave that region unresolved.

## Who needs what?

| Person | Job to be done | What would make the result useful? |
| --- | --- | --- |
| Student revising a lecture | Find the exact step where the method changed. | Read the board and replay the few seconds explaining why. |
| Student who missed class | Reconstruct the order of the argument without a friend's memory. | Distinguish visible steps, spoken caveats and gaps. |
| Teacher sharing board notes | Share what the class actually saw before each erase. | Check a questionable line against its source before sharing. |
| Institute with class recordings | Produce review material without manually scrubbing every hour. | Quickly find and review unclear intervals. |

Large edtech studios already capturing a clean digital pen or smart-board feed may need only the notes layer. Their footage would be weak evidence for physical board cleanup. These jobs are hypotheses. No interviews or willingness-to-pay results are claimed.

## Current workarounds

| Workaround | Where it fails |
| --- | --- |
| Pause, rewind and screenshot | The best view of the left side and the best view of the right may be minutes apart. |
| Borrow a notebook | The writer may omit a step or a spoken exception. There is rarely a timestamp to check. |
| Scan a single photo | Deskewing helps one view. It cannot recover pixels behind a person or follow a sequence of erases. |
| Use a transcript-based AI video summary | Speech like “move this here” loses its meaning if the summarizer ignores the board. |
| Install institutional lecture capture | Dedicated cameras, mounting and maintenance cost money. Students with phones cannot count on that hardware. |

## Prior work and limits of verification

- [Sales and Giani, Durham University (2024)](https://doi.org/10.1016/j.advengsoft.2024.103732) describe segmenting the presenter and recovering the whiteboard background from successive lecture frames. The indexed abstract supports the approach. I did not reproduce the authors' results.
- Chinese publications [CN116168233A](https://patents.google.com/patent/CN116168233A/en) and [CN115410232B](https://patents.google.com/patent/CN115410232B/en) describe restoring obstructed board writing using spatial patches or information from other frames. These are translated patent descriptions. Their scope and effectiveness are unverified here.
- A [Stanford CS231A student project](https://web.stanford.edu/class/cs231a/prev_projects_2016/RecoveryandReconstructionofBlackboardorWhiteboardimageswithocclusions.pdf) explored aligning multiple board images and identifying occlusions. The relevant question for phones is whether the same patch can still be located after camera motion.
- [Creating Slides from Video Lecture](https://easychair.org/publications/preprint/wRzJ) discusses presenter removal and slide selection. A [CESCG paper on generating lecture notes as images](https://old.cescg.org/CESCG-2016/papers/Jariabka-Generation_of_lecture_notes_as_images_from_recorded_whiteboard_and_blackboard_based_presentations.pdf) also addresses extracting board states. I checked indexed summaries or excerpts, without independently verifying benchmarks or full methods. Plausible inpainting alone cannot establish what a lecturer wrote.

## Where the evidence can break

| Condition | Risk and handling principle |
| --- | --- |
| Hand shake, oblique perspective, partial board in frame | A line can move between pixels or fall entirely outside the view. Keep the visible boundary explicit. |
| Zoom or pan | The same image coordinate can point to different writing. Treat abrupt reframing as a break in continuity. |
| Teacher stands still or writes behind their body | The first visible stroke can be much later than its creation. No reveal means the original cannot be verified. |
| Partial erase versus full erase | A local correction should replace the old term. A full wipe ends the board state. Mixing the two can revive deleted equations. |
| Multiple boards or sliding panels | The same location may hold unrelated content. Flag a panel switch and exclude simultaneous boards. |
| Whiteboard glare, faint chalk, low light | Reflections can hide ink, and compression can turn chalk dust into apparent strokes. Mark unclear details. |
| Projector beside a board | A bright rectangle may be a projected slide. Inspect the selected boundary. |
| Noisy audio or Malayalam-English code-switching | A missed negation or technical term can change the claim. Cite the recording and omit uncertain paraphrases. |

## Grounding rules

1. Each note cites a nonempty source range within its slide. Require `slide.start <= note.start < note.end <= slide.end`. Split a claim at the boundary or omit it if the evidence is incomplete.
2. Use only the board text and transcript from that window. Keep uncertainty visible. Never fill a missing line with outside context or the next slide.
3. Every **Said, not written** item quotes or faithfully paraphrases a specific timestamped transcript passage. A guessed explanation of a formula fails this test.

## Privacy, consent and scope

The lecturer's face and voice are identifying, and audience members may be recorded. Obtain permission to record and share. Use only openly licensed lectures or recordings made with consent for demos. The product commitment is deletion of uploads after 24 hours and no training on user data. This research has no upload service, so retention enforcement remains untested. Local, licensed research clips stay outside Git. See the [source and reuse notice](../data/SOURCES.md).

Live streaming, digital-pen recordings, handwriting-to-LaTeX conversion and simultaneous processing of multiple boards are outside v1.

## Measured problem

**A whole-board threshold misses small but important obstructions.** At [10:51 in Fluid Mechanics L15](https://www.youtube.com/watch?v=kQuwK6lDJvg&t=651s) the presenter covers part of the derivation, although the mask occupies only 16.3% of the board. At [11:45 in Newtonian mechanics](https://www.youtube.com/watch?v=8X1x9RLaaxc&t=705s) a tighter shot places the lecturer over more than half of the visible board. Neither figure measures how much writing a student missed.

### What the samples show

The three source windows run from 10:00 to 15:00. At one frame per second this gives 900 observations, including 815 with a usable board region. Each percentage is the intersection of the person mask and the selected board polygon divided by that polygon's area. Means weight each usable second equally. The threshold is strictly greater than 20%. Grey gaps are unavailable observations, never zeros.

| NPTEL lecture | Usable / sampled | Mean covered | Peak covered | Over 20% of board | Over 20% as share of all 300 samples |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Fluid Mechanics 15](measurements/fm15-coverage.csv) | 278 / 300 | 10.14% | 16.32% | 0 / 278 (0%) | 0% |
| [Fluid Mechanics 18](measurements/fm18-coverage.csv) | 273 / 300 | 8.03% | 13.67% | 0 / 273 (0%) | 0% |
| [Newtonian mechanics](measurements/cp02-coverage.csv) | 264 / 300 | 16.99% | 53.9% | 104 / 264 (39.39%) | 34.67% |

The last column counts confirmed crossings only, a lower bound when a view is missing. I reviewed the footage and used [manual shot boundaries and corners](../research/corners.json) for the two Fluid Mechanics clips. They exclude 22 and 27 seconds of slides respectively. The wide shot treats the adjacent fixed green surfaces as a single visible rectangle, including the narrow divider. No writing is tracked across panels. Newtonian mechanics frequently pans and zooms. A per-frame green-region estimate selects one dominant visible panel and abstains in 36 frames. That can change the denominator even when the lecturer is stationary.

### How long can new writing stay hidden?

For a fixed shot, divide a perspective-corrected view into 20 × 10 tiles. Compare two clear frames before an obstruction with two clear frames after it. A candidate needs at least 60% mask coverage once and a sustained rise of six percentage points in high-contrast pixels. Clear means less than 5% covered. Reset at each cut. Regions already obscured at the beginning or still hidden at the end have unknown durations.

| Sample | Evidence | Estimated time from stroke to clear view |
| --- | --- | --- |
| [Fluid Mechanics 15](measurements/fm15-reveals.csv) | 3 candidate tiles, median blocked interval 6 s | About 3 s assuming a midpoint stroke |
| [Fluid Mechanics 18](measurements/fm18-reveals.csv) | 6 candidate tiles, median blocked interval 6.5 s | About 3.25 s under the same assumption |
| [Newtonian mechanics](https://www.youtube.com/watch?v=8X1x9RLaaxc&t=831s) | One manual example. The hand is writing at 13:51 and the final 6 is clear at 13:52. | About 1 s for this mark alone |

A camera cannot see through a hand. The midpoint assumption estimates an unobserved onset and the decimals reflect arithmetic, not timing precision. The fixed-shot proxy can count one stroke in several tiles, miss faint chalk or mistake shadows and residual clothing edges for marks. The manually timed example uses a visible writing gesture and is not comparable to the other two medians. The sample does not establish average waiting time across classes.

### Charts and peak-frame checks

Orange marks the estimated presenter and green outlines the measured board. The red line is the 20% threshold. The red line does not indicate that a view is unusable.

**Fluid Mechanics L15** · Prof. Subashisa Dutta, IIT Guwahati / NPTEL · [source](https://www.youtube.com/watch?v=kQuwK6lDJvg) · CC BY-NC-SA · BoardClear measurements and overlay

![L15 coverage by source time](screenshots/fm15-coverage.png)
![L15 mask over the lecturer and equation at 10:51](screenshots/fm15-example.png)

**Fluid Mechanics L18** · Prof. Subashisa Dutta, IIT Guwahati / NPTEL · [source](https://www.youtube.com/watch?v=W5gsnz6mA9E) · CC BY-NC-SA · BoardClear measurements and overlay

![L18 coverage with gaps for slides](screenshots/fm18-coverage.png)
![L18 mask while the teacher reaches toward the diagram at 14:24](screenshots/fm18-example.png)

**Classical Physics L02** · Prof. V. Balakrishnan, IIT Madras / NPTEL · [source](https://www.youtube.com/watch?v=8X1x9RLaaxc) · CC BY-NC-SA · BoardClear measurements and overlay

![Newtonian mechanics coverage with frequent camera movement](screenshots/cp02-coverage.png)
![Newtonian mechanics peak obstruction at 11:45](screenshots/cp02-example.png)

### Limits and phone validation

These are three selected studio segments with tripod-style capture, two teachers and only green chalkboards. I could not verify the camera mounting hardware. A phone at a distance and off-axis will likely give worse legibility, more shake and a smaller board. That does not mean the percentage covered will always be higher. Person segmentation can miss a hand or include nearby objects. There are no hand-labelled accuracy scores, whiteboard glare trials, user interviews or audio-language tests here.

[The research scripts](../research/README.md) allow a paired stress test. Keep the content and timestamps fixed, then use a seeded simulation to introduce perspective tilt, slow drift, shake, changing zoom, downsampling, noise and JPEG artifacts. Compare the same marks and missed board views with the clean source. A full seed-42 run produced 7,500 frames at 192 × 144 over 300 seconds with attribution in the MP4 metadata. This verifies the simulation path only. Record **one consented phone clip** from a real seat later, preferably with a reflective whiteboard, a partial erase and a spoken-only explanation. Manually mark several reveals before comparing estimates.

## Clarifying questions

1. Who can validate the first example with us, a revising student, an absentee or a teacher preparing notes?
2. Can we obtain consent for a short off-axis phone recording, including permission to show selected frames publicly?
3. When a line never becomes visible, should the reader see a marked gap, a link to the original interval or both?
4. Should Malayalam-English notes preserve code-switching or provide a translation alongside the original cited passage?
5. What would count as a useful result for a student, fewer rewinds, faster retrieval of a step or fewer missed qualifications?

## Framing addendum

The three studio clips averaged about 8–17% board coverage by the presenter. The two wider shots never crossed 20%. Newtonian mechanics stood out, with 104 of 264 usable frames above 20% and a 53.9% peak. A hand can still hide a crucial symbol in an otherwise clear frame.

The value we want to test is the **complete study pack**. A student should be able to read a clean slide, find the explanation that went with it and replay a spoken exception. Removing the presenter is one step toward that result. We expect a phone held at an angle from a seat to give worse legibility. We will measure one consented phone clip when available. These studio observations remain the original evidence.

The [owner defaults](02-plan.md#stage-1-answers) record provisional answers to the five questions above.

## Owner addendum · 1 January 2027

The primary users are now **teachers and institutions that publish from existing recordings**, including colleges, tuition centres and coaching institutes. They usually control the original files and need to check quality, accuracy and sharing rights before distributing notes. Students generally lack the original file. They read an approved study pack and download its PDF through a public link without logging in. They do not upload.

First validation user: a teacher or institution publishing a study pack from an existing recording. Ask them to check a derivation, correct or remove an unsupported note, approve the slides and confirm the student link exposes only their approved revision. Measure time to a shareable pack and corrections required. Student retrieval remains a secondary outcome.

The teacher reviews privately before publishing. Raw video, extracted audio, frames, transcripts and unpublished work expire within 24 hours. Only the approved publication (cleaned slides, approved notes, PDF and its public metadata) persists until the teacher deletes it. Phone recordings now serve only as consented robustness tests. Earlier observations and questions above describe the original investigation.
