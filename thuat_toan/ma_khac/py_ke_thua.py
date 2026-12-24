class DongVat:
    def __init__(self, ten):
        self.ten = ten

    def an(self):
        return f"{self.ten} dang an"

    def keu(self):
        return "..."


class Cho(DongVat):                 # Cho là một DongVat
    def keu(self):                  # viết lại phương thức của lớp cha
        return "Gau"


class ChoCon(Cho):
    def __init__(self, ten, thang_tuoi):
        super().__init__(ten)       # nhờ lớp cha làm phần của nó
        self.thang_tuoi = thang_tuoi

    def keu(self):
        return super().keu() + " nho"


class Nguoi:
    def __init__(self, ten):
        self.ten = ten
        self.thu_cung = None        # Nguoi có một thú cưng: hợp thành, không phải kế thừa


vang, mun = Cho("Vang"), ChoCon("Mun", 3)
print(vang.an())                    # Cho không có an, Python tìm lên DongVat
print(vang.keu())
print(mun.keu(), mun.thang_tuoi)

an = Nguoi("An")
an.thu_cung = mun
print(an.thu_cung.keu())
print(isinstance(mun, DongVat), isinstance(an, DongVat))
