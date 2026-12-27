# BoardClear evidence

Start with [00-pivot.md](00-pivot.md) for the decision to shelve Gatepass. The [effort ledger](effort-ledger.md) preserves its history and starts a separate table for BoardClear. Add one row per task, including what changed and what needed correction.

Each stage gets its own file as work progresses. The numbered files below are planned.

| File | What to record |
| --- | --- |
| `01-understand.md` | Who revisits lecture recordings, what takes time and what real users say. |
| `02-plan.md` | Scope, trade-offs, milestones and criteria for success. |
| `03-build.md` | Implementation decisions, commits and changes to the plan. |
| `04-test.md` | Test inputs, expected outcomes, observed results and retests. |
| `05-review.md` | Pull requests, feedback, decisions and fixes. |
| `06-document.md` | Usage instructions and how they were checked. |
| `07-ship.md` | Release links, deployment checks and known limitations. |
| `08-automate.md` | Automated checks, schedules and run results. |

Keep shareable screenshots in `screenshots/` and link them from the relevant stage. Never commit large videos. Use scripts to generate or download test videos locally and keep raw data, caches and generated outputs outside Git.
