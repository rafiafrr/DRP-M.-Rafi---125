import streamlit as st
import pandas as pd
import plotly.express as px
import glob
import os

# ---------------------------------------------------------
# KONFIGURASI HALAMAN
# ---------------------------------------------------------
st.set_page_config(
    page_title="Dashboard Analisis Serial Thriller",
    page_icon="🎬",
    layout="wide"
)

# ---------------------------------------------------------
# LOAD DATASET BERSIH
# ---------------------------------------------------------
@st.cache_data
def load_data():
    # Otomatis mencari file CSV bersih di folder saat ini
    # Jika punya nama file spesifik, ubah baris di bawah ini:
    # file_path = "AllThrillerSeriesList_Bersih_Final.csv"
    kandidat_file = sorted(glob.glob("*Bersih*.csv"))
    
    if kandidat_file:
        file_path = kandidat_file[-1]  # Mengambil file bersih terbaru
    elif os.path.exists("AllThrillersSeriesList.csv"):
        file_path = "AllThrillersSeriesList.csv"
    else:
        st.error("File CSV bersih tidak ditemukan! Pastikan file berada di folder yang sama dengan app.py.")
        st.stop()

    df = pd.read_csv(file_path)

    # Normalisasi nama kolom agar seragam (huruf kecil & underscore)
    df.columns = [col.strip().lower().replace(" ", "_").replace("/", "_") for col in df.columns]

    # Pastikan kolom string bersih dari spasi berlebih
    for col in ["name", "genre", "actor_actress", "tv_certificate"]:
        if col in df.columns:
            df[col] = df[col].fillna("Tidak Diketahui").astype(str).str.strip()

    # Ekstrak angka durasi jika kolom duration_per_episode tersedia
    if "duration_per_episode" in df.columns:
        df["durasi_menit"] = (
            df["duration_per_episode"]
            .astype(str)
            .str.extract(r"(\d+)")
            .astype(float)
        )
    else:
        df["durasi_menit"] = pd.NA

    return df, file_path

df, nama_file = load_data()

# ---------------------------------------------------------
# SIDEBAR FILTER INTERAKTIF
# ---------------------------------------------------------
st.sidebar.header("Filter Interaktif")
st.sidebar.caption(f"Sumber data: `{nama_file}`")

# Pencarian Judul Serial
search_query = st.sidebar.text_input("Cari Judul Serial:", "")

# Filter TV Certificate
if "tv_certificate" in df.columns:
    semua_cert = sorted(df["tv_certificate"].unique().tolist())
    pilih_cert = st.sidebar.multiselect(
        "Pilih Sertifikasi Usia (TV Certificate):",
        options=semua_cert,
        default=semua_cert
    )
else:
    pilih_cert = []

# Filter Genre (memecah genre yang digabung dengan koma jika ada)
if "genre" in df.columns:
    semua_genre = sorted(
        set(
            g.strip()
            for row in df["genre"].dropna()
            for g in str(row).split(",")
            if g.strip()
        )
    )
    pilih_genre = st.sidebar.multiselect(
        "Pilih Sub-Genre:",
        options=semua_genre,
        default=[]
    )
else:
    pilih_genre = []

# Terapkan Filter ke DataFrame
df_filtered = df.copy()

if search_query and "name" in df_filtered.columns:
    df_filtered = df_filtered[
        df_filtered["name"].str.contains(search_query, case=False, na=False)
    ]

if pilih_cert and "tv_certificate" in df_filtered.columns:
    df_filtered = df_filtered[df_filtered["tv_certificate"].isin(pilih_cert)]

if pilih_genre and "genre" in df_filtered.columns:
    pattern = "|".join([g for g in pilih_genre])
    df_filtered = df_filtered[
        df_filtered["genre"].str.contains(pattern, case=False, na=False)
    ]

# ---------------------------------------------------------
# HEADER & KPI (KEY PERFORMANCE INDICATOR)
# ---------------------------------------------------------
st.title("🎬 Dashboard Analisis Katalog Serial Thriller")
st.markdown(
    "Dashboard interaktif untuk mengeksplorasi distribusi sertifikasi usia, "
    "kombinasi sub-genre populer, dan aktor/aktris paling produktif pada dataset serial *thriller*."
)

col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)

with col_kpi1:
    total_serial = len(df_filtered)
    st.metric("Total Serial", f"{total_serial:,}")

with col_kpi2:
    if "tv_certificate" in df_filtered.columns and total_serial > 0:
        cert_terbanyak = df_filtered["tv_certificate"].mode()[0]
    else:
        cert_terbanyak = "-"
    st.metric("Sertifikasi Terbanyak", cert_terbanyak)

with col_kpi3:
    if "genre" in df_filtered.columns and total_serial > 0:
        jumlah_kombinasi_genre = df_filtered["genre"].nunique()
    else:
        jumlah_kombinasi_genre = 0
    st.metric("Variasi Kombinasi Genre", f"{jumlah_kombinasi_genre:,}")

with col_kpi4:
    rata_durasi = df_filtered["durasi_menit"].mean()
    if pd.notna(rata_durasi):
        st.metric("Rata-rata Durasi/Eps", f"{rata_durasi:.1f} menit")
    else:
        st.metric("Rata-rata Durasi/Eps", "N/A")

st.divider()

# Cek jika hasil filter kosong
if df_filtered.empty:
    st.warning("Tidak ada data yang cocok dengan filter yang dipilih. Silakan ubah filter di sidebar.")
    st.stop()

# ---------------------------------------------------------
# VISUALISASI BERBASIS PERTANYAAN (PIVOT TABLE)
# ---------------------------------------------------------

# --- KASUS 1: Distribusi Sertifikasi Usia ---
st.subheader("1. Sertifikasi usia mana yang paling mendominasi serial thriller?")
if "tv_certificate" in df_filtered.columns:
    pivot_cert = pd.pivot_table(
        df_filtered,
        index="tv_certificate",
        values="name" if "name" in df_filtered.columns else df_filtered.columns[0],
        aggfunc="count"
    ).reset_index()
    pivot_cert.columns = ["TV Certificate", "Jumlah Serial"]
    pivot_cert = pivot_cert.sort_values(by="Jumlah Serial", ascending=False)

    col_g1, col_t1 = st.columns([2, 1])
    with col_g1:
        fig_cert = px.bar(
            pivot_cert.head(10),
            x="TV Certificate",
            y="Jumlah Serial",
            text_auto=True,
            color="Jumlah Serial",
            color_continuous_scale="Reds",
            title="Distribusi Jumlah Serial Berdasarkan TV Certificate (Top 10)"
        )
        st.plotly_chart(fig_cert, use_container_width=True)
    with col_t1:
        st.markdown("**Tabel Pivot Sertifikasi:**")
        st.dataframe(pivot_cert, use_container_width=True, hide_index=True)

st.divider()

# --- KASUS 2: Kombinasi Genre Populer ---
st.subheader("2. Sub-genre apa yang paling sering dipadukan dengan thriller?")
if "genre" in df_filtered.columns:
    # Memecah sub-genre yang dipisahkan koma menjadi baris terpisah
    df_genre_exp = df_filtered.assign(
        sub_genre=df_filtered["genre"].str.split(",")
    ).explode("sub_genre")
    df_genre_exp["sub_genre"] = df_genre_exp["sub_genre"].str.strip()
    df_genre_exp = df_genre_exp[df_genre_exp["sub_genre"] != ""]

    pivot_genre = pd.pivot_table(
        df_genre_exp,
        index="sub_genre",
        values="name" if "name" in df_genre_exp.columns else df_genre_exp.columns[0],
        aggfunc="count"
    ).reset_index()
    pivot_genre.columns = ["Sub-Genre", "Jumlah Kemunculan"]
    pivot_genre = pivot_genre.sort_values(by="Jumlah Kemunculan", ascending=False).head(10)

    col_g2, col_t2 = st.columns([2, 1])
    with col_g2:
        fig_genre = px.bar(
            pivot_genre.sort_values(by="Jumlah Kemunculan", ascending=True),
            x="Jumlah Kemunculan",
            y="Sub-Genre",
            orientation="h",
            text_auto=True,
            color="Jumlah Kemunculan",
            color_continuous_scale="Blues",
            title="Top 10 Sub-Genre yang Paling Banyak Muncul"
        )
        st.plotly_chart(fig_genre, use_container_width=True)
    with col_t2:
        st.markdown("**Tabel Pivot Sub-Genre:**")
        st.dataframe(pivot_genre, use_container_width=True, hide_index=True)

st.divider()

# --- KASUS 3: Aktor / Aktris Paling Produktif ---
st.subheader("3. Siapa aktor atau aktris yang paling sering membintangi serial thriller?")

# Deteksi otomatis nama kolom aktor
col_aktor = None
if "actor_actress" in df_filtered.columns:
    col_aktor = "actor_actress"
elif "actor/actress" in df_filtered.columns:
    col_aktor = "actor/actress"

if col_aktor is not None:
    df_actor_exp = df_filtered.assign(
        pemeran=df_filtered[col_aktor].fillna("").astype(str).str.split(",")
    ).explode("pemeran")
    df_actor_exp["pemeran"] = df_actor_exp["pemeran"].str.strip()
    df_actor_exp = df_actor_exp[
        (df_actor_exp["pemeran"] != "") &
        (df_actor_exp["pemeran"].str.lower() != "tidak diketahui") &
        (df_actor_exp["pemeran"].str.lower() != "nan")
    ]

    if not df_actor_exp.empty:
        pivot_actor = pd.pivot_table(
            df_actor_exp,
            index="pemeran",
            values="name" if "name" in df_actor_exp.columns else df_actor_exp.columns[0],
            aggfunc="count"
        ).reset_index()
        pivot_actor.columns = ["Aktor/Aktris", "Jumlah Serial"]
        pivot_actor = pivot_actor.sort_values(by="Jumlah Serial", ascending=False).head(10)

        col_g3, col_t3 = st.columns([2, 1])
        with col_g3:
            fig_actor = px.bar(
                pivot_actor.sort_values(by="Jumlah Serial", ascending=True),
                x="Jumlah Serial",
                y="Aktor/Aktris",
                orientation="h",
                text_auto=True,
                color="Jumlah Serial",
                color_continuous_scale="Viridis",
                title="Top 10 Aktor/Aktris Paling Sering Muncul"
            )
            st.plotly_chart(fig_actor, use_container_width=True)
        with col_t3:
            st.markdown("**Tabel Pivot Aktor/Aktris:**")
            st.dataframe(pivot_actor, use_container_width=True, hide_index=True)
    else:
        st.info("Data aktor/aktris kosong setelah difilter.")
else:
    st.warning(f"Kolom aktor tidak ditemukan. Daftar kolom di dataset: {list(df_filtered.columns)}")

# ---------------------------------------------------------
# TABEL DATASET BERSIH (PREVIEW DATA)
# ---------------------------------------------------------
with st.expander("Lihat Dataset Bersih (Hasil Filter)"):
    st.dataframe(df_filtered, use_container_width=True, hide_index=True)
    st.caption(f"Menampilkan {len(df_filtered)} baris dari total {len(df)} data bersih.")