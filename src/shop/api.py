"""Entry point used by the webhook route."""

from shop import chargeback_handlers  # noqa: F401  (registers chargeback handlers)
from shop.handlers import dispatch


def handle_webhook(event):
    return dispatch(event)
