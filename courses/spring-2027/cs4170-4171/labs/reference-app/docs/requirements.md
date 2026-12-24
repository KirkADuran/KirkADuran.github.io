# Requirements

Each requirement has a stable number. Cite it in code comments, tests, and reviews.

## Catalog and checkout

- **R-1** Signed-in users can see each product's name, price, and available stock.
- **R-2** An order has at least one line, and every line has a quantity of at least 1.
- **R-3** A single order may contain at most 10 units of any one product.
- **R-4** Stock never goes negative. An order succeeds only if every product has enough stock when the order is placed, including when orders arrive at the same time.
- **R-5** Payment is taken once per order, after its stock is reserved. A declined payment returns the stock.
- **R-6** A failed order is final. The customer places a new order instead.
- **R-11** The price of each order line is fixed when the order is placed.

## Roles and privacy

- **R-7** Only staff can pack, ship, deliver, and restock. Staff accounts cannot place orders.
- **R-9** Customers can see only their own orders. Staff can see all orders.
- **R-10** API responses never include payment tokens, charge IDs, or email addresses.

## Fulfilment and stock

- **R-8** An order is packed after payment, shipped after packing, and delivered after shipping.
- **R-12** Restocking adds a positive quantity of an existing product.

## Planned: cancellation (SHOP-102, not yet implemented)

- **R-13** A customer can cancel their own order until it is packed. A paid order is refunded in full through the existing payment interface.
- **R-14** A cancelled order is final. It is never packed or shipped, and its stock returns to inventory.
