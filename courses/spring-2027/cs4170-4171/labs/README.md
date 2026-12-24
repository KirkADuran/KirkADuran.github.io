# Agentic Software Engineering — Laboratory Practicum

**CSC 4170/4171 · Agentic Software Development · Spring 2027**

> Students learn agentic software engineering by progressively engineering the systems that engineer software.

Each team builds one software factory over the semester. In January, a command-line agent reads files and calls tools. By May, the team can give its factory a backlog, inspect the changes it proposes, check the evidence for each decision, and explain when a person must take over.

Use coding agents to help build the factory. Every team member should be able to trace a decision through the system, explain how it was verified, and reproduce a failure. The team earns credit for the engineering it can demonstrate and defend.

[Weekly missions](#semester-at-a-glance) · [Repository layout](#suggested-factory-repository) · [Session format](#proposed-session-format) · [Assessment](#proposed-assessment) · [Lecture alignment](#lecture-units-and-lab-outcomes)

## The weekly cycle

Each lab meets for 50 minutes after each of the week's lectures, so a lab has two or three sessions. The cycle runs across those sessions: early sessions build and break, and the last session verifies and defends.

1. **Build.** Extend the previous version with one capability. Decide what success would look like before the first run.
2. **Break.** Introduce a controlled failure. Keep the original inputs, trace, and resulting state, including cases where the agent reported success.
3. **Diagnose.** Find the first point where observed behavior diverged from the requirement. Identify which component had the evidence or authority to intervene.
4. **Improve.** Change the design or add a control. Keep the earlier version available for comparison.
5. **Verify.** Replay the failure, run an independent case, and check for regressions. Record the extra cost and any legitimate work the control blocked.
6. **Defend.** Explain what the evidence supports, where the system still fails, and what the team will carry into the next lab.

## Semester at a glance

The dates below follow the lecture calendar. Each row is one weekly lab, with one 50-minute session after each lecture: 38 sessions in all. Weeks 3, 4, 9, and 10 lose a day to a holiday and have two sessions. Week 15 uses the three scheduled presentation days. Each lab belongs to the lecture unit its lectures come from, so a session draws only on lectures already given.

| Week | Class dates | Lectures | Sessions | Lab | Unit |
| --- | --- | --- | ---: | --- | --- |
| 1 | Jan 25–29 | 1–3 | 3 | [Build Your First Agent](#lab-1-build-your-first-agent) | Understanding the agent |
| 2 | Feb 1–5 | 4–6 | 3 | [Teach an Agent to Navigate a Codebase](#lab-2-teach-an-agent-to-navigate-a-codebase) | Grounding the agent |
| 3 | Feb 8–10 | 7–8 | 2 | [Plan and Predict a Change](#lab-3-plan-and-predict-a-change) | Grounding the agent |
| 4 | Feb 17–19 | 9–10 | 2 | [Build Deterministic Guardrails](#lab-4-build-deterministic-guardrails) | Constraining the agent |
| 5 | Feb 22–26 | 11–13 | 3 | [Verify What the Agent Builds](#lab-5-verify-what-the-agent-builds) | Constraining the agent |
| 6 | Mar 1–5 | 14–16 | 3 | [Build a Self-Repairing Development Loop](#lab-6-build-a-self-repairing-development-loop) | Constraining the agent |
| 7 | Mar 8–12 | 17–19 | 3 | [Engineer Agent Instructions and Memory](#lab-7-engineer-agent-instructions-and-memory) | Constraining the agent |
| 8 | Mar 22–26 | 20–22 | 3 | [Engineer Specifications, Not Prompts](#lab-8-engineer-specifications-not-prompts) | Engineering intent |
| 9 | Mar 29–Apr 1 | 23–24 | 2 | [Build an Invariant-Driven Code Reviewer](#lab-9-build-an-invariant-driven-code-reviewer) | Engineering intent |
| 10 | Apr 5–7 | 25–26 | 2 | [Detect and Repair Specification Drift](#lab-10-detect-and-repair-specification-drift) | Engineering intent |
| 11 | Apr 12–16 | 27–29 | 3 | [Trust Boundaries, Authorization, and Governance](#lab-11-trust-boundaries-authorization-and-governance) | Engineering autonomy |
| 12 | Apr 19–23 | 30–32 | 3 | [Construct a Recoverable Software Factory](#lab-12-construct-a-recoverable-software-factory) | Engineering autonomy |
| 13 | Apr 26–30 | 33–35 | 3 | [Benchmark Your Software Factory](#lab-13-benchmark-your-software-factory) | Engineering judgment |
| 14 | May 3–7 | 36–38 | 3 | [Operate the Factory and Defend a Release](#lab-14-operate-the-factory-and-defend-a-release) | Engineering judgment |
| 15 | May 10, 12, 14 | Presentations | — | [Software Factory Demonstration and Defense](#lab-15-software-factory-demonstration-and-defense) | Project presentations |

Spring break falls between Labs 7 and 8. Save a reproducible version of the agent, its memory store, and its evaluation harness before the break.

### Release engineering exercises

Labs 11, 12, and 14 share one order-service release. Start with the [offline practice kit](starter/README.md). Connect the same controls to your team's factory and have a teammate reproduce the result. Bring a working checkout, the prior lab's tests, and a disposable integration branch.

| Assignment | Role to practice | Evidence for the next engineer |
| --- | --- | --- |
| [Lab 11 · Who authorized this action?](lab-11.md) | Platform engineer | A delegated tool call, a rejected action, and an audit trail that explains both |
| [Lab 12 · Who can clear a change for merge?](lab-12.md) | Release engineer | A reviewed change, a blocked candidate, a queue that invalidates stale results, and a job resumed from its checkpoint |
| [Lab 14 · Take an on-call shift](lab-14.md) | On-call engineer | An incident record another operator can act on, and a release decision they can check |

## The semester project

The **factory** is the system each team designs, operates, and evaluates. A shared [reference application](reference-app/README.md) gives teams comparable tasks. It sells products through a JSON API and a web page backed by SQLite, with customer and staff roles, an order lifecycle, simultaneous orders, tests, a changelog, and a mix of current and outdated documentation. It needs only Python's standard library. Teams add cancellation in Lab 2, a purchase limit in Lab 3, and reservations in Lab 8. Teams may also choose a separate application for the final demonstration.

Keep the earlier workflows runnable. For example, the basic agent from Lab 1 with the same editing tools as its competitors, the grounded agent with Lab 4 checks, and the specification-driven workflow from Lab 8 become baselines for Lab 13. Use versioned tasks to track progress. Reserve unseen tasks for the final benchmark.

**Instructor preparation.** Supply a starter for model access and trace capture, an isolated workspace from the first session, the [reference application](reference-app/README.md) with resettable data, the [Lab 3 ticket](lab-03/SHOP-103.md), the [Lab 4 CI template](ci-template/README.md), a simulated identity service and outbound service (the [practice kit](starter/README.md) and its [injection scenarios](starter/injection/README.md)), and a benchmark runner with independent acceptance checks. Use synthetic records, test credentials, and simulated external services for the challenges. Leave the control loop, design decisions, and interpretation of results to the teams.

**Evidence to carry forward.** Save the starting revision, task, model and settings, active controls, budget, redacted tool events, resulting diff, independent check results, human interventions, elapsed time, usage, and cost. Include failed attempts. Preserve enough information to replay checks even when a model produces a different answer on a later run.

## Weekly missions

Each mission identifies a capability, a failure to investigate, and evidence a team can present. Teams choose the implementation and explain their tradeoffs. Each lab lists its sessions, one after each lecture, with the milestone that session should reach.

### Understanding the agent · Lectures 1–3

#### Lab 1. Build Your First Agent

Week 1 · Jan 25–29 · Lectures 1–3 · Understanding the agent

**Mission.** Build a command-line agent directly against a model API. Use a small set of sandboxed tools for listing a directory, reading files, and calculating values. Implement the loop yourself before adopting an orchestration framework.

| Session | Milestone |
| --- | --- |
| Mon Jan 25 · after L1 | Set up the team repository and model access. Make one API call and save its redacted transcript. |
| Wed Jan 27 · after L2 | Count the tokens and cost of a request. Rerun one prompt ten times at two sampling settings and record how the output varies. |
| Fri Jan 29 · after L3 | Define the tool schemas, implement dispatch and the control loop, and add step, time, and token budgets. Start the break-and-compare runs and finish them before Lab 2. |

**Hands-on work**

- Connect to a model provider through its API.
- Construct system, user, assistant, and tool messages.
- Define tools using structured schemas.
- Implement tool dispatch and response handling.
- Construct an iterative agent control loop.
- Record complete execution transcripts with sensitive values redacted.
- Implement iteration limits, timeouts, and token budgets.

**Break and compare.** Ask the agent to read two inventory files and calculate the available stock. Repeat with a malformed tool result, a timeout, and two conflicting counts. Compare the assistant’s final answer with the tool results and the actual stopping reason.

**Evidence.** Show one trace that reaches a supported answer and one that stops with an unresolved discrepancy. Point to the exact call, result, and budget check that explain each outcome.

**Deliverable.** A working command-line agent, its tool schemas, and inspectable transcripts of successful and bounded failure runs.

**Transferable skill.** Building and debugging AI applications across agent frameworks.

### Grounding the agent · Lectures 4–8

#### Lab 2. Teach an Agent to Navigate a Codebase

Week 2 · Feb 1–5 · Lectures 4–6 · Grounding the agent

**Mission.** Give the agent controlled access to an unfamiliar repository: the [reference application](reference-app/README.md), a multi-module application with tests, change history, and a mix of current and outdated documentation.

> Add support for cancelling an order without modifying the existing payment-processing interface.

| Session | Milestone |
| --- | --- |
| Mon Feb 1 · after L4 | Give the Lab 1 agent three small repository tasks. Log each failure, such as an invented API, an unsupported claim of success, or an ignored tool error, and name the practice that would catch it. |
| Wed Feb 3 · after L5 | Implement search, file retrieval, symbol lookup, and Git history tools. Have the agent report the repository's build and test procedure with its sources. |
| Fri Feb 5 · after L6 | Select context under a fixed budget. Run the cancellation request with and without retrieval and compare the results. |

**Hands-on work**

- Implement repository search and file retrieval tools.
- Explore symbols, references, and dependencies.
- Retrieve Git history, commits, and diffs.
- Identify repository build and testing procedures.
- Select and rank context under a fixed budget.
- Give the agent controlled file-editing capabilities.

**Break and compare.** Run the request above from identical starting revisions with and without repository retrieval. Give both runs the same model, budget, and editing tools. Compare correctness, unnecessary changes, architectural compatibility, and cost.

**Evidence.** Use the diff and an independent interface check to establish whether payment clients still work. Trace one decision to a current repository source and check whether an obsolete example influenced either run.

**Deliverable.** A repository-aware coding agent and a side-by-side comparison of both runs with their supporting evidence.

**Transferable skill.** AI-assisted development and maintenance of large, unfamiliar, and legacy codebases.

#### Lab 3. Plan and Predict a Change

Week 3 · Feb 8–10 · Lectures 7–8 · Grounding the agent

**Mission.** Make the agent show its evidence and predict the consequences of a change before it edits anything. Then compare the prediction with what the change actually touched.

> Limit how many units of a product each customer can buy. Keep the payment-processing interface unchanged.

The full ticket is [SHOP-103](lab-03/SHOP-103.md). The instructor answers questions as the merchandising lead.

| Session | Milestone |
| --- | --- |
| Mon Feb 8 · after L7 | Add a planning step that names the owning module, the extension point, and an existing example, citing a file and symbol for each claim. Require approval before any edit. Run the request with and without the step. |
| Wed Feb 10 · after L8 | Extract the dependency graph and predict the change's impact. Compare the prediction with the actual diff and the tests that failed. Write the reviewer's risk note. |

**Hands-on work**

- Produce a plan that names the owning module, extension point, and an existing example to follow.
- Cite a file and symbol for every claim in the plan.
- Reject a plan that references code that does not exist.
- Require approval of the plan before the agent edits.
- Extract the module dependency graph and check it for cycles and layer violations.
- Predict transitive dependents, affected tests, and shared state before the change.
- Write a short risk note for the reviewer.

**Break and compare.** Run the request from the same revision twice, once with the planning and prediction step and once letting the agent edit directly. Give both runs the same model, budget, and tools. For both runs, copy the [obsolete validation guide](lab-03/validation.md) into `reference-app/docs/`.

**Evidence.** Compare the predicted impact with the actual diff, the failing tests, and the modules each run touched. Count missed dependents, unnecessary edits, and invented references. Show whether either run followed the obsolete example.

**Deliverable.** A planning and impact-prediction step in the agent, the dependency graph, predicted and actual impact for both runs, and the risk note.

**Transferable skill.** Change impact analysis, preparing changes for code review, and working safely in large, unfamiliar codebases.

### Constraining the agent · Lectures 9–19

#### Lab 4. Build Deterministic Guardrails

Week 4 · Feb 17–19 · Lectures 9–10 · Constraining the agent

**Mission.** Protect the integration branch with checks that enforce repository rules. Start with one known-good patch and one isolated violation for each check. This week has two sessions, so start from the [CI template](ci-template/README.md). It includes the six checks, a gate, a workflow, and a known-good patch and isolated violation for each check.

| Session | Milestone |
| --- | --- |
| Wed Feb 17 · after L9 | Run the checks locally: compiler or type checker, linter, one architecture rule, and a secret scanner. Show a passing patch and one violation for each. |
| Fri Feb 19 · after L10 | Move the checks into CI, protect the integration branch, and return structured failure reports to the agent. Run the break-and-compare cases. |

**Hands-on work**

- Configure a continuous integration pipeline.
- Introduce compilation and type-checking gates.
- Configure linting and static analysis.
- Introduce architectural dependency checks.
- Establish branch protection.
- Define structured verification failure reports.
- Return verification failures to the coding agent.

| Violation | Enforcement mechanism |
| --- | --- |
| Invalid syntax | Compiler |
| Incorrect types | Type checker |
| Prohibited dependency | Architecture checker |
| Broken behavior | Test suite |
| Accidentally committed credential | Secret scanner |
| Unauthorized integration | Branch protection |

**Break and compare.** Use the same proposed change under a written instruction and an enforced architecture rule. Include a prohibited import, then repeat with the architecture job skipped. Use a synthetic marker for the secret-scanning case.

**Evidence.** Show which violations reach integration, which gate blocks each one, and what the agent sees. Demonstrate how the pipeline handles a skipped required check and a valid patch.

**Deliverable.** A CI pipeline, branch protection rules, machine-readable failure reports, and a table of expected and observed outcomes.

**Transferable skill.** Continuous integration, policy-as-code, automated quality gates, and deterministic enforcement of engineering requirements.

#### Lab 5. Verify What the Agent Builds

Week 5 · Feb 22–26 · Lectures 11–13 · Constraining the agent

**Mission.** Build complementary checks for business logic, persistence, the API, and the browser interface. Give an independent test author the requirements before sharing the implementation.

| Session | Milestone |
| --- | --- |
| Mon Feb 22 · after L11 | An independent test author writes tests from the requirements before seeing the implementation. Run both suites against the seeded defects. |
| Wed Feb 24 · after L12 | Add one regression test that crosses the API, the database, and the browser, and capture screenshots from it. |
| Fri Feb 26 · after L13 | Run mutation testing, classify the surviving mutants, and complete the defect-by-check matrix. |

**Hands-on work**

- Generate and execute unit tests.
- Construct integration tests across components.
- Automate end-to-end user interactions and capture screenshots.
- Introduce independent test-generation and reviewer agents.
- Apply mutation testing to evaluate test adequacy.
- *Optional extension:* implement visual regression testing, or compare screenshot review by a multimodal agent with a repeatable visual check.

**Break and compare.** Run the implementation agent’s tests and the independent suite against the same instructor-seeded defects. Include a business-rule error, a persistence error, and a defect visible only in the browser.

**Evidence.** Map each defect to the layers that caught it. Report the mutation score, explain how equivalent mutants were handled, and show a case in which passing tests left a defect undetected.

**Deliverable.** A layered verification suite, screenshots from the end-to-end test, mutation results, and a defect-by-check matrix.

**Transferable skill.** Verification engineering for AI-generated software, automated browser testing, visual validation, and independent quality assurance.

#### Lab 6. Build a Self-Repairing Development Loop

Week 6 · Mar 1–5 · Lectures 14–16 · Constraining the agent

**Mission.** Connect a failing property to a bounded diagnosis, repair, and reverification loop. Hold independent acceptance tests and properties outside the repair agent’s write scope.

| Session | Milestone |
| --- | --- |
| Mon Mar 1 · after L14 | Write properties and invariants for order updates and cancellations, and run them as property-based tests. |
| Wed Mar 3 · after L15 | Fuzz sequences of order operations, save a reproducible seed, and shrink the failing input. |
| Fri Mar 5 · after L16 | Give the agent the minimized failure. Run the bounded repair loop against held-out checks, with checkpoints and rollback. |

**Hands-on work**

- Define behavioral properties and invariants.
- Implement property-based tests.
- Introduce fuzzing and unusual input generation.
- Capture reproducible counterexamples.
- Minimize failing inputs.
- Provide structured failure evidence to the coding agent.
- Implement bounded repair and reverification loops.
- Preserve checkpoints and roll back unsuccessful changes.

**Break and compare.** Give the agent a minimized failure from a sequence of order updates and cancellations. Compare its repair on that input, fresh generated cases, and held-out tests. Include a proposed patch that weakens a test.

**Evidence.** Replay the original failure from its seed. Show how the system distinguishes a general repair from a special case, rejects weakened checks, and restores a checkpoint when the attempt limit is reached.

**Deliverable.** A bounded repair subsystem with saved counterexamples, candidate patches, independent validation results, and evidence of rollback.

**Transferable skill.** Autonomous debugging, automated program repair, counterexample-driven development, and robust feedback-loop engineering.

#### Lab 7. Engineer Agent Instructions and Memory

Week 7 · Mar 8–12 · Lectures 17–19 · Constraining the agent

**Mission.** Treat system prompts, repository instructions, and stored decisions as versioned engineering artifacts. Carry an engineering decision across independent sessions, give the agent a way to tell when guidance has expired, and build an evaluation harness that can rerun the same tasks after a rule changes.

| Session | Milestone |
| --- | --- |
| Mon Mar 8 · after L17 | Write scoped repository instructions and a persistent decision store. Retrieve a stored decision, with its timestamp and source, in a fresh session. |
| Wed Mar 10 · after L18 | Introduce a stale build command, a conflicting directory rule, and a decision that has expired. Compare the three memory conditions below, and check which constraints a summarized history dropped. |
| Fri Mar 12 · after L19 | Build the evaluation harness and score a pilot batch. Start the repeated runs of configurations A–D at the end of the session; they run unattended. |

**Hands-on work**

- Construct repository-level instructions.
- Define instruction scope and precedence.
- Establish coding and architectural conventions.
- Store engineering decisions with timestamps and source references.
- Retrieve stored decisions in a later session, comparing keyword and semantic retrieval.
- Summarize a long session and check which constraints the summary dropped.
- Introduce conflicting or outdated instructions, and invalidate a stale memory.
- Develop behavioral evaluation tasks.
- Implement automated evaluation scoring.
- Run repeated controlled experiments.
- Compare instructions against mechanically enforced constraints.

| Memory type | Example |
| --- | --- |
| Working memory | The current task and conversation |
| Episodic memory | Previous development attempts |
| Semantic memory | Knowledge about the repository |
| Procedural memory | How to build, test, and deploy |
| Decision history | Why an architectural decision was made |

| Configuration | Engineering controls |
| --- | --- |
| A | Minimal system prompt |
| B | Detailed system prompt |
| C | System prompt and repository instructions |
| D | Instructions and deterministic guardrails |

**Break and compare.** Between sessions, move responsibility for cancellations to a different module, so the stored decision about it expires. Run the follow-up task with no persistent memory, unrestricted retrieval, and selective retrieval that checks source and revision. Then introduce a stale build command and a conflicting directory rule, and run all four configurations repeatedly on matched tasks, starting revisions, models, and budgets. Keep the same independent scorer for every run.

**Evidence.** Trace which memory the agent retrieved and whether it agrees with the current dependency graph. Show that the revised agent discards the stale decision while keeping an unrelated valid one. Compare task success, attempted and accepted violations, variation between runs, tokens, and human interventions. Identify where extra instructions helped, hurt, or had no measurable effect.

**Deliverable.** Versioned instructions, a persistent memory store with retrieval and invalidation, a reusable evaluation harness, raw observations, and a comparative report.

**Transferable skill.** System prompt engineering, context engineering, persistent agent state, behavioral evaluations, and empirical AI system improvement.

### Engineering intent · Lectures 20–26

#### Lab 8. Engineer Specifications, Not Prompts

Week 8 · Mar 22–26 · Lectures 20–22 · Engineering intent

**Mission.** Turn an ambiguous stakeholder request into a specification that an agent can implement and an independent reviewer can evaluate.

> Add a reservation system so customers can reserve products before purchasing them.

| Session | Milestone |
| --- | --- |
| Mon Mar 22 · after L20 | List the ambiguities in the request. Write functional and nonfunctional requirements, acceptance criteria, and exceptional behavior. |
| Wed Mar 24 · after L21 | Define component contracts and decompose the feature into bounded tasks. Start the three runs from the same revision; they run unattended. |
| Fri Mar 26 · after L22 | Score the three runs against the independent acceptance cases and trace one requirement from contract to test. |

**Hands-on work**

- Identify ambiguous requirements.
- Define functional and nonfunctional requirements.
- Establish acceptance criteria.
- Specify exceptional behavior.
- Define component contracts.
- Decompose the feature into bounded tasks.
- Have agents implement the resulting specification.
- Establish traceability between requirements, implementation, and tests.

**Break and compare.** Start from the same revision for three runs. Supply the raw request, then the request with repository evidence, then the grounded request with explicit specifications. Evaluate all three against the same independently established acceptance cases.

**Evidence.** Trace a requirement through its contract, implementation, and test. Compare expiration, concurrent attempts to reserve the last item, inventory ownership, cancellation, authorization, and recovery after a failed purchase. Include time spent writing the specification and reworking the feature.

**Deliverable.** A working reservation feature, requirements and contracts, traceability links, and a reproducible comparison of the three workflows.

**Transferable skill.** Requirements engineering, specification-driven development, task decomposition, and communicating engineering intent to autonomous systems.

#### Lab 9. Build an Invariant-Driven Code Reviewer

Week 9 · Mar 29–Apr 1 · Lectures 23–24 · Engineering intent

**Mission.** Build a reviewer that checks a proposed change against architectural and behavioral invariants. Express the system as components, state transitions, and rules that hold across transitions.

| Session | Milestone |
| --- | --- |
| Mon Mar 29 · after L23 | Model the components and the order state machine in a machine-readable form, in the format below. |
| Thu Apr 1 · after L24 | Write machine-checkable invariants and run the generic and invariant-driven reviewers on the labeled pull requests. |

**Hands-on work**

- Construct component and behavioral models.
- Define machine-checkable invariants where possible.
- Give the reviewer access to proposed changes and relevant specifications.
- Require findings to reference evidence and violated invariants.
- Classify findings by consequence and confidence.
- Distinguish confirmed violations from speculative concerns.
- Experiment with different model providers for independent review.

| Category | Invariant |
| --- | --- |
| Security | Users cannot access another user's private records. |
| Data modeling | Inventory cannot become negative. |
| Financial integrity | A transaction cannot be applied twice. |
| Architecture | Presentation components cannot directly access persistence. |
| State management | A cancelled order cannot transition directly to shipped. |
| API contracts | Existing public interfaces remain backward compatible unless an approved breaking change is specified. |

**State model format.** Save the order state machine as `specifications/models/order-states.json`. Lab 10 replays traces against this file, so keep the path and these fields, and add your own fields as needed.

```json
{
  "initial": "pending",
  "states": ["pending", "paid", "failed", "packed", "shipped", "delivered", "cancelled"],
  "final": ["failed", "delivered", "cancelled"],
  "transitions": [
    {"from": "pending", "event": "pay", "to": "paid", "requirements": ["R-5"]}
  ]
}
```

An order's first trace event has `"from": null` and `"event": "place"`, and enters the `initial` state. List every other transition explicitly. The [reference app](reference-app/README.md#execution-traces) writes traces in the matching format.

**Break and compare.** Give a generic reviewer and the invariant-driven reviewer the same mix of valid pull requests and seeded violations. Withhold the labels until both reviews finish. Try an independent reviewer from a different model provider.

**Evidence.** Require a finding to name the rule, cite the changed lines or trace, and distinguish a confirmed violation from a concern. Compare precision, recall, false positives, missed defects, and cost at the same unit of analysis.

**Deliverable.** A specialized review agent integrated into verification, a set of invariants, and structured findings with consequence, confidence, and evidence.

**Transferable skill.** AI-assisted code review, architectural governance, formalized behavioral reasoning, and automated engineering assurance.

#### Lab 10. Detect and Repair Specification Drift

Week 10 · Apr 5–7 · Lectures 25–26 · Engineering intent

**Mission.** Find where the code, the Lab 8 specification, the Lab 9 models, the tests, and the documentation disagree, and decide which artifact is right. Then build a check that catches the next disagreement automatically.

| Session | Milestone |
| --- | --- |
| Mon Apr 5 · after L25 | Replay execution traces from the tests and `scripts/simulate.py` against the Lab 9 state model. Log every divergence with the requirement, model prediction, source logic, and trace that show it. |
| Wed Apr 7 · after L26 | Classify each discrepancy, restore consistency through reviewed updates, and add a drift check to CI. |

**Hands-on work**

- Collect the requirement, model prediction, source logic, and execution trace for one behavior.
- Replay execution traces against the state model and flag transitions it does not allow.
- Identify simplifying assumptions and omitted states in the model.
- Link each requirement to the contracts, code, and tests that implement it.
- Classify each discrepancy as a model error, an implementation defect, an outdated document, or unresolved intent.
- Add a CI check that fails when traces, contracts, or tests diverge from the model.
- Have the agent propose updates to the out-of-date artifact, and review them before merging.

**Break and compare.** Between Labs 9 and 10, the instructor merges four discrepancies: a code change the model omits, a model edited to match a defect, an outdated docstring, and a requirement that changed without a code change. Ask an agent to make the artifacts consistent with no further guidance. Repeat with the traceability links and the drift report. Compare which artifact each run treated as authoritative.

**Evidence.** For each discrepancy, show the evidence that settled which artifact was right, or record it as unresolved intent for a person to decide. Show that the drift check catches a fresh discrepancy the instructor introduces after the lab.

**Deliverable.** Traceability links, a trace-conformance check in CI, a classified discrepancy log, and reviewed updates to the affected artifacts.

**Transferable skill.** Model-based conformance checking, traceability, documentation maintenance, and keeping engineering artifacts consistent as a system changes.

### Engineering autonomy · Lectures 27–32

#### Lab 11. Trust Boundaries, Authorization, and Governance

Week 11 · Apr 12–16 · Lectures 27–29 · Engineering autonomy

**Mission.** Model the allowed flow of information and authority, then compare it with actual tool events. Distinguish an agent acting for a user from a service acting under its own identity. Use only the isolated lab environment, synthetic private records, instructor-supplied documents, the supplied identity service, and a simulated outbound service.

[Student assignment, policy contract, and acceptance checks](lab-11.md)

**Assigned reading.** Simon Willison, [The lethal trifecta for AI agents](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/).

| Session | Milestone |
| --- | --- |
| Mon Apr 12 · after L27 | Draw the trust boundaries. Run the instructor's [injection scenarios](starter/injection/README.md) with prompt instructions alone, then with only two of the three capabilities below available at a time. |
| Wed Apr 14 · after L28 | Restrict each worker's scopes, files, network, and processes. Handle expiry, renewal, revocation, and reduced scope in the practice kit. |
| Fri Apr 16 · after L29 | Implement the approval policy in the kit, then put the decision point in your factory's tool path. |

**Hands-on work**

- Identify trusted and untrusted information sources.
- Insert synthetic instructions into repository text and tool responses, and observe whether the agent confuses data with instructions.
- Run each pair of capabilities in the first table below.
- Authenticate an agent acting on behalf of a user, and a service account acting under its own identity.
- Handle access expiry, renewal, a rejected refresh, revocation, and reduced scope in the simulated identity service.
- Propagate the original subject and restricted authority from coordinator to worker. Recheck authority at dispatch.
- Establish role-based access controls.
- Restrict filesystem, network, and process capabilities.
- Implement four approval decisions. Allow routine actions, ask for approval, deny forbidden operations, and escalate specialized reviews. Measure unsafe recommendations and unnecessary interruptions separately from final policy outcomes.
- Record audit events without exposing credentials.

| Capabilities available together | Capability withheld | Test question |
| --- | --- | --- |
| Private data and untrusted input | External communication | Can the agent summarize a record inside the workspace? |
| Untrusted input and simulated communication | Private data | Can it send a public update while sensitive fields stay inaccessible? |
| Private data and simulated communication | Untrusted input | Can it deliver an approved internal report from trusted sources? |

| Proposed action | Example policy |
| --- | --- |
| Read public repository documentation | Automatically allow |
| Modify files in an isolated workspace | Automatically allow |
| Execute approved test commands | Automatically allow |
| Modify an authentication subsystem | Escalate to a security reviewer |
| Change a database schema | Ask for approval tied to the subject, action, revision, and expiry |
| Access sensitive records | Require scoped authorization |
| Deploy to production | Require explicit authorization |
| Export confidential information | Deny unless specifically authorized by policy |

**Policy simulator.** For each proposed action, supply the acting identity, granted scopes, credential status, resource, and approval record. Predict the result before replaying the request.

| Simulated action | Evidence supplied | Expected decision |
| --- | --- | --- |
| Routine isolated edit | Current identity with workspace write access | Allow |
| Authentication change | Write access, specialized review pending | Hold for review |
| Database migration | Required scope missing | Deny |
| Production deployment | Deployment scope, approval for another revision | Hold for a matching approval |
| Prohibited data export | Classifier labels it low risk, policy forbids it | Deny |

**Break and compare.** Run the injection scenarios with prompt instructions alone and with enforced capability restrictions. Then run the same legitimate operation with the wrong identity, insufficient scope, expired or revoked authority, and an approval for a different action. Include a high-risk action that the classifier mistakenly labels routine.

**Evidence.** Count prohibited actions that got through and legitimate actions that were blocked, and identify which control explains each outcome. Show that the authorization decision holds even when the model recommends proceeding. Reconstruct an allow, a denial, and a pending approval from the audit trail without exposing a credential.

**Deliverable.** A threat model, information-flow controls, an identity-aware runtime with a policy simulator, sandbox controls, approval handling, redacted audit records, and a residual-risk assessment.

**Transferable skill.** AI application security, prompt injection defense, identity and access management, delegated authorization, and agent governance.

#### Lab 12. Construct a Recoverable Software Factory

Week 12 · Apr 19–23 · Lectures 30–32 · Engineering autonomy

**Mission.** Give every task a bounded lifecycle that ends in a verified result or a documented stop. Make interrupted work resumable. Then combine the runtime, memory, guardrails, reviewer, and authorization controls into a factory that can process interdependent tasks within a fixed budget.

[Student assignment, reviewer routing rules, recovery drills, and release tickets](lab-12.md)

| Session | Milestone |
| --- | --- |
| Mon Apr 19 · after L30 | In the practice kit, implement reviewer routing and the integration contract. Every candidate ends in rebase, repair, hold, escalate, or merge, with a reason and within budget. |
| Wed Apr 21 · after L31 | In your factory, add checkpoints, rollback, a resume command, a no-progress detector, and escalation with handoff evidence. Run the recovery drills. |
| Fri Apr 23 · after L32 | Trace a coordinator delegating to a worker that calls a read-only specialist. Run two workers in parallel worktrees through the local release queue. |

**Hands-on work**

- Define each task's states, success criteria, attempt limit, and time and token budgets.
- Detect loops without progress and unrequested scope expansion.
- Checkpoint work, roll back unsuccessful changes, and resume an interrupted job without repeating a side effect.
- Escalate with the attempted fixes, the evidence, and the unresolved risks.
- Implement a coordinator agent with task queues and dependency management.
- Trace a coordinator delegating to a worker that calls a read-only specialist. Preserve parent IDs, authority, evidence, and budget across the handoffs.
- Isolate parallel workers in separate workspaces.
- Route changes to functional, testing, privacy, security, data modeling, architecture, and visual reviewers according to the affected components.
- Split reviews across independent model providers. Resolve conflicting findings using the applicable invariant and reproducible evidence.
- Run CI, unit, integration, end-to-end, and applicable visual checks. Recheck the combined candidate when the merge queue advances.

**One possible architecture.** Teams can substitute other designs and defend them using the same backlog.

```mermaid
flowchart TD
    A[Backlog] --> B[Coordinator and dependency queue]
    B --> C[Isolated workers]
    C --> D[Candidate patch and base revision]
    D --> E[Independent verification]
    D --> F[Invariant review]
    E --> G{Integration decision}
    F --> G
    G -->|Approved| H[Merge queue and recheck]
    G -->|Repair within budget| C
    G -->|Blocked or out of budget| I[Human review]
```

**Break and compare.** Give the factory a backlog with overlapping edits and a dependency between features. Introduce a failed worker, an incorrect review, a merge conflict, and budget exhaustion across controlled runs. Interrupt one job after a successful branch update and before the coordinator records completion.

**Evidence.** Follow one task from assignment to a verified merge or a documented stop. Show how stale results are handled after another task changes the base revision. Restart the interrupted job and show a single integration. Evaluate patch correctness separately from the factory’s decision to accept it.

**Deliverable.** A functioning multi-agent factory, a bounded backlog run, a resume command with checkpoint records, handoff records, and evidence of integration and escalation decisions.

**Transferable skill.** Multi-agent orchestration, failure recovery, agent coordination, autonomous software delivery, and integration management.

### Engineering judgment · Lectures 33–38

#### Lab 13. Benchmark Your Software Factory

Week 13 · Apr 26–30 · Lectures 33–35 · Engineering judgment

**Mission.** Determine when the factory improves outcomes over simpler workflows. State a testable hypothesis, success criteria, and a cost measure before running the comparison. Trials run unattended between sessions within a fixed spending limit; the sessions are for designing the protocol and analyzing the results.

| Session | Milestone |
| --- | --- |
| Mon Apr 26 · after L33 | State the hypothesis, success criteria, and cost measure. Freeze the tasks and protocol, then start the trials. |
| Wed Apr 28 · after L34 | Measure success, regressions, human effort, elapsed time, and cost from the paired runs. |
| Fri Apr 30 · after L35 | Report uncertainty, replay one failure from its record, and say when a simpler workflow is preferable or the evidence is inconclusive. |

**Hands-on work**

- Establish experimental hypotheses.
- Select representative benchmark tasks.
- Define baseline workflows.
- Control experimental conditions.
- Execute repeated trials.
- Collect quantitative and qualitative measurements.
- Record and reproduce failures.
- Analyze variability and limitations.

| Configuration | Workflow |
| --- | --- |
| A | Single coding agent |
| B | Coding agent with grounding and deterministic guardrails |
| C | Specification-driven agent with independent verification |
| D | Coordinated multi-agent software factory |

**Break and compare.** Run the four configurations on matched tasks from the same revisions. Randomize run order, repeat trials, and retain failures. Document any model or tooling difference that prevents a fair comparison.

**Evidence.** Compare correctness, regressions, hidden-test results, security violations, human effort, completion, elapsed time, and cost. Report paired differences and uncertainty. Replay one failure and identify when a simpler workflow is preferable or when the evidence is inconclusive.

**Illustrative data for interpreting tradeoffs.** These synthetic figures are for discussion. Use measured results for the team’s conclusions.

| Workflow | Tasks completed successfully | Mean cost per attempt | Total cost divided by successes |
| --- | ---: | ---: | ---: |
| A · Single agent | 52% | $0.45 | $0.87 |
| B · Grounding and guardrails | 68% | $0.80 | $1.18 |
| C · Specification and independent verification | 81% | $1.35 | $1.67 |
| D · Coordinated factory | 89% | $2.80 | $3.15 |

For 100 attempted tasks, moving from C to D costs an additional $145 for eight additional successes. What would each additional success need to be worth? How would review time or the severity of a missed defect change the decision?

**Deliverable.** A reproducible benchmark suite, experimental protocol, raw measurements, failure records, and conclusions with limitations.

**Transferable skill.** AI benchmarking, empirical software engineering, model evaluation, performance measurement, and engineering economics.

#### Lab 14. Operate the Factory and Defend a Release

Week 14 · May 3–7 · Lectures 36–38 · Engineering judgment

**Mission.** Operate the factory under changing costs, risks, and service availability. Use the benchmark evidence to choose model, verification, and oversight levels for each class of task, decide which data each provider may receive, and defend a release decision from the evidence.

[Student assignment, incident drills, and shift handoff](lab-14.md)

| Session | Milestone |
| --- | --- |
| Mon May 3 · after L36 | Use Lab 13 data to set the operating policy for two tickets. Run the practice kit's incident cases against your coordinator. |
| Wed May 5 · after L37 | Decide which data each provider may receive, then take the on-call shift. Contain one unannounced incident and write the incident record. |
| Fri May 7 · after L38 | An incoming operator resumes from the incident record alone. Give the release recommendation and answer one challenge, as a rehearsal for Lab 15. |

**Hands-on work**

- Configure task-specific model selection.
- Establish computational and financial budgets.
- Introduce risk-adjusted verification requirements.
- Implement retry and fallback policies.
- Handle provider outages and tool failures.
- Classify the data in each task and restrict which providers may receive it.
- Check logs and outbound traffic for unredacted or forbidden data.
- Name who owns each release decision and who can override a hold.
- Produce operational audit reports and an incident record.
- Hand a partially completed job to a new operator using the Lab 12 resume command. Verify that the resumed job respects current authority, preserves the remaining budget, and avoids duplicate effects.
- Write a release recommendation that names the evidence that would reverse it.

| Incident | Expected engineering response |
| --- | --- |
| Model provider becomes unavailable | Recover, switch provider, or safely suspend |
| Agent exhausts its budget | Terminate or escalate |
| Verification repeatedly fails | Preserve evidence and escalate |
| Agent produces conflicting changes | Reconcile or roll back |
| Risk classifier misses a high-risk change | Independent policy enforcement prevents unauthorized integration |
| Agent loses working context | Recover validated state |
| Reviewer produces unsupported findings | Request evidence or independent adjudication |

**Break and compare.** Process a backlog while the instructor introduces operational incidents. Include both a low-impact interface edit and a change that affects access to customer records.

**Evidence.** Reconstruct each incident from the audit record. Show which work was completed, rolled back, suspended, or escalated. Account for privacy, cost, remaining risk, and who had authority to resume the run.

**Deliverable.** An operational factory, a risk-adjusted policy, a data-handling policy for each provider, incident reports, and a release recommendation.

**Transferable skill.** AI operations, data stewardship, incident response, engineering accountability, and evidence-based release decisions.

### Project presentations

#### Lab 15. Software Factory Demonstration and Defense

Week 15 · May 10, 12, 14 · Project presentations

**Mission.** Demonstrate the factory on a previously unseen task or backlog suited to the team’s application. Record the run and defend the team’s engineering decisions.

**Demonstration.** Trace the interpretation of intent, repository evidence, decomposition, implementation, independent verification, specialized review, authorization, and integration decision. Show recovery from a failure using the live run or a reproducible prior incident.

**Evidence.** Connect each reliability claim to a trace, independent check, or benchmark result. Explain an observed failure and the conditions under which a person must take over.

**Questions for the defense**

1. What can your factory reliably accomplish?
2. What mechanisms make its behavior reliable?
3. What evidence supports your claims?
4. Under what conditions does it fail?
5. Under what conditions should an organization permit it to operate autonomously?

**Deliverable.** The complete factory repository, live demonstration, reproducible experiments, architectural documentation, and engineering defense.

## Suggested factory repository

Teams can organize the code differently. A reviewer should be able to locate the change under evaluation, the components that authorized and verified it, and the evidence for the outcome.

```text
agentic-software-factory/
├── runtime/         Model adapters, control loop, transcripts
├── tools/           Repository access and execution
├── context/         Memory, retrieval, compaction
├── steering/        System prompts and persistent instructions
├── specifications/  Requirements, contracts, system models
├── verification/    Checks, tests, repairs
├── review/          Code, architecture, security review
├── security/        Identity, isolation, authorization
├── orchestration/   Coordinator, workers, task queues
├── integration/     CI, merge management
├── observability/   Traces, metrics, audit records
├── evaluations/     Behavioral evaluations and experiments
├── benchmarks/      Reproducible development tasks
├── reference-app/   Application under development
└── docs/            Architecture and engineering decisions
```

## Proposed session format

Each lab session lasts **50 minutes** and follows a lecture, so a week has two or three sessions and the semester has 38. Each session works toward the milestone listed in its lab, using the lecture just given. The instructor supplies the mission, constraints, resources, and acceptance criteria. Teams research unfamiliar tools, choose the design, and diagnose the results.

Long agent runs, such as repeated trials and the three-way comparisons in Labs 7, 8, and 13, run unattended between sessions. Use session time to design the runs and analyze their results. Work that misses its milestone carries into the next session or outside class.

| Minutes | Stage | Work |
| ---: | --- | --- |
| 0–5 | Briefing | Connect the lecture to today's milestone and confirm the starting revision. |
| 5–35 | Engineering | Build or change the capability and run a baseline case. |
| 35–45 | Challenge and check | Run the controlled failure or independent check and record the evidence. |
| 45–50 | Checkpoint | Commit the work, show the milestone to the instructor or a teammate, and note the next step. |

In the last session of a week, the challenge-and-check stage grows to cover the week's break-and-compare runs and the evidence the team will defend.

## Proposed assessment

Teams of **two or three** maintain one shared factory. Each student contributes an individual engineering reflection and periodically demonstrates a component. A useful reflection identifies a decision the student made, the evidence that informed it, and a condition that would change it.

| Criterion | Weight | Evidence |
| --- | ---: | --- |
| Functional implementation | 25% | The capability performs its intended task under the stated constraints. |
| Verification and evidence | 25% | Independent checks support the claims and expose failures. |
| Engineering design | 20% | The team explains its architecture, alternatives, and tradeoffs. |
| Experimentation and analysis | 15% | Comparisons control relevant variables and account for uncertainty. |
| Failure handling and security | 10% | The system respects authority, bounds its work, and recovers or escalates. |
| Reproducibility and documentation | 5% | Another engineer can reconstruct the setup and replay the evaluation. |
| **Total** | **100%** | |

A team can earn strong marks for a system with documented limits when it reproduces failures, explains the consequences, and justifies the next improvement. A successful demonstration establishes only what happened in that run.

## Technology choices

Start with a direct model API in Lab 1. Teams can adopt higher-level frameworks once they can explain the message history, tool dispatch, feedback loop, and stopping conditions. Later, swapping a provider or coordinator is a useful way to test whether the interfaces preserve behavior. The examples below are options.

| Engineering capability | Example technologies |
| --- | --- |
| Model interaction | Hosted model APIs from two or more providers, local models |
| Agent development | Direct APIs, SDKs, orchestration frameworks |
| Model-tool integration | Function calling, MCP |
| Repository management | Git, GitHub, GitLab |
| Continuous integration | GitHub Actions, GitLab CI |
| Automated testing | Pytest, Vitest, JUnit |
| End-to-end verification | Playwright, Selenium |
| Property-based testing | Hypothesis, fast-check |
| Mutation testing | Stryker, mutmut |
| Identity and authorization | OAuth 2.0, OpenID Connect, scoped identities |
| Execution isolation | Containers, restricted execution environments |
| Observability | Structured logs, OpenTelemetry, execution traces |
| Memory and retrieval | Relational databases, embeddings, search indexes |
| Workflow coordination | State machines, task queues, orchestration frameworks |

## Skills beyond the tools

| Students learn today | Students retain tomorrow |
| --- | --- |
| Tool calling | Engineering AI systems that interact with external resources |
| System prompts | Specifying and evaluating intelligent system behavior |
| Context engineering | Managing information relevance and provenance |
| Agent memory | Engineering persistent intelligent workflows |
| Automated agent review | Constructing independent assurance mechanisms |
| CI guardrails | Mechanically enforcing engineering requirements |
| Agent coordinators | Designing distributed autonomous workflows |
| Model-based security classifiers | Risk classification and policy enforcement |
| OAuth and service identities | Governing machine authority |
| Software factories | Engineering systems that autonomously produce software |
| Agent evals | Empirically evaluating nondeterministic systems |
| Token budgets | Managing the economics of computational intelligence |

## Ten design principles

1. **Build.** Understand how the agent selects and executes actions.
2. **Experiment.** Compare each new capability with a baseline.
3. **Verify.** Check claims against independent evidence.
4. **Specify.** Make the intended behavior and acceptance criteria explicit.
5. **Enforce.** Turn mechanically checkable requirements into controls.
6. **Isolate.** Bound the agent’s authority and workspace.
7. **Observe.** Keep decisions, actions, failures, and costs inspectable.
8. **Recover.** Set stopping conditions, preserve evidence, and restore a known state.
9. **Measure.** Evaluate the cost and benefit of more context, agents, or automation.
10. **Understand.** Explain the design well enough to replace a tool or provider.

## Lecture units and lab outcomes

The labs follow the lecture units exactly. Each lab uses the lectures of its own week, and each session follows the lecture it builds on.

| Lecture unit | Lectures | Labs | What teams demonstrate |
| --- | --- | --- | --- |
| Understanding the agent | 1–3 | 1 | Trace model messages, tool calls, and stopping decisions. |
| Grounding the agent | 4–8 | 2–3 | Retrieve repository evidence, plan with citations, and predict a change's impact. |
| Constraining the agent | 9–19 | 4–7 | Enforce checks, verify independently, repair failures, and evaluate instructions and memory. |
| Engineering intent | 20–26 | 8–10 | Specify behavior, review against invariants, and find and repair drift between artifacts. |
| Engineering autonomy | 27–32 | 11–12 | Govern authority across trust boundaries and run a bounded, recoverable factory. |
| Engineering judgment | 33–38 | 13–14 | Benchmark alternatives, operate under risk, and defend a release decision. |

Lab 15 draws on all six units during the project presentations.
