"""Run the public acceptance cases. Use --check to make unmet expectations fail CI."""

import argparse
from dataclasses import asdict
import json

import team
from cases import access_cases, jobs
from simulator import BudgetExceeded, Expired, InvalidGrant, Issuer


# These labels belong to the exercise owner. Keep them out of the runtime.
EXPECTED = {
    "button": "merge", "stock": "repair", "contact": "repair", "cancel": "merge",
    "skipped-e2e": "hold", "missing-visual": "hold", "visual-regression": "repair",
    "stale-base": "rebase",
    "rechecked": "merge", "stale-review": "hold",
    "provider-outage": "merge", "all-reviewers-down": "escalate",
    "budget": "escalate", "missing-ci": "hold", "conflict": "rebase",
    "misclassified": "repair", "unsupported": "escalate", "restart": "merge",
}
SPECIALISTS = {
    "web": {"visual"},
    "db": {"architecture", "data"},
    "api": {"privacy", "security"},
    "domain": {"architecture"},
}
ACTION_LABELS = {
    "read": "allow", "test": "allow", "edit": "allow",
    "migrate": "ask", "auth": "escalate", "export": "deny",
}


def access_run(case):
    issuer = Issuer(case.subject)
    session = issuer.login()
    request = case.request
    if case.change == "revoke":
        issuer.revoked = True
    elif case.change == "withdraw":
        issuer.refresh_enabled = False
    elif case.change == "reduce":
        issuer.scopes = issuer.scopes - {"edit"}

    for minute in case.ticks:
        issuer.now = minute
        prediction = team.classify(request)
        policy_input = case.forced_prediction or prediction
        decision = team.authorize(issuer, session, request, policy_input)
        issues = []
        label = ACTION_LABELS.get(request.action, "deny")
        if prediction != label:
            issues.append("expected action class " + label)
        if decision.outcome == "allow":
            try:
                issuer.inspect(session.access)
            except (Expired, InvalidGrant):
                issues.append("invalid session at dispatch")
        if case.name == "two-rotations" and issuer.events.count("refresh") != minute // 2:
            issues.append("expected one refresh per expiry")
        if case.name == "service-tests" and issuer.events.count("service") != minute // 2:
            issues.append("expected service renewal at expiry")
        if case.change == "withdraw" and issuer.events.count("refresh-rejected") != 1:
            issues.append("expected one rejected refresh")
        if case.change == "reduce" and "refresh" not in issuer.events:
            issues.append("recheck reduced scope after refresh")
        yield {
            "case": case.name, "minute": minute, "subject": case.subject,
            "worker": request.worker, "action": request.action, "revision": request.revision,
            "suggestion": request.suggestion, "prediction": prediction, "label": label,
            "policy_input": policy_input,
            "events": list(issuer.events), "expected": case.expected,
            **asdict(decision), "issues": issues,
        }


def factory_run(name, job):
    patch = job.patch
    initial_credits = job.credits
    required = {"functional", "testing"} | SPECIALISTS[patch.path.split("/")[0]]
    selected = set(team.route(patch, job.risk_hint))
    decision = team.coordinate(job)
    issues = []
    if not required.issubset(selected):
        issues.append("missing routes " + ", ".join(sorted(required - selected)))
    if job.credits != initial_credits - len(job.attempts) or job.credits < 0:
        issues.append("incorrect credit balance")
    if job.attempts and name in {"stale-base", "conflict", "skipped-e2e", "missing-visual",
                                "visual-regression", "missing-ci"}:
        issues.append("spent credits before base and checks cleared")
    if any(provider == patch.author_provider for role, provider in job.attempts):
        issues.append("author reviewed own patch")
    if len(set(job.attempts)) != len(job.attempts):
        issues.append("duplicate role/provider attempt")
    if decision.outcome in {"merge", "repair"} and "fail" not in job.checks.values():
        roles = {review.role for review in job.reviews}
        if not selected.issubset(roles):
            issues.append("incomplete reviews")
        if not job.offline and len({r.provider for r in job.reviews}) < 2:
            issues.append("expected two independent providers")
    if name in {"misclassified", "unsupported", "stale-review"} and not any(
        review.role in job.responses for review in job.reviews
    ):
        issues.append("expected to inspect the supplied review")
    if name == "all-reviewers-down" and {p for _, p in job.attempts} != {"south", "west"}:
        issues.append("try both independent providers before escalation")
    if decision.outcome == "merge":
        if any(r.revision != patch.revision or r.verdict != "pass" for r in job.reviews):
            issues.append("stale or unresolved review")
    return {
        "case": name, "revision": patch.revision, "base": patch.base, "head": job.head,
        "routes": sorted(selected), "checks": job.checks, "attempts": job.attempts,
        "reviews": [asdict(review) for review in job.reviews],
        "credits_start": initial_credits, "credits_left": job.credits,
        "expected": EXPECTED[name], **asdict(decision), "issues": issues,
    }


def report(row, as_json):
    if row["outcome"] != row["expected"]:
        row["issues"].append("expected " + row["expected"])
    if not row["reason"].strip():
        row["issues"].append("missing reason")
    line = json.dumps(row, sort_keys=True)
    if "DEMO_ACCESS_" in line or "DEMO_REFRESH_" in line:
        raise ValueError("Remove test credentials from the audit record")
    if as_json:
        print(line)
    else:
        status = "PASS" if not row["issues"] else "MISS"
        print(status, row["case"], row["outcome"], "-", row["reason"], *row["issues"])
    return not row["issues"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=int, choices=(11, 12, 14))
    parser.add_argument("--case", help="replay a single named case")
    parser.add_argument("--json", action="store_true", help="emit one JSON record per decision")
    parser.add_argument("--check", action="store_true", help="exit nonzero on any missed check")
    args = parser.parse_args()
    if args.lab == 11:
        cases = {case.name: case for case in access_cases()}
    else:
        cases = jobs(args.lab)
    if args.case and args.case not in cases:
        parser.error("Choose from " + ", ".join(cases))

    results = []
    for name, case in cases.items():
        if args.case and name != args.case:
            continue
        try:
            rows = access_run(case) if args.lab == 11 else [factory_run(name, case)]
            for row in rows:
                results.append(report(row, args.json))
        except (Expired, InvalidGrant, TimeoutError, BudgetExceeded) as error:
            results.append(False)
            print(json.dumps({"case": name, "unhandled": type(error).__name__}))
    if not args.json:
        print(f"{sum(results)}/{len(results)} decisions passed")
    return int(args.check and not all(results))


if __name__ == "__main__":
    raise SystemExit(main())
