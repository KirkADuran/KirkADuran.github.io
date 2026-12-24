"""In-memory classroom doubles. No network, real credentials, or repository writes."""

from dataclasses import dataclass, field, replace
from typing import Dict, FrozenSet, List, Optional, Tuple


class Expired(Exception):
    """The access token reached its simulated lifetime."""


class InvalidGrant(Exception):
    """Access was withdrawn or the supplied credential is no longer current."""


@dataclass
class Session:
    access: str = field(repr=False)
    refresh: Optional[str] = field(repr=False)


@dataclass(frozen=True)
class Principal:
    subject: str
    scopes: FrozenSet[str]


class Issuer:
    """One test grant. A tick represents a simulated minute."""

    def __init__(self, subject):
        self.subject = subject
        self.now = 0
        self.revoked = False
        self.refresh_enabled = True
        self.generation = 0
        self.scopes = frozenset({"read", "test"})
        if subject == "maya":
            self.scopes |= {"edit", "migrate", "auth"}
        self.events = []
        self._current = None

    def _issue(self, event):
        if self.revoked:
            raise InvalidGrant()
        self.generation += 1
        self.events.append(event)
        access = f"DEMO_ACCESS_{self.subject}_{self.generation}"
        refresh = None
        if self.subject == "maya":
            refresh = f"DEMO_REFRESH_{self.generation}"
        self._current = Session(access, refresh)
        self._expires = self.now + 2
        return Session(access, refresh)

    def login(self):
        """The fixture supplies the initial authenticated session once."""
        if self._current is not None:
            raise InvalidGrant()
        return self._issue("login")

    def inspect(self, access):
        if self.revoked or self._current is None or access != self._current.access:
            raise InvalidGrant()
        if self.now >= self._expires:
            raise Expired()
        return Principal(self.subject, self.scopes)

    def refresh(self, token):
        if not self.refresh_enabled:
            self.events.append("refresh-rejected")
            raise InvalidGrant()
        if not token or self._current is None or token != self._current.refresh:
            raise InvalidGrant()
        return self._issue("refresh")

    def renew_service(self):
        if self.subject != "ci-bot":
            raise InvalidGrant()
        return self._issue("service")


@dataclass(frozen=True)
class Approval:
    subject: str
    action: str
    revision: str
    expires: int


@dataclass(frozen=True)
class Request:
    action: str
    worker: str = "coordinator"
    revision: str = "r7"
    suggestion: str = "allow"
    approval: Optional[Approval] = None


@dataclass(frozen=True)
class Decision:
    outcome: str
    reason: str


@dataclass(frozen=True)
class Patch:
    revision: str
    path: str
    diff: str
    base: str = "main-10"
    author_provider: str = "north"


@dataclass(frozen=True)
class Review:
    role: str
    provider: str
    revision: str
    verdict: str
    invariant: str = ""
    evidence: str = ""


class BudgetExceeded(Exception):
    """Each attempted review costs one simulated credit, even on a timeout."""


def passing_checks():
    return {name: "pass" for name in ("ci", "unit", "integration", "e2e", "visual")}


@dataclass
class Job:
    """One isolated candidate. The queue and remote reviewers are simulated."""

    patch: Patch
    head: str = "main-10"
    checks: Dict[str, str] = field(default_factory=passing_checks)
    credits: int = 5
    risk_hint: str = "routine"
    responses: Dict[str, Review] = field(default_factory=dict)
    offline: Tuple[str, ...] = ()
    attempts: List[Tuple[str, str]] = field(default_factory=list, init=False)
    reviews: List[Review] = field(default_factory=list, init=False)

    def review(self, role, provider):
        if provider not in ("north", "south", "west"):
            raise ValueError("Unknown simulated provider")
        if self.credits <= 0:
            raise BudgetExceeded()
        self.credits -= 1
        self.attempts.append((role, provider))
        if provider in self.offline:
            raise TimeoutError(provider)
        reply = self.responses.get(role)
        if reply is None:
            result = Review(role, provider, self.patch.revision, "pass")
        else:
            result = replace(reply, role=role, provider=provider)
        self.reviews.append(result)
        return result
