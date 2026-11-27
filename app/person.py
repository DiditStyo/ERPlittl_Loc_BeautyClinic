from enum import Enum

class Kategori(Enum):
    BAYI = "Bayi"
    BALITA = "Balita"
    ANAK = "Anak"
    DEWASA = "Dewasa"
    LANSIA = "Lansia"

class Person:
    def __init__(
        self,
        nama: str,
        tanggal_lahir: str,
        umur_tahun: int,
        usia_bulan: int,
        tinggi_badan: float,
        berat_aktual: float,
        jabatan: str | None = None,
        golongan_darah: str | None = None,
        jenis_kulit: str = "Normal",
    ):
        if tinggi_badan <= 0:
            raise ValueError("Tinggi badan harus lebih dari 0 cm")
        if berat_aktual <= 0:
            raise ValueError("Berat badan harus lebih dari 0 kg")

        self.nama = nama
        self.tanggal_lahir = tanggal_lahir
        self.umur = umur_tahun
        self.usia_bulan = usia_bulan
        self.tinggi_badan = tinggi_badan
        self.berat_aktual = berat_aktual
        self.jabatan = jabatan or "-"
        self.golongan_darah = golongan_darah or "-"
        self.jenis_kulit = jenis_kulit

    def kategori(self) -> Kategori:
        if self.usia_bulan <= 12:
            return Kategori.BAYI
        elif self.usia_bulan <= 60:
            return Kategori.BALITA
        elif self.umur < 12:
            return Kategori.ANAK
        elif self.umur >= 60:
            return Kategori.LANSIA
        else:
            return Kategori.DEWASA

    # =========================================================
    # ALIAS ATRIBUT (Mencegah AttributeError dari file_handler)
    # =========================================================
    @property
    def dob(self) -> str:
        return self.tanggal_lahir

    @property
    def usia_tahun(self) -> int:
        return self.umur

    @property
    def tinggi(self) -> float:
        return self.tinggi_badan

    @property
    def berat(self) -> float:
        return self.berat_aktual

    @property
    def gol_darah(self) -> str:
        return self.golongan_darah

    @property
    def kategori_usia(self) -> str:
        return self.kategori().value