import platform
import re
import subprocess
import time


def ping_host(host, count=3, timeout=2):
    """Ping a host and parse average latency. Uses OS ping; no port scanning."""
    if not host:
        return {"reachable": False, "latency_ms": None, "packet_loss": 100.0, "message": "No host supplied"}
    # Basic input guard: hostnames, IPv4 and IPv6 literals only.
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,253}", host):
        return {"reachable": False, "latency_ms": None, "packet_loss": 100.0, "message": "Invalid host format"}
    system = platform.system().lower()
    if system == "windows":
        command = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
    else:
        command = ["ping", "-c", str(count), "-W", str(timeout), host]
    started = time.perf_counter()
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=count * timeout + 3, check=False)
        output = (result.stdout or "") + (result.stderr or "")
        elapsed_ms = (time.perf_counter() - started) * 1000
        latency_match = re.search(r"(?:time[=<]|time=)(\d+(?:\.\d+)?)\s*ms", output, re.I)
        loss_match = re.search(r"(\d+(?:\.\d+)?)%\s*packet loss", output, re.I)
        if not loss_match:
            loss_match = re.search(r"\((\d+(?:\.\d+)?)%\s*loss\)", output, re.I)
        loss = float(loss_match.group(1)) if loss_match else (0.0 if result.returncode == 0 else 100.0)
        latency = float(latency_match.group(1)) if latency_match else (elapsed_ms / max(count, 1) if result.returncode == 0 else None)
        reachable = result.returncode == 0 and loss < 100
        message = "Ping successful" if reachable else "Host did not respond"
        return {"reachable": reachable, "latency_ms": latency,
                "packet_loss": loss, "message": message}
    except FileNotFoundError:
        return {"reachable": False, "latency_ms": None, "packet_loss": 100.0,
                "message": "Ping utility is unavailable in this environment"}
    except subprocess.TimeoutExpired:
        return {"reachable": False, "latency_ms": None, "packet_loss": 100.0,
                "message": "Ping timed out"}
    except OSError as exc:
        return {"reachable": False, "latency_ms": None, "packet_loss": 100.0,
                "message": f"Ping error: {exc}"}
