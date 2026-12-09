# NetPulse — Real-Time Network Monitoring Dashboard

A Python dashboard for observing the network activity of the machine running the app. It displays bandwidth rates, cumulative traffic, interface details, connectivity checks, active connections, alerts, and CSV exports.

## Features

- Live upload/download rates calculated from operating-system network byte counters.
- Total bytes sent and received.
- Host connectivity checks using the operating system's `ping` command.
- Approximate ping latency and packet-loss reporting.
- Network interface addresses and link status.
- Active TCP/UDP connection table (visibility depends on operating-system permissions).
- Threshold-based health warnings.
- CSV exports for connection data and recent samples.
- Modular code and basic automated tests.

## Run in GitHub Codespaces

1. Create a public GitHub repository named `real-time-network-monitor`.
2. Open the repository in Codespaces.
3. Upload/extract this project into the repository, or copy its files into the Codespaces workspace.
4. In the terminal:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0
```

5. When Codespaces asks, open port **8501** in the browser.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Run tests

```bash
pytest -q
```

## Important notes

- The app monitors the environment in which Streamlit runs. When run in GitHub Codespaces, it monitors the Codespace container/network namespace, **not your personal Windows laptop's Wi-Fi adapter**.
- For local-machine monitoring, run the app locally.
- Some operating systems restrict access to process-level network connections. The dashboard handles permission errors and may show fewer connections.
- Ping availability and output formats vary by operating system and container. Some hosted environments block ICMP; a failed ping does not necessarily mean the internet is unavailable.
- Bandwidth rates are calculated between refreshes from cumulative interface counters. They are not per-application traffic measurements.
- Use connectivity tests only against hosts you are authorized to test. This project does not scan ports or inspect other people's traffic.

## Tech stack

Python · Streamlit · psutil · Plotly · Pandas · pytest
