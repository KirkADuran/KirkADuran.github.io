"""Existing behavior that must survive the reservation release."""

import unittest

from api.order import Order, public_order
from preview import render


class OrderTests(unittest.TestCase):
    def test_public_id(self):
        order = Order("ORD-41", 2, "maya@example.invalid")
        self.assertEqual(public_order(order)["id"], order.id)

    def test_private_contact_stays_out_of_response(self):
        order = Order("ORD-42", 0, "sam@example.invalid")
        self.assertNotIn("email", public_order(order))

    def test_page_displays_safe_order_id(self):
        order = Order("A&B", 1, "lee@example.invalid")
        page = render(order)
        self.assertIn("Order A&amp;B", page)
        self.assertNotIn(order.email, page)
