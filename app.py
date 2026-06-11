import streamlit as st
from modules.dem import DEMProcessor
from modules.loop import LoopManager

# ─── Page Configuration ─────────────────────────────────────────────
st.set_page_config(
    page_title="GARUDA — Gravity Anomaly Reduction Utilizing DEM Analysis",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
/* Hide Streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {background: rgba(13, 27, 42, 0.95); backdrop-filter: blur(10px);}

/* Scrollbar styling */
::-webkit-scrollbar {width: 8px;}
::-webkit-scrollbar-track {background: #0d1b2a;}
::-webkit-scrollbar-thumb {background: #1b9aaa; border-radius: 4px;}
::-webkit-scrollbar-thumb:hover {background: #15838f;}

/* Main gradient header */
.main-header {
    background: linear-gradient(135deg, #0d1b2a 0%, #1b2838 40%, #1b9aaa 100%);
    padding: 2.5rem 2rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(27, 154, 170, 0.15);
}
.main-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(27, 154, 170, 0.08) 0%, transparent 70%);
    animation: pulse-glow 4s ease-in-out infinite;
}
@keyframes pulse-glow {
    0%, 100% { opacity: 0.5; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.05); }
}
.main-header h1 {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #e0e0e0, #1b9aaa, #e0e0e0);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    position: relative;
    z-index: 1;
}
.main-header p {
    color: rgba(224, 224, 224, 0.8);
    font-size: 1.1rem;
    margin-top: 0.5rem;
    position: relative;
    z-index: 1;
}

/* Glowing metric cards */
.metric-card {
    background: rgba(27, 40, 56, 0.85);
    border: 1px solid rgba(27, 154, 170, 0.25);
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: 0 4px 20px rgba(27, 154, 170, 0.08);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}
.metric-card:hover {
    border-color: rgba(27, 154, 170, 0.5);
    box-shadow: 0 8px 30px rgba(27, 154, 170, 0.2);
    transform: translateY(-2px);
}
.metric-card::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, #1b9aaa, #06d6a0);
    border-radius: 16px 16px 0 0;
}
.metric-card .card-icon {
    font-size: 2rem;
    margin-bottom: 0.5rem;
}
.metric-card .card-title {
    color: rgba(224, 224, 224, 0.6);
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.3rem;
}
.metric-card .card-value {
    color: #e0e0e0;
    font-size: 1.6rem;
    font-weight: 700;
}
.metric-card .card-detail {
    color: rgba(224, 224, 224, 0.5);
    font-size: 0.8rem;
    margin-top: 0.3rem;
}

/* Status badges */
.status-badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}
.status-idle {
    background: rgba(141, 153, 174, 0.2);
    color: #8d99ae;
    border: 1px solid rgba(141, 153, 174, 0.3);
}
.status-open {
    background: rgba(255, 209, 102, 0.15);
    color: #ffd166;
    border: 1px solid rgba(255, 209, 102, 0.3);
    animation: badge-pulse 2s ease-in-out infinite;
}
.status-closed {
    background: rgba(6, 214, 160, 0.15);
    color: #06d6a0;
    border: 1px solid rgba(6, 214, 160, 0.3);
}
@keyframes badge-pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(255, 209, 102, 0.3); }
    50% { box-shadow: 0 0 0 6px rgba(255, 209, 102, 0); }
}

/* Guide section */
.guide-section {
    background: rgba(27, 40, 56, 0.6);
    border: 1px solid rgba(27, 154, 170, 0.15);
    border-radius: 12px;
    padding: 1.5rem;
    margin-top: 1rem;
}
.guide-step {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    padding: 0.8rem 0;
    border-bottom: 1px solid rgba(27, 154, 170, 0.08);
}
.guide-step:last-child { border-bottom: none; }
.step-number {
    background: linear-gradient(135deg, #1b9aaa, #06d6a0);
    color: #0d1b2a;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.9rem;
    flex-shrink: 0;
}
.step-text {
    color: #e0e0e0;
    font-size: 0.95rem;
    line-height: 1.5;
}
.step-text .step-title {
    font-weight: 600;
    color: #1b9aaa;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2a 0%, #1b2838 100%);
}
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #1b9aaa;
}

/* Divider */
.custom-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #1b9aaa, transparent);
    margin: 1.5rem 0;
    border: none;
}

/* Info box */
.info-box {
    background: rgba(27, 154, 170, 0.08);
    border-left: 3px solid #1b9aaa;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
    margin: 1rem 0;
    color: rgba(224, 224, 224, 0.85);
    font-size: 0.9rem;
}

/* Button enhancements */
.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.3s ease;
    border: 1px solid rgba(27, 154, 170, 0.3);
}
.stButton > button:hover {
    box-shadow: 0 4px 15px rgba(27, 154, 170, 0.3);
    transform: translateY(-1px);
}

/* Dataframe styling */
.stDataFrame {
    border-radius: 12px;
    overflow: hidden;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 0.5rem 1.5rem;
}

/* Footer branding */
.app-footer {
    text-align: center;
    padding: 2rem 0 1rem;
    color: rgba(224, 224, 224, 0.3);
    font-size: 0.8rem;
}
</style>
""", unsafe_allow_html=True)

# ─── Session State Initialization ───────────────────────────────────
if 'dem_processor' not in st.session_state:
    st.session_state.dem_processor = DEMProcessor()
if 'loop_manager' not in st.session_state:
    st.session_state.loop_manager = LoopManager()
if 'results' not in st.session_state:
    st.session_state.results = None
if 'tc_results' not in st.session_state:
    st.session_state.tc_results = None
if 'density_settings' not in st.session_state:
    st.session_state.density_settings = {'density': 2.67}

# ─── Sidebar ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🦅 GARUDA")
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Quick status
    lm = st.session_state.loop_manager
    status_info = lm.get_status_info()
    loop_status = status_info.get('status', 'IDLE')

    if loop_status == 'IDLE':
        badge = '<span class="status-badge status-idle">⏸ IDLE</span>'
    elif loop_status == 'OPEN':
        badge = '<span class="status-badge status-open">🔓 OPEN</span>'
    else:
        badge = '<span class="status-badge status-closed">✅ CLOSED</span>'

    st.markdown(f"**Loop Status:** {badge}", unsafe_allow_html=True)

    dem = st.session_state.dem_processor
    dem_status = "✅ Loaded / Dimuat" if dem.is_loaded() else "❌ Not loaded / Belum dimuat"
    st.markdown(f"**DEM:** {dem_status}")

    proc_status = "✅ Done / Selesai" if st.session_state.results is not None else "⏳ Pending / Menunggu"
    st.markdown(f"**Processing:** {proc_status}")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="info-box">'
        '💡 <b>Tip:</b> Use the navigation above to move between pages.<br/>'
        '<i>Gunakan navigasi di atas untuk berpindah halaman.</i>'
        '</div>',
        unsafe_allow_html=True
    )

# ─── Main Header ────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🦅 GARUDA</h1>
    <p style="font-size: 1.05rem; letter-spacing: 2px; margin-top: 0.3rem;">
        <b>G</b>ravity <b>A</b>nomaly <b>R</b>eduction <b>U</b>tilizing <b>D</b>EM <b>A</b>nalysis
    </p>
    <p style="color: rgba(224,224,224,0.6); font-size: 0.95rem; margin-top: 0.4rem;">
        Professional Field Gravity Data Processor — from Gread to CBA<br/>
        <em>Pengolah Data Gravitasi Lapangan Profesional — dari Gread ke CBA</em>
    </p>
</div>
""", unsafe_allow_html=True)

# ─── Dashboard Cards ────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

lm = st.session_state.loop_manager
status_info = lm.get_status_info()
loop_status = status_info.get('status', 'IDLE')
station_count = status_info.get('station_count', 0)

status_class = 'status-idle'
status_text = '⏸ IDLE'
if loop_status == 'OPEN':
    status_class = 'status-open'
    status_text = '🔓 OPEN'
elif loop_status == 'CLOSED':
    status_class = 'status-closed'
    status_text = '✅ CLOSED'

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-icon">🔄</div>
        <div class="card-title">Loop Status / Status Loop</div>
        <div class="card-value"><span class="{status_class}">{status_text}</span></div>
        <div class="card-detail">Survey measurement loop / Loop pengukuran survei</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-icon">📍</div>
        <div class="card-title">Stations / Stasiun</div>
        <div class="card-value">{station_count}</div>
        <div class="card-detail">Total readings recorded / Total pembacaan terekam</div>
    </div>
    """, unsafe_allow_html=True)

dem = st.session_state.dem_processor
dem_loaded = dem.is_loaded()
dem_icon = "✅" if dem_loaded else "❌"
dem_text = "Loaded / Dimuat" if dem_loaded else "Not loaded / Belum dimuat"
dem_detail = ""
if dem_loaded:
    info = dem.get_info()
    dem_detail = f"Resolution: {info.get('resolution', 'N/A')} | Resolusi: {info.get('resolution', 'N/A')}"
else:
    dem_detail = "Upload GeoTIFF on DEM page / Unggah GeoTIFF di halaman DEM"

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-icon">🗺️</div>
        <div class="card-title">DEM Status / Status DEM</div>
        <div class="card-value">{dem_icon} {dem_text}</div>
        <div class="card-detail">{dem_detail}</div>
    </div>
    """, unsafe_allow_html=True)

results = st.session_state.results
proc_icon = "✅" if results is not None else "⏳"
proc_text = "Complete / Selesai" if results is not None else "Pending / Menunggu"
if results is not None:
    proc_detail = f"{len(results)} stations processed / stasiun diproses"
else:
    proc_detail = "Run processing after setup / Jalankan proses setelah setup"

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-icon">⚙️</div>
        <div class="card-title">Processing / Pemrosesan</div>
        <div class="card-value">{proc_icon} {proc_text}</div>
        <div class="card-detail">{proc_detail}</div>
    </div>
    """, unsafe_allow_html=True)

# ─── Quick Start Guide ──────────────────────────────────────────────
st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
st.markdown("### 🚀 Quick Start Guide / Panduan Cepat")

st.markdown("""
<div class="guide-section">
    <div class="guide-step">
        <div class="step-number">1</div>
        <div class="step-text">
            <span class="step-title">Upload DEM / Unggah DEM</span><br/>
            Go to <b>DEM Viewer</b> page and upload your DEMNAS GeoTIFF file.<br/>
            <i>Buka halaman <b>DEM Viewer</b> dan unggah file GeoTIFF DEMNAS Anda.</i>
        </div>
    </div>
    <div class="guide-step">
        <div class="step-number">2</div>
        <div class="step-text">
            <span class="step-title">Input Data / Masukkan Data</span><br/>
            Enter gravity readings manually with GPS or upload a CSV file.<br/>
            <i>Masukkan pembacaan gravitasi secara manual dengan GPS atau unggah file CSV.</i>
        </div>
    </div>
    <div class="guide-step">
        <div class="step-number">3</div>
        <div class="step-text">
            <span class="step-title">Process Data / Proses Data</span><br/>
            Set parameters and run the full gravity processing pipeline.<br/>
            <i>Atur parameter dan jalankan pipeline pemrosesan gravitasi lengkap.</i>
        </div>
    </div>
    <div class="guide-step">
        <div class="step-number">4</div>
        <div class="step-text">
            <span class="step-title">View Results / Lihat Hasil</span><br/>
            Explore interactive charts, anomaly maps, and export results.<br/>
            <i>Jelajahi grafik interaktif, peta anomali, dan ekspor hasil.</i>
        </div>
    </div>
    <div class="guide-step">
        <div class="step-number">5</div>
        <div class="step-text">
            <span class="step-title">Density Analysis / Analisis Densitas</span><br/>
            Estimate subsurface density using Parasnis or Nettleton methods.<br/>
            <i>Estimasi densitas bawah permukaan menggunakan metode Parasnis atau Nettleton.</i>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── About Section ──────────────────────────────────────────────────
st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

with st.expander("ℹ️ About GARUDA / Tentang GARUDA"):
    st.markdown("""
    **GARUDA** (**G**ravity **A**nomaly **R**eduction **U**tilizing **D**EM **A**nalysis)
    is a professional gravity data processing application that transforms
    raw gravimeter readings into Complete Bouguer Anomaly (CBA).

    **GARUDA** (**G**ravity **A**nomaly **R**eduction **U**tilizing **D**EM **A**nalysis)
    adalah aplikasi pengolahan data gravitasi profesional yang mengubah
    pembacaan gravimeter mentah menjadi Complete Bouguer Anomaly (CBA).

    **Features / Fitur:**
    - 📡 GPS-assisted field data collection / Pengumpulan data lapangan berbantuan GPS
    - 📄 CSV batch import for offline surveys / Impor batch CSV untuk survei offline
    - 🗺️ DEMNAS GeoTIFF integration / Integrasi GeoTIFF DEMNAS
    - ⚙️ Full gravity processing pipeline / Pipeline pemrosesan gravitasi lengkap
    - 🏔️ Nagy (1966) terrain correction / Koreksi terrain Nagy (1966)
    - 📊 Interactive Plotly visualizations / Visualisasi Plotly interaktif
    - 🔬 Parasnis & Nettleton density estimation / Estimasi densitas Parasnis & Nettleton

    **Processing Pipeline / Pipeline Pemrosesan:**
    `Gread → Drift Correction → Gobs → Normal Gravity → FAC → FAA → BC → SBA → TC → CBA`
    """)

# ─── Footer ─────────────────────────────────────────────────────────
st.markdown("""
<div class="app-footer">
    🦅 GARUDA v1.0 — <b>G</b>ravity <b>A</b>nomaly <b>R</b>eduction <b>U</b>tilizing <b>D</b>EM <b>A</b>nalysis<br/>
    Built with Streamlit & Python • From Gread to CBA / Dari Gread ke CBA
</div>
""", unsafe_allow_html=True)
