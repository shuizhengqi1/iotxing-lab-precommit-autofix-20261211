"""Entry point used by the webhook route."""

from shop.handlers import dispatch


def handle_webhook(event):
    return dispatch(event)
