"""
Server akan berjalan di: http://127.0.0.1:8000
Dokumentasi API otomatis di: http://127.0.0.1:8000/docs
=====================================================================
"""

# import = "ambil" library dari luar supaya bisa dipakai di file ini
import json   # library bawaan Python untuk baca/tulis format JSON
import os     # library bawaan Python untuk urusan file & folder
from typing import List, Optional   # cuma label tipe data, tidak wajib tapi bikin kode jelas

from fastapi import FastAPI, HTTPException   # library untuk bikin REST API
from pydantic import BaseModel                # library untuk validasi bentuk data


# =====================================================================
# 1. CLASS PRODUK (Parent Class) - Class & Object, Encapsulation
# =====================================================================
# class = kata kunci untuk membuat "cetakan" object baru
class Produk:

    # def = kata kunci untuk membuat function/method (blok kode yang bisa dipanggil)
    # __init__ = nama method KHUSUS yang OTOMATIS dijalankan Python
    #            setiap kali object baru dibuat, misal: Produk("B01","Buku",5000)
    # self = wajib ada di parameter pertama tiap method di dalam class,
    #        artinya "punya object ini sendiri" (bukan object lain)
    def __init__(self, kode, nama, harga):
        # self._kode = ... artinya: simpan nilai kode ke dalam object ini,
        # supaya bisa dipakai lagi nanti oleh method lain di class yang sama
        self._kode = kode          # atribut privat -> Encapsulation
        self._nama = nama
        self._harga = harga

    # @property = "hiasan" (decorator) supaya method di bawahnya bisa
    # dipanggil TANPA tanda kurung, seperti objek.kode, bukan objek.kode()
    @property
    def kode(self):
        # return = kata kunci untuk "mengembalikan hasil" dari function,
        # begitu ketemu return, function langsung berhenti di situ
        return self._kode

    @property
    def nama(self):
        return self._nama

    # @nama.setter = pasangan dari @property di atas, dipakai supaya
    # kita bisa MENGUBAH nilai lewat: objek.nama = "Baru"
    @nama.setter
    def nama(self, value):
        self._nama = value

    @property
    def harga(self):
        return self._harga

    @harga.setter
    def harga(self, value):
        self._harga = value

    # def biasa (tanpa @property) -> harus dipanggil pakai kurung: objek.info()
    def info(self):
        # f"..." = f-string, cara menggabungkan teks dengan nilai variabel
        return f"[{self._kode}] {self._nama} - Rp{self._harga:,}"

    def to_dict(self):
        # {} di sini membuat dictionary (pasangan key: value)
        return {"kode": self._kode, "nama": self._nama, "harga": self._harga}


# =====================================================================
# 2. CLASS BARANG (Child Class) - Inheritance & Polymorphism
# =====================================================================
# class Barang(Produk) -> tanda kurung (Produk) artinya Barang MEWARISI
# semua yang dipunyai Produk, tanpa perlu nulis ulang
class Barang(Produk):
    """Barang mewarisi seluruh atribut & method dari Produk (Inheritance),
    lalu menambahkan atribut stok dan meng-override method info()
    (Polymorphism)."""

    def __init__(self, kode, nama, harga, stok):
        # super() = cara memanggil method milik class INDUK (Produk).
        # Di sini artinya: "jalankan dulu __init__ punya Produk"
        # supaya kode, nama, harga otomatis kesimpan seperti biasa
        super().__init__(kode, nama, harga)
        self._stok = stok   # baru tambahkan atribut baru khusus Barang

    @property
    def stok(self):
        return self._stok

    @stok.setter
    def stok(self, value):
        self._stok = value

    # method info() ditulis ULANG di sini (padahal Produk juga punya info()).
    # Ini disebut "override" -> kalau dipanggil dari object Barang,
    # yang jalan versi ini, bukan versi punya Produk
    def info(self):  # Override method milik Produk -> Polymorphism
        return f"[{self._kode}] {self._nama} | Rp{self._harga:,} | Stok: {self._stok}"

    def to_dict(self):
        # panggil dulu to_dict() versi Produk (lewat super()),
        # baru tambahkan data stok ke dalamnya
        data = super().to_dict()
        data["stok"] = self._stok
        return data


# =====================================================================
# 3. CLASS MANAJEMEN BARANG - mengelola koleksi objek Barang + CRUD
# =====================================================================
class ManajemenBarang:
    def __init__(self, file_path="data_barang.json"):
        # file_path="data_barang.json" -> ini "nilai default", artinya
        # kalau saat manggil ManajemenBarang() tidak diisi nama filenya,
        # otomatis pakai "data_barang.json"
        self._file_path = file_path
        self._daftar_barang: List[Barang] = []   # list kosong untuk menyimpan banyak object Barang
        self._muat_data()   # panggil method di bawah, supaya data lama (kalau ada) langsung dimuat

    # ---------- penyimpanan ke file JSON (agar data tidak hilang) ----------
    def _muat_data(self):
        # if = kata kunci PERCABANGAN: jalankan kode di bawahnya HANYA KALAU
        # kondisi di sebelah kanan "if" bernilai True (benar)
        # os.path.exists(...) mengecek: apakah file itu ADA di komputer?
        if os.path.exists(self._file_path):
            # with open(...) as f: -> cara membuka file dengan aman,
            # otomatis tertutup lagi setelah selesai dipakai
            with open(self._file_path, "r", encoding="utf-8") as f:
                data = json.load(f)   # baca isi file JSON, ubah jadi list of dict
                # for ... in ... = PERULANGAN: ulangi kode untuk SETIAP
                # item di dalam data, satu per satu
                # [Barang(**item) for item in data] = cara singkat menulis
                # perulangan yang hasilnya langsung jadi list baru
                self._daftar_barang = [Barang(**item) for item in data]

    def _simpan_data(self):
        with open(self._file_path, "w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self._daftar_barang], f, indent=2)

    # ---------- CRUD ----------
    def cari_barang(self, kode) -> Optional[Barang]:
        # for barang in self._daftar_barang: -> PERULANGAN, ambil barang
        # satu-satu dari list, dicek satu per satu
        for barang in self._daftar_barang:
            # if barang.kode == kode: -> PERCABANGAN, cek "apakah kode
            # barang ini SAMA DENGAN kode yang dicari?"
            if barang.kode == kode:
                # kalau ketemu, langsung return -> loop for otomatis
                # berhenti karena function sudah selesai
                return barang
        # baris ini HANYA dijalankan kalau loop for selesai semua
        # dan tidak pernah ketemu (tidak pernah return di atas)
        return None

    def tampilkan_semua(self):
        return self._daftar_barang

    def tambah_barang(self, kode, nama, harga, stok):
        # if self.cari_barang(kode): -> panggil function cari_barang di atas,
        # kalau hasilnya BUKAN None (artinya sudah ketemu/kode dipakai),
        # maka kondisi if ini dianggap True
        if self.cari_barang(kode):
            # kalau kode sudah ada, function berhenti di sini (return),
            # kode di bawahnya (append, simpan) TIDAK akan dijalankan
            return False, "Kode barang sudah terdaftar"
        # kalau lolos dari if di atas (kode belum dipakai), lanjut ke sini:
        self._daftar_barang.append(Barang(kode, nama, harga, stok))  # tambah ke list
        self._simpan_data()   # simpan ke file
        return True, "Barang berhasil ditambahkan"
        # (True/False, pesan) sengaja dikembalikan berpasangan supaya
        # kode yang manggil function ini tahu: berhasil atau tidak,
        # dan pesan apa yang mau ditampilkan ke user

    def edit_barang(self, kode, nama=None, harga=None, stok=None):
        # nama=None, harga=None, stok=None -> nilai default. Artinya kalau
        # saat manggil function ini nama/harga/stok tidak diisi,
        # otomatis dianggap None (kosong / "tidak ingin diubah")
        barang = self.cari_barang(kode)
        if not barang:
            # "not barang" artinya "kalau barang bernilai None / tidak ketemu"
            return False, "Barang tidak ditemukan"
        # if nama is not None: -> PERCABANGAN, cek "apakah user memang
        # mengirim nama baru?" kalau iya baru diubah, kalau tidak dibiarkan
        if nama is not None:
            barang.nama = nama          # ini otomatis lewat setter @nama.setter di atas
        if harga is not None:
            barang.harga = harga
        if stok is not None:
            barang.stok = stok
        self._simpan_data()
        return True, "Barang berhasil diperbarui"

    def hapus_barang(self, kode):
        barang = self.cari_barang(kode)
        if not barang:
            return False, "Barang tidak ditemukan"
        self._daftar_barang.remove(barang)   # buang object ini dari list
        self._simpan_data()
        return True, "Barang berhasil dihapus"


# Baris ini BUKAN di dalam class -> ini "instansiasi", artinya class
# ManajemenBarang dijadikan object nyata bernama `manajemen`,
# object inilah yang dipakai semua endpoint API di bawah
manajemen = ManajemenBarang()


# =====================================================================
# 4. SKEMA REQUEST BODY (Pydantic) UNTUK REST API
# =====================================================================
# class ini beda tujuan dari class OOP tugas kamu di atas -> ini cuma
# "format wajib" data yang boleh dikirim client ke server lewat API
class BarangCreate(BaseModel):
    kode: str      # artinya field "kode" harus berupa teks (string)
    nama: str
    harga: int     # artinya field "harga" harus berupa angka bulat (integer)
    stok: int


class BarangUpdate(BaseModel):
    # Optional[str] = None -> artinya field ini BOLEH kosong / tidak dikirim
    nama: Optional[str] = None
    harga: Optional[int] = None
    stok: Optional[int] = None


# =====================================================================
# 5. REST API - SERVER (FastAPI)
# =====================================================================
app = FastAPI(title="Server Toko NAFIZA")


# @app.get("/") = "hiasan" (decorator) yang menghubungkan alamat URL
# tertentu dengan function di bawahnya. Method GET = untuk MENGAMBIL data
@app.get("/")
def root():
    return {"message": "Server Toko NAFIZA aktif. Buka /docs untuk mencoba API."}


@app.get("/barang")
def get_semua_barang():
    """READ - menampilkan seluruh data barang"""
    # [b.to_dict() for b in manajemen.tampilkan_semua()] -> PERULANGAN
    # singkat: ambil semua object barang, ubah masing-masing jadi dict
    return [b.to_dict() for b in manajemen.tampilkan_semua()]


@app.get("/barang/{kode}")
# {kode} di URL atas & kode: str di bawah -> ini "menangkap" bagian
# alamat yang berubah-ubah, misal /barang/B01 -> kode jadi "B01"
def get_satu_barang(kode: str):
    """READ - menampilkan satu barang berdasarkan kode"""
    barang = manajemen.cari_barang(kode.upper())
    if not barang:
        # raise = kata kunci untuk "melemparkan" error dengan sengaja,
        # supaya proses berhenti dan client tahu ada masalah
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")
    return barang.to_dict()


# method POST = untuk MENGIRIM/MENAMBAH data baru
@app.post("/barang")
def tambah_barang(data: BarangCreate):
    """CREATE - menambah barang baru"""
    # data: BarangCreate -> FastAPI otomatis membaca data JSON dari client
    # dan mengecek apakah bentuknya sesuai class BarangCreate di atas
    sukses, pesan = manajemen.tambah_barang(
        data.kode.upper(), data.nama, data.harga, data.stok
    )
    if not sukses:
        raise HTTPException(status_code=400, detail=pesan)
    return {"message": pesan}


# method PUT = untuk MENGUBAH data yang sudah ada
@app.put("/barang/{kode}")
def edit_barang(kode: str, data: BarangUpdate):
    """UPDATE - mengubah data barang (termasuk nama barang)"""
    sukses, pesan = manajemen.edit_barang(
        kode.upper(), data.nama, data.harga, data.stok
    )
    if not sukses:
        raise HTTPException(status_code=404, detail=pesan)
    return {"message": pesan}


# method DELETE = untuk MENGHAPUS data
@app.delete("/barang/{kode}")
def hapus_barang(kode: str):
    """DELETE - menghapus barang"""
    sukses, pesan = manajemen.hapus_barang(kode.upper())
    if not sukses:
        raise HTTPException(status_code=404, detail=pesan)
    return {"message": pesan}
