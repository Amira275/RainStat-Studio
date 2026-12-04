import io
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from modules.smart_reader import read_uploaded_file
from modules.statistics import hitung_statistik
from modules.distributions import hitung_distribusi, get_tabel_referensi
from modules.goodness_fit import uji_kesesuaian

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="RainStat Studio — Rainfall Frequency Analyzer",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS (PROFESSIONAL ENGINEERING THEME)
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background-color: #F4F7FA;
        color: #1E293B;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        border-right: 1px solid #334155;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        gap: 6px;
    }
    section[data-testid="stSidebar"] .stRadio label {
        background-color: rgba(255, 255, 255, 0.04);
        padding: 10px 14px;
        border-radius: 10px;
        border: 1px solid transparent;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background-color: rgba(56, 189, 248, 0.12);
        border-color: rgba(56, 189, 248, 0.35);
    }

    /* Hero Header */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1D4ED8 65%, #0284C7 100%);
        padding: 28px 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.18);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 28px;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        font-size: 14px;
        color: #E0F2FE;
        margin: 0;
    }

    /* KPI Card */
    .kpi-card {
        background: #FFFFFF;
        padding: 20px 22px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2563EB;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 12px;
    }
    .kpi-card.teal { border-left-color: #0D9488; }
    .kpi-card.amber { border-left-color: #D97706; }
    .kpi-card.indigo { border-left-color: #4F46E5; }

    .kpi-label {
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #64748B;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 24px;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 4px;
    }
    .kpi-desc {
        font-size: 12px;
        color: #64748B;
    }

    /* Section Card */
    .section-card {
        background: #FFFFFF;
        padding: 22px 24px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
        margin-bottom: 20px;
    }
    .section-title {
        font-size: 17px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 4px;
    }
    .section-sub {
        font-size: 13px;
        color: #64748B;
        margin-bottom: 16px;
    }

    /* Tombol Download */
    .stDownloadButton button {
        background: linear-gradient(135deg, #1D4ED8 0%, #0284C7 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        font-weight: 700 !important;
        width: 100%;
        box-shadow: 0 4px 12px rgba(29, 78, 216, 0.22) !important;
    }
   .stDownloadButton button:hover {
        opacity: 0.92;
    }

    /* Tombol Panduan di Sidebar */
    section[data-testid="stSidebar"] .stButton button {
        background: rgba(56, 189, 248, 0.14) !important;
        border: 1px solid rgba(56, 189, 248, 0.4) !important;
        color: #F8FAFC !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        background: rgba(56, 189, 248, 0.28) !important;
        border-color: #38BDF8 !important;
    }
/* Paksa semua label widget (termasuk File Uploader & Expander) jadi gelap dan jelas */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    /* Kotak Upload File agar bersih dan teksnya terbaca jelas */
    [data-testid="stFileUploaderDropzone"] {
        background-color: #FFFFFF !important;
        border: 1.5px dashed #94A3B8 !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploaderDropzone"] * {
        color: #334155 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #EFF6FF !important;
        color: #1D4ED8 !important;
        border: 1px solid #BFDBFE !important;
        font-weight: 600 !important;
    }

    /* Styling Tab: Jelas terlihat bahkan saat BELUM diklik */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #CBD5E1;
    }
    .stTabs button[data-baseweb="tab"] {
        height: auto;
        padding: 9px 18px;
        border-radius: 8px;
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
    }
    .stTabs button[data-baseweb="tab"] * {
        color: #0F172A !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }
    .stTabs button[data-baseweb="tab"]:hover {
        background-color: #EFF6FF !important;
        border-color: #93C5FD !important;
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #2563EB !important;
        border-color: #2563EB !important;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.28);
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] * {
        color: #FFFFFF !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

def render_hero(badge, title, subtitle):
    st.markdown(f"""
    <div class="hero-box">
        <div class="hero-badge">{badge}</div>
        <div class="hero-title">{title}</div>
        <p class="hero-sub">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

def render_kpi(label, value, desc, accent=""):
    st.markdown(f"""
    <div class="kpi-card {accent}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-desc">{desc}</div>
    </div>
    """, unsafe_allow_html=True)

def fig_to_png_bytes(fig):
    """Mengonversi figure Matplotlib ke buffer PNG resolusi tinggi (300 DPI)."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    buf.seek(0)
    return buf.getvalue()

def generate_template_excel():
    """Membuat file Excel template standar (2 sheet: Template_Data & Petunjuk_Pengisian)."""
    contoh_df = pd.DataFrame({
        "Stasiun": ["Pos A", "Pos A", "Pos A", "Pos A", "Pos A",
                    "Pos B", "Pos B", "Pos B", "Pos B", "Pos B"],
        "Tahun": [2020, 2021, 2022, 2023, 2024,
                  2020, 2021, 2022, 2023, 2024],
        "Curah Hujan (mm)": [112.5, 98.0, 134.2, 87.5, 145.0,
                             95.0, 121.4, 108.6, 139.0, 102.3]
    })

    petunjuk_df = pd.DataFrame({
        "Ketentuan": [
            "1. Nama Header Kolom",
            "2. Jenis Data yang Boleh Diisi",
            "3. Data Kosong / Tidak Ada Hujan",
            "4. Jumlah Tahun Pengamatan",
            "5. Penulisan Angka"
        ],
        "Penjelasan": [
            "Jangan ubah nama kolom di baris 1 sheet 'Template_Data' (Stasiun, Tahun, Curah Hujan (mm)).",
            "Boleh diisi data harian, maks bulanan (12 baris/tahun), atau langsung maks tahunan (1 baris/tahun). Sistem otomatis mengambil nilai tertinggi per tahun.",
            "Cukup biarkan kosong atau tidak perlu ditulis. Tidak perlu mengisi tanda strip (-) untuk hari yang kosong.",
            "Disarankan minimal 4 tahun pengamatan (n >= 4) per stasiun agar hasil uji statistik akurat.",
            "Gunakan angka positif (>= 0) dan titik (.) sebagai pemisah desimal. Hapus baris contoh sebelum mengunggah data Anda."
        ]
    })

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        contoh_df.to_excel(writer, sheet_name="Template_Data", index=False)
        petunjuk_df.to_excel(writer, sheet_name="Petunjuk_Pengisian", index=False)
    buf.seek(0)
    return buf.getvalue()

def get_demo_data():
    """Menyediakan dataset contoh (5 stasiun x 10 tahun) agar user bisa langsung mencoba aplikasi."""
    tahun_list = list(range(2015, 2025))
    data_pos = {
        "Pos Utara":   [98, 115, 104, 132, 89, 146, 118, 125, 110, 138],
        "Pos Selatan": [84, 92, 110, 78, 124, 96, 135, 102, 88, 119],
        "Pos Timur":   [120, 105, 142, 118, 156, 128, 112, 165, 134, 148],
        "Pos Barat":   [76, 88, 95, 108, 82, 114, 91, 103, 126, 97],
        "Pos Pusat":   [105, 122, 114, 98, 138, 129, 144, 116, 152, 121]
    }
    rows = []
    for stasiun, nilai_list in data_pos.items():
        for thn, mm in zip(tahun_list, nilai_list):
            rows.append({"Stasiun": stasiun, "Tahun": thn, "Curah Hujan (mm)": float(mm)})
    return pd.DataFrame(rows)

# ==========================================
# TUTORIAL INTERAKTIF (ONBOARDING POP-UP)
# ==========================================
if "tutorial_seen" not in st.session_state:
    st.session_state["tutorial_seen"] = False
if "tutorial_step" not in st.session_state:
    st.session_state["tutorial_step"] = 1

def _next_step():
    st.session_state["tutorial_step"] = min(4, st.session_state["tutorial_step"] + 1)

def _prev_step():
    st.session_state["tutorial_step"] = max(1, st.session_state["tutorial_step"] - 1)

@st.dialog("🌊 Panduan Singkat RainStat Studio", width="large")
def show_tutorial_dialog():
    step = st.session_state.get("tutorial_step", 1)
    st.progress(step / 4, text=f"Langkah {step} dari 4")

    if step == 1:
        st.markdown("### 1. Apa itu RainStat Studio?")
        st.write(
            "**RainStat Studio** adalah aplikasi web analisis frekuensi curah hujan untuk membantu "
            "perhitungan hidrologi secara otomatis—mulai dari ekstraksi hujan harian maksimum tahunan "
            "hingga penentuan **Curah Hujan Rancangan ($X_T$)** pada kala ulang **2, 5, 10, 25, 50, dan 100 tahun**."
        )
        st.info(
            "💡 **Cocok untuk:** Tugas kuliah hidrologi, perencanaan drainase/bangunan air, "
            "dan evaluasi sebaran curah hujan lintas pos stasiun secara cepat."
        )

    elif step == 2:
        st.markdown("### 2. Data Apa yang Harus Disiapkan?")
        st.write("Siapkan file berformat **Excel (`.xlsx` / `.xls`)** atau **CSV (`.csv`)** dengan ketentuan:")
        st.markdown(r"""
- **Format BMKG:** File rekaman data curah hujan harian asli dari BMKG (sistem otomatis mendeteksi setiap stasiun dan mengambil nilai maksimum tahunannya).
- **Jumlah Data:** Disarankan minimal **4 tahun pengamatan ($n \ge 4$)** per stasiun agar uji statistik akurat.
- **Nilai Data:** Curah hujan harus bernilai positif ($\ge 0$). Sel kosong otomatis diabaikan oleh sistem.
        """)

    elif step == 3:
        st.markdown("### 3. Alur Penggunaan Menu (Panel Kiri)")
        st.write("Gunakan menu di sidebar secara berurutan dari atas ke bawah:")
        st.markdown(r"""
1. **📂 Input Data** — Unggah file hujan Anda dan cek hasil ekstraksi maksimum tahunan.
2. **📐 Statistik Data** — Lihat parameter statistik ($\bar{R}, S, C_v, C_s, C_k$) dan kandidat distribusi awal.
3. **📈 Distribusi Probabilitas** — Bandingkan hasil hujan rancangan dari 4 metode (*Normal, Log Normal, Gumbel, Log Pearson III*).
4. **✅ Uji Kesesuaian** — Cek hasil validasi **Chi-Square** dan **Smirnov-Kolmogorov** ($\alpha = 5\%$).
5. **🎯 Hasil Analisis** — Lihat rekomendasi distribusi terbaik, grafik kurva kala ulang, dan tombol unduh laporan.
        """)

    elif step == 4:
        st.markdown("### 4. Output yang Akan Anda Dapatkan")
        st.markdown("""
- **Tabel Ringkasan & Statistik** lengkap untuk semua stasiun sekaligus.
- **Keputusan Distribusi Terbaik** yang lolos kedua uji kesesuaian.
- **Grafik Resolusi Tinggi (`.png` 300 DPI)** siap tempel ke laporan/skripsi.
- **Laporan Excel Multi-Sheet (`.xlsx`)** berisi seluruh data, perhitungan, dan hasil uji.
        """)
        st.success("✅ Anda bisa membuka panduan ini kembali kapan saja lewat tombol **📖 Panduan Penggunaan** di panel kiri.")

    st.markdown("---")
    c_prev, c_skip, c_next = st.columns([1, 1, 1])

    with c_prev:
        if step > 1:
            st.button("⬅️ Sebelumnya", on_click=_prev_step, use_container_width=True)

    with c_skip:
        if step < 4:
            if st.button("Lewati", use_container_width=True):
                st.session_state["tutorial_step"] = 1
                st.rerun()

    with c_next:
        if step < 4:
            st.button("Lanjut ➡️", on_click=_next_step, type="primary", use_container_width=True)
        else:
            if st.button("🚀 Mulai Analisis", type="primary", use_container_width=True):
                st.session_state["tutorial_step"] = 1
                st.rerun()

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
with st.sidebar:
    st.markdown("""
    <div style="padding: 8px 4px 16px 4px;">
        <div style="font-size: 22px; font-weight: 800; letter-spacing: -0.5px;">🌊 RainStat Studio</div>
        <div style="font-size: 12px; color: #94A3B8 !important; margin-top: 2px;">Hydrological Frequency System</div>
    </div>
    """, unsafe_allow_html=True)

    menu = st.radio(
        "NAVIGASI ANALISIS",
        [
            "📊  Dashboard",
            "📂  Input Data",
            "📐  Statistik Data",
            "📈  Distribusi Probabilitas",
            "✅  Uji Kesesuaian",
            "🎯  Hasil Analisis"
        ],
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color: #334155; margin: 20px 0;'>", unsafe_allow_html=True)
    if "data_maksimum" in st.session_state:
        jml_st = len(st.session_state["daftar_stasiun"])
        st.markdown(f"""
        <div style="background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(16, 185, 129, 0.35);
                    padding: 12px; border-radius: 10px; font-size: 12px;">
            <div style="font-weight: 700; color: #6EE7B7 !important;">● Dataset Aktif</div>
            <div style="margin-top: 4px; color: #CBD5E1 !important;">{jml_st} Stasiun Pengamatan siap dianalisis.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background: rgba(245, 158, 11, 0.14); border: 1px solid rgba(245, 158, 11, 0.35);
                    padding: 12px; border-radius: 10px; font-size: 12px;">
            <div style="font-weight: 700; color: #FCD34D !important;">● Menunggu Dataset</div>
            <div style="margin-top: 4px; color: #CBD5E1 !important;">Unggah file BMKG di menu Input Data.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
    if st.button("📖 Panduan Penggunaan", use_container_width=True):
        st.session_state["tutorial_step"] = 1
        show_tutorial_dialog()

if not st.session_state["tutorial_seen"]:
    st.session_state["tutorial_seen"] = True
    show_tutorial_dialog()

# ==========================================
# 1. DASHBOARD
# ==========================================
if menu == "📊  Dashboard":
    render_hero(
        "Hydrological Engineering Suite",
        "Dashboard Analisis Frekuensi Curah Hujan",
        "Pemrosesan otomatis data hujan harian BMKG, estimasi parameter statistik, hujan rancangan kala ulang, dan uji kesesuaian distribusi."
    )

    if "data_maksimum" not in st.session_state:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi("Tahap 1", "Input BMKG", "Ekstraksi hujan maksimum tahunan otomatis")
        with c2:
            render_kpi("Tahap 2", "Parameter", "Hitung R̄, S, Cv, Cs, dan Ck", "teal")
        with c3:
            render_kpi("Tahap 3", "4 Distribusi", "Normal, Log Normal, Gumbel, LP3", "indigo")
        with c4:
            render_kpi("Tahap 4", "Uji Validasi", "Chi-Square & Smirnov-Kolmogorov", "amber")

        st.markdown("""
<div class="section-card">
    <div class="section-title">🌊 Tentang RainStat Studio</div>
    <div class="section-sub" style="margin-bottom: 10px;">
        <b>RainStat Studio</b> adalah sistem analisis frekuensi curah hujan berbasis web untuk mempercepat perhitungan hidrologi—mulai dari ekstraksi hujan maksimum tahunan hingga penentuan <b>Curah Hujan Rancangan (X<sub>T</sub>)</b> dan pemilihan distribusi probabilitas terbaik secara otomatis.
    </div>
    <div style="background: #EFF6FF; border-left: 4px solid #2563EB; padding: 10px 14px; border-radius: 8px; font-size: 13px; color: #1E3A8A;">
        <b>Cara Mulai:</b> Buka menu <b>📂 Input Data</b> di panel kiri untuk mengunggah file Excel/CSV Anda. Jika masih ragu dengan alurnya, klik tombol <b>📖 Panduan Penggunaan</b> di bagian bawah panel kiri.
    </div>
</div>
""", unsafe_allow_html=True)

        col_info1, col_info2 = st.columns(2)
        with col_info1:
            st.markdown("""
<div class="section-card" style="min-height: 255px;">
    <div class="section-title">📄 Format Input yang Didukung</div>
    <div class="section-sub" style="margin-bottom: 10px;">Sistem menerima file <b>Excel (.xlsx / .xls)</b> dan <b>CSV (.csv)</b> dengan dua pilihan format:</div>
    <ul style="font-size: 13.5px; color: #334155; padding-left: 18px; line-height: 1.75; margin: 0;">
        <li><b>Data Harian Asli BMKG:</b> Langsung unggah tanpa perlu merapikan manual; sistem otomatis mendeteksi semua pos stasiun &amp; mengambil nilai maksimum tahunannya.</li>
        <li><b>Tabel Standar (3 Kolom):</b> Cukup berisi kolom <code>Stasiun</code>, <code>Tahun</code>, dan <code>Curah Hujan (mm)</code> (bisa diisi data harian, maks bulanan, atau maks tahunan langsung).</li>
        <li><b>Ketentuan Data:</b> Disarankan minimal <b>4 tahun pengamatan (n ≥ 4)</b> per stasiun dan nilai curah hujan positif (≥ 0). Sel kosong otomatis diabaikan.</li>
    </ul>
</div>
""", unsafe_allow_html=True)

        with col_info2:
            st.markdown("""
<div class="section-card" style="min-height: 255px;">
    <div class="section-title">🎯 Output yang Dihasilkan</div>
    <div class="section-sub" style="margin-bottom: 10px;">Seluruh perhitungan hidrologi diproses otomatis dalam sekali unggah:</div>
    <ul style="font-size: 13.5px; color: #334155; padding-left: 18px; line-height: 1.75; margin: 0;">
        <li><b>Ringkasan &amp; Statistik:</b> Ekstraksi hujan maks tahunan, parameter statistik (R̄, S, C<sub>v</sub>, C<sub>s</sub>, C<sub>k</sub>), dan klasifikasi kandidat distribusi awal.</li>
        <li><b>Curah Hujan Rancangan (X<sub>T</sub>):</b> Estimasi kala ulang <b>2, 5, 10, 25, 50, dan 100 tahun</b> untuk 4 metode (Normal, Log Normal, Gumbel, Log Pearson III).</li>
        <li><b>Validasi &amp; Ekspor Siap Laporan:</b> Hasil uji <b>Chi-Square</b> &amp; <b>Smirnov-Kolmogorov</b> (α = 5%), grafik kurva resolusi tinggi (<b>.png 300 DPI</b>), serta laporan <b>Excel multi-sheet (.xlsx)</b>.</li>
    </ul>
</div>
""", unsafe_allow_html=True)
    else:
        data_max = st.session_state["data_maksimum"]
        df_stat = hitung_statistik(data_max)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi("Total Stasiun", f"{len(df_stat)} Pos", ", ".join(df_stat["Stasiun"].tolist()))
        with c2:
            rentang = f"{int(data_max['Tahun'].min())}–{int(data_max['Tahun'].max())}"
            render_kpi("Periode Data", rentang, f"{int(df_stat['Jumlah Data (n)'].iloc[0])} Tahun Pengamatan", "teal")
        with c3:
            max_row = data_max.loc[data_max["Curah Hujan (mm)"].idxmax()]
            render_kpi("Hujan Tertinggi", f"{max_row['Curah Hujan (mm)']:.0f} mm", f"Pos {max_row['Stasiun']} ({int(max_row['Tahun'])})", "indigo")
        with c4:
            avg_all = data_max["Curah Hujan (mm)"].mean()
            render_kpi("Rata-rata Wilayah", f"{avg_all:.1f} mm", "Rerata hujan maks tahunan", "amber")

        st.markdown("#### 📊 Ringkasan Visual Curah Hujan Antar Stasiun")

        summary_st = data_max.groupby("Stasiun", as_index=False).agg(
            Rata_rata=("Curah Hujan (mm)", "mean"),
            Maksimum=("Curah Hujan (mm)", "max")
        )

        n_stasiun = max(1, len(summary_st))
        tinggi_fig = max(4.5, n_stasiun * 1.05)
        fig_dash = plt.figure(figsize=(13, tinggi_fig), facecolor="white")
        gs = fig_dash.add_gridspec(n_stasiun, 2, width_ratios=[1.15, 1], hspace=0.45, wspace=0.25)

        # Panel Kiri: Bar Chart
        ax_bar = fig_dash.add_subplot(gs[:, 0])
        x = range(len(summary_st))
        width = 0.36

        bars1 = ax_bar.bar([i - width/2 for i in x], summary_st["Rata_rata"], width, label="Rata-rata (mm)", color="#3B82F6", zorder=3)
        bars2 = ax_bar.bar([i + width/2 for i in x], summary_st["Maksimum"], width, label="Rekor Maksimum (mm)", color="#0F172A", zorder=3)

        for b in bars1:
            ax_bar.text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{b.get_height():.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1D4ED8")
        for b in bars2:
            ax_bar.text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{b.get_height():.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F172A")

        ax_bar.set_title("Perbandingan Rata-rata vs Rekor Maksimum", fontsize=11, fontweight="bold", color="#0F172A", pad=12)
        ax_bar.set_xticks(list(x))
        ax_bar.set_xticklabels(summary_st["Stasiun"], fontsize=9.5, fontweight="bold", color="#334155")
        ax_bar.set_ylabel("Curah Hujan (mm)", fontsize=9.5, fontweight="bold", color="#334155")
        ax_bar.set_ylim(0, summary_st["Maksimum"].max() * 1.18)
        ax_bar.spines["top"].set_visible(False)
        ax_bar.spines["right"].set_visible(False)
        ax_bar.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
        ax_bar.legend(frameon=False, loc="upper right", fontsize=9)

        # Panel Kanan: 5 Grafik Mini Terpisah
        palette = ["#2563EB", "#0D9488", "#D97706", "#7C3AED", "#E11D48"]
        stasiun_urut = summary_st["Stasiun"].tolist()

        for idx, stasiun in enumerate(stasiun_urut):
            ax_sub = fig_dash.add_subplot(gs[idx, 1])
            grup = data_max[data_max["Stasiun"] == stasiun].sort_values("Tahun")
            warna = palette[idx % len(palette)]

            ax_sub.plot(grup["Tahun"], grup["Curah Hujan (mm)"], color=warna, linewidth=2, marker="o", markersize=4)
            ax_sub.fill_between(grup["Tahun"], grup["Curah Hujan (mm)"], color=warna, alpha=0.12)
            ax_sub.set_ylabel(stasiun, fontsize=8.5, fontweight="bold", color="#1E293B", rotation=0, ha="right", va="center", labelpad=8)
            ax_sub.set_yticks([])
            ax_sub.spines["top"].set_visible(False)
            ax_sub.spines["right"].set_visible(False)
            ax_sub.spines["left"].set_visible(False)
            ax_sub.grid(axis="x", linestyle=":", alpha=0.5, color="#CBD5E1")

            if idx == 0:
                ax_sub.set_title(f"Pola Tren Tahunan per Pos ({rentang})", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
            if idx < len(stasiun_urut) - 1:
                ax_sub.set_xticks(grup["Tahun"])
                ax_sub.set_xticklabels([])
                ax_sub.spines["bottom"].set_visible(False)
            else:
                ax_sub.set_xticks(grup["Tahun"])
                ax_sub.tick_params(axis="x", labelsize=8.5)

        st.pyplot(fig_dash)

        col_btn_d1, col_btn_d2 = st.columns([1, 2.5])
        with col_btn_d1:
            st.download_button(
                label="🖼️ Unduh Ringkasan Grafik (.png)",
                data=fig_to_png_bytes(fig_dash),
                file_name="Ringkasan_Grafik_Hujan.png",
                mime="image/png"
            )

# ==========================================
# 2. INPUT DATA
# ==========================================
elif menu == "📂  Input Data":
    render_hero(
        "Data Ingestion & Validation",
        "Input & Ekstraksi Data Curah Hujan",
        "Unggah file data hujan harian asli BMKG atau gunakan Template Standar (3 kolom). Sistem otomatis mengambil nilai maksimum tahunan tiap pos."
    )

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("""
        <div class="section-card" style="margin-bottom: 10px;">
            <div class="section-title">📥 Belum Punya Format BMKG?</div>
            <div class="section-sub" style="margin-bottom: 0;">
                Unduh <b>Template Standar (3 Kolom)</b>. Cocok jika Anda hanya memiliki data hujan harian non-BMKG, maksimum bulanan, atau maksimum tahunan.
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.download_button(
            label="📥 Unduh Template Excel (.xlsx)",
            data=generate_template_excel(),
            file_name="Template_Data_Hujan_RainStat.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with col_t2:
        st.markdown("""
        <div class="section-card" style="margin-bottom: 10px;">
            <div class="section-title">✨ Ingin Coba Tanpa Unggah File?</div>
            <div class="section-sub" style="margin-bottom: 0;">
                Gunakan <b>Dataset Contoh (5 Pos, 10 Tahun)</b> untuk langsung melihat seluruh hasil statistik, distribusi, uji validasi, dan grafik.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("✨ Muat Data Demo", type="primary", use_container_width=True):
            demo_df = get_demo_data()
            st.session_state["data_harian"] = demo_df
            st.session_state["data_maksimum"] = demo_df.copy()
            st.session_state["daftar_stasiun"] = sorted(demo_df["Stasiun"].unique().tolist())
            st.session_state["sumber_data"] = "Dataset Contoh (Demo — 5 Pos Stasiun)"
            st.rerun()

    with st.expander("❓ Lihat Contoh Struktur Tabel Standar & Aturan Pengisian"):
        st.markdown("""
- **Data Asli BMKG (`.xlsx` / `.xls`):** Unggah langsung tanpa perlu diubah.
- **Template Standar (`.xlsx` / `.csv`):** Cukup berisi 3 kolom persis seperti contoh di bawah. Jika hanya punya **data maks tahunan**, cukup isi **1 baris per tahun** (tidak perlu isi tanda strip `-` untuk hari yang kosong).
        """)
        st.dataframe(pd.DataFrame({
            "Stasiun": ["Pos A", "Pos A", "Pos B", "Pos B"],
            "Tahun": [2022, 2023, 2022, 2023],
            "Curah Hujan (mm)": [134.2, 87.5, 108.6, 139.0]
        }), use_container_width=True, hide_index=True)

    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Unggah File Data Hujan — Excel (.xlsx/.xls) atau CSV (.csv)",
        type=["xlsx", "xls", "csv"]
    )

    if uploaded_file is None:
        st.session_state["last_uploaded_key"] = None
    else:
        file_key = f"{uploaded_file.name}_{uploaded_file.size}"
        if st.session_state.get("last_uploaded_key") != file_key:
            try:
                with st.spinner("Membaca struktur tabel dan memvalidasi data..."):
                    uploaded_file.seek(0)
                    hasil_baca = read_uploaded_file(uploaded_file)
                    data = hasil_baca["data"]

                if {"Stasiun", "Tahun", "Curah Hujan (mm)"}.issubset(set(data.columns)):
                    data["Curah Hujan (mm)"] = pd.to_numeric(data["Curah Hujan (mm)"], errors="coerce")
                    data["Tahun"] = pd.to_numeric(data["Tahun"], errors="coerce")
                    data_valid = data.dropna(subset=["Curah Hujan (mm)", "Tahun", "Stasiun"]).copy()
                    data_valid["Tahun"] = data_valid["Tahun"].astype(int)
                    data_valid["Stasiun"] = data_valid["Stasiun"].astype(str).str.strip()

                    if data_valid.empty:
                        st.error("Tidak ditemukan baris data valid. Pastikan kolom Stasiun, Tahun, dan Curah Hujan (mm) terisi angka.")
                    elif (data_valid["Curah Hujan (mm)"] < 0).any():
                        st.error("Curah hujan harus bernilai positif (Ri >= 0).")
                    else:
                        maksimum_tahunan = (
                            data_valid.groupby(["Stasiun", "Tahun"], as_index=False)["Curah Hujan (mm)"]
                            .max()
                            .sort_values(["Stasiun", "Tahun"])
                            .reset_index(drop=True)
                        )

                        st.session_state["data_harian"] = data
                        st.session_state["data_maksimum"] = maksimum_tahunan
                        st.session_state["daftar_stasiun"] = sorted(maksimum_tahunan["Stasiun"].unique().tolist())
                        st.session_state["sumber_data"] = f"{uploaded_file.name} (Format: {hasil_baca['jenis']})"
                        st.session_state["last_uploaded_key"] = file_key
                        st.rerun()
                else:
                    st.warning("Format file tidak sesuai. Pastikan unggah file BMKG asli atau Template dengan kolom 'Stasiun', 'Tahun', dan 'Curah Hujan (mm)'.")
                    st.dataframe(data.head(20), use_container_width=True)

            except Exception as e:
                st.error("File tidak terbaca. Pastikan file sesuai format BMKG atau gunakan Template Standar di atas.")
                st.code(str(e))

    if "data_maksimum" in st.session_state:
        maksimum_tahunan = st.session_state["data_maksimum"]
        sumber = st.session_state.get("sumber_data", "Dataset Aktif")

        st.success(f"Dataset aktif dari **{sumber}** — ditemukan **{len(st.session_state['daftar_stasiun'])} stasiun**.")

        jumlah_per_stasiun = maksimum_tahunan.groupby("Stasiun")["Tahun"].count()
        if (jumlah_per_stasiun < 4).any():
            st.warning("Beberapa stasiun memiliki jumlah data kurang dari 4 tahun (n < 4).")

        c1, c2, c3 = st.columns(3)
        with c1:
            render_kpi("Stasiun Terdeteksi", f"{len(st.session_state['daftar_stasiun'])} Stasiun", ", ".join(st.session_state["daftar_stasiun"]))
        with c2:
            render_kpi("Total Record Maksimum", f"{len(maksimum_tahunan)} Baris", "Data hujan maksimum tahunan", "teal")
        with c3:
            render_kpi("Rentang Tahun", f"{int(maksimum_tahunan['Tahun'].min())} - {int(maksimum_tahunan['Tahun'].max())}", "Siap dianalisis", "indigo")

        tab1, tab2 = st.tabs(["📊 Tabel Ringkasan (Pivot per Tahun)", "📋 Daftar Lengkap Maksimum Tahunan"])
        with tab1:
            pivot_df = maksimum_tahunan.pivot(index="Tahun", columns="Stasiun", values="Curah Hujan (mm)")
            st.dataframe(pivot_df, use_container_width=True)
        with tab2:
            st.dataframe(maksimum_tahunan, use_container_width=True, hide_index=True)

# ==========================================
# 3. STATISTIK DATA
# ==========================================
elif menu == "📐  Statistik Data":
    render_hero(
        "Statistical Parameters",
        "Parameter Statistik & Kriteria Distribusi",
        "Perhitungan momen statistik (R̄, S, Cv, Cs, Ck) dan penentuan kandidat distribusi probabilitas berdasarkan syarat batas hidrologi."
    )

    if "data_maksimum" not in st.session_state:
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")
    else:
        df_stat = hitung_statistik(st.session_state["data_maksimum"])

        st.markdown("""
        <div class="section-card">
            <div class="section-title">Tabel Parameter Statistik & Kandidat Terpilih</div>
            <div class="section-sub">Evaluasi otomatis syarat kemencengan (Cs) dan kurtosis (Ck) untuk setiap pos pengamatan.</div>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(df_stat, use_container_width=True, hide_index=True)

        with st.expander("ℹ️ Acuan Rumus & Syarat Batas Pemilihan Distribusi"):
            st.markdown("""
            * **Distribusi Normal:** $|C_s| \\le 0{,}5$ dan $|C_k - 3| \\le 1$
            * **Distribusi Log Normal:** $|(C_v^3 + 3C_v) - C_s| \\le 0{,}5$ dan $|C_k - (C_v^8 + 6C_v^6 + 15C_v^4 + 16C_v^2 + 3)| \\le 1$
            * **Distribusi Gumbel:** $|C_s - 1{,}1396| \\le 0{,}5$ dan $|C_k - 5{,}4002| \\le 1$
            * **Distribusi Log Pearson Tipe III:** Digunakan apabila data tidak memenuhi ketiga kriteria di atas.
            """)

# ==========================================
# 4. DISTRIBUSI PROBABILITAS
# ==========================================
elif menu == "📈  Distribusi Probabilitas":
    render_hero(
        "Design Rainfall Estimation",
        "Perhitungan Curah Hujan Rancangan (XT)",
        "Estimasi curah hujan rencana pada kala ulang T = 2, 5, 10, 25, 50, dan 100 tahun menggunakan empat metode distribusi."
    )

    with st.expander("📋 Lihat Tabel Referensi Parameter (Yn, Sn, dan KT Gauss)", expanded=False):
        df_yn_sn, df_gauss = get_tabel_referensi()
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.markdown("**Tabel Reduced Mean ($Y_n$) & Reduced Std Dev ($S_n$)**")
            st.dataframe(df_yn_sn, use_container_width=True, hide_index=True)
        with col_t2:
            st.markdown("**Tabel Faktor Frekuensi Gauss ($K_T$)**")
            st.dataframe(df_gauss, use_container_width=True, hide_index=True)

    if "data_maksimum" not in st.session_state:
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")
    else:
        df_dist = hitung_distribusi(st.session_state["data_maksimum"])
        stasiun_list = sorted(df_dist["Stasiun"].unique().tolist())

        tab_semua, tab_per_stasiun = st.tabs(["📑 Semua Stasiun", "🔍 Filter per Stasiun"])
        with tab_semua:
            st.dataframe(df_dist, use_container_width=True, hide_index=True)
        with tab_per_stasiun:
            pilih = st.selectbox("Pilih Stasiun:", stasiun_list, key="dist_select")
            st.dataframe(df_dist[df_dist["Stasiun"] == pilih], use_container_width=True, hide_index=True)

# ==========================================
# 5. UJI KESESUAIAN
# ==========================================
elif menu == "✅  Uji Kesesuaian":
    render_hero(
        "Goodness-of-Fit Testing",
        "Uji Kesesuaian Distribusi (α = 5%)",
        "Pengujian hipotesis sebaran teoretis terhadap data pengamatan menggunakan uji Chi-Square dan Smirnov-Kolmogorov."
    )

    if "data_maksimum" not in st.session_state:
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")
    else:
        df_uji = uji_kesesuaian(st.session_state["data_maksimum"])
        st.dataframe(df_uji, use_container_width=True, hide_index=True)

# ==========================================
# 6. HASIL ANALISIS & GRAFIK
# ==========================================
elif menu == "🎯  Hasil Analisis":
    render_hero(
        "Final Hydrological Report",
        "Hasil Akhir Klasifikasi & Kurva Hujan Rancangan",
        "Ringkasan keputusan distribusi terbaik per stasiun, kurva kala ulang (T vs XT), serta ekspor grafik & laporan Excel."
    )

    if "data_maksimum" not in st.session_state:
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")
    else:
        data_max = st.session_state["data_maksimum"]
        df_stat = hitung_statistik(data_max)
        df_dist = hitung_distribusi(data_max)
        df_uji = uji_kesesuaian(data_max)

        stasiun_list = df_stat["Stasiun"].tolist()
        pilih_stasiun = st.selectbox("Pilih Pos Stasiun Pengamatan:", stasiun_list)

        stat_row = df_stat[df_stat["Stasiun"] == pilih_stasiun].iloc[0]
        kandidat = stat_row["Kandidat Distribusi"]
        uji_stasiun = df_uji[df_uji["Stasiun"] == pilih_stasiun]
        dist_stasiun = df_dist[df_dist["Stasiun"] == pilih_stasiun]
        uji_kandidat = uji_stasiun[uji_stasiun["Distribusi"] == kandidat].iloc[0]

        c1, c2, c3 = st.columns(3)
        with c1:
            render_kpi("Kandidat Klasifikasi", kandidat, f"Cs = {stat_row['Cs']} | Ck = {stat_row['Ck']}")
        with c2:
            render_kpi(
                "Uji Chi-Square",
                uji_kandidat["Uji Chi-Square"],
                f"X² Hitung ({uji_kandidat['X2 Hitung']}) vs Kritis ({uji_kandidat['X2 Kritis']})",
                "teal" if uji_kandidat["Uji Chi-Square"] == "Lolos" else "amber"
            )
        with c3:
            render_kpi(
                "Uji Smirnov-Kolmogorov",
                uji_kandidat["Uji K-S"],
                f"Δmax ({uji_kandidat['Delta Max']}) vs Δkritis ({uji_kandidat['Delta Kritis']})",
                "teal" if uji_kandidat["Uji K-S"] == "Lolos" else "amber"
            )

        if uji_kandidat["Status Akhir"] == "Lolos Kedua Uji":
            st.success(f"Distribusi **{kandidat}** memenuhi kriteria statistik dan **LOLOS** uji Chi-Square maupun Smirnov-Kolmogorov.")
        else:
            alternatif = uji_stasiun[uji_stasiun["Status Akhir"] == "Lolos Kedua Uji"]["Distribusi"].tolist()
            alt_text = ", ".join(alternatif) if alternatif else "Belum ada"
            st.warning(f"Kandidat utama (**{kandidat}**) tidak lolos uji Chi-Square. Alternatif yang lolos kedua uji: **{alt_text}**.")

        col_kiri, col_kanan = st.columns([1.15, 1])
        with col_kiri:
            st.markdown("#### 📋 Rangkuman Uji Kesesuaian")
            st.dataframe(
                uji_stasiun[["Distribusi", "X2 Hitung", "X2 Kritis", "Uji Chi-Square", "Delta Max", "Delta Kritis", "Uji K-S"]],
                use_container_width=True,
                hide_index=True
            )
        with col_kanan:
            st.markdown("#### 💧 Curah Hujan Rancangan XT (mm)")
            st.dataframe(
                dist_stasiun[["Kala Ulang T (Tahun)", "Normal (mm)", "Log Normal (mm)", "Gumbel (mm)", "Log Pearson III (mm)"]],
                use_container_width=True,
                hide_index=True
            )

        st.markdown("#### 📈 Kurva Distribusi Hujan Rancangan (T vs XT)")
        fig, ax = plt.subplots(figsize=(10, 4.3))
        t_vals = dist_stasiun["Kala Ulang T (Tahun)"]

        ax.plot(t_vals, dist_stasiun["Normal (mm)"], marker="o", linewidth=2, color="#2563EB", label="Normal")
        ax.plot(t_vals, dist_stasiun["Log Normal (mm)"], marker="s", linewidth=2, color="#0D9488", label="Log Normal")
        ax.plot(t_vals, dist_stasiun["Gumbel (mm)"], marker="^", linewidth=2, color="#D97706", label="Gumbel")
        ax.plot(t_vals, dist_stasiun["Log Pearson III (mm)"], marker="D", linewidth=2.4, color="#7C3AED", label="Log Pearson III")

        ax.set_xscale("log")
        ax.set_xticks(t_vals)
        ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
        ax.set_xlabel("Kala Ulang T (Tahun)", fontsize=10, fontweight="bold", color="#334155")
        ax.set_ylabel("Curah Hujan Rencana XT (mm)", fontsize=10, fontweight="bold", color="#334155")
        ax.set_title(f"Kurva Frekuensi Curah Hujan — Stasiun {pilih_stasiun}", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(True, which="both", linestyle="--", alpha=0.45, color="#CBD5E1")
        ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", ncol=4, loc="upper left")
        plt.tight_layout()
        st.pyplot(fig)

        # Baris Tombol Export (Grafik PNG & Laporan Excel)
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            data_max.to_excel(writer, sheet_name="Data_Maksimum", index=False)
            df_stat.to_excel(writer, sheet_name="Statistik_Kriteria", index=False)
            df_dist.to_excel(writer, sheet_name="Hujan_Rancangan", index=False)
            df_uji.to_excel(writer, sheet_name="Uji_Kesesuaian", index=False)

        col_dl1, col_dl2, col_dl3 = st.columns([1, 1, 1.5])
        with col_dl1:
            st.download_button(
                label=f"🖼️ Unduh Grafik {pilih_stasiun} (.png)",
                data=fig_to_png_bytes(fig),
                file_name=f"Kurva_Distribusi_{pilih_stasiun}.png",
                mime="image/png"
            )
        with col_dl2:
            st.download_button(
                label="📥 Unduh Laporan Lengkap (.xlsx)",
                data=buffer.getvalue(),
                file_name="Laporan_Analisis_Hujan.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
