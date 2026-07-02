import pandas as pd
import sqlite3
import re
import glob

file_cabang = glob.glob('AP*.csv') + glob.glob('AP*.xlsx')

if not file_cabang:
    print("File data cabang (AP-...) belum terdeteksi.")
    print("Silakan pastikan file sudah di-upload ke menu folder sebelah kiri.")
    raise SystemExit(0)
else:
    print(f"Menemukan {len(file_cabang)} file cabang untuk diekstraksi: {file_cabang}")

all_data = []
for file in file_cabang:
    try:
        if file.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        print(f"Berhasil mengekstrak berkas: {file} ({len(df)} baris)")
        all_data.append(df)
    except Exception as e:
        print(f"Gagal membaca berkas {file}: {e}")

if all_data:
    df_raw = pd.concat(all_data, ignore_index=True)
else:
    df_raw = pd.DataFrame()

print("\n Memulai tahapan Transformasi Data...")

df_clean = df_raw.copy()

def clean_currency(x):
    if pd.isna(x):
        return 0.0
    if isinstance(x, (int, float)):
        return float(x)

    val_str = str(x).replace('Rp.', '').replace(' ', '')
    if ',' in val_str and '.' not in val_str:
        if len(val_str.split(',')[-1]) <= 2:
            val_str = val_str.replace('.', '')
        else:
            val_str = val_str.replace(',', '')

    val_str = val_str.replace(',', '')
    try:
        return float(val_str)
    except Exception:
        return 0.0

df_clean['harga_satuan'] = df_clean['harga_satuan'].apply(clean_currency)
df_clean['jumlah'] = pd.to_numeric(df_clean['jumlah'], errors='coerce').fillna(0).astype(int)

df_clean['total_bayar'] = df_clean['jumlah'] * df_clean['harga_satuan']
df_clean['tanggal'] = pd.to_datetime(df_clean['tanggal'], errors='coerce').dt.strftime('%Y-%m-%d')

if 'id_transaksi' in df_clean.columns:
    df_clean = df_clean.dropna(subset=['id_transaksi'])

print(f" Transformasi Selesai. Total data bersih terintegrasi: {len(df_clean)} baris.")

db_name = 'apotek_dw.db'
print(f"\n Memulai tahapan Load ke database '{db_name}'...")

conn = sqlite3.connect(db_name)

try:
    df_clean.to_sql('staging_penjualan', conn, if_exists='replace', index=False)
    print("[ SUKSES TOTAL ] Data berhasil dimuat ke dalam tabel 'staging_penjualan'!")
except Exception as e:
    print(f" Gagal memuat data ke database: {e}")
finally:
    conn.close()
    print("Proses ETL Soal Nomor 2 Selesai Sempurna.")