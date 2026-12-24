class Canh:
    def vao(self):
        raise NotImplementedError   # lớp con phải tự viết


class Sanh(Canh):
    def vao(self):
        print("Bao tang luc nua dem. Bao ve chan duong ban. (noi_dua / chay)")
        if input("> ") == "noi_dua":
            print("Bao ve cuoi nga nghieng, ban lach vao kho.")
            return "kho"
        return "thua"


class Kho(Canh):
    def vao(self):
        print("Cua kho can ma 3 chu so, duoc thu 10 lan.")
        for _ in range(10):
            if input("ma> ") == "417":
                print("Cua mo.")
                return "cua_thoat"
            print("Bip! Sai.")
        return "thua"


class CuaThoat(Canh):
    def vao(self):
        print("Co 5 canh cua. Chon cua nao?")
        return "thang" if input("cua> ") == "3" else "thua"


class DongCo:
    def __init__(self, ban_do, canh_dau):
        self.ban_do = ban_do
        self.canh_dau = canh_dau

    def choi(self):
        ten = self.canh_dau
        while ten in self.ban_do:               # mỗi cảnh trả về tên cảnh kế tiếp
            ten = self.ban_do[ten].vao()
        print("Ket qua:", ten)


DongCo({"sanh": Sanh(), "kho": Kho(), "cua_thoat": CuaThoat()}, "sanh").choi()
