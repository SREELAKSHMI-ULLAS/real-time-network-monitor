import psutil


def get_network_snapshot(previous=None):
    """Return current interface counters and calculated rates in bytes/second."""
    counters = psutil.net_io_counters()
    now = {
        "bytes_sent": counters.bytes_sent,
        "bytes_recv": counters.bytes_recv,
        "packets_sent": counters.packets_sent,
        "packets_recv": counters.packets_recv,
        "download_bps": 0.0,
        "upload_bps": 0.0,
        "connection_count": 0,
    }
    if previous:
        elapsed = max(0.001, __import__("time").time() - previous["_timestamp"])
        now["download_bps"] = max(0, counters.bytes_recv - previous["bytes_recv"]) / elapsed
        now["upload_bps"] = max(0, counters.bytes_sent - previous["bytes_sent"]) / elapsed
    try:
        now["connection_count"] = len(psutil.net_connections(kind="inet"))
    except (psutil.AccessDenied, OSError):
        now["connection_count"] = 0
    now["_timestamp"] = __import__("time").time()
    return now


def get_interfaces():
    """List network interfaces and their assigned addresses."""
    stats = psutil.net_if_stats()
    addresses = psutil.net_if_addrs()
    rows = []
    for name, addr_list in addresses.items():
        ipv4, ipv6, mac = "", "", ""
        for addr in addr_list:
            if addr.family == __import__("socket").AF_INET:
                ipv4 = addr.address
            elif addr.family == __import__("socket").AF_INET6:
                ipv6 = addr.address.split("%")[0]
            elif getattr(addr.family, "name", "") == "AF_LINK" or str(addr.family) == "AddressFamily.AF_PACKET":
                mac = addr.address
        stat = stats.get(name)
        rows.append({
            "Interface": name,
            "IPv4": ipv4 or "—",
            "IPv6": ipv6 or "—",
            "MAC": mac or "—",
            "Status": "Up" if stat and stat.isup else "Down",
            "Speed (Mbps)": stat.speed if stat else 0,
        })
    return rows


def get_connections(limit=100):
    """Return a bounded list of internet connections; inaccessible entries are skipped."""
    rows = []
    try:
        for conn in psutil.net_connections(kind="inet"):
            local = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "—"
            remote = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "—"
            rows.append({
                "Protocol": "TCP" if conn.type == 1 else "UDP",
                "Local address": local,
                "Remote address": remote,
                "Status": conn.status or "—",
                "PID": conn.pid if conn.pid is not None else "—",
            })
            if len(rows) >= limit:
                break
    except (psutil.AccessDenied, OSError):
        pass
    return rows
