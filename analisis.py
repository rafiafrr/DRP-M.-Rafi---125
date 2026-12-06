import pandas as pd

from pathlib import Path

file_input = Path("AllThrillerSeriesList_Bersih_Spasi.csv")
folder_output = Path("hasil_analisis")
folder_output.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(file_input, sep=",")

# Pengaman 1: Hapus kolom indeks sisa jika masih terbawa
if "Unnamed: 0" in df.columns:
    df = df.drop(columns=["Unnamed: 0"])

# Pengaman 2: Pastikan seluruh nama kolom sudah seragam (snake_case)
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
    .str.replace("/", "_", regex=False)
)

# Pengaman 3: Pastikan spasi berlebih pada kolom teks bersih & hapus duplikat
kolom_teks = ["name", "genre", "actor_actress", "tv_certificate"]
for col in kolom_teks:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

df = df.drop_duplicates()

# Pengaman 4: Pastikan kolom angka bersih dari teks/koma dan bertipe numerik
if "votes" in df.columns:
    df["votes"] = pd.to_numeric(df["votes"].astype(str).str.replace(",", "", regex=False), errors="coerce")

if "duration_per_episode" in df.columns:
    df["duration_per_episode"] = pd.to_numeric(
        df["duration_per_episode"].astype(str).str.extract(r"(\d+)")[0], errors="coerce"
    )

if "ratings" in df.columns:
    df["ratings"] = pd.to_numeric(df["ratings"], errors="coerce")

print("Ukuran data siap analisis:", df.shape)
print("Tipe data kolom:\n", df.dtypes)
print("-" * 50)

#pembuatan kolom turunan (periode dan kategori utama)
#ekstrak 4 digit tahun awal dari kolom 'year' (antisipasi format rentang seperti '2018-2020')
df["tahun"] = pd.to_numeric(
    df["year"].astype(str).str.extract(r"(\d{4})")[0],
    errors="coerce"
).astype("Int64")

#kolom turunan dekade (misal: 2010 -> '2010-an')
df["dekade"] = ((df["tahun"] // 10) * 10).astype("Int64").astype(str) + "-an"
df.loc[df["tahun"].isna(), "dekade"] = "Tidak Diketahui"

#ambil genre pertama sebagai genre_utama agar pengelompokan lebih ringkas di grafik
df["genre_utama"] = df["genre"].astype(str).str.split(",").str[0].str.strip()

#perhitungan 5 KPI utama
total_serial = df["name"].nunique()
total_votes = df["votes"].sum()
rata2_rating = df["ratings"].mean()
rata2_votes_per_serial = total_votes / total_serial if total_serial > 0 else 0
rata2_durasi = df["duration_per_episode"].mean()

print(f"Total Serial           : {total_serial:,}")
print(f"Total Votes            : {total_votes:,.0f}")
print(f"Rata-rata Rating       : {rata2_rating:.2f}")
print(f"Rata-rata Votes/Serial : {rata2_votes_per_serial:,.0f}")
print(f"Rata-rata Durasi (mnt) : {rata2_durasi:.1f}")
print("-" * 50)

df_kpi = pd.DataFrame({
    "indikator_kpi": [
        "Total Serial Thriller",
        "Total Votes Penonton",
        "Rata-rata Rating",
        "Rata-rata Votes per Serial",
        "Rata-rata Durasi per Episode (Menit)"
    ],
    "nilai": [
        total_serial,
        round(total_votes, 0),
        round(rata2_rating, 2),
        round(rata2_votes_per_serial, 2),
        round(rata2_durasi, 2)
    ]
})
df_kpi.to_csv(folder_output / "01_kpi_utama.csv", index=False)

#pengelompokkan (grouping & pivot table)
# A. Ringkasan per TV Certificate (diurutkan dari total votes terbesar)
ringkasan_sertifikat = (
    df.groupby("tv_certificate", as_index=False)
    .agg(
        jumlah_serial=("name", "nunique"),
        total_votes=("votes", "sum"),
        rata2_votes=("votes", "mean"),
        rata2_rating=("ratings", "mean"),
        rata2_durasi=("duration_per_episode", "mean")
    )
    .sort_values("total_votes", ascending=False)
)
ringkasan_sertifikat.to_csv(folder_output / "02_ringkasan_per_sertifikat.csv", index=False)

# B. Ringkasan per Genre Utama (diurutkan dari jumlah serial & total votes terbesar)
ringkasan_genre = (
    df.groupby("genre_utama", as_index=False)
    .agg(
        jumlah_serial=("name", "nunique"),
        total_votes=("votes", "sum"),
        rata2_votes=("votes", "mean"),
        rata2_rating=("ratings", "mean")
    )
    .sort_values("total_votes", ascending=False)
)
ringkasan_genre.to_csv(folder_output / "03_ringkasan_per_genre_utama.csv", index=False)

# C. Tabel Silang (Pivot Table): TV Certificate vs Dekade (untuk peta panas / heatmap)
tabel_silang = df.pivot_table(
    index="tv_certificate",
    columns="dekade",
    values="name",
    aggfunc="count",
    fill_value=0
)
tabel_silang.to_csv(folder_output / "04_tabel_silang_sertifikat_dekade.csv")

#analisis tren, pertumbuhan, dan peringkat
# A. Tren rilis & votes per tahun + pertumbuhan antar-tahun (pct_change)
tren_tahunan = (
    df.dropna(subset=["tahun"])
    .groupby("tahun", as_index=False)
    .agg(
        jumlah_serial=("name", "nunique"),
        total_votes=("votes", "sum"),
        rata2_rating=("ratings", "mean")
    )
    .sort_values("tahun", ascending=True)
)
tren_tahunan["pertumbuhan_serial_pct"] = tren_tahunan["jumlah_serial"].pct_change() * 100
tren_tahunan["pertumbuhan_votes_pct"] = tren_tahunan["total_votes"].pct_change() * 100
tren_tahunan.to_csv(folder_output / "05_tren_pertumbuhan_tahunan.csv", index=False)

# Identifikasi periode (tahun) tertinggi
tahun_terbanyak = tren_tahunan.loc[tren_tahunan["jumlah_serial"].idxmax()]
tahun_votes_tertinggi = tren_tahunan.loc[tren_tahunan["total_votes"].idxmax()]
print(f"Tahun rilis terbanyak   : {int(tahun_terbanyak['tahun'])} ({int(tahun_terbanyak['jumlah_serial'])} serial)")
print(f"Tahun votes tertinggi   : {int(tahun_votes_tertinggi['tahun'])} ({tahun_votes_tertinggi['total_votes']:,.0f} votes)")

# B. Peringkat Top 10 Serial berdasarkan Votes & Rating tertinggi
top10_votes = (
    df[["name", "tahun", "tv_certificate", "genre_utama", "ratings", "votes"]]
    .nlargest(10, "votes")
)
top10_votes.to_csv(folder_output / "06_top10_serial_votes.csv", index=False)

top10_rating = (
    df[["name", "tahun", "tv_certificate", "genre_utama", "ratings", "votes"]]
    .nlargest(10, "ratings")
)
top10_rating.to_csv(folder_output / "07_top10_serial_rating.csv", index=False)

# C. Porsi tiap kategori TV Certificate (proporsi 0-1 & persen untuk grafik donat)
porsi_sertifikat = (
    df["tv_certificate"]
    .value_counts(normalize=True)
    .reset_index()
)
porsi_sertifikat.columns = ["tv_certificate", "proporsi"]
porsi_sertifikat["persentase"] = (porsi_sertifikat["proporsi"] * 100).round(2)
porsi_sertifikat.to_csv(folder_output / "08_porsi_sertifikat.csv", index=False)

print("-" * 50)
print(f"Selesai! Semua 8 tabel CSV berhasil disimpan ke folder '{folder_output}/'.")