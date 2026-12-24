"""The structured report every check writes, and the gate reads.

One JSON file per check in the report directory:

    {"schema": "guardrails-report/1", "check": "lint", "status": "fail",
     "summary": "...", "findings": [{"rule", "message", "path", "line", "hint"}],
     "command": "...", "duration_ms": 12, "revision": "<commit checked>"}

status is pass, fail, error (the check could not run), or skipped.
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List

SCHEMA = "guardrails-report/1"
STATUSES = ("pass", "fail", "error", "skipped")


@dataclass
class Finding:
    rule: str
    message: str
    path: str = ""
    line: int = 0
    hint: str = ""

    def one_line(self, check: str) -> str:
        where = f"{self.path}:{self.line}" if self.line else self.path
        hint = f" Hint: {self.hint}" if self.hint else ""
        return f"[{check}] {where} {self.rule}: {self.message}{hint}".replace("]  ", "] ")


@dataclass
class Report:
    check: str
    status: str
    summary: str
    findings: List[Finding] = field(default_factory=list)
    command: str = ""
    duration_ms: int = 0
    revision: str = ""

    def __post_init__(self) -> None:
        if self.status not in STATUSES:
            raise ValueError(f"unknown status {self.status}")

    def to_json(self) -> Dict[str, Any]:
        return {"schema": SCHEMA, **asdict(self)}


def write(report: Report, report_dir: Path) -> Path:
    report_dir.mkdir(parents=True, exist_ok=True)
    path = report_dir / f"{report.check}.json"
    path.write_text(json.dumps(report.to_json(), indent=2) + "\n", encoding="utf-8")
    return path


def load_all(report_dir: Path) -> Dict[str, Report]:
    reports = {}
    for path in sorted(report_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("schema") != SCHEMA:
            continue
        findings = [Finding(**f) for f in data.get("findings", [])]
        reports[data["check"]] = Report(
            data["check"], data["status"], data["summary"], findings,
            data.get("command", ""), data.get("duration_ms", 0), data.get("revision", ""),
        )
    return reports
