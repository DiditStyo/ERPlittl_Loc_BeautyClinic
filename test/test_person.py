import unittest
from app.person import Person, Kategori


class TestPerson(unittest.TestCase):

    def test_kategori_bayi(self):
        p = Person("Bayi", "2026-01-01", 0, 6, 65.0, 7.0)
        self.assertEqual(p.kategori(), Kategori.BAYI)

    def test_kategori_balita(self):
        p = Person("Balita", "2024-01-01", 2, 24, 85.0, 12.0)
        self.assertEqual(p.kategori(), Kategori.BALITA)

    def test_kategori_anak(self):
        p = Person("Anak", "2018-01-01", 8, 96, 120.0, 25.0)
        self.assertEqual(p.kategori(), Kategori.ANAK)

    def test_kategori_dewasa(self):
        p = Person("Dewasa", "1996-01-01", 30, 360, 170.0, 65.0)
        self.assertEqual(p.kategori(), Kategori.DEWASA)

    def test_kategori_lansia(self):
        p = Person("Lansia", "1960-01-01", 66, 792, 160.0, 60.0)
        self.assertEqual(p.kategori(), Kategori.LANSIA)

    def test_input_invalid(self):
        with self.assertRaises(ValueError):
            Person("Invalid", "1996-01-01", 30, 360, -170.0, 65.0)
        with self.assertRaises(ValueError):
            Person("Invalid", "1996-01-01", 30, 360, 170.0, -65.0)


if __name__ == "__main__":
    unittest.main()
