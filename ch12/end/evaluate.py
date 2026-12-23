"""Compare independently predicted rows with the two public views.
Book: Chapter 12, section 12.3
Run: python lab.py test all
"""
# region: check
def check_outputs(expected_ready, expected_waiting, cli,
                  board_ready, board_waiting):
    """Return the names of failing columns in presentation order."""
    return [name for name, actual, expected in (
        ("cli", cli, expected_ready),
        ("board-ready", board_ready, expected_ready),
        ("board-waiting", board_waiting, expected_waiting),
    ) if list(actual) != list(expected)]
# endregion


# region: decision
def record_decision(source, request_id, approved):
    """Create an audit row. Recording a decision grants no authority."""
    valid_id = isinstance(request_id, str) and request_id.strip()
    if source not in ("history", "local", "live") or not valid_id:
        raise ValueError("Invalid provenance")
    if type(approved) is not bool:
        raise ValueError("Explicit decision required")
    return dict(source=source, request_id=request_id, approved=approved)
# endregion
