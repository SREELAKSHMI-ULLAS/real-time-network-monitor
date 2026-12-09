from modules.network_stats import get_network_snapshot, get_interfaces


def test_snapshot_has_expected_fields():
    result = get_network_snapshot()
    for key in ("bytes_sent", "bytes_recv", "download_bps", "upload_bps", "connection_count"):
        assert key in result
        assert result[key] >= 0


def test_interfaces_is_a_list():
    assert isinstance(get_interfaces(), list)
