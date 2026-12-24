import unittest

from shop.services import catalog
from shop.services.errors import Forbidden, NotFound
from tests.support import fresh_db, user


class RestockTests(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.staff = user(self.conn, "ops-ana")

    def test_restock_adds_stock(self):
        self.assertEqual(catalog.restock(self.conn, self.staff, "P-300", 7).stock, 10)

    def test_quantity_must_be_positive(self):
        for quantity in [0, -2]:
            with self.assertRaises(ValueError):
                catalog.restock(self.conn, self.staff, "P-300", quantity)

    def test_large_restock_is_rejected(self):
        self.assertEqual(catalog.restock(self.conn, self.staff, "P-200", 500).stock, 540)
        with self.assertRaises(ValueError):
            catalog.restock(self.conn, self.staff, "P-200", 501)

    def test_unknown_product(self):
        with self.assertRaises(NotFound):
            catalog.restock(self.conn, self.staff, "P-999", 1)

    def test_customers_cannot_restock(self):
        with self.assertRaises(Forbidden):
            catalog.restock(self.conn, user(self.conn, "C-1001"), "P-300", 1)


if __name__ == "__main__":
    unittest.main()
