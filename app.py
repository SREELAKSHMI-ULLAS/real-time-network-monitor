import time
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_autorefresh import st_autorefresh

from modules.network_stats import get_network_snapshot, get_interfaces, get_connections
from modules.connectivity import ping_host
from modules.alerts import evaluate_alerts
from utils.helpers import format_bytes, format_speed

st.set_page_config(page_title="NetPulse | Network Monitor", page_icon="📡", layout="wide")

st.markdown("""
<style>
    .stApp {background: #0b1220;}
    [data-testid="stSidebar"] {background: #111c2e;}
    .main .block-container {padding-top: 1.5rem; max-width: 1500px;}
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg,#15243a,#101b2d);
        border: 1px solid #263a55; padding: 16px; border-radius: 13px;
    }
    .hero {padding: 18px 22px; border: 1px solid #263a55; border-radius: 16px;
           background: linear-gradient(110deg,#13243a,#101827); margin-bottom: 18px;}
    .muted {color:#9fb0c7;}
    .status-pill {display:inline-block;padding:5px 10px;border-radius:20px;
        background:#123b35;color:#69e0bd;font-size:13px;font-weight:600;}
    div[data-testid="stDataFrame"] {border:1px solid #263a55;border-radius:10px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div style="font-size:13px;letter-spacing:2px;color:#73b7ff;font-weight:700;">NETPULSE / NETWORK OPERATIONS</div>
  <h1 style="margin:5px 0 2px;color:#f1f5fb;">Real-Time Network Monitor</h1>
  <div class="muted">Live bandwidth • connectivity • interfaces • active connections</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Monitor settings")
    refresh_seconds = st.slider("Refresh interval (seconds)", 1, 10, 2)
    host = st.text_input("Connectivity test host", value="1.1.1.1",
                         help="Enter a hostname or IP address you are authorized to test.")
    ping_count = st.slider("Ping samples", 1, 5, 3)
    show_connections = st.checkbox("Show active connections", value=True)
    st.caption("This app monitors the machine running Streamlit. Run it locally or in Codespaces to monitor that environment.")
    st.divider()
    st.caption("NetPulse • Python + psutil + Streamlit")

st_autorefresh(interval=refresh_seconds * 1000, key="netpulse_refresh")

if "previous_snapshot" not in st.session_state:
    st.session_state.previous_snapshot = None
if "history" not in st.session_state:
    st.session_state.history = []

snapshot = get_network_snapshot(st.session_state.previous_snapshot)
st.session_state.previous_snapshot = snapshot

ping_result = ping_host(host.strip(), count=ping_count) if host.strip() else {
    "reachable": False, "latency_ms": None, "packet_loss": 100.0, "message": "Enter a host"
}
alerts = evaluate_alerts(snapshot, ping_result)

# Keep a bounded history for the charts.
now = time.strftime("%H:%M:%S")
st.session_state.history.append({
    "time": now,
    "download": snapshot["download_bps"] / 1_000_000,
    "upload": snapshot["upload_bps"] / 1_000_000,
    "latency": ping_result["latency_ms"] if ping_result["latency_ms"] is not None else 0,
})
st.session_state.history = st.session_state.history[-60:]
history_df = pd.DataFrame(st.session_state.history)

status_text = "ONLINE" if ping_result["reachable"] else "UNREACHABLE"
status_color = "#69e0bd" if ping_result["reachable"] else "#ff8585"
st.markdown(
    f'<span class="status-pill" style="color:{status_color};background:#17283a;">● {status_text}</span>'
    f' <span class="muted"> Test target: {host or "not configured"} · Updated {now}</span>',
    unsafe_allow_html=True
)
st.write("")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Download speed", format_speed(snapshot["download_bps"]))
c2.metric("Upload speed", format_speed(snapshot["upload_bps"]))
c3.metric("Ping latency", f'{ping_result["latency_ms"]:.1f} ms' if ping_result["latency_ms"] is not None else "—")
c4.metric("Packet loss", f'{ping_result["packet_loss"]:.0f}%')

c5, c6, c7, c8 = st.columns(4)
c5.metric("Data received", format_bytes(snapshot["bytes_recv"]))
c6.metric("Data sent", format_bytes(snapshot["bytes_sent"]))
c7.metric("Active connections", str(snapshot["connection_count"]))
c8.metric("Network interfaces", str(len(get_interfaces())))

left, right = st.columns([1.6, 1])
with left:
    st.subheader("📈 Live bandwidth")
    if not history_df.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=history_df["time"], y=history_df["download"],
                                 name="Download", mode="lines", fill="tozeroy",
                                 line=dict(color="#42a5f5", width=2)))
        fig.add_trace(go.Scatter(x=history_df["time"], y=history_df["upload"],
                                 name="Upload", mode="lines",
                                 line=dict(color="#31d0aa", width=2)))
        fig.update_layout(
            template="plotly_dark", height=330, margin=dict(l=10,r=10,t=25,b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Mbps", xaxis_title="", legend=dict(orientation="h", y=1.12),
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Collecting network samples…")

with right:
    st.subheader("🩺 Network health")
    if alerts:
        for alert in alerts:
            st.warning(alert)
    else:
        st.success("No threshold alerts detected.")
    st.markdown(f"**Connectivity:** {'Reachable' if ping_result['reachable'] else 'Not reachable'}")
    st.markdown(f"**Test result:** {ping_result['message']}")
    st.markdown(f"**Packet loss:** {ping_result['packet_loss']:.0f}%")

st.divider()
st.subheader("🌐 Network interfaces")
interfaces = get_interfaces()
if interfaces:
    st.dataframe(pd.DataFrame(interfaces), use_container_width=True, hide_index=True)
else:
    st.info("No network interfaces were returned by the operating system.")

if show_connections:
    st.subheader("🔌 Active network connections")
    connections = get_connections()
    if connections:
        conn_df = pd.DataFrame(connections)
        st.dataframe(conn_df, use_container_width=True, hide_index=True)
        csv = conn_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export connections as CSV", csv,
                           file_name="network_connections.csv", mime="text/csv")
    else:
        st.info("No connections returned. Some operating systems require elevated permissions to view every process connection.")

st.subheader("🧾 Recent monitoring samples")
if not history_df.empty:
    st.dataframe(history_df.iloc[::-1], use_container_width=True, hide_index=True)
    st.download_button("⬇️ Export monitoring history", history_df.to_csv(index=False).encode("utf-8"),
                       file_name="network_history.csv", mime="text/csv")

st.caption("Note: bandwidth values are measured from interface byte counters between refreshes. Ping and connection visibility depend on the host environment and operating-system permissions.")
