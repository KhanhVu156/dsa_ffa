# Một dự án thật chia thành:
#   du_an/tro_choi/__init__.py   (tệp rỗng, báo đây là một gói)
#   du_an/tro_choi/phong.py      (lớp Phong)
#   du_an/tests/test_phong.py    (các hàm test_..., chạy bằng lệnh: python -m pytest)
# Ở đây gộp vào một tệp và dùng unittest có sẵn trong Python.
import sys
import unittest


class Phong:
    def __init__(self, ten):
        self.ten = ten
        self.loi_di = {}

    def di(self, huong):
        return self.loi_di.get(huong)

    def them_loi_di(self, loi_di):
        self.loi_di.update(loi_di)


class TestPhong(unittest.TestCase):
    def test_phong_moi(self):
        kho = Phong("Kho")
        self.assertEqual(kho.ten, "Kho")
        self.assertEqual(kho.loi_di, {})

    def test_loi_di(self):
        giua, bac = Phong("Giua"), Phong("Bac")
        giua.them_loi_di({"bac": bac})
        self.assertIs(giua.di("bac"), bac)
        self.assertIsNone(giua.di("nam"))

    def test_di_roi_ve(self):
        dau, tay = Phong("Dau"), Phong("Tay")
        dau.them_loi_di({"tay": tay})
        tay.them_loi_di({"dong": dau})
        self.assertIs(dau.di("tay").di("dong"), dau)


kq = unittest.main(argv=["test"], exit=False).result
print(kq.testsRun, "test,", len(kq.failures) + len(kq.errors), "hong")
sys.exit(not kq.wasSuccessful())
