import unittest

from shop.domain import rules
from shop.domain.models import CUSTOMER, OrderLine, Product, User

MAYA = User("C-1001", CUSTOMER, "Maya", "maya@example.invalid")
PRODUCTS = {
    "P-100": Product("P-100", "Portable projector", 12900, 5),
    "P-200": Product("P-200", "HDMI cable", 1500, 40),
}


def check(*lines):
    return rules.evaluate(rules.RuleContext(MAYA, lines, PRODUCTS))


class RuleTests(unittest.TestCase):
    def test_valid_order_passes(self):
        self.assertEqual(check(OrderLine("P-100", 2), OrderLine("P-200", 10)), [])

    def test_empty_order(self):
        self.assertEqual([v.rule for v in check()], ["non-empty-order"])

    def test_zero_quantity(self):
        self.assertEqual([v.rule for v in check(OrderLine("P-200", 0))], ["non-empty-order"])

    def test_unknown_product(self):
        self.assertEqual([v.product_id for v in check(OrderLine("P-999", 1))], ["P-999"])

    def test_per_order_limit_counts_repeated_lines(self):
        found = check(OrderLine("P-200", 6), OrderLine("P-200", 5))
        self.assertEqual([v.rule for v in found], ["max-units-per-order"])

    def test_limit_is_inclusive(self):
        self.assertEqual(check(OrderLine("P-200", 10)), [])

    def test_not_enough_stock(self):
        found = check(OrderLine("P-100", 6))
        self.assertEqual([v.rule for v in found], ["stock-available"])
        self.assertIn("Only 5", found[0].message)


if __name__ == "__main__":
    unittest.main()
