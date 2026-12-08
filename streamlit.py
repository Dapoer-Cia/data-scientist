import os
import io
import requests
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ==============================================================================
# 1. KONFIGURASI HALAMAN & MODE EMBED FULL-STACK
# ==============================================================================
st.set_page_config(
    page_title="Dasbor Pemantauan Usaha & Biaya Produksi - Dapoer Cia",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="auto"
)

try:
    is_embed = st.query_params.get("embed", "false").lower() == "true"
except Exception:
    is_embed = False

embed_css = """
    header[data-testid="stHeader"] { display: none; }
    .block-container { padding-top: 1rem; padding-bottom: 1.5rem; }
    footer { visibility: hidden; }
""" if is_embed else ""

PLOTLY_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}

# ==============================================================================
# 2. TIPOGRAFI & CSS RESPONSIF (DESKTOP, NAVBAR TERBUKA, & HP)
# ==============================================================================
st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@700;800&family=Sora:wght@700;800&display=swap');

        {embed_css}

        /* Ruang konten utama responsif */
        .block-container {{
            padding-left: 1.6rem;
            padding-right: 1.6rem;
            max-width: 1380px;
        }}

        /* Teks Isi Standar */
        html, body, [class*="css"], p, li, span, label {{
            font-family: 'Inter', sans-serif;
            color: #334155;
        }}

        /* Brand Sidebar (Headline Khas Tanpa Emotikon) */
        .sidebar-brand {{
            font-family: 'Sora', sans-serif;
            font-size: 1.68rem;
            font-weight: 800;
            color: #0f172a;
            letter-spacing: -0.03em;
            line-height: 1.15;
            padding-bottom: 0.65rem;
            margin-bottom: 0.85rem;
            border-bottom: 2px solid #e2e8f0;
        }}
        .sidebar-brand span {{
            font-family: 'Sora', sans-serif;
            color: #1d4ed8;
        }}

        /* 1. HEADLINE UTAMA HALAMAN (Di Tengah, Responsif) */
        .header-wrapper {{
            text-align: center;
            padding: 0.3rem 0.5rem 1rem 0.5rem;
            border-bottom: 1px solid #e2e8f0;
            margin-bottom: 1.2rem;
        }}
        .dash-headline {{
            font-family: 'Sora', sans-serif;
            font-size: clamp(1.32rem, 2.3vw, 1.95rem);
            font-weight: 800;
            color: #0f172a;
            letter-spacing: -0.025em;
            line-height: 1.25;
            margin-bottom: 0.3rem;
        }}
        .dash-subtitle {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: clamp(0.95rem, 1.3vw, 1.08rem);
            font-weight: 700;
            color: #1d4ed8;
        }}

        /* 2. SUB-HEADLINE (Judul Bagian & Grafik) */
        .dash-subheadline {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: clamp(1.04rem, 1.45vw, 1.2rem);
            font-weight: 700;
            color: #1e3a8a;
            line-height: 1.35;
            margin-top: 0.35rem;
            margin-bottom: 0.25rem;
        }}

        /* Judul Kecil di Atas Masing-Masing Grafik (Anti-Tabrakan dengan Legenda) */
        .chart-card-title {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.98rem;
            font-weight: 700;
            color: #0f172a;
            margin-top: 0.35rem;
            margin-bottom: 0.25rem;
            line-height: 1.3;
        }}

        /* 3. ISI / DESKRIPSI (Keterangan Grafik) */
        .dash-body {{
            font-family: 'Inter', sans-serif;
            font-size: 0.92rem;
            font-weight: 400;
            color: #475569;
            line-height: 1.6;
            margin-bottom: 0.85rem;
        }}

        /* Keterangan Kecil */
        .dash-caption-small {{
            font-family: 'Inter', sans-serif;
            font-size: 0.82rem;
            font-weight: 400;
            color: #64748b;
            line-height: 1.45;
            margin-bottom: 0.55rem;
        }}

        /* Kartu KPI Kustom (Responsif saat Navbar Dibuka maupun di HP) */
        .kpi-card {{
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            border-radius: 12px;
            padding: 13px 14px;
            min-height: 116px;
            height: 100%;
            margin-bottom: 0.5rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .kpi-label {{
            font-family: 'Inter', sans-serif;
            font-size: 0.81rem;
            font-weight: 600;
            color: #64748b;
            margin-bottom: 5px;
            line-height: 1.25;
        }}
        .kpi-value {{
            font-family: 'Sora', sans-serif;
            font-size: clamp(1.15rem, 1.55vw, 1.45rem);
            font-weight: 800;
            color: #0f172a;
            line-height: 1.15;
            margin-bottom: 7px;
            word-break: break-word;
        }}
        .kpi-pill {{
            display: inline-block;
            font-family: 'Inter', sans-serif;
            font-size: 0.76rem;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 6px;
            width: fit-content;
            line-height: 1.25;
        }}
        .pill-green {{ background-color: #dcfce7; color: #166534; }}
        .pill-red   {{ background-color: #fee2e2; color: #991b1b; }}
        .pill-blue  {{ background-color: #dbeafe; color: #1e40af; }}

        /* Styling Tab Navigasi Modern & Otomatis Wrap di Layar Sempit / HP */
        div[data-baseweb="tab-list"] {{
            background-color: #f1f5f9;
            padding: 6px;
            border-radius: 12px;
            gap: 6px;
            border: 1px solid #e2e8f0;
            flex-wrap: wrap !important;
        }}
        button[data-baseweb="tab"] {{
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 0.88rem !important;
            font-weight: 700 !important;
            color: #475569 !important;
            background-color: transparent !important;
            border-radius: 8px !important;
            padding: 8px 13px !important;
            border: none !important;
            white-space: normal !important;
            text-align: center !important;
            line-height: 1.25 !important;
            transition: all 0.2s ease;
        }}
        button[data-baseweb="tab"]:hover {{
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            background-color: #ffffff !important;
            color: #1d4ed8 !important;
            box-shadow: 0 2px 5px rgba(15, 23, 42, 0.08) !important;
        }}
        div[data-baseweb="tab-highlight"] {{
            display: none !important;
        }}

        /* Radio button horizontal agar rapi turun baris di HP */
        div[role="radiogroup"] {{
            flex-wrap: wrap !important;
            gap: 0.4rem 1rem !important;
        }}

        /* Kotak Kesimpulan Mudah Dipahami */
        .insight-card {{
            background-color: #f8fafc;
            border-left: 4px solid #2563eb;
            border-top: 1px solid #e2e8f0;
            border-right: 1px solid #e2e8f0;
            border-bottom: 1px solid #e2e8f0;
            padding: 13px 16px;
            border-radius: 0 10px 10px 0;
            margin-top: 0.5rem;
            margin-bottom: 1rem;
        }}
        .insight-card-title {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.96rem;
            font-weight: 700;
            color: #1e40af;
            margin-bottom: 5px;
        }}
        .insight-card-text {{
            font-family: 'Inter', sans-serif;
            font-size: 0.9rem;
            color: #334155;
            line-height: 1.6;
            margin: 0;
        }}

        /* Penyesuaian Khusus Layar Tablet / Navbar Terbuka & HP */
        @media (max-width: 992px) {{
            .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
            }}
            button[data-baseweb="tab"] {{
                flex: 1 1 46% !important;
                font-size: 0.84rem !important;
                padding: 8px 10px !important;
            }}
        }}

        @media (max-width: 640px) {{
            .block-container {{
                padding-left: 0.75rem;
                padding-right: 0.75rem;
                padding-top: 2.6rem;
            }}
            .kpi-card {{
                min-height: auto;
                padding: 12px 14px;
                margin-bottom: 0.55rem;
            }}
            .kpi-value {{
                font-size: 1.32rem;
            }}
            button[data-baseweb="tab"] {{
                flex: 1 1 100% !important;
                font-size: 0.85rem !important;
            }}
        }}
    </style>
    """,
    unsafe_allow_html=True
)


def apply_clean_chart_layout(fig, has_legend: bool = False, **kwargs):
    """Menerapkan tata letak grafik yang rapi di semua ukuran layar (desktop, navbar terbuka, & HP)."""
    top_margin = 55 if has_legend else 20
    base_layout = dict(
        font=dict(family="Inter, sans-serif", size=12, color="#334155"),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="#cbd5e1",
            font=dict(family="Inter, sans-serif", size=12, color="#0f172a"),
            namelength=-1
        ),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        margin=dict(t=top_margin, b=30, l=45, r=16)
    )
    if has_legend:
        base_layout["legend"] = dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11.5)
        )
    base_layout.update(kwargs)
    fig.update_layout(**base_layout)
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def render_chart_title(title: str):
    """Menampilkan judul grafik terpisah di atas kanvas agar tidak pernah bertabrakan dengan legenda."""
    st.markdown(f'<div class="chart-card-title">{title}</div>', unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, subtext: str, tone: str = "blue"):
    """Menampilkan kartu KPI kustom tanpa pemotongan teks."""
    pill_class = f"pill-{tone}"
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-pill {pill_class}">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_section_header(subheadline: str, description: str, small_desc: bool = False):
    """Menampilkan Sub-headline dan Teks Isi dengan gaya tipografi yang konsisten."""
    st.markdown(f'<div class="dash-subheadline">{subheadline}</div>', unsafe_allow_html=True)
    if description:
        css_cls = "dash-caption-small" if small_desc else "dash-body"
        st.markdown(f'<div class="{css_cls}">{description}</div>', unsafe_allow_html=True)


def render_insight_box(title: str, text: str):
    """Menampilkan kotak kesimpulan singkat dengan bahasa yang mudah dipahami."""
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-card-title">{title}</div>
            <p class="insight-card-text">{text}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==============================================================================
# 3. PEMUATAN & PEMBERSIHAN DATA USAHA
# ==============================================================================
MAPPING_BAHAN_STD = {
    "BB": "Blue Band",
    "Minyak gor": "Minyak goreng",
    "Trigu": "Tepung terigu",
    "Baking pwd": "Baking powder",
    "Vanila": "Vanili",
    "Vanilli": "Vanili",
    "Wijn": "Wijen"
}


def add_year_month_cols(df: pd.DataFrame, date_col: str = "tanggal", month_col: str = "bulan") -> pd.DataFrame:
    """Menjamin keberadaan kolom tahun (str) dan bulan_num (int 1..12) untuk filtering."""
    out = df.copy()
    if date_col in out.columns:
        out[date_col] = pd.to_datetime(out[date_col], errors="coerce")
        if month_col not in out.columns:
            out[month_col] = out[date_col].dt.to_period("M").astype(str)
    out[month_col] = out[month_col].astype(str)
    out["tahun"] = out[month_col].str[:4]
    out["bulan_num"] = pd.to_numeric(out[month_col].str[5:7], errors="coerce")
    return out


def process_raw_workbook(xls: pd.ExcelFile) -> dict:
    """Membersihkan dataset mentah (6 sheet) sesuai standar UMKM Dapoer Cia."""
    df_transaksi = pd.read_excel(xls, sheet_name="Transaksi_Stok")
    df_batch = pd.read_excel(xls, sheet_name="Rekap_Batch")
    df_laporan = pd.read_excel(xls, sheet_name="Laporan_Bulanan")
    df_harga = pd.read_excel(xls, sheet_name="Harga_Bulanan")
    df_resep = pd.read_excel(xls, sheet_name="Resep_Okt2026")
    df_kalender = pd.read_excel(xls, sheet_name="Kalender_Produksi")

    cols_to_drop = [
        c for c in ["id_transaksi", "id_batch", "tempat_beli", "metode_bayar", "catatan_mentah"]
        if c in df_transaksi.columns
    ]
    df_transaksi_clean = add_year_month_cols(df_transaksi.drop(columns=cols_to_drop).copy())
    df_transaksi_clean["bahan"] = df_transaksi_clean["bahan"].replace(MAPPING_BAHAN_STD)
    df_transaksi_clean["status_kelengkapan"] = np.where(
        (df_transaksi_clean["jenis_transaksi"] == "Pembelian") & (df_transaksi_clean["total_nilai"].isnull()),
        "Pembelian Tanpa Harga",
        np.where(
            (df_transaksi_clean["jenis_transaksi"] == "Pemakaian") & (df_transaksi_clean["jumlah"].isnull()),
            "Pemakaian Tanpa Jumlah",
            "Lengkap"
        )
    )

    df_batch_clean = add_year_month_cols(df_batch.drop_duplicates().copy())
    df_batch_clean["status_laba"] = np.where(df_batch_clean["laba_bersih"] < 0, "Rugi", "Untung")

    df_harga_clean = add_year_month_cols(df_harga.copy())

    df_resep_bahan = df_resep.iloc[:10].copy()
    df_resep_bahan["kebutuhan_per_10_pouch"] = pd.to_numeric(
        df_resep_bahan["kebutuhan_per_10_pouch"], errors="coerce"
    )

    df_kalender_clean = add_year_month_cols(df_kalender.copy())

    return {
        "transaksi": df_transaksi_clean,
        "batch": df_batch_clean,
        "laporan": df_laporan,
        "harga": df_harga_clean,
        "resep_bahan": df_resep_bahan,
        "kalender": df_kalender_clean
    }


def load_excel_any_format(source) -> dict:
    """Memuat file Excel baik dalam format Clean (7 sheet) maupun Raw (6 sheet)."""
    xls = pd.ExcelFile(source)
    sheets = xls.sheet_names

    if "Transaksi_Stok_Clean" in sheets and "Rekap_Batch_Clean" in sheets:
        df_trx = add_year_month_cols(pd.read_excel(xls, sheet_name="Transaksi_Stok_Clean"))
        df_batch = add_year_month_cols(pd.read_excel(xls, sheet_name="Rekap_Batch_Clean"))
        df_laporan = pd.read_excel(xls, sheet_name="Laporan_Bulanan_Clean")
        df_harga = add_year_month_cols(pd.read_excel(xls, sheet_name="Harga_Bulanan_Clean"))
        df_resep_bahan = pd.read_excel(xls, sheet_name="Resep_Bahan_Clean")
        df_kalender = add_year_month_cols(pd.read_excel(xls, sheet_name="Kalender_Produksi_Clean"))

        return {
            "transaksi": df_trx,
            "batch": df_batch,
            "laporan": df_laporan,
            "harga": df_harga,
            "resep_bahan": df_resep_bahan,
            "kalender": df_kalender
        }
    elif "Transaksi_Stok" in sheets and "Rekap_Batch" in sheets:
        return process_raw_workbook(xls)
    else:
        raise ValueError("Format sheet Excel tidak dikenali. Gunakan dataset Onde Ketawa Dapoer Cia.")


def generate_fallback_dummy_data() -> dict:
    """Data simulasi cadangan jika file lokal belum tersedia."""
    rng = np.random.default_rng(42)
    dates = pd.date_range("2024-01-01", "2026-09-30", freq="D")
    hari_map = {0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis", 4: "Jumat", 5: "Sabtu", 6: "Minggu"}
    batch_rows, kalender_rows = [], []
    batch_sizes = [5, 10, 12, 15, 20, 25, 30, 40, 50]
    counter = 1

    for d in dates:
        if rng.random() < (0.28 if d.weekday() in [0, 4, 5] else 0.16):
            pouch = int(rng.choice(batch_sizes, p=[0.10, 0.10, 0.08, 0.12, 0.18, 0.14, 0.14, 0.08, 0.06]))
            biaya = round(pouch * rng.uniform(11200, 12600) + 40000, 0)
            jual = 17000 if d.year == 2024 else (18000 if d.year == 2025 else 19000)
            omzet = pouch * jual
            laba = omzet - biaya
            bid = f"B-{counter:04d}"
            counter += 1
            batch_rows.append({
                "id_batch": bid, "tanggal": d, "bulan": d.strftime("%Y-%m"),
                "tahun": str(d.year), "bulan_num": d.month,
                "jumlah_pouch": pouch, "pemasukan": omzet, "total_pengeluaran": biaya,
                "laba_bersih": laba, "hpp_per_pouch": round(biaya / pouch, 2),
                "status_laba": "Rugi" if laba < 0 else "Untung"
            })
            kalender_rows.append({
                "tanggal": d, "bulan": d.strftime("%Y-%m"), "tahun": str(d.year), "bulan_num": d.month,
                "hari": hari_map[d.weekday()], "jumlah_produksi": 1, "total_pouch": pouch, "id_batch": bid
            })
        else:
            kalender_rows.append({
                "tanggal": d, "bulan": d.strftime("%Y-%m"), "tahun": str(d.year), "bulan_num": d.month,
                "hari": hari_map[d.weekday()], "jumlah_produksi": 0, "total_pouch": 0, "id_batch": "Tidak Ada Produksi"
            })

    df_batch = pd.DataFrame(batch_rows)
    df_kalender = pd.DataFrame(kalender_rows)
    months = pd.period_range("2024-01", "2026-10", freq="M").astype(str)
    harga_rows = []
    for idx, m in enumerate(months):
        bb = 117500 + idx * 260 + rng.normal(0, 1800)
        bt = bb + 40000
        js = 170000 if m < "2025-04" else (180000 if m < "2026-01" else 195000)
        jr = js - 20000
        harga_rows.append({
            "bulan": m, "tahun": m[:4], "bulan_num": int(m[5:7]),
            "biaya_bahan_per_10_pouch": round(bb, 0),
            "biaya_total_per_10_pouch": round(bt, 0),
            "laba_per_10_pouch_sendiri": round(js - bt, 0),
            "laba_per_10_pouch_reseller": round(jr - bt, 0)
        })
    df_harga = pd.DataFrame(harga_rows)

    bahan_list = [
        ("Tepung terigu", "gr", 500, 0.09), ("Gula halus", "gr", 250, 0.05),
        ("Telur", "butir", 2, 0.11), ("Blue Band", "gr", 100, 0.06),
        ("Wijen", "gr", 150, 0.05), ("Vanili", "gr", 2, 0.14),
        ("Baking powder", "gr", 3, 0.06), ("Garam", "sdt", 1, 0.00),
        ("Minyak goreng", "liter", 0.5, 0.11), ("Packaging pouch", "pcs", 10, 0.08)
    ]
    trx_rows = []
    for _, b in df_batch.iterrows():
        scale = b["jumlah_pouch"] / 10.0
        for nama, sat, base_qty, miss_prob in bahan_list:
            resep_qty = round(base_qty * scale, 2)
            aktual_qty = (
                round(max(0.45, resep_qty * rng.uniform(0.70, 1.30)), 2)
                if nama == "Minyak goreng"
                else round(resep_qty * rng.uniform(0.95, 1.05), 2)
            )
            trx_rows.append({
                "tanggal": b["tanggal"], "bulan": b["bulan"], "tahun": b["tahun"], "bulan_num": b["bulan_num"],
                "jenis_transaksi": "Pemakaian", "bahan": nama, "satuan": sat,
                "jumlah_pouch_batch": b["jumlah_pouch"], "jumlah": aktual_qty,
                "jumlah_resep": resep_qty, "total_nilai": np.nan, "status_kelengkapan": "Lengkap"
            })
            if rng.random() < 0.18:
                miss = rng.random() < miss_prob
                trx_rows.append({
                    "tanggal": b["tanggal"], "bulan": b["bulan"], "tahun": b["tahun"], "bulan_num": b["bulan_num"],
                    "jenis_transaksi": "Pembelian", "bahan": nama, "satuan": sat,
                    "jumlah_pouch_batch": np.nan, "jumlah": round(base_qty * 5, 2),
                    "jumlah_resep": np.nan, "total_nilai": np.nan if miss else round(rng.uniform(15000, 85000), 0),
                    "status_kelengkapan": "Pembelian Tanpa Harga" if miss else "Lengkap"
                })
    return {
        "transaksi": pd.DataFrame(trx_rows), "batch": df_batch, "laporan": pd.DataFrame(),
        "harga": df_harga, "resep_bahan": pd.DataFrame(), "kalender": df_kalender
    }


@st.cache_data(ttl=600)
def fetch_data_from_fullstack_api(api_url: str) -> dict:
    """Menarik pembaruan data dari API backend tim Full-stack."""
    resp = requests.get(api_url, timeout=15)
    resp.raise_for_status()
    if "spreadsheetml" in resp.headers.get("Content-Type", "") or api_url.endswith(".xlsx"):
        return load_excel_any_format(io.BytesIO(resp.content))

    payload = resp.json()
    data = {}
    for key in ["transaksi", "batch", "laporan", "harga", "resep_bahan", "kalender"]:
        df = pd.DataFrame(payload.get(key, []))
        if not df.empty and ("tanggal" in df.columns or "bulan" in df.columns):
            df = add_year_month_cols(df)
        data[key] = df
    return data


# ==============================================================================
# 4. SIDEBAR: SUMBER DATA & FILTER TAHUN (DROPDOWN) + BULAN (SLIDER JAN-DES)
# ==============================================================================
with st.sidebar:
    st.markdown('<div class="sidebar-brand">Dapoer <span>Cia</span></div>', unsafe_allow_html=True)

    st.markdown("**1. Sumber Data Laporan**")
    default_api_url = os.getenv("DAPOERCIA_API_URL", "")
    sumber_mode = st.radio(
        "Pilih sumber data:",
        options=[
            "Data Tersimpan (Otomatis)",
            "Unggah File Excel Baru (.xlsx)",
            "Sinkronisasi API Web Backend"
        ],
        index=0
    )

    data_dict = None
    is_dummy_active = False

    if sumber_mode == "Unggah File Excel Baru (.xlsx)":
        uploaded_file = st.file_uploader(
            "Pilih file Excel (.xlsx):",
            type=["xlsx"],
            help="Unggah file laporan Excel terbaru untuk memperbarui seluruh grafik."
        )
        if uploaded_file is not None:
            try:
                data_dict = load_excel_any_format(uploaded_file)
                st.success(f"Memuat: {uploaded_file.name}")
            except Exception as e:
                st.error(f"Gagal membaca file: {e}")

    elif sumber_mode == "Sinkronisasi API Web Backend":
        api_endpoint = st.text_input(
            "Alamat Endpoint API:",
            value=default_api_url,
            placeholder="https://api.dapoercia.id/v1/export"
        )
        if st.button("Muat Ulang Data API", use_container_width=True):
            st.cache_data.clear()
        if api_endpoint:
            try:
                data_dict = fetch_data_from_fullstack_api(api_endpoint)
                st.success("Terhubung ke API Backend")
            except Exception as e:
                st.warning(f"API belum merespons ({e}). Menggunakan data lokal.")

    if data_dict is None:
        if os.path.exists("dataset_onde_ketawa_clean.xlsx"):
            data_dict = load_excel_any_format("dataset_onde_ketawa_clean.xlsx")
        elif os.path.exists("dataset_onde_ketawa_final.xlsx"):
            data_dict = load_excel_any_format("dataset_onde_ketawa_final.xlsx")
        else:
            data_dict = generate_fallback_dummy_data()
            is_dummy_active = True

    if is_dummy_active:
        st.caption("Menampilkan data simulasi (file Excel lokal belum ditemukan).")

    st.divider()
    st.markdown("**2. Filter Rentang Waktu**")

    df_trx_all = data_dict["transaksi"]
    df_batch_all = data_dict["batch"]
    df_harga_all = data_dict["harga"]
    df_kal_all = data_dict["kalender"]

    available_years = sorted(
        list(set(df_batch_all["tahun"].dropna().unique()) | set(df_harga_all["tahun"].dropna().unique())),
        reverse=True
    )
    opsi_tahun = ["Semua Tahun"] + available_years
    pilih_tahun = st.selectbox("Pilih Tahun:", options=opsi_tahun, index=0)

    nama_bulan_list = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    bulan_map_idx = {nama: idx + 1 for idx, nama in enumerate(nama_bulan_list)}

    rentang_bulan = st.select_slider(
        "Geser Rentang Bulan (Jan – Des):",
        options=nama_bulan_list,
        value=("Jan", "Des")
    )
    b_start_num = bulan_map_idx[rentang_bulan[0]]
    b_end_num = bulan_map_idx[rentang_bulan[1]]


# ==============================================================================
# 5. PENERAPAN FILTER TAHUN & BULAN
# ==============================================================================
def filter_by_time(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    cond_month = (df["bulan_num"] >= b_start_num) & (df["bulan_num"] <= b_end_num)
    if pilih_tahun == "Semua Tahun":
        return df[cond_month].copy()
    return df[(df["tahun"] == pilih_tahun) & cond_month].copy()


df_batch_f = filter_by_time(df_batch_all)
df_trx_f = filter_by_time(df_trx_all)
df_harga_f = filter_by_time(df_harga_all)
df_kal_f = filter_by_time(df_kal_all)


# ==============================================================================
# 6. HEADER UTAMA HALAMAN (DI TENGAH, TANPA PERIODE) & 5 KARTU KPI
# ==============================================================================
st.markdown(
    """
    <div class="header-wrapper">
        <div class="dash-headline">Dasbor Pemantauan Usaha & Biaya Produksi</div>
        <div class="dash-subtitle">Dapoer Cia (Onde Ketawa)</div>
    </div>
    """,
    unsafe_allow_html=True
)

# Kalkulasi Metrik Bisnis Utama
total_batch = len(df_batch_f)
total_pouch = int(df_batch_f["jumlah_pouch"].sum()) if total_batch > 0 else 0
total_omzet = df_batch_f["pemasukan"].sum() if total_batch > 0 else 0.0
total_laba = df_batch_f["laba_bersih"].sum() if total_batch > 0 else 0.0
margin_pct = (total_laba / total_omzet * 100) if total_omzet > 0 else 0.0
avg_hpp = df_batch_f["hpp_per_pouch"].mean() if total_batch > 0 else 0.0
jumlah_rugi = int((df_batch_f["laba_bersih"] < 0).sum()) if total_batch > 0 else 0
persen_rugi = (jumlah_rugi / total_batch * 100) if total_batch > 0 else 0.0

df_beli_f = df_trx_f[df_trx_f["jenis_transaksi"] == "Pembelian"]
total_beli = len(df_beli_f)
beli_tanpa_harga = int(df_beli_f["total_nilai"].isnull().sum()) if total_beli > 0 else 0
kelengkapan_pct = ((total_beli - beli_tanpa_harga) / total_beli * 100) if total_beli > 0 else 100.0

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    render_kpi_card(
        label="Total Omzet",
        value=f"Rp{total_omzet / 1e6:,.2f} Jt" if total_omzet >= 1e6 else f"Rp{total_omzet:,.0f}",
        subtext=f"{total_pouch:,} pouch terjual",
        tone="blue"
    )
with k2:
    render_kpi_card(
        label="Total Laba Bersih",
        value=f"Rp{total_laba / 1e6:,.2f} Jt" if abs(total_laba) >= 1e6 else f"Rp{total_laba:,.0f}",
        subtext=f"Margin bersih {margin_pct:.1f}%",
        tone="green" if total_laba >= 0 else "red"
    )
with k3:
    render_kpi_card(
        label="Rata-rata Modal",
        value=f"Rp{avg_hpp:,.0f}",
        subtext="Per 1 pouch",
        tone="green" if avg_hpp < 15000 else "red"
    )
with k4:
    render_kpi_card(
        label="Batch Rugi",
        value=f"{jumlah_rugi} Batch",
        subtext=f"{persen_rugi:.1f}% dari {total_batch} batch",
        tone="red" if jumlah_rugi > 0 else "green"
    )
with k5:
    render_kpi_card(
        label="Harga Tercatat",
        value=f"{kelengkapan_pct:.1f}%",
        subtext=f"{beli_tanpa_harga} belanja kosong" if beli_tanpa_harga > 0 else "Semua lengkap",
        tone="red" if beli_tanpa_harga > 0 else "green"
    )

st.write("")

# ==============================================================================
# 7. TABS UTAMA DASBOR (TANPA EMOTIKON & GAYA MODERN)
# ==============================================================================
tab_keuangan, tab_batch, tab_audit, tab_jadwal = st.tabs([
    "Penjualan & Keuntungan",
    "Produksi & Biaya Modal",
    "Belanja & Penggunaan Bahan",
    "Jadwal Produksi & Laporan"
])

# ------------------------------------------------------------------------------
# TAB 1: PENJUALAN & KEUNTUNGAN
# ------------------------------------------------------------------------------
with tab_keuangan:
    render_section_header(
        "1. Perbandingan Pendapatan, Pengeluaran, dan Laba Bersih",
        "Grafik di bawah memperlihatkan perbandingan uang penjualan yang masuk dengan biaya produksi yang keluar setiap bulan serta rekapitulasinya per tahun."
    )

    if df_batch_f.empty:
        st.warning("Tidak ada data transaksi pada rentang waktu yang dipilih.")
    else:
        col_bul, col_thn = st.columns([1.45, 1])

        with col_bul:
            render_chart_title("Tren Bulanan (Juta Rupiah)")
            rev_bul = (
                df_batch_f.groupby("bulan", as_index=False)
                .agg(
                    pendapatan=("pemasukan", "sum"),
                    pengeluaran=("total_pengeluaran", "sum"),
                    laba=("laba_bersih", "sum")
                )
                .sort_values("bulan")
            )
            fig_rev_b = go.Figure()
            fig_rev_b.add_trace(go.Scatter(
                x=rev_bul["bulan"], y=rev_bul["pendapatan"] / 1e6,
                name="Pendapatan", mode="lines+markers",
                line=dict(color="#1d4ed8", width=2.8),
                hovertemplate="Rp%{y:.2f} Juta<extra>Pendapatan</extra>"
            ))
            fig_rev_b.add_trace(go.Scatter(
                x=rev_bul["bulan"], y=rev_bul["pengeluaran"] / 1e6,
                name="Biaya Produksi", mode="lines+markers",
                line=dict(color="#dc2626", width=2.2, dash="dash"),
                hovertemplate="Rp%{y:.2f} Juta<extra>Biaya Produksi</extra>"
            ))
            fig_rev_b.add_trace(go.Scatter(
                x=rev_bul["bulan"], y=rev_bul["laba"] / 1e6,
                name="Laba Bersih", mode="lines+markers",
                line=dict(color="#16a34a", width=2.4),
                hovertemplate="Rp%{y:.2f} Juta<extra>Laba Bersih</extra>"
            ))
            apply_clean_chart_layout(
                fig_rev_b,
                has_legend=True,
                yaxis_title="Juta Rupiah (Rp)",
                height=370,
                hovermode="x unified"
            )
            st.plotly_chart(fig_rev_b, use_container_width=True, config=PLOTLY_CONFIG)

        with col_thn:
            render_chart_title("Total Tahunan (Juta Rupiah)")
            rev_thn = (
                df_batch_f.groupby("tahun", as_index=False)
                .agg(
                    pendapatan=("pemasukan", "sum"),
                    pengeluaran=("total_pengeluaran", "sum"),
                    laba=("laba_bersih", "sum"),
                    pouch=("jumlah_pouch", "sum")
                )
                .sort_values("tahun")
            )
            fig_rev_t = go.Figure()
            fig_rev_t.add_trace(go.Bar(
                x=rev_thn["tahun"], y=rev_thn["pendapatan"] / 1e6,
                name="Pendapatan", marker_color="#1d4ed8",
                text=[f"{v/1e6:.1f} Jt" for v in rev_thn["pendapatan"]], textposition="outside",
                hovertemplate="Rp%{y:.2f} Juta<extra>Pendapatan</extra>"
            ))
            fig_rev_t.add_trace(go.Bar(
                x=rev_thn["tahun"], y=rev_thn["pengeluaran"] / 1e6,
                name="Pengeluaran", marker_color="#dc2626",
                text=[f"{v/1e6:.1f} Jt" for v in rev_thn["pengeluaran"]], textposition="outside",
                hovertemplate="Rp%{y:.2f} Juta<extra>Pengeluaran</extra>"
            ))
            fig_rev_t.add_trace(go.Bar(
                x=rev_thn["tahun"], y=rev_thn["laba"] / 1e6,
                name="Laba Bersih", marker_color="#16a34a",
                text=[f"{v/1e6:.1f} Jt" for v in rev_thn["laba"]], textposition="outside",
                hovertemplate="Rp%{y:.2f} Juta<extra>Laba Bersih</extra>"
            ))
            apply_clean_chart_layout(
                fig_rev_t,
                has_legend=True,
                barmode="group",
                yaxis_title="Juta Rupiah (Rp)",
                yaxis_range=[0, (rev_thn["pendapatan"].max() / 1e6) * 1.28],
                height=370,
                hovermode="x unified"
            )
            st.plotly_chart(fig_rev_t, use_container_width=True, config=PLOTLY_CONFIG)

        render_insight_box(
            "💡 Apa Arti Grafik Ini?",
            "Pendapatan penjualan tertinggi terjadi pada musim ramai, seperti Maret karena bertepatan dengan Ramadan dan Lebaran, serta Agustus karena tingginya permintaan produk. Kenaikan harga jual secara bertahap juga meningkatkan laba bersih setiap tahunnya. Namun, pada November 2024, biaya produksi hampir menyamai pendapatan penjualan. Artinya, sebagian besar omzet digunakan untuk menutupi biaya produksi sehingga keuntungan yang diperoleh sangat kecil."
        )

    st.markdown("---")
    render_section_header(
        "2. Perbandingan Keuntungan Penjualan Langsung dan Reseller per 10 Pouch",
        "Membandingkan keuntungan bersih setiap 10 kemasan antara penjualan langsung ke pembeli akhir dengan penjualan melalui reseller saat harga bahan baku naik."
    )

    if df_harga_f.empty:
        st.warning("Data harga bulanan belum tersedia pada rentang waktu yang dipilih.")
    else:
        saluran_pilih = st.radio(
            "Pilih saluran penjualan yang ingin dilihat:",
            options=["Bandingkan Keduanya", "Jual Langsung Saja", "Harga Reseller Saja"],
            horizontal=True
        )

        fig_res = go.Figure()
        if saluran_pilih in ["Bandingkan Keduanya", "Jual Langsung Saja"]:
            fig_res.add_trace(go.Scatter(
                x=df_harga_f["bulan"], y=df_harga_f["laba_per_10_pouch_sendiri"],
                name="Keuntungan Jual Langsung", mode="lines+markers",
                line=dict(color="#16a34a", width=2.8),
                hovertemplate="Rp%{y:,.0f} / 10 pouch<extra>Keuntungan Jual Langsung</extra>"
            ))
        if saluran_pilih in ["Bandingkan Keduanya", "Harga Reseller Saja"]:
            fig_res.add_trace(go.Scatter(
                x=df_harga_f["bulan"], y=df_harga_f["laba_per_10_pouch_reseller"],
                name="Keuntungan Reseller", mode="lines+markers",
                line=dict(color="#dc2626", width=2.6),
                fill="tozeroy", fillcolor="rgba(220, 38, 38, 0.08)",
                hovertemplate="Rp%{y:,.0f} / 10 pouch<extra>Keuntungan Reseller</extra>"
            ))

        fig_res.add_hline(y=0, line_dash="dash", line_color="#475569", annotation_text="Batas Impas (Rp0)")
        apply_clean_chart_layout(
            fig_res,
            has_legend=True,
            height=360,
            yaxis_title="Keuntungan per 10 Pouch (Rp)",
            hovermode="x unified"
        )
        st.plotly_chart(fig_res, use_container_width=True, config=PLOTLY_CONFIG)

        render_insight_box(
            "💡 Apa Arti Grafik Ini?",
            "Area di bawah garis putus-putus Rp0 menunjukkan kerugian. Sepanjang 2024, penjualan melalui reseller sempat mengalami kerugian karena harga bahan baku meningkat, sementara harga jual belum disesuaikan. Namun, setelah harga jual diperbarui pada 2025–2026, penjualan melalui reseller maupun saluran lainnya kembali menghasilkan keuntungan."
        )

# ------------------------------------------------------------------------------
# TAB 2: PRODUKSI & BIAYA MODAL
# ------------------------------------------------------------------------------
with tab_batch:
    render_section_header(
        "1. Pengaruh Jumlah Produksi terhadap Biaya Modal per Pouch",
        "Setiap kali produksi, terdapat biaya tetap sebesar Rp40.000 yang terdiri dari tenaga kerja Rp20.000 dan transportasi Rp20.000. Semakin sedikit jumlah pouch yang diproduksi, maka semakin besar biaya produksi yang harus ditanggung per pouch."
    )

    if df_batch_f.empty:
        st.warning("Tidak ada data produksi pada rentang waktu yang dipilih.")
    else:
        eda_batch = (
            df_batch_f.groupby("jumlah_pouch", as_index=False)
            .agg(
                jumlah_batch=("id_batch", "count"),
                rata_hpp=("hpp_per_pouch", "mean"),
                batch_rugi=("laba_bersih", lambda x: (x < 0).sum())
            )
            .assign(persen_rugi=lambda d: (d["batch_rugi"] / d["jumlah_batch"]) * 100)
        )

        fig_b = make_subplots(specs=[[{"secondary_y": True}]])
        fig_b.add_trace(
            go.Bar(
                x=eda_batch["jumlah_pouch"].astype(str) + " pouch",
                y=eda_batch["rata_hpp"],
                name="Rata-rata Biaya Modal per Pouch",
                marker_color=["#dc2626" if h > 17000 else "#2563eb" for h in eda_batch["rata_hpp"]],
                text=[f"Rp{v:,.0f}" for v in eda_batch["rata_hpp"]],
                textposition="outside",
                hovertemplate="Rp%{y:,.0f} per pouch<extra>Rata-rata Biaya Modal</extra>"
            ),
            secondary_y=False
        )
        fig_b.add_trace(
            go.Scatter(
                x=eda_batch["jumlah_pouch"].astype(str) + " pouch",
                y=eda_batch["persen_rugi"],
                name="Persentase Kejadian Rugi",
                mode="lines+markers",
                line=dict(color="#991b1b", width=3),
                marker=dict(size=8),
                hovertemplate="%{y:.1f}% batch mengalami rugi<extra>Persentase Kejadian Rugi</extra>"
            ),
            secondary_y=True
        )
        fig_b.add_hline(
            y=17000, line_dash="dash", line_color="#16a34a",
            annotation_text="Harga Jual Awal (Rp17.000)", secondary_y=False
        )
        apply_clean_chart_layout(
            fig_b,
            has_legend=True,
            height=410,
            hovermode="x unified"
        )
        fig_b.update_yaxes(title_text="Modal per Pouch (Rp)", range=[0, 27500], secondary_y=False, automargin=True)
        fig_b.update_yaxes(title_text="Kejadian Rugi (%)", range=[-5, 115], secondary_y=True, automargin=True)
        st.plotly_chart(fig_b, use_container_width=True, config=PLOTLY_CONFIG)

        render_insight_box(
            "💡 Saran Praktis Produksi:",
            "Hindari produksi dalam jumlah kecil, seperti 5 pouch dalam sekali proses produksi karena biaya modal mencapai sekitar Rp22.292 per pouch sehingga berisiko menimbulkan kerugian. Sebaiknya gabungkan pesanan hingga minimal 20 pouch dalam sekali produksi agar biaya modal dapat ditekan menjadi di bawah Rp13.500 per pouch."
        )

    st.markdown("---")
    render_section_header(
        "2. Prediksi Keuntungan dan Kerugian Sebelum Produksi",
        "Masukkan jumlah pouch yang akan diproduksi dan harga jual untuk mengetahui perkiraan modal serta keuntungan bersih secara langsung."
    )

    s1, s2, s3, s4 = st.columns(4, vertical_alignment="bottom")
    sim_pouch = s1.number_input("Jumlah Produksi (Pouch):", min_value=5, max_value=100, value=20, step=5)
    sim_bahan = s2.number_input("Biaya Bahan per Pouch (Rp):", min_value=5000, max_value=25000, value=12200, step=200)
    sim_tetap = s3.number_input("Biaya Tetap Produksi (Rp):", min_value=0, max_value=100000, value=40000, step=5000)
    sim_jual = s4.number_input("Harga Jual per Pouch (Rp):", min_value=10000, max_value=35000, value=19000, step=500)

    est_total = (sim_pouch * sim_bahan) + sim_tetap
    est_hpp = est_total / sim_pouch
    est_laba = (sim_pouch * sim_jual) - est_total

    st.write("")
    r1, r2, r3 = st.columns(3)
    with r1:
        render_kpi_card("Total Biaya Belanja & Operasional", f"Rp{est_total:,.0f}", f"Produksi {sim_pouch} pouch", "blue")
    with r2:
        render_kpi_card(
            "Modal per 1 Pouch",
            f"Rp{est_hpp:,.0f}",
            f"Selisih Rp{sim_jual - est_hpp:,.0f} dari harga jual",
            "green" if est_hpp < sim_jual else "red"
        )
    with r3:
        render_kpi_card(
            "Perkiraan Keuntungan Bersih",
            f"Rp{est_laba:,.0f}",
            "UNTUNG" if est_laba >= 0 else "RUGI — Tambah jumlah produksi!",
            "green" if est_laba >= 0 else "red"
        )

# ------------------------------------------------------------------------------
# TAB 3: BELANJA & PENGGUNAAN BAHAN
# ------------------------------------------------------------------------------
with tab_audit:
    col_kiri, col_kanan = st.columns(2)

    with col_kiri:
        render_section_header(
            "1. Bahan Baku yang Sering Tidak Tercatat Harganya",
            "Persentase transaksi pembelian bahan baku yang belum memiliki nominal harga dalam catatan."
        )
        if df_beli_f.empty:
            st.info("Tidak ada data pembelian pada rentang waktu ini.")
        else:
            eda_miss = (
                df_beli_f.groupby("bahan", as_index=False)
                .agg(
                    total_beli=("bahan", "count"),
                    kosong=("total_nilai", lambda x: x.isnull().sum())
                )
                .assign(persen=lambda d: (d["kosong"] / d["total_beli"]) * 100)
                .sort_values(by=["persen", "kosong"], ascending=True)
            )
            fig_m = px.bar(
                eda_miss, x="persen", y="bahan", orientation="h",
                text=[f"{p:.1f}% ({k}/{t}x)" for p, k, t in zip(eda_miss["persen"], eda_miss["kosong"], eda_miss["total_beli"])],
                labels={"persen": "Persentase Harga Kosong (%)", "bahan": ""},
                color=eda_miss["persen"] >= 10,
                color_discrete_map={True: "#dc2626", False: "#2563eb"}
            )
            fig_m.update_traces(
                textposition="outside",
                showlegend=False,
                hovertemplate="<b>%{y}</b><br>Harga kosong: %{x:.1f}%<extra></extra>"
            )
            apply_clean_chart_layout(
                fig_m,
                has_legend=False,
                height=390,
                xaxis_range=[0, max(24, eda_miss["persen"].max() + 7)]
            )
            st.plotly_chart(fig_m, use_container_width=True, config=PLOTLY_CONFIG)

    with col_kanan:
        render_section_header(
            "2. Perbandingan Pemakaian Bahan Aktual dan Takaran Resep",
            "Rata-rata persentase selisih antara jumlah bahan yang digunakan di dapur dan jumlah bahan berdasarkan resep standar."
        )
        df_pakai_f = df_trx_f[df_trx_f["jenis_transaksi"] == "Pemakaian"].dropna(subset=["jumlah", "jumlah_resep"]).copy()
        if df_pakai_f.empty:
            st.info("Tidak ada data pemakaian bahan pada rentang waktu ini.")
        else:
            df_pakai_f["selisih_pct"] = (
                (df_pakai_f["jumlah"] - df_pakai_f["jumlah_resep"]).abs() / df_pakai_f["jumlah_resep"]
            ) * 100
            eda_dev = (
                df_pakai_f.groupby("bahan", as_index=False)
                .agg(rata_selisih=("selisih_pct", "mean"))
                .sort_values(by="rata_selisih", ascending=True)
            )
            fig_d = px.bar(
                eda_dev, x="rata_selisih", y="bahan", orientation="h",
                text=[f"{v:.1f}%" for v in eda_dev["rata_selisih"]],
                labels={"rata_selisih": "Rata-rata Selisih dari Resep (%)", "bahan": ""},
                color=eda_dev["rata_selisih"] > 15,
                color_discrete_map={True: "#dc2626", False: "#2563eb"}
            )
            fig_d.add_vline(x=15, line_dash="dash", line_color="#d97706", annotation_text="Batas Wajar (15%)")
            fig_d.update_traces(
                textposition="outside",
                showlegend=False,
                hovertemplate="<b>%{y}</b><br>Rata-rata selisih resep: %{x:.1f}%<extra></extra>"
            )
            apply_clean_chart_layout(
                fig_d,
                has_legend=False,
                height=390,
                xaxis_range=[0, max(38, eda_dev["rata_selisih"].max() + 7)]
            )
            st.plotly_chart(fig_d, use_container_width=True, config=PLOTLY_CONFIG)

    render_insight_box(
        "💡 Apa Arti Kedua Grafik Ini?",
        "Vanili, minyak goreng, dan telur merupakan bahan yang paling sering tidak tercatat harga belinya. Sementara itu, minyak goreng memiliki selisih pemakaian tertinggi, yaitu sekitar 28,8%. Hal ini karena penggunaan minyak tetap membutuhkan jumlah minimum meskipun produksi sedikit, sedangkan saat produksi lebih banyak, minyak dapat digunakan kembali."
    )

    st.markdown("---")
    render_section_header(
        "Daftar Catatan Belanja Bahan Baku",
        "Gunakan kotak centang di bawah untuk menyaring hanya transaksi belanja yang harganya belum diisi",
        small_desc=True
    )

    hanya_kosong = st.checkbox("Tampilkan hanya transaksi belanja yang harganya masih kosong", value=True)
    df_beli_tbl = df_beli_f.copy()
    if hanya_kosong:
        df_beli_tbl = df_beli_tbl[df_beli_tbl["status_kelengkapan"] == "Pembelian Tanpa Harga"]

    df_beli_tbl = df_beli_tbl[["tanggal", "bahan", "jumlah", "satuan", "total_nilai", "status_kelengkapan"]].sort_values(
        by="tanggal", ascending=False
    )
    if df_beli_tbl.empty:
        st.success("Semua transaksi belanja pada rentang waktu ini sudah memiliki catatan harga yang lengkap!")
    else:
        df_beli_tbl["tanggal"] = df_beli_tbl["tanggal"].dt.strftime("%Y-%m-%d")
        st.dataframe(df_beli_tbl, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 4: JADWAL PRODUKSI & LAPORAN
# ------------------------------------------------------------------------------
with tab_jadwal:
    render_section_header(
        "1. Hari Tersibuk dan Bulan dengan Produksi Tertinggi",
        "Mengetahui hari dan bulan dengan jumlah produksi tertinggi untuk membantu merencanakan pembelian stok bahan baku lebih awal agar kebutuhan produksi tetap terpenuhi."
    )

    if df_kal_f.empty:
        st.warning("Data jadwal produksi tidak tersedia.")
    else:
        c_h, c_b = st.columns([1, 1.35])
        urutan_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

        with c_h:
            render_chart_title("Total Produksi per Hari")
            eda_h = df_kal_f.groupby("hari", as_index=False).agg(
                total_pouch=("total_pouch", "sum"),
                total_batch=("jumlah_produksi", "sum")
            )
            eda_h["hari"] = pd.Categorical(eda_h["hari"], categories=urutan_hari, ordered=True)
            eda_h = eda_h.sort_values("hari")

            fig_h = px.bar(
                eda_h, x="hari", y="total_pouch",
                text=[f"{p:,}" for p in eda_h["total_pouch"]],
                labels={"hari": "Hari", "total_pouch": "Total Pouch Diproduksi"},
                color=eda_h["total_pouch"] >= eda_h["total_pouch"].quantile(0.7),
                color_discrete_map={True: "#dc2626", False: "#2563eb"}
            )
            fig_h.update_traces(
                textposition="outside",
                showlegend=False,
                hovertemplate="<b>Hari %{x}</b><br>Total produksi: %{y:,} pouch<extra></extra>"
            )
            apply_clean_chart_layout(
                fig_h,
                has_legend=False,
                height=360,
                yaxis_range=[0, eda_h["total_pouch"].max() * 1.22]
            )
            st.plotly_chart(fig_h, use_container_width=True, config=PLOTLY_CONFIG)

        with c_b:
            render_chart_title("Volume Produksi Bulanan (Pouch)")
            eda_b = df_kal_f.groupby("bulan", as_index=False).agg(total_pouch=("total_pouch", "sum")).sort_values("bulan")
            fig_bul = px.line(
                eda_b, x="bulan", y="total_pouch", markers=True,
                labels={"bulan": "Bulan", "total_pouch": "Total Pouch"}
            )
            fig_bul.update_traces(
                line=dict(color="#1d4ed8", width=2.5),
                hovertemplate="<b>Bulan %{x}</b><br>Volume produksi: %{y:,} pouch<extra></extra>"
            )
            apply_clean_chart_layout(
                fig_bul,
                has_legend=False,
                height=360,
                hovermode="x unified"
            )
            st.plotly_chart(fig_bul, use_container_width=True, config=PLOTLY_CONFIG)

        render_insight_box(
            "💡 Saran Persiapan Stok:",
            "Produksi paling tinggi terjadi pada hari Jumat, Sabtu, dan Senin, serta meningkat pada bulan Maret menjelang Lebaran dan Agustus. Sebaiknya pembelian bahan baku utama dilakukan lebih awal, terutama sebelum hari Jumat agar stok tetap tersedia dan pencatatan belanja lebih teratur."
        )

    st.markdown("---")
    render_section_header(
        "2. Data dan Unduhan Laporan",
        "Pilih tabel laporan di bawah ini untuk melihat rincian angka atau mengunduhnya dalam format CSV.",
        small_desc=True
    )
    pilihan_tbl = st.selectbox(
        "Pilih jenis laporan:",
        options=[
            "Rekap Produksi & Laba per Batch",
            "Catatan Belanja & Pemakaian Bahan",
            "Laporan Keuntungan Bulanan",
            "Kalender Produksi Harian"
        ]
    )
    tbl_map = {
        "Rekap Produksi & Laba per Batch": df_batch_f,
        "Catatan Belanja & Pemakaian Bahan": df_trx_f,
        "Laporan Keuntungan Bulanan": df_harga_f,
        "Kalender Produksi Harian": df_kal_f
    }
    df_tampil = tbl_map[pilihan_tbl]
    st.dataframe(df_tampil, use_container_width=True, hide_index=True)

    st.download_button(
        label="Unduh Laporan (.csv)",
        data=df_tampil.to_csv(index=False).encode("utf-8"),
        file_name=f"laporan_dapoercia_{pilihan_tbl.lower().replace(' ', '_')}.csv",
        mime="text/csv"
    )
