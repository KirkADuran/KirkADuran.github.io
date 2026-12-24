import json
import unittest

from shop.api.handlers import Api
from shop.payments.fake import FakeGateway
from tests.support import fresh_db


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.api = Api(fresh_db(), FakeGateway())

    def buy(self, user_id, product_id="P-200", quantity=1):
        return self.api.handle("POST", "/orders", user_id, {"lines": [{"product_id": product_id, "quantity": quantity}]})

    def test_anyone_signed_in_sees_products(self):
        status, body = self.api.handle("GET", "/products", "C-1002")
        self.assertEqual(status, 200)
        self.assertEqual([p["id"] for p in body["products"]], ["P-100", "P-200", "P-300", "P-400"])

    def test_unknown_user_is_rejected(self):
        self.assertEqual(self.api.handle("GET", "/products", None)[0], 401)
        self.assertEqual(self.api.handle("GET", "/products", "nobody")[0], 401)

    def test_place_and_read_an_order(self):
        status, order = self.buy("C-1001", quantity=2)
        self.assertEqual((status, order["status"], order["total_cents"]), (201, "paid", 3000))
        self.assertEqual(self.api.handle("GET", f"/orders/{order['id']}", "C-1001")[1], order)

    def test_rule_violation_explains_itself(self):
        status, body = self.buy("C-1001", quantity=11)
        self.assertEqual(status, 422)
        self.assertEqual(body["violations"][0]["rule"], "max-units-per-order")

    def test_declined_payment(self):
        status, body = self.buy("C-1003")
        self.assertEqual((status, body["order"]["status"]), (402, "failed"))

    def test_customers_cannot_see_each_others_orders(self):
        _, order = self.buy("C-1001")
        self.assertEqual(self.api.handle("GET", f"/orders/{order['id']}", "C-1002")[0], 404)
        self.assertEqual(self.api.handle("GET", "/orders", "C-1002")[1], {"orders": []})
        self.assertEqual(self.api.handle("GET", f"/orders/{order['id']}", "ops-ana")[0], 200)

    def test_fulfilment_is_staff_only(self):
        _, order = self.buy("C-1001")
        self.assertEqual(self.api.handle("POST", f"/orders/{order['id']}/pack", "C-1001")[0], 403)
        self.assertEqual(self.api.handle("POST", f"/orders/{order['id']}/ship", "ops-ana")[0], 409)
        self.assertEqual(self.api.handle("POST", f"/orders/{order['id']}/pack", "ops-ana")[1]["status"], "packed")

    def test_bad_input(self):
        self.assertEqual(self.api.handle("POST", "/orders", "C-1001", {"lines": "P-200"})[0], 400)
        self.assertEqual(self.api.handle("POST", "/products/P-200/restock", "ops-ana", {"quantity": "5"})[0], 400)
        self.assertEqual(self.api.handle("DELETE", "/orders", "C-1001")[0], 404)

    def test_responses_hold_no_private_fields(self):
        _, order = self.buy("C-1001")
        everything = json.dumps([order, self.api.handle("GET", "/orders", "ops-ana")[1]])
        for private in ["maya@example.invalid", "tok_maya", "ch_"]:
            self.assertNotIn(private, everything)


if __name__ == "__main__":
    unittest.main()
