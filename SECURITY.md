# BoardClear security policy

Treat user videos, frames, audio and transcripts as sensitive personal data. A recording can identify teachers and students by face or voice. Apply these checks to every change, including error handling and background jobs.

## Data handling

- Flag any logging of lecture content, transcripts, audio, frame data, user video paths, filenames or model payloads. Check traces, crash dumps, FFmpeg diagnostics, analytics and CI artifacts.
- Flag any cache, job directory, partial upload, backup or private draft retained beyond 24 hours from job reservation. Access and retries must never extend expiry. Require cleanup after cancellation, failure and restart.
- Flag external transfers of user content except for the [documented, consented OpenAI transcription and notes calls](evidence/02-plan.md#data-and-retention). Only audio chunks may go to transcription and only the minimum authorized text may go to notes. Never send video or frames to a model. Enforce the provider retention gate and never use user data for training.

The only persistent exception is the teacher-approved publication. Serve its cleaned slides, approved notes, metadata and matching PDF until the teacher deletes it. Reject leaked originals, unapproved changes, private paths and direct object links that bypass the active publication check. Flag a deletion that leaves any version accessible.

## Uploads and worker execution

- Flag missing type, size or duration enforcement. Check actual media streams against supported containers and codecs. Reject files above 500 MB or longer than 15 minutes. Count received bytes across parts and verify duration with a bounded probe.
- Flag user-controlled filesystem paths, traversal outside a private job directory, symlink escapes and arbitrary output destinations. Use generated identifiers and a fixed asset allowlist.
- Flag shell commands assembled from user input. Pass an argument array to FFmpeg and ffprobe without a shell. Limit protocols, file access, codecs, resource use and runtime.
- Flag missing rate limits on job creation, unlimited upload concurrency and unbounded queues.

## Secrets and job access

- Flag secrets in code, logs, CI output or client bundles. OpenAI keys belong only in worker-side secret configuration. Never put credentials or bearer capabilities in URLs.
- Flag CORS or authorization changes that permit cross-user access. Require an explicit origin allowlist and authorize each private status, preview, range read, download, corner update and delete against that job. Test both unauthorized requests and a valid credential for a different job. Anonymous reads must be confined to active approved packs and demo assets.

## Reporting a vulnerability

Contact the repository owner [S44V4 on GitHub](https://github.com/S44V4) privately. Use GitHub's private vulnerability reporting option on this repository if available. Otherwise request a private contact channel from the owner without posting details publicly. Include the affected version, impact and minimal steps using synthetic inputs. Do not attach real recordings, transcripts, credentials or user data.
