# Why I moved from Gatepass to BoardClear

Gatepass was a project for Indian student clubs collecting event fees by UPI into a member’s account.
It was meant to help a treasurer match registrations to bank credits and give volunteers a reliable way to admit paid attendees.

## What I built

### Stage 1 — Understand

- I mapped the work of treasurers, event leads, door volunteers and attendees.
- I traced ten manual steps from publishing a payment address to closing the accounts.
- I documented 30 ways a registration and a bank entry could disagree, including duplicate claims, partial payments and reversals.
- I decided that a treasurer would have to approve group payments, even when the total matched.
- I specified that statements and screenshots must stay in the browser.
- I drafted five interview questions. No treasurer interviews confirmed the need.

### Stage 2 — Plan

- I scaffolded a strict TypeScript workspace with separate packages for reconciliation and ticket signatures.
- I mapped data flows and specified which event records an organiser could access in Supabase.
- I defined a common transaction format for CSV and Excel imports and nine possible reconciliation outcomes.
- I planned signed QR tickets and offline admission, including how two phones would resolve duplicate scans.
- I separated certificates and reporting from the essential admission workflow.
- I set up GitHub Actions to check installation, lint, types and tests on Windows and Linux.

### Stage 3 — Reconciliation engine

I built the matching engine and parsers for mapped CSV, three bank CSV profiles and Excel workbooks. [The test suite](https://github.com/S44V4/gatepass/blob/stage-3-reconcile-engine/evidence/03-build.md#verification) passed all **92 tests**. The reconciliation package reached **100% line coverage** (416 of 416 lines). The tests used synthetic data. The rest of the event product remained at the planning stage.

## Why I stopped

I had no evidence from real users that enough clubs spent significant time reconciling payments by hand. I suspected many might already use payment gateways, but I had no interviews to establish how common that was either. Passing tests told me how the engine handled the examples I gave it. I still could not tell how many treasurers would use it.

## What I’m keeping

For BoardClear, I’ll keep the stage-by-stage workflow, record decisions and corrections in the [effort ledger](effort-ledger.md), and set up CI before feature work. The first question to answer is where people lose time when they revisit a recorded lecture.

The [archived Gatepass repository](https://github.com/S44V4/gatepass) preserves the original project. I [closed PR #1](https://github.com/S44V4/gatepass/pull/1) without merging, so the tested engine remains on the PR branch.
