"""
BÀI TẬP LẬP TRÌNH TỰ CHẤM

Chọn và viết lại từ "300 bài code thiếu nhi" (Dương Thiên Tứ); số thứ tự giữ theo sách để tra cứu.
Máy chủ chỉ sinh dữ liệu và chạy lời giải ở đây để có output đúng. Mã của người học chạy trong trình duyệt
(static/js/chay_python.js), không bao giờ chạy trên máy chủ.
"""

import io
import random
import sys
from contextlib import redirect_stdout

from .kiem_tra import xau

NHOM = ["Tính toán và rẽ nhánh", "Vòng lặp và số học", "Mảng", "Ma trận", "Chuỗi ký tự", "Đệ quy",
        "Số phức, phân số, đa thức, bit", "Danh sách liên kết và cây"]
SO_TEST = 10

BAI_TAP = {}            # khoá -> bài
BAI_THEO_NHOM = [(ten, {}) for ten in NHOM]


def _them(so, nhom, ten, de, vao, ra, mau, them, sinh, loi_giai, khoang_trang=False):
    """mau: [(input, output lấy từ sách)]; them: input đặc biệt; sinh(r): input ngẫu nhiên;
    khoang_trang: output so cả dấu cách trong dòng."""
    b = {"so": so, "ten": ten, "de": de, "vao": vao, "ra": ra, "mau": mau, "them": them, "sinh": sinh,
         "loi_giai": loi_giai.strip("\n"), "khoang_trang": khoang_trang}
    BAI_TAP[f"bt{so}"] = BAI_THEO_NHOM[nhom - 1][1][f"bt{so}"] = b


def chay_loi_giai(khoa, vao):
    """Output của lời giải mẫu. Đổi sys.stdin nên chỉ gọi trong tiến trình con hoặc bộ kiểm thử."""
    cu, sys.stdin, ra = sys.stdin, io.StringIO(vao + "\n"), io.StringIO()
    try:
        with redirect_stdout(ra):
            b = BAI_TAP[khoa]
            ma = b.get("ma_khung", b["loi_giai"])      # bài có khung chấm: xem bai_tap_it.py
            exec(compile(ma, khoa, "exec"), {"__name__": "__main__", "MA": b["loi_giai"]})
    finally:
        sys.stdin = cu
    return ra.getvalue().rstrip("\n")


def bo_test(khoa, seed=None):
    """Bộ test mới: ví dụ trong đề, các trường hợp đặc biệt rồi dữ liệu ngẫu nhiên."""
    b = BAI_TAP[khoa]
    seed = random.randrange(10 ** 6) if seed is None else seed
    r = random.Random(seed)
    vao = [v for v, _ in b["mau"]] + b["them"]
    vao += [b["sinh"](r) for _ in range(max(3, SO_TEST - len(vao)))]
    return {"seed": seed, "khoang_trang": b["khoang_trang"],
            "tests": [{"vao": v, "ra": chay_loi_giai(khoa, v), "mau": i < len(b["mau"])} for i, v in enumerate(vao)]}


# ---------- Sinh dữ liệu ----------
def _so(r, n, a, b):
    return " ".join(str(r.randint(a, b)) for _ in range(n))


def _day(r, it=2, nhieu=12, a=-99, b=99):
    n = r.randint(it, nhieu)
    return f"{n}\n{_so(r, n, a, b)}"


def _mt(r, n, m, a=-99, b=99):
    return "\n".join(_so(r, m, a, b) for _ in range(n))


def _hcn(r, a=-99, b=99):
    n, m = r.randint(1, 6), r.randint(1, 6)
    return f"{n} {m}\n{_mt(r, n, m, a, b)}"


def _vuong(r, it=1, a=-99, b=99):
    n = r.randint(it, 6)
    return f"{n}\n{_mt(r, n, n, a, b)}"


def _khac_nhau(r, it=1):
    return " ".join(map(str, r.sample(range(1, 41), r.randint(it, 12))))


def _la_ma(n):
    kq = ""
    for gia, chu in zip((1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1), "M CM D CD C XC L XL X IX V IV I".split()):
        kq += chu * (n // gia)
        n %= gia
    return kq


# ---------- Tính toán và rẽ nhánh ----------

_them(1, 1, "Thể tích hình cầu",
      "Biết diện tích mặt cầu S = 4πR². Tính thể tích hình cầu V = 4/3 · πR³.",
      "Một số thực S > 0.",
      "Thể tích V, 4 chữ số sau dấu chấm.",
      [("256.128", "385.4423")],
      [],
      lambda r: f"{r.uniform(1, 999):.2f}", loi_giai=r'''
import math
S = float(input())
R = math.sqrt(S / (4 * math.pi))
print(f"{4 / 3 * math.pi * R ** 3:.4f}")
''')

_them(2, 1, "Khoảng cách hai điểm",
      "Cho toạ độ hai điểm A và B trên mặt phẳng. Tính độ dài đoạn AB.",
      "Dòng 1: xA yA. Dòng 2: xB yB (số thực).",
      "Độ dài AB, 4 chữ số sau dấu chấm.",
      [("3.2 -1.4\n-5.7 6.1", "11.6387")],
      [],
      lambda r: "\n".join(f"{r.uniform(-50, 50):.1f} {r.uniform(-50, 50):.1f}" for _ in range(2)), loi_giai=r'''
xa, ya = map(float, input().split())
xb, yb = map(float, input().split())
print(f"{((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5:.4f}")
''')

_them(3, 1, "Điểm và đường tròn",
      "Cho đường tròn tâm C bán kính R và điểm M. Cho biết M nằm trong, nằm trên hay nằm ngoài đường tròn.",
      "Dòng 1: xC yC. Dòng 2: R. Dòng 3: xM yM (số thực).",
      "TRONG nếu M ở trong, TREN nếu ở trên (sai số 0.000001), NGOAI nếu ở ngoài.",
      [("0.5 4.3\n7.4\n3.2 6.5", "TRONG")],
      ["0 0\n5\n3 4", "1 1\n13\n6 13"],
      lambda r: f"{r.randint(-5, 5)} {r.randint(-5, 5)}\n{r.randint(1, 9)}.5\n{r.randint(-9, 9)} {r.randint(-9, 9)}", loi_giai=r'''
xc, yc = map(float, input().split())
R = float(input())
xm, ym = map(float, input().split())
d = ((xm - xc) ** 2 + (ym - yc) ** 2) ** 0.5
if abs(d - R) < 1e-6:
    print("TREN")
elif d < R:
    print("TRONG")
else:
    print("NGOAI")
''')

_them(4, 1, "Loại tam giác và diện tích",
      "Cho ba số nguyên dương. Kiểm tra chúng có phải ba cạnh của một tam giác (tổng hai cạnh bất kỳ lớn hơn cạnh còn lại). Nếu phải, cho biết loại tam giác và tính diện tích bằng công thức Heron S = √(p(p−a)(p−b)(p−c)), p là nửa chu vi.",
      "Ba số nguyên dương a b c.",
      "KHONG nếu không phải tam giác. Ngược lại, dòng 1 là loại: DEU (ba cạnh bằng nhau), CAN (hai cạnh bằng nhau), VUONG hoặc THUONG; dòng 2 là diện tích, 4 chữ số sau dấu chấm.",
      [("3 4 5", "VUONG\n6.0000"), ("1 2 3", "KHONG")],
      ["7 7 7", "5 5 8", "13 5 12"],
      lambda r: _so(r, 3, 3, 12), loi_giai=r'''
a, b, c = sorted(map(int, input().split()))
if a + b <= c:
    print("KHONG")
else:
    if a == c:
        print("DEU")
    elif a == b or b == c:
        print("CAN")
    elif a * a + b * b == c * c:
        print("VUONG")
    else:
        print("THUONG")
    p = (a + b + c) / 2
    print(f"{(p * (p - a) * (p - b) * (p - c)) ** 0.5:.4f}")
''')

_them(6, 1, "Xếp ba số tăng dần",
      "In ba số nguyên theo thứ tự tăng dần. Thử chỉ dùng lệnh if và nhiều nhất một biến phụ.",
      "Ba số nguyên a b c.",
      "Ba số tăng dần trên một dòng.",
      [("5 3 4", "3 4 5")],
      ["2 1 2"],
      lambda r: _so(r, 3, -99, 99), loi_giai=r'''
a, b, c = map(int, input().split())
if a > b:
    a, b = b, a
if b > c:
    b, c = c, b
if a > b:
    a, b = b, a
print(a, b, c)
''')

_them(7, 1, "Phương trình bậc nhất",
      "Giải phương trình ax + b = 0, xét mọi trường hợp.",
      "Hai số nguyên a b.",
      "Nghiệm x (4 chữ số sau dấu chấm), hoặc VO NGHIEM, hoặc VO SO NGHIEM.",
      [("4 -3", "0.7500")],
      ["0 5", "0 0", "3 0"],
      lambda r: _so(r, 2, -20, 20), loi_giai=r'''
a, b = map(int, input().split())
if a != 0:
    print(f"{-b / a:.4f}")
elif b == 0:
    print("VO SO NGHIEM")
else:
    print("VO NGHIEM")
''')

_them(8, 1, "Phương trình bậc hai",
      "Giải phương trình ax² + bx + c = 0 trên tập số thực, xét mọi trường hợp kể cả a = 0.",
      "Ba số nguyên a b c.",
      "Các nghiệm khác nhau theo thứ tự tăng dần trên một dòng (4 chữ số sau dấu chấm), hoặc VO NGHIEM, hoặc VO SO NGHIEM.",
      [("2 1 -4", "-1.6861 1.1861"), ("1 2 1", "-1.0000")],
      ["1 1 1", "0 2 -5", "0 0 3", "0 0 0", "-1 0 4"],
      lambda r: _so(r, 3, -9, 9), loi_giai=r'''
a, b, c = map(int, input().split())
if a == 0:
    if b != 0:
        print(f"{-c / b:.4f}")
    else:
        print("VO SO NGHIEM" if c == 0 else "VO NGHIEM")
else:
    delta = b * b - 4 * a * c
    if delta < 0:
        print("VO NGHIEM")
    elif delta == 0:
        print(f"{-b / (2 * a):.4f}")
    else:
        x1 = (-b - delta ** 0.5) / (2 * a)
        x2 = (-b + delta ** 0.5) / (2 * a)
        print(f"{min(x1, x2):.4f} {max(x1, x2):.4f}")
''')

_them(10, 1, "Kiểm tra số SIN của Canada",
      "Số SIN có 9 chữ số, chữ số cuối là số kiểm tra. Đánh số vị trí từ phải sang trái bắt đầu từ 1. Lấy các chữ số ở vị trí chẵn nhân đôi, nếu được số có hai chữ số thì cộng hai chữ số đó lại. Số SIN hợp lệ khi tổng các kết quả đó và các chữ số ở vị trí lẻ (kể cả số kiểm tra) chia hết cho 10.",
      "Một số có đúng 9 chữ số.",
      "YES nếu hợp lệ, NO nếu không.",
      [("193456787", "YES"), ("193456788", "NO")],
      [],
      lambda r: (lambda s: s + r.choice([str(-sum(sum(divmod(int(c) * (2 - i % 2), 10)) for i, c in enumerate(reversed(s))) % 10), str(r.randint(0, 9))]))(str(r.randint(10 ** 7, 10 ** 8 - 1))), loi_giai=r'''
s = input().strip()
tong = 0
for i, c in enumerate(reversed(s), 1):
    x = int(c)
    if i % 2 == 0:
        x *= 2
        if x > 9:
            x -= 9                      # cộng hai chữ số của 10..18 cũng là trừ 9
    tong += x
print("YES" if tong % 10 == 0 else "NO")
''')

_them(12, 1, "Hệ hai phương trình hai ẩn",
      "Giải hệ a₁x + b₁y = c₁ và a₂x + b₂y = c₂ bằng công thức Cramer, xét mọi trường hợp.",
      "Dòng 1: a₁ b₁ c₁. Dòng 2: a₂ b₂ c₂ (số nguyên).",
      "x và y trên một dòng (4 chữ số sau dấu chấm), hoặc VO NGHIEM, hoặc VO SO NGHIEM.",
      [("1 2 3\n4 5 6", "-1.0000 2.0000")],
      ["1 2 3\n2 4 6", "1 2 3\n2 4 7", "0 0 1\n0 0 0", "0 0 0\n1 1 1"],
      lambda r: _so(r, 3, -9, 9) + "\n" + _so(r, 3, -9, 9), loi_giai=r'''
a1, b1, c1 = map(int, input().split())
a2, b2, c2 = map(int, input().split())
D = a1 * b2 - a2 * b1
Dx = c1 * b2 - c2 * b1
Dy = a1 * c2 - a2 * c1
if D != 0:
    print(f"{Dx / D:.4f} {Dy / D:.4f}")
elif Dx != 0 or Dy != 0:
    print("VO NGHIEM")
elif a1 == b1 == a2 == b2 == 0 and (c1 != 0 or c2 != 0):
    print("VO NGHIEM")
else:
    print("VO SO NGHIEM")
''')

_them(13, 1, "Ngày hợp lệ và thứ trong tuần",
      "Kiểm tra một ngày dương lịch có tồn tại không, rồi tính ngày đó là thứ mấy. Năm nhuận chia hết cho 4 nhưng không chia hết cho 100, hoặc chia hết cho 400. Có thể dùng công thức Zeller: a = (14 − tháng) / 12, y = năm − a, m = tháng + 12a − 2, thứ = (ngày + y + y/4 − y/100 + y/400 + 31m/12) mod 7 với phép chia nguyên.",
      "Ba số nguyên: ngày, tháng, năm (năm từ 1583 trở đi).",
      "KHONG HOP LE nếu ngày không tồn tại; ngược lại in số từ 0 đến 6, trong đó 0 là Chủ nhật, 1 là thứ Hai, …, 6 là thứ Bảy.",
      [("19 5 2014", "1"), ("29 2 2001", "KHONG HOP LE")],
      ["29 2 1900", "29 2 2000", "31 4 2020", "1 13 2020", "0 1 2020"],
      lambda r: f"{r.randint(1, 31)} {r.randint(1, 12)} {r.randint(1583, 2100)}", loi_giai=r'''
d, m, y = map(int, input().split())
nhuan = y % 4 == 0 and y % 100 != 0 or y % 400 == 0
so_ngay = [31, 29 if nhuan else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
if m < 1 or m > 12 or d < 1 or d > so_ngay[m - 1]:
    print("KHONG HOP LE")
else:
    a = (14 - m) // 12
    y -= a
    m += 12 * a - 2
    print((d + y + y // 4 - y // 100 + y // 400 + 31 * m // 12) % 7)
''')

_them(14, 1, "Ngày mai và hôm qua",
      "Cho một ngày hợp lệ. Tìm ngày kế tiếp và ngày liền trước, nhớ xét cuối tháng, cuối năm và năm nhuận.",
      "Ba số nguyên: ngày, tháng, năm.",
      "Dòng 1 là ngày mai, dòng 2 là hôm qua, dạng dd/mm/yyyy (đủ hai chữ số cho ngày và tháng).",
      [("28 2 2000", "29/02/2000\n27/02/2000"), ("1 1 2001", "02/01/2001\n31/12/2000")],
      ["31 12 1999", "1 3 1900", "1 3 2024", "30 4 2023"],
      lambda r: f"{r.choice([1, 28, r.randint(2, 27)])} {r.randint(1, 12)} {r.randint(1600, 2100)}", loi_giai=r'''
d, m, y = map(int, input().split())

def so_ngay(m, y):
    if m == 2:
        return 29 if y % 4 == 0 and y % 100 != 0 or y % 400 == 0 else 28
    return 30 if m in (4, 6, 9, 11) else 31

d1, m1, y1 = d + 1, m, y
if d1 > so_ngay(m, y):
    d1, m1 = 1, m + 1
    if m1 > 12:
        m1, y1 = 1, y + 1
d2, m2, y2 = d - 1, m, y
if d2 == 0:
    m2 -= 1
    if m2 == 0:
        m2, y2 = 12, y - 1
    d2 = so_ngay(m2, y2)
print(f"{d1:02d}/{m1:02d}/{y1}")
print(f"{d2:02d}/{m2:02d}/{y2}")
''')

_them(15, 1, "Ngày thứ mấy trong năm",
      "Cho một ngày hợp lệ. Tính xem đó là ngày thứ bao nhiêu kể từ đầu năm (1 tháng 1 là ngày thứ 1).",
      "Ba số nguyên: ngày, tháng, năm.",
      "Một số nguyên.",
      [("4 4 2000", "95")],
      ["31 12 2024", "31 12 2023", "1 3 1900"],
      lambda r: f"{r.randint(1, 28)} {r.randint(1, 12)} {r.randint(1600, 2100)}", loi_giai=r'''
d, m, y = map(int, input().split())
nhuan = y % 4 == 0 and y % 100 != 0 or y % 400 == 0
so_ngay = [31, 29 if nhuan else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
print(sum(so_ngay[:m - 1]) + d)
''')

_them(18, 1, "Đổi giờ ra tuần, ngày, giờ",
      "Đổi một số giờ thành số tuần, số ngày và số giờ còn lại.",
      "Một số nguyên không âm.",
      "Ba số nguyên trên một dòng: tuần, ngày (0–6), giờ (0–23).",
      [("1000", "5 6 16")],
      ["0", "168"],
      lambda r: str(r.randint(1, 99999)), loi_giai=r'''
h = int(input())
print(h // 168, h % 168 // 24, h % 24)
''')

_them(19, 1, "Khoảng thời gian",
      "Cho hai thời điểm trong cùng một ngày, thời điểm nào sớm hơn cũng được. Tính khoảng thời gian giữa chúng.",
      "Hai dòng, mỗi dòng ba số nguyên: giờ phút giây.",
      "Ba số nguyên: giờ phút giây.",
      [("3 28 47\n5 40 12", "2 11 25")],
      ["9 0 0\n8 59 59", "7 7 7\n7 7 7"],
      lambda r: "\n".join(f"{r.randint(0, 23)} {r.randint(0, 59)} {r.randint(0, 59)}" for _ in range(2)), loi_giai=r'''
h1, m1, s1 = map(int, input().split())
h2, m2, s2 = map(int, input().split())
t = abs((h2 - h1) * 3600 + (m2 - m1) * 60 + s2 - s1)
print(t // 3600, t % 3600 // 60, t % 60)
''')

_them(20, 1, "Tiền điện theo bậc",
      "Tính tiền điện theo bậc: 100 kW đầu giá 500đ/kW, từ kW 101 đến 250 giá 800đ, từ kW 251 đến 350 giá 1000đ, phần trên 350 giá 1500đ.",
      "Số kW đã dùng, nguyên không âm.",
      "Số tiền phải trả.",
      [("4321", "6226500")],
      ["0", "100", "250", "351"],
      lambda r: str(r.randint(1, 600)), loi_giai=r'''
kw = int(input())
tien = kw * 500
if kw > 100:
    tien += (kw - 100) * 300
if kw > 250:
    tien += (kw - 250) * 200
if kw > 350:
    tien += (kw - 350) * 500
print(tien)
''')

_them(21, 1, "Xét tuyển",
      "Thí sinh đậu khi điểm tổng kết không thấp hơn điểm chuẩn và không môn nào bị điểm 0. Điểm tổng kết gồm ba môn cộng điểm ưu tiên: khu vực A được 2, B được 1, C được 0.5, X không được cộng; đối tượng 1 được 2.5, 2 được 1.5, 3 được 1, 0 không được cộng.",
      "Dòng 1: điểm chuẩn. Dòng 2: ba điểm thi. Dòng 3: khu vực (A, B, C, X) và đối tượng (0–3).",
      "DAU hoặc ROT, theo sau là điểm tổng kết (2 chữ số sau dấu chấm).",
      [("15.5\n4.5 3.4 3.6\nB 1", "ROT 15.00")],
      ["10\n10 9 0\nA 1", "20\n6 6 5.5\nC 3", "18\n5 6 6\nX 3"],
      lambda r: f"{r.randint(24, 50) / 2}\n" + " ".join(str(r.randint(4, 20) / 2) for _ in range(3)) + f"\n{r.choice('ABCX')} {r.randint(0, 3)}", loi_giai=r'''
chuan = float(input())
mon = list(map(float, input().split()))
khu_vuc, doi_tuong = input().split()
tong = sum(mon) + {"A": 2, "B": 1, "C": 0.5, "X": 0}[khu_vuc]
tong += [0, 2.5, 1.5, 1][int(doi_tuong)]
dau = tong >= chuan - 1e-9 and 0 not in mon
print("DAU" if dau else "ROT", f"{tong:.2f}")
''')


# ---------- Vòng lặp và số học ----------

_them(22, 2, "Liệt kê ước số",
      "Liệt kê, đếm và tính tổng các ước số dương của n.",
      "Số nguyên dương n (≤ 100000).",
      "Dòng 1: các ước số tăng dần. Dòng 2: số lượng ước và tổng của chúng.",
      [("1966", "1 2 983 1966\n4 2952")],
      ["1", "97"],
      lambda r: str(r.randint(2, 5000)), loi_giai=r'''
n = int(input())
uoc = [i for i in range(1, n + 1) if n % i == 0]
print(*uoc)
print(len(uoc), sum(uoc))
''')

_them(23, 2, "Số hoàn hảo",
      "Số hoàn hảo bằng tổng các ước số thực sự của nó, ví dụ 28 = 14 + 7 + 4 + 2 + 1. Tìm mọi số hoàn hảo nhỏ hơn n.",
      "Số nguyên n (7 ≤ n ≤ 10000).",
      "Các số hoàn hảo tăng dần trên một dòng.",
      [("10000", "6 28 496 8128")],
      ["28", "29", "7"],
      lambda r: str(r.randint(7, 3000)), loi_giai=r'''
n = int(input())
tong = [0] * n
for i in range(1, n):
    for j in range(2 * i, n, i):
        tong[j] += i                    # i là ước thực sự của j
print(*[x for x in range(2, n) if tong[x] == x])
''')

_them(24, 2, "Các chữ số của một số",
      "Cho số tự nhiên n. Tìm số chữ số, chữ số cuối, chữ số đầu, tổng các chữ số và số viết ngược của n.",
      "Số nguyên n (0 ≤ n ≤ 10¹⁸).",
      "Năm dòng theo thứ tự trên. Số viết ngược bỏ các số 0 ở đầu.",
      [("43210", "5\n0\n4\n10\n1234")],
      ["0", "1000"],
      lambda r: str(r.randint(1, 10 ** r.randint(1, 15))), loi_giai=r'''
n = int(input())
cuoi = n % 10
dem = tong = nguoc = 0
while True:
    chu_so = n % 10
    dem += 1
    tong += chu_so
    nguoc = nguoc * 10 + chu_so
    n //= 10
    if n == 0:
        break
print(dem, cuoi, chu_so, tong, nguoc, sep="\n")
''')

_them(25, 2, "Ước chung lớn nhất, bội chung nhỏ nhất",
      "Tính ước số chung lớn nhất và bội số chung nhỏ nhất của hai số nguyên dương.",
      "Hai số nguyên dương a b (≤ 10⁹).",
      "Hai số trên một dòng: ước chung lớn nhất rồi bội chung nhỏ nhất.",
      [("12 8", "4 24")],
      ["7 7", "1000000000 999999999"],
      lambda r: (lambda k: f"{k * r.randint(1, 50)} {k * r.randint(1, 50)}")(r.randint(1, 30)), loi_giai=r'''
a, b = map(int, input().split())
x, y = a, b
while y:
    x, y = y, x % y
print(x, a * b // x)
''')

_them(26, 2, "Rút gọn phân số",
      "Rút gọn một phân số. Dấu trừ, nếu có, đặt ở tử số; mẫu số bằng 1 thì chỉ in tử số.",
      "Hai số nguyên khác 0: tử số và mẫu số.",
      "Phân số dạng tử/mẫu, hoặc một số nguyên.",
      [("-3 -15", "1/5"), ("8 -2", "-4")],
      ["7 -21"],
      lambda r: (lambda k: f"{k * r.choice([-1, 1]) * r.randint(1, 12)} {k * r.choice([-1, 1]) * r.randint(1, 12)}")(r.randint(1, 9)), loi_giai=r'''
tu, mau = map(int, input().split())
a, b = abs(tu), abs(mau)
while b:
    a, b = b, a % b
tu //= a
mau //= a
if mau < 0:
    tu, mau = -tu, -mau
print(tu if mau == 1 else f"{tu}/{mau}")
''')

_them(27, 2, "Phân tích thừa số nguyên tố",
      "Phân tích số nguyên n > 1 thành tích các thừa số nguyên tố.",
      "Số nguyên n (2 ≤ n ≤ 10⁶).",
      "Các thừa số tăng dần, cách nhau bởi dấu * có dấu cách hai bên.",
      [("12345", "3 * 5 * 823")],
      ["2", "1024", "999983"],
      lambda r: str(r.randint(2, 99999)), loi_giai=r'''
n = int(input())
thua_so = []
i = 2
while i * i <= n:
    while n % i == 0:
        thua_so.append(i)
        n //= i
    i += 1
if n > 1:
    thua_so.append(n)
print(" * ".join(map(str, thua_so)))
''')

_them(30, 2, "Lãi kép từng năm",
      "Gửi p đồng với lãi suất năm r (0.027 nghĩa là 2.7%), lãi nhập vào vốn cuối mỗi năm. In vốn tích luỹ sau từng năm.",
      "Ba số r p n trên một dòng (n nguyên, 1 ≤ n ≤ 30).",
      "n dòng, mỗi dòng là số năm và số vốn (4 chữ số sau dấu chấm).",
      [("0.027 15000 3", "1 15405.0000\n2 15820.9350\n3 16248.1002")],
      [],
      lambda r: f"{r.randint(1, 90) / 1000} {r.randint(1, 99) * 100} {r.randint(1, 8)}", loi_giai=r'''
r, p, n = input().split()
r, von = float(r), float(p)
for nam in range(1, int(n) + 1):
    von *= 1 + r
    print(nam, f"{von:.4f}")
''')

_them(32, 2, "Dãy mưa đá Collatz",
      "Từ số n, nếu n chẵn thì chia đôi, nếu n lẻ thì thay bằng 3n + 1, lặp tới khi được 1. In cả dãy.",
      "Số nguyên dương n.",
      "Dòng 1: dãy số từ n đến 1. Dòng 2: số phần tử của dãy.",
      [("15", "15 46 23 70 35 106 53 160 80 40 20 10 5 16 8 4 2 1\n18")],
      ["1", "27"],
      lambda r: str(r.randint(2, 300)), loi_giai=r'''
n = int(input())
day = [n]
while n != 1:
    n = n // 2 if n % 2 == 0 else 3 * n + 1
    day.append(n)
print(*day)
print(len(day))
''')

_them(33, 2, "Số Armstrong",
      "Số có k chữ số là số Armstrong nếu tổng luỹ thừa bậc k của các chữ số bằng chính nó, ví dụ 153 = 1³ + 5³ + 3³. Tìm các số Armstrong trong đoạn [a, b].",
      "Hai số nguyên a b (1 ≤ a ≤ b ≤ 20000).",
      "Các số tìm được tăng dần trên một dòng, hoặc KHONG CO.",
      [("100 9999", "153 370 371 407 1634 8208 9474")],
      ["10 99", "1 200"],
      lambda r: (lambda a: f"{a} {a + r.randint(50, 900)}")(r.randint(1, 1500)), loi_giai=r'''
a, b = map(int, input().split())
kq = []
for n in range(a, b + 1):
    s = str(n)
    if sum(int(c) ** len(s) for c in s) == n:
        kq.append(n)
if kq:
    print(*kq)
else:
    print("KHONG CO")
''')

_them(35, 2, "Số nguyên tố gần nhất",
      "Kiểm tra n có phải số nguyên tố. Nếu không, tìm số nguyên tố lớn nhất nhỏ hơn n. Chỉ cần thử chia tới √n.",
      "Số nguyên n (3 ≤ n ≤ 10⁹).",
      "YES nếu n là số nguyên tố; ngược lại in NO rồi tới số nguyên tố tìm được, trên cùng một dòng.",
      [("822", "NO 821"), ("7", "YES")],
      ["4", "1000000000", "25"],
      lambda r: str(r.randint(3, 99999)), loi_giai=r'''
def nguyen_to(n):
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return n > 1

n = int(input())
if nguyen_to(n):
    print("YES")
else:
    m = n - 1
    while not nguyen_to(m):
        m -= 1
    print("NO", m)
''')

_them(36, 2, "n số nguyên tố đầu tiên",
      "In ra n số nguyên tố đầu tiên.",
      "Số nguyên n (1 ≤ n ≤ 500).",
      "Các số nguyên tố tăng dần trên một dòng.",
      [("15", "2 3 5 7 11 13 17 19 23 29 31 37 41 43 47")],
      ["1"],
      lambda r: str(r.randint(2, 120)), loi_giai=r'''
n = int(input())
nt = []
x = 2
while len(nt) < n:
    if all(x % p for p in nt if p * p <= x):
        nt.append(x)
    x += 1
print(*nt)
''')

_them(37, 2, "Tổng liên tiếp nhỏ hơn n",
      "Tìm số nguyên dương m lớn nhất sao cho 1 + 2 + … + m < n.",
      "Số nguyên n (2 ≤ n ≤ 10⁹).",
      "Giá trị m.",
      [("22", "6")],
      ["2", "21", "1000000000"],
      lambda r: str(r.randint(2, 9999)), loi_giai=r'''
n = int(input())
m = tong = 0
while tong + m + 1 < n:
    m += 1
    tong += m
print(m)
''')

_them(38, 2, "Đổi tiền",
      "Đổi n nghìn đồng ra các tờ 1, 2 và 5 nghìn sao cho số tờ 2 nghìn chiếm hơn một nửa tổng số tờ. Tìm tổng số tờ ít nhất.",
      "Số nguyên n (6 ≤ n ≤ 500).",
      "Tổng số tờ ít nhất.",
      [("137", "40")],
      ["6", "7"],
      lambda r: str(r.randint(6, 300)), loi_giai=r'''
n = int(input())
it_nhat = n
for nam in range(n // 5 + 1):
    for hai in range((n - 5 * nam) // 2 + 1):
        so_to = nam + hai + (n - 5 * nam - 2 * hai)
        if 2 * hai > so_to and so_to < it_nhat:
            it_nhat = so_to
print(it_nhat)
''')

_them(40, 2, "Trăm trâu trăm cỏ",
      "Bài toán cổ: n con trâu ăn n bó cỏ; trâu đứng ăn năm bó, trâu nằm ăn ba bó, ba con trâu già ăn chung một bó. Mỗi loại có ít nhất một con. Tìm mọi cách chia.",
      "Số nguyên n (1 ≤ n ≤ 300).",
      "Mỗi cách một dòng: số trâu đứng, trâu nằm, trâu già, xếp tăng theo số trâu đứng; hoặc KHONG CO.",
      [("100", "4 18 78\n8 11 81\n12 4 84")],
      ["5"],
      lambda r: str(r.randint(10, 200)), loi_giai=r'''
n = int(input())
co = False
for dung in range(1, n // 5 + 1):
    # 5d + 3m + g/3 = n và d + m + g = n nên 14d + 8m = 2n
    nam, du = divmod(n - 7 * dung, 4)
    gia = n - dung - nam
    if du == 0 and nam > 0 and gia > 0 and gia % 3 == 0:
        print(dung, nam, gia)
        co = True
if not co:
    print("KHONG CO")
''')

_them(42, 2, "Tổng ba số nguyên tố",
      "Theo giả thuyết Goldbach lẻ, mọi số nguyên tố n > 5 là tổng của ba số nguyên tố. Tìm cách viết n = p + q + r với p ≤ q ≤ r, p nhỏ nhất có thể rồi tới q nhỏ nhất có thể.",
      "Số nguyên tố n (7 ≤ n ≤ 10000).",
      "Ba số p q r trên một dòng.",
      [("997", "3 3 991"), ("11", "2 2 7")],
      [],
      lambda r: str(r.choice([7, 13, 17, 23, 29, 97, 101, 211, 307, 499, 601, 809, 1009, 2003, 7919])), loi_giai=r'''
def nguyen_to(n):
    return n > 1 and all(n % i for i in range(2, int(n ** 0.5) + 1))

n = int(input())
nt = [p for p in range(2, n) if nguyen_to(p)]
tap = set(nt)
print(*next((p, q, n - p - q) for p in nt for q in nt if q >= p and n - p - q >= q and n - p - q in tap))
''')

_them(43, 2, "Số Fibonacci thứ n",
      "Dãy Fibonacci bắt đầu bằng 1, 1, từ số thứ ba trở đi bằng tổng hai số liền trước. Tính số thứ n bằng vòng lặp, không dùng đệ quy.",
      "Số nguyên n (1 ≤ n ≤ 90).",
      "Số Fibonacci thứ n.",
      [("24", "46368")],
      ["1", "2", "90"],
      lambda r: str(r.randint(3, 89)), loi_giai=r'''
n = int(input())
a, b = 0, 1
for _ in range(n):
    a, b = b, a + b
print(a)
''')

_them(44, 2, "Tam giác sao đặc và rỗng",
      "Dùng vòng lặp lồng nhau in hai tam giác cân có chiều cao n: tam giác đặc rồi tới tam giác rỗng.",
      "Số nguyên n (1 ≤ n ≤ 20).",
      "Hàng thứ i có n − i dấu cách rồi tới 2i − 1 ký tự. Tam giác rỗng chỉ giữ hai cạnh bên và cạnh đáy. Bài này so cả dấu cách đầu dòng.",
      [("4", "   *\n  ***\n *****\n*******\n   *\n  * *\n *   *\n*******")],
      ["1", "2"],
      lambda r: str(r.randint(3, 12)), khoang_trang=True, loi_giai=r'''
n = int(input())
for i in range(1, n + 1):
    print(" " * (n - i) + "*" * (2 * i - 1))
for i in range(1, n + 1):
    if i == 1 or i == n:
        print(" " * (n - i) + "*" * (2 * i - 1))
    else:
        print(" " * (n - i) + "*" + " " * (2 * i - 3) + "*")
''')

_them(45, 2, "Hai tam giác số đối đỉnh",
      "Xét lưới 2n − 1 hàng, 2n − 1 cột, cột thứ j chứa số j. Chỉ in các số thuộc hai tam giác nằm ở bên trái và bên phải, đỉnh chạm nhau ở giữa lưới.",
      "Số nguyên n (1 ≤ n ≤ 5).",
      "2n − 1 hàng. Các cột cách nhau một dấu cách, ô không thuộc tam giác nào thì để một dấu cách. Bài này so cả dấu cách trong hàng.",
      [("3", "1       5\n1 2   4 5\n1 2 3 4 5\n1 2   4 5\n1       5")],
      ["1", "5"],
      lambda r: str(r.randint(2, 5)), khoang_trang=True, loi_giai=r'''
n = int(input())
m = 2 * n - 1
for i in range(1, m + 1):
    k = min(i, m + 1 - i)
    print(" ".join(str(j) if j <= k or j > m - k else " " for j in range(1, m + 1)))
''')

_them(47, 2, "Tổng theo tính chẵn lẻ",
      "Nếu n chẵn tính 2 + 4 + 6 + … + n; nếu n lẻ tính 1 + 2 + 3 + … + n.",
      "Số nguyên dương n (≤ 10⁶).",
      "Tổng S.",
      [("120", "3660")],
      ["1", "2"],
      lambda r: str(r.randint(3, 9999)), loi_giai=r'''
n = int(input())
s = 0
for i in range(2 - n % 2, n + 1, 1 if n % 2 else 2):
    s += i
print(s)
''')

_them(48, 2, "Ước lẻ và luỹ thừa của 2",
      "Tìm ước số lẻ lớn nhất của n và ước số lớn nhất của n là luỹ thừa của 2.",
      "Số nguyên dương n.",
      "Hai số trên một dòng, theo thứ tự trên.",
      [("384", "3 128")],
      ["1", "1024", "77"],
      lambda r: str(r.randint(1, 99) * 2 ** r.randint(0, 9)), loi_giai=r'''
n = int(input())
mu = 1
while n % 2 == 0:
    n //= 2
    mu *= 2
print(n, mu)
''')

_them(49, 2, "Căn số liên tục",
      "Cho x₁ = √1 và xₖ là căn bậc k + 1 của (k + xₖ₋₁). Ví dụ x₂ = ∛(2 + √1). Tính xₙ.",
      "Số nguyên n (1 ≤ n ≤ 50).",
      "Giá trị xₙ, 4 chữ số sau dấu chấm.",
      [("10", "1.2462")],
      ["1", "2"],
      lambda r: str(r.randint(3, 50)), loi_giai=r'''
n = int(input())
x = 0
for k in range(1, n + 1):
    x = (k + x) ** (1 / (k + 1))
print(f"{x:.4f}")
''')

_them(50, 2, "Phân số liên tục",
      "Mỗi phân số s/t với 0 < s < t viết được thành 1/(b₁ + 1/(b₂ + … + 1/bₖ)). Chia t cho s được thương b₁ và dư r, rồi làm tiếp với r/s cho tới khi dư bằng 0.",
      "Hai số nguyên s t (0 < s < t).",
      "Các số b₁ b₂ … bₖ trên một dòng.",
      [("123 1234", "10 30 1 3")],
      ["1 7"],
      lambda r: (lambda s: f"{s} {s + r.randint(1, 999)}")(r.randint(1, 500)), loi_giai=r'''
s, t = map(int, input().split())
b = []
while s:
    b.append(t // s)
    s, t = t % s, s
print(*b)
''')

_them(53, 2, "Tính sin bằng chuỗi Taylor",
      "Tính sin(x) = x − x³/3! + x⁵/5! − … mà không gọi hàm sin có sẵn. Dừng khi số hạng nhỏ hơn 0.000001.",
      "Số thực x tính bằng radian (−6 ≤ x ≤ 6).",
      "sin(x), 4 chữ số sau dấu chấm.",
      [("2.7", "0.4274")],
      ["0", "-6"],
      lambda r: f"{r.uniform(-6, 6):.2f}", loi_giai=r'''
x = float(input())
so_hang, tong, k = x, 0, 1
while abs(so_hang) > 1e-9:
    tong += so_hang
    so_hang *= -x * x / ((k + 1) * (k + 2))
    k += 2
print(f"{tong:.4f}")
''')

_them(54, 2, "Tổ hợp chập k của n",
      "Tính số cách chọn k phần tử từ n phần tử bằng vòng lặp. Trong C, n! với n lớn sẽ tràn số, hãy nhân và chia xen kẽ.",
      "Hai số nguyên n k (0 ≤ k ≤ n ≤ 50).",
      "Giá trị C(n, k).",
      [("20 5", "15504")],
      ["7 0", "9 9", "50 25"],
      lambda r: (lambda n: f"{n} {r.randint(0, n)}")(r.randint(1, 50)), loi_giai=r'''
n, k = map(int, input().split())
kq = 1
for i in range(1, k + 1):
    kq = kq * (n - k + i) // i
print(kq)
''')

_them(55, 2, "Căn bậc hai kiểu Babylon",
      "Tính căn bậc hai của x: đặt y = 1, thay y bằng trung bình cộng của y và x/y, lặp tới khi y gần như không đổi.",
      "Số nguyên dương x (≤ 10⁹).",
      "Căn bậc hai của x, 4 chữ số sau dấu chấm.",
      [("7", "2.6458")],
      ["1", "1000000000"],
      lambda r: str(r.randint(2, 9999)), loi_giai=r'''
x = int(input())
y = 1.0
while abs(y * y - x) > 1e-9 * x:
    y = (y + x / y) / 2
print(f"{y:.4f}")
''')

_them(56, 2, "Số nguyên ở hệ 2 và hệ 16",
      "In dạng nhị phân 32 bit và dạng thập lục phân của một số nguyên có dấu. Số âm lưu ở dạng bù 2, tức là 2³² + n.",
      "Số nguyên n vừa kiểu int 32 bit.",
      "Dòng 1: 32 bit chia thành bốn nhóm 8 bit cách nhau một dấu cách. Dòng 2: đúng 8 chữ số thập lục phân viết hoa.",
      [("-5678", "11111111 11111111 11101001 11010010\nFFFFE9D2")],
      ["0", "-1", "2147483647"],
      lambda r: str(r.randint(-10 ** 9, 10 ** 9)), loi_giai=r'''
n = int(input()) % 2 ** 32
bit = ""
for _ in range(32):
    bit = str(n % 2) + bit
    n //= 2
print(*[bit[i:i + 8] for i in range(0, 32, 8)])
print("".join("0123456789ABCDEF"[int(bit[i:i + 4], 2)] for i in range(0, 32, 4)))
''')

_them(57, 2, "Bit chẵn lẻ",
      "Bit parity chẵn thêm vào dữ liệu để tổng số bit 1, kể cả bit parity, là số chẵn. Tìm bit parity chẵn của n.",
      "Số nguyên không âm n.",
      "0 hoặc 1.",
      [("13579", "1")],
      ["0", "255"],
      lambda r: str(r.randint(1, 10 ** 9)), loi_giai=r'''
n = int(input())
parity = 0
while n:
    parity ^= n & 1
    n >>= 1
print(parity)
''')


# ---------- Mảng ----------

_them(58, 3, "Sàng số nguyên tố",
      "Dùng sàng Eratosthenes: viết các số từ 2 trở đi, giữ số nhỏ nhất chưa bị gạch rồi gạch mọi bội khác của nó, lặp lại. In các số nguyên tố nhỏ hơn n.",
      "Số nguyên n (3 ≤ n ≤ 10000).",
      "Các số nguyên tố tăng dần trên một dòng.",
      [("64", "2 3 5 7 11 13 17 19 23 29 31 37 41 43 47 53 59 61")],
      ["3", "11"],
      lambda r: str(r.randint(4, 900)), loi_giai=r'''
n = int(input())
con = [True] * n
for i in range(2, n):
    if con[i]:
        for j in range(i * i, n, i):
            con[j] = False
print(*[i for i in range(2, n) if con[i]])
''')

_them(59, 3, "Năm âm lịch: Can và Chi",
      "Tên năm âm lịch ghép một trong 10 Can (Giap At Binh Dinh Mau Ky Canh Tan Nham Quy) với một trong 12 Chi (Ti Suu Dan Mao Thin Ty Ngo Mui Than Dau Tuat Hoi); mỗi năm cả hai cùng tiến một bước. Năm 0 là Canh Than. Hãy lưu tên trong mảng.",
      "Năm dương lịch y (1 ≤ y ≤ 9999).",
      "Dòng 1: tên năm, không dấu. Dòng 2: năm dương lịch kế tiếp có cùng tên.",
      [("2000", "Canh Thin\n2060")],
      ["1984", "2025"],
      lambda r: str(r.randint(1, 3000)), loi_giai=r'''
can = "Canh Tan Nham Quy Giap At Binh Dinh Mau Ky".split()
chi = "Than Dau Tuat Hoi Ti Suu Dan Mao Thin Ty Ngo Mui".split()
y = int(input())
print(can[y % 10], chi[y % 12])
print(y + 60)
''')

_them(60, 3, "Trộn bài hoàn hảo",
      "Trộn hoàn hảo một mảng có số phần tử chẵn: chia đôi mảng rồi xếp xen kẽ, phần tử của nửa đầu đứng trước. In mảng sau một lần trộn và số lần trộn ít nhất (từ 1 trở lên) để mảng trở lại như ban đầu.",
      "Dòng 1: n chẵn (2 ≤ n ≤ 100). Dòng 2: n số nguyên.",
      "Dòng 1: mảng sau một lần trộn. Dòng 2: số lần trộn.",
      [("12\n-33 62 -12 34 -89 65 -3 -96 86 89 39 35", "-33 -3 62 -96 -12 86 34 89 -89 39 65 35\n10")],
      ["2\n5 9", "4\n1 1 1 1"],
      lambda r: (lambda n: f"{n}\n{_so(r, n, -99, 99)}")(2 * r.randint(2, 12)), loi_giai=r'''
def tron(a):
    n = len(a) // 2
    b = []
    for i in range(n):
        b += [a[i], a[n + i]]
    return b

n = int(input())
a = list(map(int, input().split()))
b = tron(a)
print(*b)
lan = 1
while b != a:
    b = tron(b)
    lan += 1
print(lan)
''')

_them(61, 3, "Tổng số dương và xoá theo chỉ số",
      "Tính tổng các số dương trong mảng, rồi xoá phần tử có chỉ số p (chỉ số đếm từ 0).",
      "Dòng 1: n (2 ≤ n ≤ 99). Dòng 2: n số nguyên. Dòng 3: p (0 ≤ p < n).",
      "Dòng 1: tổng các số dương của mảng ban đầu. Dòng 2: mảng sau khi xoá.",
      [("10\n69 -41 48 22 -34 100 -14 70 66 -29\n4", "375\n69 -41 48 22 100 -14 70 66 -29")],
      ["3\n-1 -2 -3\n0", "3\n1 2 3\n2"],
      lambda r: (lambda n: f"{n}\n{_so(r, n, -99, 99)}\n{r.randint(0, n - 1)}")(r.randint(2, 12)), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
p = int(input())
print(sum(x for x in a if x > 0))
for i in range(p, n - 1):
    a[i] = a[i + 1]
print(*a[:n - 1])
''')

_them(63, 3, "Đếm và nhân đôi phần tử lẻ",
      "Đếm các phần tử chia hết cho 4 và có chữ số tận cùng là 6 (không kể dấu). Sau đó thay mỗi phần tử lẻ bằng hai lần giá trị của nó.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Dòng 1: số phần tử đếm được. Dòng 2: mảng sau khi thay.",
      [("10\n70 -67 22 -87 34 16 -34 -58 76 -78", "2\n70 -134 22 -174 34 16 -34 -58 76 -78")],
      ["4\n-16 -36 -3 0"],
      lambda r: _day(r), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
print(sum(x % 4 == 0 and abs(x) % 10 == 6 for x in a))
for i in range(n):
    if a[i] % 2 != 0:
        a[i] *= 2
print(*a)
''')

_them(64, 3, "Luỹ thừa của 2 và xoá theo giá trị",
      "Đếm các phần tử là luỹ thừa của 2 (1, 2, 4, 8, …), rồi xoá mọi phần tử bằng x.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên. Dòng 3: x.",
      "Dòng 1: số luỹ thừa của 2. Dòng 2: mảng sau khi xoá, hoặc RONG nếu không còn phần tử nào.",
      [("10\n2 -5 4 7 9 -8 32 16 11 4\n4", "5\n2 -5 7 9 -8 32 16 11")],
      ["3\n0 0 0\n0", "3\n1 -2 3\n7"],
      lambda r: _day(r, 3, 12, -4, 17) + f"\n{r.randint(-4, 17)}", loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
x = int(input())
print(sum(v > 0 and v & (v - 1) == 0 for v in a))
con = [v for v in a if v != x]
if con:
    print(*con)
else:
    print("RONG")
''')

_them(65, 3, "Trung bình số âm lẻ và bỏ phần tử trùng",
      "Tính trung bình cộng các phần tử vừa âm vừa lẻ. Sau đó bỏ các phần tử trùng nhau, chỉ giữ lần xuất hiện đầu tiên.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Dòng 1: trung bình cộng (4 chữ số sau dấu chấm) hoặc KHONG CO. Dòng 2: mảng không còn phần tử trùng.",
      [("10\n2 2 -3 7 4 -5 4 9 -1 -1", "-2.5000\n2 -3 7 4 -5 9 -1")],
      ["3\n5 5 5"],
      lambda r: _day(r, 3, 14, -9, 9), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
am_le = [x for x in a if x < 0 and x % 2 != 0]
print(f"{sum(am_le) / len(am_le):.4f}" if am_le else "KHONG CO")
b = []
for x in a:
    if x not in b:
        b.append(x)
print(*b)
''')

_them(66, 3, "Lớn nhất, nhỏ nhất trong một vòng lặp",
      "Tìm phần tử lớn nhất và nhỏ nhất bằng một vòng lặp. Sau đó xoá các phần tử bằng giá trị lớn nhất, trừ phần tử lớn nhất gặp đầu tiên.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Dòng 1: lớn nhất rồi nhỏ nhất. Dòng 2: mảng sau khi xoá.",
      [("10\n21 1 -68 24 22 -76 -69 0 24 -84", "24 -84\n21 1 -68 24 22 -76 -69 0 -84")],
      ["1\n5", "4\n3 3 3 3"],
      lambda r: _day(r, 3, 14, -5, 5), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
lon = nho = a[0]
for x in a:
    if x > lon:
        lon = x
    if x < nho:
        nho = x
print(lon, nho)
b = []
for x in a:
    if x != lon or lon not in b:
        b.append(x)
print(*b)
''')

_them(67, 3, "Chẵn tăng, lẻ giảm, giữ vị trí",
      "Sắp xếp mảng sao cho vị trí đang chứa số chẵn vẫn chứa số chẵn nhưng các số chẵn tăng dần, vị trí đang chứa số lẻ vẫn chứa số lẻ nhưng các số lẻ giảm dần.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Mảng sau khi sắp xếp.",
      [("10\n72 -8 45 -97 77 25 -86 86 -2 60", "-86 -8 77 45 25 -97 -2 60 72 86")],
      ["3\n5 1 3"],
      lambda r: _day(r, 4, 14), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
chan = sorted(x for x in a if x % 2 == 0)
le = sorted((x for x in a if x % 2 != 0), reverse=True)
i = j = 0
for k in range(n):
    if a[k] % 2 == 0:
        a[k] = chan[i]
        i += 1
    else:
        a[k] = le[j]
        j += 1
print(*a)
''')

_them(69, 3, "Đoạn tăng dài nhất",
      "Tìm đoạn liên tiếp dài nhất mà mỗi phần tử lớn hơn hẳn phần tử đứng trước. Nếu có nhiều đoạn dài bằng nhau, lấy đoạn đầu tiên.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Các phần tử của đoạn tìm được.",
      [("10\n-53 -32 23 78 61 -1 95 83 -55 -7", "-53 -32 23 78")],
      ["4\n5 5 5 5", "5\n5 4 1 2 3"],
      lambda r: _day(r, 5, 20, -20, 20), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
tot = []
dau = 0
for i in range(1, n + 1):
    if i == n or a[i] <= a[i - 1]:
        if i - dau > len(tot):
            tot = a[dau:i]
        dau = i
print(*tot)
''')

_them(70, 3, "Lẻ, không, chẵn",
      "Chuyển các phần tử lẻ về đầu mảng, các số 0 vào giữa, các phần tử chẵn khác 0 về cuối. Trong mỗi nhóm giữ nguyên thứ tự ban đầu.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Mảng sau khi chuyển.",
      [("10\n-66 64 0 -50 58 51 0 45 1 82", "51 45 1 0 0 -66 64 -50 58 82")],
      [],
      lambda r: _day(r, 4, 14, -6, 6), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
le = [x for x in a if x % 2 != 0]
chan = [x for x in a if x % 2 == 0 and x != 0]
print(*le, *[0] * a.count(0), *chan)
''')

_them(71, 3, "Mảng đối xứng và dịch trái xoay vòng",
      "Kiểm tra mảng có đối xứng không (đọc xuôi và ngược như nhau), rồi dịch trái xoay vòng k lần: mỗi lần phần tử đầu chuyển xuống cuối.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên. Dòng 3: k (0 ≤ k ≤ 10⁹).",
      "Dòng 1: YES hoặc NO. Dòng 2: mảng sau khi dịch.",
      [("10\n1 2 3 4 5 5 4 3 2 1\n3", "YES\n4 5 5 4 3 2 1 1 2 3")],
      ["3\n1 2 3\n1000000000", "1\n5\n0"],
      lambda r: _day(r, 2, 10, 0, 2) + f"\n{r.randint(0, 15)}", loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
k = int(input()) % n
print("YES" if a == a[::-1] else "NO")
print(*a[k:], *a[:k])
''')

_them(72, 3, "Số lẻ lớn nhất và dịch phải xoay vòng",
      "Tìm số lẻ lớn nhất của mảng và chỉ số đầu tiên của nó, rồi dịch phải xoay vòng k lần: mỗi lần phần tử cuối chuyển lên đầu.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên. Dòng 3: k (0 ≤ k ≤ 1000).",
      "Dòng 1: chỉ số (đếm từ 0) và giá trị của số lẻ lớn nhất, hoặc KHONG CO. Dòng 2: mảng sau khi dịch.",
      [("10\n4 -33 36 -4 12 72 -9 -87 76 -40\n3", "6 -9\n-87 76 -40 4 -33 36 -4 12 72 -9")],
      ["3\n2 4 6\n5"],
      lambda r: _day(r, 3, 12, -9, 9) + f"\n{r.randint(0, 15)}", loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
k = int(input()) % n
le = [x for x in a if x % 2 != 0]
if le:
    print(a.index(max(le)), max(le))
else:
    print("KHONG CO")
print(*a[n - k:], *a[:n - k])
''')

_them(74, 3, "Đếm số lần xuất hiện",
      "Thống kê số lần xuất hiện của mỗi giá trị trong mảng.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Mỗi dòng một giá trị và số lần xuất hiện, theo thứ tự gặp lần đầu.",
      [("10\n1 2 2 3 4 3 2 5 5 3", "1 1\n2 3\n3 3\n4 1\n5 2")],
      [],
      lambda r: _day(r, 4, 16, 0, 6), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
dem = {}
for x in a:
    dem[x] = dem.get(x, 0) + 1
for x, so in dem.items():
    print(x, so)
''')

_them(75, 3, "Xuất hiện nhiều nhất, ít nhất",
      "Tìm giá trị xuất hiện nhiều lần nhất và giá trị xuất hiện ít lần nhất trong mảng. Nếu nhiều giá trị bằng nhau, lấy giá trị gặp đầu tiên.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Dòng 1: giá trị nhiều nhất và số lần. Dòng 2: giá trị ít nhất và số lần.",
      [("10\n3 2 2 3 4 3 2 5 5 3", "3 4\n4 1")],
      ["1\n7"],
      lambda r: _day(r, 4, 16, 0, 5), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
nhieu = max(a, key=a.count)
it = min(a, key=a.count)
print(nhieu, a.count(nhieu))
print(it, a.count(it))
''')

_them(77, 3, "Xoá phần tử sau số lẻ",
      "Duyệt mảng từ trái sang phải; gặp phần tử lẻ thì xoá phần tử ngay bên phải nó (nếu có) rồi duyệt tiếp phần còn lại.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên.",
      "Mảng sau khi duyệt xong.",
      [("10\n-1 -39 62 -48 -12 -32 -39 87 75 -53", "-1 62 -48 -12 -32 -39 75")],
      ["1\n3", "4\n1 1 1 1"],
      lambda r: _day(r, 3, 14, -9, 9), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
i = 0
while i < len(a):
    if a[i] % 2 != 0 and i + 1 < len(a):
        del a[i + 1]
    i += 1
print(*a)
''')

_them(78, 3, "Sắp xếp rồi chèn",
      "Sắp xếp mảng tăng dần, rồi chèn x vào sao cho mảng vẫn tăng dần mà không sắp xếp lại từ đầu.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên. Dòng 3: x.",
      "Dòng 1: mảng đã sắp xếp. Dòng 2: mảng sau khi chèn.",
      [("10\n-94 63 -78 2 7 -26 -82 8 -18 39\n0", "-94 -82 -78 -26 -18 2 7 8 39 63\n-94 -82 -78 -26 -18 0 2 7 8 39 63")],
      ["2\n1 2\n9", "2\n1 2\n-9"],
      lambda r: _day(r) + f"\n{r.randint(-60, 60)}", loi_giai=r'''
n = int(input())
a = sorted(map(int, input().split()))
x = int(input())
print(*a)
a.append(x)
i = n
while i > 0 and a[i - 1] > x:
    a[i] = a[i - 1]
    i -= 1
a[i] = x
print(*a)
''')

_them(79, 3, "Số gần x nhất",
      "Tìm phần tử gần x nhất (nếu có hai, lấy phần tử gặp trước), rồi chèn số 1 vào ngay bên phải mỗi phần tử âm.",
      "Dòng 1: n (1 ≤ n ≤ 99). Dòng 2: n số nguyên. Dòng 3: x.",
      "Dòng 1: phần tử gần x nhất. Dòng 2: mảng sau khi chèn.",
      [("10\n55 98 87 93 -37 -50 77 -48 93 52\n50", "52\n55 98 87 93 -37 1 -50 1 77 -48 1 93 52")],
      ["2\n1 3\n2"],
      lambda r: _day(r) + f"\n{r.randint(-60, 60)}", loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
x = int(input())
print(min(a, key=lambda v: abs(v - x)))
b = []
for v in a:
    b.append(v)
    if v < 0:
        b.append(1)
print(*b)
''')

_them(80, 3, "Tìm mảng con",
      "Tìm chỉ số đầu tiên mà mảng B xuất hiện liên tiếp trong mảng A. Tìm cả số âm cuối cùng của A.",
      "Dòng 1: n. Dòng 2: n số của A. Dòng 3: m (m ≤ n ≤ 99). Dòng 4: m số của B.",
      "Dòng 1: chỉ số đếm từ 0, hoặc -1. Dòng 2: số âm cuối cùng, hoặc KHONG CO.",
      [("10\n-1 2 -3 4 -5 5 -4 3 -2 1\n4\n4 -5 5 -4", "3\n-2")],
      ["3\n1 2 3\n3\n1 2 3", "3\n1 2 3\n2\n3 1"],
      lambda r: _day(r, 4, 14, -1, 1) + "\n" + _day(r, 1, 3, -1, 1), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
m = int(input())
b = list(map(int, input().split()))
vi_tri = -1
for i in range(n - m + 1):
    if a[i:i + m] == b:
        vi_tri = i
        break
print(vi_tri)
am = [x for x in a if x < 0]
print(am[-1] if am else "KHONG CO")
''')

_them(81, 3, "Trộn hai mảng tăng thành mảng giảm",
      "Hai mảng A, B đã sắp xếp tăng. Trộn chúng thành một mảng giảm mà không sắp xếp mảng kết quả: đi từ cuối hai mảng về đầu.",
      "Dòng 1: n. Dòng 2: n số của A. Dòng 3: m. Dòng 4: m số của B.",
      "Mảng kết quả giảm dần.",
      [("5\n-42 -21 0 17 100\n7\n-66 -48 11 22 32 52 67", "100 67 52 32 22 17 11 0 -21 -42 -48 -66")],
      ["1\n5\n1\n5"],
      lambda r: "\n".join((lambda a: f"{len(a)}\n{' '.join(map(str, a))}")(sorted(r.randint(-50, 50) for _ in range(r.randint(1, 9)))) for _ in range(2)), loi_giai=r'''
n = int(input())
a = list(map(int, input().split()))
m = int(input())
b = list(map(int, input().split()))
i, j, c = n - 1, m - 1, []
while i >= 0 or j >= 0:
    if j < 0 or i >= 0 and a[i] >= b[j]:
        c.append(a[i])
        i -= 1
    else:
        c.append(b[j])
        j -= 1
print(*c)
''')

_them(83, 3, "Giao, hợp, hiệu của hai tập hợp",
      "Cho hai tập hợp A và B, mỗi tập gồm các số khác nhau. Tìm giao, hợp và hiệu A \\ B.",
      "Dòng 1: n. Dòng 2: n số của A. Dòng 3: m. Dòng 4: m số của B (n, m ≥ 1).",
      "Ba dòng: giao, hợp, hiệu; mỗi tập in tăng dần, tập rỗng in RONG.",
      [("4\n1 2 3 5\n4\n1 3 6 7", "1 3\n1 2 3 5 6 7\n2 5")],
      ["2\n1 2\n2\n1 2", "1\n1\n1\n2"],
      lambda r: "\n".join((lambda a: f"{len(a)}\n{' '.join(map(str, a))}")(r.sample(range(12), r.randint(1, 8))) for _ in range(2)), loi_giai=r'''
input()
a = set(map(int, input().split()))
input()
b = set(map(int, input().split()))
for tap in (a & b, a | b, a - b):
    if tap:
        print(*sorted(tap))
    else:
        print("RONG")
''')


# ---------- Ma trận ----------

_them(85, 4, "Sắp xếp bảng số",
      "Sắp xếp lại các phần tử của ma trận sao cho đọc từng hàng từ trên xuống, trái sang phải thì các số tăng dần.",
      "Dòng 1: số hàng n và số cột m. Sau đó là n hàng, mỗi hàng m số nguyên.",
      "Ma trận sau khi sắp xếp.",
      [("4 4\n100 21 -67 -81\n1 55 31 -61\n48 99 62 3\n51 27 -61 14", "-81 -67 -61 -61\n1 3 14 21\n27 31 48 51\n55 62 99 100")],
      [],
      lambda r: _hcn(r), loi_giai=r'''
n, m = map(int, input().split())
a = []
for _ in range(n):
    a += map(int, input().split())
a.sort()
for i in range(n):
    print(*a[i * m:(i + 1) * m])
''')

_them(86, 4, "Sắp xếp cột theo tổng",
      "Đổi chỗ các cột của ma trận vuông sao cho tổng của các cột tăng dần từ trái sang phải. Hai cột có tổng bằng nhau thì giữ thứ tự ban đầu.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Ma trận sau khi đổi chỗ các cột.",
      [("3\n-48 61 31\n-22 -23 -62\n83 -24 -18", "31 -48 61\n-62 -22 -23\n-18 83 -24")],
      [],
      lambda r: _vuong(r), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
cot = sorted(range(n), key=lambda j: sum(a[i][j] for i in range(n)))
for hang in a:
    print(*[hang[j] for j in cot])
''')

_them(87, 4, "Vết và định thức tam giác trên",
      "Tính tổng các phần tử trên đường chéo chính (vết). Nếu ma trận là tam giác trên, tức mọi phần tử dưới đường chéo chính bằng 0, tính thêm định thức bằng tích các phần tử trên đường chéo.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Dòng 1: vết. Dòng 2: định thức, hoặc KHONG PHAI nếu không là tam giác trên.",
      [("3\n1 2 3\n0 5 6\n0 0 9", "15\n45"), ("2\n1 2\n3 4", "5\nKHONG PHAI")],
      [],
      lambda r: (lambda n: f"{n}\n" + "\n".join(" ".join(str(r.randint(-9, 9) if j >= i else 0) for j in range(n)) for i in range(n)))(r.randint(1, 5)), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
vet, det = 0, 1
for i in range(n):
    vet += a[i][i]
    det *= a[i][i]
print(vet)
tam_giac_tren = all(a[i][j] == 0 for i in range(n) for j in range(i))
print(det if tam_giac_tren else "KHONG PHAI")
''')

_them(89, 4, "Đưa số lớn nhất về đường chéo",
      "Ở mỗi hàng của ma trận vuông, đổi chỗ phần tử lớn nhất (gặp đầu tiên) với phần tử nằm trên đường chéo chính của hàng đó.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Ma trận sau khi đổi chỗ.",
      [("3\n-27 11 -81\n-10 -13 35\n-24 61 -17", "11 -27 -81\n-10 35 -13\n-24 -17 61")],
      [],
      lambda r: _vuong(r), loi_giai=r'''
n = int(input())
for i in range(n):
    hang = list(map(int, input().split()))
    j = hang.index(max(hang))
    hang[i], hang[j] = hang[j], hang[i]
    print(*hang)
''')

_them(90, 4, "Các đường chéo song song đường chéo phụ",
      "In các đường chéo song song với đường chéo phụ của ma trận vuông, bắt đầu từ góc trên trái. Trên mỗi đường chéo đi từ trên xuống dưới.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "2n − 1 dòng, mỗi dòng một đường chéo.",
      [("3\n-84 50 68\n53 -94 -47\n-62 -59 67", "-84\n50 53\n68 -94 -62\n-47 -59\n67")],
      [],
      lambda r: _vuong(r), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
for tong in range(2 * n - 1):
    print(*[a[i][tong - i] for i in range(n) if 0 <= tong - i < n])
''')

_them(92, 4, "Đường chéo có tổng lớn nhất",
      "Xét các đường chéo song song với đường chéo chính (kể cả chính nó), đi từ góc dưới trái tới góc trên phải. Tìm đường chéo có tổng lớn nhất; nếu bằng nhau, lấy đường chéo gặp trước.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Dòng 1: các phần tử của đường chéo, từ trên xuống. Dòng 2: tổng của chúng.",
      [("3\n-99 -24 -89\n97 -66 10\n16 22 -66", "97 22\n119")],
      [],
      lambda r: _vuong(r), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
tot = None
for lech in range(1 - n, n):
    cheo = [a[i][i + lech] for i in range(n) if 0 <= i + lech < n]
    if tot is None or sum(cheo) > sum(tot):
        tot = cheo
print(*tot)
print(sum(tot))
''')

_them(93, 4, "Luỹ thừa ma trận",
      "Tính Aᵏ, tức là nhân ma trận vuông A với chính nó k lần. Phần tử hàng i cột j của tích A · B là tổng các A[i][t] · B[t][j].",
      "Dòng 1: n k (1 ≤ n ≤ 6, 1 ≤ k ≤ 10). Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Ma trận Aᵏ.",
      [("3 3\n3 8 8\n9 2 8\n9 3 6", "2259 1760 2552\n2475 1544 2552\n2376 1452 2424")],
      ["2 1\n1 2\n3 4"],
      lambda r: (lambda n: f"{n} {r.randint(2, 6)}\n{_mt(r, n, n, -5, 5)}")(r.randint(1, 4)), loi_giai=r'''
n, k = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
kq = a
for _ in range(k - 1):
    kq = [[sum(kq[i][t] * a[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
for hang in kq:
    print(*hang)
''')

_them(94, 4, "Bỏ hàng và cột của phần tử lớn nhất",
      "Tìm phần tử có trị tuyệt đối lớn nhất (nếu có nhiều, lấy phần tử gặp đầu tiên khi đọc từng hàng), rồi bỏ cả hàng và cột chứa nó.",
      "Dòng 1: n (n ≥ 2). Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Ma trận vuông bậc n − 1 còn lại.",
      [("3\n-56 42 5\n-18 82 18\n50 -39 42", "-56 5\n50 42")],
      [],
      lambda r: _vuong(r, 2), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
p, q = max(((i, j) for i in range(n) for j in range(n)), key=lambda o: abs(a[o[0]][o[1]]))
for i in range(n):
    if i != p:
        print(*[a[i][j] for j in range(n) if j != q])
''')

_them(95, 4, "Đổi hàng k với cột k",
      "Cho ma trận vuông và chỉ số k đếm từ 0. Hoán chuyển hàng k với cột k: phần tử thứ i của hàng k đổi chỗ với phần tử thứ i của cột k.",
      "Dòng 1: n k (0 ≤ k < n). Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Ma trận sau khi hoán chuyển.",
      [("3 1\n-52 31 -75\n-92 59 27\n-58 47 29", "-52 -92 -75\n31 59 47\n-58 27 29")],
      [],
      lambda r: (lambda n: f"{n} {r.randint(0, n - 1)}\n{_mt(r, n, n)}")(r.randint(1, 6)), loi_giai=r'''
n, k = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
for i in range(n):
    a[k][i], a[i][k] = a[i][k], a[k][i]
for hang in a:
    print(*hang)
''')

_them(97, 4, "Phần tử cực tiểu",
      "Phần tử là cực tiểu khi mọi ô kề nó, kể cả kề chéo, đều lớn hơn nó. Tạo ma trận cùng cỡ có số 1 ở các phần tử cực tiểu và số 0 ở các ô khác.",
      "Dòng 1: số hàng n và số cột m. Sau đó là n hàng, mỗi hàng m số nguyên.",
      "Ma trận gồm các số 0 và 1.",
      [("3 4\n14 78 54 -43\n84 71 -45 22\n-54 35 14 83", "1 0 0 0\n0 0 1 0\n1 0 0 0")],
      ["1 1\n5", "2 2\n1 1\n1 1"],
      lambda r: _hcn(r, -9, 9), loi_giai=r'''
n, m = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
for i in range(n):
    dong = []
    for j in range(m):
        ke = [a[x][y] for x in range(max(0, i - 1), min(n, i + 2)) for y in range(max(0, j - 1), min(m, j + 2)) if (x, y) != (i, j)]
        dong.append(int(all(v > a[i][j] for v in ke)))
    print(*dong)
''')

_them(98, 4, "Xoay ma trận 90 độ",
      "Xoay ma trận 90 độ theo chiều kim đồng hồ. Cột đầu tiên đọc từ dưới lên trở thành hàng đầu tiên.",
      "Dòng 1: số hàng n và số cột m. Sau đó là n hàng, mỗi hàng m số nguyên.",
      "Ma trận sau khi xoay, có m hàng và n cột.",
      [("3 4\n63 -49 88 95\n-52 -94 -33 48\n73 -69 86 -38", "73 -52 63\n-69 -94 -49\n86 -33 88\n-38 48 95")],
      [],
      lambda r: _hcn(r), loi_giai=r'''
n, m = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
for j in range(m):
    print(*[a[i][j] for i in range(n - 1, -1, -1)])
''')

_them(99, 4, "Tổng và tích hai ma trận",
      "Tính tổng và tích của hai ma trận vuông cùng bậc.",
      "Dòng 1: n. Sau đó là n hàng của A rồi n hàng của B.",
      "n hàng của A + B rồi n hàng của A · B.",
      [("2\n-10 9\n7 9\n3 -1\n7 4", "-7 8\n14 13\n33 46\n84 29")],
      [],
      lambda r: (lambda n: f"{n}\n{_mt(r, 2 * n, n, -10, 10)}")(r.randint(1, 5)), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
b = [list(map(int, input().split())) for _ in range(n)]
for i in range(n):
    print(*[a[i][j] + b[i][j] for j in range(n)])
for i in range(n):
    print(*[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)])
''')

_them(101, 4, "Ma phương",
      "Ma trận vuông là ma phương khi tổng mỗi hàng, mỗi cột, đường chéo chính và đường chéo phụ đều bằng nhau. In tổng các hàng, tổng các cột rồi kiểm tra.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Dòng 1: tổng từng hàng. Dòng 2: tổng từng cột. Dòng 3: YES hoặc NO.",
      [("3\n2 9 4\n7 5 3\n6 1 8", "15 15 15\n15 15 15\nYES")],
      ["2\n1 2\n2 1", "1\n7"],
      lambda r: (lambda k, t: f"3\n" + "\n".join(" ".join(str(k * x + t) for x in h) for h in r.choice([((4, 9, 2), (3, 5, 7), (8, 1, 6)), ((8, 1, 6), (3, 5, 7), (4, 9, 2)), ((8, 1, 6), (3, 7, 5), (4, 9, 2))])))(r.randint(1, 5), r.randint(-9, 9)), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
hang = [sum(h) for h in a]
cot = [sum(c) for c in zip(*a)]
cheo = [sum(a[i][i] for i in range(n)), sum(a[i][n - 1 - i] for i in range(n))]
print(*hang)
print(*cot)
print("YES" if len(set(hang + cot + cheo)) == 1 else "NO")
''')

_them(102, 4, "Ma trận chuyển vị",
      "Ma trận chuyển vị của A có hàng là các cột của A. In ma trận chuyển vị.",
      "Dòng 1: số hàng n và số cột m. Sau đó là n hàng, mỗi hàng m số nguyên.",
      "Ma trận chuyển vị, có m hàng và n cột.",
      [("3 4\n-31 79 -30 43\n60 -69 87 -36\n72 10 -63 53", "-31 60 72\n79 -69 10\n-30 87 -63\n43 -36 53")],
      [],
      lambda r: _hcn(r), loi_giai=r'''
n, m = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
for j in range(m):
    print(*[a[i][j] for i in range(n)])
''')

_them(103, 4, "Tổng hai đường chéo qua mỗi ô",
      "Từ ma trận vuông A, tạo ma trận B với B[i][j] là tổng các phần tử nằm trên hai đường chéo đi qua ô (i, j); chính ô đó chỉ tính một lần.",
      "Dòng 1: n. Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Ma trận B.",
      [("3\n-4 -6 -7\n7 8 -9\n4 7 -10", "-6 -8 5\n8 -9 -8\n5 5 -6")],
      [],
      lambda r: _vuong(r, 1, -10, 10), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
for i in range(n):
    print(*[sum(a[x][y] for x in range(n) for y in range(n) if abs(x - i) == abs(y - j)) for j in range(n)])
''')

_them(105, 4, "Tổng ngoài hàng i và cột j",
      "Tạo ma trận B với B[i][j] là tổng các phần tử của A không thuộc hàng i và không thuộc cột j. Thử tính nhanh bằng tổng hàng và tổng cột.",
      "Dòng 1: số hàng n và số cột m. Sau đó là n hàng, mỗi hàng m số nguyên.",
      "Ma trận B.",
      [("3 3\n9 3 0\n-10 -8 -4\n-1 0 1", "-11 -14 -19\n4 9 11\n-9 -5 -6")],
      [],
      lambda r: _hcn(r, -10, 10), loi_giai=r'''
n, m = map(int, input().split())
a = [list(map(int, input().split())) for _ in range(n)]
hang = [sum(h) for h in a]
cot = [sum(c) for c in zip(*a)]
tong = sum(hang)
for i in range(n):
    print(*[tong - hang[i] - cot[j] + a[i][j] for j in range(m)])
''')

_them(106, 4, "Điểm yên ngựa",
      "Một phần tử là điểm yên ngựa khi nó nhỏ nhất hàng và lớn nhất cột, hoặc lớn nhất hàng và nhỏ nhất cột. Tìm mọi điểm yên ngựa.",
      "Dòng 1: n (n ≥ 2). Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Mỗi dòng một điểm: chỉ số hàng, chỉ số cột (đếm từ 0) và giá trị, theo thứ tự đọc từng hàng; hoặc KHONG CO.",
      [("3\n-2 5 -1\n-3 1 -2\n-6 2 -4", "0 0 -2\n1 1 1")],
      ["2\n1 1\n1 1"],
      lambda r: _vuong(r, 2, -9, 9), loi_giai=r'''
n = int(input())
a = [list(map(int, input().split())) for _ in range(n)]
co = False
for i in range(n):
    for j in range(n):
        x, hang, cot = a[i][j], a[i], [h[j] for h in a]
        if x == min(hang) and x == max(cot) or x == max(hang) and x == min(cot):
            print(i, j, x)
            co = True
if not co:
    print("KHONG CO")
''')

_them(107, 4, "Ma trận rắn bò",
      "Điền các số từ 1 đến n² vào ma trận vuông theo hình rắn bò: hàng đầu đi từ trái sang phải, hàng sau đi từ phải sang trái, cứ thế đổi chiều.",
      "Số nguyên n (1 ≤ n ≤ 20).",
      "Ma trận n hàng n cột.",
      [("5", "1 2 3 4 5\n10 9 8 7 6\n11 12 13 14 15\n20 19 18 17 16\n21 22 23 24 25")],
      ["1"],
      lambda r: str(r.randint(2, 12)), loi_giai=r'''
n = int(input())
for i in range(n):
    hang = list(range(i * n + 1, i * n + n + 1))
    if i % 2 == 1:
        hang.reverse()
    print(*hang)
''')

_them(108, 4, "Ma trận xoắn ốc",
      "Điền các số từ 1 đến n² vào ma trận vuông theo hình xoắn ốc, bắt đầu từ góc trên trái, đi theo chiều kim đồng hồ từ ngoài vào trong.",
      "Số nguyên n (1 ≤ n ≤ 20).",
      "Ma trận n hàng n cột.",
      [("5", "1 2 3 4 5\n16 17 18 19 6\n15 24 25 20 7\n14 23 22 21 8\n13 12 11 10 9")],
      ["1"],
      lambda r: str(r.randint(2, 12)), loi_giai=r'''
n = int(input())
a = [[0] * n for _ in range(n)]
i, j, di, dj = 0, 0, 0, 1
for so in range(1, n * n + 1):
    a[i][j] = so
    x, y = i + di, j + dj
    if not (0 <= x < n and 0 <= y < n and a[x][y] == 0):
        di, dj = dj, -di                # rẽ phải
        x, y = i + di, j + dj
    i, j = x, y
for hang in a:
    print(*hang)
''')

_them(109, 4, "Zigzag theo đường chéo",
      "Điền các số từ 1 đến n² theo các đường chéo song song với đường chéo phụ, bắt đầu từ góc trên trái. Đường chéo thứ hai đi từ trên xuống, đường chéo thứ ba đi từ dưới lên, cứ thế đổi chiều.",
      "Số nguyên n (1 ≤ n ≤ 20).",
      "Ma trận n hàng n cột.",
      [("5", "1 2 6 7 15\n3 5 8 14 16\n4 9 13 17 22\n10 12 18 21 23\n11 19 20 24 25")],
      ["1"],
      lambda r: str(r.randint(2, 12)), loi_giai=r'''
n = int(input())
a = [[0] * n for _ in range(n)]
so = 0
for tong in range(2 * n - 1):
    o = [(i, tong - i) for i in range(n) if 0 <= tong - i < n]
    if tong % 2 == 0:
        o.reverse()
    for i, j in o:
        so += 1
        a[i][j] = so
for hang in a:
    print(*hang)
''')


# ---------- Chuỗi ký tự ----------

_them(113, 5, "Chuỗi số 0 dài nhất",
      "Cho một chuỗi nhị phân. Tìm đoạn liên tiếp dài nhất gồm toàn số 0; nếu bằng nhau, lấy đoạn đầu tiên.",
      "Một chuỗi gồm các ký tự 0 và 1.",
      "Độ dài và vị trí bắt đầu (đếm từ 0). Không có số 0 nào thì in 0 -1.",
      [("100101000010001001001", "4 6")],
      ["111", "0"],
      lambda r: xau(r, 24, "001", 1), loi_giai=r'''
s = input().strip()
dai, vi_tri, dem = 0, -1, 0
for i, c in enumerate(s):
    dem = dem + 1 if c == "0" else 0
    if dem > dai:
        dai, vi_tri = dem, i - dem + 1
print(dai, vi_tri)
''')

_them(118, 5, "Chuẩn hoá chuỗi",
      "Bỏ dấu cách thừa: đầu và cuối chuỗi không còn dấu cách, giữa hai cụm chỉ còn một dấu cách. Sau đó tách các từ (dãy chữ cái liên tiếp), viết hoa chữ đầu và viết thường các chữ còn lại.",
      "Một dòng chữ không dấu, có ít nhất một chữ cái.",
      "Dòng 1: chuỗi đã bỏ dấu cách thừa. Dòng 2: các từ, cách nhau bởi dấu phẩy và một dấu cách.",
      [(" 'bJARne?   sTROUstRUP' ", "'bJARne? sTROUstRUP'\nBjarne, Stroustrup")],
      [],
      lambda r: "  ".join(xau(r, 6, "abCDe", 1) + r.choice(["", "!", ",", "."]) for _ in range(r.randint(1, 5))), loi_giai=r'''
s = input()
print(*s.split())
tu, cac_tu = "", []
for c in s + " ":
    if c.isalpha():
        tu += c
    elif tu:
        cac_tu.append(tu[0].upper() + tu[1:].lower())
        tu = ""
print(", ".join(cac_tu))
''')

_them(119, 5, "Đếm từ theo độ dài",
      "Các từ cách nhau bởi dấu cách, dấu chấm hoặc dấu phẩy. Đếm số từ và số từ có độ dài 1, 2, …, 7.",
      "Một dòng chữ không dấu.",
      "Dòng 1: số từ. Dòng 2: bảy số đếm.",
      [("Chieu nay, tren song, khong mot con do.", "8\n0 1 3 2 2 0 0")],
      ["..."],
      lambda r: r.choice([" ", ", ", ". "]).join(xau(r, 8, "abc", 1) for _ in range(r.randint(1, 9))) + ".", loi_giai=r'''
s = input()
tu = s.replace(",", " ").replace(".", " ").split()
print(len(tu))
print(*[sum(len(t) == k for t in tu) for k in range(1, 8)])
''')

_them(120, 5, "Chèn chuỗi",
      "Chèn chuỗi thứ hai vào chuỗi thứ nhất tại vị trí k (đếm từ 0): k ký tự đầu giữ nguyên, rồi tới chuỗi chèn, rồi phần còn lại.",
      "Dòng 1: chuỗi gốc. Dòng 2: chuỗi chèn. Dòng 3: k. Giữ nguyên dấu cách ở đầu và cuối dòng.",
      "Chuỗi kết quả.",
      [("Em noi sao, roi sao?\n doi tre muon\n11", "Em noi sao, doi tre muon roi sao?")],
      ["abc\nxy\n0", "abc\nxy\n3"],
      lambda r: (lambda s: f"{s}\n{xau(r, 5, 'XYZ', 1)}\n{r.randint(0, len(s))}")(xau(r, 12, "abcde", 1)), loi_giai=r'''
s = input()
t = input()
k = int(input())
print(s[:k] + t + s[k:])
''')

_them(121, 5, "Xoá đoạn trong chuỗi",
      "Xoá n ký tự của chuỗi, bắt đầu từ vị trí p (đếm từ 0). Nếu không đủ n ký tự thì xoá tới hết chuỗi.",
      "Dòng 1: chuỗi. Dòng 2: p. Dòng 3: n.",
      "Chuỗi còn lại; nếu không còn ký tự nào thì in dòng trống.",
      [("Con dieu roi cho vuc tham buon theo\n9\n17", "Con dieu buon theo")],
      ["abcdef\n4\n10", "abc\n0\n3"],
      lambda r: (lambda s: f"{s}\n{r.randint(0, len(s) - 1)}\n{r.randint(1, 6)}")(xau(r, 14, "abcdefgh", 2)), loi_giai=r'''
s = input()
p = int(input())
n = int(input())
print(s[:p] + s[p + n:])
''')

_them(122, 5, "Nhị phân sang thập phân",
      "Đổi một chuỗi nhị phân thành số thập phân. Tự tính từng bước: nhân kết quả với 2 rồi cộng chữ số kế tiếp.",
      "Một chuỗi gồm từ 1 đến 60 ký tự 0 và 1.",
      "Số thập phân.",
      [("100110111101010010100011", "10212515")],
      ["0", "0001"],
      lambda r: xau(r, 40, "01", 1), loi_giai=r'''
n = 0
for c in input().strip():
    n = n * 2 + int(c)
print(n)
''')

_them(123, 5, "Cộng hai số nhị phân",
      "Cộng hai số nhị phân viết dưới dạng chuỗi, đi từ phải sang trái và mang theo số nhớ như cộng tay.",
      "Hai dòng, mỗi dòng một số nhị phân bắt đầu bằng 1 (tối đa 200 chữ số).",
      "Tổng ở dạng nhị phân.",
      [("1101010000110001\n11000000111001", "10000010001101010")],
      ["1\n1", "11111111\n1"],
      lambda r: "1" + xau(r, 30, "01") + "\n1" + xau(r, 30, "01"), loi_giai=r'''
a = input().strip()
b = input().strip()
n = max(len(a), len(b))
a, b = a.zfill(n), b.zfill(n)
nho, kq = 0, ""
for i in range(n - 1, -1, -1):
    t = int(a[i]) + int(b[i]) + nho
    kq = str(t % 2) + kq
    nho = t // 2
print("1" + kq if nho else kq)
''')

_them(125, 5, "Nhân hai số rất lớn",
      "Nhân hai số nguyên dương rất lớn. Trong C không có kiểu nào chứa nổi, hãy lưu từng chữ số trong mảng rồi nhân như nhân tay. Python tính thẳng được, nhưng nên thử tự nhân từng chữ số.",
      "Hai dòng, mỗi dòng một số nguyên dương có tối đa 100 chữ số.",
      "Tích của hai số.",
      [("87654321\n12345678", "1082152022374638")],
      ["1\n99999999999999999999999999", "999999999\n999999999"],
      lambda r: "\n".join(str(r.randint(1, 10 ** r.randint(3, 40))) for _ in range(2)), loi_giai=r'''
a = input().strip()
b = input().strip()
o = [0] * (len(a) + len(b))
for i, x in enumerate(reversed(a)):
    for j, y in enumerate(reversed(b)):
        o[i + j] += int(x) * int(y)
for i in range(len(o) - 1):
    o[i + 1] += o[i] // 10
    o[i] %= 10
print("".join(map(str, reversed(o))).lstrip("0"))
''')

_them(126, 5, "Các vị trí của một ký tự",
      "Tìm mọi vị trí (đếm từ 0) mà ký tự c xuất hiện trong chuỗi.",
      "Dòng 1: chuỗi. Dòng 2: ký tự c.",
      "Các vị trí tăng dần trên một dòng, hoặc KHONG CO.",
      [("Mai sau khoc nhung roi don dinh menh\no", "10 20 24")],
      ["abc\nz"],
      lambda r: f"{xau(r, 20, 'abc ', 1)}.\n{r.choice('abc')}", loi_giai=r'''
s = input()
c = input().strip()
vi_tri = [i for i in range(len(s)) if s[i] == c]
if vi_tri:
    print(*vi_tri)
else:
    print("KHONG CO")
''')

_them(127, 5, "Đảo thứ tự các từ",
      "In các từ của một câu theo thứ tự ngược lại, mỗi từ vẫn viết xuôi. Thử làm mà không dùng hàm tách chuỗi có sẵn.",
      "Một dòng, các từ cách nhau bởi một hoặc nhiều dấu cách.",
      "Các từ theo thứ tự ngược lại, cách nhau một dấu cách.",
      [(" cam khong duoc  do rac ", "rac do duoc khong cam")],
      ["mot"],
      lambda r: "  ".join(xau(r, 6, "abcde", 1) for _ in range(r.randint(2, 8))), loi_giai=r'''
tu, kq = "", []
for c in input() + " ":
    if c != " ":
        tu += c
    elif tu:
        kq.insert(0, tu)
        tu = ""
print(*kq)
''')

_them(128, 5, "Các từ dài nhất",
      "Tìm mọi từ có độ dài lớn nhất trong một câu.",
      "Một dòng, các từ cách nhau bởi dấu cách.",
      "Dòng 1: độ dài lớn nhất. Dòng 2: các từ có độ dài đó, theo thứ tự xuất hiện.",
      [("Troi dat rong nen tinh yeu de lac", "4\nTroi rong tinh")],
      ["a"],
      lambda r: " ".join(xau(r, 5, "abcde", 1) for _ in range(r.randint(2, 10))), loi_giai=r'''
tu = input().split()
dai = max(len(t) for t in tu)
print(dai)
print(*[t for t in tu if len(t) == dai])
''')

_them(129, 5, "Số lớn nhất còn bốn chữ số",
      "Chuỗi có ít nhất bốn chữ số. Xoá bớt ký tự sao cho còn đúng bốn chữ số, giữ nguyên thứ tự, và tạo thành số lớn nhất.",
      "Một chuỗi gồm chữ cái và chữ số.",
      "Bốn chữ số còn lại.",
      [("24d5n4r05f704n652z393", "7693")],
      ["0a0b0c0", "1234"],
      lambda r: "".join(r.choice("0123456789") + xau(r, 2, "abc") for _ in range(r.randint(4, 15))), loi_giai=r'''
so = [c for c in input() if c.isdigit()]
kq, dau = "", 0
for con in range(3, -1, -1):
    # phải chừa lại đủ `con` chữ số cho các lượt sau
    doan = so[dau:len(so) - con]
    lon = max(doan)
    dau += doan.index(lon) + 1
    kq += lon
print(kq)
''')

_them(130, 5, "So khớp với ký tự đại diện",
      "Trong mẫu, dấu * khớp với không hoặc nhiều ký tự bất kỳ; các ký tự khác phải khớp chính xác. Tìm các từ khớp toàn bộ với mẫu.",
      "Dòng 1: mẫu. Dòng 2: các từ, cách nhau bởi dấu cách.",
      "Các từ khớp, theo thứ tự ban đầu, hoặc KHONG CO.",
      [("*e*u*\ntelevision menu editions education", "menu education"), ("e*i*n\ntelevision menu editions education", "education")],
      ["a*\nb c", "*\nx yy", "ab\nabc ab b"],
      lambda r: xau(r, 4, "ab*", 1) + "\n" + " ".join(xau(r, 5, "ab", 1) for _ in range(8)), loi_giai=r'''
def khop(mau, tu):
    if mau == "":
        return tu == ""
    if mau[0] == "*":
        return khop(mau[1:], tu) or tu != "" and khop(mau, tu[1:])
    return tu != "" and tu[0] == mau[0] and khop(mau[1:], tu[1:])

mau = input().strip()
kq = [t for t in input().split() if khop(mau, t)]
if kq:
    print(*kq)
else:
    print("KHONG CO")
''')

_them(131, 5, "Câu đối xứng và xoá ký tự",
      "Kiểm tra câu có đối xứng không khi chỉ xét chữ cái và không phân biệt hoa thường. Sau đó xoá mọi ký tự c, cả hoa lẫn thường, khỏi câu.",
      "Dòng 1: câu không dấu. Dòng 2: chữ cái c.",
      "Dòng 1: YES hoặc NO. Dòng 2: câu sau khi xoá.",
      [("Stressed? No tips? Spit on desserts!\ns", "YES\ntreed? No tip? pit on deert!"), ("O give me a home\no", "NO\n give me a hme")],
      ["Madam, I'm Adam!\nM"],
      lambda r: (lambda s: s + r.choice(["", "b"]) + "-" + s[::-1].upper() + "\n" + r.choice("abc"))(xau(r, 6, "abc", 1)), loi_giai=r'''
s = input()
c = input().strip().lower()
chu = [x.lower() for x in s if x.isalpha()]
print("YES" if chu == chu[::-1] else "NO")
print("".join(x for x in s if x.lower() != c))
''')

_them(132, 5, "Cùng một bộ ký tự",
      "Kiểm tra hai chuỗi có được tạo từ cùng một tập ký tự không, không kể số lần dùng. Ví dụ dear và reader đều dùng a, d, e, r.",
      "Hai dòng, mỗi dòng một từ.",
      "YES hoặc NO.",
      [("dear\nreader", "YES")],
      ["abc\nabd"],
      lambda r: xau(r, 8, "abc", 1) + "\n" + xau(r, 8, "abc", 1), loi_giai=r'''
a = input().strip()
b = input().strip()
print("YES" if set(a) == set(b) else "NO")
''')

_them(133, 5, "Thập lục phân sang thập phân",
      "Đổi số hệ 16 sang hệ 10 bằng phương pháp Horner: bắt đầu từ x = 0, với mỗi chữ số từ trái sang phải đặt x = 16x + giá trị của chữ số.",
      "Một chuỗi từ 1 đến 15 chữ số thập lục phân, viết hoa hoặc thường.",
      "Số thập phân.",
      [("3AdE68b1", "987654321")],
      ["0F4D", "0"],
      lambda r: xau(r, 12, "0123456789abcdefABCDEF", 1), loi_giai=r'''
x = 0
for c in input().strip().lower():
    x = 16 * x + "0123456789abcdef".index(c)
print(x)
''')

_them(134, 5, "Đọc số La Mã",
      "Đổi số La Mã (I 1, V 5, X 10, L 50, C 100, D 500, M 1000) thành số thường. Mỗi số từ 1 đến 3999 chỉ có một cách viết đúng: 1999 là MCMXCIX, còn MCMIC không hợp lệ.",
      "Một chuỗi gồm các chữ I V X L C D M.",
      "Giá trị của số, hoặc KHONG HOP LE.",
      [("MCMXCIX", "1999"), ("MCMIC", "KHONG HOP LE")],
      ["IIII", "IV", "MMMCMXCIX"],
      lambda r: r.choice([_la_ma(r.randint(1, 3999)), _la_ma(r.randint(1, 3999)), xau(r, 5, "IVXLC", 1)]), loi_giai=r'''
def viet_la_ma(n):
    kq = ""
    for gia, chu in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                     (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        kq += chu * (n // gia)
        n %= gia
    return kq

s = input().strip()
gia = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
n = 0
for i, c in enumerate(s):
    if i + 1 < len(s) and gia[c] < gia[s[i + 1]]:
        n -= gia[c]
    else:
        n += gia[c]
print(n if 0 < n < 4000 and viet_la_ma(n) == s else "KHONG HOP LE")
''')

_them(135, 5, "Thay thế chuỗi con",
      "Thay mọi chỗ xuất hiện của chuỗi a trong câu bằng chuỗi b. Tìm từ trái sang phải và không tìm lại trong phần vừa thay.",
      "Dòng 1: câu. Dòng 2: a (không rỗng). Dòng 3: b.",
      "Câu sau khi thay.",
      [("ta mo thay em o mot noi em xa lam\nem\nem yeu", "ta mo thay em yeu o mot noi em yeu xa lam")],
      ["aaaaa\naa\nb"],
      lambda r: f"{xau(r, 18, 'ab', 3)}\n{xau(r, 2, 'ab', 1)}\n{xau(r, 3, 'aX', 1)}", loi_giai=r'''
s = input()
a = input()
b = input()
kq, i = "", 0
while i < len(s):
    if s[i:i + len(a)] == a:
        kq += b
        i += len(a)
    else:
        kq += s[i]
        i += 1
print(kq)
''')

_them(136, 5, "Thống kê chữ cái",
      "Đọc nhiều dòng văn bản cho tới khi hết dữ liệu nhập. Đếm số dòng, số từ (cách nhau bởi dấu cách) và số lần xuất hiện của từng chữ cái, không phân biệt hoa thường.",
      "Một hoặc nhiều dòng chữ không dấu.",
      "Dòng 1: số dòng và số từ. Dòng 2: 26 số đếm của các chữ từ A đến Z.",
      [("Ngay xua, ngay xua", "1 4\n4 0 0 0 0 0 2 0 0 0 0 0 0 2 0 0 0 0 0 0 2 0 0 2 2 0")],
      [],
      lambda r: "\n".join(" ".join(xau(r, 7, "abcdeXYZ,.", 1) for _ in range(r.randint(1, 6))) for _ in range(r.randint(1, 4))), loi_giai=r'''
import sys
dong = sys.stdin.read().splitlines()
van_ban = "\n".join(dong).lower()
print(len(dong), len(van_ban.split()))
print(*[van_ban.count(c) for c in "abcdefghijklmnopqrstuvwxyz"])
''')

_them(137, 5, "Tên kiểu danh bạ",
      "Đọc nhiều dòng, mỗi dòng một họ tên từ hai từ trở lên. Viết lại theo kiểu danh bạ: từ cuối, dấu phẩy, từ đầu, rồi chữ cái đầu của các từ đệm kèm dấu chấm.",
      "Một hoặc nhiều dòng.",
      "Mỗi dòng một tên đã viết lại.",
      [("George Frederic Handel\nCarl Philipp Emanuel Bach\nWolfgang Amadeus Mozart", "Handel, George F.\nBach, Carl P. E.\nMozart, Wolfgang A.")],
      ["Alan Turing"],
      lambda r: "\n".join(" ".join(xau(r, 6, "aeioubcd", 2).capitalize() for _ in range(r.randint(2, 4))) for _ in range(r.randint(1, 4))), loi_giai=r'''
import sys
for dong in sys.stdin:
    tu = dong.split()
    print(tu[-1] + ",", tu[0], *[t[0] + "." for t in tu[1:-1]])
''')

_them(139, 5, "Nén run-length",
      "Nén chuỗi bằng cách thay n ký tự a liền nhau (n > 1) bằng số n rồi tới a; ký tự đứng một mình giữ nguyên. Ví dụ aabcccd thành 2ab3cd.",
      "Một chuỗi không chứa chữ số và dấu cách.",
      "Chuỗi đã nén.",
      [("aaabccccddddeeeeeeeeeeeefghhhhhhiiiiaaaabbbbbbc", "3ab4c4d12efg6h4i4a6bc")],
      ["a", "zzzzzzzzzzzz"],
      lambda r: "".join(r.choice("abcd") * r.randint(1, 12) for _ in range(r.randint(1, 8))), loi_giai=r'''
s = input().strip()
kq, i = "", 0
while i < len(s):
    j = i
    while j < len(s) and s[j] == s[i]:
        j += 1
    kq += s[i] if j - i == 1 else str(j - i) + s[i]
    i = j
print(kq)
''')

_them(140, 5, "Kiểm tra mã ISBN-10",
      "Mã ISBN-10 có 10 ký tự và các dấu nối; ký tự cuối có thể là X, nghĩa là 10. Đánh số vị trí từ phải sang trái bắt đầu từ 1, không tính dấu nối. Mã hợp lệ khi tổng của giá trị nhân vị trí chia hết cho 11.",
      "Một mã ISBN (X có thể viết thường).",
      "YES hoặc NO.",
      [("0-131-10370-9", "YES"), ("0-133-62658-x", "YES")],
      ["0-131-10370-8"],
      lambda r: (lambda s: f"{s[0]}-{s[1:4]}-{s[4:]}-" + r.choice([str(r.randint(0, 9)), (lambda k: "X" if k == 10 else str(k))(-sum(int(c) * (10 - i) for i, c in enumerate(s)) % 11)]))(f"{r.randint(0, 10 ** 9 - 1):09d}"), loi_giai=r'''
s = input().strip().upper().replace("-", "")
tong = 0
for i, c in enumerate(reversed(s), 1):
    tong += i * (10 if c == "X" else int(c))
print("YES" if tong % 11 == 0 else "NO")
''')

_them(180, 5, "Tần số các từ",
      "Đọc một văn bản nhiều dòng. Đếm số dòng, số từ và số lần xuất hiện của từng từ, không phân biệt hoa thường. Từ là dãy chữ cái liên tiếp.",
      "Một hoặc nhiều dòng chữ không dấu.",
      "Dòng 1: số dòng và số từ. Sau đó mỗi dòng một từ viết thường và số lần xuất hiện, theo thứ tự gặp lần đầu.",
      [("Goc pho mo coi mua Dong, manh trang mo coi mua Dong\nMua Dong nam ay...", "2 16\ngoc 1\npho 1\nmo 2\ncoi 2\nmua 3\ndong 3\nmanh 1\ntrang 1\nnam 1\nay 1")],
      [],
      lambda r: "\n".join(" ".join(xau(r, 2, "aBb", 1) + r.choice(["", ","]) for _ in range(r.randint(1, 7))) for _ in range(r.randint(1, 4))), loi_giai=r'''
import sys
dong = sys.stdin.read().splitlines()
tu, cac_tu = "", []
for c in "\n".join(dong).lower() + " ":
    if c.isalpha():
        tu += c
    elif tu:
        cac_tu.append(tu)
        tu = ""
dem = {}
for t in cac_tu:
    dem[t] = dem.get(t, 0) + 1
print(len(dong), len(cac_tu))
for t, so in dem.items():
    print(t, so)
''')

_them(181, 5, "Tìm chuỗi trong văn bản",
      "Tìm chuỗi s trong một văn bản nhiều dòng. Với mỗi dòng có s, in số thứ tự dòng và mọi vị trí bắt đầu của s trong dòng đó. Dòng và vị trí đều đếm từ 0; các chỗ xuất hiện được phép chồng lên nhau.",
      "Dòng 1: chuỗi s. Các dòng sau: văn bản.",
      "Mỗi dòng có s in một dòng dạng 0: 14 20, hoặc KHONG CO nếu không dòng nào có.",
      [("khong\nDua nguoi, ta khong dua sang song,\nSao lai thay song o trong long?\nBong chieu khong tham, khong vang vot\nSao day hoang hon trong mat trong?", "0: 14\n2: 11 23")],
      ["aa\naaaa\nb", "z\nabc"],
      lambda r: xau(r, 2, "ab", 1) + "\n" + "\n".join(xau(r, 14, "ab ", 1) + "." for _ in range(r.randint(1, 4))), loi_giai=r'''
import sys
s, *van_ban = sys.stdin.read().splitlines()
co = False
for k, dong in enumerate(van_ban):
    vi_tri = [i for i in range(len(dong)) if dong[i:i + len(s)] == s]
    if vi_tri:
        print(f"{k}:", *vi_tri)
        co = True
if not co:
    print("KHONG CO")
''')

_them(199, 5, "Sắp xếp hồ sơ nhân viên",
      "Mỗi dòng là một hồ sơ dạng mã:tên họ:ngày sinh:lương, tên và họ cách nhau một dấu cách. Sắp xếp theo tên (từ đầu tiên) rồi theo họ. Trong C hãy dùng qsort với hàm so sánh tự viết.",
      "Một hoặc nhiều hồ sơ, mỗi hồ sơ một dòng.",
      "Các hồ sơ sau khi sắp xếp.",
      [("4424:Tom Jones:5/12/66:54335\n2638:Jackie Lee:9/23/44:42500\n1683:Billy Black:9/23/44:336500\n1654:Jackie Chan:7/22/54:65000\n5346:Mary Adams:11/4/63:28765", "1683:Billy Black:9/23/44:336500\n1654:Jackie Chan:7/22/54:65000\n2638:Jackie Lee:9/23/44:42500\n5346:Mary Adams:11/4/63:28765\n4424:Tom Jones:5/12/66:54335")],
      [],
      lambda r: "\n".join(f"{1000 + i}:{t} {h}:{r.randint(1, 12)}/{r.randint(1, 28)}/{r.randint(40, 99)}:{r.randint(20, 99)}000" for i, (t, h) in enumerate(r.sample([(t, h) for t in ("An", "Binh", "Chi") for h in ("Le", "Ngo", "Vu")], r.randint(2, 7)))), loi_giai=r'''
import sys
ho_so = sys.stdin.read().splitlines()
ho_so.sort(key=lambda d: d.split(":")[1].split())
print(*ho_so, sep="\n")
''')


# ---------- Đệ quy ----------

_them(143, 6, "Hàm Ackermann",
      "Viết đệ quy: A(0, m) = m + 1; A(n, 0) = A(n − 1, 1); A(n, m) = A(n − 1, A(n, m − 1)). Đếm cả số lần hàm được gọi.",
      "Hai số nguyên n m (0 ≤ n ≤ 3, 0 ≤ m ≤ 6).",
      "Dòng 1: A(n, m). Dòng 2: số lần gọi hàm, kể cả lần gọi đầu tiên.",
      [("3 6", "509\n172233")],
      ["0 0", "2 0"],
      lambda r: f"{r.randint(0, 3)} {r.randint(0, 4)}", loi_giai=r'''
goi = 0

def A(n, m):
    global goi
    goi += 1
    if n == 0:
        return m + 1
    if m == 0:
        return A(n - 1, 1)
    return A(n - 1, A(n, m - 1))

n, m = map(int, input().split())
print(A(n, m))
print(goi)
''')

_them(146, 6, "Tam giác Pascal",
      "In các hàng 0 đến n của tam giác Pascal: hai đầu mỗi hàng là 1, mỗi số ở giữa bằng tổng hai số ngay trên nó.",
      "Số nguyên n (0 ≤ n ≤ 20).",
      "n + 1 hàng, hàng thứ k có k + 1 số.",
      [("4", "1\n1 1\n1 2 1\n1 3 3 1\n1 4 6 4 1")],
      ["0"],
      lambda r: str(r.randint(1, 15)), loi_giai=r'''
def hang(k):
    if k == 0:
        return [1]
    tren = hang(k - 1)
    return [1] + [tren[i] + tren[i + 1] for i in range(k - 1)] + [1]

n = int(input())
for k in range(n + 1):
    print(*hang(k))
''')

_them(149, 6, "Tìm kiếm nhị phân đệ quy",
      "Mảng gồm các số khác nhau đã sắp xếp tăng. Tìm x bằng cách so với phần tử giữa rồi gọi đệ quy trên nửa trái hoặc nửa phải.",
      "Dòng 1: n. Dòng 2: n số tăng dần. Dòng 3: x.",
      "Chỉ số của x (đếm từ 0), hoặc -1 nếu không có.",
      [("6\n2 3 4 5 6 7\n5", "3")],
      ["1\n5\n5", "3\n1 3 5\n4"],
      lambda r: (lambda a: f"{len(a)}\n{' '.join(map(str, a))}\n{r.choice(a + [r.randint(0, 60)])}")(sorted(r.sample(range(60), r.randint(2, 15)))), loi_giai=r'''
def tim(a, x, trai, phai):
    if trai > phai:
        return -1
    giua = (trai + phai) // 2
    if a[giua] == x:
        return giua
    if a[giua] < x:
        return tim(a, x, giua + 1, phai)
    return tim(a, x, trai, giua - 1)

n = int(input())
a = list(map(int, input().split()))
x = int(input())
print(tim(a, x, 0, n - 1))
''')

_them(157, 6, "Định thức bằng đệ quy",
      "Tính định thức bằng cách khai triển theo hàng đầu: tổng các (−1)ʲ · a[0][j] · det(ma trận bỏ hàng 0 và cột j), với j đếm từ 0.",
      "Dòng 1: n (1 ≤ n ≤ 6). Sau đó là n hàng, mỗi hàng n số nguyên.",
      "Định thức.",
      [("4\n10 -2 3 9\n7 6 2 -10\n9 10 4 -5\n3 -4 -3 -2", "2448")],
      ["1\n-7", "2\n1 2\n2 4"],
      lambda r: (lambda n: f"{n}\n{_mt(r, n, n, -9, 9)}")(r.randint(2, 5)), loi_giai=r'''
def det(a):
    if len(a) == 1:
        return a[0][0]
    tong = 0
    for j in range(len(a)):
        con = [hang[:j] + hang[j + 1:] for hang in a[1:]]
        tong += (-1) ** j * a[0][j] * det(con)
    return tong

n = int(input())
print(det([list(map(int, input().split())) for _ in range(n)]))
''')

_them(158, 6, "Ước chung lớn nhất bằng đệ quy",
      "Dùng công thức Euclid gcd(0, b) = b và gcd(a, b) = gcd(b mod a, a). Phải xử lý cả số 0 và số âm.",
      "Hai số nguyên a b.",
      "Ước chung lớn nhất, hoặc KHONG XAC DINH nếu cả hai số đều bằng 0.",
      [("-18 27", "9"), ("0 0", "KHONG XAC DINH"), ("0 3", "3")],
      ["-4 0"],
      lambda r: _so(r, 2, -200, 200), loi_giai=r'''
def gcd(a, b):
    return b if a == 0 else gcd(b % a, a)

a, b = map(int, input().split())
if a == 0 and b == 0:
    print("KHONG XAC DINH")
else:
    print(gcd(abs(a), abs(b)))
''')

_them(160, 6, "Mọi hoán vị của n chữ cái",
      "Liệt kê n! hoán vị của n chữ cái đầu tiên A, B, C, … bằng đệ quy.",
      "Số nguyên n (1 ≤ n ≤ 6).",
      "Mỗi dòng một hoán vị, theo thứ tự từ điển.",
      [("3", "ABC\nACB\nBAC\nBCA\nCAB\nCBA")],
      ["1"],
      lambda r: str(r.randint(2, 5)), loi_giai=r'''
def lam(dau, con):
    if con == "":
        print(dau)
    for i in range(len(con)):
        lam(dau + con[i], con[:i] + con[i + 1:])

lam("", "ABCDEF"[:int(input())])
''')

_them(162, 6, "Tháp Hà Nội",
      "Chuyển n đĩa từ cọc 1 sang cọc 3, dùng cọc 2 làm trung gian. Mỗi lần chuyển một đĩa và không đặt đĩa lớn lên đĩa nhỏ. In lời giải ít bước nhất.",
      "Số đĩa n (1 ≤ n ≤ 8).",
      "Mỗi bước một dòng: số của đĩa (1 là nhỏ nhất), cọc đi, cọc đến.",
      [("4", "1 1 2\n2 1 3\n1 2 3\n3 1 2\n1 3 1\n2 3 2\n1 1 2\n4 1 3\n1 2 3\n2 2 1\n1 3 1\n3 2 3\n1 1 2\n2 1 3\n1 2 3")],
      ["1"],
      lambda r: str(r.randint(2, 7)), loi_giai=r'''
def chuyen(n, tu, den, tam):
    if n == 0:
        return
    chuyen(n - 1, tu, tam, den)
    print(n, tu, den)
    chuyen(n - 1, tam, den, tu)

chuyen(int(input()), 1, 3, 2)
''')

_them(163, 6, "Luỹ thừa nhanh",
      "Tính xⁿ với khoảng log₂n phép nhân: nếu n chẵn thì xⁿ = (x^(n/2))², nếu n lẻ thì nhân thêm một x. Số mũ âm thì lấy nghịch đảo.",
      "Số thực x khác 0 và số nguyên n.",
      "xⁿ, 6 chữ số sau dấu chấm.",
      [("8.5 -2", "0.013841")],
      ["3 0", "2 30"],
      lambda r: f"{r.choice([-1, 1]) * r.randint(5, 25) / 10} {r.randint(-6, 10)}", loi_giai=r'''
def mu(x, n):
    if n == 0:
        return 1
    nua = mu(x, n // 2)
    return nua * nua * (x if n % 2 else 1)

x, n = input().split()
x, n = float(x), int(n)
print(f"{mu(x, n) if n >= 0 else 1 / mu(x, -n):.6f}")
''')


# ---------- Số phức, phân số, đa thức, bit ----------

_them(164, 7, "Phép tính với số phức",
      "Cho z = a + bi và w = c + di với w khác 0. Tính z + w, z − w, z · w, z / w. Trong C hãy khai báo một struct cho số phức.",
      "Dòng 1: a b. Dòng 2: c d (số thực).",
      "Bốn dòng, mỗi dòng phần thực và phần ảo, 4 chữ số sau dấu chấm.",
      [("3.5 0.7\n4.2 2.6", "7.7000 3.3000\n-0.7000 -1.9000\n12.8800 12.0400\n0.6770 -0.2525")],
      [],
      lambda r: f"{r.randint(-9, 9)} {r.randint(-9, 9)}\n{r.choice([-1, 1]) * r.randint(1, 9)} {r.randint(-9, 9)}", loi_giai=r'''
a, b = map(float, input().split())
c, d = map(float, input().split())
m = c * c + d * d
for thuc, ao in ((a + c, b + d), (a - c, b - d), (a * c - b * d, a * d + b * c), ((a * c + b * d) / m, (b * c - a * d) / m)):
    print(f"{thuc:.4f} {ao:.4f}")
''')

_them(165, 7, "Phép tính với phân số",
      "Tính tổng, hiệu, tích, thương của hai phân số khác 0 và rút gọn kết quả. Trong C hãy khai báo một struct có tử số và mẫu số.",
      "Hai dòng, mỗi dòng tử số và mẫu số, đều khác 0.",
      "Bốn dòng: tổng, hiệu, tích, thương. In dạng tử/mẫu với mẫu dương; mẫu bằng 1 thì chỉ in tử số.",
      [("1 -2\n-3 4", "-5/4\n1/4\n3/8\n2/3")],
      ["1 2\n1 2"],
      lambda r: "\n".join(f"{r.choice([-1, 1]) * r.randint(1, 12)} {r.choice([-1, 1]) * r.randint(1, 12)}" for _ in range(2)), loi_giai=r'''
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def viet(tu, mau):
    g = gcd(abs(tu), abs(mau))
    if mau < 0:
        g = -g
    tu, mau = tu // g, mau // g
    print(tu if mau == 1 else f"{tu}/{mau}")

a, b = map(int, input().split())
c, d = map(int, input().split())
viet(a * d + c * b, b * d)
viet(a * d - c * b, b * d)
viet(a * c, b * d)
viet(a * d, b * c)
''')

_them(166, 7, "Vị trí hai đường tròn",
      "Cho tâm và bán kính của hai đường tròn. Gọi d là khoảng cách hai tâm. So d với tổng và hiệu hai bán kính để biết vị trí của chúng.",
      "Hai dòng, mỗi dòng xC yC R (số thực, R > 0).",
      "TRUNG NHAU, TRONG NHAU, TIEP XUC TRONG, CAT NHAU, TIEP XUC NGOAI hoặc NGOAI NHAU (sai số 0.000001).",
      [("2.23 1.12 1.67\n1.32 2.41 3.25", "TRONG NHAU")],
      ["0 0 5\n0 0 5", "0 0 5\n8 0 3", "0 0 5\n2 0 3", "0 0 5\n0 0 3", "0 0 2\n9 9 1"],
      lambda r: f"0 0 {r.randint(1, 8)}\n{r.randint(-4, 9)} {r.choice([0, 3])} {r.randint(1, 6)}", loi_giai=r'''
x1, y1, r1 = map(float, input().split())
x2, y2, r2 = map(float, input().split())
d = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
tong, hieu, e = r1 + r2, abs(r1 - r2), 1e-6
if d < e and hieu < e:
    print("TRUNG NHAU")
elif abs(d - tong) < e:
    print("TIEP XUC NGOAI")
elif d > tong:
    print("NGOAI NHAU")
elif abs(d - hieu) < e:
    print("TIEP XUC TRONG")
elif d < hieu:
    print("TRONG NHAU")
else:
    print("CAT NHAU")
''')

_them(167, 7, "Nhân đa thức và tính giá trị",
      "Nhân hai đa thức, rồi tính giá trị của tích tại x bằng phương pháp Horner: p = (…((aₙx + aₙ₋₁)x + aₙ₋₂)x + …)x + a₀.",
      "Dòng 1 và 2: các hệ số nguyên của hai đa thức, từ bậc cao xuống bậc 0, hệ số đầu khác 0. Dòng 3: số thực x.",
      "Dòng 1: các hệ số của tích, từ bậc cao xuống. Dòng 2: giá trị tại x, 4 chữ số sau dấu chấm.",
      [("5 -4 7 -2\n3 -2 7\n1.2", "15 -22 64 -48 53 -14\n82.7776")],
      ["2\n3\n0"],
      lambda r: "\n".join(f"{r.randint(1, 9)} {_so(r, r.randint(1, 4), -9, 9)}" for _ in range(2)) + f"\n{r.randint(-20, 20) / 10}", loi_giai=r'''
a = list(map(int, input().split()))
b = list(map(int, input().split()))
x = float(input())
c = [0] * (len(a) + len(b) - 1)
for i, u in enumerate(a):
    for j, v in enumerate(b):
        c[i + j] += u * v
print(*c)
p = 0
for he_so in c:
    p = p * x + he_so
print(f"{p:.4f}")
''')

_them(197, 7, "Bật, xoá, đảo một bit",
      "Các bit của d đánh số từ 0, tính từ bit thấp nhất. Bật bit i của d, xoá bit j của d và đảo bit k của d; mỗi việc làm trên giá trị ban đầu của d.",
      "Dòng 1: số nguyên không âm d. Dòng 2: i j k (0–30).",
      "Ba kết quả trên một dòng.",
      [("12345\n8 5 4", "12601 12313 12329")],
      ["0\n0 0 0"],
      lambda r: f"{r.randint(0, 99999)}\n{_so(r, 3, 0, 17)}", loi_giai=r'''
d = int(input())
i, j, k = map(int, input().split())
print(d | 1 << i, d & ~(1 << j), d ^ 1 << k)
''')


# ---------- Danh sách liên kết và cây ----------

_them(202, 8, "Chèn 0 sau mỗi nút chẵn",
      "Cho một danh sách liên kết đơn. Chèn một nút chứa 0 vào sau mỗi nút có giá trị chẵn của danh sách ban đầu.",
      "Các giá trị của danh sách trên một dòng (ít nhất một số).",
      "Danh sách sau khi chèn.",
      [("1 2 4 3 5 6", "1 2 0 4 0 3 5 6 0")],
      [],
      lambda r: _so(r, r.randint(1, 12), -9, 9), loi_giai=r'''
a = list(map(int, input().split()))
kq = []
for x in a:
    kq.append(x)
    if x % 2 == 0:
        kq.append(0)
print(*kq)
''')

_them(206, 8, "Xoá mọi nút có giá trị cho trước",
      "Xoá mọi nút chứa giá trị x khỏi danh sách liên kết đơn. Nhớ xét cả khi nút đầu bị xoá.",
      "Dòng 1: các giá trị của danh sách. Dòng 2: x.",
      "Danh sách còn lại, hoặc RONG.",
      [("1 2 1 1 3 1 4 1 1\n1", "2 3 4")],
      ["5 5\n5", "1 2\n9"],
      lambda r: _so(r, r.randint(1, 12), 0, 4) + f"\n{r.randint(0, 4)}", loi_giai=r'''
class Nut:
    def __init__(self, gia_tri, tiep=None):
        self.gia_tri = gia_tri
        self.tiep = tiep

gia = Nut(None)                         # nút giả đứng trước nút đầu
cuoi = gia
for x in map(int, input().split()):
    cuoi.tiep = Nut(x)
    cuoi = cuoi.tiep
x = int(input())
p = gia
while p.tiep:
    if p.tiep.gia_tri == x:
        p.tiep = p.tiep.tiep
    else:
        p = p.tiep
kq, p = [], gia.tiep
while p:
    kq.append(p.gia_tri)
    p = p.tiep
if kq:
    print(*kq)
else:
    print("RONG")
''')

_them(207, 8, "Tách danh sách chẵn và lẻ",
      "Lấy lần lượt từng nút ở đầu danh sách và chèn vào đầu của danh sách chẵn hoặc danh sách lẻ.",
      "Các giá trị của danh sách trên một dòng.",
      "Dòng 1: danh sách chẵn. Dòng 2: danh sách lẻ. Danh sách không có nút nào in RONG.",
      [("1 2 3 4 5 6 7 8", "8 6 4 2\n7 5 3 1")],
      ["3"],
      lambda r: _so(r, r.randint(1, 12), 0, 30), loi_giai=r'''
chan, le = [], []
for x in map(int, input().split()):
    if x % 2 == 0:
        chan.insert(0, x)
    else:
        le.insert(0, x)
for ds in (chan, le):
    if ds:
        print(*ds)
    else:
        print("RONG")
''')

_them(208, 8, "Chuyển m nút cuối lên đầu",
      "Chuyển m nút cuối của danh sách liên kết lên đầu, giữ nguyên thứ tự giữa chúng.",
      "Dòng 1: các giá trị của danh sách. Dòng 2: m (0 ≤ m ≤ số nút).",
      "Danh sách mới.",
      [("1 2 3 4 5\n2", "4 5 1 2 3")],
      ["1 2 3\n0", "1 2 3\n3"],
      lambda r: (lambda n: f"{_so(r, n, 0, 50)}\n{r.randint(0, n)}")(r.randint(1, 10)), loi_giai=r'''
a = list(map(int, input().split()))
m = int(input())
k = len(a) - m
print(*a[k:], *a[:k])
''')

_them(210, 8, "Đảo ngược danh sách liên kết",
      "Đảo ngược danh sách liên kết đơn bằng cách đổi chiều từng liên kết, chỉ dùng thêm vài con trỏ. Tìm cả giá trị lớn nhất của danh sách.",
      "Các giá trị của danh sách trên một dòng.",
      "Dòng 1: danh sách đã đảo. Dòng 2: giá trị lớn nhất.",
      [("1 3 5 2 4", "4 2 5 3 1\n5")],
      ["7"],
      lambda r: _so(r, r.randint(2, 12), -30, 30), loi_giai=r'''
class Nut:
    def __init__(self, gia_tri):
        self.gia_tri = gia_tri
        self.tiep = None

dau = cuoi = None
for x in map(int, input().split()):
    moi = Nut(x)
    if dau is None:
        dau = moi
    else:
        cuoi.tiep = moi
    cuoi = moi
truoc, p = None, dau
while p:
    p.tiep, truoc, p = truoc, p, p.tiep
kq, p = [], truoc
while p:
    kq.append(p.gia_tri)
    p = p.tiep
print(*kq)
print(max(kq))
''')

_them(211, 8, "Tách thành các đoạn tăng",
      "Cắt danh sách thành các đoạn liên tiếp dài nhất có thể, trong mỗi đoạn mỗi phần tử lớn hơn hẳn phần tử đứng trước.",
      "Các giá trị của danh sách trên một dòng.",
      "Mỗi đoạn một dòng, theo thứ tự từ đầu danh sách.",
      [("1 2 3 2 3 4 5 4 6", "1 2 3\n2 3 4 5\n4 6")],
      ["3 2 1", "5 5"],
      lambda r: _so(r, r.randint(2, 14), 0, 9), loi_giai=r'''
a = list(map(int, input().split()))
doan = [a[0]]
for x in a[1:]:
    if x > doan[-1]:
        doan.append(x)
    else:
        print(*doan)
        doan = [x]
print(*doan)
''')

_them(214, 8, "Dồn nút chẵn lên đầu",
      "Đổi các liên kết để mọi nút chẵn đứng trước mọi nút lẻ; trong mỗi nhóm giữ nguyên thứ tự ban đầu.",
      "Các giá trị của danh sách trên một dòng.",
      "Danh sách mới.",
      [("3 8 4 1 5 7 6 2", "8 4 6 2 3 1 5 7")],
      ["1 3"],
      lambda r: _so(r, r.randint(1, 12), 0, 30), loi_giai=r'''
a = list(map(int, input().split()))
print(*[x for x in a if x % 2 == 0], *[x for x in a if x % 2 != 0])
''')

_them(215, 8, "Nút ở vị trí lẻ trước, chẵn sau",
      "Đánh số các nút từ 1. Nối các nút ở vị trí 1, 3, 5, … rồi tới các nút ở vị trí 2, 4, 6, …",
      "Các giá trị của danh sách trên một dòng.",
      "Danh sách mới.",
      [("4 3 7 2 6 5 9 8", "4 7 6 9 3 2 5 8")],
      ["1"],
      lambda r: _so(r, r.randint(2, 12), 0, 50), loi_giai=r'''
a = list(map(int, input().split()))
print(*a[::2], *a[1::2])
''')

_them(217, 8, "Đổi chỗ nút k với nút kế tiếp",
      "Đi từ đầu danh sách; gặp nút chứa k thì đổi chỗ nó với nút ngay sau (nếu có) rồi bỏ qua cả hai nút để đi tiếp. Hãy đổi liên kết, không đổi dữ liệu trong nút.",
      "Dòng 1: các giá trị của danh sách. Dòng 2: k.",
      "Danh sách mới.",
      [("1 2 3 1 2 3 1\n1", "2 1 3 2 1 3 1")],
      ["1 1 2\n1"],
      lambda r: _so(r, r.randint(1, 12), 0, 3) + f"\n{r.randint(0, 3)}", loi_giai=r'''
a = list(map(int, input().split()))
k = int(input())
i = 0
while i + 1 < len(a):
    if a[i] == k:
        a[i], a[i + 1] = a[i + 1], a[i]
        i += 1
    i += 1
print(*a)
''')

_them(222, 8, "Duyệt cây BST theo chiều sâu",
      "Chèn lần lượt các số vào cây nhị phân tìm kiếm rỗng (nhỏ hơn sang trái, lớn hơn sang phải), rồi duyệt cây theo ba thứ tự.",
      "Các số khác nhau trên một dòng, theo thứ tự chèn.",
      "Ba dòng: trái – gốc – phải, gốc – trái – phải, trái – phải – gốc.",
      [("9 3 16 14 2 5 4 8 18", "2 3 4 5 8 9 14 16 18\n9 3 2 5 4 8 16 14 18\n2 4 8 5 3 14 18 16 9")],
      ["1", "1 2 3"],
      lambda r: _khac_nhau(r), loi_giai=r'''
def chen(cay, x):                       # cây là [giá trị, trái, phải] hoặc None
    if cay is None:
        return [x, None, None]
    i = 1 if x < cay[0] else 2
    cay[i] = chen(cay[i], x)
    return cay

def lnr(c):
    return lnr(c[1]) + [c[0]] + lnr(c[2]) if c else []

def nlr(c):
    return [c[0]] + nlr(c[1]) + nlr(c[2]) if c else []

def lrn(c):
    return lrn(c[1]) + lrn(c[2]) + [c[0]] if c else []

cay = None
for x in map(int, input().split()):
    cay = chen(cay, x)
print(*lnr(cay))
print(*nlr(cay))
print(*lrn(cay))
''')

_them(223, 8, "Duyệt cây BST theo từng mức",
      "Chèn lần lượt các số vào cây nhị phân tìm kiếm rỗng, rồi duyệt cây theo từng mức từ gốc xuống, mỗi mức từ trái sang phải. Dùng một hàng đợi.",
      "Các số khác nhau trên một dòng, theo thứ tự chèn.",
      "Các số theo thứ tự duyệt.",
      [("9 3 16 14 2 5 4 8 18", "9 3 16 2 5 14 18 4 8")],
      ["1"],
      lambda r: _khac_nhau(r), loi_giai=r'''
so = list(map(int, input().split()))
trai, phai = {}, {}
goc = so[0]
for x in so[1:]:
    p = goc
    while True:
        con = trai if x < p else phai
        if p not in con:
            con[p] = x
            break
        p = con[p]
hang_doi, kq = [goc], []
while hang_doi:
    p = hang_doi.pop(0)
    kq.append(p)
    for con in (trai, phai):
        if p in con:
            hang_doi.append(con[p])
print(*kq)
''')

_them(225, 8, "Các nút ở mức n",
      "Chèn lần lượt các số vào cây nhị phân tìm kiếm rỗng. Tìm các nút ở mức n và tổng của chúng; gốc ở mức 0.",
      "Dòng 1: các số khác nhau, theo thứ tự chèn. Dòng 2: n.",
      "Dòng 1: các nút ở mức n từ trái sang phải, hoặc RONG. Dòng 2: tổng (0 nếu không có nút nào).",
      [("9 3 16 14 2 5 4 8 18\n2", "2 5 14 18\n39")],
      ["5\n0", "5 3\n4"],
      lambda r: _khac_nhau(r) + f"\n{r.randint(0, 4)}", loi_giai=r'''
so = list(map(int, input().split()))
n = int(input())
muc = {}
for x in so:
    # x là con của số lớn hơn trong hai số kề nó đã chèn trước (chèn sau thì nằm sâu hơn)
    duoi = [y for y in muc if y < x]
    tren = [y for y in muc if y > x]
    cha = [muc[max(duoi)]] if duoi else []
    cha += [muc[min(tren)]] if tren else []
    muc[x] = max(cha) + 1 if cha else 0
kq = sorted(x for x in muc if muc[x] == n)
if kq:
    print(*kq)
else:
    print("RONG")
print(sum(kq))
''')

_them(226, 8, "Mức của một nút",
      "Chèn lần lượt các số vào cây nhị phân tìm kiếm rỗng. Cho biết nút chứa x ở mức nào; gốc ở mức 0.",
      "Dòng 1: các số khác nhau, theo thứ tự chèn. Dòng 2: x.",
      "Mức của x, hoặc KHONG CO nếu cây không chứa x.",
      [("9 3 16 14 2 5 4 8 18\n5", "2")],
      ["1 2 3\n9"],
      lambda r: _khac_nhau(r) + f"\n{r.randint(1, 40)}", loi_giai=r'''
so = list(map(int, input().split()))
x = int(input())
trai, phai = {}, {}
goc = so[0]
for y in so[1:]:
    p = goc
    while p is not None:
        cha, con = p, trai if y < p else phai
        p = con.get(p)
    con[cha] = y
muc, p = 0, goc
while p is not None and p != x:
    p = (trai if x < p else phai).get(p)
    muc += 1
print("KHONG CO" if p is None else muc)
''')

_them(227, 8, "Cha chung gần nhất",
      "Chèn lần lượt các số vào cây nhị phân tìm kiếm rỗng. Tìm nút sâu nhất có cả x và y nằm trong cây con của nó. Nếu một nút là tổ tiên của nút kia thì chính nó là đáp án.",
      "Dòng 1: các số khác nhau, theo thứ tự chèn. Dòng 2: x y, đều có trong cây.",
      "Giá trị của nút cha chung gần nhất.",
      [("9 3 16 14 2 5 4 8 18\n4 14", "9"), ("9 3 16 14 2 5 4 8 18\n16 14", "16"), ("9 3 16 14 2 5 4 8 18\n4 2", "3")],
      [],
      lambda r: (lambda s: f"{s}\n{' '.join(r.sample(s.split(), 2))}")(_khac_nhau(r, 2)), loi_giai=r'''
so = list(map(int, input().split()))
x, y = sorted(map(int, input().split()))
# cha chung là số nằm giữa x và y được chèn sớm nhất
print(next(v for v in so if x <= v <= y))
''')

_them(228, 8, "Đường đi giữa hai nút",
      "Chèn lần lượt các số vào cây nhị phân tìm kiếm rỗng. Tìm đường đi theo các cạnh của cây từ nút x tới nút y.",
      "Dòng 1: các số khác nhau, theo thứ tự chèn. Dòng 2: x y, đều có trong cây.",
      "Các nút trên đường đi, từ x tới y.",
      [("9 3 16 14 2 5 4 8 18\n5 18", "5 3 9 16 18"), ("9 3 16 14 2 5 4 8 18\n2 4", "2 3 5 4"), ("9 3 16 14 2 5 4 8 18\n9 14", "9 16 14")],
      [],
      lambda r: (lambda s: f"{s}\n{' '.join(r.sample(s.split(), 2))}")(_khac_nhau(r, 2)), loi_giai=r'''
so = list(map(int, input().split()))
x, y = map(int, input().split())
trai, phai = {}, {}
for v in so[1:]:
    p = so[0]
    while p is not None:
        cha, con = p, trai if v < p else phai
        p = con.get(p)
    con[cha] = v

def tu_goc(v):
    duong = [so[0]]
    while duong[-1] != v:
        p = duong[-1]
        duong.append((trai if v < p else phai)[p])
    return duong

a, b = tu_goc(x), tu_goc(y)
chung = 0
while chung < min(len(a), len(b)) and a[chung] == b[chung]:
    chung += 1
print(*reversed(a[chung - 1:]), *b[chung:])
''')

from . import bai_tap_tt  # noqa: E402  bài tập theo từng thuật toán, tự thêm vào BAI_TAP
from . import bai_tap_it  # noqa: E402  bài tập SQL, Git, Docker, hệ điều hành
from . import bai_tap_nc  # noqa: E402  bài tập nhập môn, khoa học máy tính, an ninh mạng
from . import bai_tap_nhung  # noqa: E402  bài tập lập trình nhúng, có thêm lời giải C
from . import bai_tap_ai  # noqa: E402  bài tập kỹ sư AI
from . import bai_tap_prompt  # noqa: E402  bài tập prompt engineering
from . import bai_tap_devops  # noqa: E402  bài tập DevOps
from . import bai_tap_harness  # noqa: E402  bài tập harness engineering
from . import bai_tap_an_ninh  # noqa: E402  bài tập kỹ sư an ninh mạng
from . import bai_tap_rust  # noqa: E402  bài tập Rust; cũng nạp lời giải Rust cho các bài khác
