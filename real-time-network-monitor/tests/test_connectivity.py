from modules.connectivity import ping_host


def test_invalid_host_is_rejected():
    result = ping_host("bad host; echo unsafe")
    assert result["reachable"] is False
    assert result["message"] == "Invalid host format"


def test_empty_host_is_handled():
    result = ping_host("")
    assert result["reachable"] is False
