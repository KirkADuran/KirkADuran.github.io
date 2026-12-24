# Payments

Checkout charges the customer through the payment gateway after the order is created.

```python
result = gateway.charge(order.customer_id, order.total)
if not result.ok:
    ...
```

To give a customer their money back, reverse the charge for the order:

```python
gateway.reverse(order.id)
```

`reverse` refunds the full amount and is safe to call twice. In tests, use `FakeGateway`, which declines the customer `C-1003`.
