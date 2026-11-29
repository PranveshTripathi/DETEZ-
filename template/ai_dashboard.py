import streamlit as st
import random
import time
import math
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv
import os
import numpy as np

# ─── Load URL ───────────────────────────────────────────────────────────────
load_dotenv("GLOB/UNI_ENV/.env")



# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NEXUS AI — Control Interface",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Inject Custom CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600&display=swap');

/* ── Root Variables ── */
:root {
  --bg:        #020509;
  --panel:     #060d14;
  --border:    #0d2a3a;
  --accent:    #00d4ff;
  --accent2:   #00ff9d;
  --accent3:   #ff4060;
  --accent4:   #ffaa00;
  --dim:       #1a3a4a;
  --text:      #a8d8ea;
  --text-hi:   #e0f7ff;
  --glow:      0 0 18px rgba(0,212,255,.45);
  --glow2:     0 0 14px rgba(0,255,157,.35);
}

/* ── Reset & Base ── */
html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  color: var(--text) !important;
  font-family: 'Rajdhani', sans-serif !important;
}

[data-testid="stHeader"],
[data-testid="stToolbar"],
footer { display: none !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--dim); border-radius: 2px; }

/* ── Animated grid background ── */
[data-testid="stAppViewContainer"]::before {
  content: '';
  position: fixed;
  inset: 0;
  background-image:
    linear-gradient(rgba(0,212,255,.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,212,255,.04) 1px, transparent 1px);
  background-size: 40px 40px;
  animation: gridPulse 8s ease-in-out infinite;
  pointer-events: none;
  z-index: 0;
}
@keyframes gridPulse {
  0%,100% { opacity:.6; }
  50%      { opacity:.2; }
}

/* ── Scanlines overlay ── */
[data-testid="stAppViewContainer"]::after {
  content: '';
  position: fixed;
  inset: 0;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0,0,0,.08) 2px,
    rgba(0,0,0,.08) 4px
  );
  pointer-events: none;
  z-index: 1;
}

/* ── Main content wrapper ── */
[data-testid="stVerticalBlock"] { position: relative; z-index: 2; }

/* ── Metric cards ── */
div[data-testid="stMetric"] {
  background: linear-gradient(135deg, rgba(6,13,20,.95) 0%, rgba(13,42,58,.5) 100%) !important;
  border: 1px solid var(--border) !important;
  border-top: 1px solid var(--dim) !important;
  border-radius: 2px !important;
  padding: 18px 22px !important;
  position: relative;
  overflow: hidden;
  box-shadow: inset 0 1px 0 rgba(0,212,255,.1), 0 4px 24px rgba(0,0,0,.6) !important;
}
div[data-testid="stMetric"]::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  animation: scanLine 3s ease-in-out infinite;
}
@keyframes scanLine {
  0%   { transform: translateX(-100%); opacity: 0; }
  50%  { opacity: 1; }
  100% { transform: translateX(100%); opacity: 0; }
}
div[data-testid="stMetric"] label {
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .68rem !important;
  color: var(--accent) !important;
  letter-spacing: .15em !important;
  text-transform: uppercase !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  font-family: 'Orbitron', sans-serif !important;
  font-size: 1.9rem !important;
  font-weight: 700 !important;
  color: var(--text-hi) !important;
  text-shadow: var(--glow) !important;
}
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .72rem !important;
}

/* ── Buttons ── */
button[kind="primary"], .stButton > button {
  background: transparent !important;
  border: 1px solid var(--accent) !important;
  color: var(--accent) !important;
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .75rem !important;
  letter-spacing: .12em !important;
  text-transform: uppercase !important;
  border-radius: 2px !important;
  padding: 8px 20px !important;
  transition: all .25s ease !important;
  box-shadow: 0 0 10px rgba(0,212,255,.15) !important;
}
.stButton > button:hover {
  background: rgba(0,212,255,.1) !important;
  box-shadow: var(--glow) !important;
  transform: translateY(-1px) !important;
}

/* ── Selects / Inputs ── */
.stSelectbox > div > div,
.stTextInput > div > div > input {
  background: var(--panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: 2px !important;
  color: var(--text-hi) !important;
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .8rem !important;
}

/* ── Progress bar ── */
.stProgress > div > div > div {
  background: linear-gradient(90deg, var(--accent), var(--accent2)) !important;
  box-shadow: var(--glow) !important;
  border-radius: 0 !important;
}
.stProgress > div > div {
  background: var(--dim) !important;
  border-radius: 0 !important;
  height: 4px !important;
}

/* ── Charts ── */
[data-testid="stVegaLiteChart"],
[data-testid="stPlotlyChart"] {
  background: transparent !important;
  border: 1px solid var(--border) !important;
  border-radius: 2px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
  background: transparent !important;
  border-bottom: 1px solid var(--border) !important;
  gap: 2px;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--dim) !important;
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .72rem !important;
  letter-spacing: .1em !important;
  text-transform: uppercase !important;
  border: none !important;
  padding: 8px 18px !important;
  transition: color .2s !important;
}
.stTabs [aria-selected="true"] {
  color: var(--accent) !important;
  border-bottom: 2px solid var(--accent) !important;
  text-shadow: var(--glow) !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
  border: 1px solid var(--border) !important;
  border-radius: 2px !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
  background: var(--panel) !important;
  border: 1px solid var(--border) !important;
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .75rem !important;
  color: var(--accent) !important;
  letter-spacing: .1em !important;
}

/* ── File uploader HUD style ── */
[data-testid="stFileUploader"] {
    background: rgba(6,13,20,.95) !important;
    border: 1px solid #0d2a3a !important;
    border-top: none !important;
    border-radius: 0 !important;
    padding: 8px !important;
}
[data-testid="stFileUploader"] section {
    border: 1px dashed #1a3a4a !important;
    border-radius: 2px !important;
    background: transparent !important;
    padding: 10px !important;
}
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] small {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: .65rem !important;
    color: #1a3a4a !important;
}
[data-testid="stFileUploader"] button {
    background: transparent !important;
    border: 1px solid #0d2a3a !important;
    color: #00d4ff !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: .65rem !important;
    border-radius: 2px !important;
}

/* ── Scan line on file uploader card ── */
.file-upload-card {
    position: relative;
    overflow: hidden;
}
.file-upload-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
    animation: scanLine 3s ease-in-out infinite;
    z-index: 10;
}


/* ── Custom panel card ── */
.hud-panel {
  background: linear-gradient(135deg, rgba(6,13,20,.98) 0%, rgba(13,42,58,.4) 100%);
  border: 1px solid var(--border);
  border-top-color: var(--dim);
  padding: 20px 24px;
  position: relative;
  overflow: hidden;
  margin-bottom: 12px;
}
.hud-panel::after {
  content: '';
  position: absolute;
  bottom: 0; right: 0;
  width: 60px; height: 60px;
  border-bottom: 2px solid var(--accent);
  border-right: 2px solid var(--accent);
  opacity: .4;
}
.hud-label {
  font-family: 'Share Tech Mono', monospace;
  font-size: .65rem;
  color: var(--accent);
  letter-spacing: .2em;
  text-transform: uppercase;
  margin-bottom: 6px;
}
.hud-value {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.4rem;
  font-weight: 700;
  color: var(--text-hi);
  text-shadow: var(--glow);
}
.hud-sub {
  font-family: 'Rajdhani', sans-serif;
  font-size: .8rem;
  color: var(--text);
  margin-top: 4px;
}
.status-ok   { color: var(--accent2) !important; }
.status-warn { color: var(--accent4) !important; }
.status-err  { color: var(--accent3) !important; }

/* ── Blinking cursor ── */
.blink { animation: blink 1.2s step-end infinite; }
@keyframes blink { 0%,100% { opacity:1; } 50% { opacity:0; } }

/* ── Title bar ── */
.nexus-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 2rem;
  font-weight: 900;
  color: var(--text-hi);
  letter-spacing: .25em;
  text-transform: uppercase;
  text-shadow: 0 0 30px rgba(0,212,255,.6), 0 0 60px rgba(0,212,255,.2);
}
.nexus-sub {
  font-family: 'Share Tech Mono', monospace;
  font-size: .72rem;
  color: var(--accent);
  letter-spacing: .3em;
  text-transform: uppercase;
  margin-top: 2px;
}
.corner-bracket {
  font-family: 'Share Tech Mono', monospace;
  font-size: 1.6rem;
  color: var(--accent);
  opacity: .5;
}

/* ── Multi-select dropdown styling ── */
.stMultiSelect > div > div {
  background: var(--panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: 2px !important;
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .75rem !important;
  min-height: 38px !important;
}

.stMultiSelect [data-baseweb="tag"] {
  background: rgba(0,212,255,.15) !important;
  border: 1px solid rgba(0,212,255,.3) !important;
  color: var(--accent) !important;
  font-family: 'Share Tech Mono', monospace !important;
  font-size: .65rem !important;
  margin: 2px !important;
}

.stMultiSelect [data-baseweb="tag"] svg {
  fill: var(--accent) !important;
}

.stMultiSelect input {
  color: var(--text-hi) !important;
  font-family: 'Share Tech Mono', monospace !important;
}
</style>
""", unsafe_allow_html=True)


#─────Reusable function───────────────────────────────────────────────────
def done_pill(icon, label):
    st.markdown(
        f'<div style="display:inline-flex;align-items:center;gap:6px;'
        f'background:rgba(0,255,157,.08);border:1px solid rgba(0,255,157,.3);'
        f'border-radius:20px;padding:6px 14px;margin:8px 0;">'
        f'<span style="font-family:\'Share Tech Mono\',monospace;font-size:.7rem;'
        f'color:#00ff9d;letter-spacing:.08em;">{icon} {label}</span>'
        f'</div>',
        unsafe_allow_html=True
    )

# ─── Session State Init ────────────────────────────────────────────────────────

if "phase_file" not in st.session_state:
    st.session_state.phase_file = "idle"      # "idle" | "done"
if "phase_features" not in st.session_state:
    st.session_state.phase_features = "idle"
if "phase_target" not in st.session_state:
    st.session_state.phase_target = "idle"
if "phase_algo" not in st.session_state:
    st.session_state.phase_algo = "idle"
if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = "idle"

if "boot_done" not in st.session_state:
    st.session_state.boot_done = False
if "tick" not in st.session_state:
    st.session_state.tick = 0
if "log" not in st.session_state:
    st.session_state.log = [
        ("INFO",  "Neural mesh synchronised"),
        ("OK",    "Quantum entropy seeded"),
        ("INFO",  "Telemetry stream open"),
        ("WARN",  "Node-7 latency spike detected"),
        ("OK",    "Auto-remediation applied"),
    ]
if "model_active" not in st.session_state:
    st.session_state.model_active = "NEXUS-7B"
if "inference_count" not in st.session_state:
    st.session_state.inference_count = 48_312

if "available_columns" not in st.session_state:
    st.session_state.available_columns = []
if "selected_features" not in st.session_state:
    st.session_state.selected_features = []
if "selected_target" not in st.session_state:
    st.session_state.selected_target = None
if "correlation_data" not in st.session_state:
    st.session_state.correlation_data = None
if "correlation_fetched" not in st.session_state:
    st.session_state.correlation_fetched = False
if "categorical_correlation_data" not in st.session_state:
    st.session_state.categorical_correlation_data = None
if "categorical_correlation_fetched" not in st.session_state:
    st.session_state.categorical_correlation_fetched = False
if "target_columns" not in st.session_state:
    st.session_state.target_columns = []
if "selected_target" not in st.session_state:
    st.session_state.selected_target = None
if "selected_algo" not in st.session_state:
    st.session_state.selected_algo = None
if "model_result" not in st.session_state:
    st.session_state.model_result = None

# ─── Seed randomness off tick so values change each refresh ───────────────────
random.seed(st.session_state.tick)
t = st.session_state.tick

# ─── Helpers ──────────────────────────────────────────────────────────────────
def jitter(base, pct=0.06):
    return base * (1 + random.uniform(-pct, pct))

def sparkline_data(n=20, lo=30, hi=95, trend=0):
    vals = []
    v = random.uniform(lo, hi)
    for _ in range(n):
        v = max(lo, min(hi, v + random.uniform(-8, 8) + trend))
        vals.append(round(v, 1))
    return vals

now = datetime.now()

# ═══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════════════════════════════════
hcol1, hcol2, hcol3 = st.columns([1, 3, 1])
with hcol1:
    st.markdown(f"""
    <div style="padding-top:8px;">
      <div class="hud-label">SYS TIME</div>
      <div style="font-family:'Share Tech Mono',monospace; font-size:.95rem;
                  color:var(--text-hi); letter-spacing:.1em;">
        {now.strftime('%H:%M:%S')}
      </div>
      <div style="font-family:'Share Tech Mono',monospace; font-size:.6rem;
                  color:var(--accent); letter-spacing:.1em; margin-top:2px;">
        {now.strftime('%Y-%m-%d')}
      </div>
    </div>""", unsafe_allow_html=True)

with hcol2:
    st.markdown("""
    <div style="text-align:center; padding:4px 0;">
      <span class="corner-bracket">⟦</span>
      <span class="nexus-title"> NEXUS AI </span>
      <span class="corner-bracket">⟧</span>
      <div class="nexus-sub">CONTROL INTERFACE // OPERATIONAL</div>
    </div>""", unsafe_allow_html=True)

with hcol3:
    uptime_h = int(jitter(312, .005))
    st.markdown(f"""
    <div style="text-align:right; padding-top:8px;">
      <div class="hud-label">UPTIME</div>
      <div style="font-family:'Orbitron',sans-serif; font-size:.95rem;
                  color:var(--accent2); text-shadow:var(--glow2);">
        {uptime_h:,}h
      </div>
      <div style="font-family:'Share Tech Mono',monospace; font-size:.6rem;
                  color:var(--text); letter-spacing:.08em; margin-top:2px;">
        ALL SYSTEMS NOMINAL
      </div>
    </div>""", unsafe_allow_html=True)

st.markdown('<hr style="margin:8px 0 16px 0;">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
#  TOP KPI ROW
# ═══════════════════════════════════════════════════════════════════════════════
k1, k2, k3, k4, k5 = st.columns(5)

cpu   = round(jitter(67, .15), 1)
mem   = round(jitter(82, .08), 1)
gpu   = round(jitter(91, .06), 1)
tps   = round(jitter(14_820, .12))
lat   = round(jitter(4.7, .1), 2)

with k1:
    if st.session_state.phase_file == "done":
        if st.button("↺ CHANGE FILE", key="reset_file", use_container_width=True):
            st.session_state.phase_file = "idle"
            st.session_state.uploaded_filename = "idle"
            st.rerun()
        done_pill("⬆", f"FILE: {st.session_state.uploaded_filename}")
    else:
        st.markdown("""
        <div class="file-upload-card" style="
            background: linear-gradient(135deg, rgba(6,13,20,.95) 0%, rgba(13,42,58,.5) 100%);
            border: 1px solid #0d2a3a;
            border-top: 1px solid #1a3a4a;
            padding: 18px 22px 8px 22px;
            position: relative;
            box-shadow: inset 0 1px 0 rgba(0,212,255,.1), 0 4px 24px rgba(0,0,0,.6);
            margin-bottom: -16px;
        ">
            <div style="font-family:'Share Tech Mono',monospace; font-size:.68rem;
                        color:#00d4ff; letter-spacing:.15em; text-transform:uppercase;
                        margin-bottom:4px;">FILE INPUT</div>
            <div style="font-family:'Orbitron',sans-serif; font-size:1.1rem; font-weight:700;
                        color:#e0f7ff; text-shadow:0 0 18px rgba(0,212,255,.45);">⬆ JSON</div>
        </div>
        """, unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "FILE INPUT",
            type=["json", "CSV"],
            label_visibility="collapsed",
            key="hud_file"
        )

        if uploaded_file:
            st.markdown(
                f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                f'color:#00ff9d; letter-spacing:.08em; margin-top:4px;">✓ {uploaded_file.name}</div>',
                unsafe_allow_html=True
            )
            if st.button("⬆ TRANSMIT", key="send_file"):
                YOUR_UPLOAD_API_URL = os.getenv("UPLOAD_FILE_URL")
                YOUR_COLUMNS_API_URL = os.getenv("GET_COLUMN_URL")

                try:
                    file_bytes = uploaded_file.getvalue()
                    files = {"file": (uploaded_file.name, file_bytes, "application/json")}

                    with st.spinner("Transmitting..."):
                        # Upload file
                        response = requests.post(YOUR_UPLOAD_API_URL, files=files, timeout=30)

                    if response.status_code == 200:
                        st.markdown(
                            '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                            'color:#00ff9d; margin-top:6px;">✓ TRANSMITTED — 200 OK</div>',
                            unsafe_allow_html=True
                        )

                        # Fetch column names after successful upload
                        try:
                            with st.spinner("Fetching columns..."):
                                col_response = requests.get(YOUR_COLUMNS_API_URL, timeout=30)

                            if col_response.status_code == 200:
                                columns_data = col_response.json()
                                st.session_state.available_columns = columns_data.get("columns", [])

                                st.markdown(
                                    f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                                    f'color:#00ff9d; margin-top:6px;">✓ {len(st.session_state.available_columns)} COLUMNS LOADED</div>',
                                    unsafe_allow_html=True
                                )

                                time.sleep(2)
                                st.session_state.phase_file = "done"
                                st.rerun()  # Refresh to update the column selector
                            else:
                                st.markdown(
                                    f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                                    f'color:#ffaa00; margin-top:6px;">⚠ COLUMNS FETCH FAILED</div>',
                                    unsafe_allow_html=True
                                )
                        except Exception as col_error:
                            st.markdown(
                                f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                                f'color:#ffaa00; margin-top:6px;">⚠ {str(col_error)}</div>',
                                unsafe_allow_html=True
                            )
                    else:
                        st.markdown(
                            f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                            f'color:#ff4060; margin-top:6px;">✗ ERROR {response.status_code}</div>',
                            unsafe_allow_html=True
                        )
                except Exception as e:
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                        f'color:#ff4060; margin-top:6px;">✗ {str(e)}</div>',
                        unsafe_allow_html=True
                    )
# Update the k2 metric line to remove it since we're replacing it
with k2:
    if st.session_state.phase_features == "done":
        if st.button("↺ CHANGE FEATURES", key="change_features"):

            response = requests.get(os.getenv("GET_COLUMN_URL"))

            if response.status_code == 200:
                cols = response.json()["columns"]

                st.session_state.available_columns = cols
                st.session_state.selected_features = []
                st.session_state.phase_features = "idle"

            st.rerun()
        done_pill("⬆", f"FEATURES: {st.session_state.selected_features}")
    else:
        st.markdown("""
        <div class="file-upload-card" style="
            background: linear-gradient(135deg, rgba(6,13,20,.95) 0%, rgba(13,42,58,.5) 100%);
            border: 1px solid #0d2a3a;
            border-top: 1px solid #1a3a4a;
            padding: 18px 22px 18px 22px;
            position: relative;
            box-shadow: inset 0 1px 0 rgba(0,212,255,.1), 0 4px 24px rgba(0,0,0,.6);
            margin-bottom: 8px;
            min-height: 140px;
       ">
            <div style="font-family:'Share Tech Mono',monospace; font-size:1.0rem;
                        color:#00d4ff; letter-spacing:.15em; text-transform:uppercase;
                        margin-bottom:8px;">FEATURE SELECT</div>
            <div style="font-family:'Orbitron',sans-serif; font-size:1.8rem; font-weight:900;
                        color:#e0f7ff; text-shadow:0 0 18px rgba(0,212,255,.45);
                        margin-bottom:8px;">⬇ PROCESS</div>
       </div>
        """, unsafe_allow_html=True)

        # Multi-select for columns
        selected_columns = st.multiselect(
            "FEATURE SELECT",
            options=st.session_state.available_columns,
            default=st.session_state.selected_features,
            label_visibility="collapsed",
            key="feature_selector",
            placeholder="Choose feature columns"
        )

        # Update session state
        st.session_state.selected_features = selected_columns

        # Status display
        if selected_columns:
            st.markdown(
                f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                f'color:#00ff9d; letter-spacing:.08em; margin-top:-8px; margin-bottom:8px;">'
                f'✓ {len(selected_columns)} feature(s) selected</div>',
                unsafe_allow_html=True
            )

            # PROCEED button - sends selected columns to backend for processing
            if st.button("⚙ PROCEED", key="process_features", use_container_width=True):
                PROCESS_API_URL = os.getenv("PROCESS_FEATURES_URL")

                try:
                    # Prepare payload with selected columns
                    payload = {
                        "columns": selected_columns
                    }

                    with st.spinner("Processing features..."):
                        # POST request to process the selected columns
                        response = requests.post(
                            PROCESS_API_URL,
                            json=payload,
                            timeout=60
                        )

                    if response.status_code == 200:
                        result = response.json()

                        # Update available columns with processed/transformed columns
                        if "transformed_columns" in result:
                            st.session_state.available_columns = result.get("transformed_columns", [])
                            st.session_state.selected_features = result["transformed_columns"]  # Reset selection after processing

                            st.markdown(
                                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                                'color:#00ff9d; margin-top:6px;">✓ PROCESSING COMPLETE — 200 OK</div>',
                                unsafe_allow_html=True
                            )

                            st.markdown(
                                f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                                f'color:#00ff9d; margin-top:4px;">✓ {len(st.session_state.available_columns)} COLUMNS UPDATED</div>',
                                unsafe_allow_html=True
                            )

                            # Log the processing event
                            st.session_state.log.append(("OK", f"Features processed: {len(selected_columns)} columns transformed"))

                            time.sleep(2)
                            st.session_state.phase_features = "done"
                            st.rerun()  # Refresh to update the column selector
                        else:
                            st.markdown(
                                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                                'color:#ffaa00; margin-top:6px;">⚠ NO TRANSFORMED COLUMNS RETURNED</div>',
                                unsafe_allow_html=True
                            )
                    else:
                        st.markdown(
                            f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                            f'color:#ff4060; margin-top:6px;">✗ PROCESS ERROR {response.status_code}</div>',
                            unsafe_allow_html=True
                        )

                        # Log the error
                        st.session_state.log.append(("ERR", f"Feature processing failed: {response.status_code}"))

                except requests.exceptions.Timeout:
                    st.markdown(
                        '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                        'color:#ff4060; margin-top:6px;">✗ REQUEST TIMEOUT</div>',
                        unsafe_allow_html=True
                    )
                    st.session_state.log.append(("ERR", "Feature processing timeout"))

                except Exception as e:
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                        f'color:#ff4060; margin-top:6px;">✗ {str(e)}</div>',
                        unsafe_allow_html=True
                    )
                    st.session_state.log.append(("ERR", f"Feature processing error: {str(e)[:50]}"))

        elif st.session_state.available_columns:
            st.markdown(
                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                'color:#1a3a4a; letter-spacing:.08em; margin-top:-8px; margin-bottom:8px;">'
                'No features selected</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                'color:#1a3a4a; letter-spacing:.08em; margin-top:-8px; margin-bottom:8px;">'
                'No columns available - upload file first</div>',
                unsafe_allow_html=True
            )


with k3:
    if st.session_state.phase_target == "done":
        if st.button("↺ CHANGE TARGET", key="change_target"):
            st.session_state.selected_target = 'idle'
            st.session_state.phase_target = "idle"
        done_pill("⬆", f"TARGET: {st.session_state.selected_target}")
    else:
        st.markdown("""
        <div class="file-upload-card" style="
            background: linear-gradient(135deg, rgba(6,13,20,.95) 0%, rgba(13,42,58,.5) 100%);
            border: 1px solid #0d2a3a;
            border-top: 1px solid #1a3a4a;
            padding: 18px 22px 18px 22px;
            position: relative;
            box-shadow: inset 0 1px 0 rgba(0,212,255,.1), 0 4px 24px rgba(0,0,0,.6);
            margin-bottom: 8px;
            min-height: 140px;
        ">
            <div style="font-family:'Share Tech Mono',monospace; font-size:1.0rem;
                        color:#00d4ff; letter-spacing:.15em; text-transform:uppercase;
                        margin-bottom:8px;">TARGET SELECT</div>
            <div style="font-family:'Orbitron',sans-serif; font-size:1.8rem; font-weight:900;
                        color:#e0f7ff; text-shadow:0 0 18px rgba(0,212,255,.45);
                        margin-bottom:8px;">◎ TARGET</div>
        </div>
        """, unsafe_allow_html=True)

        # ── Fetch target columns from API ──
        # Only fetch if we don't have them yet, or user triggers refresh
        if st.button("⟳ LOAD TARGETS", key="load_target_cols", use_container_width=True):
            TARGET_COLUMNS_API_URL = os.getenv("GET_TARGET_COLUMN_URL")   # 👈 add this to your .env
            try:
                with st.spinner("Fetching target columns..."):
                    resp = requests.get(TARGET_COLUMNS_API_URL, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    # expects { "columns": ["col1", "col2", ...] }
                    st.session_state.target_columns = data.get("target_columns", [])
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                        f'color:#00ff9d; margin-top:4px;">✓ {len(st.session_state.target_columns)} TARGET COLS LOADED</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                        f'color:#ff4060; margin-top:4px;">✗ ERROR {resp.status_code}</div>',
                        unsafe_allow_html=True
                    )
            except Exception as e:
                st.markdown(
                    f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                    f'color:#ff4060; margin-top:4px;">✗ {str(e)}</div>',
                    unsafe_allow_html=True
                )

        # ── Single column dropdown ──
        target_options = st.session_state.get("target_columns", [])

        selected_target = st.selectbox(
            "TARGET COLUMN",
            options=["— select —"] + target_options,
            index=0,
            label_visibility="collapsed",
            key="target_selector",
        )

        # Store in session state (None if placeholder selected)
        st.session_state.selected_target = selected_target if selected_target != "— select —" else None

        # Status feedback
        if st.session_state.selected_target:
            st.markdown(
                f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                f'color:#00ff9d; letter-spacing:.08em; margin-top:4px;">'
                f'✓ TARGET → {st.session_state.selected_target}</div>',
                unsafe_allow_html=True
            )
        elif target_options:
            st.markdown(
                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                'color:#1a3a4a; margin-top:4px;">No target selected</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                'color:#1a3a4a; margin-top:4px;">Load targets first</div>',
                unsafe_allow_html=True
            )
        if st.session_state.selected_target is not None:
            time.sleep(2)
            st.session_state.phase_target = "done"
            st.rerun()


with k4:
    st.markdown("""
    <div class="file-upload-card" style="
        background: linear-gradient(135deg, rgba(6,13,20,.95) 0%, rgba(13,42,58,.5) 100%);
        border: 1px solid #0d2a3a;
        border-top: 1px solid #1a3a4a;
        padding: 18px 22px 18px 22px;
        position: relative;
        box-shadow: inset 0 1px 0 rgba(0,212,255,.1), 0 4px 24px rgba(0,0,0,.6);
        margin-bottom: 8px;
        min-height: 140px;
    ">
        <div style="font-family:'Share Tech Mono',monospace; font-size:1.0rem;
                    color:#00d4ff; letter-spacing:.15em; text-transform:uppercase;
                    margin-bottom:8px;">ML MODEL</div>
        <div style="font-family:'Orbitron',sans-serif; font-size:1.8rem; font-weight:900;
                    color:#e0f7ff; text-shadow:0 0 18px rgba(0,212,255,.45);
                    margin-bottom:8px;">⬡ ALGO</div>
    </div>
    """, unsafe_allow_html=True)

    # ── ML algorithm dropdown ──
    ML_ALGORITHMS = [
        "— select —",
        "Linear Regression",
        "Logistic Regression",
        "Random Forest",
        "Decision Tree",
        "K-Means",
        "Isolation Forest",
        "XGBoost",
    ]

    selected_algo = st.selectbox(
        "ML MODEL",
        options=ML_ALGORITHMS,
        index=0,
        label_visibility="collapsed",
        key="algo_selector",
    )

    # Store in session state
    st.session_state.selected_algo = selected_algo if selected_algo != "— select —" else None

    # ── Run button — sends everything to your model API ──
    if st.session_state.selected_algo:
        st.markdown(
            f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
            f'color:#00ff9d; letter-spacing:.08em; margin-top:4px;">'
            f'✓ ALGO → {st.session_state.selected_algo}</div>',
            unsafe_allow_html=True
        )

        # Only enable RUN if features + target + algo all selected
        ready = (
            bool(st.session_state.get("selected_features")) and
            bool(st.session_state.get("selected_target")) and
            bool(st.session_state.get("selected_algo"))
        )

        if ready:
            if st.button("▶ RUN MODEL", key="run_model", use_container_width=True):
                MODEL_RUN_API_URL = os.getenv("RUN_MODEL_URL")   # 👈 add this to your .env
                try:
                    payload = {
                        "features":  st.session_state.selected_features,
                        "target":    st.session_state.selected_target,
                        "algorithm": st.session_state.selected_algo,
                    }
                    with st.spinner("Running model..."):
                        resp = requests.post(MODEL_RUN_API_URL, json=payload, timeout=120)

                    if resp.status_code == 200:
                        result = resp.json()
                        st.session_state.model_result = result

                        # DEBUG - terminal/console
                        print("\n========== MODEL RESULT ==========")
                        print(result)
                        print("==================================\n")

                        # DEBUG - Streamlit UI
                        st.subheader("🔍 Debug — Model Result")
                        st.json(result)

                        st.session_state.log.append(
                            ("OK", f"{st.session_state.selected_algo} completed — target: {st.session_state.selected_target}")
                        )
                        st.markdown(
                            '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                            'color:#00ff9d; margin-top:6px;">✓ MODEL COMPLETE — 200 OK</div>',
                            unsafe_allow_html=True
                        )
                        st.rerun()
                    else:
                        st.session_state.log.append(("ERR", f"Model run failed: {resp.status_code}"))
                        st.markdown(
                            f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                            f'color:#ff4060; margin-top:6px;">✗ ERROR {resp.status_code}</div>',
                            unsafe_allow_html=True
                        )
                except Exception as e:
                    st.session_state.log.append(("ERR", f"Model error: {str(e)[:50]}"))
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                        f'color:#ff4060; margin-top:6px;">✗ {str(e)}</div>',
                        unsafe_allow_html=True
                    )
        else:
            # Show what's still missing
            missing = []
            if not st.session_state.get("selected_features"): missing.append("features")
            if not st.session_state.get("selected_target"):   missing.append("target")
            st.markdown(
                f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
                f'color:#ffaa00; margin-top:4px;">⚠ MISSING: {", ".join(missing)}</div>',
                unsafe_allow_html=True
            )
    else:
        st.markdown(
            '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
            'color:#1a3a4a; margin-top:4px;">No algorithm selected</div>',
            unsafe_allow_html=True
        )

with k5: st.metric("AVG LAT",  f"{lat}ms",   f"{round(lat-5,2):+}")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN GRID: Charts + Side Panels
# ═══════════════════════════════════════════════════════════════════════════════
main_col, side_col = st.columns([3, 1])


# ── TAB 1: line charts ────────────────────────────────────────────────────
# Add this near the top with other session state initializations (around line 332)
if "correlation_data" not in st.session_state:
    st.session_state.correlation_data = None
if "correlation_fetched" not in st.session_state:
    st.session_state.correlation_fetched = False

# Replace the entire Tab 1 section (starting around line 432) with this:
with main_col:
    tab1, tab2, tab3 = st.tabs([" Numeric CORR MATRIX  ", "  Categorical CORR MATRIX  ", "  ACTIVITY LOG  "])

    # ── TAB 1: Correlation Matrix from API ────────────────────────────────────
    with tab1:
        # Fetch button
        col_fetch, col_status = st.columns([1, 2])

        with col_fetch:
            if st.button("🔄 FETCH CORRELATION", use_container_width=True):
                CORRELATION_API_URL = os.getenv("GET_NUM_CORR_VIEW")
                try:
                    with st.spinner("Computing correlation matrix..."):
                        response = requests.get(CORRELATION_API_URL, timeout=60)

                    if response.status_code == 200:
                        correlation_result = response.json()
                        st.session_state.correlation_data = correlation_result
                        st.session_state.correlation_fetched = True
                        st.rerun()
                    else:
                        st.markdown(
                            f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                            f'color:#ff4060;">✗ API ERROR {response.status_code}</div>',
                            unsafe_allow_html=True
                        )
                except Exception as e:
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                        f'color:#ff4060;">✗ CONNECTION ERROR: {str(e)}</div>',
                        unsafe_allow_html=True
                    )

        with col_status:
            if st.session_state.correlation_fetched:
                st.markdown(
                    '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                    'color:#00ff9d; letter-spacing:.08em; padding-top:8px;">✓ CORRELATION DATA LOADED</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                    'color:#1a3a4a; letter-spacing:.08em; padding-top:8px;">⚬ NO DATA LOADED</div>',
                    unsafe_allow_html=True
                )

        st.markdown("<br>", unsafe_allow_html=True)

        # Display correlation matrix
        if st.session_state.correlation_data:
            try:
                import plotly.graph_objects as go
                import pandas as pd

                # Extract correlation matrix from response
                if isinstance(st.session_state.correlation_data, dict):
                    if 'correlation_matrix' in st.session_state.correlation_data:
                        corr_data = st.session_state.correlation_data['correlation_matrix']
                    else:
                        corr_data = st.session_state.correlation_data
                else:
                    corr_data = st.session_state.correlation_data

                # Convert to DataFrame if needed
                if isinstance(corr_data, list):
                    df_corr = pd.DataFrame(corr_data)
                elif isinstance(corr_data, dict):
                    df_corr = pd.DataFrame(corr_data)
                else:
                    df_corr = corr_data

                # Create heatmap
                fig_corr = go.Figure(data=go.Heatmap(
                    z=df_corr.values,
                    x=df_corr.columns,
                    y=df_corr.index,
                    colorscale=[
                        [0, '#020509'],  # Dark background
                        [0.25, '#0d2a3a'],  # Dark blue
                        [0.5, '#00d4ff'],  # Cyan
                        [0.75, '#00ff9d'],  # Green
                        [1, '#e0f7ff']  # Light
                    ],
                    colorbar=dict(
                        title=dict(
                            text="φ<sub>K</sub>",
                            font=dict(family='Share Tech Mono', color='#00d4ff', size=11)
                        ),
                        tickfont=dict(family='Share Tech Mono', color='#a8d8ea', size=9),
                        thickness=15,
                        len=0.7,
                    ),
                    hovertemplate='%{x} ⟷ %{y}<br>φ<sub>K</sub>: %{z:.3f}<extra></extra>',
                    zmin=0,
                    zmax=1,
                ))

                fig_corr.update_layout(
                    height=500,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Share Tech Mono', color='#a8d8ea', size=9),
                    margin=dict(l=120, r=20, t=40, b=120),
                    xaxis=dict(
                        showgrid=False,
                        color='#00d4ff',
                        tickangle=-45,
                        tickfont=dict(size=9)
                    ),
                    yaxis=dict(
                        showgrid=False,
                        color='#00d4ff',
                        tickfont=dict(size=9)
                    ),
                )

                st.plotly_chart(fig_corr, use_container_width=True, config={'displayModeBar': True})

                # Statistics panel
                st.markdown('<div class="hud-label" style="margin-top:16px;">CORRELATION STATISTICS</div>',
                            unsafe_allow_html=True)

                stat_col1, stat_col2, stat_col3 = st.columns(3)

                # Get correlation values (excluding diagonal)
                corr_values = df_corr.values[~np.eye(df_corr.shape[0], dtype=bool)]

                with stat_col1:
                    st.markdown(
                        f'<div class="hud-panel" style="padding:12px;">'
                        f'<div class="hud-label">AVG CORRELATION</div>'
                        f'<div class="hud-value" style="font-size:1.2rem;">{corr_values.mean():.3f}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                with stat_col2:
                    st.markdown(
                        f'<div class="hud-panel" style="padding:12px;">'
                        f'<div class="hud-label">MAX CORRELATION</div>'
                        f'<div class="hud-value" style="font-size:1.2rem;">{corr_values.max():.3f}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                with stat_col3:
                    st.markdown(
                        f'<div class="hud-panel" style="padding:12px;">'
                        f'<div class="hud-label">FEATURES</div>'
                        f'<div class="hud-value" style="font-size:1.2rem;">{len(df_corr.columns)}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            except Exception as e:
                st.markdown(
                    f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.75rem; '
                    f'color:#ff4060; padding:20px; border:1px solid #ff4060; border-radius:2px;">'
                    f'✗ VISUALIZATION ERROR<br><span style="font-size:.65rem;">{str(e)}</span></div>',
                    unsafe_allow_html=True
                )
        else:
            # Empty state
            st.markdown(
                '<div style="text-align:center; padding:60px 20px; '
                'border:1px dashed #0d2a3a; border-radius:2px;">'
                '<div style="font-family:\'Orbitron\',sans-serif; font-size:1.2rem; '
                'color:#1a3a4a; margin-bottom:8px;">⬡ NO CORRELATION DATA</div>'
                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.7rem; '
                'color:#1a3a4a; letter-spacing:.1em;">CLICK FETCH CORRELATION TO LOAD MATRIX</div>'
                '</div>',
                unsafe_allow_html=True
            )

    # ── TAB 2: Node topology ──────────────────────────────────────────────────
    with tab2:
        # Fetch button
        col_fetch_cat, col_status_cat = st.columns([1, 2])

        with col_fetch_cat:
            if st.button("🔄 FETCH CATEGORICAL", use_container_width=True, key="fetch_categorical"):
                CATEGORICAL_CORRELATION_API_URL = os.getenv("GET_CAT_CORR_VIEW")
                try:
                    with st.spinner("Computing categorical correlation matrix..."):
                        response = requests.get(CATEGORICAL_CORRELATION_API_URL, timeout=60)

                    if response.status_code == 200:
                        categorical_correlation_result = response.json()
                        st.session_state.categorical_correlation_data = categorical_correlation_result
                        st.session_state.categorical_correlation_fetched = True
                        st.rerun()
                    else:
                        st.markdown(
                            f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                            f'color:#ff4060;">✗ API ERROR {response.status_code}</div>',
                            unsafe_allow_html=True
                        )
                except Exception as e:
                    st.markdown(
                        f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                        f'color:#ff4060;">✗ CONNECTION ERROR: {str(e)}</div>',
                        unsafe_allow_html=True
                    )

        with col_status_cat:
            if st.session_state.categorical_correlation_fetched:
                st.markdown(
                    '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                    'color:#00ff9d; letter-spacing:.08em; padding-top:8px;">✓ CATEGORICAL CORRELATION LOADED</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.65rem; '
                    'color:#1a3a4a; letter-spacing:.08em; padding-top:8px;">⚬ NO DATA LOADED</div>',
                    unsafe_allow_html=True
                )

        st.markdown("<br>", unsafe_allow_html=True)

        # Display categorical correlation matrix
        if st.session_state.categorical_correlation_data:
            try:
                import plotly.graph_objects as go
                import pandas as pd

                # Extract correlation matrix from response
                if isinstance(st.session_state.categorical_correlation_data, dict):
                    if 'correlation_matrix' in st.session_state.categorical_correlation_data:
                        corr_data_cat = st.session_state.categorical_correlation_data['correlation_matrix']
                    else:
                        corr_data_cat = st.session_state.categorical_correlation_data
                else:
                    corr_data_cat = st.session_state.categorical_correlation_data

                # Convert to DataFrame if needed
                if isinstance(corr_data_cat, list):
                    df_corr_cat = pd.DataFrame(corr_data_cat)
                elif isinstance(corr_data_cat, dict):
                    df_corr_cat = pd.DataFrame(corr_data_cat)
                else:
                    df_corr_cat = corr_data_cat

                # Create heatmap for categorical correlation (φK typically ranges 0-1)
                fig_corr_cat = go.Figure(data=go.Heatmap(
                    z=df_corr_cat.values,
                    x=df_corr_cat.columns,
                    y=df_corr_cat.index,
                    colorscale=[
                        [0, '#020509'],  # Dark background
                        [0.25, '#0d2a3a'],  # Dark blue
                        [0.5, '#ffaa00'],  # Orange (different from numeric)
                        [0.75, '#ff4060'],  # Pink/Red
                        [1, '#e0f7ff']  # Light
                    ],
                    colorbar=dict(
                        title=dict(
                            text="φ<sub>K</sub>",
                            font=dict(family='Share Tech Mono', color='#ffaa00', size=11)
                        ),
                        tickfont=dict(family='Share Tech Mono', color='#a8d8ea', size=9),
                        thickness=15,
                        len=0.7,
                    ),
                    hovertemplate='%{x} ⟷ %{y}<br>φ<sub>K</sub>: %{z:.3f}<extra></extra>',
                    zmin=0,
                    zmax=1,
                ))

                fig_corr_cat.update_layout(
                    height=500,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Share Tech Mono', color='#a8d8ea', size=9),
                    margin=dict(l=120, r=20, t=40, b=120),
                    xaxis=dict(
                        showgrid=False,
                        color='#ffaa00',
                        tickangle=-45,
                        tickfont=dict(size=9)
                    ),
                    yaxis=dict(
                        showgrid=False,
                        color='#ffaa00',
                        tickfont=dict(size=9)
                    ),
                )

                st.plotly_chart(fig_corr_cat, use_container_width=True, config={'displayModeBar': True})

                # Statistics panel
                st.markdown('<div class="hud-label" style="margin-top:16px;">CATEGORICAL CORRELATION STATISTICS</div>',
                            unsafe_allow_html=True)

                stat_col1_cat, stat_col2_cat, stat_col3_cat = st.columns(3)

                # Get correlation values (excluding diagonal)
                corr_values_cat = df_corr_cat.values[~np.eye(df_corr_cat.shape[0], dtype=bool)]

                with stat_col1_cat:
                    st.markdown(
                        f'<div class="hud-panel" style="padding:12px;">'
                        f'<div class="hud-label">AVG φ<sub>K</sub></div>'
                        f'<div class="hud-value" style="font-size:1.2rem; color:#ffaa00; text-shadow:0 0 18px rgba(255,170,0,.45);">{corr_values_cat.mean():.3f}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                with stat_col2_cat:
                    st.markdown(
                        f'<div class="hud-panel" style="padding:12px;">'
                        f'<div class="hud-label">MAX φ<sub>K</sub></div>'
                        f'<div class="hud-value" style="font-size:1.2rem; color:#ff4060; text-shadow:0 0 18px rgba(255,64,96,.45);">{corr_values_cat.max():.3f}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                with stat_col3_cat:
                    st.markdown(
                        f'<div class="hud-panel" style="padding:12px;">'
                        f'<div class="hud-label">FEATURES</div>'
                        f'<div class="hud-value" style="font-size:1.2rem;">{len(df_corr_cat.columns)}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            except Exception as e:
                st.markdown(
                    f'<div style="font-family:\'Share Tech Mono\',monospace; font-size:.75rem; '
                    f'color:#ff4060; padding:20px; border:1px solid #ff4060; border-radius:2px;">'
                    f'✗ VISUALIZATION ERROR<br><span style="font-size:.65rem;">{str(e)}</span></div>',
                    unsafe_allow_html=True
                )
        else:
            # Empty state
            st.markdown(
                '<div style="text-align:center; padding:60px 20px; '
                'border:1px dashed #0d2a3a; border-radius:2px;">'
                '<div style="font-family:\'Orbitron\',sans-serif; font-size:1.2rem; '
                'color:#1a3a4a; margin-bottom:8px;">⬡ NO CORRELATION DATA</div>'
                '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.7rem; '
                'color:#1a3a4a; letter-spacing:.1em;">CLICK FETCH CORRELATION TO LOAD MATRIX</div>'
                '</div>',
                unsafe_allow_html=True
            )

    # ── TAB 3: Activity log ───────────────────────────────────────────────────
    with tab3:
        level_map = {"OK": "status-ok", "WARN": "status-warn", "ERR": "status-err", "INFO": ""}
        log_html = '<div style="font-family:\'Share Tech Mono\',monospace; font-size:.78rem; line-height:1.9;">'
        for lvl, msg in reversed(st.session_state.log[-30:]):
            ts   = (now - timedelta(seconds=random.randint(5, 600))).strftime('%H:%M:%S')
            cls  = level_map.get(lvl, "")
            badge_color = {"OK":"#00ff9d","WARN":"#ffaa00","ERR":"#ff4060","INFO":"#00d4ff"}.get(lvl,"#a8d8ea")
            log_html += (
                f'<div style="padding:3px 0; border-bottom:1px solid rgba(13,42,58,.4);">'
                f'<span style="color:#1a3a4a;">{ts}</span> '
                f'<span style="background:{badge_color}22; color:{badge_color}; '
                f'padding:1px 6px; border-radius:1px; font-size:.65rem;">{lvl}</span> '
                f'<span style="color:#a8d8ea;"> {msg}</span>'
                f'</div>'
            )
        log_html += '</div>'
        st.markdown(log_html, unsafe_allow_html=True)

        new_log_col1, new_log_col2 = st.columns([3, 1])
        with new_log_col1:
            new_event = st.text_input("", placeholder="Inject log entry…", label_visibility="collapsed")
        with new_log_col2:
            if st.button("TRANSMIT", use_container_width=True):
                if new_event:
                    st.session_state.log.append(("INFO", new_event))

# ── SIDE PANEL ─────────────────────────────────────────────────────────────────
with side_col:

    # Model selector
    st.markdown('<div class="hud-panel">', unsafe_allow_html=True)
    st.markdown('<div class="hud-label">ACTIVE MODEL</div>', unsafe_allow_html=True)
    model = st.selectbox("", ["NEXUS-7B", "NEXUS-13B", "NEXUS-70B", "NEXUS-VISION"],
                         index=["NEXUS-7B","NEXUS-13B","NEXUS-70B","NEXUS-VISION"].index(st.session_state.model_active),
                         label_visibility="collapsed")
    st.session_state.model_active = model
    infer = st.session_state.inference_count + random.randint(0, 200)
    st.session_state.inference_count = infer
    st.markdown(f'<div class="hud-sub" style="margin-top:10px;">'
                f'<span class="hud-label">INFERENCES</span><br>'
                f'<span style="font-family:\'Orbitron\',sans-serif; font-size:1.1rem; color:var(--text-hi); '
                f'text-shadow:var(--glow);">{infer:,}</span>'
                f'</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Resource gauges
    st.markdown('<div class="hud-label" style="margin:12px 0 6px;">RESOURCE ALLOCATION</div>', unsafe_allow_html=True)
    resources = [
        ("VRAM",   round(jitter(87, .05))),
        ("DISK I/O", round(jitter(43, .2))),
        ("NET BW",  round(jitter(61, .15))),
        ("CACHE",   round(jitter(72, .08))),
    ]
    for name, val in resources:
        color = "#00ff9d" if val < 70 else "#ffaa00" if val < 90 else "#ff4060"
        st.markdown(
            f'<div style="display:flex; justify-content:space-between; margin-bottom:2px;">'
            f'<span style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; '
            f'color:var(--accent); letter-spacing:.1em;">{name}</span>'
            f'<span style="font-family:\'Share Tech Mono\',monospace; font-size:.62rem; color:{color};">{val}%</span>'
            f'</div>', unsafe_allow_html=True
        )
        st.progress(val / 100)

    st.markdown("<br>", unsafe_allow_html=True)

    # Alert feed
    st.markdown('<div class="hud-label" style="margin-bottom:6px;">ALERT FEED</div>', unsafe_allow_html=True)
    alerts = [
        ("status-ok",   "Checkpoint saved"),
        ("status-ok",   "Health check passed"),
        ("status-warn", "Memory pressure ↑"),
        ("status-ok",   "Rate limiter reset"),
        ("status-err",  "Node-7 timeout"),
        ("status-ok",   "Failover resolved"),
    ]
    random.shuffle(alerts)
    alert_html = '<div style="font-family:\'Rajdhani\',sans-serif; font-size:.82rem;">'
    for cls, msg in alerts[:5]:
        dot_color = {"status-ok":"#00ff9d","status-warn":"#ffaa00","status-err":"#ff4060"}[cls]
        alert_html += (
            f'<div style="padding:4px 0; border-bottom:1px solid rgba(13,42,58,.5);">'
            f'<span style="color:{dot_color};">●</span> {msg}'
            f'</div>'
        )
    alert_html += '</div>'
    st.markdown(alert_html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Control buttons
    if st.button("⟳  REFRESH TELEMETRY", use_container_width=True):
        st.session_state.tick += 1
        st.rerun()
    if st.button("▶  RUN DIAGNOSTICS", use_container_width=True):
        with st.spinner("Running diagnostics…"):
            time.sleep(1.2)
        st.session_state.log.append(("OK", "Diagnostics passed — all subsystems nominal"))
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
#  BOTTOM ROW: Queue + Pipeline + Footer
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
b1, b2, b3 = st.columns(3)

with b1:
    st.markdown('<div class="hud-label">REQUEST QUEUE DEPTH</div>', unsafe_allow_html=True)
    queue_data = [random.randint(2, 40) for _ in range(12)]
    try:
        import plotly.graph_objects as go
        fig3 = go.Figure(go.Bar(
            x=[f"W{i+1}" for i in range(12)],
            y=queue_data,
            marker=dict(
                color=queue_data,
                colorscale=[[0,'#00ff9d'],[0.6,'#ffaa00'],[1,'#ff4060']],
                cmin=0, cmax=40,
                line=dict(width=0),
            ),
            hovertemplate='Worker %{x}: %{y} reqs<extra></extra>',
        ))
        fig3.update_layout(
            height=160, paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=0,r=0,t=4,b=0), showlegend=False,
            font=dict(family='Share Tech Mono', color='#a8d8ea', size=9),
        )
        fig3.update_xaxes(showgrid=False, color='#1a3a4a')
        fig3.update_yaxes(showgrid=True, gridcolor='rgba(13,42,58,.5)', color='#1a3a4a')
        st.plotly_chart(fig3, use_container_width=True, config={'displayModeBar':False})
    except ImportError:
        import pandas as pd
        st.bar_chart(pd.DataFrame({"queue": queue_data}), height=160)

with b2:
    st.markdown('<div class="hud-label">PIPELINE STAGES</div>', unsafe_allow_html=True)
    stages = [
        ("TOKENISE",  round(jitter(.8,.1),2)),
        ("EMBED",     round(jitter(2.1,.08),2)),
        ("ATTENTION", round(jitter(8.4,.07),2)),
        ("DECODE",    round(jitter(3.2,.12),2)),
        ("DETOKENISE",round(jitter(.5,.15),2)),
    ]
    total_ms = sum(v for _,v in stages)
    for name, ms in stages:
        pct = ms / total_ms
        st.markdown(
            f'<div style="display:flex; justify-content:space-between; margin-bottom:3px;">'
            f'<span style="font-family:\'Share Tech Mono\',monospace;font-size:.65rem;color:var(--accent);letter-spacing:.08em;">{name}</span>'
            f'<span style="font-family:\'Share Tech Mono\',monospace;font-size:.65rem;color:var(--text-hi);">{ms:.2f}ms</span>'
            f'</div>', unsafe_allow_html=True
        )
        st.progress(pct)

with b3:
    st.markdown('<div class="hud-label">SYSTEM HEALTH MATRIX</div>', unsafe_allow_html=True)
    subsystems = {
        "Inference Engine": "OK",
        "Memory Manager":   random.choice(["OK","OK","WARN"]),
        "Network Fabric":   "OK",
        "Storage Backend":  random.choice(["OK","WARN"]),
        "Auth Gateway":     "OK",
        "Telemetry Sink":   "OK",
    }
    health_html = '<div style="font-family:\'Rajdhani\',sans-serif; font-size:.85rem; line-height:2;">'
    for name, status in subsystems.items():
        dot_color = {"OK":"#00ff9d","WARN":"#ffaa00","ERR":"#ff4060"}[status]
        health_html += (
            f'<div style="display:flex; justify-content:space-between; '
            f'border-bottom:1px solid rgba(13,42,58,.4); padding:1px 0;">'
            f'<span style="color:var(--text);">{name}</span>'
            f'<span style="color:{dot_color}; font-family:\'Share Tech Mono\',monospace; '
            f'font-size:.65rem;">{status}</span></div>'
        )
    health_html += '</div>'
    st.markdown(health_html, unsafe_allow_html=True)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    f'<div style="text-align:center; font-family:\'Share Tech Mono\',monospace; '
    f'font-size:.6rem; color:var(--dim); letter-spacing:.2em;">'
    f'NEXUS AI CONTROL INTERFACE // BUILD 2.4.1 // TICK {st.session_state.tick:04d} '
    f'// {now.strftime("%Y-%m-%d %H:%M:%S UTC")}'
    f'<span class="blink"> ▮</span></div>',
    unsafe_allow_html=True
)
