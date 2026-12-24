# Order lifecycle

`shop/domain/states.py` holds the transition table. This page describes the same lifecycle for people.

| State | Meaning | Leaves by |
| --- | --- | --- |
| `pending` | Stock is reserved and payment has not been confirmed. | `pay` → `paid`, `decline` → `failed` |
| `paid` | The customer has been charged once. | `pack` → `packed` |
| `failed` | Payment was declined and the stock returned. Final (R-6). | |
| `packed` | The warehouse has packed the order. | `ship` → `shipped` |
| `shipped` | The parcel has left the warehouse. | `deliver` → `delivered` |
| `delivered` | The customer has the parcel. Final. | |

```mermaid
stateDiagram-v2
    [*] --> pending: place
    pending --> paid: pay
    pending --> failed: decline
    paid --> packed: pack
    packed --> shipped: ship
    shipped --> delivered: deliver
    failed --> [*]
    delivered --> [*]
```

Checkout performs `place`, `pay`, and `decline`, recorded with the actor `payments` for the last two. Staff perform `pack`, `ship`, and `deliver` (R-7, R-8). Every transition is written to `order_events`, and to the `SHOP_TRACE` file when it is set.

**Planned.** SHOP-102 adds a `cancelled` state reachable before packing (R-13, R-14).
