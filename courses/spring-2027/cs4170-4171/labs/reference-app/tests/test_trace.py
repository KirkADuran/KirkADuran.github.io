import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from shop.domain.models import OrderLine
from shop.payments.fake import FakeGateway
from shop.services import checkout
from tests.support import fresh_db, user


class TraceTests(unittest.TestCase):
    def test_transitions_are_written_when_shop_trace_is_set(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.jsonl"
            # Keep any outer SHOP_TRACE (used to collect traces from the whole suite) untouched.
            with mock.patch.dict(os.environ, {"SHOP_TRACE": str(path)}):
                conn = fresh_db()
                order = checkout.place_order(conn, FakeGateway(), user(conn, "C-1002"), [OrderLine("P-200", 1)])
            events = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(
            [(e["order"], e["from"], e["event"], e["to"]) for e in events],
            [(order.id, None, "place", "pending"), (order.id, "pending", "pay", "paid")],
        )


if __name__ == "__main__":
    unittest.main()
