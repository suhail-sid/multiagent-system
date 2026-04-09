from order_service import is_refund_allowed


def test_refund_allowed_for_recent_date() -> None:
    assert is_refund_allowed("2026-04-01", "2026-04-20") is True


def test_refund_blocked_after_window() -> None:
    assert is_refund_allowed("2026-02-01", "2026-04-20") is False
