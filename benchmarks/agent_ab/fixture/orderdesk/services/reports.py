"""Numbers for the back office."""
from ..repo import orders as orders_repo
from . import pricing


def daily_summary(conn):
    rows = orders_repo.totals_by_status(conn)
    return {
        "by_status": {row["status"]: {"orders": row["orders"], "total_cents": row["total_cents"]}
                      for row in rows},
        "paid_total": pricing.format_money(
            sum(row["total_cents"] for row in rows if row["status"] == "paid")),
    }
