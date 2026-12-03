"""
Tugas PTI 12 - Aplikasi No. 40
Kalkulator Upah Lembur Karyawan Berdasarkan Jam Kerja

Dasar perhitungan: Kepmenakertrans No. KEP-102/MEN/VI/2004 dan PP No. 35 Tahun 2021
- Upah per jam = 1/173 x upah sebulan (gaji pokok + tunjangan tetap)
- Hari kerja biasa      : jam ke-1 = 1,5x ; jam ke-2 dst = 2x
- Hari libur (5 hr/mgg) : jam 1-8 = 2x ; jam ke-9 = 3x ; jam ke-10 dst = 4x
- Hari libur (6 hr/mgg) : jam 1-7 = 2x ; jam ke-8 = 3x ; jam ke-9 dst = 4x
- Libur hari kerja pendek (6 hr/mgg): jam 1-5 = 2x ; jam ke-6 = 3x ; jam ke-7 dst = 4x
"""

import streamlit as st
import pandas as pd

# ---------------------------------------------------------------
# Konfigurasi halaman
# ---------------------------------------------------------------
st.set_page_config(page_title="Kalkulator Upah Lembur", page_icon="🕒", layout="centered")

PEMBAGI_UPAH_JAM = 173

# Tiap aturan: daftar (batas jam kumulatif, pengali). None = tanpa batas.
ATURAN = {
    "Hari kerja biasa": [(1, 1.5), (None, 2.0)],
    "Hari libur / istirahat mingguan - 5 hari kerja per minggu": [(8, 2.0), (9, 3.0), (None, 4.0)],
    "Hari libur / istirahat mingguan - 6 hari kerja per minggu": [(7, 2.0), (8, 3.0), (None, 4.0)],
    "Hari libur pada hari kerja terpendek - 6 hari kerja per minggu": [(5, 2.0), (6, 3.0), (None, 4.0)],
}


# ---------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------
def rupiah(angka: float) -> str:
    """Format angka menjadi format Rupiah Indonesia, contoh: Rp 1.250.000"""
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def hitung_upah_per_jam(upah_sebulan: float) -> float:
    return upah_sebulan / PEMBAGI_UPAH_JAM


def hitung_lembur(jenis_hari: str, jam_lembur: float, upah_per_jam: float):
    """Mengembalikan (rincian, total). Rincian berupa list dict per tahap tarif."""
    sisa = jam_lembur
    batas_sebelumnya = 0
    rincian = []

    for batas, pengali in ATURAN[jenis_hari]:
        if sisa <= 0:
            break
        if batas is None:
            jam_tahap = sisa
        else:
            jam_tahap = min(sisa, batas - batas_sebelumnya)
            batas_sebelumnya = batas

        nominal = jam_tahap * pengali * upah_per_jam
        rincian.append(
            {
                "Tahap": f"{pengali:g}x upah per jam",
                "Jam": round(jam_tahap, 2),
                "Pengali": pengali,
                "Upah": nominal,
            }
        )
        sisa -= jam_tahap

    total = sum(r["Upah"] for r in rincian)
    return rincian, total


# ---------------------------------------------------------------
# Session state
# ---------------------------------------------------------------
if "riwayat" not in st.session_state:
    st.session_state.riwayat = []

# ---------------------------------------------------------------
# Tampilan utama
# ---------------------------------------------------------------
st.title("🕒 Kalkulator Upah Lembur Karyawan")
st.caption("Tugas PTI 12 - Aplikasi No. 40 | Berdasarkan Kepmenakertrans 102/2004 & PP 35/2021")

with st.expander("ℹ️ Cara perhitungan"):
    st.markdown(
        """
        **Upah per jam** = 1/173 x upah sebulan (gaji pokok + tunjangan tetap).

        | Jenis hari | Jam ke-1 | Jam berikutnya |
        |---|---|---|
        | Hari kerja biasa | 1,5x | 2x |
        | Libur (5 hari kerja/minggu) | 2x (jam 1-8) | 3x (jam 9), 4x (jam 10 dst) |
        | Libur (6 hari kerja/minggu) | 2x (jam 1-7) | 3x (jam 8), 4x (jam 9 dst) |
        | Libur hari kerja terpendek (6 hari) | 2x (jam 1-5) | 3x (jam 6), 4x (jam 7 dst) |
        """
    )

st.subheader("1. Data Gaji")
col1, col2 = st.columns(2)
with col1:
    gaji_pokok = st.number_input("Gaji pokok per bulan (Rp)", min_value=0, value=5_000_000, step=100_000)
with col2:
    tunjangan_tetap = st.number_input("Tunjangan tetap per bulan (Rp)", min_value=0, value=500_000, step=50_000)

upah_sebulan = gaji_pokok + tunjangan_tetap
upah_per_jam = hitung_upah_per_jam(upah_sebulan)

m1, m2 = st.columns(2)
m1.metric("Upah sebulan", rupiah(upah_sebulan))
m2.metric("Upah per jam (1/173)", rupiah(upah_per_jam))

st.subheader("2. Data Lembur")
tanggal = st.date_input("Tanggal lembur")
jenis_hari = st.selectbox("Jenis hari lembur", list(ATURAN.keys()))
jam_lembur = st.number_input("Jumlah jam lembur", min_value=0.0, max_value=24.0, value=3.0, step=0.5)

if jenis_hari == "Hari kerja biasa" and jam_lembur > 4:
    st.warning("Batas lembur pada hari kerja biasa maksimal 4 jam per hari (PP 35/2021).")

# ---------------------------------------------------------------
# Hitung
# ---------------------------------------------------------------
if st.button("Hitung Upah Lembur", type="primary"):
    if upah_sebulan <= 0:
        st.error("Isi gaji pokok terlebih dahulu.")
    elif jam_lembur <= 0:
        st.error("Jumlah jam lembur harus lebih dari 0.")
    else:
        rincian, total = hitung_lembur(jenis_hari, jam_lembur, upah_per_jam)

        st.success(f"Upah lembur: **{rupiah(total)}**")

        df = pd.DataFrame(rincian)
        df_tampil = df.copy()
        df_tampil["Upah"] = df_tampil["Upah"].apply(rupiah)
        st.table(df_tampil)

        st.session_state.riwayat.append(
            {
                "Tanggal": tanggal.strftime("%d-%m-%Y"),
                "Jenis hari": jenis_hari,
                "Jam": jam_lembur,
                "Upah lembur": total,
            }
        )

# ---------------------------------------------------------------
# Riwayat & total bulanan (session state)
# ---------------------------------------------------------------
st.subheader("3. Rekap Lembur Bulan Ini")
if st.session_state.riwayat:
    dfr = pd.DataFrame(st.session_state.riwayat)
    tampil = dfr.copy()
    tampil["Upah lembur"] = tampil["Upah lembur"].apply(rupiah)
    st.dataframe(tampil, use_container_width=True)

    c1, c2 = st.columns(2)
    c1.metric("Total jam lembur", f"{dfr['Jam'].sum():g} jam")
    c2.metric("Total upah lembur", rupiah(dfr["Upah lembur"].sum()))

    if dfr["Jam"].sum() > 18 * 4:
        st.info("Perhatian: batas lembur umumnya 18 jam per minggu (hari kerja biasa).")

    b1, b2 = st.columns(2)
    if b1.button("Hapus entri terakhir"):
        st.session_state.riwayat.pop()
        st.rerun()
    if b2.button("Kosongkan semua"):
        st.session_state.riwayat = []
        st.rerun()

    # Unduh rekap sebagai CSV
    st.download_button(
        "⬇️ Unduh rekap (CSV)",
        data=dfr.to_csv(index=False).encode("utf-8"),
        file_name="rekap_lembur.csv",
        mime="text/csv",
    )
else:
    st.write("Belum ada data. Hitung lembur untuk menambahkan ke rekap.")

st.divider()
st.caption("Hasil bersifat estimasi. Ketentuan perusahaan atau perjanjian kerja bersama dapat berbeda.")
