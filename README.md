# Operations Handoff Redesign

**Practice simulation | Portfolio case study**

An independent process-improvement exercise using fictional requests. It was not an audit, deployment, or workflow change for Metro Transit or any employer. This repository includes the case study, Python validator, synthetic requests, and 12 unit tests.

## Workflow decision

Replace an assumed free-text inbox and ad hoc forwarding with structured intake, a validation check, human triage and assignment, owner acknowledgement, human approval, and a closeout record. Passing validation means a request can be reviewed. It does not authorize work or send a notification.

| Condition | Proposed next step |
| --- | --- |
| Valid planned request | Send to human triage for assignment. |
| Planned request with an issue | Return it for a specific correction. |
| Urgent request, even with an issue | Flag it for immediate human escalation. |

## Validator change

The Python checker validates request ID, route, impact, needed-by date, owner, and summary. It flags missing fields, duplicate IDs, invalid dates, dates before the review date, and unrecognized impact values. A request marked `Urgent` still receives an escalation flag when it has a problem. The workflow proposes routing; the checker only produces flags.

The added past-due rule used November 20, 2026 as a fixed review date for repeatable tests. Four added tests covered same-day dates, past-due rejection, past-due urgent escalation, and the known lowercase-impact limitation. The combined transit and handoff test suite recorded 17 passing tests.

## Recorded simulation result

Of 15 synthetic requests, 9 were ready for human review and 6 needed correction. Request S12 was overdue and marked urgent: it was not ready for review, but it still raised an escalation flag. These numbers describe a synthetic test, not a change in live defect rates or processing time.

## Limits and next step

The checker has no live route or owner lookup, uses a fixed review date, treats `Urgent` as case-sensitive, and does not route requests or notify anyone. A proposed shadow pilot would measure the correction rate, median time to owner acknowledgement, and reassignment counts before any rollout. No pilot or savings are claimed.

## Run locally

Run `python3 handoff_checker.py` to check the sample requests and write `outputs/handoff_results.json`. Run `python3 -m unittest -v` for the 12 handoff tests. Python 3 standard library only.
