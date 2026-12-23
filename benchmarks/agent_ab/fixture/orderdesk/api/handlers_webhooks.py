from ..errors import ValidationError
from ..services import webhooks
from .router import route


@route("POST", r"/webhooks/provider")
def provider_event(request):
    event = request.body
    if not event.get("id") or not isinstance(event.get("data"), dict):
        raise ValidationError("Malformed event")
    return 200, webhooks.handle(request.conn, event)
