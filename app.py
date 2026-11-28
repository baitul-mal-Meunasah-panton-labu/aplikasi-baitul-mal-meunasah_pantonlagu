import sqlite3
import pandas as pd
import streamlit as st

# --- PENGATURAN PASSWORD ADMIN ---
PASSWORD_ADMIN = "pantonlabu2026"

# 1. Inisialisasi Database Lokal
conn = sqlite3.connect('baitul_mal_panton_labu.db', check_same_thread=False)
c = conn.cursor()

c.execute('''
    CREATE TABLE IF NOT EXISTS zis_masuk (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT, jenis TEXT, jumlah REAL, tanggal TEXT
    )
''')

c.execute('''
    CREATE TABLE IF NOT EXISTS mustahik (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_penerima TEXT, asnaf TEXT, dusun TEXT, 
        nominal_bantuan REAL, status TEXT, tanggal_salur TEXT
    )
''')
conn.commit()

# 2. Desain Antarmuka Aplikasi
st.set_page_config(page_title="Baitul Mal Mns Panton Labu", page_icon="🕌", layout="wide")
st.title("🕌 Aplikasi Baitul Mal Gampong")
st.subheader("Meunasah Panton Labu, Kec. Tanah Jambo Aye, Aceh Utara")

# Menu Navigasi
menu = [
    "Dashboard Transparansi",
    "Kalkulator Zakat",
    "Input Zakat/Infak (Admin)",
    "Data & Penyaluran Mustahik (Admin)",
]
pilihan = st.sidebar.selectbox("Pilih Menu Utama", menu)

# --- MENU 1: DASHBOARD TRANSPARANSI (PUBLIK) ---
if pilihan == "Dashboard Transparansi":
    st.write("### 📊 Laporan Kas & Penyaluran Real-Time")
    df_masuk = pd.read_sql_query("SELECT * FROM zis_masuk", conn)
    df_keluar = pd.read_sql_query("SELECT * FROM mustahik WHERE status='Tersalurkan'", conn)
    
    total_masuk = df_masuk['jumlah'].sum() if not df_masuk.empty else 0
    total_keluar = df_keluar['nominal_bantuan'].sum() if not df_keluar.empty else 0
    saldo_akhir = total_masuk - total_keluar

    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total ZIS Terkumpul", value=f"Rp {total_masuk:,.0f}")
    col2.metric(label="Total Tersalurkan", value=f"Rp {total_keluar:,.0f}")
    col3.metric(label="Sisa Saldo Kas", value=f"Rp {saldo_akhir:,.0f}")

    st.divider()
    
    tab1, tab2 = st.tabs(["📥 Riwayat Dana Masuk", "📤 Riwayat Penyaluran"])
    with tab1:
        if not df_masuk.empty:
            st.dataframe(df_masuk[['tanggal', 'nama', 'jenis', 'jumlah']], use_container_width=True)
            csv_masuk = df_masuk.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="⬇️ Unduh Laporan Dana Masuk (Excel/CSV)",
                data=csv_masuk,
                file_name='laporan_zis_masuk_panton_labu.csv',
                mime='text/csv',
            )
        else:
            st.info("Belum ada data transaksi masuk.")
            
    with tab2:
        if not df_keluar.empty:
            st.dataframe(df_keluar[['tanggal_salur', 'nama_penerima', 'asnaf', 'dusun', 'nominal_bantuan']], use_container_width=True)
            csv_keluar = df_keluar.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="⬇️ Unduh Laporan Penyaluran (Excel/CSV)",
                data=csv_keluar,
                file_name='laporan_penyaluran_panton_labu.csv',
                mime='text/csv',
            )
        else:
            st.info("Belum ada dana yang disalurkan.")

# --- MENU 2: KALKULATOR ZAKAT (PUBLIK) ---
elif pilihan == "Kalkulator Zakat":
    st.write("### 🧮 Kalkulator Zakat Gampong")
    jenis_kalkulator = st.radio("Pilih Jenis Perhitungan:", ["Zakat Maal (Harta/Tabungan)", "Zakat Pertanian (Padi)"])
    
    if jenis_kalkulator == "Zakat Maal (Harta/Tabungan)":
        harga_emas = st.number_input("Harga Emas Murni per Gram saat ini (Rp)", value=1400000, step=50000)
        nisab_maal = harga_emas * 85
        st.info(f"Nisab Zakat Maal (85 gram emas): **Rp {nisab_maal:,.0f}**")
        
        total_harta = st.number_input("Total Tabungan / Harta Tersimpan 1 Tahun (Rp)", min_value=0, step=500000)
        if total_harta >= nisab_maal:
            zakat_wajib = total_harta * 0.025
            st.success(f"Harta sudah mencapai nisab. Zakat Maal yang wajib dikeluarkan (2,5%): **Rp {zakat_wajib:,.0f}**")
        else:
            st.warning("Harta belum mencapai batas nisab (belum wajib zakat maal).")
            
    elif jenis_kalkulator == "Zakat Pertanian (Padi)":
        st.info("Nisab Zakat Pertanian setara ± 653 kg gabah kering giling.")
        hasil_panen = st.number_input("Total Hasil Panen Gabah (Kg)", min_value=0, step=50)
        irigasi = st.selectbox("Sistem Pengairan Sawah", ["Tadah Hujan / Alami (10%)", "Irigasi Berbayar / Pompa (5%)"])
        
        if hasil_panen >= 653:
            persen = 0.10 if "10%" in irigasi else 0.05
            zakat_kg = hasil_panen * persen
            st.success(f"Panen mencapai nisab. Zakat Pertanian yang wajib dikeluarkan: **{zakat_kg:,.1f} Kg gabah**")
        else:
            st.warning("Hasil panen belum mencapai nisab 653 kg.")

# --- MENU 3: INPUT & KELOLA ZAKAT / INFAK (KHUSUS ADMIN) ---
elif pilihan == "Input Zakat/Infak (Admin)":
    st.write("### ✍️ Pencatatan Dana Masuk (Khusus Pengurus)")
    sandi = st.text_input("Masukkan Kata Sandi Pengurus Baitul Mal:", type="password")
    
    if sandi == PASSWORD_ADMIN:
        with st.form("form_zis", clear_on_submit=True):
            nama = st.text_input("Nama Muzakki (Pembayar) / Hamba Allah")
            jenis = st.selectbox("Jenis Dana", ["Zakat Fitrah", "Zakat Maal", "Zakat Pertanian (Padi)", "Infak", "Sedekah"])
            jumlah = st.number_input("Nominal (Rp)", min_value=0, step=10000)
            tanggal = st.date_input("Tanggal Setor")
            
            tombol_simpan = st.form_submit_button("Simpan Transaksi")
            
            if tombol_simpan:
                if nama and jumlah > 0:
                    c.execute("INSERT INTO zis_masuk (nama, jenis, jumlah, tanggal) VALUES (?,?,?,?)", 
                              (nama, jenis, jumlah, str(tanggal)))
                    conn.commit()
                    st.success(f"Alhamdulillah! Berhasil mencatat {jenis} dari {nama} sebesar Rp {jumlah:,.0f}.")
                else:
                    st.error("Harap isi nama dan nominal lebih dari 0.")

        st.divider()
        st.write("### 🗑️ Hapus Data Salah Input")
        df_hapus = pd.read_sql_query("SELECT * FROM zis_masuk", conn)
        if not df_hapus.empty:
            st.dataframe(df_hapus, use_container_width=True)
            opsi_hapus = [f"ID {row['id']} - {row['nama']} ({row['jenis']} Rp {row['jumlah']:,.0f})" for _, row in df_hapus.iterrows()]
            pilih_hapus = st.selectbox("Pilih transaksi yang ingin dihapus:", opsi_hapus)
            if st.button("Hapus Transaksi Terpilih"):
                id_hapus = int(pilih_hapus.split(" ")[1])
                c.execute("DELETE FROM zis_masuk WHERE id=?", (id_hapus,))
                conn.commit()
                st.warning("Data berhasil dihapus!")
                st.rerun()
    elif sandi != "":
        st.error("Kata sandi salah! Hanya pengurus Baitul Mal yang dapat mengakses menu ini.")

# --- MENU 4: DATA & PENYALURAN MUSTAHIK (KHUSUS ADMIN) ---
elif pilihan == "Data & Penyaluran Mustahik (Admin)":
    st.write("### 👥 Pendataan & Penyaluran Penerima Bantuan (Khusus Pengurus)")
    sandi = st.text_input("Masukkan Kata Sandi Pengurus Baitul Mal:", type="password")
    
    if sandi == PASSWORD_ADMIN:
        with st.expander("➕ Tambah / Salurkan Bantuan ke Mustahik", expanded=True):
            with st.form("form_mustahik", clear_on_submit=True):
                nama_penerima = st.text_input("Nama Mustahik")
                asnaf = st.selectbox("Kategori Asnaf", ["Fakir", "Miskin", "Amil", "Muallaf", "Riqab", "Gharimin", "Fisabilillah", "Ibnu Sabil"])
                dusun = st.text_input("Nama Dusun / Lorong di Mns. Panton Labu")
                nominal_bantuan = st.number_input("Nominal Bantuan (Rp)", min_value=0, step=50000)
                status = st.selectbox("Status", ["Terverifikasi (Menunggu)", "Tersalurkan"])
                tanggal_salur = st.date_input("Tanggal")
                
                simpan_mustahik = st.form_submit_button("Simpan Data Mustahik")
                if simpan_mustahik and nama_penerima:
                    c.execute("""INSERT INTO mustahik 
                                 (nama_penerima, asnaf, dusun, nominal_bantuan, status, tanggal_salur) 
                                 VALUES (?,?,?,?,?,?)""",
                              (nama_penerima, asnaf, dusun, nominal_bantuan, status, str(tanggal_salur)))
                    conn.commit()
                    st.success(f"Data mustahik atas nama {nama_penerima} berhasil disimpan.")

        df_mustahik = pd.read_sql_query("SELECT * FROM mustahik", conn)
        if not df_mustahik.empty:
            st.dataframe(df_mustahik, use_container_width=True)
            opsi_hapus_m = [f"ID {row['id']} - {row['nama_penerima']} (Rp {row['nominal_bantuan']:,.0f})" for _, row in df_mustahik.iterrows()]
            pilih_hapus_m = st.selectbox("Pilih data mustahik yang ingin dihapus:", opsi_hapus_m)
            if st.button("Hapus Data Mustahik Terpilih"):
                id_hapus_m = int(pilih_hapus_m.split(" ")[1])
                c.execute("DELETE FROM mustahik WHERE id=?", (id_hapus_m,))
                conn.commit()
                st.warning("Data mustahik berhasil dihapus!")
                st.rerun()
        else:
            st.info("Belum ada data mustahik yang terdaftar.")
    elif sandi != "":
        st.error("Kata sandi salah! Hanya pengurus Baitul Mal yang dapat mengakses menu ini.")
