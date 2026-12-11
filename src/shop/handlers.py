"""Registry of payment event handlers."""

HANDLERS = {}


def register(event_type):
    def deco(fn):
        HANDLERS[event_type] = fn
        return fn
    return deco


def dispatch(event):
    handler = HANDLERS.get(event["type"])
    if handler is None:
        raise LookupError(f"no handler for {event['type']}")
    return handler(event)
