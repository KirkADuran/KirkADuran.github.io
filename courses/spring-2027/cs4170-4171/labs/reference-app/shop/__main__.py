"""Command line: python3 -m shop {init,serve} [--db PATH] [--port N]."""

import argparse

from shop import config
from shop.api.server import serve
from shop.payments.fake import FakeGateway
from shop.persistence import db


def main() -> None:
    parser = argparse.ArgumentParser(prog="python3 -m shop", description=__doc__)
    parser.add_argument("command", choices=["init", "serve"], help="init creates and seeds the database; serve runs the shop")
    parser.add_argument("--db", default=config.DB_PATH, help="SQLite file (default: $SHOP_DB or shop.db)")
    parser.add_argument("--port", type=int, default=8040)
    args = parser.parse_args()
    if args.command == "init":
        conn = db.connect(args.db)
        db.init(conn)
        db.seed(conn)
        conn.close()
        print(f"Created {args.db} with sample users and products")
    else:
        # This module is the composition root: the one place that picks the
        # database and payment gateway the presentation layer will use.
        serve(lambda: db.connect(args.db), FakeGateway(), args.port)


if __name__ == "__main__":
    main()
