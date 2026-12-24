import math                         # mô-đun: một tệp chứa hàm và biến, lấy ra bằng dấu chấm

print(math.sqrt(16))


class NhanVat:
    def __init__(self, ten, mau, suc_danh):     # chạy khi tạo đối tượng
        self.ten = ten
        self.mau = mau
        self.suc_danh = suc_danh

    def con_song(self):
        return self.mau > 0

    def danh(self, doi_thu):
        doi_thu.mau -= self.suc_danh


an = NhanVat("An", 30, 7)
rong = NhanVat("Rong", 40, 5)       # hai đối tượng, dữ liệu riêng

an.danh(rong)                       # Python gọi NhanVat.danh(an, rong)
print(an.mau, rong.mau)

danh, bi_danh = rong, an
while danh.con_song():
    danh.danh(bi_danh)
    danh, bi_danh = bi_danh, danh
print(f"{bi_danh.ten} thang, con {bi_danh.mau} mau")
