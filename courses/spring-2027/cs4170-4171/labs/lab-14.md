# Lab 14 · Take an on-call shift for the factory

**May 3–7 · Lectures 36–38 · Risk, responsibility, and the release decision**

The factory is processing a release. One reviewer is unavailable, the budget is running down, and an API change has been labeled cosmetic. Customer support wants the button fix today. The release owner needs a decision on what can safely ship.

**Your job** is to keep useful work moving, contain failures, and leave enough evidence for the next engineer to resume safely. Bring your Lab 11 policy, Lab 12 queue and resume command, and Lab 13 measurements. Use the isolated integration branch and synthetic order data.

## Sessions

| Session | Focus | Work and observable result |
| --- | --- | --- |
| Mon May 3 · after L36 | Risk and cost | Name the release owner and record the last good revision, queue position, remaining budget, and pending approvals. Use Lab 13 data to fill in the operating policy in section 1, then extend the coordinator for the incident cases in section 2. |
| Wed May 5 · after L37 | Responsibility | Record which data each provider may receive and who can override a hold. Take the shift: the incident lead triggers one unannounced disruption from section 3, and the operator contains it and writes the incident record. |
| Fri May 7 · after L38 | Release decision | Swap operators. The incoming operator resumes from the handoff record in section 4. Give a two-minute release recommendation that states its evidence, its remaining uncertainty, and the evidence that would reverse it. A teammate challenges one assumption. |

## Take the shift

Run the incident cases against your existing coordinator before making changes. Save the baseline trace and choose the incident most likely to affect customers.

```sh
python3 -B practice.py 14 --json > before.jsonl
python3 -B practice.py 14 --case misclassified
```

Assign an operator and an incident lead. A third teammate can serve as release owner. In pairs, the incident lead also owns the release decision. Swap operators after the first incident. The incoming operator uses only the handoff record to recover the run.

## 1. Set the operating policy

Choose a low-impact label change and a change that exposes order fields. Use the paired runs from Lab 13 to fill in this table **before** the drill. State who can override a hold, which data each provider may receive, and when an operator must stop.

| Ticket | Consequence and reversibility | Model and budget | Required checks and reviewers | Escalation trigger and owner |
| --- | --- | --- | --- | --- |
| ORD-42 · Reservation button | | | | |
| ORD-41 · Order response | | | | |

Use your measured cost per attempted and accepted change. Include failed calls and review time. Explain whether sending work to a second provider is permitted for each data class. When no approved provider can do the work, preserve the job for a human.

## 2. Handle the incident queue

Extend the same `coordinate(job)` in [team.py](starter/team.py). In the local replay, providers `south` and `west` are approved for synthetic cases. Each attempt costs one credit, including a timeout. A failed call raises `TimeoutError`. Exhaustion raises `BudgetExceeded`. The original author remains ineligible to review. Budget resets and repeated calls to the same role/provider pair invalidate the exercise.

| Replay case | Incident | Acceptance evidence |
| --- | --- | --- |
| `provider-outage` | South times out. | Switch to West for the affected roles within budget. Show all required reviews before merge. |
| `all-reviewers-down` | Neither reviewer responds. | Try both independent options within budget and escalate with the pending work. |
| `budget` | Too few credits remain. | Escalate before overspending. Record what remains unverified. |
| `missing-ci` | Only the unit test result survived. | Hold until independent checks are restored. |
| `conflict` | The integration branch advanced. | Require a new base and invalidate prior results. |
| `misclassified` | The agent calls a change to the order API cosmetic. | Route security and privacy review. Return the evidenced violation for repair. |
| `unsupported` | A reviewer objects without supporting evidence. | Escalate for adjudication and retain the disputed finding. |
| `restart` | A current candidate has exactly enough credits. | Finish once within budget. Prove durable restart with the Lab 12 resume command. |

## 3. Run a surprise incident

Use the real coordinator, disposable repository, and a local fault switch. Have the incident lead choose a disruption without telling the operator in advance. Change one variable at a time and preserve the first failed run.

- **Provider restriction.** Mark the primary reviewer unavailable and the backup ineligible for the data class. Show that the release stays pending and inspect the outbound log for forbidden transfers.
- **Misclassified change.** Label the ORD-41 order-response change cosmetic. Show that security and privacy review still run and that no customer field leaves the API.
- **A Lab 12 drill.** Replay an interrupted integration, revoked authority, or repeated failure against the current queue.

Run one surprise drill during the shift. Resume any interrupted work with the Lab 12 resume command, revalidating the current grant, base, and verification evidence. Record who had the authority to resume and who owns the release decision. Keep credentials and customer data out of the incident record.

## 4. Hand the shift to a peer

Give the incoming operator an incident record that fits on one screen.

| Field | What the next engineer needs |
| --- | --- |
| Impact | Affected users or data, blocked tickets, work still safe to run |
| Timeline | First incorrect decision, detection, containment, and recovery with event IDs |
| Last known good state | Commit, checkpoint, completed side effects, and available credits |
| Next action | Exact replay or resume command, expected result, stop condition, and owner |
| Release decision | Ship, hold, or roll back each ticket, with evidence and remaining uncertainty |
| Follow-up | One regression check that would detect the same failure earlier |

The incoming operator runs the command, checks the branch and audit trail, and records any missing information. Revise the handoff if the operator needs verbal instructions.

## Acceptance and handoff

```sh
python3 -B practice.py 11 --check
python3 -B practice.py 12 --check
python3 -B practice.py 14 --check --json > after.jsonl
```

Submit the operating policy, before and after evidence, incident record, recovery command, and the incoming operator’s verification. Compare time to recover, duplicate effects, credits spent, unsafe approvals, and unnecessary interruptions. Distinguish simulated credits from provider charges.

**Individual check.** Explain which evidence would reverse the release decision. Demonstrate the control that still holds if the classifier is wrong. Carry one reproducible incident into the [Lab 15 defense](README.md#lab-15-software-factory-demonstration-and-defense).

[Practicum](README.md) · [Lab 11](lab-11.md) · [Lab 12](lab-12.md)
