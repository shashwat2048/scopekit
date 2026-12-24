# App store notifications

The store sends JSON such as `{"id": "n_1", "type": "pack.purchased", "data": {...}}`.

| Type | Data |
| --- | --- |
| `pack.purchased` | `purchase_id`, `member_id`, `credits` |
| `gift.redeemed` | `gift_id`, `member_id`, `credits` |

Delivery is at least once. If we do not answer in time the store sends the notification again. After an outage it may replay old activity as new notifications, which have a new `id` and the original `purchase_id` or `gift_id`. An error from us means the store will retry later.
