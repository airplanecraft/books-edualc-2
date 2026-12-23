"""Compare independently predicted rows with the two public views.
Book: Chapter 12, section 12.3
Run: python lab.py test all
"""
# region: check
def check_outputs(expected_ready, expected_waiting, cli,
                  board_ready, board_waiting):
    """Return the names of failing columns in presentation order."""
    raise NotImplementedError("Implement this operation")
# endregion


# region: decision
def record_decision(source, request_id, approved):
    """Create an audit row. Recording a decision grants no authority."""
    raise NotImplementedError("Implement this operation")
# endregion
