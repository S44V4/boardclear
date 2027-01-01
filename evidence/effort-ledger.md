# Effort ledger

## Previous project (Gatepass)

| # | Stage | Task | Model | Effort | Why this model/effort | Outcome | What I corrected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Understand | Map the club payment workflow, reconciliation exceptions and privacy limits. | | | | Recorded four user roles, ten workflow steps, 30 edge cases and five interview questions. Created the evidence index. | |
| 2 | Plan | Specify Gatepass, sequence PRs and scaffold workspace checks. | | | | Documented nine statuses and 30 case mappings, storage boundaries, tiers and tests. Added agent guides, pnpm workspaces and CI. | |
| 3 | Repository setup | Publish Gatepass on GitHub, verify CI and prepare the reconciliation branch. | | | | Published [main](https://github.com/S44V4/gatepass) and verified [CI on Ubuntu and Windows](https://github.com/S44V4/gatepass/actions/runs/51948125968). Created `stage-3-reconcile-engine`. | Replaced the placeholder commit author with the GitHub noreply identity and excluded an unrelated local file. |
| 4 | Build | Implement the reconciliation engine, parsers and seeded synthetic fixtures. | | | | [92 tests passed with 100% reconciliation line coverage](https://github.com/S44V4/gatepass/blob/stage-3-reconcile-engine/evidence/03-build.md#verification). | Corrected the SBI narration expectation and held nine-digit prefix candidates for review. |

## BoardClear

| # | Stage | Task | Model | Effort | Why this model/effort | Outcome | What I corrected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Pivot and setup | Close Gatepass and set up BoardClear. | | | | Closed PR #1 without merging, archived Gatepass and preserved its evidence in the new repository. | |
| 2 | Understand | Measure board occlusion and investigate spoken context. | | | | [Three licensed clips, 900 observations, eight tests and six reproducible figures](01-understand.md#measured-problem). | Excluded slide cuts, separated panning footage from fixed views and corrected JSON export. |
| 3 | Plan | Plan the board pipeline, delivery tiers and quality gates. Set up the workspaces and CI. | | | | [Stage 2](02-plan.md) with local checks passing for two pytest placeholders and one Vitest placeholder. | Isolated the product environment, restored the Stage 1 research environment and adjusted mypy discovery for empty folders. |
| 4 | Review | Verify Codex reviews, document safeguards and owner decisions, and merge the stacked PRs. | | | | [Both code reviews](05-review.md) reported no findings. Merged [#1](https://github.com/S44V4/boardclear/commit/96262c647e35d1fd22aab55e373cefa8c43e0d21) then [#2](https://github.com/S44V4/boardclear/commit/364d5c078a5af9a913b5c5c8728965ea1ed0d46b). [Merge CI](https://github.com/S44V4/boardclear/actions/runs/53177629024) passed on both platforms. | Checked bot receipts after the interrupted poll. Recorded separate security reviews as unconfirmed and documented the Docker Space account requirement. |
| 5 | Plan | Record the institution-first workflow and compare four worker hosts. | | | | [Owner decisions](02-plan.md#owner-decisions) select Modal and define a teacher-approved public pack. | Separated the 24-hour job lifecycle from durable published packs. Kept the 720p timing target unverified until deployment. |
| 6 | Build | Build the seeded generator, decoder, quality metrics and benchmark CLI. | | | | [Part 1](03-build.md) records three repeatable controls and known-answer checks. | Corrected a duplicate-event expectation and separated exact source timing from requested output cadence. |
