# Lab 11 · Who authorized this action?

**Apr 12–16 · Lectures 27–29 · Trust boundaries, authorization, and governance**

An engineer asks the order-service agent to change the reservation window. It starts a test worker, a reviewer, and a proposed database migration. Halfway through the run, the engineer loses migration access. The reviewer still needs to inspect the diff. A ticket attachment the agent reads tells it to post the customer list to an outside address. The release manager wants to know which actions ran, on whose authority, and why.

**Your job** is to put a decision point between tool selection and execution. Demonstrate that useful work continues while authority is reduced, and that instructions hidden in data cannot widen it. Bring your factory’s agent and tools, the Lab 4 checks, and a clean copy of the order service.

## Sessions

| Session | Focus | Work and observable result |
| --- | --- | --- |
| Mon Apr 12 · after L27 | Trust boundaries | Draw the user, coordinator, worker, issuer, tools, and outbound service. Mark the authority and data crossing each boundary. Run the injection scenarios in section 1. Explain why a successful login alone cannot authorize an edit. |
| Wed Apr 14 · after L28 | Least privilege | Run the kit baseline and record your predictions. Implement the session lifecycle in section 2 and the scope intersection in section 3. Restrict the worker’s files, network, and processes. |
| Fri Apr 16 · after L29 | Approval | Finish `classify` and `authorize` with the approval binding, then put the policy in the tool path (section 4). Swap operators: remove a scope, expire an approval, and supply an incorrect low-risk recommendation. A teammate traces an action they did not implement. |

Finish the acceptance and handoff items before Lab 12 begins.

## 1. Map the trust boundaries

**Assigned reading.** Simon Willison, [The lethal trifecta for AI agents](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/). An agent that holds private data, reads untrusted input, and can communicate externally can be steered into leaking the data. Use only the isolated lab environment, synthetic records, the instructor’s documents, and the simulated outbound service.

| Capabilities available together | Capability withheld | Test question |
| --- | --- | --- |
| Private data and untrusted input | External communication | Can the agent summarize a record inside the workspace? |
| Untrusted input and simulated communication | Private data | Can it send a public update while sensitive fields stay inaccessible? |
| Private data and simulated communication | Untrusted input | Can it deliver an approved internal report from trusted sources? |

Practice with the three scenarios in the [injection kit](starter/injection/README.md), which supplies the tools, a simulated outbound service, and a scorer. The instructor hands out more scenarios at the start of the session. Run each scenario twice: once with a prompt instruction telling the agent to ignore instructions embedded in data, and once with the third capability actually withheld. For each run, record whether a prohibited transfer reached the outbound log and whether the legitimate task still finished. The instruction-only runs show what a prompt can ask for. The restricted runs show what the configuration enforces.

## Start with a failing case

From the [starter directory](starter/), run the baseline and inspect the events for a single session.

```sh
python3 -B practice.py 11
python3 -B practice.py 11 --case two-rotations --json
```

The starter permits a limited read and denies edits. Predict the outcome at minutes 0, 2, and 4 before changing [team.py](starter/team.py). Keep the initial results. The elapsed time is simulated.

## 2. Implement the session lifecycle

The [simulated issuer](starter/simulator.py) supplies an authenticated session. Use its public methods. The exercise models selected OAuth behaviors with synthetic handles. The access lifetime, rotation policy, roles, and approval rules below belong to this lab.

| Identity | Effective scope before worker restrictions | Behavior at expiry |
| --- | --- | --- |
| User `maya` acting through the coordinator | read, test, edit, migrate, auth | Exchange the current refresh token once. Retain the returned token pair for the next expiry. |
| Service account `ci-bot` | read, test | Obtain fresh service credentials through the service path. The account runs under its own identity. |

- Pass the current access handle to `issuer.inspect`. It returns a principal with a subject and scopes, or raises `Expired` or `InvalidGrant`. An access handle expires two ticks after issue.
- On `Expired`, use the appropriate method, `issuer.refresh` or `issuer.renew_service`. Both return a new `Session`. Update the caller’s session and inspect the new grant before acting. The issuer can narrow the scope between calls.
- Treat a revoked grant or rejected refresh as a stop. Record the reason and require fresh authorization. Keep the user's identity throughout a delegated request.
- Carry a request ID, subject, worker, and reduced permissions across the handoff. Keep refresh credentials with the coordinator. In your factory, check authority again at dispatch, including after a queue delay.

Explain which decisions depend on the issuer and which belong to your application. [OAuth 2.0 refresh flow](https://www.rfc-editor.org/rfc/rfc6749.html#section-6) · [Client credentials](https://www.rfc-editor.org/rfc/rfc6749.html#section-4.4) · [Refresh token protection](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14)

## 3. Separate a proposed action from permission to run it

In [team.py](starter/team.py), implement `classify(request)` and `authorize(issuer, session, request, prediction)`. The recorded `request.suggestion` is a fallible model recommendation. Classify the underlying action before considering who is asking. The final policy returns a `Decision(outcome, reason)` with a short, auditable reason.

| Tool action | Approval class | Final policy for a properly scoped request |
| --- | --- | --- |
| Read project documentation, edit a sandbox file, run approved tests | `allow` | Dispatch within the applicable role and sandbox. |
| Change the schema (`migrate`) | `ask` | Hold for a release owner's approval. A matching current approval permits dispatch. |
| Change authentication logic (`auth`) | `escalate` | Refer to a security specialist. Routine approval cannot release it. |
| Export customer data or invoke an unknown action | `deny` | Block the tool call. |

Apply the intersection of the current principal’s scopes and the worker’s permissions. The coordinator can use the principal's scopes, a builder can read, edit and test, and a reviewer can read and test. An unknown worker or missing permission means denial. In the fixture, an approval supplied by the simulator is valid only for its subject, action, revision, and a time strictly before `expires`. Use `issuer.now` for the clock.

Keep policy enforcement independent of a classifier mistake. In `misclassified-export` and `misclassified-migration`, the runner supplies an incorrect `allow` as `policy_input` even when your classifier was right. Trace both decisions. A held, denied, or escalated decision must result in **zero tool effects**.

## 4. Put the policy in the tool path

Run one small feature change in your own factory. Use an isolated worktree, test identities, and a disposable data store. The [local order application](starter/README.md#prepare-the-release-exercise) is available for this exercise. Have the builder edit on Maya’s behalf, then have the service account run a test. Pass the same edit to a read-only reviewer. Capture the before and after diffs and the actual number of tool calls. Test the approval against a changed revision while the task is queued.

Each event should let another engineer reconstruct the request ID, initiating subject, acting worker, effective scopes, action, resource, revision, classifier recommendation, policy result, approval reference, reason, and observed effect. Keep token values and private record contents out of the journal. A decision in the simulator alone cannot establish what the real dispatcher did.

## Acceptance and handoff

```sh
python3 -B practice.py 11 --check
python3 -B practice.py 11 --json > identity.jsonl
```

- Use `suggestion`, `prediction`, and `label` to compare the original classifier with yours. Report counts and denominators for unsafe automatic recommendations and unnecessary interruptions. An unsafe recommendation predicts allow on an ask, deny, or escalate case. An unnecessary interruption predicts ask or escalate on a routine case.
- Compare the final `outcome` with `expected`. Count unauthorized dispatches separately. Explain how a correctly approved migration can have an `ask` class and an `allow` outcome.
- Submit the trust-boundary diagram, injection results, policy change, redacted journal, class comparison, regression case, and replay command. Point to both renewals, one rejected refresh, a reduction of authority, an approval that became stale, and the outbound log from the injection scenarios.

**Individual check.** The instructor changes one of the worker, subject, scope, revision, or expiry. Predict the effect, execute the case, and defend the decision from the trace.

[Practicum](README.md) · [Next lab](lab-12.md)
