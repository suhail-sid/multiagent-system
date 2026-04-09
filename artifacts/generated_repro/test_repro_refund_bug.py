from order_service import is_refund_allowed


def test_refund_allows_iso8601_event_date():
    """Expected behavior: service accepts ISO-8601 event date emitted by upstream."""
    assert is_refund_allowed("2026-04-01T00:00:00Z", "2026-04-10") is True
