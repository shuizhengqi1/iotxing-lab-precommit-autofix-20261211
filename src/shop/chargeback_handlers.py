"""Chargeback event handlers. Importing this module registers them."""

from shop.handlers import register


@register("chargeback.opened")
def on_chargeback_opened(event):
    return {"chargeback_id": event["chargeback_id"], "status": "review"}
