import unittest

from shop.domain import states
from shop.domain.models import OrderLine
from shop.payments.fake import FakeGateway
from shop.persistence import repository
from shop.services import checkout, fulfilment
from shop.services.errors import Forbidden
from tests.support import fresh_db, user


class FulfilmentTests(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.staff = user(self.conn, "ops-ana")
        self.order = checkout.place_order(self.conn, FakeGateway(), user(self.conn, "C-1001"), [OrderLine("P-200", 1)])

    def test_staff_moves_an_order_to_delivered(self):
        fulfilment.pack(self.conn, self.staff, self.order.id)
        fulfilment.ship(self.conn, self.staff, self.order.id)
        done = fulfilment.deliver(self.conn, self.staff, self.order.id)
        self.assertEqual(done.status, states.DELIVERED)
        actors = [e["actor"] for e in repository.events_for(self.conn, self.order.id)]
        self.assertEqual(actors, ["C-1001", "payments", "ops-ana", "ops-ana", "ops-ana"])

    def test_customer_cannot_pack(self):
        with self.assertRaises(Forbidden):
            fulfilment.pack(self.conn, user(self.conn, "C-1001"), self.order.id)

    def test_cannot_ship_unpacked_order(self):
        with self.assertRaises(states.IllegalTransition):
            fulfilment.ship(self.conn, self.staff, self.order.id)
        saved = repository.get_order(self.conn, self.order.id)
        assert saved is not None
        self.assertEqual(saved.status, states.PAID)


if __name__ == "__main__":
    unittest.main()
