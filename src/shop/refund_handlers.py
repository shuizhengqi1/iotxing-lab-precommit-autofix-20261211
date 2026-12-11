"""Refund event handlers. Importing this module registers them."""

from shop.handlers import register


@register("refund.created")
def on_refund_created(event):
    return {"refund_id": event["refund_id"], "status": "queued"}
