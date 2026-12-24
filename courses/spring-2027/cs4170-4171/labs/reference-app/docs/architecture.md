# Architecture

## Layers

| Layer | Packages | May import |
| --- | --- | --- |
| Presentation | `shop.api`, `shop.web` | Services, domain |
| Services | `shop.services` | Domain, infrastructure |
| Domain | `shop.domain` | Nothing else in `shop` except `shop.config` |
| Infrastructure | `shop.persistence`, `shop.payments`, `shop.observability` | Domain |

`shop/__main__.py` is the composition root. It is the only module outside the services that chooses a database or a payment gateway.

**Why.** Presentation code that reaches into storage skips the rules and the transaction that protect stock (R-4) and privacy (R-9, R-10). A domain that queries the database cannot be tested without one, and its rules would read stock outside checkout's transaction.

## Transactions

`db.transaction()` opens a `BEGIN IMMEDIATE` transaction. Checkout evaluates the rules and reserves stock inside one transaction, then charges outside it, then records the result in a second transaction. Any check that depends on what is already in the database, such as stock, must run inside the first transaction, or two simultaneous orders can both pass it.

## Order rules

`shop/domain/rules.py` lists the rules checkout applies. A rule is a small class with a `check(context)` method and sees only the `RuleContext` that checkout builds. To give a rule more information, add a field to `RuleContext` and fill it in `checkout.place_order` inside the transaction.

## Payment interface

`shop/payments/gateway.py` defines `PaymentGateway` with `charge` and `refund`. Other services depend on it, so it is frozen: `tests/test_payment_contract.py` pins its methods and signatures. Work that seems to need a new payment method or parameter has to be done on this side of the interface instead.

## Status changes

All status changes go through `shop/services/lifecycle.advance()`, which applies the transition table, updates the order, and records the event. Do not set `orders.status` directly.
