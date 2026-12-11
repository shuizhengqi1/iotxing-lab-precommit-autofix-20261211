from shop import chargeback_handlers
from shop.handlers import HANDLERS


def test_chargeback_handler_is_registered():
    assert "chargeback.opened" in HANDLERS
    result = chargeback_handlers.on_chargeback_opened(
        {"type": "chargeback.opened", "chargeback_id": "cb_7"}
    )
    assert result == {"chargeback_id": "cb_7", "status": "review"}
