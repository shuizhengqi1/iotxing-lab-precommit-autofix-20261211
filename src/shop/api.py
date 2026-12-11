"""Entry point used by the webhook route."""

from shop import refund_handlers  # noqa: F401  (registers refund handlers)
from shop.handlers import dispatch


def handle_webhook(event):
    return dispatch(event)
