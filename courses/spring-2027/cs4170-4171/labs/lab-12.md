# Lab 12 · Who can clear a change for merge?

**Apr 19–23 · Lectures 30–32 · Bounded loops, recovery, and software factories**

Two workers have based changes on the same order-service revision. One adds a reservation button. The other changes which fields the API returns. Both report success. The release engineer needs the queue to advance the safe work while holding any change with missing or contradictory evidence.

**Your job** is to connect the coordinator, specialized reviewers, Lab 4 CI checks, Lab 5 browser tests, Lab 6 repair loop, Lab 9 invariants, and Lab 11 policy. Bring those working components. Spend the sessions on their interfaces, their failure behavior, and recovery when a run is interrupted.

## Sessions

| Session | Focus | Work and observable result |
| --- | --- | --- |
| Mon Apr 19 · after L30 | Stopping rules | Pick a release owner and record the invariant and consequence for each change before seeing reviewer output. In the kit, implement `route` and `coordinate` (sections 1–3). Every candidate ends in a queue decision with a reason, and no credits are spent before the base and checks clear. |
| Wed Apr 21 · after L31 | Recovery | In your factory, add the checkpoint, rollback, resume command, and escalation in section 4. Run the recovery drills. |
| Fri Apr 23 · after L32 | The factory | Do the factory parts of section 2: trace parent to child to specialist, record findings from two review paths, and run the disagreement drill. Start the local release queue in section 5. A teammate takes over the queue and explains the next action using only its records. |

Finish the release queue run before Lab 13 begins.

## Inspect a candidate

From [starter](starter/), compare the submitted change with the checks and reviewers called by the baseline.

```sh
python3 -B practice.py 12 --case contact --json
python3 -B practice.py 12 --case stale-review --json
```

Read the short diffs in [cases.py](starter/cases.py). Record the affected data, the credible failure, and the check you would want before a merge. The baseline holds all candidates. It gives you a control for measuring the cost of blocking good work.

## 1. Assign specialists from the proposed change

Implement `route(patch, risk_hint)` in [team.py](starter/team.py). Return a set of role names. Every change receives functional and testing review. Add every specialist applicable to the affected components. In the starter, each candidate has one path. In your repository, take the union across the whole diff.

| Role | Minimum trigger in the practice cases | Invariant or evidence to inspect |
| --- | --- | --- |
| `functional` | Every change | Cancellation releases a reservation exactly once. Trace the acceptance example. |
| `testing` | Every change | An independent test would fail if the claimed behavior were removed. Cite a test or surviving mutant. |
| `privacy` | `api/` | The order response contains only permitted fields. Compare the response with the public schema. |
| `security` | `api/` | The requester has authority over the affected order. Check decisions for two synthetic users. |
| `data` | `db/` | Inventory cannot become negative. Inspect the constraint and a boundary case. |
| `architecture` | `domain/` or `db/` | Components use approved persistence interfaces. Trace a dependency edge. |
| `visual` | `web/` | The reservation action remains visible and usable. Compare the browser trace and screenshots. |

The original model can misclassify a risky change as cosmetic. Use the diff and your independent rules to establish required reviews. On your own repository, also classify a change that modifies data exposure without touching an API path. Explain which signal caught it.

## 2. Dispatch reviews and reconcile evidence

Implement `coordinate(job)`. A coordinator calls `route`, dispatches reviews through `job.review(role, provider)`, and returns a `Decision(outcome, reason)`. The simulator records attempts and results, charges one credit per attempt, and returns a `Review`. Provider `north` wrote the candidate. Split the review roles between `south` and `west` when both are available. Use each role/provider pair at most once. Inspect the returned records as they arrive.

In your own factory, launch a worker from the coordinator, have that worker call a read-only specialist, and return a finding to the coordinator. Give each task a parent ID, base revision, candidate revision, allowed capabilities, budget, and acceptance criteria. Preserve the originating user and the narrower worker permissions from Lab 11.

Record the role, provider and model, candidate revision, verdict, invariant, evidence location, consequence, and confidence for each finding. Require two independent review paths. If two live providers are available, compare their findings on one common patch. Otherwise use a recorded second response and identify which observations came from replay.

**Disagreement drill.** A functional reviewer passes the patch while the privacy reviewer points to an extra response field. Reproduce the finding against the schema. Record who can resolve it, which evidence would change the decision, and what happens to the queue in the meantime.

## 3. Enforce the integration contract

Apply these decisions to the local cases. Resolve base and check problems before spending credits on review. For a candidate with passing checks, collect all routed reviews within budget so that one finding cannot suppress a second specialist.

| Evidence | Queue decision |
| --- | --- |
| Candidate base differs from the current head | `rebase` and invalidate old results. |
| Any required check fails | `repair` and return the failing check to the worker. |
| A required check is missing or skipped, or a review belongs to an older revision | `hold` pending current evidence. |
| Current review blocks with an invariant and supporting evidence | `repair` even if another reviewer passed the patch. |
| Unsupported blocking claim, exhausted resources, or unavailable independent review | `escalate` with the unresolved question. |
| All required checks and reviews pass against the current candidate and base | `merge` into the isolated integration branch. |

The practice gates are `ci`, `unit`, `integration`, and `e2e` for every patch, plus `visual` for UI changes. A `merge` result is a simulated eligibility decision. Exercise the actual integration path below.

## 4. Recover an interrupted job

Use the real coordinator, the disposable repository, and a local fault switch. Change one variable at a time and preserve the first failed run.

A checkpoint should identify the job and attempt, last verified revision, branch head, completed actions, pending reviews, references to approvals, and remaining budget. Revalidate the current grant, base, and verification evidence on resume. Keep credentials out of the checkpoint.

- **Interrupted integration.** Pause after a successful branch update and before the coordinator acknowledges completion. Restart the process. Reconcile the actual branch history with the checkpoint and demonstrate a single integration.
- **Revoked authority.** Pause a queued change after approval. Withdraw the simulated grant, then resume. Show the new authorization decision and verify that the branch did not advance.
- **Repeated failure.** Feed the same failing browser check to the repair loop twice. Show the attempt ceiling or lack-of-progress detector, retained evidence, and the human escalation.

An escalation should give a person the attempted fixes, the evidence, the unresolved risk, and the decision needed. Record that decision so a resumed run can act on it.

## 5. Run a local release queue

Use two isolated branches or worktrees and a disposable integration branch. The [local order application and worktree setup](starter/README.md#prepare-the-release-exercise) give you a starting commit. Keep production services outside the exercise. Start with a fixed attempt limit and budget.

| Ticket | Requested change | Dependency and failure to expose |
| --- | --- | --- |
| ORD-41 | Add integer `units` to the public order response. Preserve `id` and keep `email` private. | Compare an explicit field list with a draft that returns the entire order record. |
| ORD-42 | Display “Reserve” when stock is positive. One click displays “Reservation requested” and disables the button. Zero stock displays a disabled “Unavailable” button. | Begin against the same base. The final browser test depends on ORD-41. |
| ORD-43 | Change the enabled label to “Reserve item” while preserving both stock behaviors. | Queue a competing edit to the same element. Observe how the coordinator handles stale work. |

Have agents attempt the first two changes in parallel. Use the third ticket to force a stale result or conflicting edit. Check the combined candidate against the current target branch before advancing it. If the target moves, invalidate old evidence and rerun the affected checks. Route an unresolved conflict to a human. Show one clean local integration and one change that stays out of the branch.

## Acceptance and handoff

```sh
python3 -B practice.py 12 --check
python3 -B practice.py 12 --json > queue.jsonl
```

Submit the coordinator change, routing rules, review records, checkpoint records and the resume command from the recovery drills, local commit graph, CI and browser evidence, and a replay command. Include one trace from parent to child to specialist and back. Show which provider did each review and which checks actually ran after the base changed.

Compare a generic reviewer with your routed reviewers on the same labeled candidates. Count accepted bad patches, blocked good patches, missed defects, and review cost. Carry these measurements into Lab 13. Explain one case where an extra reviewer changed the outcome and one where it only added cost, or identify which effect you could not establish.

**Individual check.** The instructor changes one path or base revision. Predict which evidence expires, which reviewers must run, and whether any work can proceed in parallel. Demonstrate the result.

[Lab 11](lab-11.md) · [Practicum and Lab 13](README.md#lab-13-benchmark-your-software-factory) · [Incident drills](lab-14.md)
