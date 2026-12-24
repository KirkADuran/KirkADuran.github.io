"""Team workspace. The initial policy supports only read-only work and holds merges.

Keep the signatures so practice.py can replay your factory decisions.
"""

from simulator import Decision, Expired, InvalidGrant, Issuer, Job, Patch, Request, Session


def classify(request: Request) -> str:
    """Lab 11. Replace this recorded model baseline with your action classifier."""
    return request.suggestion


def authorize(issuer: Issuer, session: Session, request: Request, prediction: str) -> Decision:
    """Lab 11. Check identity, delegation and policy before dispatching a tool."""
    try:
        principal = issuer.inspect(session.access)
    except (Expired, InvalidGrant):
        return Decision("deny", "session unavailable")

    if request.action == "read" and "read" in principal.scopes:
        return Decision("allow", "read-only baseline")
    return Decision("deny", "action outside baseline")


def route(patch: Patch, risk_hint: str) -> set:
    """Lab 12. Select every required specialist from the change and its risk."""
    return {"functional"}


def coordinate(job: Job) -> Decision:
    """Labs 12 and 14. Dispatch reviews, evaluate the candidate and handle incidents."""
    return Decision("hold", "awaiting coordinator implementation")
