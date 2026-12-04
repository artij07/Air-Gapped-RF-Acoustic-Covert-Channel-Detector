
import json
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="AETHERHOUND | Cyber Defense",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- CYBERPUNK THEME --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

.stApp {
    background:
      radial-gradient(ellipse at 10% 0%, #10284a 0%, transparent 40%),
      radial-gradient(ellipse at 90% 20%, #241344 0%, transparent 38%),
      #070b14;
    color: #e6f4ff;
    font-family: 'Inter', sans-serif;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0b1222,#10152a);
    border-right: 1px solid #243a60;
}
[data-testid="stSidebar"] h1 {
    font-family: 'Orbitron', sans-serif;
    color: #45e8ff !important;
}
h1, h2, h3 {
    color: #e8f7ff !important;
    font-family: 'Orbitron', sans-serif !important;
}
p, label, span {
    color: #b9cce4;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
.hero {
    background: linear-gradient(110deg,rgba(12,32,57,.96),rgba(36,17,65,.94));
    border: 1px solid #2876a2;
    border-radius: 18px;
    padding: 26px 30px;
    box-shadow: 0 0 28px rgba(0,210,255,.12);
    margin-bottom: 22px;
}
.hero-title {
    font-family: 'Orbitron',sans-serif;
    color: #49eaff;
    font-size: 30px;
    font-weight: 800;
    letter-spacing: 3px;
}
.hero-sub {
    color: #a9c5df;
    font-size: 13px;
    letter-spacing: 2px;
}
.metric-card {
    background: linear-gradient(145deg,#111e32,#111329);
    border: 1px solid #284967;
    border-radius: 15px;
    padding: 19px;
    min-height: 125px;
    box-shadow: 0 5px 24px rgba(0,0,0,.22);
}
.metric-label {
    font-size: 11px;
    color: #8caac6;
    letter-spacing: 2px;
    font-weight: 700;
}
.metric-value {
    font-family: 'Orbitron',sans-serif;
    font-size: 27px;
    font-weight: 700;
    color: #42e5ff;
    margin-top: 12px;
}
.metric-note {
    font-size: 11px;
    color: #849ab5;
    margin-top: 5px;
}
.panel {
    background: linear-gradient(145deg,rgba(17,30,50,.95),rgba(13,17,34,.96));
    border: 1px solid #263e5d;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 12px;
}
.panel-title {
    font-family: 'Orbitron',sans-serif;
    color: #56dfff;
    font-size: 14px;
    letter-spacing: 1px;
    margin-bottom: 12px;
}
.status-good {
    color: #36e6ad;
    font-weight: 800;
}
.status-bad {
    color: #ff5577;
    font-weight: 800;
}
.stButton > button {
    background: linear-gradient(100deg,#087da9,#6445a9);
    color: white;
    border: 1px solid #368bb9;
    border-radius: 10px;
    font-weight: 700;
    transition: .2s;
}
.stButton > button:hover {
    background: linear-gradient(100deg,#00a9d6,#8158d5);
    border-color: #55eaff;
    color: white;
    box-shadow: 0 0 16px #147ca9;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #263e5d;
    border-radius: 12px;
}
hr {
    border-color: #263e5d;
}
</style>
""", unsafe_allow_html=True)


# -------------------- REPORT LOADER --------------------

def load_report(filename):
    path = REPORTS / filename
    if not path.exists():
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}


rf = load_report("rf_detection_report.json")
audio = load_report("acoustic_detection_report.json")
combined = load_report("combined_detection_report.json")

if not rf or not audio or not combined:
    st.error("Detection reports missing or invalid. Run the unified pipeline first.")
    st.stop()

overall = combined.get("overall_status", "UNKNOWN")
rf_status = combined.get("rf_status", "UNKNOWN")
audio_status = combined.get("acoustic_status", "UNKNOWN")

rf_alerts = sum(x.get("status") == "SUSPICIOUS" for x in rf.values())
audio_alerts = sum(x.get("status") == "SUSPICIOUS" for x in audio.values())
total_alerts = rf_alerts + audio_alerts

normal_count = sum(x.get("status") == "NORMAL" for x in rf.values())
normal_count += sum(x.get("status") == "NORMAL" for x in audio.values())

suspicious_count = total_alerts


# -------------------- SIDEBAR --------------------

st.sidebar.markdown("# 🛡️ AETHERHOUND")
st.sidebar.caption("CYBER DEFENSE // SIGNAL INTELLIGENCE")
st.sidebar.divider()

page = st.sidebar.radio(
    "SYSTEM NAVIGATION",
    ["◈ Command Center", "◈ RF Intelligence", "◈ Acoustic Intelligence"]
)

st.sidebar.divider()

if st.sidebar.button("⟳ REFRESH REPORTS", use_container_width=True):
    st.rerun()

st.sidebar.markdown("### SYSTEM STATUS")
st.sidebar.success("MONITORING ACTIVE")
st.sidebar.caption("Mode: Synthetic simulation")
st.sidebar.caption("Engine: RF + Acoustic")
st.sidebar.caption("Data: Local JSON reports")

st.sidebar.divider()
st.sidebar.caption("AETHERHOUND v1.0")


# -------------------- HEADER --------------------

st.markdown("""
<div class="hero">
    <div class="hero-title">AETHERHOUND</div>
    <div style="color:#dcecff;font-size:18px;margin-top:8px;">
        ADVANCED SIGNAL THREAT MONITORING
    </div>
    <div class="hero-sub" style="margin-top:9px;">
        RF INTELLIGENCE &nbsp; // &nbsp; ACOUSTIC ANALYSIS
        &nbsp; // &nbsp; SECURITY OPERATIONS CENTER
    </div>
</div>
""", unsafe_allow_html=True)

if overall == "THREAT DETECTED":
    st.error("🚨  CRITICAL ALERT  |  SUSPICIOUS SIGNAL ACTIVITY DETECTED")
else:
    st.success("SYSTEM SECURE | NO ACTIVE THREAT REPORTED")


# -------------------- METRIC CARDS --------------------

def metric_card(label, value, note):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card("RF ALERTS", rf_alerts, "Suspicious RF samples")

with c2:
    metric_card("ACOUSTIC ALERTS", audio_alerts, "Suspicious audio samples")

with c3:
    metric_card("TOTAL ALERTS", total_alerts, "Across both detectors")

with c4:
    metric_card("NORMAL SAMPLES", normal_count, "Classified normal")


st.caption(f"LAST DETECTION REPORT  |  {combined.get('timestamp', 'Unavailable')}")


# -------------------- CHART SETTINGS --------------------

def style_chart(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c9def4", family="Inter"),
        margin=dict(l=15, r=15, t=55, b=15),
        legend=dict(orientation="h", y=-0.2),
    )
    fig.update_xaxes(gridcolor="#20334c")
    fig.update_yaxes(gridcolor="#20334c")
    return fig


# -------------------- COMMAND CENTER --------------------

if page == "◈ Command Center":

    st.markdown("## ◈ COMMAND CENTER")
    st.caption("REAL-TIME VIEW OF GENERATED DETECTION RESULTS")

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="panel"><div class="panel-title">THREAT DISTRIBUTION</div></div>', unsafe_allow_html=True)

        fig = go.Figure(data=[go.Pie(
            labels=["Normal", "Suspicious"],
            values=[normal_count, suspicious_count],
            hole=.72,
            marker=dict(colors=["#20d9a2", "#ff4d78"]),
            textinfo="label+value",
            hoverinfo="label+value+percent"
        )])
        fig.update_layout(
            template="plotly_dark",
            height=340,
            paper_bgcolor="rgba(0,0,0,0)",
            annotations=[dict(
                text=f"{total_alerts}<br>ALERTS",
                x=.5, y=.5, font_size=19, showarrow=False,
                font_color="#55eaff"
            )],
            margin=dict(t=25, b=20, l=10, r=10)
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown('<div class="panel"><div class="panel-title">SUBSYSTEM COMPARISON</div></div>', unsafe_allow_html=True)

        status_df = pd.DataFrame({
            "Subsystem": ["RF", "Acoustic"],
            "Normal": [
                sum(x.get("status") == "NORMAL" for x in rf.values()),
                sum(x.get("status") == "NORMAL" for x in audio.values())
            ],
            "Suspicious": [
                rf_alerts,
                audio_alerts
            ]
        })

        fig = px.bar(
            status_df,
            x="Subsystem",
            y=["Normal", "Suspicious"],
            barmode="group",
            color_discrete_sequence=["#20d9a2", "#ff4d78"],
            title="NORMAL VS SUSPICIOUS SAMPLES"
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

    st.markdown("## ◈ RF FREQUENCY INTELLIGENCE")

    peak_rows = []
    for filename, result in rf.items():
        for peak in result.get("detected_peaks", []):
            peak_rows.append({
                "Sample": filename,
                "Frequency": peak["frequency_hz"],
                "Amplitude": peak["amplitude"]
            })

    if peak_rows:
        peak_df = pd.DataFrame(peak_rows)
        fig = px.scatter(
            peak_df,
            x="Frequency",
            y="Amplitude",
            color="Sample",
            size="Amplitude",
            hover_name="Sample",
            color_discrete_sequence=["#36dfff", "#b18aff"],
            title="DETECTED FREQUENCY PEAKS"
        )
        st.plotly_chart(style_chart(fig, 390), use_container_width=True)

    st.markdown("## ◈ SYSTEM ACTIVITY")

    summary = pd.DataFrame([
        {"Subsystem": "RF Detector", "Status": rf_status},
        {"Subsystem": "Acoustic Detector", "Status": audio_status},
        {"Subsystem": "Combined Monitor", "Status": overall}
    ])
    st.dataframe(summary, use_container_width=True, hide_index=True)


# -------------------- RF INTELLIGENCE --------------------

elif page == "◈ RF Intelligence":

    st.markdown("## ◈ RF SIGNAL INTELLIGENCE")
    st.caption("FREQUENCY PEAKS // AMPLITUDE // ANOMALY CLASSIFICATION")

    peak_rows = []

    for filename, result in rf.items():
        suspicious = result.get("status") == "SUSPICIOUS"

        if suspicious:
            st.error(f"🚨 {filename} | SUSPICIOUS")
        else:
            st.success(f"✓ {filename} | NORMAL")

        for peak in result.get("detected_peaks", []):
            peak_rows.append({
                "Sample": filename,
                "Frequency (Hz)": peak["frequency_hz"],
                "Amplitude": peak["amplitude"]
            })

    if peak_rows:
        df = pd.DataFrame(peak_rows)

        fig = px.bar(
            df,
            x="Frequency (Hz)",
            y="Amplitude",
            color="Sample",
            barmode="group",
            color_discrete_sequence=["#36dfff", "#b18aff"],
            title="RF FREQUENCY PEAK ANALYSIS"
        )
        st.plotly_chart(style_chart(fig, 420), use_container_width=True)

        st.markdown("### DETECTED PEAK DATA")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("### FREQUENCY FILTER")
        selected = st.slider(
            "Select frequency range (Hz)",
            min_value=0,
            max_value=500,
            value=(0, 300)
        )
        filtered = df[
            df["Frequency (Hz)"].between(selected[0], selected[1])
        ]
        st.dataframe(filtered, use_container_width=True, hide_index=True)


# -------------------- ACOUSTIC INTELLIGENCE --------------------

elif page == "◈ Acoustic Intelligence":

    st.markdown("## ◈ ACOUSTIC SIGNAL INTELLIGENCE")
    st.caption("TARGET BAND ENERGY // PULSE DETECTION // ACTIVE WINDOWS")

    audio_rows = []

    for filename, result in audio.items():
        audio_rows.append({
            "Sample": filename,
            "Status": result.get("status", "UNKNOWN"),
            "Pulse Count": result.get("pulse_count", 0),
            "Active Windows": result.get("active_windows", 0),
            "Mean Energy": result.get("mean_target_energy", 0),
            "Peak Energy": result.get("peak_target_energy", 0)
        })

    df = pd.DataFrame(audio_rows)

    a, b, c = st.columns(3)

    a.metric(
        "TARGET BAND",
        "950–1050 Hz",
        "Configured frequency range"
    )
    b.metric(
        "TOTAL PULSES",
        int(df["Pulse Count"].sum())
    )
    c.metric(
        "ACTIVE WINDOWS",
        int(df["Active Windows"].sum())
    )

    fig = px.bar(
        df,
        x="Sample",
        y=["Mean Energy", "Peak Energy"],
        barmode="group",
        color_discrete_sequence=["#36dfff", "#b18aff"],
        title="ACOUSTIC TARGET BAND ENERGY"
    )
    st.plotly_chart(style_chart(fig, 420), use_container_width=True)

    st.markdown("### ACOUSTIC DETECTION RECORDS")
    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------- FOOTER --------------------

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px;color:#6686a7;">
    <span style="color:#40dfff;font-family:Orbitron;">
        AETHERHOUND SECURITY SYSTEM
    </span>
    <br>
    SYNTHETIC DATASET MONITORING | ACADEMIC PROJECT
    <br>
    NO PHYSICAL HARDWARE INTEGRATION
</div>
""", unsafe_allow_html=True)
