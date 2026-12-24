"""An in-memory gateway for tests and local runs. No money moves."""

import threading
from typing import Dict, List, Tuple

from shop.payments.gateway import ChargeResult, RefundResult

DECLINED_TOKEN = "tok_decline"


class FakeGateway:
    def __init__(self) -> None:
        self.charges: Dict[str, int] = {}
        self.refunded: Dict[str, int] = {}
        self.calls: List[Tuple[str, str, int, str]] = []  # (method, token or charge, amount, reference)
        self._lock = threading.Lock()

    def charge(self, token: str, amount_cents: int, reference: str) -> ChargeResult:
        with self._lock:
            self.calls.append(("charge", token, amount_cents, reference))
            if token == DECLINED_TOKEN or not token or amount_cents <= 0:
                return ChargeResult(False, "", "declined")
            charge_id = f"ch_{len(self.charges) + 1:04d}"
            self.charges[charge_id] = amount_cents
            return ChargeResult(True, charge_id)

    def refund(self, charge_id: str, amount_cents: int, reference: str) -> RefundResult:
        with self._lock:
            self.calls.append(("refund", charge_id, amount_cents, reference))
            charged = self.charges.get(charge_id)
            already = self.refunded.get(charge_id, 0)
            if charged is None:
                return RefundResult(False, "", "unknown charge")
            if amount_cents <= 0 or already + amount_cents > charged:
                return RefundResult(False, "", "amount exceeds the remaining charge")
            self.refunded[charge_id] = already + amount_cents
            return RefundResult(True, f"re_{charge_id[3:]}_{len(self.calls):03d}")
