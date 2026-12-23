# Payment-provider webhooks

The provider posts events to `POST /webhooks/provider`.

```json
{"id": "evt_1", "type": "payment.succeeded",
 "data": {"payment_id": "pay_9", "purpose": "wallet_topup", "customer_id": 1, "amount_cents": 2500}}
```

`purpose` is `wallet_topup` (store credit bought by a customer) or `order` (payment for
`data.order_id`).

## Delivery semantics

- Delivery is at least once. Any response other than 200 makes the provider deliver the
  same event again later, with the same event `id`, until it gets a 200.
- After a provider-side timeout the provider can also announce the same payment again
  under a new event `id`. `data.payment_id` is the stable identity of the money movement.
- Events can arrive early. A top-up can be delivered before the signup worker has committed
  the customer row. That delivery fails and the provider retries it later.
