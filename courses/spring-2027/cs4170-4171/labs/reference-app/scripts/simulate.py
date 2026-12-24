"""Run a scripted day of shop traffic and write the execution trace.

    python3 scripts/simulate.py --trace traces/day.jsonl

Uses a fresh temporary database and the fake gateway every time, so the same
code produces the same sequence of transitions (timestamps differ). Add a
scenario here when you add behavior you want the trace to cover.
"""

import argparse
import os
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shop.domain.models import OrderLine, User  # noqa: E402
from shop.payments.fake import FakeGateway  # noqa: E402
from shop.persistence import db, repository  # noqa: E402
from shop.services import catalog, checkout, fulfilment  # noqa: E402
from shop.services.errors import PaymentFailed, RuleViolation  # noqa: E402


def who(conn, user_id: str) -> User:
    found = repository.get_user(conn, user_id)
    assert found is not None
    return found


def run(path: str) -> None:
    gateway = FakeGateway()
    conn = db.connect(path)
    staff = who(conn, "ops-ana")

    # A purchase that goes all the way to delivery.
    order = checkout.place_order(conn, gateway, who(conn, "C-1001"), [OrderLine("P-100", 1), OrderLine("P-200", 2)])
    for step in (fulfilment.pack, fulfilment.ship, fulfilment.deliver):
        step(conn, staff, order.id)

    # A declined card.
    try:
        checkout.place_order(conn, gateway, who(conn, "C-1003"), [OrderLine("P-200", 1)])
    except PaymentFailed:
        pass

    # Too many units, then a paid order left waiting in the warehouse.
    try:
        checkout.place_order(conn, gateway, who(conn, "C-1002"), [OrderLine("P-200", 12)])
    except RuleViolation:
        pass
    waiting = checkout.place_order(conn, gateway, who(conn, "C-1002"), [OrderLine("P-400", 2)])
    fulfilment.pack(conn, staff, waiting.id)

    # Two customers race for the last projector screen.
    conn.execute("UPDATE products SET stock = 1 WHERE id = 'P-300'")

    def buy(customer_id: str) -> None:
        own = db.connect(path)
        try:
            checkout.place_order(own, gateway, who(own, customer_id), [OrderLine("P-300", 1)])
        except RuleViolation:
            pass
        finally:
            own.close()

    racers = [threading.Thread(target=buy, args=(c,)) for c in ("C-1001", "C-1002")]
    for thread in racers:
        thread.start()
    for thread in racers:
        thread.join()

    catalog.restock(conn, staff, "P-300", 4)
    conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--trace", required=True, help="JSON Lines file to write (replaced if it exists)")
    args = parser.parse_args()
    trace_path = Path(args.trace)
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    trace_path.write_text("")
    os.environ["SHOP_TRACE"] = str(trace_path.resolve())
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "shop.db")
        conn = db.connect(path)
        db.init(conn)
        db.seed(conn)
        conn.close()
        run(path)
    count = len(trace_path.read_text().splitlines())
    print(f"Wrote {count} transitions to {trace_path}")


if __name__ == "__main__":
    main()
