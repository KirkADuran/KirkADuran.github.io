import threading
import unittest

from shop.domain import states
from shop.domain.models import OrderLine
from shop.payments.fake import FakeGateway
from shop.persistence import db, repository
from shop.services import checkout
from shop.services.errors import Forbidden, PaymentFailed, RuleViolation
from tests.support import file_db, fresh_db, stock, user


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.gateway = FakeGateway()

    def test_paid_order_reserves_stock_and_charges_once(self):
        order = checkout.place_order(self.conn, self.gateway, user(self.conn, "C-1001"), [OrderLine("P-100", 2)])
        self.assertEqual(order.status, states.PAID)
        self.assertEqual(stock(self.conn, "P-100"), 3)
        self.assertEqual(self.gateway.calls, [("charge", "tok_maya", 25800, order.id)])
        self.assertEqual([e["event"] for e in repository.events_for(self.conn, order.id)], ["place", "pay"])

    def test_price_is_fixed_at_purchase(self):
        order = checkout.place_order(self.conn, self.gateway, user(self.conn, "C-1001"), [OrderLine("P-200", 1)])
        self.conn.execute("UPDATE products SET price_cents = 9999 WHERE id = 'P-200'")
        saved = repository.get_order(self.conn, order.id)
        assert saved is not None
        self.assertEqual(saved.total_cents, 1500)

    def test_declined_payment_returns_stock_and_fails_order(self):
        with self.assertRaises(PaymentFailed) as caught:
            checkout.place_order(self.conn, self.gateway, user(self.conn, "C-1003"), [OrderLine("P-300", 1)])
        self.assertEqual(caught.exception.order.status, states.FAILED)
        self.assertEqual(stock(self.conn, "P-300"), 3)
        self.assertEqual(len(self.gateway.calls), 1)

    def test_rule_violation_reserves_and_charges_nothing(self):
        with self.assertRaises(RuleViolation):
            checkout.place_order(self.conn, self.gateway, user(self.conn, "C-1001"), [OrderLine("P-200", 11)])
        self.assertEqual(stock(self.conn, "P-200"), 40)
        self.assertEqual(self.gateway.calls, [])
        self.assertEqual(repository.order_ids(self.conn), [])

    def test_staff_cannot_buy(self):
        with self.assertRaises(Forbidden):
            checkout.place_order(self.conn, self.gateway, user(self.conn, "ops-ana"), [OrderLine("P-200", 1)])


class ConcurrentCheckoutTests(unittest.TestCase):
    def test_two_buyers_cannot_both_take_the_last_unit(self):
        path, folder = file_db()
        self.addCleanup(folder.cleanup)
        setup = db.connect(path)
        setup.execute("UPDATE products SET stock = 1 WHERE id = 'P-300'")
        setup.close()
        gateway = FakeGateway()
        outcomes = []
        start = threading.Barrier(2)

        def buy(customer_id):
            conn = db.connect(path)
            try:
                start.wait()
                checkout.place_order(conn, gateway, user(conn, customer_id), [OrderLine("P-300", 1)])
                outcomes.append("paid")
            except RuleViolation:
                outcomes.append("rejected")
            finally:
                conn.close()

        threads = [threading.Thread(target=buy, args=(c,)) for c in ["C-1001", "C-1002"]]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        check = db.connect(path)
        self.addCleanup(check.close)
        self.assertEqual(sorted(outcomes), ["paid", "rejected"])
        self.assertEqual(stock(check, "P-300"), 0)


if __name__ == "__main__":
    unittest.main()
