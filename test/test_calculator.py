import unittest
from app.person import Person
from app.calculator import (
    berat_ideal_bayi,
    berat_ideal_dewasa,
    hitung_bmi_dan_kategori,
    hitung_berat_ideal,
)


class TestCalculator(unittest.TestCase):

    def test_berat_ideal_bayi(self):
        p = Person(
            nama="Bayi Test",
            tanggal_lahir="2026-06-01",
            umur_tahun=0,
            usia_bulan=5,
            tinggi_badan=50.0,
            berat_aktual=6.5,
        )
        self.assertAlmostEqual(berat_ideal_bayi(p), 6.5, places=1)

    def test_berat_ideal_dewasa(self):
        p = Person(
            nama="Dewasa Test",
            tanggal_lahir="1996-01-01",
            umur_tahun=30,
            usia_bulan=360,
            tinggi_badan=170.0,
            berat_aktual=65.0,
        )
        self.assertAlmostEqual(berat_ideal_dewasa(p), 63.0, places=1)

    def test_bmi_dan_kategori(self):
        p = Person(
            nama="Dewasa Test",
            tanggal_lahir="1996-01-01",
            umur_tahun=30,
            usia_bulan=360,
            tinggi_badan=170.0,
            berat_aktual=65.0,
        )
        bmi, status, definisi = hitung_bmi_dan_kategori(p)
        self.assertAlmostEqual(bmi, 22.49, places=1)
        self.assertEqual(status, "Normal (Ideal)")

    def test_hitung_berat_ideal_full(self):
        p = Person(
            nama="Dewasa Test",
            tanggal_lahir="1996-01-01",
            umur_tahun=30,
            usia_bulan=360,
            tinggi_badan=170.0,
            berat_aktual=65.0,
        )
        report, bmi, status, bb_ideal, kalori = hitung_berat_ideal(p)
        self.assertIn("HASIL ANALISIS KESEHATAN", report)
        self.assertEqual(status, "Normal (Ideal)")
        self.assertGreater(kalori, 1000)


if __name__ == "__main__":
    unittest.main()
