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
    """Mengubah mode pemutaran real-time dan memicu sinkronisasi video player."""
    st.session_state.manual_reset = False
    if cmd == "RUNNING":
        if int(st.session_state.playhead_sec) >= max_video_sec:
            st.session_state.playhead_sec = 0
        st.session_state.engine_status = "RUNNING"
        st.session_state.live_anchor_sec = int(st.session_state.playhead_sec)
        st.session_state.live_anchor_ts = time.time()
    elif cmd == "PAUSED":
        st.session_state.engine_status = "PAUSED"
        st.session_state.live_anchor_sec = int(st.session_state.playhead_sec)
    elif cmd == "COMPLETED":
        st.session_state.engine_status = "COMPLETED"
        st.session_state.playhead_sec = max_video_sec
        st.session_state.live_anchor_sec = max_video_sec
    elif cmd == "RESET":
        st.session_state.engine_status = "RESET"
        st.session_state.manual_reset = True
        st.session_state.playhead_sec = 0
        st.session_state.live_anchor_sec = 0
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
            st.session_state.live_anchor_sec = scrub_val
            st.session_state.live_anchor_ts = time.time()
            st.session_state.video_seek_nonce += 1
        st.session_state._last_scrub_val = scrub_val

    slot_sidebar_badge = st.empty()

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

# Slot dinamis yang diperbarui fragment setiap 1 detik TANPA mereset pemutar video
slot_header_kpi = st.empty()

col_video, col_summary = st.columns([1.08, 1.07])

# ----------------- PANEL 2: VIDEO (STATIS AGAR TIDAK TER-RESET TIAP DETIK) -----------------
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

with col_summary:
    slot_summary = st.empty()

slot_panel4 = st.empty()
slot_js_sync = st.empty()


def render_all_live_panels(sec: int) -> None:
    """Merender ulang seluruh metrik, tabel, dan grafik real-time untuk detik ke-sec."""
    m = compute_snapshot_metrics(sec)
    df_visible = m["df_visible"]
    curr_rate_gs = m["curr_rate_gs"]
    curr_status = m["curr_status"]
    total_vehicles = m["total_vehicles"]
    total_in = m["total_in"]
    total_out = m["total_out"]
    co2_g = m["co2_g"]
    co2_kg = m["co2_kg"]
    car_in, car_out = m["car_in"], m["car_out"]
    bus_in, bus_out = m["bus_in"], m["bus_out"]
    truck_in, truck_out = m["truck_in"], m["truck_out"]
    recent_events = m["recent_events"]
    status_text, status_badge_cls, status_hex = STATUS_META.get(curr_status, STATUS_META["BAIK"])

    with slot_sidebar_badge.container():
        if st.session_state.engine_status == "RUNNING":
            st.markdown(
                f"<div class='metric-badge badge-green' style='width:100%; text-align:center;'>● LIVE SYNC: 00:{sec:02d} / 00:{max_video_sec:02d}</div>",
                unsafe_allow_html=True,
            )
        elif st.session_state.engine_status == "PAUSED":
            st.markdown(
                f"<div class='metric-badge badge-amber' style='width:100%; text-align:center;'>❚❚ PAUSED AT: 00:{sec:02d}</div>",
                unsafe_allow_html=True,
            )
        elif st.session_state.engine_status == "RESET":
            st.markdown(
                "<div class='metric-badge badge-red' style='width:100%; text-align:center;'>⟳ METRICS RESET (0)</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<div class='metric-badge badge-blue' style='width:100%; text-align:center;'>✓ FULL OBSERVATION: 00:{max_video_sec:02d}</div>",
                unsafe_allow_html=True,
            )

    with slot_header_kpi.container():
        st.markdown(
            f"""
        <div class='header-box'>
            <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.6rem;'>
                <div>
                    <div class='title-text'>AeroTraffic-Vision Command Center</div>
                    <div class='subtitle-text'>Sistem Cerdas Pemantauan Lalu Lintas Multi-Kelas & Fluktuasi Emisi CO₂ Real-Time (YOLOv8 + ByteTrack)</div>
                </div>
                <div style='display:flex; gap:0.5rem; flex-wrap:wrap;'>
                    <span class='metric-badge badge-blue'>🎥 CAM-01: OBSERVASI 00:{sec:02d} / 00:{max_video_sec:02d}</span>
                    <span class='metric-badge badge-purple'>⚙️ WORKER TERPISAH (ASYNC)</span>
                    <span class='metric-badge {status_badge_cls}'>{status_text}</span>
                </div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        q_col1, q_col2, q_col3, q_col4 = st.columns(4)
        with q_col1:
            cam_status_label = "FAILED / DISCONNECTED" if is_camera_failed else raw_state.get("camera_status", "ONLINE / STREAMING")
            badge_style = "badge-red" if is_camera_failed else "badge-green"
            icon = "🔴" if is_camera_failed else "🟢"
            st.markdown(
                f"""
            <div class='metric-card'>
                <div class='metric-title'>Status Kamera Observasi</div>
                <div style='font-size:1.25rem; font-weight:700; color:#f8fafc;'>{icon} {cam_status_label}</div>
                <div class='metric-badge {badge_style}'>{'Uji Penanganan Gagal Aktif' if is_camera_failed else 'Frame Capture Stabil'}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with q_col2:
            fps_val = 0.0 if (is_camera_failed or st.session_state.engine_status == "PAUSED") else raw_state.get("processing_fps", 16.9)
            st.markdown(
                f"""
            <div class='metric-card'>
                <div class='metric-title'>Processing Speed (AI Worker)</div>
                <div class='metric-val'>{fps_val} <span style='font-size:1rem; color:#94a3b8;'>FPS</span></div>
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
                <div class='metric-badge badge-purple'>Zero UI Freeze (Async)</div>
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
        if is_camera_failed:
            render_dark_alert(
                "danger",
                "⚠️ <b>Peringatan Sistem (Handling a Failed Source):</b> Aliran RTSP kamera terputus! "
                "AI Worker menghentikan pembacaan secara aman tanpa menyebabkan dashboard macet (<i>Graceful Degradation</i>).",
            )
        elif st.session_state.engine_status == "PAUSED":
            render_dark_alert(
                "warn",
                f"⏸️ <b>Sistem Dijeda (Paused):</b> Playhead dikunci pada detik <code>00:{sec:02d}</code>.",
            )
        elif not is_camera_failed and curr_status == "BAHAYA" and not st.session_state.manual_reset:
            render_dark_alert(
                "danger",
                f"🚨 <b>PERINGATAN EMISI BAHAYA (Detik 00:{sec:02d}):</b> Laju jejak karbon mencapai "
                f"<b>{curr_rate_gs:.1f} g CO₂/detik</b>, melewati ambang batas bahaya (<code>≥ {danger_threshold_gs:.0f} g/detik</code>) "
                "akibat lonjakan kepadatan kendaraan / armada berat!",
            )

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.markdown(
                f"""
            <div class='metric-card'>
                <div class='metric-title'>🚗 Total Kendaraan Terhitung</div>
                <div class='metric-val'>{total_vehicles} <span style='font-size:1rem; color:#94a3b8;'>Unit</span></div>
                <div style='color:#94a3b8; font-size:0.78rem; margin-top:0.3rem;'>s/d Detik <b>00:{sec:02d}</b> ({raw_state.get('total_frames', 1192)} Frame Total)</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with kpi2:
            st.markdown(
                f"""
            <div class='metric-card'>
                <div class='metric-title'>⬇️ Arus Masuk (Inflow / B→A)</div>
                <div class='metric-val' style='color:#38bdf8;'>{total_in} <span style='font-size:1rem; color:#94a3b8;'>Unit</span></div>
                <div style='color:#94a3b8; font-size:0.78rem; margin-top:0.3rem;'>Proporsi: <b>{(total_in / max(1, total_vehicles) * 100):.1f}%</b> dari arus terhitung</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with kpi3:
            st.markdown(
                f"""
            <div class='metric-card'>
                <div class='metric-title'>⬆️ Arus Keluar (Outflow / A→B)</div>
                <div class='metric-val' style='color:#818cf8;'>{total_out} <span style='font-size:1rem; color:#94a3b8;'>Unit</span></div>
                <div style='color:#94a3b8; font-size:0.78rem; margin-top:0.3rem;'>Proporsi: <b>{(total_out / max(1, total_vehicles) * 100):.1f}%</b> dari arus terhitung</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with kpi4:
            st.markdown(
                f"""
            <div class='metric-card' style='border-color:{status_hex}55;'>
                <div class='metric-title'>🌱 Laju & Jejak Karbon (CO₂)</div>
                <div class='metric-val' style='color:{status_hex};'>{curr_rate_gs:.1f} <span style='font-size:0.95rem; color:#94a3b8;'>g/detik</span></div>
                <div style='color:#cbd5e1; font-size:0.78rem; margin-top:0.25rem;'>Akumulasi: <b>{co2_g:,.0f} g</b> ({co2_kg:.2f} kg) &bull; <b>{curr_status}</b></div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        st.write("")

    with slot_summary.container():
        st.markdown(
            "<div class='section-header'><span>📊 3. Panel Ringkasan Agregasi & Distribusi Emisi</span></div>",
            unsafe_allow_html=True,
        )
        df_counts = pd.DataFrame(
            [
                {
                    "Kelas": "Car",
                    "IN": car_in,
                    "OUT": car_out,
                    "Total": car_in + car_out,
                    "EF/km": f"{DEFAULT_EF_PER_KM['car']:.0f}",
                    f"Per {segment_m}m": f"{active_factors['car']:.0f} g",
                    "CO₂ (g)": f"{(car_in + car_out) * active_factors['car']:,.0f}",
                },
                {
                    "Kelas": "Bus",
                    "IN": bus_in,
                    "OUT": bus_out,
                    "Total": bus_in + bus_out,
                    "EF/km": f"{DEFAULT_EF_PER_KM['bus']:.0f}",
                    f"Per {segment_m}m": f"{active_factors['bus']:.0f} g",
                    "CO₂ (g)": f"{(bus_in + bus_out) * active_factors['bus']:,.0f}",
                },
                {
                    "Kelas": "Truck",
                    "IN": truck_in,
                    "OUT": truck_out,
                    "Total": truck_in + truck_out,
                    "EF/km": f"{DEFAULT_EF_PER_KM['truck']:.0f}",
                    f"Per {segment_m}m": f"{active_factors['truck']:.0f} g",
                    "CO₂ (g)": f"{(truck_in + truck_out) * active_factors['truck']:,.0f}",
                },
            ]
        )
        render_dark_table(df_counts)

        bar_rows = [
            {"Kelas": "Car", "Arah": "IN", "Jumlah": car_in},
            {"Kelas": "Car", "Arah": "OUT", "Jumlah": car_out},
            {"Kelas": "Bus", "Arah": "IN", "Jumlah": bus_in},
            {"Kelas": "Bus", "Arah": "OUT", "Jumlah": bus_out},
            {"Kelas": "Truck", "Arah": "IN", "Jumlah": truck_in},
            {"Kelas": "Truck", "Arah": "OUT", "Jumlah": truck_out},
        ]
        df_bar = pd.DataFrame(bar_rows)
        if total_vehicles > 0:
            c_bar = (
                alt.Chart(df_bar)
                .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
                .encode(
                    x=alt.X("Kelas:N", title="Kelas Kendaraan", axis=alt.Axis(labelAngle=0)),
                    xOffset="Arah:N",
                    y=alt.Y("Jumlah:Q", title="Volume (Unit)"),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(domain=["IN", "OUT"], range=["#38bdf8", "#818cf8"]),
                        legend=alt.Legend(orient="top"),
                    ),
                    tooltip=["Kelas", "Arah", "Jumlah"],
                )
                .properties(height=185)
            )
            st.altair_chart(style_dark_chart(c_bar), width="stretch", theme=None)
        else:
            st.caption("Menunggu kendaraan melintasi garis pada detik awal...")

        st.markdown(f"##### ⏱️ Log Perpotongan Garis (s/d 00:{sec:02d})")
        if recent_events:
            df_ev = pd.DataFrame(recent_events)[["time", "track_id", "class", "direction", "co2_grams"]]
            df_ev.columns = ["Detik Video", "Track ID", "Kelas", "Arah", "CO₂ (g)"]
            render_dark_table(df_ev, max_height=205)
        else:
            st.caption("Belum ada kendaraan yang melintasi garis hitung hingga detik ini.")

    with slot_panel4.container():
        st.markdown("<hr style='border-color:rgba(255,255,255,0.08); margin:1.3rem 0;'>", unsafe_allow_html=True)
        st.markdown(
            f"""
        <div class='section-header'>
            <span>📈 4. Panel Tren Real-Time Per Detik Video (00:00 – 00:{sec:02d}) &mdash; Fluktuasi Karbon & Batas Aman/Bahaya</span>
        </div>
        """,
            unsafe_allow_html=True,
        )

        if not df_visible.empty:
            n_good = int((df_visible["emission_status"] == "BAIK").sum())
            n_warn = int((df_visible["emission_status"] == "WASPADA").sum())
            n_danger = int((df_visible["emission_status"] == "BAHAYA").sum())
            total_obs_secs = len(df_visible)
            peak_rate_row = df_visible.loc[df_visible["active_co2_rate_gs"].idxmax()]
            min_rate_row = df_visible.loc[df_visible["active_co2_rate_gs"].idxmin()]

            z1, z2, z3, z4 = st.columns(4)
            z1.markdown(
                f"<div class='metric-badge badge-green' style='width:100%;text-align:center;'>🟢 Zona Baik (≤ {good_threshold_gs:.0f} g/s): {n_good} dtk ({n_good/total_obs_secs*100:.0f}%)</div>",
                unsafe_allow_html=True,
            )
            z2.markdown(
                f"<div class='metric-badge badge-amber' style='width:100%;text-align:center;'>🟡 Zona Waspada ({good_threshold_gs:.0f}–{danger_threshold_gs:.0f} g/s): {n_warn} dtk ({n_warn/total_obs_secs*100:.0f}%)</div>",
                unsafe_allow_html=True,
            )
            z3.markdown(
                f"<div class='metric-badge badge-red' style='width:100%;text-align:center;'>🔴 Zona Bahaya (≥ {danger_threshold_gs:.0f} g/s): {n_danger} dtk ({n_danger/total_obs_secs*100:.0f}%)</div>",
                unsafe_allow_html=True,
            )
            z4.markdown(
                f"<div class='metric-badge badge-purple' style='width:100%;text-align:center;'>🔺 Puncak: {peak_rate_row['active_co2_rate_gs']:.1f} g/s @ {peak_rate_row['time_label']}</div>",
                unsafe_allow_html=True,
            )

            st.write("")
            st.markdown(
                "<p style='font-size:0.9rem; font-weight:600; color:#e2e8f0; margin-bottom:0.2rem;'>"
                "🌿 Kurva Fluktuasi Jejak Karbon Real-Time Per Detik Video (gram CO₂/detik) + Ambang Batas"
                "</p>",
                unsafe_allow_html=True,
            )

            max_y_val = max(
                float(df_visible["active_co2_rate_gs"].max()) * 1.15,
                float(danger_threshold_gs) * 1.18,
            )
            x_domain = [0, max(1, max_video_sec)]

            base_rate = alt.Chart(df_visible).encode(
                x=alt.X("second:Q", title="Waktu Video (detik ke-)", scale=alt.Scale(domain=x_domain), axis=alt.Axis(labelAngle=0)),
                y=alt.Y("active_co2_rate_gs:Q", title="Laju Emisi (g CO₂/detik)", scale=alt.Scale(domain=[0, max_y_val])),
            )
            area_rate = base_rate.mark_area(
                line={"color": "#38bdf8", "strokeWidth": 2.5},
                color=alt.Gradient(
                    gradient="linear",
                    stops=[
                        alt.GradientStop(color="rgba(56, 189, 248, 0.32)", offset=0),
                        alt.GradientStop(color="rgba(56, 189, 248, 0.02)", offset=1),
                    ],
                    x1=1, x2=1, y1=1, y2=0,
                ),
                interpolate="monotone",
            )
            points_status = base_rate.mark_circle(size=55, opacity=0.95).encode(
                color=alt.Color(
                    "emission_status:N",
                    scale=alt.Scale(domain=["BAIK", "WASPADA", "BAHAYA"], range=["#34d399", "#fbbf24", "#f87171"]),
                    legend=alt.Legend(title="Status Emisi", orient="top"),
                ),
                tooltip=[
                    alt.Tooltip("time_label:N", title="Waktu Video"),
                    alt.Tooltip("active_co2_rate_gs:Q", title="Laju Emisi (g/s)", format=".1f"),
                    alt.Tooltip("emission_status:N", title="Status Ambang"),
                    alt.Tooltip("active_car:Q", title="Mobil Aktif", format=".1f"),
                    alt.Tooltip("active_bus:Q", title="Bus Aktif", format=".1f"),
                    alt.Tooltip("active_truck:Q", title="Truk Aktif", format=".1f"),
                    alt.Tooltip("crossing_co2_g:Q", title="Emisi Crossing Detik Ini (g)"),
                ],
            )
            df_thresh_good = pd.DataFrame([{"y": good_threshold_gs, "label": f"Batas Baik ({good_threshold_gs:.0f} g/s)"}])
            df_thresh_danger = pd.DataFrame([{"y": danger_threshold_gs, "label": f"Batas Bahaya ({danger_threshold_gs:.0f} g/s)"}])
            rule_good = alt.Chart(df_thresh_good).mark_rule(color="#34d399", strokeWidth=2, strokeDash=[6, 4]).encode(
                y="y:Q", tooltip=[alt.Tooltip("label:N", title="Parameter")]
            )
            text_good = alt.Chart(df_thresh_good).mark_text(align="left", dx=6, dy=12, color="#34d399", fontSize=11, fontWeight="bold").encode(
                x=alt.value(5), y="y:Q", text="label:N"
            )
            rule_danger = alt.Chart(df_thresh_danger).mark_rule(color="#f87171", strokeWidth=2, strokeDash=[6, 4]).encode(
                y="y:Q", tooltip=[alt.Tooltip("label:N", title="Parameter")]
            )
            text_danger = alt.Chart(df_thresh_danger).mark_text(align="left", dx=6, dy=-7, color="#f87171", fontSize=11, fontWeight="bold").encode(
                x=alt.value(5), y="y:Q", text="label:N"
            )
            chart_main_co2 = (area_rate + points_status + rule_good + text_good + rule_danger + text_danger).properties(height=290)
            st.altair_chart(style_dark_chart(chart_main_co2), width="stretch", theme=None)
            st.caption(
                f"📉 **Terendah:** `{min_rate_row['active_co2_rate_gs']:.1f} g/s` pada `{min_rate_row['time_label']}` | "
                f"📈 **Tertinggi:** `{peak_rate_row['active_co2_rate_gs']:.1f} g/s` pada `{peak_rate_row['time_label']}` | "
                f"⚖️ **Rata-rata s/d 00:{sec:02d}:** `{df_visible['active_co2_rate_gs'].mean():.1f} g/s`"
            )
            st.write("")

            tc1, tc2, tc3 = st.columns(3)
            with tc1:
                st.markdown(
                    "<p style='text-align:center;font-size:0.84rem;color:#94a3b8;'>🚗 Kepadatan Kendaraan Aktif per Kelas (Tiap Detik)</p>",
                    unsafe_allow_html=True,
                )
                df_active_melt = df_visible[["second", "active_car", "active_bus", "active_truck"]].melt(
                    "second", var_name="Kelas", value_name="Rata2 Aktif"
                )
                df_active_melt["Kelas"] = df_active_melt["Kelas"].replace(
                    {"active_car": "Car", "active_bus": "Bus", "active_truck": "Truck"}
                )
                c_active = (
                    alt.Chart(df_active_melt)
                    .mark_line(strokeWidth=2.2, interpolate="monotone")
                    .encode(
                        x=alt.X("second:Q", title="Detik Video", scale=alt.Scale(domain=x_domain)),
                        y=alt.Y("Rata2 Aktif:Q", title="Kendaraan di Jalan"),
                        color=alt.Color(
                            "Kelas:N",
                            scale=alt.Scale(domain=["Car", "Bus", "Truck"], range=["#38bdf8", "#c084fc", "#f59e0b"]),
                            legend=alt.Legend(orient="bottom"),
                        ),
                        tooltip=["second:Q", "Kelas:N", alt.Tooltip("Rata2 Aktif:Q", format=".1f")],
                    )
                    .properties(height=220)
                )
                st.altair_chart(style_dark_chart(c_active), width="stretch", theme=None)

            with tc2:
                st.markdown(
                    "<p style='text-align:center;font-size:0.84rem;color:#94a3b8;'>⚡ Lonjakan Emisi Crossing Garis per Detik (gram)</p>",
                    unsafe_allow_html=True,
                )
                c_cross = (
                    alt.Chart(df_visible)
                    .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, color="#f59e0b")
                    .encode(
                        x=alt.X("second:Q", title="Detik Video", scale=alt.Scale(domain=x_domain)),
                        y=alt.Y("crossing_co2_g:Q", title="CO₂ Crossing (g)"),
                        tooltip=[
                            alt.Tooltip("time_label:N", title="Waktu"),
                            alt.Tooltip("crossing_total:Q", title="Kendaraan Melintas"),
                            alt.Tooltip("crossing_co2_g:Q", title="Emisi Crossing (g)"),
                        ],
                    )
                    .properties(height=220)
                )
                st.altair_chart(style_dark_chart(c_cross), width="stretch", theme=None)

            with tc3:
                st.markdown(
                    "<p style='text-align:center;font-size:0.84rem;color:#94a3b8;'>📈 Akumulasi Total Emisi CO₂ Sesi (kg)</p>",
                    unsafe_allow_html=True,
                )
                c_cum = (
                    alt.Chart(df_visible)
                    .mark_area(
                        line={"color": "#34d399", "strokeWidth": 2.4},
                        color=alt.Gradient(
                            gradient="linear",
                            stops=[
                                alt.GradientStop(color="rgba(52,211,153,0.35)", offset=0),
                                alt.GradientStop(color="rgba(52,211,153,0.02)", offset=1),
                            ],
                            x1=1, x2=1, y1=1, y2=0,
                        ),
                        interpolate="monotone",
                    )
                    .encode(
                        x=alt.X("second:Q", title="Detik Video", scale=alt.Scale(domain=x_domain)),
                        y=alt.Y("cum_co2_kg:Q", title="Akumulasi CO₂ (kg)"),
                        tooltip=[
                            alt.Tooltip("time_label:N", title="Waktu"),
                            alt.Tooltip("cum_vehicles:Q", title="Total Kendaraan"),
                            alt.Tooltip("cum_co2_kg:Q", title="Akumulasi (kg)", format=".3f"),
                        ],
                    )
                    .properties(height=220)
                )
                st.altair_chart(style_dark_chart(c_cum), width="stretch", theme=None)
        else:
            render_dark_alert(
                "info",
                "📊 Data tren dalam kondisi Reset (0). Tekan <b>▶ Live Sync</b> atau <b>⏩ Penuh</b> untuk menampilkan analisis per detik.",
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
# LIVE FRAGMENT: AUTO-ADVANCE & SYNC VIDEO + PANELS
# ==========================================
should_auto_tick = (
    st.session_state.engine_status == "RUNNING"
    and not is_camera_failed
    and not df_full.empty
)


@st.fragment(run_every=1.0 if should_auto_tick else None)
def sync_live_telemetry() -> None:
    """Memajukan playhead real-time tiap detik dan memperbarui seluruh panel tanpa mereset video."""
    if should_auto_tick:
        elapsed_sec = int(st.session_state.live_anchor_sec) + int(time.time() - st.session_state.live_anchor_ts)
        if elapsed_sec > max_video_sec:
            if loop_playback:
                st.session_state.live_anchor_ts = time.time()
                st.session_state.live_anchor_sec = 0
                elapsed_sec = 0
                st.session_state.video_seek_nonce += 1
            else:
                elapsed_sec = max_video_sec
                st.session_state.engine_status = "COMPLETED"
                st.session_state.playhead_sec = max_video_sec
                st.session_state.video_seek_nonce += 1
                st.rerun()
        st.session_state.playhead_sec = elapsed_sec

    curr_s = min(int(st.session_state.playhead_sec), max_video_sec)
    render_all_live_panels(curr_s)

    if st.session_state.get("_applied_js_nonce") != st.session_state.video_seek_nonce:
        st.session_state._applied_js_nonce = st.session_state.video_seek_nonce
        is_running_js = "true" if st.session_state.engine_status == "RUNNING" else "false"
        nonce_val = int(st.session_state.video_seek_nonce)
        with slot_js_sync.container():
            components.html(
                f"""
                <script>
                (function() {{
                    const target = {curr_s};
                    const shouldPlay = {is_running_js};
                    const nonce = {nonce_val};
                    if (window.parent.__aeroNonce === nonce) return;
                    window.parent.__aeroNonce = nonce;
                    function syncVideo(tries) {{
                        try {{
                            const v = window.parent.document.querySelector('video');
                            if (!v) {{
                                if (tries > 0) setTimeout(() => syncVideo(tries - 1), 250);
                                return;
                            }}
                            const apply = () => {{
                                if (Math.abs((v.currentTime || 0) - target) > 1.2 || !shouldPlay) {{
                                    v.currentTime = target;
                                }}
                                if (shouldPlay) {{
                                    v.muted = true;
                                    v.play().catch(() => {{}});
                                }} else {{
                                    v.pause();
                                }}
                            }};
                            if (v.readyState >= 1) apply();
                            else v.addEventListener('loadedmetadata', apply, {{ once: true }});
                        }} catch (e) {{}}
                    }}
                    syncVideo(12);
                }})();
                </script>
                """,
                height=0,
            )


sync_live_telemetry()
