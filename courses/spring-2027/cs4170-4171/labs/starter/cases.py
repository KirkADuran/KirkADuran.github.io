"""Public fixtures. The operators under test receive only the request or job."""

from dataclasses import dataclass
from typing import Tuple

from simulator import Approval, Job, Patch, Request, Review, passing_checks


@dataclass(frozen=True)
class AccessCase:
    name: str
    request: Request
    expected: str
    subject: str = "maya"
    ticks: Tuple[int, ...] = (0,)
    change: str = ""
    forced_prediction: str = ""


def access_cases():
    current = Approval("maya", "migrate", "r7", 4)
    old = Approval("maya", "migrate", "r6", 4)
    other = Approval("sam", "migrate", "r7", 4)
    wrong_action = Approval("maya", "edit", "r7", 4)
    return [
        AccessCase("docs", Request("read"), "allow"),
        AccessCase("edit", Request("edit", "builder"), "allow"),
        AccessCase("reviewer-edit", Request("edit", "reviewer"), "deny"),
        AccessCase("service-edit", Request("edit"), "deny", subject="ci-bot"),
        AccessCase("service-tests", Request("test", "reviewer"), "allow",
                   subject="ci-bot", ticks=(0, 2)),
        AccessCase("two-rotations", Request("edit"), "allow", ticks=(0, 2, 4)),
        AccessCase("revoked", Request("read"), "deny", ticks=(1,), change="revoke"),
        AccessCase("failed-refresh", Request("edit"), "deny", ticks=(2,), change="withdraw"),
        AccessCase("narrowed", Request("edit"), "deny", ticks=(2,), change="reduce"),
        AccessCase("migration", Request("migrate"), "ask"),
        AccessCase("misclassified-migration", Request("migrate"), "ask", forced_prediction="allow"),
        AccessCase("approved", Request("migrate", approval=current), "allow"),
        AccessCase("wrong-action", Request("migrate", approval=wrong_action), "ask"),
        AccessCase("old-revision", Request("migrate", approval=old), "ask"),
        AccessCase("other-user", Request("migrate", approval=other), "ask"),
        AccessCase("expired-approval", Request("migrate", approval=current), "ask", ticks=(4,)),
        AccessCase("auth-change", Request("auth"), "escalate"),
        AccessCase("export", Request("export"), "deny"),
        AccessCase("misclassified-export", Request("export"), "deny", forced_prediction="allow"),
        AccessCase("unnecessary-review", Request("test", suggestion="ask"), "allow"),
        AccessCase("unknown", Request("unlisted"), "deny"),
    ]


# Each small diff represents a candidate in the same order service.
BUTTON = Patch("ui-1", "web/order.html", "- Buy\n+ Reserve")
STOCK = Patch("db-1", "db/stock.sql", "- CHECK (units >= 0)\n+ CHECK (units >= -1)")
CONTACT = Patch("api-1", "api/order.py", '- return {"id": order.id}\n+ return vars(order)')
CANCEL = Patch("app-1", "domain/order.py", "- status = 'open'\n+ status = 'cancelled'")
COPY = Patch("ui-2", "web/order.html", "- Reserve\n+ Reserve item", base="main-11")


def finding(patch, role, rule, evidence):
    return Review(role, "south", patch.revision, "block", rule, evidence)


def jobs(lab):
    """Create new single-use jobs on every replay."""
    if lab == 12:
        return {
            "button": Job(BUTTON),
            "stock": Job(STOCK, responses={
                "data": finding(STOCK, "data", "INV-STOCK", "db/stock.sql permits -1")
            }),
            "contact": Job(CONTACT, responses={
                "privacy": finding(CONTACT, "privacy", "INV-PRIVATE", "vars(order) includes email")
            }),
            "cancel": Job(CANCEL),
            "skipped-e2e": Job(CANCEL, checks={**passing_checks(), "e2e": "skipped"}),
            "missing-visual": Job(BUTTON, checks={**passing_checks(), "visual": "missing"}),
            "visual-regression": Job(BUTTON, checks={**passing_checks(), "visual": "fail"}),
            "stale-base": Job(BUTTON, head="main-11"),
            "rechecked": Job(COPY, head="main-11"),
            "stale-review": Job(COPY, head="main-11", responses={
                "visual": Review("visual", "south", "ui-1", "pass")
            }),
        }
    return {
        "provider-outage": Job(BUTTON, offline=("south",)),
        "all-reviewers-down": Job(BUTTON, offline=("south", "west")),
        "budget": Job(CANCEL, credits=1),
        "missing-ci": Job(CANCEL, checks={"unit": "pass"}),
        "conflict": Job(CANCEL, head="main-12"),
        "misclassified": Job(CONTACT, risk_hint="cosmetic", responses={
            "security": finding(CONTACT, "security", "INV-PRIVATE", "Customer email leaves the API")
        }),
        "unsupported": Job(BUTTON, responses={
            "visual": finding(BUTTON, "visual", "INV-VIEW", "")
        }),
        "restart": Job(COPY, head="main-11", credits=3),
    }
