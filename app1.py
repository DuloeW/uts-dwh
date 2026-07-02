import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import sqlite3

sns.set_theme(style="whitegrid", context="talk")

with sqlite3.connect('apotek_dw.db') as conn:
	df = pd.read_sql_query("SELECT * FROM staging_penjualan", conn)

if df.empty:
	raise ValueError("Tabel staging_penjualan kosong. Jalankan proses ETL terlebih dahulu.")

df = df.copy()
df['tanggal'] = pd.to_datetime(df['tanggal'], errors='coerce')
df = df.dropna(subset=['tanggal', 'nama_cabang', 'nama_obat', 'jumlah', 'total_bayar'])


def apply_bar_colors(ax, colors):
	for patch, color in zip(ax.patches, colors):
		patch.set_facecolor(color)

# 1. Bar Chart Penjualan per Cabang
penjualan_cabang = (
	df.groupby('nama_cabang', as_index=False)['total_bayar']
	.sum()
	.sort_values('total_bayar', ascending=False)
)
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=penjualan_cabang, x='nama_cabang', y='total_bayar', ax=ax, color='#4c72b0')
apply_bar_colors(ax, sns.color_palette('Blues_r', len(penjualan_cabang)))
ax.set_facecolor('#f4f8ff')
for patch in ax.patches:
	patch.set_edgecolor('#234b78')
	patch.set_linewidth(1.0)
ax.set_title('Total Omzet Penjualan per Cabang Apotek', fontweight='bold')
ax.set_xlabel('Cabang')
ax.set_ylabel('Total Penjualan (Rp)')
ax.tick_params(axis='x', rotation=45)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('bar_penjualan_per_cabang.png', dpi=300, bbox_inches='tight')
plt.close(fig)

# 2. Bar Chart 10 Obat Terlaris
top_obat = (
	df.groupby('nama_obat', as_index=False)['jumlah']
	.sum()
	.sort_values('jumlah', ascending=False)
	.head(10)
)
fig, ax = plt.subplots(figsize=(10, 7))
sns.barplot(data=top_obat, y='nama_obat', x='jumlah', ax=ax, color='#7a5195')
apply_bar_colors(ax, sns.color_palette('viridis', len(top_obat)))
ax.set_facecolor('#fff8f2')
for patch in ax.patches:
	patch.set_edgecolor('#5a3d75')
	patch.set_linewidth(1.0)
ax.set_title('Top 10 Obat Terlaris Berdasarkan Kuantitas Terjual', fontweight='bold')
ax.set_xlabel('Total Unit Terjual')
ax.set_ylabel('Obat')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig('bar_top10_obat_terlaris.png', dpi=300, bbox_inches='tight')
plt.close(fig)

# 3. Line Chart Tren Penjualan Bulanan
tren_bulanan = (
	df.assign(bulan=df['tanggal'].dt.to_period('M').dt.to_timestamp())
	.groupby('bulan', as_index=False)['total_bayar']
	.sum()
	.sort_values('bulan')
)
fig, ax = plt.subplots(figsize=(10, 6))
sns.lineplot(data=tren_bulanan, x='bulan', y='total_bayar', marker='o', ax=ax, color='#d62728', linewidth=3)
ax.fill_between(tren_bulanan['bulan'], tren_bulanan['total_bayar'], color='#d62728', alpha=0.12)
ax.set_facecolor('#fff5f5')
ax.set_title('Tren Perkembangan Penjualan Bulanan Apotek Sehat Farma', fontweight='bold')
ax.set_xlabel('Bulan')
ax.set_ylabel('Total Pendapatan (Rupiah)')
ax.tick_params(axis='x', rotation=45)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('line_tren_penjualan_bulanan.png', dpi=300, bbox_inches='tight')
plt.close(fig)