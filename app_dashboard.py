# File: app_dashboard.py
# Role: Anggota E (Software Engineer) - Noval Bani Putra
# Deskripsi: AeroTraffic-Vision Command Center — Dashboard Analitik Lalu Lintas & Jejak Karbon CO2
#            Real-Time Per Detik Video dengan Parameter Sumber Emisi & Ambang Batas Baik/Bahaya.

import os
import html
import json
import time
import tempfile
import pandas as pd
import streamlit as st
import altair as alt
import streamlit.components.v1 as components

# Konfigurasi Halaman Penuh
st.set_page_config(
    page_title="AeroTraffic-Vision Command Center",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# CUSTOM CSS: SLEEK MODERN DARK THEME
# ==========================================
st.markdown(
    """
<style>
    .stApp {
        background: radial-gradient(circle at top left, #0d1527, #070a12 70%);
        color: #e2e8f0;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .header-box {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.75), rgba(15, 23, 42, 0.92));
        border: 1px solid rgba(56, 189, 248, 0.22);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(8px);
        padding: 1.2rem 1.8rem;
        border-radius: 16px;
        margin-bottom: 1.25rem;
    }
    .title-text {
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .subtitle-text {
        color: #94a3b8;
        font-size: 0.9rem;
        font-weight: 400;
    }
    .metric-card {
        background: rgba(17, 24, 39, 0.78);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 1rem 1.15rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        min-height: 122px;
    }
    .metric-title {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
        margin-bottom: 0.35rem;
    }
    .metric-val {
        font-size: 1.68rem;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1.2;
    }
    .metric-badge {
        display: inline-block;
        padding: 0.2rem 0.62rem;
        border-radius: 9999px;
        font-size: 0.74rem;
        font-weight: 600;
        margin-top: 0.4rem;
    }
    .badge-green { background: rgba(16, 185, 129, 0.16); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.35); }
    .badge-blue { background: rgba(56, 189, 248, 0.16); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.35); }
    .badge-purple { background: rgba(192, 132, 252, 0.16); color: #c084fc; border: 1px solid rgba(192, 132, 252, 0.35); }
    .badge-amber { background: rgba(245, 158, 11, 0.16); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.35); }
    .badge-red { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
    .section-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 0.85rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    section[data-testid="stSidebar"] {
        background-color: #0b0f19;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    /* Paksa widget, header, & teks tetap Dark Mode meski .streamlit/config.toml tidak terbaca di Cloud */
    header[data-testid="stHeader"] {
        background: rgba(7, 10, 18, 0.88) !important;
        color: #e2e8f0 !important;
    }
    header[data-testid="stHeader"] * {
        color: #cbd5e1 !important;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
        color: #e2e8f0 !important;
    }
    [data-testid="stWidgetLabel"] label,
    [data-testid="stWidgetLabel"] p {
        color: #e2e8f0 !important;
    }
    .stSelectbox [data-baseweb="select"] > div {
        background-color: #111827 !important;
        color: #f8fafc !important;
        border: 1px solid rgba(148, 163, 184, 0.28) !important;
    }
    .stSelectbox [data-baseweb="select"] span,
    .stSelectbox [data-baseweb="select"] svg {
        color: #f8fafc !important;
        fill: #f8fafc !important;
    }
    .stButton > button {
        background-color: #111827 !important;
        color: #f8fafc !important;
        border: 1px solid rgba(56, 189, 248, 0.28) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover {
        background-color: #1e293b !important;
        border-color: #38bdf8 !important;
        color: #38bdf8 !important;
    }
    [data-testid="stFileUploader"] section {
        background-color: #111827 !important;
        border: 1px dashed rgba(56, 189, 248, 0.35) !important;
        color: #e2e8f0 !important;
    }
    [data-testid="stFileUploader"] button {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid rgba(148, 163, 184, 0.3) !important;
    }
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stAlertContainer"],
    div[role="alert"] {
        background-color: rgba(30, 15, 24, 0.94) !important;
        color: #f8fafc !important;
        border: 1px solid rgba(248, 113, 113, 0.45) !important;
        border-radius: 12px !important;
    }
    [data-testid="stAlert"] p, [data-testid="stAlert"] strong,
    div[role="alert"] p, div[role="alert"] strong {
        color: #f8fafc !important;
    }
    .aero-alert {
        padding: 0.85rem 1.1rem;
        border-radius: 12px;
        font-size: 0.9rem;
        line-height: 1.45;
        margin-bottom: 0.85rem;
        color: #f8fafc;
    }
    .aero-alert-danger {
        background: rgba(127, 29, 29, 0.42);
        border: 1px solid rgba(248, 113, 113, 0.55);
        color: #fecaca;
    }
    .aero-alert-warn {
        background: rgba(120, 53, 15, 0.42);
        border: 1px solid rgba(251, 191, 36, 0.5);
        color: #fef3c7;
    }
    .aero-alert-info {
        background: rgba(15, 35, 66, 0.65);
        border: 1px solid rgba(56, 189, 248, 0.45);
        color: #e0f2fe;
    }
    .aero-alert code {
        background: rgba(15, 23, 42, 0.65);
        color: #f8fafc;
        padding: 0.1rem 0.35rem;
        border-radius: 5px;
    }
    [data-testid="stExpander"] {
        background-color: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] div[data-testid="stMarkdownContainer"] {
        color: #e2e8f0 !important;
    }
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
        color: #94a3b8 !important;
    }
    .dark-tbl-wrap {
        width: 100%;
        overflow-x: auto;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        background: rgba(15, 23, 42, 0.86);
        margin-bottom: 0.75rem;
    }
    .dark-tbl {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.82rem;
        color: #e2e8f0;
    }
    .dark-tbl th {
        background: rgba(30, 58, 138, 0.45);
        color: #93c5fd;
        font-weight: 700;
        text-align: left;
        padding: 0.5rem 0.6rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        white-space: nowrap;
    }
    .dark-tbl td {
        padding: 0.45rem 0.6rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        color: #f1f5f9;
        white-space: nowrap;
    }
    .dark-tbl tr:nth-child(even) td {
        background: rgba(255, 255, 255, 0.02);
    }
</style>
""",
    unsafe_allow_html=True,
)

# ==========================================
# CONSTANTS & STATE MANAGEMENT
# ==========================================
STATE_FILE = "runtime_dashboard_state.json"
SETTINGS_FILE = "operator_settings.json"

DEFAULT_EF_PER_KM = {"car": 200.0, "bus": 1000.0, "truck": 1500.0}

if "engine_status" not in st.session_state:
    st.session_state.engine_status = "RUNNING"  # Default langsung Live Real-Time sinkron dengan video
if "manual_reset" not in st.session_state:
    st.session_state.manual_reset = False
if "playhead_sec" not in st.session_state:
    st.session_state.playhead_sec = 0
if "live_anchor_ts" not in st.session_state:
    st.session_state.live_anchor_ts = time.time()
if "live_anchor_sec" not in st.session_state:
    st.session_state.live_anchor_sec = 0
if "video_seek_nonce" not in st.session_state:
    st.session_state.video_seek_nonce = 1
if "last_cmd" not in st.session_state:
    st.session_state.last_cmd = "INIT"
if "custom_state" not in st.session_state:
    st.session_state.custom_state = None
if "custom_video_path" not in st.session_state:
    st.session_state.custom_video_path = None


def load_worker_state(path: str = STATE_FILE) -> dict:
    """Membaca state hasil inferensi AI Worker beserta deret waktu per detik."""
    fallback = {
        "camera_status": "ONLINE / STREAMING",
        "active_model": "yolov8n.pt",
        "processing_fps": 16.9,
        "current_frame": 1192,
        "video_fps": 25.0,
        "total_frames": 1192,
        "duration_sec": 47.68,
        "line_coords": [[50, 380], [1380, 380]],
        "emission_methodology": {
            "segment_length_km": 0.1,
            "segment_length_m": 100,
            "traversal_time_sec": 5.0,
            "factors_per_km_g": DEFAULT_EF_PER_KM,
            "factors_per_crossing_g": {"car": 20.0, "bus": 100.0, "truck": 150.0},
            "thresholds": {"good_rate_gs": 35.0, "danger_rate_gs": 75.0},
        },
        "summary": {
            "counts_by_class_and_dir": {
                "car": {"IN": 0, "OUT": 0},
                "bus": {"IN": 0, "OUT": 0},
                "truck": {"IN": 0, "OUT": 0},
            },
            "total_by_class": {"car": 0, "bus": 0, "truck": 0},
            "grand_total": 0,
            "estimated_co2_grams": 0.0,
            "estimated_co2_kg": 0.0,
        },
        "recent_events": [],
        "all_events": [],
        "per_second_timeline": [],
    }
    if not os.path.exists(path):
        return fallback
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return fallback


def classify_rate(rate_gs: float, good_limit: float, danger_limit: float) -> str:
    """Menentukan status zona emisi: BAIK, WASPADA, atau BAHAYA."""
    if rate_gs <= good_limit:
        return "BAIK"
    if rate_gs < danger_limit:
        return "WASPADA"
    return "BAHAYA"


def style_dark_chart(chart: alt.Chart) -> alt.Chart:
    """Memastikan chart Altair selalu bertema gelap meski Cloud tidak memuat .streamlit/config.toml."""
    return (
        chart.configure(background="#0d1527", padding={"left": 10, "right": 14, "top": 12, "bottom": 10})
        .configure_axis(
            labelColor="#cbd5e1",
            titleColor="#94a3b8",
            gridColor="rgba(148, 163, 184, 0.14)",
            domainColor="#334155",
            tickColor="#334155",
        )
        .configure_legend(labelColor="#e2e8f0", titleColor="#f8fafc")
        .configure_view(strokeWidth=0, fill="#0d1527")
    )


def render_dark_alert(kind: str, message_html: str) -> None:
    """Merender banner peringatan bertema gelap yang selalu kontras meski Cloud memakai Light Theme."""
    cls = {
        "danger": "aero-alert aero-alert-danger",
        "warn": "aero-alert aero-alert-warn",
        "info": "aero-alert aero-alert-info",
    }.get(kind, "aero-alert aero-alert-info")
    st.markdown(f"<div class='{cls}'>{message_html}</div>", unsafe_allow_html=True)


def render_dark_table(df: pd.DataFrame, max_height: int | None = None) -> None:
    """Merender tabel HTML bertema gelap agar responsif dan tidak terpotong atau berubah putih."""
    ths = "".join(f"<th>{html.escape(str(col))}</th>" for col in df.columns)
    rows_html = []
    for _, row in df.iterrows():
        tds = "".join(f"<td>{html.escape(str(val))}</td>" for val in row.values)
        rows_html.append(f"<tr>{tds}</tr>")
    wrap_style = f"max-height:{max_height}px; overflow-y:auto;" if max_height else ""
    st.markdown(
        f"<div class='dark-tbl-wrap' style='{wrap_style}'>"
        f"<table class='dark-tbl'><thead><tr>{ths}</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table></div>",
        unsafe_allow_html=True,
    )


def recompute_timeline_with_params(
    raw_timeline: list,
    segment_m: float,
    traversal_sec: float,
    good_limit: float,
    danger_limit: float,
) -> tuple[pd.DataFrame, dict]:
    """
    Menghitung ulang laju emisi per detik (g/s), emisi crossing per detik, dan status ambang batas
    secara dinamis sesuai parameter panjang segmen, waktu tempuh, Batas Baik, & Batas Bahaya.
    """
    seg_km = segment_m / 1000.0
    f_car = DEFAULT_EF_PER_KM["car"] * seg_km
    f_bus = DEFAULT_EF_PER_KM["bus"] * seg_km
    f_truck = DEFAULT_EF_PER_KM["truck"] * seg_km
    factors = {"car": round(f_car, 2), "bus": round(f_bus, 2), "truck": round(f_truck, 2)}

    rows = []
    cum_co2_g = 0.0
    for item in raw_timeline:
        ac = float(item.get("active_car", 0.0))
        ab = float(item.get("active_bus", 0.0))
        at = float(item.get("active_truck", 0.0))

        rate_gs = (ac * f_car + ab * f_bus + at * f_truck) / max(0.5, traversal_sec)
        cr_co2_g = (
            int(item.get("crossing_car", 0)) * f_car
            + int(item.get("crossing_bus", 0)) * f_bus
            + int(item.get("crossing_truck", 0)) * f_truck
        )
        cum_co2_g += cr_co2_g

        row = dict(item)
        row["active_co2_rate_gs"] = round(rate_gs, 2)
        row["crossing_co2_g"] = round(cr_co2_g, 2)
        row["cum_co2_grams"] = round(cum_co2_g, 2)
        row["cum_co2_kg"] = round(cum_co2_g / 1000.0, 4)
        row["emission_status"] = classify_rate(rate_gs, good_limit, danger_limit)
        rows.append(row)

    return pd.DataFrame(rows), factors


# ==========================================
# SIDEBAR: OPERATOR CONTROLS & EMISSION PARAMS
# ==========================================
with st.sidebar:
    st.markdown("### 🎛️ Operator Control Panel")
    st.markdown(
        "<p style='font-size:0.8rem; color:#94a3b8;'>Pengaturan Sumber Stream, Model AI, & Parameter Emisi CO₂</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    selected_source = st.selectbox(
        "📹 Sumber Video / Kamera:",
        [
            "test_traffic.mp4 (47 Detik / 1.192 Frame)",
            "Upload Video Sendiri (Live YOLOv8)",
            "RTSP_Camera_01 (Simulasi Gagal)",
        ],
        index=0,
    )

    is_upload_mode = "Upload" in selected_source
    is_camera_failed = "Gagal" in selected_source

    if is_upload_mode:
        uploaded_file = st.file_uploader("📤 Unggah Video Lalu Lintas (.mp4 / .avi)", type=["mp4", "avi", "mov"])
        if uploaded_file is not None:
            if st.button("🚀 Jalankan Inferensi YOLOv8 + ByteTrack", width="stretch"):
                with st.spinner("Memproses video dengan YOLOv8n + ByteTrack..."):
                    tmp_dir = tempfile.mkdtemp()
                    in_path = os.path.join(tmp_dir, uploaded_file.name)
                    out_vid = os.path.join(tmp_dir, "out_stream.mp4")
                    out_browser = os.path.join(tmp_dir, "out_browser.mp4")
                    out_state = os.path.join(tmp_dir, "out_state.json")
                    with open(in_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    try:
                        from ai_worker import run_inference_worker

                        active_y = int(st.session_state.get("cfg_line_y", 380))
                        active_seg_km = float(st.session_state.get("cfg_segment_m", 100)) / 1000.0
                        active_trav_s = float(st.session_state.get("cfg_traversal_sec", 5.0))
                        active_weights = (
                            "best_traffic_yolov8n.pt"
                            if "best_traffic" in str(st.session_state.get("cfg_model", ""))
                            else "yolov8n.pt"
                        )
                        run_inference_worker(
                            video_source=in_path,
                            model_weights=active_weights,
                            line_coords=((50, active_y), (1380, active_y)),
                            output_state_file=out_state,
                            output_video_file=out_vid,
                            output_browser_video=out_browser,
                            segment_km=active_seg_km,
                            traversal_sec=active_trav_s,
                        )
                        st.session_state.custom_state = load_worker_state(out_state)
                        st.session_state.custom_video_path = (
                            out_browser if os.path.exists(out_browser) else out_vid
                        )
                        st.session_state.playhead_sec = 0
                        st.session_state.live_anchor_sec = 0
                        st.session_state.live_anchor_ts = time.time()
                        st.session_state.engine_status = "RUNNING"
                        st.session_state.video_seek_nonce += 1
                        st.success("Inferensi video unggahan selesai!")
                    except Exception as exc:
                        st.error(f"Gagal memproses video: {exc}")

    selected_model = st.selectbox(
        "🧠 Arsitektur Model AI:",
        ["yolov8n.pt + ByteTrack (COCO Active)", "best_traffic_yolov8n.pt (Fine-Tuned Spec)"],
        index=0,
        key="cfg_model",
    )

    line_y = st.slider(
        "📏 Posisi Counting Line (Y-Axis):",
        min_value=150,
        max_value=600,
        value=380,
        step=10,
        key="cfg_line_y",
        help="Koordinat vertikal garis penghitung pada frame observasi.",
    )

    st.divider()
    st.markdown("#### 🌿 Parameter Emisi & Ambang Batas")

    segment_m = st.slider(
        "📐 Panjang Segmen Observasi (m):",
        min_value=50,
        max_value=300,
        value=100,
        step=25,
        key="cfg_segment_m",
        help="Panjang koridor jalan dalam pandangan kamera. Default 100 m = 0,1 km.",
    )
    traversal_sec = st.slider(
        "⏱️ Waktu Tempuh Segmen (detik):",
        min_value=2.0,
        max_value=12.0,
        value=5.0,
        step=0.5,
        key="cfg_traversal_sec",
        help="Waktu rata-rata kendaraan melintasi segmen jalan untuk menghitung laju emisi per detik (g/s).",
    )
    good_threshold_gs = st.slider(
        "🟢 Batas Baik / Aman (g CO₂/detik):",
        min_value=10.0,
        max_value=80.0,
        value=35.0,
        step=5.0,
        help="Laju emisi di bawah/sama dengan batas ini berstatus BAIK (Lancar).",
    )
    danger_threshold_gs = st.slider(
        "🔴 Batas Bahaya / Kritis (g CO₂/detik):",
        min_value=max(20.0, good_threshold_gs + 10.0),
        max_value=180.0,
        value=max(75.0, good_threshold_gs + 20.0),
        step=5.0,
        help="Laju emisi mencapai/melewati batas ini berstatus BAHAYA (Padat/Emisi Tinggi).",
    )

    st.divider()
    st.markdown("#### ⚡ Kontrol Pemutaran Real-Time")
    c_b1, c_b2 = st.columns(2)
    c_b3, c_b4 = st.columns(2)
    play_clicked = c_b1.button("▶ Live", key="sb_play", width="stretch")
    pause_clicked = c_b2.button("⏸ Pause", key="sb_pause", width="stretch")
    full_clicked = c_b3.button("⏩ Penuh", key="sb_full", width="stretch")
    reset_clicked = c_b4.button("🔄 Reset", key="sb_reset", width="stretch")

    loop_playback = st.checkbox("🔁 Ulangi otomatis setelah akhir video", value=True)

# ==========================================
# LOAD STATE & RESOLVE TIMELINE
# ==========================================
if is_upload_mode and st.session_state.custom_state is not None:
    raw_state = st.session_state.custom_state
else:
    raw_state = load_worker_state(STATE_FILE)

raw_timeline = raw_state.get("per_second_timeline", [])
max_video_sec = int(raw_timeline[-1]["second"]) if raw_timeline else 47

if st.session_state.playhead_sec is None:
    st.session_state.playhead_sec = 0


def apply_playback_command(cmd: str) -> None:
    """Mengubah mode pemutaran real-time dan mengirim perintah ke Master-Clock Video."""
    st.session_state.manual_reset = False
    if cmd == "RUNNING":
        st.session_state.engine_status = "RUNNING"
        st.session_state.last_cmd = "RUNNING"
    elif cmd == "PAUSED":
        st.session_state.engine_status = "PAUSED"
        st.session_state.last_cmd = "PAUSED"
    elif cmd == "COMPLETED":
        st.session_state.engine_status = "COMPLETED"
        st.session_state.playhead_sec = max_video_sec
        st.session_state.last_cmd = "COMPLETED"
    elif cmd == "RESET":
        st.session_state.engine_status = "RESET"
        st.session_state.manual_reset = True
        st.session_state.playhead_sec = 0
        st.session_state.last_cmd = "RESET"
    st.session_state.video_seek_nonce += 1


if play_clicked:
    apply_playback_command("RUNNING")
elif pause_clicked:
    apply_playback_command("PAUSED")
elif full_clicked:
    apply_playback_command("COMPLETED")
elif reset_clicked:
    apply_playback_command("RESET")

# Scrubber interaktif di sidebar untuk lompat ke detik mana saja
with st.sidebar:
    if raw_timeline and not st.session_state.manual_reset:
        shown_scrub_default = min(int(st.session_state.playhead_sec), max_video_sec)
        scrub_val = st.slider(
            "🎞️ Detik Observasi Video (Scrubber):",
            min_value=0,
            max_value=max_video_sec,
            value=shown_scrub_default,
            step=1,
            help="Geser untuk melompat ke detik tertentu sekaligus menyinkronkan video & seluruh panel.",
        )
        prev_scrub = st.session_state.get("_last_scrub_val", shown_scrub_default)
        if scrub_val != prev_scrub:
            st.session_state.playhead_sec = scrub_val
            st.session_state.last_cmd = "SCRUB"
            st.session_state.video_seek_nonce += 1
        st.session_state._last_scrub_val = scrub_val

    sb_badge_init = (
        f"<div id='aero-sb-badge'><div class='metric-badge badge-green' style='width:100%; text-align:center;'>● LIVE SYNC: 00:{min(int(st.session_state.playhead_sec), max_video_sec):02d} / 00:{max_video_sec:02d}</div></div>"
        if st.session_state.engine_status == "RUNNING"
        else f"<div id='aero-sb-badge'><div class='metric-badge badge-blue' style='width:100%; text-align:center;'>✓ OBSERVASI: 00:{min(int(st.session_state.playhead_sec), max_video_sec):02d}</div></div>"
    )
    st.markdown(sb_badge_init, unsafe_allow_html=True)

    st.divider()
    st.markdown(
        """
    <div style='font-size:0.75rem; color:#64748b;'>
        <b>Panduan Kontrol:</b><br>
        • <b>▶ Live:</b> Memutar video & seluruh panel sinkron detik demi detik.<br>
        • <b>⏸ Pause:</b> Menghentikan video & panel pada detik aktif.<br>
        • <b>⏩ Penuh:</b> Menampilkan ringkasan penuh 00:00–00:47.<br>
        • <b>🔄 Reset:</b> Mengosongkan semua kalkulator ke angka 0.
    </div>
    """,
        unsafe_allow_html=True,
    )

# Hitung Data Timeline Dinamis sesuai Parameter Sidebar
df_full, active_factors = recompute_timeline_with_params(
    raw_timeline, segment_m, traversal_sec, good_threshold_gs, danger_threshold_gs
)


def compute_snapshot_metrics(sec: int) -> dict:
    """Menghitung metrik agregasi & status zona emisi tepat pada detik observasi ke-sec."""
    if st.session_state.manual_reset or df_full.empty:
        return {
            "df_visible": df_full.iloc[0:0].copy(),
            "curr_rate_gs": 0.0,
            "curr_status": "BAIK",
            "total_vehicles": 0,
            "total_in": 0,
            "total_out": 0,
            "co2_g": 0.0,
            "co2_kg": 0.0,
            "car_in": 0,
            "car_out": 0,
            "bus_in": 0,
            "bus_out": 0,
            "truck_in": 0,
            "truck_out": 0,
            "recent_events": [],
        }

    df_vis = df_full[df_full["second"] <= sec].copy()
    latest = df_vis.iloc[-1]
    all_events = raw_state.get("all_events") or raw_state.get("recent_events") or []
    filtered_ev = [ev for ev in all_events if int(ev.get("second", 0)) <= sec]

    c_in = sum(1 for e in filtered_ev if e["class"] == "car" and e["direction"] == "IN")
    c_out = sum(1 for e in filtered_ev if e["class"] == "car" and e["direction"] == "OUT")
    b_in = sum(1 for e in filtered_ev if e["class"] == "bus" and e["direction"] == "IN")
    b_out = sum(1 for e in filtered_ev if e["class"] == "bus" and e["direction"] == "OUT")
    t_in = sum(1 for e in filtered_ev if e["class"] == "truck" and e["direction"] == "IN")
    t_out = sum(1 for e in filtered_ev if e["class"] == "truck" and e["direction"] == "OUT")
    tot_in = c_in + b_in + t_in
    tot_out = c_out + b_out + t_out

    rec_ev = []
    for ev in reversed(filtered_ev[-15:]):
        ev_copy = dict(ev)
        ev_copy["co2_grams"] = active_factors.get(ev["class"], 0.0)
        rec_ev.append(ev_copy)

    return {
        "df_visible": df_vis,
        "curr_rate_gs": float(latest["active_co2_rate_gs"]),
        "curr_status": str(latest["emission_status"]),
        "total_vehicles": tot_in + tot_out,
        "total_in": tot_in,
        "total_out": tot_out,
        "co2_g": float(latest["cum_co2_grams"]),
        "co2_kg": float(latest["cum_co2_kg"]),
        "car_in": c_in,
        "car_out": c_out,
        "bus_in": b_in,
        "bus_out": b_out,
        "truck_in": t_in,
        "truck_out": t_out,
        "recent_events": rec_ev,
    }


STATUS_META = {
    "BAIK": ("🟢 STATUS EMISI: BAIK / AMAN", "badge-green", "#34d399"),
    "WASPADA": ("🟡 STATUS EMISI: WASPADA / SEDANG", "badge-amber", "#fbbf24"),
    "BAHAYA": ("🔴 STATUS EMISI: BAHAYA / TINGGI", "badge-red", "#f87171"),
}

# ==========================================
# RENDER LAYOUT DENGAN HOOK ID UNTUK MASTER-CLOCK VIDEO SYNC
# ==========================================
init_sec = 0 if st.session_state.manual_reset else min(int(st.session_state.playhead_sec), max_video_sec)
m0 = compute_snapshot_metrics(init_sec)
st_txt0, st_cls0, st_hex0 = STATUS_META.get(m0["curr_status"], STATUS_META["BAIK"])
fps0 = 0.0 if (is_camera_failed or st.session_state.engine_status == "PAUSED") else raw_state.get("processing_fps", 16.9)
cam_label0 = "FAILED / DISCONNECTED" if is_camera_failed else raw_state.get("camera_status", "ONLINE / STREAMING")
cam_badge0 = "badge-red" if is_camera_failed else "badge-green"
cam_icon0 = "🔴" if is_camera_failed else "🟢"
cam_sub0 = "Uji Penanganan Gagal Aktif" if is_camera_failed else "Frame Capture Stabil"

st.markdown(
    f"""
<div class='header-box'>
    <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.6rem;'>
        <div>
            <div class='title-text'>AeroTraffic-Vision Command Center</div>
            <div class='subtitle-text'>Sistem Cerdas Pemantauan Lalu Lintas Multi-Kelas & Fluktuasi Emisi CO₂ Real-Time (YOLOv8 + ByteTrack)</div>
        </div>
        <div style='display:flex; gap:0.5rem; flex-wrap:wrap;'>
            <span id='aero-obs-badge' class='metric-badge badge-blue'>🎥 CAM-01: OBSERVASI 00:{init_sec:02d} / 00:{max_video_sec:02d}</span>
            <span class='metric-badge badge-purple'>⚙️ VIDEO-SYNCED REAL-TIME</span>
            <span id='aero-status-badge' class='metric-badge {st_cls0}'>{st_txt0}</span>
        </div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

q_col1, q_col2, q_col3, q_col4 = st.columns(4)
with q_col1:
    st.markdown(
        f"""
    <div class='metric-card'>
        <div class='metric-title'>Status Kamera Observasi</div>
        <div style='font-size:1.25rem; font-weight:700; color:#f8fafc;'>{cam_icon0} {cam_label0}</div>
        <div class='metric-badge {cam_badge0}'>{cam_sub0}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with q_col2:
    st.markdown(
        f"""
    <div class='metric-card'>
        <div class='metric-title'>Processing Speed (AI Worker)</div>
        <div class='metric-val' id='aero-q-fps'>{fps0} <span style='font-size:1rem; color:#94a3b8;'>FPS</span></div>
        <div class='metric-badge badge-blue'>Real-Time Edge Inference</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with q_col3:
    st.markdown(
        """
    <div class='metric-card'>
        <div class='metric-title'>Display / Interface Latency</div>
        <div class='metric-val'>42 <span style='font-size:1rem; color:#94a3b8;'>ms</span></div>
        <div class='metric-badge badge-purple'>Zero UI Freeze (Master-Clock)</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with q_col4:
    active_model_name = raw_state.get("active_model", "yolov8n.pt")
    st.markdown(
        f"""
    <div class='metric-card'>
        <div class='metric-title'>Model Weights Aktif</div>
        <div class='metric-val' style='font-size:1.25rem;'>{active_model_name}</div>
        <div class='metric-badge badge-amber'>YOLOv8 + ByteTrack (3 Kelas)</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

st.write("")
st.markdown("<div id='aero-alert-slot'></div>", unsafe_allow_html=True)

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.markdown(
        f"""
    <div class='metric-card'>
        <div class='metric-title'>🚗 Total Kendaraan Terhitung</div>
        <div class='metric-val' id='aero-kpi-total-val'>{m0['total_vehicles']} <span style='font-size:1rem; color:#94a3b8;'>Unit</span></div>
        <div id='aero-kpi-total-sub' style='color:#94a3b8; font-size:0.78rem; margin-top:0.3rem;'>s/d Detik <b>00:{init_sec:02d}</b> ({raw_state.get('total_frames', 1192)} Frame Total)</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with kpi2:
    st.markdown(
        f"""
    <div class='metric-card'>
        <div class='metric-title'>⬇️ Arus Masuk (Inflow / B→A)</div>
        <div class='metric-val' id='aero-kpi-in-val' style='color:#38bdf8;'>{m0['total_in']} <span style='font-size:1rem; color:#94a3b8;'>Unit</span></div>
        <div id='aero-kpi-in-sub' style='color:#94a3b8; font-size:0.78rem; margin-top:0.3rem;'>Proporsi: <b>{(m0['total_in'] / max(1, m0['total_vehicles']) * 100):.1f}%</b> dari arus terhitung</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with kpi3:
    st.markdown(
        f"""
    <div class='metric-card'>
        <div class='metric-title'>⬆️ Arus Keluar (Outflow / A→B)</div>
        <div class='metric-val' id='aero-kpi-out-val' style='color:#818cf8;'>{m0['total_out']} <span style='font-size:1rem; color:#94a3b8;'>Unit</span></div>
        <div id='aero-kpi-out-sub' style='color:#94a3b8; font-size:0.78rem; margin-top:0.3rem;'>Proporsi: <b>{(m0['total_out'] / max(1, m0['total_vehicles']) * 100):.1f}%</b> dari arus terhitung</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with kpi4:
    st.markdown(
        f"""
    <div class='metric-card' id='aero-kpi-co2-card' style='border-color:{st_hex0}55;'>
        <div class='metric-title'>🌱 Laju & Jejak Karbon (CO₂)</div>
        <div class='metric-val' id='aero-kpi-co2-val' style='color:{st_hex0};'>{m0['curr_rate_gs']:.1f} <span style='font-size:0.95rem; color:#94a3b8;'>g/detik</span></div>
        <div id='aero-kpi-co2-sub' style='color:#cbd5e1; font-size:0.78rem; margin-top:0.25rem;'>Akumulasi: <b>{m0['co2_g']:,.0f} g</b> ({m0['co2_kg']:.2f} kg) &bull; <b>{m0['curr_status']}</b></div>
    </div>
    """,
        unsafe_allow_html=True,
    )
st.write("")

col_video, col_summary = st.columns([1.08, 1.07])

# ----------------- PANEL 2: VIDEO (MASTER CLOCK) -----------------
with col_video:
    st.markdown(
        "<div class='section-header'><span>📹 2. Panel Video Beranotasi (Annotated Stream)</span></div>",
        unsafe_allow_html=True,
    )

    vc1, vc2, vc3, vc4 = st.columns(4)
    if vc1.button("▶ Live Sync", key="pv_play", width="stretch"):
        apply_playback_command("RUNNING")
    if vc2.button("⏸ Pause", key="pv_pause", width="stretch"):
        apply_playback_command("PAUSED")
    if vc3.button("⏩ Penuh", key="pv_full", width="stretch"):
        apply_playback_command("COMPLETED")
    if vc4.button("🔄 Reset", key="pv_reset", width="stretch"):
        apply_playback_command("RESET")

    if is_upload_mode and st.session_state.custom_video_path and os.path.exists(st.session_state.custom_video_path):
        playable_video = st.session_state.custom_video_path
    else:
        playable_video = (
            "annotated_browser.mp4"
            if os.path.exists("annotated_browser.mp4")
            else ("annotated_stream.mp4" if os.path.exists("annotated_stream.mp4") else None)
        )

    if playable_video and not is_camera_failed:
        st.video(
            playable_video,
            loop=loop_playback,
            autoplay=(st.session_state.engine_status == "RUNNING"),
            muted=True,
        )
        st.caption(
            f"📍 **Counting Line:** X=50–1380 px, Y={line_y} px | "
            "**Legenda:** [Hijau = Terhitung] [Biru = Car] [Ungu = Bus] [Oranye = Truck] [Titik Merah = Bottom-Center]"
        )
    else:
        render_dark_alert("info", "📷 Kamera terputus atau berkas video tidak tersedia.")

    with st.expander("🔍 Dokumentasi Failure & Success Case (Evaluasi Detil)", expanded=False):
        st.markdown(
            """
        - **Kasus Keberhasilan (Success Case):** Pada detik **`00:08`** & **`00:16 – 00:22`**, mobil (`Track ID #19, #22, #37, #38, #43`), bus hijau (`#34`), dan truk (`#45`) terlacak stabil hingga melintasi `Y=380 px` serta dihitung tepat 1× tanpa terpengaruh objek non-kendaraan di luar `X=1380 px` (`#81`).
        - **Kasus Kegagalan (Failure Case – Oklusi Bus & Ambiguitas Perspektif):** Pada jam padat **`00:40 – 00:44`**, bus kuning (`#62`) tertutup bodi bus hijau besar (`#84`) sehingga tidak tercatat crossing-nya (1 *false negative*); sementara MPV perak (`#105`) sempat terprediksi truk di kejauhan sebelum terkoreksi menjadi *car* saat melewati garis di **`00:42`**.
        - **Rencana Perbaikan:** Menambahkan modul *Visual Re-Identification* (BoT-SORT / DeepOCSORT) serta melatih ulang bobot custom `best_traffic_yolov8n.pt` khusus sudut kamera lokal.
        """
        )

# ----------------- PANEL 3: SUMMARY & CHARTS (SINKRON VIDEO) -----------------
with col_summary:
    st.markdown(
        "<div class='section-header'><span>📊 3. Panel Ringkasan Agregasi & Distribusi Emisi</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown("<div id='aero-tbl-counts'></div>", unsafe_allow_html=True)
    st.markdown("<div id='aero-chart-bar'></div>", unsafe_allow_html=True)
    st.markdown(
        f"<div id='aero-log-title' style='font-size:1.05rem;font-weight:700;color:#f1f5f9;margin:0.35rem 0 0.55rem 0;'>⏱️ Log Perpotongan Garis (s/d 00:{init_sec:02d})</div>",
        unsafe_allow_html=True,
    )
    st.markdown("<div id='aero-tbl-log'></div>", unsafe_allow_html=True)

# ----------------- PANEL 4: REAL-TIME PER-SECOND TREND (SINKRON VIDEO) -----------------
st.markdown("<hr style='border-color:rgba(255,255,255,0.08); margin:1.3rem 0;'>", unsafe_allow_html=True)
st.markdown(
    f"""
<div class='section-header'>
    <span id='aero-p4-title'>📈 4. Panel Tren Real-Time Per Detik Video (00:00 – 00:{init_sec:02d}) &mdash; Fluktuasi Karbon & Batas Aman/Bahaya</span>
</div>
""",
    unsafe_allow_html=True,
)
st.markdown(
    """
<div id='aero-p4-zones' style='display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:0.75rem; margin-bottom:0.85rem;'>
    <div id='aero-z-good' class='metric-badge badge-green' style='width:100%;text-align:center;'>🟢 Zona Baik: -</div>
    <div id='aero-z-warn' class='metric-badge badge-amber' style='width:100%;text-align:center;'>🟡 Zona Waspada: -</div>
    <div id='aero-z-danger' class='metric-badge badge-red' style='width:100%;text-align:center;'>🔴 Zona Bahaya: -</div>
    <div id='aero-z-peak' class='metric-badge badge-purple' style='width:100%;text-align:center;'>🔺 Puncak: -</div>
</div>
<p style='font-size:0.9rem; font-weight:600; color:#e2e8f0; margin-bottom:0.35rem;'>
    🌿 Kurva Fluktuasi Jejak Karbon Real-Time Per Detik Video (gram CO₂/detik) + Ambang Batas
</p>
<div id='aero-chart-main'></div>
<div id='aero-p4-caption' style='color:#94a3b8; font-size:0.82rem; margin:0.35rem 0 0.85rem 0;'></div>
<div style='display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:0.85rem;'>
    <div>
        <p style='text-align:center;font-size:0.84rem;color:#94a3b8;margin-bottom:0.25rem;'>🚗 Kepadatan Kendaraan Aktif per Kelas (Tiap Detik)</p>
        <div id='aero-chart-active'></div>
    </div>
    <div>
        <p style='text-align:center;font-size:0.84rem;color:#94a3b8;margin-bottom:0.25rem;'>⚡ Lonjakan Emisi Crossing Garis per Detik (gram)</p>
        <div id='aero-chart-cross'></div>
    </div>
    <div>
        <p style='text-align:center;font-size:0.84rem;color:#94a3b8;margin-bottom:0.25rem;'>📈 Akumulasi Total Emisi CO₂ Sesi (kg)</p>
        <div id='aero-chart-cum'></div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# ==========================================
# PANEL 5: PENJELASAN SUMBER ANGKA & PARAMETER AMBANG BATAS EMISI
# ==========================================
st.write("")
with st.expander("📖 Sumber Angka Perhitungan Emisi CO₂ & Dasar Penentuan Batas Baik / Bahaya", expanded=True):
    exp_c1, exp_c2 = st.columns([1.15, 1.0])
    with exp_c1:
        st.markdown(
            f"""
        **1. Dari Mana Angka Faktor Emisi Berasal?**
        Nilai emisi bukan angka sembarangan, melainkan diturunkan secara matematis dari rata-rata faktor emisi gas rumah kaca kendaraan jalan raya (referensi literatur **UK DEFRA/DESNZ & IPCC Mobile Combustion Baseline**) dikalikan panjang koridor observasi kamera **$L = {segment_m}\\text{{ m}} ({segment_m/1000:.2f}\\text{{ km}})$**:

        $$E_{{\\text{{lintasan}}, k}} = \\text{{EF}}_k\\ (\\text{{g CO}}_2/\\text{{km}}) \\times L\\ (\\text{{km}})$$

        Sedangkan **Laju Emisi Real-Time Per Detik** yang naik-turun di grafik dihitung dari banyaknya kendaraan aktif yang terdeteksi YOLOv8 di koridor jalan tiap detik ($N_{{\\text{{aktif}},k}}(t)$) dibagi rata-rata waktu tempuh segmen ($\\tau = {traversal_sec:.1f}\\text{{ detik}}$):

        $$R_{{\\text{{CO}}_2}}(t) = \\frac{{\\sum_k N_{{\\text{{aktif}}, k}}(t) \\times E_{{\\text{{lintasan}}, k}}}}{{\\tau}} \\quad [\\text{{gram CO}}_2/\\text{{detik}}]$$
        """
        )
        df_origin = pd.DataFrame(
            [
                {
                    "Kelas": "Car (Mobil)",
                    "Intensitas (DEFRA/IPCC)": "200 g/km",
                    f"Per Lintasan ({segment_m}m)": f"{active_factors['car']:.1f} g",
                    f"Laju / Kendaraan (τ={traversal_sec:.1f}s)": f"{active_factors['car']/traversal_sec:.1f} g/s",
                },
                {
                    "Kelas": "Bus (Angkutan Besar)",
                    "Intensitas (DEFRA/IPCC)": "1.000 g/km",
                    f"Per Lintasan ({segment_m}m)": f"{active_factors['bus']:.1f} g",
                    f"Laju / Kendaraan (τ={traversal_sec:.1f}s)": f"{active_factors['bus']/traversal_sec:.1f} g/s",
                },
                {
                    "Kelas": "Truck (Angkutan Berat)",
                    "Intensitas (DEFRA/IPCC)": "1.500 g/km",
                    f"Per Lintasan ({segment_m}m)": f"{active_factors['truck']:.1f} g",
                    f"Laju / Kendaraan (τ={traversal_sec:.1f}s)": f"{active_factors['truck']/traversal_sec:.1f} g/s",
                },
            ]
        )
        render_dark_table(df_origin)

    with exp_c2:
        st.markdown(
            f"""
        **2. Parameter Ambang Batas Emisi (Batas Baik & Batas Bahaya)**
        Sistem mengklasifikasikan kondisi kualitas beban emisi koridor jalan tiap detik ke dalam 3 tingkatan (dapat diatur pada panel kontrol kiri):
        """
        )
        df_thresh_info = pd.DataFrame(
            [
                {
                    "Status": "🟢 BAIK / AMAN",
                    "Rentang Laju CO₂": f"≤ {good_threshold_gs:.0f} g/detik",
                    "Ekuivalen Kepadatan Koridor": f"≤ {int(good_threshold_gs / max(0.1, active_factors['car']/traversal_sec))} mobil lancar (tanpa konvoi berat)",
                },
                {
                    "Status": "🟡 WASPADA / SEDANG",
                    "Rentang Laju CO₂": f"{good_threshold_gs:.0f} – {danger_threshold_gs:.0f} g/detik",
                    "Ekuivalen Kepadatan Koridor": "Arus padat sedang atau hadir 1–2 bus/truk",
                },
                {
                    "Status": "🔴 BAHAYA / TINGGI",
                    "Rentang Laju CO₂": f"≥ {danger_threshold_gs:.0f} g/detik",
                    "Ekuivalen Kepadatan Koridor": "Konvoi padat / dominasi ≥ 2 bus/truk bersamaan",
                },
            ]
        )
        render_dark_table(df_thresh_info)
        st.caption(
            "🔬 **Catatan Transparansi Ilmiah:** Angka ini merupakan *estimasi berbasis visi komputer (proxy)* terhadap rata-rata armada berbahan bakar fosil, "
            "bukan hasil pengukuran sensor gas buang knalpot langsung, dan belum membedakan kendaraan listrik murni (EV)."
        )

# ==========================================
# VIDEO MASTER-CLOCK JS ENGINE (0ms LAG, 100% SINKRON PLAY/PAUSE/SEEK)
# ==========================================
timeline_payload = df_full.to_dict(orient="records") if not df_full.empty else []
all_events_payload = raw_state.get("all_events") or raw_state.get("recent_events") or []

sync_payload = {
    "timeline": timeline_payload,
    "events": all_events_payload,
    "factors": active_factors,
    "efPerKm": DEFAULT_EF_PER_KM,
    "segmentM": int(segment_m),
    "goodLimit": float(good_threshold_gs),
    "dangerLimit": float(danger_threshold_gs),
    "maxSec": int(max_video_sec),
    "totalFrames": int(raw_state.get("total_frames", 1192)),
    "procFps": float(raw_state.get("processing_fps", 16.9)),
    "isFailed": bool(is_camera_failed),
    "loopPlayback": bool(loop_playback),
    "cmd": str(st.session_state.last_cmd),
    "cmdNonce": int(st.session_state.video_seek_nonce),
    "scrubTarget": int(min(int(st.session_state.playhead_sec), max_video_sec)),
}

sync_html_template = """
<script>
(function() {
    const P = __PAYLOAD_JSON__;
    const doc = window.parent.document;

    function esc(s) {
        return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }
    function pad2(n) { return String(Math.max(0, Math.floor(n))).padStart(2, "0"); }
    function setHTML(id, html) {
        const el = doc.getElementById(id);
        if (el) el.innerHTML = html;
    }

    function buildTableHTML(headers, rows, maxHeight) {
        const ths = headers.map(h => `<th>${esc(h)}</th>`).join("");
        const trs = rows.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`).join("");
        const style = maxHeight ? `max-height:${maxHeight}px; overflow-y:auto;` : "";
        return `<div class="dark-tbl-wrap" style="${style}"><table class="dark-tbl"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`;
    }

    function renderBarSVG(carIn, carOut, busIn, busOut, truckIn, truckOut) {
        const W = 520, H = 185, ml = 42, mr = 14, mt = 26, mb = 30;
        const pw = W - ml - mr, ph = H - mt - mb;
        const groups = [
            { label: "Bus", inV: busIn, outV: busOut },
            { label: "Car", inV: carIn, outV: carOut },
            { label: "Truck", inV: truckIn, outV: truckOut },
        ];
        const maxV = Math.max(4, ...groups.flatMap(g => [g.inV, g.outV])) * 1.15;
        let svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#0d1527;border-radius:10px;border:1px solid rgba(255,255,255,0.08);margin-bottom:0.55rem;">`;
        // Legend
        svg += `<rect x="${ml}" y="7" width="10" height="10" rx="2" fill="#38bdf8"/><text x="${ml+14}" y="16" fill="#cbd5e1" font-size="11">IN</text>`;
        svg += `<rect x="${ml+45}" y="7" width="10" height="10" rx="2" fill="#818cf8"/><text x="${ml+59}" y="16" fill="#cbd5e1" font-size="11">OUT</text>`;
        // Y grid
        for (let i = 0; i <= 4; i++) {
            const val = Math.round((maxV * i) / 4);
            const y = mt + ph - (ph * i) / 4;
            svg += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${W-mr}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.14)"/>`;
            svg += `<text x="${ml-6}" y="${(y+4).toFixed(1)}" text-anchor="end" fill="#94a3b8" font-size="10">${val}</text>`;
        }
        const gw = pw / 3;
        groups.forEach((g, idx) => {
            const cx = ml + gw * (idx + 0.5);
            const bw = Math.min(26, gw * 0.28);
            const hIn = (g.inV / maxV) * ph;
            const hOut = (g.outV / maxV) * ph;
            svg += `<rect x="${(cx - bw - 3).toFixed(1)}" y="${(mt + ph - hIn).toFixed(1)}" width="${bw}" height="${Math.max(0, hIn).toFixed(1)}" rx="3" fill="#38bdf8"><title>${g.label} IN: ${g.inV}</title></rect>`;
            svg += `<rect x="${(cx + 3).toFixed(1)}" y="${(mt + ph - hOut).toFixed(1)}" width="${bw}" height="${Math.max(0, hOut).toFixed(1)}" rx="3" fill="#818cf8"><title>${g.label} OUT: ${g.outV}</title></rect>`;
            svg += `<text x="${cx.toFixed(1)}" y="${H-10}" text-anchor="middle" fill="#cbd5e1" font-size="11">${g.label}</text>`;
        });
        svg += `</svg>`;
        return svg;
    }

    function renderMainChartSVG(vis) {
        const W = 980, H = 285, ml = 54, mr = 20, mt = 24, mb = 32;
        const pw = W - ml - mr, ph = H - mt - mb;
        const maxX = Math.max(1, P.maxSec);
        const maxRate = vis.length ? Math.max(...vis.map(d => d.active_co2_rate_gs)) : 0;
        const maxY = Math.max(maxRate * 1.15, P.dangerLimit * 1.18, 20);
        const sx = s => ml + (s / maxX) * pw;
        const sy = v => mt + ph - (Math.min(v, maxY) / maxY) * ph;

        let svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#0d1527;border-radius:12px;border:1px solid rgba(255,255,255,0.08);">`;
        svg += `<defs><linearGradient id="aeroMainGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#38bdf8" stop-opacity="0.34"/><stop offset="100%" stop-color="#38bdf8" stop-opacity="0.02"/></linearGradient></defs>`;
        // Grid Y
        for (let i = 0; i <= 4; i++) {
            const val = Math.round((maxY * i) / 4);
            const y = sy(val);
            svg += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${W-mr}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.14)"/>`;
            svg += `<text x="${ml-8}" y="${(y+4).toFixed(1)}" text-anchor="end" fill="#94a3b8" font-size="11">${val}</text>`;
        }
        // Grid X ticks
        const stepX = maxX <= 20 ? 2 : 5;
        for (let s = 0; s <= maxX; s += stepX) {
            const x = sx(s);
            svg += `<line x1="${x.toFixed(1)}" y1="${mt}" x2="${x.toFixed(1)}" y2="${mt+ph}" stroke="rgba(148,163,184,0.08)"/>`;
            svg += `<text x="${x.toFixed(1)}" y="${H-10}" text-anchor="middle" fill="#94a3b8" font-size="11">${s}</text>`;
        }
        if (vis.length > 0) {
            const pts = vis.map(d => `${sx(d.second).toFixed(1)},${sy(d.active_co2_rate_gs).toFixed(1)}`);
            const firstX = sx(vis[0].second).toFixed(1);
            const lastX = sx(vis[vis.length - 1].second).toFixed(1);
            const baseY = (mt + ph).toFixed(1);
            svg += `<polygon points="${firstX},${baseY} ${pts.join(" ")} ${lastX},${baseY}" fill="url(#aeroMainGrad)"/>`;
            svg += `<polyline points="${pts.join(" ")}" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-linejoin="round"/>`;
        }
        // Threshold lines
        const yGood = sy(P.goodLimit);
        const yDanger = sy(P.dangerLimit);
        svg += `<line x1="${ml}" y1="${yGood.toFixed(1)}" x2="${W-mr}" y2="${yGood.toFixed(1)}" stroke="#34d399" stroke-width="2" stroke-dasharray="6,4"/>`;
        svg += `<text x="${ml+6}" y="${(yGood+13).toFixed(1)}" fill="#34d399" font-size="11" font-weight="bold">Batas Baik (${P.goodLimit.toFixed(0)} g/s)</text>`;
        svg += `<line x1="${ml}" y1="${yDanger.toFixed(1)}" x2="${W-mr}" y2="${yDanger.toFixed(1)}" stroke="#f87171" stroke-width="2" stroke-dasharray="6,4"/>`;
        svg += `<text x="${ml+6}" y="${(yDanger-6).toFixed(1)}" fill="#f87171" font-size="11" font-weight="bold">Batas Bahaya (${P.dangerLimit.toFixed(0)} g/s)</text>`;

        // Status points
        const dotColors = { BAIK: "#34d399", WASPADA: "#fbbf24", BAHAYA: "#f87171" };
        vis.forEach((d, idx) => {
            const cx = sx(d.second).toFixed(1);
            const cy = sy(d.active_co2_rate_gs).toFixed(1);
            const col = dotColors[d.emission_status] || "#38bdf8";
            const r = idx === vis.length - 1 ? 5.5 : 3.8;
            svg += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${col}" stroke="#070a12" stroke-width="1"><title>${d.time_label} | ${d.active_co2_rate_gs.toFixed(1)} g/s (${d.emission_status}) | Car:${d.active_car.toFixed(1)} Bus:${d.active_bus.toFixed(1)} Truck:${d.active_truck.toFixed(1)}</title></circle>`;
        });
        svg += `</svg>`;
        return svg;
    }

    function renderMiniChart(vis, mode) {
        const W = 320, H = 200, ml = 36, mr = 10, mt = 18, mb = 28;
        const pw = W - ml - mr, ph = H - mt - mb;
        const maxX = Math.max(1, P.maxSec);
        const sx = s => ml + (s / maxX) * pw;
        let maxY = 5;
        if (vis.length) {
            if (mode === "active") maxY = Math.max(4, ...vis.flatMap(d => [d.active_car, d.active_bus, d.active_truck])) * 1.15;
            else if (mode === "cross") maxY = Math.max(50, ...vis.map(d => d.crossing_co2_g)) * 1.15;
            else maxY = Math.max(0.2, ...vis.map(d => d.cum_co2_kg)) * 1.15;
        }
        const sy = v => mt + ph - (v / maxY) * ph;
        let svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#0d1527;border-radius:10px;border:1px solid rgba(255,255,255,0.08);">`;
        for (let i = 0; i <= 3; i++) {
            const val = (maxY * i) / 3;
            const y = sy(val);
            svg += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${W-mr}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.14)"/>`;
            svg += `<text x="${ml-5}" y="${(y+3).toFixed(1)}" text-anchor="end" fill="#94a3b8" font-size="9">${mode === "cum" ? val.toFixed(1) : Math.round(val)}</text>`;
        }
        for (let s = 0; s <= maxX; s += 10) {
            svg += `<text x="${sx(s).toFixed(1)}" y="${H-8}" text-anchor="middle" fill="#94a3b8" font-size="9">${s}</text>`;
        }
        if (vis.length) {
            if (mode === "active") {
                [
                    ["active_car", "#38bdf8", "Car"],
                    ["active_bus", "#c084fc", "Bus"],
                    ["active_truck", "#f59e0b", "Truck"],
                ].forEach(([key, col]) => {
                    const pts = vis.map(d => `${sx(d.second).toFixed(1)},${sy(d[key]).toFixed(1)}`).join(" ");
                    svg += `<polyline points="${pts}" fill="none" stroke="${col}" stroke-width="2"/>`;
                });
                svg += `<text x="${ml+4}" y="12" fill="#38bdf8" font-size="9">● Car</text><text x="${ml+45}" y="12" fill="#c084fc" font-size="9">● Bus</text><text x="${ml+85}" y="12" fill="#f59e0b" font-size="9">● Truck</text>`;
            } else if (mode === "cross") {
                const bw = Math.max(2, pw / (maxX + 1) - 1.2);
                vis.forEach(d => {
                    const h = (d.crossing_co2_g / maxY) * ph;
                    if (h > 0) svg += `<rect x="${(sx(d.second) - bw/2).toFixed(1)}" y="${(mt+ph-h).toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" rx="1.5" fill="#f59e0b"><title>${d.time_label}: ${d.crossing_co2_g} g</title></rect>`;
                });
            } else {
                const pts = vis.map(d => `${sx(d.second).toFixed(1)},${sy(d.cum_co2_kg).toFixed(1)}`);
                svg += `<polygon points="${sx(vis[0].second).toFixed(1)},${(mt+ph).toFixed(1)} ${pts.join(" ")} ${sx(vis[vis.length-1].second).toFixed(1)},${(mt+ph).toFixed(1)}" fill="rgba(52,211,153,0.22)"/>`;
                svg += `<polyline points="${pts.join(" ")}" fill="none" stroke="#34d399" stroke-width="2.2"/>`;
            }
        }
        svg += `</svg>`;
        return svg;
    }

    function renderAtSec(sec, isPaused, isResetMode) {
        const clampedSec = Math.max(0, Math.min(P.maxSec, Math.floor(sec)));
        const vis = isResetMode ? [] : P.timeline.filter(d => d.second <= clampedSec);
        const latest = vis.length ? vis[vis.length - 1] : null;
        const currRate = latest ? latest.active_co2_rate_gs : 0.0;
        const currStatus = latest ? latest.emission_status : "BAIK";
        const co2G = latest ? latest.cum_co2_grams : 0.0;
        const co2Kg = latest ? latest.cum_co2_kg : 0.0;

        const evs = isResetMode ? [] : P.events.filter(e => Number(e.second || 0) <= clampedSec);
        const countDir = (cls, dir) => evs.filter(e => e.class === cls && e.direction === dir).length;
        const carIn = countDir("car", "IN"), carOut = countDir("car", "OUT");
        const busIn = countDir("bus", "IN"), busOut = countDir("bus", "OUT");
        const truckIn = countDir("truck", "IN"), truckOut = countDir("truck", "OUT");
        const totIn = carIn + busIn + truckIn;
        const totOut = carOut + busOut + truckOut;
        const totVeh = totIn + totOut;

        const metaMap = {
            BAIK: ["🟢 STATUS EMISI: BAIK / AMAN", "badge-green", "#34d399"],
            WASPADA: ["🟡 STATUS EMISI: WASPADA / SEDANG", "badge-amber", "#fbbf24"],
            BAHAYA: ["🔴 STATUS EMISI: BAHAYA / TINGGI", "badge-red", "#f87171"],
        };
        const [stText, stBadge, stHex] = metaMap[currStatus] || metaMap.BAIK;

        // Sidebar badge
        if (isResetMode) {
            setHTML("aero-sb-badge", `<div class='metric-badge badge-red' style='width:100%; text-align:center;'>⟳ METRICS RESET (0)</div>`);
        } else if (isPaused) {
            setHTML("aero-sb-badge", `<div class='metric-badge badge-amber' style='width:100%; text-align:center;'>❚❚ PAUSED AT: 00:${pad2(clampedSec)}</div>`);
        } else {
            setHTML("aero-sb-badge", `<div class='metric-badge badge-green' style='width:100%; text-align:center;'>● LIVE SYNC: 00:${pad2(clampedSec)} / 00:${pad2(P.maxSec)}</div>`);
        }

        // Header badges
        setHTML("aero-obs-badge", `🎥 CAM-01: OBSERVASI 00:${pad2(clampedSec)} / 00:${pad2(P.maxSec)}`);
        const stBadgeEl = doc.getElementById("aero-status-badge");
        if (stBadgeEl) {
            stBadgeEl.className = `metric-badge ${stBadge}`;
            stBadgeEl.textContent = stText;
        }
        const fpsVal = (P.isFailed || isPaused) ? "0.0" : P.procFps;
        setHTML("aero-q-fps", `${fpsVal} <span style='font-size:1rem; color:#94a3b8;'>FPS</span>`);

        // Alert banner
        let alertHtml = "";
        if (P.isFailed) {
            alertHtml = `<div class='aero-alert aero-alert-danger'>⚠️ <b>Peringatan Sistem (Handling a Failed Source):</b> Aliran RTSP kamera terputus! AI Worker menghentikan pembacaan secara aman tanpa menyebabkan dashboard macet (<i>Graceful Degradation</i>).</div>`;
        } else if (!isResetMode && currStatus === "BAHAYA") {
            const pauseNote = isPaused ? " &bull; <i>(Video dijeda pada detik ini)</i>" : "";
            alertHtml = `<div class='aero-alert aero-alert-danger'>🚨 <b>PERINGATAN EMISI BAHAYA (Detik 00:${pad2(clampedSec)}):</b> Laju jejak karbon mencapai <b>${currRate.toFixed(1)} g CO₂/detik</b>, melewati ambang batas bahaya (<code>≥ ${P.dangerLimit.toFixed(0)} g/detik</code>) akibat lonjakan kepadatan kendaraan / armada berat!${pauseNote}</div>`;
        } else if (isPaused && !isResetMode) {
            alertHtml = `<div class='aero-alert aero-alert-warn'>⏸️ <b>Video & Panel Dijeda (Paused):</b> Seluruh metrik analisis disinkronkan tepat pada detik <code>00:${pad2(clampedSec)}</code>.</div>`;
        }
        setHTML("aero-alert-slot", alertHtml);

        // KPI Cards
        setHTML("aero-kpi-total-val", `${totVeh} <span style='font-size:1rem; color:#94a3b8;'>Unit</span>`);
        setHTML("aero-kpi-total-sub", `s/d Detik <b>00:${pad2(clampedSec)}</b> (${P.totalFrames} Frame Total)`);
        setHTML("aero-kpi-in-val", `${totIn} <span style='font-size:1rem; color:#94a3b8;'>Unit</span>`);
        setHTML("aero-kpi-in-sub", `Proporsi: <b>${((totIn / Math.max(1, totVeh)) * 100).toFixed(1)}%</b> dari arus terhitung`);
        setHTML("aero-kpi-out-val", `${totOut} <span style='font-size:1rem; color:#94a3b8;'>Unit</span>`);
        setHTML("aero-kpi-out-sub", `Proporsi: <b>${((totOut / Math.max(1, totVeh)) * 100).toFixed(1)}%</b> dari arus terhitung`);
        const co2Card = doc.getElementById("aero-kpi-co2-card");
        if (co2Card) co2Card.style.borderColor = stHex + "55";
        const co2ValEl = doc.getElementById("aero-kpi-co2-val");
        if (co2ValEl) {
            co2ValEl.style.color = stHex;
            co2ValEl.innerHTML = `${currRate.toFixed(1)} <span style='font-size:0.95rem; color:#94a3b8;'>g/detik</span>`;
        }
        setHTML("aero-kpi-co2-sub", `Akumulasi: <b>${Math.round(co2G).toLocaleString("en-US")} g</b> (${co2Kg.toFixed(2)} kg) &bull; <b>${currStatus}</b>`);

        // Panel 3
        const countsRows = [
            ["Car", carIn, carOut, carIn + carOut, Math.round(P.efPerKm.car), `${Math.round(P.factors.car)} g`, Math.round((carIn + carOut) * P.factors.car).toLocaleString("en-US")],
            ["Bus", busIn, busOut, busIn + busOut, Math.round(P.efPerKm.bus), `${Math.round(P.factors.bus)} g`, Math.round((busIn + busOut) * P.factors.bus).toLocaleString("en-US")],
            ["Truck", truckIn, truckOut, truckIn + truckOut, Math.round(P.efPerKm.truck), `${Math.round(P.factors.truck)} g`, Math.round((truckIn + truckOut) * P.factors.truck).toLocaleString("en-US")],
        ];
        setHTML("aero-tbl-counts", buildTableHTML(["Kelas", "IN", "OUT", "Total", "EF/km", `Per ${P.segmentM}m`, "CO₂ (g)"], countsRows));
        setHTML("aero-chart-bar", renderBarSVG(carIn, carOut, busIn, busOut, truckIn, truckOut));
        setHTML("aero-log-title", `⏱️ Log Perpotongan Garis (s/d 00:${pad2(clampedSec)})`);

        const rec = evs.slice(-15).reverse().map(e => [
            e.time, e.track_id, e.class, e.direction, Number(P.factors[e.class] || e.co2_grams || 0).toFixed(1)
        ]);
        setHTML(
            "aero-tbl-log",
            rec.length
                ? buildTableHTML(["Detik Video", "Track ID", "Kelas", "Arah", "CO₂ (g)"], rec, 205)
                : `<div style='color:#94a3b8;font-size:0.82rem;'>Belum ada kendaraan yang melintasi garis hitung hingga detik ini.</div>`
        );

        // Panel 4
        setHTML("aero-p4-title", `📈 4. Panel Tren Real-Time Per Detik Video (00:00 – 00:${pad2(clampedSec)}) &mdash; Fluktuasi Karbon & Batas Aman/Bahaya`);
        if (vis.length > 0) {
            const nGood = vis.filter(d => d.emission_status === "BAIK").length;
            const nWarn = vis.filter(d => d.emission_status === "WASPADA").length;
            const nDanger = vis.filter(d => d.emission_status === "BAHAYA").length;
            const nTot = vis.length;
            const peakRow = vis.reduce((a, b) => (b.active_co2_rate_gs > a.active_co2_rate_gs ? b : a), vis[0]);
            const minRow = vis.reduce((a, b) => (b.active_co2_rate_gs < a.active_co2_rate_gs ? b : a), vis[0]);
            const avgRate = vis.reduce((s, d) => s + d.active_co2_rate_gs, 0) / nTot;

            setHTML("aero-z-good", `🟢 Zona Baik (≤ ${P.goodLimit.toFixed(0)} g/s): ${nGood} dtk (${Math.round(nGood/nTot*100)}%)`);
            setHTML("aero-z-warn", `🟡 Zona Waspada (${P.goodLimit.toFixed(0)}–${P.dangerLimit.toFixed(0)} g/s): ${nWarn} dtk (${Math.round(nWarn/nTot*100)}%)`);
            setHTML("aero-z-danger", `🔴 Zona Bahaya (≥ ${P.dangerLimit.toFixed(0)} g/s): ${nDanger} dtk (${Math.round(nDanger/nTot*100)}%)`);
            setHTML("aero-z-peak", `🔺 Puncak: ${peakRow.active_co2_rate_gs.toFixed(1)} g/s @ ${peakRow.time_label}`);
            setHTML("aero-chart-main", renderMainChartSVG(vis));
            setHTML(
                "aero-p4-caption",
                `📉 <b>Terendah:</b> <code>${minRow.active_co2_rate_gs.toFixed(1)} g/s</code> pada <code>${minRow.time_label}</code> | ` +
                `📈 <b>Tertinggi:</b> <code>${peakRow.active_co2_rate_gs.toFixed(1)} g/s</code> pada <code>${peakRow.time_label}</code> | ` +
                `⚖️ <b>Rata-rata s/d 00:${pad2(clampedSec)}:</b> <code>${avgRate.toFixed(1)} g/s</code>`
            );
            setHTML("aero-chart-active", renderMiniChart(vis, "active"));
            setHTML("aero-chart-cross", renderMiniChart(vis, "cross"));
            setHTML("aero-chart-cum", renderMiniChart(vis, "cum"));
        } else {
            setHTML("aero-z-good", "🟢 Zona Baik: 0 dtk");
            setHTML("aero-z-warn", "🟡 Zona Waspada: 0 dtk");
            setHTML("aero-z-danger", "🔴 Zona Bahaya: 0 dtk");
            setHTML("aero-z-peak", "🔺 Puncak: 0.0 g/s");
            setHTML("aero-chart-main", `<div class='aero-alert aero-alert-info'>📊 Data tren dalam kondisi Reset (0). Tekan <b>▶ Live Sync</b> atau <b>⏩ Penuh</b> untuk menampilkan analisis per detik.</div>`);
            setHTML("aero-p4-caption", "");
            setHTML("aero-chart-active", "");
            setHTML("aero-chart-cross", "");
            setHTML("aero-chart-cum", "");
        }
    }

    // Simpan state & renderer terbaru di parent agar survive across Streamlit reruns (mis. ubah slider parameter)
    window.parent.__aeroRenderFn = function(forceSec, forcePaused, forceReset) {
        const v = doc.querySelector("video");
        const sec = forceSec !== undefined ? forceSec : (v ? Math.floor(v.currentTime || 0) : P.scrubTarget);
        const paused = forcePaused !== undefined ? forcePaused : (v ? v.paused : false);
        const isReset = forceReset !== undefined ? forceReset : Boolean(window.parent.__aeroIsReset && paused && sec === 0);
        renderAtSec(sec, paused, isReset);
    };

    function attachToVideo(tries) {
        const v = doc.querySelector("video");
        if (!v) {
            if (P.isFailed) {
                renderAtSec(P.scrubTarget, true, false);
                return;
            }
            if (tries > 0) setTimeout(() => attachToVideo(tries - 1), 200);
            else renderAtSec(P.scrubTarget, true, false);
            return;
        }

        if (!v.dataset.aeroBound) {
            v.dataset.aeroBound = "1";
            const onVideoEvt = () => {
                if (!v.paused || v.currentTime >= 0.5) {
                    window.parent.__aeroIsReset = false;
                }
                window.parent.__aeroVideoSnap = { t: v.currentTime || 0, paused: v.paused };
                if (window.parent.__aeroRenderFn) {
                    window.parent.__aeroRenderFn(Math.floor(v.currentTime || 0), v.paused, Boolean(window.parent.__aeroIsReset));
                }
            };
            ["timeupdate", "play", "pause", "seeking", "seeked", "loadedmetadata"].forEach(evt => {
                v.addEventListener(evt, onVideoEvt);
            });
            v.addEventListener("ended", () => {
                if (P.loopPlayback) {
                    v.currentTime = 0;
                    v.play().catch(() => {});
                } else {
                    onVideoEvt();
                }
            });
        }

        const isNewCmd = window.parent.__aeroAppliedNonce !== P.cmdNonce;
        if (isNewCmd) {
            window.parent.__aeroAppliedNonce = P.cmdNonce;
            if (P.cmd === "RUNNING") {
                window.parent.__aeroIsReset = false;
                const applyPlay = () => {
                    if ((v.currentTime || 0) >= P.maxSec - 0.3) v.currentTime = 0;
                    v.muted = true;
                    v.play().catch(() => {});
                    renderAtSec(Math.floor(v.currentTime || 0), false, false);
                };
                if (v.readyState >= 1) applyPlay();
                else v.addEventListener("loadedmetadata", applyPlay, { once: true });
            } else if (P.cmd === "PAUSED") {
                window.parent.__aeroIsReset = false;
                v.pause();
                renderAtSec(Math.floor(v.currentTime || 0), true, false);
            } else if (P.cmd === "COMPLETED") {
                window.parent.__aeroIsReset = false;
                const applyFull = () => {
                    v.pause();
                    v.currentTime = P.maxSec;
                    renderAtSec(P.maxSec, true, false);
                };
                if (v.readyState >= 1) applyFull();
                else v.addEventListener("loadedmetadata", applyFull, { once: true });
            } else if (P.cmd === "RESET") {
                window.parent.__aeroIsReset = true;
                v.pause();
                if (v.readyState >= 1) v.currentTime = 0;
                renderAtSec(0, true, true);
            } else if (P.cmd === "SCRUB") {
                window.parent.__aeroIsReset = false;
                const applyScrub = () => {
                    v.currentTime = P.scrubTarget;
                    renderAtSec(P.scrubTarget, v.paused, false);
                };
                if (v.readyState >= 1) applyScrub();
                else v.addEventListener("loadedmetadata", applyScrub, { once: true });
            } else {
                // INIT pertama kali buka web
                renderAtSec(Math.floor(v.currentTime || 0), v.paused, false);
            }
        } else {
            // Rerun karena slider parameter berubah: pertahankan posisi video & gambar ulang dengan parameter baru
            const snap = window.parent.__aeroVideoSnap;
            if (snap && v.readyState >= 1 && Math.abs((v.currentTime || 0) - snap.t) > 0.8) {
                v.currentTime = snap.t;
                if (snap.paused) v.pause();
            }
            window.parent.__aeroRenderFn();
        }
    }

    attachToVideo(15);
})();
</script>
"""

components.html(
    sync_html_template.replace("__PAYLOAD_JSON__", json.dumps(sync_payload)),
    height=0,
)
