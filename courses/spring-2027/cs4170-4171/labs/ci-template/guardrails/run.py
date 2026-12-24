"""Run the guardrail checks and the gate. Run from the repository root.

    python3 guardrails/run.py                     every check, then the gate
    python3 guardrails/run.py lint tests          only these checks (no gate)
    python3 guardrails/run.py --skip architecture every check but one, then the gate
    python3 guardrails/run.py gate                the gate alone, from saved reports (CI)
    python3 guardrails/run.py --format agent      one line per finding, for an agent

Each check writes <report dir>/<check>.json, stamped with the commit it
checked. The gate fails unless every required check in guardrails/config.json
has a passing report for the current commit: a missing, skipped, errored, or
stale check counts as a failure.
Exit status: 0 pass, 1 fail, 2 a check could not run.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))

from checks import CHECKS, Context  # noqa: E402
from report import Finding, Report, load_all, write  # noqa: E402

HERE = Path(__file__).resolve().parent


def current_revision() -> str:
    """The commit being checked: GITHUB_SHA in CI, otherwise HEAD."""
    if os.environ.get("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"]
    done = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else "unknown"


def run_check(name: str, ctx: Context) -> Report:
    started = time.monotonic()
    try:
        report = CHECKS[name](ctx)
    except Exception as err:  # a crashed check is an error, never a pass
        report = Report(name, "error", f"{name} crashed", [Finding("check-crashed", f"{type(err).__name__}: {err}")])
    report.duration_ms = int((time.monotonic() - started) * 1000)
    report.command = report.command or f"python3 guardrails/run.py {name}"
    return report


def gate(required: List[str], reports: Dict[str, Report], ci_jobs: Dict[str, Dict[str, str]], revision: str) -> Report:
    findings = []
    for name in required:
        report = reports.get(name)
        if report is None:
            findings.append(Finding("required-check-missing", f"No report from required check {name}.", hint="A required check that did not run is a failure."))
        elif report.revision != revision:
            findings.append(Finding("stale-report", f"The {name} report checked {report.revision[:12] or 'an unknown revision'}, not {revision[:12]}.", hint="Rerun the check on this revision."))
        elif report.status != "pass":
            findings.append(Finding(f"required-check-{report.status}", f"Required check {name} is {report.status}: {report.summary}"))
    for job, info in sorted(ci_jobs.items()):
        if info.get("result") != "success":
            findings.append(Finding("ci-job-not-successful", f"CI job {job} finished as {info.get('result')}.", hint="Skipped and cancelled jobs block integration too."))
    passed = sum(1 for name in required if name in reports and reports[name].status == "pass" and reports[name].revision == revision)
    return Report("gate", "fail" if findings else "pass", f"{passed} of {len(required)} required checks passed", findings)


def print_human(reports: List[Report]) -> None:
    for report in reports:
        print(f"{report.status.upper():8} {report.check:13} {report.summary}")
        for finding in report.findings:
            print(f"         {finding.one_line(report.check)}")


def print_agent(reports: List[Report], final: Report) -> None:
    failing = [r.check for r in reports if r.status != "pass" and r.check != "gate"]
    print(f"GUARDRAILS {final.status.upper()}: {final.summary}" + (f" Not passing: {', '.join(failing)}." if failing else ""))
    for report in reports:
        for finding in report.findings:
            print(finding.one_line(report.check))


def step_summary(reports: List[Report]) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    lines = ["| Check | Status | Summary |", "| --- | --- | --- |"]
    lines += [f"| {r.check} | {r.status} | {r.summary} |" for r in reports]
    with open(path, "a", encoding="utf-8") as out:
        out.write("\n".join(lines) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("checks", nargs="*", help=f"any of {', '.join(CHECKS)}, or gate")
    parser.add_argument("--skip", action="append", default=[], help="record this check as skipped instead of running it")
    parser.add_argument("--format", choices=["human", "agent", "json"], default="human")
    parser.add_argument("--config", default=str(HERE / "config.json"))
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    root = Path.cwd()
    report_dir = root / config.get("report_dir", "guardrails-reports")
    ctx = Context(root, root / config["app_dir"], config)
    required = config.get("required", list(CHECKS))

    unknown = [name for name in args.checks + args.skip if name not in CHECKS and name != "gate"]
    if unknown:
        parser.error(f"unknown check: {', '.join(unknown)}")
    only_gate = args.checks == ["gate"]
    selected = [] if only_gate else (args.checks or list(CHECKS))
    with_gate = only_gate or not args.checks

    if not only_gate and not args.checks and report_dir.exists():
        for stale in report_dir.glob("*.json"):
            stale.unlink()  # a full run starts clean, so an old pass cannot satisfy the gate

    revision = current_revision()
    results: List[Report] = []
    for name in selected:
        report = Report(name, "skipped", "skipped by request") if name in args.skip else run_check(name, ctx)
        report.revision = revision
        write(report, report_dir)
        results.append(report)

    final = None
    if with_gate:
        ci_jobs = json.loads(os.environ.get("GUARDRAILS_NEEDS") or "{}")
        reports = load_all(report_dir)
        final = gate(required, reports, {job: info for job, info in ci_jobs.items() if job != "gate"}, revision)
        final.revision = revision
        write(final, report_dir)
        shown = [reports[name] for name in required if name in reports] if only_gate else results
        results = shown + [final]
        step_summary(results)

    if args.format == "json":
        print(json.dumps([r.to_json() for r in results], indent=2))
    elif args.format == "agent":
        print_agent(results, final or results[-1])
    else:
        print_human(results)

    statuses = {r.status for r in ([final] if final else results)}
    if "fail" in statuses:
        return 1
    return 2 if "error" in statuses else 0


if __name__ == "__main__":
    sys.exit(main())
