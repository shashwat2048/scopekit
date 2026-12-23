from ..services import catalog
from . import serializers
from .router import route


@route("GET", r"/products")
def list_products(request):
    result = catalog.search(
        request.conn,
        request.params.get("q", ""),
        int(request.params.get("page", 1)),
        int(request.params["per_page"]) if "per_page" in request.params else None,
    )
    result["items"] = [serializers.product(item) for item in result["items"]]
    return 200, result


@route("GET", r"/products/(?P<product_id>\d+)")
def get_product(request):
    product = catalog.get_product(request.conn, int(request.args["product_id"]))
    return 200, serializers.product(product)
