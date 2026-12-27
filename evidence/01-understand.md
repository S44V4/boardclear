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
