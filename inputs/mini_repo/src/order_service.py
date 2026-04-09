from datetime import datetime


def is_refund_allowed(event_date_str: str, request_date_str: str) -> bool:
    """Intentional bug: strict parser rejects ISO-8601 datetime strings from upstream."""
    event_date = datetime.strptime(event_date_str, "%Y-%m-%d").date()
    request_date = datetime.strptime(request_date_str, "%Y-%m-%d").date()
    return (request_date - event_date).days <= 30
