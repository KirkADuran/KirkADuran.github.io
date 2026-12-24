# API

Every request needs an `X-Shop-User` header naming a sample user. Bodies and responses are JSON.

| Method and path | Who | Body | Success | Errors |
| --- | --- | --- | --- | --- |
| `GET /products` | Anyone signed in | | 200 `{"products": [...]}` | |
| `POST /orders` | Customers | `{"lines": [{"product_id", "quantity"}]}` | 201 order | 400 bad body, 402 declined (order is `failed`), 403 staff, 422 rule violations |
| `GET /orders` | Anyone signed in | | 200 `{"orders": [...]}`, own orders only for customers | |
| `GET /orders/{id}` | Owner or staff | | 200 order | 404 missing or not yours |
| `POST /orders/{id}/pack`, `/ship`, `/deliver` | Staff | | 200 order | 403, 404, 409 wrong state |
| `POST /products/{id}/restock` | Staff | `{"quantity"}` | 200 product | 400, 403, 404 |
| `GET /` | | | The shop page | |

An order is `{"id", "status", "lines": [{"product_id", "quantity", "unit_price_cents"}], "total_cents"}`. A 422 response lists `violations`, each with `rule`, `product_id`, and `message`. Missing or unknown users get 401.
