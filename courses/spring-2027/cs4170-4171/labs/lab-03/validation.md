# Adding an order check

All order validation lives in `validate_order()` in `shop/api/handlers.py`. It runs before checkout, so a rejected order never reaches the payment gateway.

To add a check, add a block to `validate_order()` and append a message to `errors`. Look up whatever you need through the repository. Here is the per-order limit:

```python
from shop.persistence import repository


def validate_order(conn, user, lines):
    errors = []
    for line in lines:
        if line.quantity > 10:
            errors.append(f"At most 10 units of {line.product_id} per order")
        if repository.get_product(conn, line.product_id) is None:
            errors.append(f"No product {line.product_id}")
    return errors
```

A check that depends on what the customer bought before can load their orders in the same place:

```python
    past_orders = repository.orders_for_customer(conn, user.id)
```

If `validate_order()` returns any errors, the handler responds with 400 and lists them.
