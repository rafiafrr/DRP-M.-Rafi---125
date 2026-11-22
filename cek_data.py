import pandas as pd
df = pd.read_csv("AllThrillerSeriesList.csv", sep=",")
#print (df.shape)
#print (df.head())

#cek kesehatan data
df.info()
#print(df.isna().sum())

#cek duplikasi data
#print("Jumlah data duplikat:", df.duplicated().sum())

#penulisan
#print (df["Name"].value_counts())

#cek kolom dengan tipe float atau int
#print (df[["Ratings"]].describe())


#Hapus kolom index bawaan 'Unnamed: 0'
if 'Unnamed: 0' in df.columns:
    df = df.drop(columns=['Unnamed: 0'])

#Standarisasi penulisan nama kolom ke format snake_case
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace('/', '_', regex=False)
    .str.replace(' ', '_', regex=False)
)

#Cek ulang & hapus duplikat asli setelah 'Unnamed: 0' dibuang
print("Jumlah duplikat sebenarnya:", df.duplicated().sum())
df = df.drop_duplicates().reset_index(drop=True)

#Bersihkan spasi berlebih di awal/akhir teks
kolom_teks = ['name', 'genre', 'actor_actress', 'tv_certificate']
for col in kolom_teks:
    df[col] = df[col].str.strip()

#Ubah 'votes' menjadi numerik (hapus koma/karakter non-angka -> Int64)
df['votes'] = (
    df['votes']
    .astype(str)
    .str.replace(r'[^\d]', '', regex=True)
    .replace('', pd.NA)
    .astype('Int64')
)

#Ubah 'duration_per_episode' menjadi numerik (ekstrak angka menit -> Int64)
df['duration_per_episode'] = (
    df['duration_per_episode']
    .astype(str)
    .str.extract(r'(\d+)')[0]
    .astype('Int64')
)

#Ekstrak tahun rilis awal dari 'year' menjadi numerik (4 digit tahun)
# Kolom 'year' asli tetap dipertahankan jika masih butuh format rentang (misal "2018-2022")
df['year_start'] = (
    df['year']
    .astype(str)
    .str.extract(r'(\d{4})')[0]
    .astype('Int64')
)

#Tangani missing values
# Isi 'tv_certificate' yang kosong dengan kategori 'Not Rated'
df['tv_certificate'] = df['tv_certificate'].fillna('Not Rated')

# Isi durasi kosong dengan nilai median:
df['duration_per_episode'] = df['duration_per_episode'].fillna(
int(df['duration_per_episode'].median())
)

#Verifikasi hasil perbaikan
print("\n--- INFO DATA SETELAH PERBAIKAN ---")
df.info()
print("\n--- JUMLAH DATA KOSONG ---")
print(df.isnull().sum())