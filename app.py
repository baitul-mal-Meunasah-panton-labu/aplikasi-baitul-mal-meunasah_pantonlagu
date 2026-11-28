import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Baitul Mal Meunasah Panton Labu", layout="wide")

st.title("🕌 Sistem Informasi Baitul Mal")
st.subheader("Meunasah Panton Labu")

# Inisialisasi penyimpanan data sementara
if "transaksi" not in st.session_state:
    st.session_state["transaksi"] = []

# Form input transaksi
with st.form("form_transaksi"):
    col1, col2 = st.columns(2)
    with col1:
        tanggal = st.date_input("Tanggal", datetime.today())
        jenis = st.selectbox("Jenis Dana", ["Zakat Mal", "Zakat Fitrah", "Infaq / Sedekah", "Wakaf"])
    with col2:
        kategori = st.radio("Tipe Transaksi", ["Pemasukan", "Penyaluran (Mustahik)"])
        jumlah = st.number_input("Nominal (Rp)", min_value=0, step=10000)
    
    keterangan = st.text_input("Nama Muzakki / Mustahik & Keterangan")
    simpan = st.form_submit_button("Simpan Data")

    if simpan and jumlah > 0:
        st.session_state["transaksi"].append({
            "Tanggal": tanggal,
            "Jenis": jenis,
            "Tipe": kategori,
            "Nominal": jumlah,
            "Keterangan": keterangan
        })
        st.success("Data berhasil dicatat!")

# Menampilkan rekapitulasi
st.divider()
st.subheader("Laporan Kas & Penyaluran")

if st.session_state["transaksi"]:
    df = pd.DataFrame(st.session_state["transaksi"])
    st.dataframe(df, use_container_width=True)
    
    total_masuk = df[df["Tipe"] == "Pemasukan"]["Nominal"].sum()
    total_keluar = df[df["Tipe"] == "Penyaluran (Mustahik)"]["Nominal"].sum()
    saldo = total_masuk - total_keluar
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pemasukan", f"Rp {total_masuk:,.0f}")
    c2.metric("Total Penyaluran", f"Rp {total_keluar:,.0f}")
    c3.metric("Sisa Saldo Kas", f"Rp {saldo:,.0f}")
else:
    st.info("Belum ada data transaksi yang dimasukkan.")
