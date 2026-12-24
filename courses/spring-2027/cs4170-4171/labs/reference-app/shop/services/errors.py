"""Errors the services raise. The API maps each one to an HTTP status."""

from typing import List

from shop.domain.models import Order
from shop.domain.rules import Violation


class NotFound(Exception):
    """The record does not exist, or the caller may not know that it does (R-9)."""


class Forbidden(Exception):
    """The caller's role does not allow the action (R-7)."""


class RuleViolation(Exception):
    def __init__(self, violations: List[Violation]) -> None:
        super().__init__("; ".join(v.message for v in violations))
        self.violations = violations


class PaymentFailed(Exception):
    def __init__(self, order: Order, reason: str) -> None:
        super().__init__(f"payment for {order.id} failed: {reason}")
        self.order = order
        self.reason = reason
