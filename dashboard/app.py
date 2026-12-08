
import json
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_autorefresh import st_autorefresh


# =====================================================
# CONFIGURATION
# =====================================================

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"

RF_FILE = REPORTS / "rf_detection_report.json"
ACOUSTIC_FILE = REPORTS / "acoustic_detection_report.json"
COMBINED_FILE = REPORTS / "combined_detection_report.json"
LOG_FILE = ROOT / "logs" / "detection.log"

st.set_page_config(
    page_title="AETHERHOUND SOC",
    page_icon="🛡️",
    layout="wide"
)

st_autorefresh(interval=5000, key="aetherhound_refresh")


# =====================================================
# SESSION STATE
# =====================================================

if "manual_refresh_count" not in st.session_state:
    st.session_state.manual_refresh_count = 0


# =====================================================
# THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background: #050805;
    color: #e5ffe5;
}

[data-testid="stSidebar"] {
    background: #0a100a;
    border-right: 1px solid #245b24;
}

.hero {
    background: linear-gradient(120deg, #071007, #142414);
    border: 1px solid #39ff14;
    border-radius: 14px;
    padding: 25px;
    margin-bottom: 20px;
}

.hero h1 {
    color: #39ff14;
    font-size: 38px;
    font-weight: 800;
    letter-spacing: 3px;
}

.hero p {
    color: #b2d6b2;
}

.section-title {
    color: #39ff14;
    font-size: 22px;
    font-weight: 800;
    margin-top: 18px;
    margin-bottom: 12px;
}

.metric-card {
    background: #0c140c;
    border: 1px solid #245b24;
    border-radius: 12px;
    padding: 18px;
    min-height: 105px;
}

.metric-label {
    color: #a0c5a0;
    font-size: 12px;
    font-weight: bold;
}

.metric-value {
    color: #39ff14;
    font-size: 28px;
    font-weight: 800;
    margin-top: 8px;
}

.sample-normal {
    background: #102a16;
    border: 1px solid #39ff14;
    border-radius: 12px;
    padding: 18px;
}

.sample-suspicious {
    background: #321313;
    border: 1px solid #ff4545;
    border-radius: 12px;
    padding: 18px;
}

.sample-unknown {
    background: #202020;
    border: 1px solid #888888;
    border-radius: 12px;
    padding: 18px;
}

.sample-status {
    font-size: 20px;
    font-weight: 800;
}

.sample-name {
    color: #cccccc;
    font-size: 12px;
    margin-top: 7px;
}

.sample-detail {
    color: #eeeeee;
    font-size: 23px;
    font-weight: bold;
    margin-top: 12px;
}

.status-normal {
    background: #102a16;
    color: #39ff14;
    border: 1px solid #39ff14;
    border-radius: 10px;
    padding: 15px;
    font-weight: bold;
}

.status-threat {
    background: #321313;
    color: #ff6969;
    border: 1px solid #ff4545;
    border-radius: 10px;
    padding: 15px;
    font-weight: bold;
}

div[data-testid="stMetric"] {
    background: #0c140c;
    border: 1px solid #245b24;
    padding: 14px;
    border-radius: 10px;
}

div[data-testid="stMetricValue"] {
    color: #39ff14;
}

.stButton button {
    background: #153515;
    color: #39ff14;
    border: 1px solid #39ff14;
    border-radius: 8px;
    font-weight: bold;
}

.stButton button:hover {
    background: #245b24;
    color: white;
    border: 1px solid #39ff14;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# DATA LOADING
# =====================================================

def load_json(path):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        st.warning(f"Could not read {path.name}: {error}")

    return {}


def load_events():
    events = []

    if not LOG_FILE.exists():
        return events

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as file:
            lines = file.readlines()

        for line in lines[-200:]:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    except OSError:
        return []

    return list(reversed(events))


rf_data = load_json(RF_FILE)
acoustic_data = load_json(ACOUSTIC_FILE)
combined_data = load_json(COMBINED_FILE)
events = load_events()


# =====================================================
# SAMPLE STATUS FUNCTIONS
# =====================================================

def get_status(record):
    if not isinstance(record, dict):
        return "UNKNOWN"

    value = str(record.get("status", "UNKNOWN")).upper()

    if "SUSPICIOUS" in value or "THREAT" in value:
        return "SUSPICIOUS"

    if "NORMAL" in value:
        return "NORMAL"

    return "UNKNOWN"


def sample_count(data):
    return sum(
        1 for record in data.values()
        if isinstance(record, dict)
    )


def count_status(data, status):
    return sum(
        1 for record in data.values()
        if isinstance(record, dict)
        and get_status(record) == status
    )


def sample_card(name, status, detail_label, detail_value):
    if status == "NORMAL":
        css = "sample-normal"
        color = "#39ff14"
    elif status == "SUSPICIOUS":
        css = "sample-suspicious"
        color = "#ff6969"
    else:
        css = "sample-unknown"
        color = "#cccccc"

    st.markdown(
        f"""
        <div class="{css}">
            <div class="sample-status" style="color:{color}">
                {status}
            </div>
            <div class="sample-name">{name}</div>
            <div class="sample-detail">{detail_value}</div>
            <div class="sample-name">{detail_label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0a110a",
        plot_bgcolor="#0a110a",
        font=dict(color="#d8f5d8"),
        height=350,
        margin=dict(l=20, r=20, t=45, b=20)
    )

    fig.update_xaxes(gridcolor="#1c351c")
    fig.update_yaxes(gridcolor="#1c351c")

    return fig


def file_updated(path):
    if not path.exists():
        return "Not generated"

    timestamp = datetime.fromtimestamp(path.stat().st_mtime)
    return timestamp.strftime("%d-%m-%Y %H:%M:%S")


# =====================================================
# OVERALL STATUS
# =====================================================

rf_normal = count_status(rf_data, "NORMAL")
rf_suspicious = count_status(rf_data, "SUSPICIOUS")

acoustic_normal = count_status(acoustic_data, "NORMAL")
acoustic_suspicious = count_status(acoustic_data, "SUSPICIOUS")

total_normal = rf_normal + acoustic_normal
total_suspicious = rf_suspicious + acoustic_suspicious

if total_suspicious > 0:
    overall_status = "SUSPICIOUS"
elif total_normal > 0:
    overall_status = "NORMAL"
else:
    overall_status = "UNKNOWN"


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("## 🛡️ AETHERHOUND")
    st.caption("SECURITY OPERATIONS CENTER")

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Command Center",
            "RF Intelligence",
            "Acoustic Intelligence"
        ]
    )

    st.markdown("---")

    st.markdown("### MONITORING")
    st.success("Automatic polling active")
    st.caption("Refresh: 5 seconds")
    st.caption("Source: Local JSON reports")

    st.markdown("---")

    if st.button(
        "↻ REFRESH DASHBOARD",
        key="manual_refresh",
        use_container_width=True
    ):
        st.session_state.manual_refresh_count += 1
        st.rerun()

    st.caption(
        f"Manual refreshes: {st.session_state.manual_refresh_count}"
    )

    st.markdown("---")
    st.caption("AETHERHOUND | Cyber Defense")


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h1>AETHERHOUND</h1>
    <p>RF & ACOUSTIC COVERT CHANNEL DETECTION SYSTEM</p>
    <p>SECURITY OPERATIONS CENTER | THREAT INTELLIGENCE</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# OVERALL SYSTEM STATUS
# =====================================================

if overall_status == "SUSPICIOUS":
    st.markdown(
        '<div class="status-threat">⚠ THREAT DETECTED — Suspicious samples identified</div>',
        unsafe_allow_html=True
    )
elif overall_status == "NORMAL":
    st.markdown(
        '<div class="status-normal">✓ SYSTEM NORMAL — No suspicious samples detected</div>',
        unsafe_allow_html=True
    )
else:
    st.warning("Detection reports unavailable.")

st.write("")


# =====================================================
# COMMAND CENTER
# =====================================================

if page == "Command Center":

    st.markdown(
        '<div class="section-title">SYSTEM OVERVIEW</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("NORMAL SAMPLES", total_normal)

    with c2:
        metric_card("SUSPICIOUS SAMPLES", total_suspicious)

    with c3:
        metric_card("TOTAL SAMPLES", total_normal + total_suspicious)

    with c4:
        metric_card("EVENTS LOGGED", len(events))

    st.write("")

    # RF STATUS
    st.markdown(
        '<div class="section-title">RF INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    rf_cols = st.columns(2)

    for index, (name, record) in enumerate(rf_data.items()):
        if not isinstance(record, dict):
            continue

        peaks = record.get("detected_peaks", [])

        with rf_cols[index % 2]:
            sample_card(
                name,
                get_status(record),
                "Detected frequency peaks",
                len(peaks)
            )

    st.write("")

    # ACOUSTIC STATUS
    st.markdown(
        '<div class="section-title">ACOUSTIC INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    acoustic_cols = st.columns(2)

    for index, (name, record) in enumerate(acoustic_data.items()):
        if not isinstance(record, dict):
            continue

        with acoustic_cols[index % 2]:
            sample_card(
                name,
                get_status(record),
                "Detected pulses",
                record.get("pulse_count", 0)
            )

    st.write("")

    # STATUS DISTRIBUTION
    st.markdown("### DETECTION DISTRIBUTION")

    distribution = pd.DataFrame({
        "Status": ["NORMAL", "SUSPICIOUS"],
        "Samples": [total_normal, total_suspicious]
    })

    fig = px.pie(
        distribution,
        names="Status",
        values="Samples",
        hole=0.5,
        color="Status",
        color_discrete_map={
            "NORMAL": "#39ff14",
            "SUSPICIOUS": "#ff4545"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    # EVENT TIMELINE
    st.markdown("---")
    st.markdown("### SECURITY EVENT TIMELINE")

    if events:
        rows = []

        for event in events[:30]:
            rows.append({
                "Timestamp": event.get("timestamp", "N/A"),
                "Severity": event.get("severity", "INFO"),
                "Subsystem": event.get("subsystem", "SYSTEM"),
                "Status": event.get("status", "N/A"),
                "Event": event.get("message", "N/A")
            })

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No detection events found.")

    st.markdown("### REPORT UPDATE TIMES")

    st.write("RF report:", file_updated(RF_FILE))
    st.write("Acoustic report:", file_updated(ACOUSTIC_FILE))
    st.write("Combined report:", file_updated(COMBINED_FILE))


# =====================================================
# RF INTELLIGENCE PAGE
# =====================================================

elif page == "RF Intelligence":

    st.markdown(
        '<div class="section-title">RF SIGNAL INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("NORMAL SAMPLES", rf_normal)

    with c2:
        metric_card("SUSPICIOUS SAMPLES", rf_suspicious)

    with c3:
        metric_card("TOTAL RF SAMPLES", sample_count(rf_data))

    st.write("")

    peak_rows = []

    for name, record in rf_data.items():
        if not isinstance(record, dict):
            continue

        for peak in record.get("detected_peaks", []):
            peak_rows.append({
                "Dataset": name,
                "Status": get_status(record),
                "Frequency (Hz)": peak.get("frequency_hz"),
                "Amplitude": peak.get("amplitude")
            })

    if peak_rows:

        peak_df = pd.DataFrame(peak_rows)

        st.markdown("### RF SAMPLE RESULTS")
        st.dataframe(
            peak_df,
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            peak_df,
            x="Frequency (Hz)",
            y="Amplitude",
            color="Status",
            color_discrete_map={
                "NORMAL": "#39ff14",
                "SUSPICIOUS": "#ff4545"
            },
            hover_data=["Dataset"]
        )

        st.markdown("### FREQUENCY PEAK ANALYSIS")

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:
        st.warning("No RF frequency peaks available.")

    with st.expander("View raw RF report"):
        st.json(rf_data)


# =====================================================
# ACOUSTIC INTELLIGENCE PAGE
# =====================================================

elif page == "Acoustic Intelligence":

    st.markdown(
        '<div class="section-title">ACOUSTIC SIGNAL INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("NORMAL SAMPLES", acoustic_normal)

    with c2:
        metric_card("SUSPICIOUS SAMPLES", acoustic_suspicious)

    with c3:
        metric_card(
            "TOTAL SAMPLES",
            sample_count(acoustic_data)
        )

    st.write("")

    acoustic_rows = []

    for name, record in acoustic_data.items():
        if not isinstance(record, dict):
            continue

        band = record.get("target_frequency_band_hz", [])

        acoustic_rows.append({
            "Dataset": name,
            "Status": get_status(record),
            "Pulse Count": record.get("pulse_count", 0),
            "Active Windows": record.get("active_windows", 0),
            "Mean Energy": record.get("mean_target_energy", 0),
            "Peak Energy": record.get("peak_target_energy", 0),
            "Threshold": record.get("detection_threshold", 0),
            "Target Band (Hz)": str(band)
        })

    if acoustic_rows:

        acoustic_df = pd.DataFrame(acoustic_rows)

        st.markdown("### ACOUSTIC SAMPLE RESULTS")

        st.dataframe(
            acoustic_df,
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            acoustic_df,
            x="Dataset",
            y="Peak Energy",
            color="Status",
            color_discrete_map={
                "NORMAL": "#39ff14",
                "SUSPICIOUS": "#ff4545"
            }
        )

        st.markdown("### ACOUSTIC ENERGY ANALYSIS")

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:
        st.warning("No acoustic sample data available.")

    st.info("Target frequency band: 950 Hz – 1050 Hz")

    with st.expander("View raw Acoustic report"):
        st.json(acoustic_data)


# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#729672;padding:15px;">
    <b style="color:#39ff14;">AETHERHOUND</b><br>
    RF & Acoustic Covert Channel Detection System<br>
    Continuous dataset-based monitoring<br>
    No physical sensor stream connected
</div>
""", unsafe_allow_html=True)
