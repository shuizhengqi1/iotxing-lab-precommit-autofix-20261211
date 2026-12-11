from shop.api import handle_webhook


def test_refund_created_is_dispatched():
    result = handle_webhook({"type": "refund.created", "refund_id": "rf_1001"})
    assert result == {"refund_id": "rf_1001", "status": "queued"}
