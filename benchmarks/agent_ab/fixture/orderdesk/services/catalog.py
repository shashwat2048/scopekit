"""Product lookup and search."""
from .. import config
from ..errors import NotFound, ValidationError
from ..repo import products as products_repo


def get_product(conn, product_id):
    """Return an active product. Inactive products are hidden from customers."""
    product = products_repo.get(conn, product_id)
    if product is None or not product["active"]:
        raise NotFound("Unknown product")
    return product


def search(conn, query="", page=1, per_page=None):
    per_page = min(per_page or config.PAGE_SIZE, config.MAX_PAGE_SIZE)
    if page < 1 or per_page < 1:
        raise ValidationError("page and per_page must be positive")
    rows = products_repo.search_name(conn, query, per_page, (page - 1) * per_page)
    return {
        "items": [dict(row) for row in rows],
        "total": products_repo.count_name(conn, query),
        "page": page,
        "per_page": per_page,
    }
