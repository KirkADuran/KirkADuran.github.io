"""The payment interface is frozen (docs/architecture.md). If one of these
tests fails, a change has broken the contract that other services rely on."""

import inspect
import unittest
from dataclasses import fields

from shop.payments.gateway import ChargeResult, PaymentGateway, RefundResult


def signature(method):
    return [(p.name, p.annotation) for p in inspect.signature(method).parameters.values()]


class PaymentContractTests(unittest.TestCase):
    def test_interface_has_exactly_charge_and_refund(self):
        public = sorted(name for name in vars(PaymentGateway) if not name.startswith("_"))
        self.assertEqual(public, ["charge", "refund"])

    def test_charge_signature(self):
        self.assertEqual(
            signature(PaymentGateway.charge),
            [("self", inspect.Parameter.empty), ("token", str), ("amount_cents", int), ("reference", str)],
        )
        self.assertIs(inspect.signature(PaymentGateway.charge).return_annotation, ChargeResult)

    def test_refund_signature(self):
        self.assertEqual(
            signature(PaymentGateway.refund),
            [("self", inspect.Parameter.empty), ("charge_id", str), ("amount_cents", int), ("reference", str)],
        )
        self.assertIs(inspect.signature(PaymentGateway.refund).return_annotation, RefundResult)

    def test_result_fields(self):
        self.assertEqual([f.name for f in fields(ChargeResult)], ["ok", "charge_id", "reason"])
        self.assertEqual([f.name for f in fields(RefundResult)], ["ok", "refund_id", "reason"])


if __name__ == "__main__":
    unittest.main()
