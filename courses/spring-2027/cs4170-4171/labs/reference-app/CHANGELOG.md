# Changelog

## Unreleased

## 0.6.0

- Checkout now evaluates the order rules and reserves stock inside one `BEGIN IMMEDIATE` transaction. Before this, two customers could both buy the last projector screen.
- Every status change goes through `shop/services/lifecycle.advance()` and is recorded in the `order_events` table. Set `SHOP_TRACE` to also write each transition to a JSON Lines file.
- Added `scripts/simulate.py`.

## 0.5.0

- Moved order validation out of the API handlers and into `shop/domain/rules.py`. Rules receive a `RuleContext` built by checkout and no longer query the database. `validate_order()` in `shop/api/handlers.py` is gone.
- Presentation code (`shop/api`, `shop/web`) may no longer import `shop.persistence` or `shop.payments`. `shop/__main__.py` wires the server to the database and gateway.

## 0.4.0

- Removed `run_tests.py`. Run `python3 -m unittest` from the project root.
- Staff accounts can no longer place orders.
- The server's default port is now 8040.

## 0.3.0

- New payment interface: `charge(token, amount_cents, reference)` replaces `charge(customer_id, amount)`, and `refund(charge_id, amount_cents, reference)` replaces `reverse(order_id)`. Amounts are integer cents.
- Payment tokens moved off `User`. Read them with `repository.payment_token_for()`.
- The payment interface is now frozen. `tests/test_payment_contract.py` pins it.

## 0.2.0

- Fulfilment: staff can pack, ship, and deliver paid orders.

## 0.1.0

- Catalog, checkout, and order history.
