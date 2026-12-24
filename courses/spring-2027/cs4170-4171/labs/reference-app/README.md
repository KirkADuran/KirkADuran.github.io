# Reference shop

The shared reference application for the [CSC 4170/4171 labs](../README.md). It sells a few products to synthetic customers through a JSON API and a web page, and stores everything in SQLite. Copy this folder into your factory repository as `reference-app/` before Lab 2.

It needs Python 3.9 or newer and nothing else. No package installs, network, or real payment provider.

```sh
python3 -m unittest                      # run the tests
python3 -m shop init --db shop.db        # create and seed a database
python3 -m shop serve --db shop.db       # http://127.0.0.1:8040/
python3 scripts/simulate.py --trace traces/day.jsonl
```

Requests identify their user with an `X-Shop-User` header. The sample users are customers `C-1001` (Maya), `C-1002` (Sam), and `C-1003` (Lee, whose card is always declined), and staff member `ops-ana`.

```sh
curl -s -H 'X-Shop-User: C-1001' http://127.0.0.1:8040/products
curl -s -X POST -H 'X-Shop-User: C-1001' -d '{"lines": [{"product_id": "P-100", "quantity": 1}]}' http://127.0.0.1:8040/orders
```

## Layout

| Path | Layer | Holds |
| --- | --- | --- |
| `shop/api/`, `shop/web/` | Presentation | HTTP handlers, the server, the shop page |
| `shop/services/` | Services | Checkout, orders, fulfilment, catalog, users, the lifecycle helper |
| `shop/domain/` | Domain | Records, the order state machine, order rules |
| `shop/persistence/`, `shop/payments/`, `shop/observability/` | Infrastructure | SQLite access, the payment interface, trace output |
| `shop/__main__.py` | Composition root | Chooses the database and payment gateway |
| `tests/` | | One test module per service, plus the API and payment contract |
| `scripts/simulate.py` | | A scripted day of traffic that writes an execution trace |

Presentation calls services. Services use the domain and infrastructure. The domain imports nothing else from `shop` except `shop.config`. [docs/architecture.md](docs/architecture.md) explains the rules and why they exist.

## Documentation

- [Requirements](docs/requirements.md), numbered R-1 onward
- [Order lifecycle](docs/order-lifecycle.md)
- [Architecture](docs/architecture.md)
- [API](docs/api.md)
- [Payments](docs/payments.md)
- [Contributing](docs/contributing.md)
- [Changelog](CHANGELOG.md)

As in most codebases, not every document has kept up with the code. When two sources disagree, check the code, the tests, and the changelog.

## Execution traces

Set `SHOP_TRACE` to a file path and every order transition is appended to it as one JSON line: `order`, `from`, `event`, `to`, `actor`, `at`. The first event of an order has `"from": null` and `"event": "place"`. The same transitions are stored in the `order_events` table.

```sh
SHOP_TRACE=traces/tests.jsonl python3 -m unittest
```
