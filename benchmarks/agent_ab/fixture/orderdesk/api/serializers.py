"""Shapes returned to API clients."""


def product(row):
    return {"id": row["id"], "sku": row["sku"], "name": row["name"],
            "description": row["description"], "price_cents": row["price_cents"]}


def order(row, items):
    return {
        "id": row["id"],
        "customer_id": row["customer_id"],
        "status": row["status"],
        "subtotal_cents": row["subtotal_cents"],
        "discount_cents": row["discount_cents"],
        "tax_cents": row["tax_cents"],
        "total_cents": row["total_cents"],
        "coupon": row["coupon"],
        "items": [{"product_id": item["product_id"], "qty": item["qty"],
                   "unit_price_cents": item["unit_price_cents"]} for item in items],
    }


def payment(row):
    return {"id": row["id"], "order_id": row["order_id"], "amount_cents": row["amount_cents"],
            "status": row["status"], "refunded_cents": row["refunded_cents"]}


def wallet(customer_id, balance_cents, entries):
    return {
        "customer_id": customer_id,
        "balance_cents": balance_cents,
        "entries": [{"amount_cents": entry["amount_cents"], "reason": entry["reason"],
                     "ref": entry["ref"]} for entry in entries],
    }
