def evaluate_alerts(snapshot, ping_result, latency_threshold_ms=150, packet_loss_threshold=20):
    """Create simple, configurable network-health warnings."""
    alerts = []
    latency = ping_result.get("latency_ms")
    if not ping_result.get("reachable"):
        alerts.append("Connectivity check failed. Check the target or network connection.")
    if latency is not None and latency > latency_threshold_ms:
        alerts.append(f"High latency detected: {latency:.1f} ms (threshold: {latency_threshold_ms} ms).")
    loss = ping_result.get("packet_loss", 0)
    if loss >= packet_loss_threshold and loss < 100:
        alerts.append(f"Packet loss is elevated: {loss:.0f}%.")
    return alerts
