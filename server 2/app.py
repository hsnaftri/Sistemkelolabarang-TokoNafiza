# import = "ambil" library dari luar supaya bisa dipakai di file ini
import requests          # library untuk mengirim request HTTP ke server (GET/POST/PUT/DELETE)
import streamlit as st   # library untuk bikin tampilan web, "as st" artinya dipanggil pakai nama pendek st

# Alamat server (REST API) yang dijalankan lewat FastAPI/uvicorn
BASE_URL = "http://127.0.0.1:8000"   # variabel biasa, isinya teks alamat server

st.set_page_config(page_title="Toko NAFIZA", page_icon="🛒", layout="wide")
st.title("🛒 Sistem Kelola Barang - Toko NAFIZA")


# ---------------------------------------------------------------
# Helper function untuk memanggil REST API server
# ---------------------------------------------------------------
# def = kata kunci untuk membuat function (blok kode yang bisa dipanggil ulang)
def ambil_semua_barang():
    # try: = "coba jalankan kode ini dulu". Kalau di dalamnya ada error,
    # program TIDAK langsung crash, tapi loncat ke bagian except di bawah
    try:
        # requests.get(...) = mengirim permintaan GET ke server (minta data)
        # f"{BASE_URL}/barang" = f-string, menggabungkan variabel BASE_URL
        # dengan teks "/barang" jadi satu alamat lengkap
        res = requests.get(f"{BASE_URL}/barang", timeout=5)

        # if = PERCABANGAN: jalankan baris di bawah HANYA KALAU kondisinya benar
        # res.status_code == 200 artinya "apakah server menjawab dengan sukses?"
        if res.status_code == 200:
            # return = kembalikan hasil & langsung hentikan function di sini
            return res.json()   # ubah jawaban server (JSON) jadi list/dict Python
        # kalau status_code BUKAN 200 (server menjawab tapi ada masalah),
        # kembalikan list kosong supaya tampilan tidak error
        return []

    # except ... : = "kalau terjadi error jenis ini, jalankan kode di bawah ini"
    # requests.exceptions.ConnectionError = jenis error khusus saat GAGAL KONEK
    # (misal karena server belum dijalankan)
    except requests.exceptions.ConnectionError:
        st.error("❌ Tidak bisa terhubung ke server. Pastikan server.py sudah dijalankan (uvicorn server:app --reload).")
        return []   # kembalikan list kosong supaya program tidak error lanjutannya


def tambah_barang_api(kode, nama, harga, stok):
    # requests.post(...) = mengirim data BARU ke server lewat method POST
    # json={...} = data yang dikirim, dibungkus dalam bentuk dictionary
    res = requests.post(f"{BASE_URL}/barang", json={
        "kode": kode, "nama": nama, "harga": harga, "stok": stok
    })
    # baris ini mengembalikan DUA nilai sekaligus (dipisah koma):
    # 1) res.status_code == 200  -> True/False, apakah berhasil
    # 2) pesan dari server (kalau sukses ambil "message", kalau gagal ambil "detail")
    #    "or" artinya: "pakai yang pertama kalau ada isinya, kalau kosong pakai yang kedua"
    return res.status_code == 200, res.json().get("message") or res.json().get("detail")


def edit_barang_api(kode, nama, harga, stok):
    # requests.put(...) = mengirim perubahan data lewat method PUT
    # f"{BASE_URL}/barang/{kode}" -> alamat menyertakan kode barang, contoh: /barang/B01
    res = requests.put(f"{BASE_URL}/barang/{kode}", json={
        "nama": nama, "harga": harga, "stok": stok
    })
    return res.status_code == 200, res.json().get("message") or res.json().get("detail")


def hapus_barang_api(kode):
    # requests.delete(...) = mengirim permintaan HAPUS data lewat method DELETE
    res = requests.delete(f"{BASE_URL}/barang/{kode}")
    return res.status_code == 200, res.json().get("message") or res.json().get("detail")


# ---------------------------------------------------------------
# ANTARMUKA (VIEW) - 2 Tab: Tambah, Lihat & Kelola
# ---------------------------------------------------------------
# st.tabs([...]) = membuat beberapa tab sekaligus, hasilnya "dibagi"
# ke variabel tab1 dan tab2 sesuai urutan
tab1, tab2 = st.tabs(["➕ Tambah Barang", "📋 Data Barang"])

# ===================== TAB 1: TAMBAH BARANG =====================
# with tab1: = "semua kode yang ada di dalam blok ini (menjorok ke dalam)
# akan ditampilkan DI DALAM tab1 saja"
with tab1:
    st.subheader("Input Barang Baru")

    # with st.form("form_tambah", ...) = mengelompokkan beberapa input
    # jadi satu form, supaya baru diproses SEKALIGUS saat tombol submit ditekan
    # (bukan setiap ngetik satu huruf langsung diproses)
    with st.form("form_tambah", clear_on_submit=True):
        # st.text_input(...) = membuat kotak input teks, hasil ketikan user
        # langsung disimpan ke variabel kode/nama
        kode = st.text_input("Kode Barang").strip().upper()
        # .strip() = membuang spasi kosong di awal/akhir teks
        # .upper() = mengubah semua huruf jadi HURUF BESAR
        nama = st.text_input("Nama Barang")
        harga = st.number_input("Harga", min_value=0, step=500)
        stok = st.number_input("Stok", min_value=0, step=1)
        submit = st.form_submit_button("Simpan Barang")   # tombol submit, hasilnya True kalau diklik

        # if submit: -> PERCABANGAN, kode di bawah HANYA jalan kalau tombol tadi diklik
        if submit:
            # if kode and nama: -> cek DUA syarat sekaligus (kode ADA dan nama ADA)
            # "and" artinya harus dua-duanya benar, baru kondisi if ini True
            if kode and nama:
                sukses, pesan = tambah_barang_api(kode, nama, int(harga), int(stok))
                # int(harga) -> mengubah angka desimal jadi bilangan bulat
                if sukses:
                    st.success(pesan)   # tampilkan kotak hijau berisi pesan sukses
                    st.rerun()          # muat ulang halaman supaya data terbaru langsung kelihatan
                else:
                    st.error(pesan)     # tampilkan kotak merah berisi pesan gagal
            else:
                # else: -> ini kebalikan dari if, dijalankan kalau kondisi if di atasnya salah
                st.warning("Kode dan Nama barang wajib diisi!")

# ===================== TAB 2: LIHAT, EDIT, HAPUS =====================
with tab2:
    st.subheader("Daftar Barang Toko NAFIZA")

    cari = st.text_input("🔍 Cari (kode/nama)")
    data = ambil_semua_barang()   # panggil function di atas, hasilnya list data barang dari server

    # if cari: -> PERCABANGAN, artinya "kalau kotak pencarian TIDAK KOSONG"
    if cari:
        # ini "list comprehension" -> cara singkat menulis PERULANGAN yang
        # hasilnya langsung jadi list baru.
        # Artinya: "ambil b satu-satu dari data, masukkan ke list baru
        # HANYA KALAU kata yang dicari ada di nama ATAU di kode barang itu"
        data = [b for b in data if cari.lower() in b["nama"].lower() or cari.lower() in b["kode"].lower()]

    # if not data: -> artinya "kalau data KOSONG / tidak ada isinya sama sekali"
    if not data:
        st.info("Belum ada data barang.")
    else:
        # st.columns([...]) = membagi baris jadi beberapa kolom sejajar,
        # angka di dalam [] itu lebar relatif tiap kolom
        col1, col2, col3, col4, col5, col6 = st.columns([1.5, 3, 2, 1.5, 1.5, 1.5])
        col1.markdown("**Kode**")
        col2.markdown("**Nama**")
        col3.markdown("**Harga**")
        col4.markdown("**Stok**")
        col5.markdown("**Edit**")
        col6.markdown("**Hapus**")
        st.markdown("---")

        # for b in data: -> PERULANGAN, ulangi kode di bawah untuk SETIAP
        # barang yang ada di list data (satu baris tabel per barang)
        for b in data:
            c1, c2, c3, c4, c5, c6 = st.columns([1.5, 3, 2, 1.5, 1.5, 1.5])
            # b["kode"] -> mengambil nilai dari dictionary b dengan key "kode"
            c1.write(b["kode"])
            c2.write(b["nama"])
            c3.write(f"Rp{b['harga']:,}")   # f-string + format angka pakai koma ribuan
            c4.write(b["stok"])

            # if c5.button(...): -> tombol dianggap "True" hanya PAS diklik
            # key=f"edit_{b['kode']}" -> setiap tombol wajib punya nama unik,
            # supaya Streamlit tidak bingung tombol yang mana yang diklik
            if c5.button("✏️ Edit", key=f"edit_{b['kode']}"):
                # st.session_state[...] = "kotak penyimpanan sementara" milik
                # Streamlit, isinya tetap ada walau halaman di-refresh ulang
                st.session_state["edit_kode"] = b["kode"]

            if c6.button("🗑 Hapus", key=f"hapus_{b['kode']}"):
                sukses, pesan = hapus_barang_api(b["kode"])
                if sukses:
                    st.success(pesan)
                    st.rerun()
                else:
                    st.error(pesan)

    # ---------- FORM EDIT (muncul kalau tombol Edit ditekan) ----------
    # st.session_state.get("edit_kode") -> ambil nilai "edit_kode" dari
    # penyimpanan sementara TADI. Kalau belum pernah diisi, hasilnya None
    if st.session_state.get("edit_kode"):
        kode_edit = st.session_state["edit_kode"]

        # next((...), None) = cari SATU item pertama di dalam data yang
        # kode-nya cocok dengan kode_edit. Kalau tidak ketemu, hasilnya None
        barang_lama = next((b for b in data if b["kode"] == kode_edit), None)

        if barang_lama:
            st.markdown("---")
            st.subheader(f"✏️ Edit Barang: {kode_edit}")
            with st.form("form_edit"):
                # value=barang_lama["nama"] -> kotak input langsung terisi
                # nilai lama, supaya user tinggal ubah bagian yang perlu saja
                nama_baru = st.text_input("Nama Barang", value=barang_lama["nama"])
                harga_baru = st.number_input("Harga", value=barang_lama["harga"], min_value=0, step=500)
                stok_baru = st.number_input("Stok", value=barang_lama["stok"], min_value=0, step=1)
                simpan = st.form_submit_button("💾 Simpan Perubahan")
                batal = st.form_submit_button("❌ Batal")

                if simpan:
                    sukses, pesan = edit_barang_api(kode_edit, nama_baru, int(harga_baru), int(stok_baru))
                    if sukses:
                        st.success(pesan)
                        # del = kata kunci untuk MENGHAPUS sesuatu,
                        # di sini menghapus "edit_kode" dari session_state
                        # supaya form edit tidak muncul terus-terusan
                        del st.session_state["edit_kode"]
                        st.rerun()
                    else:
                        st.error(pesan)

                if batal:
                    del st.session_state["edit_kode"]
                    st.rerun()