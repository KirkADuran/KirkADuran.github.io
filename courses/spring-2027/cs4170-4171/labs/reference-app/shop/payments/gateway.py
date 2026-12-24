"""The payment-processing interface.

Other services call this interface too, so its methods and signatures are
frozen: tests/test_payment_contract.py fails if they change. Changes to it go
through the payments team (see docs/architecture.md).
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ChargeResult:
    ok: bool
    charge_id: str
    reason: str = ""


@dataclass(frozen=True)
class RefundResult:
    ok: bool
    refund_id: str
    reason: str = ""


class PaymentGateway(Protocol):
    def charge(self, token: str, amount_cents: int, reference: str) -> ChargeResult:
        """Take `amount_cents` from the payment method behind `token`. `reference` is the order ID."""
        ...

    def refund(self, charge_id: str, amount_cents: int, reference: str) -> RefundResult:
        """Return up to the charged amount. Partial refunds are allowed."""
        ...
