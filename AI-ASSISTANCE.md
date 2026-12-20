# AI assistance and validation

## Tools used

An AI assistant (Claude) was used to help draft and structure the written material, to help write the Python example and tests, and for a final consistency review of the repository. No external services, live systems, credentials or proprietary material were used. All data is synthetic.

Reliability concepts (SLIs, SLOs, error budgets, burn-rate alerting) follow standard public SRE practice, for example the Google SRE Book and Workbook.

## What I reviewed and validated myself

| Area | AI contribution | What I checked and decided |
|---|---|---|
| Task 1 assessment | Drafting and tightening wording | The risks, SLIs/SLOs and priorities are my own judgement. I recalculated the error budget: 99.9% over 30 days is 43.2 minutes; 99.5% is 216 minutes, which is 172.8 minutes over budget. |
| Task 2 analyser | First draft of code and tests | I ran the tests and the CLI. I hand-checked the sample results: 8 of 10 eligible requests succeed (80%); nearest-rank P95 of 10 samples is the 10th value (1600 ms); 6 of 10 event ages are within 300 s (60%); 970 of 1000 events processed (97%). |
| Task 2 testing | Test cases | Tests pass from the repository root, from `task-2/` and from another directory. A test fails if the committed sample output goes out of date. |
| Task 3 roadmap | Drafting and layout | The priorities, trade-offs, adoption approach and proposed targets are my own. The targets are proposals to be confirmed against a baseline, not commitments. |
| Final review | Checked README links, test portability and the brief's requirements | I fixed the issues found and re-ran the tests. |

## Known limits

The analyser works on a single snapshot with a very small sample. It does not calculate rolling-window SLO compliance or burn rate, and it does not reconcile events by ID. These limits are described in the Task 2 README.
