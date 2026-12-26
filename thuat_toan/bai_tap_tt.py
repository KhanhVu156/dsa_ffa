"""
BÀI TẬP THEO TỪNG THUẬT TOÁN

Mỗi bài gắn với một bài học (khoá trong DANH_MUC), có mức khó 1–3 và gợi ý từng bước.
Cùng khuôn và cùng cách chấm với bai_tap.py; tệp đó nạp tệp này ở cuối.
"""

import math

from .bai_tap import BAI_TAP, _day, _hcn, _so

BAI_THEO_BAI_HOC = {}   # khoá bài học -> [khoá bài tập]


def _tt(khoa, bai, muc, ten, de, vao, ra, mau, them, goi_y, sinh, loi_giai, dau="tt_"):
    khoa = dau + khoa
    BAI_TAP[khoa] = {"so": None, "bai": bai, "muc": muc, "ten": ten, "de": de, "vao": vao, "ra": ra, "mau": mau, "them": them,
                     "goi_y": goi_y, "sinh": sinh, "loi_giai": loi_giai.strip("\n"), "khoang_trang": False}
    BAI_THEO_BAI_HOC.setdefault(bai, []).append(khoa)


# ---------- Sinh dữ liệu ----------
def _canh(r, n, day=1.2, c=None):
    """Đồ thị vô hướng n đỉnh, khoảng n * day cạnh; c: trọng số lớn nhất."""
    cap = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    chon = r.sample(cap, max(1, min(len(cap), round(n * day * r.uniform(0.6, 1.4)))))
    return f"{n} {len(chon)}\n" + "\n".join(f"{u} {v}" + (f" {r.randint(1, c)}" if c else "") for u, v in chon)


def _cung(r, n, a, b, xuoi=False):
    """Đồ thị có hướng, trọng số trong [a, b]; xuoi: không có chu trình."""
    thu_tu = r.sample(range(1, n + 1), n)
    cap = [(thu_tu[i], thu_tu[j]) for i in range(n) for j in range(n) if i < j or (i != j and not xuoi)]
    chon = r.sample(cap, min(len(cap), r.randint(n - 1, 2 * n - 2)))
    return f"{n} {len(chon)}\n" + "\n".join(f"{u} {v} {r.randint(a, b)}" for u, v in chon)


def _doan(r):
    n = r.randint(3, 9)
    dau = [r.randint(0, 20) for _ in range(n)]
    return f"{n}\n" + "\n".join(f"{s} {s + r.randint(1, 8)}" for s in dau)


def _luoi(r, chu):
    n, m = r.randint(2, 7), r.randint(2, 8)
    return f"{n} {m}\n" + "\n".join("".join(r.choice(chu) for _ in range(m)) for _ in range(n))


def _me_cung(r):
    n, m = r.randint(3, 7), r.randint(3, 8)
    o = [r.choice("....#") for _ in range(n * m)]
    s, e = r.sample(range(n * m), 2)
    o[s], o[e] = "S", "E"
    return f"{n} {m}\n" + "\n".join("".join(o[i:i + m]) for i in range(0, n * m, m))


def _bieu_thuc(r, sau):
    if sau == 0 or r.random() < 0.2:
        return str(r.randint(0, 20))
    s = _bieu_thuc(r, sau - 1) + r.choice("+-*") + _bieu_thuc(r, sau - 1)
    return f"({s})" if r.random() < 0.5 else s


def _day_mot_tang(r):
    """Dãy chỉ có một dãy con tăng đạt tổng lớn nhất."""
    while True:
        a = [r.randint(1, 40) for _ in range(r.randint(4, 11))]
        dem = [{x: 1} for x in a]               # dem[i]: tổng -> số dãy tăng kết thúc ở i
        for i, x in enumerate(a):
            for j in range(i):
                if a[j] < x:
                    for t, d in dem[j].items():
                        dem[i][t + x] = dem[i].get(t + x, 0) + d
        lon = max(max(d) for d in dem)
        if sum(d.get(lon, 0) for d in dem) == 1:
            return f"{len(a)}\n{' '.join(map(str, a))}"


def _cay(r, gia_tri):
    """(duyệt trước, duyệt giữa) của một cây ngẫu nhiên có duyệt giữa là gia_tri."""
    if not gia_tri:
        return [], []
    g = r.randrange(len(gia_tri))
    (t1, g1), (t2, g2) = _cay(r, gia_tri[:g]), _cay(r, gia_tri[g + 1:])
    return [gia_tri[g], *t1, *t2], [*g1, gia_tri[g], *g2]


def _duyet_truoc(r):
    a = _cay(r, sorted(r.sample(range(1, 60), r.randint(4, 10))))[0]
    if r.random() < 0.5:
        i, j = r.sample(range(len(a)), 2)
        a[i], a[j] = a[j], a[i]
    return f"{len(a)}\n{' '.join(map(str, a))}"


def _hai_duyet(r):
    n = r.randint(3, 11)
    truoc, giua = _cay(r, r.sample(range(1, 60), n))
    return f"{n}\n{' '.join(map(str, truoc))}\n{' '.join(map(str, giua))}"


# ---------- Bài tập ----------

_tt("cat_vuong", "euclid", 1, "Cắt giấy thành ô vuông",
    "Một tờ giấy a × b được cắt hết thành các ô vuông bằng nhau, cạnh nguyên và lớn nhất có thể. Hỏi được bao nhiêu ô vuông?",
    "Hai số nguyên a b, từ 1 đến 10⁹.",
    "Số ô vuông.",
    [("12 18", "6"), ("7 5", "35")],
    ["1 1", "1000000000 1000000000", "999999937 1000000000"],
    ("Cạnh ô vuông phải chia hết cả a lẫn b.",
     "Cạnh lớn nhất là UCLN của a và b; mỗi chiều có a // g và b // g ô."),
    lambda r: (lambda g: f"{g * r.randint(1, 40)} {g * r.randint(1, 40)}")(r.randint(1, 60)), r'''
a, b = map(int, input().split())
x, y = a, b
while y:
    x, y = y, x % y
print((a // x) * (b // x))
''')

_tt("den_nhay", "euclid", 2, "Các đèn cùng nháy",
    "Có n đèn, đèn thứ i nháy sau mỗi t_i giây. Lúc 0 giây tất cả cùng nháy. Sau ít nhất bao nhiêu giây thì tất cả lại cùng nháy?",
    "Dòng 1: n. Dòng 2: n số nguyên dương t_i, không quá 60.",
    "Số giây ít nhất.",
    [("3\n4 6 10", "60"), ("2\n7 7", "7")],
    ["1\n1", "5\n1 2 3 4 5"],
    ("Đáp án là bội chung nhỏ nhất của các t_i.",
     "Gộp dần từng số: BCNN(a, b) = a // UCLN(a, b) * b."),
    lambda r: _day(r, 2, 5, 1, 30), r'''
from math import gcd
input()
kq = 1
for t in map(int, input().split()):
    kq = kq // gcd(kq, t) * t
print(kq)
''')

_tt("dem_nguyen_to", "nguyen_to", 2, "Đếm số nguyên tố trong đoạn",
    "Cho nhiều đoạn [a, b]. Với mỗi đoạn, đếm các số nguyên tố nằm trong đoạn đó.",
    "Dòng 1: q, số đoạn. Mỗi dòng sau: a b với 1 ≤ a ≤ b ≤ 5000.",
    "Mỗi đoạn một dòng: số lượng số nguyên tố.",
    [("3\n1 10\n14 16\n2 2", "4\n0\n1")],
    ["2\n1 1\n1 5000"],
    ("Sàng một lần cho mọi số tới 5000 thay vì kiểm tra lại từng số cho từng đoạn.",
     "Lưu P[i] là số nguyên tố không quá i; đáp án là P[b] − P[a − 1]."),
    lambda r: (lambda q: f"{q}\n" + "\n".join("{} {}".format(*sorted((r.randint(1, 5000), r.randint(1, 5000)))) for _ in range(q)))(r.randint(1, 8)), r'''
N = 5000
la = [False, False] + [True] * (N - 1)
for i in range(2, int(N ** 0.5) + 1):
    if la[i]:
        for j in range(i * i, N + 1, i):
            la[j] = False
P = [0] * (N + 1)
for i in range(1, N + 1):
    P[i] = P[i - 1] + la[i]
for _ in range(int(input())):
    a, b = map(int, input().split())
    print(P[b] - P[a - 1])
''')

_tt("doan_max", "doan_con", 1, "Chuỗi ngày lãi nhất",
    "Mỗi ngày cửa hàng lãi hoặc lỗ một số tiền. Chọn một số ngày liên tiếp, ít nhất một ngày, để tổng tiền lớn nhất.",
    "Dòng 1: n. Dòng 2: n số nguyên.",
    "Tổng lớn nhất.",
    [("8\n-2 1 -3 4 -1 2 1 -5", "6"), ("3\n-4 -1 -7", "-1")],
    ["1\n5", "4\n1 2 3 4"],
    ("Với mỗi ngày i, hỏi: đoạn tốt nhất kết thúc đúng ở i là bao nhiêu?",
     "Đoạn đó hoặc nối tiếp đoạn tốt nhất kết thúc ở i − 1, hoặc bắt đầu lại từ i."),
    lambda r: _day(r, 3, 15), r'''
input()
a = list(map(int, input().split()))
cuoi = tot = a[0]
for x in a[1:]:
    cuoi = max(x, cuoi + x)
    tot = max(tot, cuoi)
print(tot)
''')

_tt("doan_vong", "doan_con", 3, "Đoạn lớn nhất trên vòng tròn",
    "Các số được viết quanh một vòng tròn, số cuối đứng cạnh số đầu. Tìm tổng lớn nhất của một đoạn liên tiếp gồm từ 1 đến n số.",
    "Dòng 1: n. Dòng 2: n số nguyên.",
    "Tổng lớn nhất.",
    [("5\n8 -1 -3 -4 9", "17"), ("3\n-3 -2 -5", "-2")],
    ["1\n-7", "4\n5 -9 5 5"],
    ("Đoạn vắt qua chỗ nối chính là cả vòng bỏ đi một đoạn không vắt qua.",
     "Đáp án là max(đoạn lớn nhất, tổng − đoạn nhỏ nhất); nếu mọi số đều âm thì chỉ lấy vế đầu."),
    lambda r: _day(r, 3, 14), r'''
input()
a = list(map(int, input().split()))
lon = nho = a[0]
tot_lon = tot_nho = a[0]
for x in a[1:]:
    lon = max(x, lon + x)
    nho = min(x, nho + x)
    tot_lon = max(tot_lon, lon)
    tot_nho = min(tot_nho, nho)
print(tot_lon if tot_lon < 0 else max(tot_lon, sum(a) - tot_nho))
''')

_tt("bac_hong", "fibonacci", 2, "Leo cầu thang có bậc hỏng",
    "Cầu thang có n bậc. Mỗi bước lên 1 hoặc 2 bậc và không được đặt chân lên bậc hỏng. Đếm số cách lên tới bậc n.",
    "Dòng 1: n và m, số bậc hỏng. Dòng 2: m bậc hỏng khác nhau, từ 1 đến n − 1.",
    "Số cách.",
    [("5 1\n3", "2"), ("6 2\n2 5", "1")],
    ["4 2\n1 2", "40 1\n20"],
    ("Muốn đứng ở bậc i, bước trước đó phải ở bậc i − 1 hoặc i − 2.",
     "f(i) = f(i − 1) + f(i − 2), riêng bậc hỏng có f(i) = 0; f(0) = 1."),
    lambda r: (lambda n, m: f"{n} {m}\n" + " ".join(map(str, r.sample(range(1, n), m))))(r.randint(5, 16), r.randint(1, 2)), r'''
n, m = map(int, input().split())
hong = set(map(int, input().split()))
truoc, nay = 0, 1
for i in range(1, n + 1):
    truoc, nay = nay, 0 if i in hong else truoc + nay
print(nay)
''')

_tt("cap_tong", "dem_cap", 1, "Đếm cặp có tổng cho trước",
    "Đếm số cặp vị trí i < j sao cho a[i] + a[j] = X.",
    "Dòng 1: n X. Dòng 2: n số nguyên.",
    "Số cặp.",
    [("5 6\n1 5 3 3 3", "4"), ("4 100\n1 2 3 4", "0")],
    ["4 0\n0 0 0 0"],
    ("Khi đang đứng ở a[j], số cần tìm ở bên trái là X − a[j].",
     "Dùng từ điển đếm số lần mỗi giá trị đã xuất hiện, tra trước rồi mới thêm a[j]."),
    lambda r: (lambda n: f"{n} {r.randint(-6, 12)}\n{_so(r, n, -5, 9)}")(r.randint(4, 15)), r'''
n, X = map(int, input().split())
da_co, dem = {}, 0
for x in map(int, input().split()):
    dem += da_co.get(X - x, 0)
    da_co[x] = da_co.get(x, 0) + 1
print(dem)
''')

_tt("bo_ba", "dem_cap", 3, "Bộ ba có tổng bằng 0",
    "Liệt kê các bộ ba giá trị a ≤ b ≤ c lấy từ ba vị trí khác nhau và có tổng bằng 0. Mỗi bộ ba giá trị chỉ in một lần.",
    "Dòng 1: n ≥ 3. Dòng 2: n số nguyên.",
    "Mỗi bộ ba một dòng, theo thứ tự tăng dần. Không có thì in KHONG CO.",
    [("6\n-1 0 1 2 -1 -4", "-1 -1 2\n-1 0 1"), ("3\n1 2 3", "KHONG CO")],
    ["4\n0 0 0 0"],
    ("Sắp xếp trước. Cố định a, bài toán còn lại là tìm hai số có tổng −a.",
     "Dùng hai con trỏ ở hai đầu phần còn lại; bỏ qua giá trị trùng để không in lặp."),
    lambda r: _day(r, 5, 12, -6, 6), r'''
n = int(input())
a = sorted(map(int, input().split()))
co = False
for i in range(n - 2):
    if i and a[i] == a[i - 1]:
        continue
    j, k = i + 1, n - 1
    while j < k:
        s = a[i] + a[j] + a[k]
        if s == 0:
            print(a[i], a[j], a[k])
            co = True
        if s <= 0:
            j += 1
            while j < k and a[j] == a[j - 1]:
                j += 1
        else:
            k -= 1
if not co:
    print("KHONG CO")
''')

_tt("so_lan_doi", "noi_bot", 1, "Số lần đổi chỗ của nổi bọt",
    "Sắp xếp nổi bọt đổi chỗ hai phần tử kề nhau khi phần tử trước lớn hơn phần tử sau. In số lần đổi chỗ và dãy sau lượt đầu tiên.",
    "Dòng 1: n. Dòng 2: n số nguyên.",
    "Dòng 1: tổng số lần đổi chỗ. Dòng 2: dãy sau lượt duyệt đầu.",
    [("5\n5 1 4 2 8", "4\n1 4 2 5 8"), ("3\n3 2 1", "3\n2 1 3")],
    ["1\n9", "4\n1 2 3 4"],
    ("Một lượt duyệt so sánh a[j] với a[j + 1] lần lượt từ trái sang phải.",
     "Lưu lại bản sao của dãy sau lượt đầu, rồi lặp tới khi có một lượt không đổi chỗ nào."),
    lambda r: _day(r, 4, 12), r'''
input()
a = list(map(int, input().split()))
tong, dau = 0, None
while True:
    doi = 0
    for j in range(len(a) - 1):
        if a[j] > a[j + 1]:
            a[j], a[j + 1] = a[j + 1], a[j]
            doi += 1
    dau = dau or a[:]
    tong += doi
    if not doi:
        break
print(tong)
print(*dau)
''')

_tt("ba_phan", "nhanh", 1, "Phân hoạch ba phần",
    "Cho dãy số và số chốt p. Viết các số nhỏ hơn p, rồi các số bằng p, rồi các số lớn hơn p. Trong mỗi phần giữ nguyên thứ tự ban đầu.",
    "Dòng 1: n p. Dòng 2: n số nguyên.",
    "Dãy sau khi phân hoạch, trên một dòng.",
    [("7 4\n9 4 1 4 7 2 5", "1 2 4 4 9 7 5"), ("3 0\n1 2 3", "1 2 3")],
    ["1 1\n1"],
    ("Đây là bước chia của sắp xếp nhanh khi có nhiều số bằng nhau.",
     "Duyệt một lần và bỏ mỗi số vào một trong ba danh sách, rồi nối lại."),
    lambda r: (lambda n: f"{n} {r.randint(1, 9)}\n{_so(r, n, 1, 9)}")(r.randint(4, 14)), r'''
n, p = map(int, input().split())
be, bang, lon = [], [], []
for x in map(int, input().split()):
    (be if x < p else bang if x == p else lon).append(x)
print(*be, *bang, *lon)
''')

_tt("ghep_so", "bon_sap_xep", 3, "Ghép thành số lớn nhất",
    "Cho n số nguyên không âm. Xếp chúng cạnh nhau theo thứ tự nào đó để được số lớn nhất.",
    "Dòng 1: n. Dòng 2: n số.",
    "Số lớn nhất ghép được, không có số 0 thừa ở đầu.",
    [("5\n3 30 34 5 9", "9534330"), ("2\n0 0", "0")],
    ["1\n10", "3\n12 121 1"],
    ("Sắp theo giá trị là sai: với 3 và 30 thì 330 lớn hơn 303.",
     "Đặt x trước y khi chuỗi x + y lớn hơn chuỗi y + x."),
    lambda r: _day(r, 3, 7, 0, 130), r'''
from functools import cmp_to_key
input()
a = input().split()
a.sort(key=cmp_to_key(lambda x, y: (x + y < y + x) - (x + y > y + x)))
print(int("".join(a)))
''')

_tt("dem_x", "tim_kiem", 1, "Đếm số lần xuất hiện",
    "Cho dãy đã sắp tăng dần. Với mỗi câu hỏi x, cho biết x xuất hiện mấy lần.",
    "Dòng 1: n q. Dòng 2: n số tăng dần. Dòng 3: q số cần hỏi.",
    "Mỗi câu hỏi một số, cách nhau bởi dấu cách.",
    [("7 3\n1 2 2 2 5 7 7\n2 7 4", "3 2 0")],
    ["1 2\n5\n5 6"],
    ("Tìm nhị phân vị trí đầu tiên có giá trị ≥ x.",
     "Số lần xuất hiện = (vị trí đầu có giá trị > x) − (vị trí đầu có giá trị ≥ x)."),
    lambda r: (lambda n, q: f"{n} {q}\n{' '.join(map(str, sorted(r.randint(1, 9) for _ in range(n))))}\n{_so(r, q, 0, 10)}")(r.randint(4, 16), r.randint(2, 6)), r'''
def dau_tien(a, x, bang):
    trai, phai = 0, len(a)
    while trai < phai:
        giua = (trai + phai) // 2
        if a[giua] < x or (bang and a[giua] == x):
            trai = giua + 1
        else:
            phai = giua
    return trai

input()
a = list(map(int, input().split()))
print(*[dau_tien(a, x, True) - dau_tien(a, x, False) for x in map(int, input().split())])
''')

_tt("xoay", "tim_kiem", 2, "Dãy tăng bị xoay",
    "Một dãy tăng dần gồm các số khác nhau bị xoay: một đoạn ở đầu được chuyển xuống cuối. Tìm vị trí của x, đánh số từ 0.",
    "Dòng 1: n x. Dòng 2: n số khác nhau.",
    "Vị trí của x, hoặc -1 nếu không có.",
    [("7 0\n4 5 6 7 0 1 2", "4"), ("5 3\n4 5 6 1 2", "-1")],
    ["1 1\n1", "2 1\n3 1"],
    ("Chia đôi tại giữa: luôn có ít nhất một nửa vẫn tăng dần.",
     "Kiểm tra x có nằm trong khoảng giá trị của nửa tăng dần đó không, rồi bỏ nửa còn lại."),
    lambda r: (lambda s, k: f"{len(s)} {r.choice(s + [0])}\n{' '.join(map(str, s[k:] + s[:k]))}")(sorted(r.sample(range(1, 60), 9)), r.randint(0, 8)), r'''
n, x = map(int, input().split())
a = list(map(int, input().split()))
trai, phai, kq = 0, n - 1, -1
while trai <= phai:
    g = (trai + phai) // 2
    if a[g] == x:
        kq = g
        break
    if a[trai] <= a[g]:
        if a[trai] <= x < a[g]:
            phai = g - 1
        else:
            trai = g + 1
    elif a[g] < x <= a[phai]:
        trai = g + 1
    else:
        phai = g - 1
print(kq)
''')

_tt("cho_hang", "tim_kiem", 3, "Tải trọng tàu nhỏ nhất",
    "Các kiện hàng phải chở theo đúng thứ tự cho trước. Mỗi ngày tàu chở một số kiện liên tiếp có tổng khối lượng không quá tải trọng. Tìm tải trọng nhỏ nhất để chở hết trong D ngày.",
    "Dòng 1: n D. Dòng 2: n khối lượng nguyên dương.",
    "Tải trọng nhỏ nhất.",
    [("10 5\n1 2 3 4 5 6 7 8 9 10", "15"), ("3 3\n5 9 2", "9")],
    ["4 1\n3 2 2 4"],
    ("Nếu tải trọng C đủ thì mọi tải trọng lớn hơn cũng đủ, nên tìm nhị phân được trên C.",
     "C nằm giữa kiện nặng nhất và tổng khối lượng; đếm số ngày cho một C bằng cách chất tham lam."),
    lambda r: (lambda n: f"{n} {r.randint(1, n)}\n{_so(r, n, 1, 30)}")(r.randint(3, 12)), r'''
n, D = map(int, input().split())
a = list(map(int, input().split()))

def so_ngay(C):
    ngay, tai = 1, 0
    for x in a:
        if tai + x > C:
            ngay, tai = ngay + 1, 0
        tai += x
    return ngay

trai, phai = max(a), sum(a)
while trai < phai:
    giua = (trai + phai) // 2
    if so_ngay(giua) <= D:
        phai = giua
    else:
        trai = giua + 1
print(trai)
''')

_tt("thu_k", "tron_day", 2, "Phần tử thứ k của hai dãy",
    "Cho hai dãy đã sắp tăng dần. Tìm số đứng thứ k khi trộn hai dãy thành một dãy tăng dần.",
    "Dòng 1: n m k, với 1 ≤ k ≤ n + m. Dòng 2: n số. Dòng 3: m số.",
    "Số thứ k.",
    [("4 3 5\n1 4 6 9\n2 3 7", "6"), ("1 1 1\n8\n8", "8")],
    ["2 3 5\n1 2\n3 4 5"],
    ("Không cần tạo cả dãy trộn; chỉ cần đi k bước.",
     "Mỗi bước lấy số nhỏ hơn ở đầu hai dãy; nhớ trường hợp một dãy đã hết."),
    lambda r: (lambda n, m: f"{n} {m} {r.randint(1, n + m)}\n" + "\n".join(" ".join(map(str, sorted(r.randint(1, 50) for _ in range(c)))) for c in (n, m)))(r.randint(1, 8), r.randint(1, 8)), r'''
n, m, k = map(int, input().split())
a = list(map(int, input().split()))
b = list(map(int, input().split()))
i = j = 0
for _ in range(k):
    if j == m or (i < n and a[i] <= b[j]):
        kq = a[i]
        i += 1
    else:
        kq = b[j]
        j += 1
print(kq)
''')

_tt("hay_gap", "top_k", 2, "K số xuất hiện nhiều nhất",
    "In k giá trị xuất hiện nhiều lần nhất. Hai giá trị xuất hiện bằng nhau thì số nhỏ hơn đứng trước.",
    "Dòng 1: n k, k không vượt quá số giá trị khác nhau. Dòng 2: n số nguyên.",
    "k giá trị trên một dòng.",
    [("8 2\n1 1 1 2 2 3 3 5", "1 2"), ("3 3\n9 7 8", "7 8 9")],
    ["1 1\n4"],
    ("Trước hết đếm số lần xuất hiện của từng giá trị bằng từ điển.",
     "Sắp theo cặp (−số lần, giá trị); hoặc dùng đống giữ k phần tử nếu dữ liệu lớn."),
    lambda r: (lambda a: f"{len(a)} {r.randint(1, len(set(a)))}\n{' '.join(map(str, a))}")([r.randint(1, 7) for _ in range(r.randint(5, 18))]), r'''
n, k = map(int, input().split())
dem = {}
for x in map(int, input().split()):
    dem[x] = dem.get(x, 0) + 1
print(*sorted(dem, key=lambda x: (-dem[x], x))[:k])
''')

_tt("xep_hang", "sinh_vien", 1, "Bảng xếp hạng",
    "Xếp hạng thí sinh theo điểm giảm dần; bằng điểm thì tên đứng trước trong bảng chữ cái xếp trên. Thí sinh bằng điểm có cùng hạng, hạng = 1 + số người có điểm cao hơn.",
    "Dòng 1: n. Mỗi dòng sau: tên (chữ thường không dấu) và điểm.",
    "Mỗi dòng: hạng và tên.",
    [("4\nlan 8\nan 9\nbinh 8\ncuc 5", "1 an\n2 binh\n2 lan\n4 cuc")],
    ["1\nmy 0", "3\nc 5\nb 5\na 5"],
    ("Sắp theo cặp khoá (−điểm, tên).",
     "Khi duyệt dãy đã sắp, hạng chỉ đổi khi điểm khác người ngay trước."),
    lambda r: (lambda t: f"{len(t)}\n" + "\n".join(f"{x} {r.randint(4, 9)}" for x in t))(r.sample("an binh cuc dung giang hoa khoa lan minh nga".split(), r.randint(3, 8))), r'''
n = int(input())
ds = []
for _ in range(n):
    ten, diem = input().split()
    ds.append((-int(diem), ten))
ds.sort()
hang = 0
for i, (diem, ten) in enumerate(ds):
    if i == 0 or diem != ds[i - 1][0]:
        hang = i + 1
    print(hang, ten)
''')

_tt("gop_doan", "nhanh", 2, "Gộp các khoảng chồng nhau",
    "Cho n khoảng [a, b]. Gộp những khoảng có điểm chung thành một khoảng.",
    "Dòng 1: n. Mỗi dòng sau: a b với a ≤ b.",
    "Các khoảng sau khi gộp, mỗi khoảng một dòng, theo a tăng dần.",
    [("4\n1 3\n8 10\n2 6\n15 18", "1 6\n8 10\n15 18"), ("2\n1 4\n4 5", "1 5")],
    ["1\n2 2", "3\n1 9\n2 3\n4 5"],
    ("Sắp các khoảng theo điểm đầu; khi đó chỉ cần so với khoảng vừa gộp gần nhất.",
     "Nếu điểm đầu ≤ điểm cuối của khoảng gần nhất thì kéo dài nó tới max hai điểm cuối."),
    lambda r: (lambda n: f"{n}\n" + "\n".join((lambda a: f"{a} {a + r.randint(0, 8)}")(r.randint(0, 40)) for _ in range(n)))(r.randint(2, 9)), r'''
ds = sorted(tuple(map(int, input().split())) for _ in range(int(input())))
kq = [list(ds[0])]
for a, b in ds[1:]:
    if a <= kq[-1][1]:
        kq[-1][1] = max(kq[-1][1], b)
    else:
        kq.append([a, b])
for a, b in kq:
    print(a, b)
''')

_tt("khong_11", "nhi_phan", 1, "Xâu nhị phân không có hai số 1 kề nhau",
    "Liệt kê theo thứ tự từ điển mọi xâu nhị phân độ dài n không chứa 11.",
    "Số nguyên n, từ 1 đến 8.",
    "Mỗi xâu một dòng.",
    [("3", "000\n001\n010\n100\n101"), ("1", "0\n1")],
    ["8"],
    ("Đặt từng ký tự từ trái sang phải; thử 0 trước rồi tới 1.",
     "Chỉ thử 1 khi ký tự ngay trước không phải là 1."),
    lambda r: str(r.randint(2, 7)), r'''
n = int(input())

def dat(s):
    if len(s) == n:
        print(s)
        return
    dat(s + "0")
    if s[-1:] != "1":
        dat(s + "1")

dat("")
''')

_tt("chon_k", "to_hop", 2, "Chọn k số có tổng S",
    "Đếm số cách chọn k vị trí khác nhau sao cho tổng các số ở đó bằng S.",
    "Dòng 1: n k S, n ≤ 14. Dòng 2: n số nguyên.",
    "Số cách chọn.",
    [("5 2 6\n1 5 3 3 2", "2"), ("4 3 0\n1 2 3 4", "0")],
    ["3 3 6\n1 2 3"],
    ("Duyệt mọi tổ hợp chập k của n vị trí.",
     "Hàm thu(i, con, tong): từ vị trí i trở đi còn phải chọn con số nữa; mỗi vị trí lấy hoặc bỏ."),
    lambda r: (lambda n: f"{n} {r.randint(1, 4)} {r.randint(5, 20)}\n{_so(r, n, 0, 9)}")(r.randint(5, 11)), r'''
n, k, S = map(int, input().split())
a = list(map(int, input().split()))

def thu(i, con, tong):
    if con == 0:
        return tong == S
    if n - i < con:
        return 0
    return thu(i + 1, con - 1, tong + a[i]) + thu(i + 1, con, tong)

print(int(thu(0, k, 0)))
''')

_tt("hoan_vi_sau", "hoan_vi", 2, "Hoán vị kế tiếp",
    "Cho một hoán vị của 1..n. In hoán vị đứng ngay sau nó theo thứ tự từ điển.",
    "Dòng 1: n. Dòng 2: hoán vị.",
    "Hoán vị kế tiếp, hoặc HET nếu đã là hoán vị cuối.",
    [("4\n1 3 4 2", "1 4 2 3"), ("3\n3 2 1", "HET")],
    ["1\n1", "5\n1 2 3 5 4"],
    ("Tìm vị trí i lớn nhất có a[i] < a[i + 1]; phần sau i đang giảm dần.",
     "Đổi a[i] với số nhỏ nhất lớn hơn nó ở phần sau, rồi đảo ngược phần sau."),
    lambda r: (lambda n: f"{n}\n{' '.join(map(str, r.sample(range(1, n + 1), n)))}")(r.randint(3, 8)), r'''
n = int(input())
a = list(map(int, input().split()))
i = n - 2
while i >= 0 and a[i] > a[i + 1]:
    i -= 1
if i < 0:
    print("HET")
else:
    j = n - 1
    while a[j] < a[i]:
        j -= 1
    a[i], a[j] = a[j], a[i]
    print(*a[:i + 1], *reversed(a[i + 1:]))
''')

_tt("hoan_vi_k", "hoan_vi", 3, "Hoán vị thứ k",
    "Xếp mọi hoán vị của 1..n theo thứ tự từ điển và đánh số từ 1. In hoán vị thứ k mà không liệt kê các hoán vị trước nó.",
    "Hai số n k, với n ≤ 15 và 1 ≤ k ≤ n!.",
    "Hoán vị thứ k.",
    [("3 4", "2 3 1"), ("4 24", "4 3 2 1")],
    ["1 1", "15 1307674368000"],
    ("Cố định số đầu tiên thì còn (n − 1)! hoán vị; các hoán vị chia thành n khối bằng nhau.",
     "Đổi k thành k − 1; chỉ số khối là k // (n − 1)!, phần dư dùng cho các vị trí sau."),
    lambda r: (lambda n: f"{n} {r.randint(1, math.factorial(n))}")(r.randint(3, 8)), r'''
from math import factorial
n, k = map(int, input().split())
con = list(range(1, n + 1))
k -= 1
kq = []
for i in range(n - 1, -1, -1):
    vt, k = divmod(k, factorial(i))
    kq.append(con.pop(vt))
print(*kq)
''')

_tt("hau_cam", "hau", 3, "Xếp hậu trên bàn cờ có ô cấm",
    "Đếm số cách đặt n quân hậu lên bàn cờ n × n để không quân nào ăn quân nào và không quân nào đứng trên ô cấm. Ô cấm không chặn đường đi của hậu.",
    "Dòng 1: n ≤ 7. Tiếp theo n dòng, mỗi dòng n ký tự: . là ô trống, # là ô cấm.",
    "Số cách đặt.",
    [("4\n....\n....\n....\n....", "2"), ("5\n#....\n.....\n.....\n.....\n.....", "8")],
    ["1\n#"],
    ("Mỗi hàng có đúng một quân hậu, nên đặt lần lượt từng hàng.",
     "Đánh dấu cột, h + c và h − c đã dùng; bỏ qua ô cấm; gỡ dấu khi quay lui."),
    lambda r: (lambda n: f"{n}\n" + "\n".join("".join(r.choice(".....#") for _ in range(n)) for _ in range(n)))(r.randint(4, 7)), r'''
n = int(input())
ban = [input().strip() for _ in range(n)]
cot, xuoi, nguoc = set(), set(), set()

def dat(h):
    if h == n:
        return 1
    dem = 0
    for c in range(n):
        if ban[h][c] == "#" or c in cot or h + c in xuoi or h - c in nguoc:
            continue
        cot.add(c); xuoi.add(h + c); nguoc.add(h - c)
        dem += dat(h + 1)
        cot.remove(c); xuoi.remove(h + c); nguoc.remove(h - c)
    return dem

print(dat(0))
''')

_tt("sinh_ngoac", "ngoac", 2, "Sinh mọi dãy ngoặc đúng",
    "Liệt kê theo thứ tự từ điển mọi dãy ngoặc đúng gồm n cặp ngoặc tròn; ký tự ( đứng trước ).",
    "Số nguyên n, từ 1 đến 6.",
    "Mỗi dãy một dòng.",
    [("3", "((()))\n(()())\n(())()\n()(())\n()()()"), ("1", "()")],
    ["6"],
    ("Theo dõi số ngoặc mở và số ngoặc đóng đã viết.",
     "Được viết ( khi chưa đủ n; được viết ) khi số đóng còn nhỏ hơn số mở."),
    lambda r: str(r.randint(2, 5)), r'''
n = int(input())

def viet(s, mo, dong):
    if dong == n:
        print(s)
        return
    if mo < n:
        viet(s + "(", mo + 1, dong)
    if dong < mo:
        viet(s + ")", mo, dong + 1)

viet("", 0, 0)
''')

_tt("dem_tap_con", "tap_con", 2, "Đếm tập con có tổng S",
    "Có bao nhiêu cách chọn một số vị trí, có thể không chọn vị trí nào, để tổng các số được chọn bằng S?",
    "Dòng 1: n S, n ≤ 60, S ≤ 500. Dòng 2: n số nguyên dương.",
    "Số cách chọn.",
    [("5 5\n1 2 3 4 5", "3"), ("3 0\n1 1 1", "1")],
    ["4 100\n1 2 3 4", "40 20\n1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1"],
    ("Thử hết 2ⁿ tập con sẽ quá chậm khi n = 60; hãy đếm theo tổng.",
     "f[s] là số cách có tổng s; với mỗi số x, duyệt s từ S giảm về x rồi cộng f[s − x] vào f[s]."),
    lambda r: (lambda n: f"{n} {r.randint(3, 25)}\n{_so(r, n, 1, 9)}")(r.randint(4, 12)), r'''
n, S = map(int, input().split())
f = [1] + [0] * S
for x in map(int, input().split()):
    for s in range(S, x - 1, -1):
        f[s] += f[s - x]
print(f[S])
''')

_tt("phan_hoach", "phan_tich", 2, "Phân tích thành các số khác nhau",
    "Liệt kê mọi cách viết n thành tổng các số nguyên dương khác nhau, viết giảm dần.",
    "Số nguyên n, từ 1 đến 15.",
    "Mỗi cách một dòng, các số cách nhau bởi dấu cách. Cách có số đầu lớn hơn đứng trước; bằng nhau thì xét số kế tiếp.",
    [("6", "6\n5 1\n4 2\n3 2 1"), ("1", "1")],
    ["15"],
    ("Số chọn sau phải nhỏ hơn số chọn trước, nên truyền giới hạn đó vào hàm đệ quy.",
     "Ở mỗi bước thử x từ min(còn lại, giới hạn) giảm về 1, rồi gọi tiếp với giới hạn x − 1."),
    lambda r: str(r.randint(3, 12)), r'''
n = int(input())

def viet(con, gioi_han, cac_so):
    if con == 0:
        print(*cac_so)
        return
    for x in range(min(con, gioi_han), 0, -1):
        viet(con - x, x - 1, cac_so + [x])

viet(n, n, [])
''')

_tt("buoc_ha_noi", "ha_noi", 3, "Bước thứ k của Tháp Hà Nội",
    "Chuyển n đĩa từ cọc A sang cọc C với ít bước nhất, cọc B làm trung gian. Cho biết bước thứ k chuyển đĩa nào, từ cọc nào sang cọc nào. Đĩa 1 nhỏ nhất.",
    "Hai số n k, với n ≤ 50 và 1 ≤ k ≤ 2ⁿ − 1.",
    "Số hiệu đĩa, cọc đi, cọc đến.",
    [("3 4", "3 A C"), ("2 1", "1 A B")],
    ["1 1", "50 1125899906842623"],
    ("Lời giải gồm ba phần: 2ⁿ⁻¹ − 1 bước chuyển n − 1 đĩa, một bước chuyển đĩa n, rồi lại 2ⁿ⁻¹ − 1 bước.",
     "So k với 2ⁿ⁻¹ để biết nó thuộc phần nào, rồi chỉ đi vào phần đó."),
    lambda r: (lambda n: f"{n} {r.randint(1, 2 ** n - 1)}")(r.randint(2, 9)), r'''
n, k = map(int, input().split())
tu, den, tam = "A", "C", "B"
while k != 2 ** (n - 1):
    if k < 2 ** (n - 1):
        den, tam = tam, den
    else:
        k -= 2 ** (n - 1)
        tu, tam = tam, tu
    n -= 1
print(n, tu, den)
''')

_tt("so_mau", "to_mau", 3, "Số màu ít nhất",
    "Tô màu các đỉnh sao cho hai đỉnh kề nhau khác màu. Tìm số màu ít nhất.",
    "Dòng 1: n m, n ≤ 8. Mỗi dòng sau: hai đỉnh kề nhau, đánh số từ 1.",
    "Số màu ít nhất.",
    [("4 5\n1 2\n2 3\n3 4\n4 1\n1 3", "3"), ("3 1\n1 2", "2")],
    ["2 0", "4 6\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4"],
    ("Thử lần lượt k = 1, 2, 3… và hỏi: tô được bằng k màu không?",
     "Tô từng đỉnh, thử các màu chưa có ở đỉnh kề; chỉ cho dùng tối đa một màu mới để khỏi xét trùng."),
    lambda r: _canh(r, r.randint(4, 8)), r'''
n, m = map(int, input().split())
ke = [set() for _ in range(n)]
for _ in range(m):
    u, v = map(int, input().split())
    ke[u - 1].add(v - 1)
    ke[v - 1].add(u - 1)

def to(v, k, mau):
    if v == n:
        return True
    cam = {mau[u] for u in ke[v] if u < v}
    return any(to(v + 1, k, mau + [c]) for c in range(min(k, max(mau, default=-1) + 2)) if c not in cam)

print(next(k for k in range(1, n + 1) if to(0, k, [])))
''')

_tt("to_hop_mod", "pascal", 1, "Tổ hợp chia lấy dư",
    "Tính số tổ hợp chập k của n, lấy dư cho m.",
    "Ba số n k m, với 0 ≤ k ≤ n ≤ 300 và 2 ≤ m ≤ 10⁹.",
    "C(n, k) mod m.",
    [("5 2 7", "3"), ("10 0 9", "1")],
    ["300 150 1000000000", "6 6 2"],
    ("Không chia được khi đang lấy dư, nên dùng công thức cộng thay cho giai thừa.",
     "Mỗi hàng của tam giác Pascal suy ra từ hàng trước: C(i, j) = C(i − 1, j − 1) + C(i − 1, j)."),
    lambda r: (lambda n: f"{n} {r.randint(0, n)} {r.randint(10, 10000)}")(r.randint(6, 60)), r'''
n, k, m = map(int, input().split())
hang = [1]
for i in range(n):
    hang = [1] + [(hang[j] + hang[j + 1]) % m for j in range(i)] + [1]
print(hang[k] % m)
''')

_tt("mu_mod", "luy_thua_mod", 1, "Luỹ thừa rất lớn",
    "Tính aᵇ mod m với b có thể rất lớn. Hãy tự viết phép luỹ thừa nhanh.",
    "Ba số a b m, với 1 ≤ a, m ≤ 10⁹ và 0 ≤ b ≤ 10¹⁸.",
    "aᵇ mod m.",
    [("2 10 1000", "24"), ("7 0 5", "1")],
    ["123456789 1000000000000000000 1000000000", "5 3 1"],
    ("Nhân b lần thì không bao giờ xong; mỗi bước hãy giảm b còn một nửa.",
     "Nếu b lẻ thì nhân kết quả với a; sau đó a = a² mod m và b = b // 2."),
    lambda r: f"{r.randint(2, 999)} {r.randint(1, 10 ** r.randint(1, 15))} {r.randint(2, 10 ** 6)}", r'''
a, b, m = map(int, input().split())
kq = 1 % m
a %= m
while b:
    if b & 1:
        kq = kq * a % m
    a = a * a % m
    b >>= 1
print(kq)
''')

_tt("it_xu", "doi_tien", 2, "Trả tiền bằng ít đồng nhất",
    "Mỗi mệnh giá có vô số đồng. Tìm số đồng ít nhất để trả đúng số tiền S.",
    "Dòng 1: n S. Dòng 2: n mệnh giá nguyên dương.",
    "Số đồng ít nhất, hoặc -1 nếu không trả được.",
    [("3 6\n1 3 4", "2"), ("2 3\n2 4", "-1")],
    ["1 0\n5", "3 999\n7 50 200"],
    ("Luôn lấy đồng lớn nhất có thể sai: với 1, 3, 4 và S = 6 thì 3 + 3 tốt hơn 4 + 1 + 1.",
     "f[s] = 1 + min f[s − c] với mọi mệnh giá c ≤ s; f[0] = 0."),
    lambda r: (lambda c: f"{len(c)} {r.randint(5, 60)}\n{' '.join(map(str, c))}")(r.sample(range(2, 20), r.randint(2, 4))), r'''
n, S = map(int, input().split())
xu = list(map(int, input().split()))
vo_cung = S + 1
f = [0] + [vo_cung] * S
for s in range(1, S + 1):
    for c in xu:
        if c <= s:
            f[s] = min(f[s], f[s - c] + 1)
print(f[S] if f[S] < vo_cung else -1)
''')

_tt("dem_cach_doi", "doi_tien", 3, "Đếm số cách đổi tiền",
    "Mỗi mệnh giá có vô số đồng. Đếm số cách trả đúng S; hai cách chỉ khác nhau thứ tự đồng tiền được tính là một.",
    "Dòng 1: n S. Dòng 2: n mệnh giá khác nhau.",
    "Số cách.",
    [("3 5\n1 2 5", "4"), ("1 3\n2", "0")],
    ["2 0\n3 7"],
    ("Nếu duyệt tổng ở vòng ngoài, 1 + 2 và 2 + 1 sẽ bị đếm hai lần.",
     "Duyệt mệnh giá ở vòng ngoài, tổng s tăng dần ở vòng trong: f[s] += f[s − c]."),
    lambda r: (lambda c: f"{len(c)} {r.randint(5, 40)}\n{' '.join(map(str, c))}")(r.sample(range(1, 12), r.randint(2, 4))), r'''
n, S = map(int, input().split())
f = [1] + [0] * S
for c in map(int, input().split()):
    for s in range(c, S + 1):
        f[s] += f[s - c]
print(f[S])
''')

_tt("nhieu_viec", "hoat_dong", 1, "Dự nhiều buổi nhất",
    "Có n buổi học, buổi i diễn ra từ s_i đến f_i. Hai buổi dự được cả hai nếu một buổi kết thúc trước hoặc đúng lúc buổi kia bắt đầu. Dự được nhiều nhất mấy buổi?",
    "Dòng 1: n. Mỗi dòng sau: s f với s < f.",
    "Số buổi nhiều nhất.",
    [("4\n1 3\n2 5\n4 7\n6 8", "2"), ("2\n1 2\n2 3", "2")],
    ["1\n0 9"],
    ("Buổi nên chọn trước là buổi kết thúc sớm nhất, vì nó để lại nhiều thời gian nhất.",
     "Sắp theo giờ kết thúc; nhận một buổi nếu s ≥ giờ kết thúc của buổi vừa nhận."),
    lambda r: _doan(r), r'''
ds = sorted((tuple(map(int, input().split())) for _ in range(int(input()))), key=lambda x: x[1])
het, dem = float("-inf"), 0
for s, f in ds:
    if s >= het:
        dem += 1
        het = f
print(dem)
''')

_tt("so_phong", "hoat_dong", 2, "Số phòng họp ít nhất",
    "Có n cuộc họp, cuộc i chiếm phòng từ s_i đến f_i. Phòng vừa trống lúc f thì dùng ngay được cho cuộc bắt đầu lúc f. Cần ít nhất mấy phòng?",
    "Dòng 1: n. Mỗi dòng sau: s f với s < f.",
    "Số phòng ít nhất.",
    [("3\n0 30\n5 10\n15 20", "2"), ("2\n1 4\n4 6", "1")],
    ["1\n3 4", "3\n1 9\n1 9\n1 9"],
    ("Số phòng cần dùng là số cuộc họp nhiều nhất cùng diễn ra tại một thời điểm.",
     "Đổi mỗi cuộc thành hai mốc: +1 lúc s và −1 lúc f; sắp theo giờ, cùng giờ thì −1 trước."),
    lambda r: _doan(r), r'''
moc = []
for _ in range(int(input())):
    s, f = map(int, input().split())
    moc += [(s, 1), (f, -1)]
dang = nhieu = 0
for _, d in sorted(moc):
    dang += d
    nhieu = max(nhieu, dang)
print(nhieu)
''')

_tt("noi_day", "huffman", 2, "Nối dây với chi phí ít nhất",
    "Nối hai sợi dây tốn chi phí bằng tổng độ dài của chúng. Tìm chi phí ít nhất để nối n sợi thành một.",
    "Dòng 1: n. Dòng 2: n độ dài nguyên dương.",
    "Chi phí ít nhất.",
    [("4\n4 3 2 6", "29"), ("1\n9", "0")],
    ["2\n5 5"],
    ("Sợi nối càng sớm càng bị tính nhiều lần, nên nối hai sợi ngắn nhất trước, giống cây Huffman.",
     "Dùng đống cực tiểu: lấy ra hai sợi ngắn nhất, cộng chi phí, đẩy sợi mới vào."),
    lambda r: _day(r, 3, 12, 1, 30), r'''
import heapq
input()
a = list(map(int, input().split()))
heapq.heapify(a)
chi_phi = 0
while len(a) > 1:
    x = heapq.heappop(a) + heapq.heappop(a)
    chi_phi += x
    heapq.heappush(a, x)
print(chi_phi)
''')

_tt("tang_dai", "lis", 2, "Dãy con tăng dài nhất",
    "Xoá một số phần tử, giữ nguyên thứ tự phần còn lại, để được dãy tăng nghiêm ngặt dài nhất. In độ dài đó.",
    "Dòng 1: n. Dòng 2: n số nguyên.",
    "Độ dài lớn nhất.",
    [("8\n10 9 2 5 3 7 101 18", "4"), ("3\n5 5 5", "1")],
    ["1\n1", "4\n4 3 2 1"],
    ("f[i] là độ dài tốt nhất của dãy kết thúc đúng ở a[i].",
     "Nhanh hơn: giữ duoi[k], số cuối nhỏ nhất của dãy tăng dài k + 1, và tìm nhị phân chỗ đặt mỗi số."),
    lambda r: _day(r, 5, 18, 1, 40), r'''
from bisect import bisect_left
input()
duoi = []
for x in map(int, input().split()):
    i = bisect_left(duoi, x)
    duoi[i:i + 1] = [x]
print(len(duoi))
''')

_tt("tang_nang", "lis", 3, "Dãy con tăng có tổng lớn nhất",
    "Chọn một dãy con tăng nghiêm ngặt có tổng lớn nhất. In tổng đó và chính dãy con; dữ liệu bảo đảm chỉ có một dãy đạt tổng lớn nhất.",
    "Dòng 1: n. Dòng 2: n số nguyên dương.",
    "Dòng 1: tổng. Dòng 2: dãy con.",
    [("6\n1 101 2 3 100 4", "106\n1 2 3 100"), ("3\n9 8 7", "9\n9")],
    ["1\n5"],
    ("Dãy dài nhất chưa chắc có tổng lớn nhất; hãy đặt f[i] là tổng lớn nhất của dãy kết thúc ở a[i].",
     "Lưu truoc[i] là phần tử đứng trước a[i] trong dãy tốt nhất, rồi lần ngược để in."),
    lambda r: _day_mot_tang(r), r'''
n = int(input())
a = list(map(int, input().split()))
f, truoc = a[:], [-1] * n
for i in range(n):
    for j in range(i):
        if a[j] < a[i] and f[j] + a[i] > f[i]:
            f[i], truoc[i] = f[j] + a[i], j
i = f.index(max(f))
print(f[i])
kq = []
while i >= 0:
    kq.append(a[i])
    i = truoc[i]
print(*reversed(kq))
''')

_tt("ba_lo", "cai_tui_qhd", 2, "Xếp ba lô",
    "Mỗi đồ vật có khối lượng và giá trị, chỉ có một chiếc. Chọn các đồ vật có tổng khối lượng không quá W để tổng giá trị lớn nhất.",
    "Dòng 1: n W. Mỗi dòng sau: khối lượng và giá trị.",
    "Tổng giá trị lớn nhất.",
    [("3 5\n2 3\n3 4\n4 5", "7"), ("2 1\n2 9\n3 9", "0")],
    ["3 50\n10 60\n20 100\n30 120"],
    ("Chọn theo tỉ số giá trị trên khối lượng có thể sai vì không cắt được đồ vật.",
     "f[w] là giá trị lớn nhất với sức chứa w; duyệt w giảm dần để mỗi đồ vật chỉ dùng một lần."),
    lambda r: (lambda n: f"{n} {r.randint(5, 40)}\n" + "\n".join(f"{r.randint(1, 15)} {r.randint(1, 50)}" for _ in range(n)))(r.randint(2, 10)), r'''
n, W = map(int, input().split())
f = [0] * (W + 1)
for _ in range(n):
    kl, gt = map(int, input().split())
    for w in range(W, kl - 1, -1):
        f[w] = max(f[w], f[w - kl] + gt)
print(f[W])
''')

_tt("chia_deu", "chia_hai", 2, "Chia đồ cho hai người",
    "Chia n món đồ cho hai người sao cho chênh lệch tổng giá trị nhỏ nhất.",
    "Dòng 1: n. Dòng 2: n giá trị nguyên dương, tổng không quá 5000.",
    "Chênh lệch nhỏ nhất.",
    [("4\n1 6 11 5", "1"), ("1\n7", "7")],
    ["2\n4 4"],
    ("Nếu một người nhận tổng s thì chênh lệch là |T − 2s|, với T là tổng tất cả.",
     "Tìm mọi tổng s tạo được bằng quy hoạch động, rồi lấy s ≤ T // 2 lớn nhất."),
    lambda r: _day(r, 3, 12, 1, 60), r'''
input()
a = list(map(int, input().split()))
T = sum(a)
duoc = {0}
for x in a:
    duoc |= {s + x for s in duoc}
print(min(abs(T - 2 * s) for s in duoc))
''')

_tt("chung_dai", "lcs", 2, "Xâu con chung dài nhất",
    "Tìm độ dài lớn nhất của một dãy ký tự xuất hiện trong cả hai xâu theo đúng thứ tự, không cần liền nhau.",
    "Hai dòng, mỗi dòng một xâu chữ thường.",
    "Độ dài lớn nhất.",
    [("abcbdab\nbdcaba", "4"), ("abc\nxyz", "0")],
    ["a\na"],
    ("Xét hai ký tự cuối: giống nhau thì chắc chắn dùng được cả hai; khác nhau thì bỏ một trong hai.",
     "f[i][j] = f[i−1][j−1] + 1 nếu x[i] = y[j], ngược lại là max(f[i−1][j], f[i][j−1])."),
    lambda r: "\n".join("".join(r.choice("abcd") for _ in range(r.randint(3, 11))) for _ in range(2)), r'''
x, y = input().strip(), input().strip()
tren = [0] * (len(y) + 1)
for a in x:
    nay = [0]
    for j, b in enumerate(y):
        nay.append(tren[j] + 1 if a == b else max(tren[j + 1], nay[j]))
    tren = nay
print(tren[-1])
''')

_tt("sua_chinh_ta", "edit", 2, "Gợi ý sửa chính tả",
    "Mỗi lần sửa được thêm, xoá hoặc thay một ký tự. Trong từ điển cho sẵn, tìm từ cần ít lần sửa nhất để biến từ gõ sai thành từ đó.",
    "Dòng 1: từ gõ sai. Dòng 2: các từ trong từ điển.",
    "Từ gần nhất và số lần sửa; bằng nhau thì lấy từ đứng trước trong dòng 2.",
    [("helo\nhelp hello world", "help 1"), ("cat\ncat dog", "cat 0")],
    ["abc\nx"],
    ("Tính khoảng cách chỉnh sửa giữa từ gõ sai và từng từ.",
     "f[i][j] là số lần sửa ít nhất giữa i ký tự đầu và j ký tự đầu; hàng 0 và cột 0 là j và i."),
    lambda r: "".join(r.choice("abc") for _ in range(r.randint(2, 6))) + "\n" + " ".join("".join(r.choice("abc") for _ in range(r.randint(2, 7))) for _ in range(r.randint(2, 5))), r'''
def khoang_cach(x, y):
    tren = list(range(len(y) + 1))
    for i, a in enumerate(x, 1):
        nay = [i]
        for j, b in enumerate(y, 1):
            nay.append(min(tren[j] + 1, nay[-1] + 1, tren[j - 1] + (a != b)))
        tren = nay
    return tren[-1]

sai = input().strip()
kq = min(input().split(), key=lambda tu: khoang_cach(sai, tu))
print(kq, khoang_cach(sai, kq))
''')

_tt("luoi_da", "luoi", 1, "Đếm đường đi trên lưới có đá",
    "Đi từ ô trên trái tới ô dưới phải, mỗi bước sang phải hoặc xuống dưới, không vào ô có đá. Đếm số đường đi.",
    "Dòng 1: n m. Tiếp theo n dòng, mỗi dòng m ký tự: . là trống, # là đá.",
    "Số đường đi.",
    [("3 3\n...\n.#.\n...", "2"), ("1 3\n.#.", "0")],
    ["1 1\n#", "1 1\n."],
    ("Số đường tới một ô bằng số đường tới ô bên trên cộng số đường tới ô bên trái.",
     "Ô có đá có 0 đường; ô xuất phát có 1 đường nếu nó trống."),
    lambda r: (lambda n, m: f"{n} {m}\n" + "\n".join("".join(r.choice("......#") for _ in range(m)) for _ in range(n)))(r.randint(2, 7), r.randint(2, 7)), r'''
n, m = map(int, input().split())
f = [1] + [0] * (m - 1)
for _ in range(n):
    for j, o in enumerate(input().strip()):
        f[j] = 0 if o == "#" else f[j] + (f[j - 1] if j else 0)
print(f[-1])
''')

_tt("nghich_the", "sap_xep_tron", 2, "Đếm nghịch thế",
    "Nghịch thế là cặp i < j có a[i] > a[j]. Đếm số nghịch thế của dãy.",
    "Dòng 1: n. Dòng 2: n số nguyên.",
    "Số nghịch thế.",
    [("5\n2 4 1 3 5", "3"), ("3\n3 2 1", "3")],
    ["1\n1", "4\n7 7 7 7"],
    ("Xét mọi cặp tốn n² phép so sánh; hãy đếm ngay trong lúc trộn hai nửa đã sắp.",
     "Khi lấy một số từ nửa phải, nó nhỏ hơn mọi số còn lại ở nửa trái: cộng thêm số lượng đó."),
    lambda r: _day(r, 5, 40), r'''
def tron(a):
    if len(a) < 2:
        return a, 0
    g = len(a) // 2
    (x, d1), (y, d2) = tron(a[:g]), tron(a[g:])
    kq, i, dem = [], 0, d1 + d2
    for v in y:
        while i < len(x) and x[i] <= v:
            kq.append(x[i])
            i += 1
        dem += len(x) - i
        kq.append(v)
    return kq + x[i:], dem

input()
print(tron(list(map(int, input().split())))[1])
''')

_tt("nhan_day", "nhan_ma_tran", 3, "Đặt ngoặc khi nhân ma trận",
    "Ma trận thứ i có cỡ d[i−1] × d[i]. Nhân ma trận p × q với q × r tốn p·q·r phép nhân. Tìm số phép nhân ít nhất để tính cả tích.",
    "Dòng 1: số ma trận n. Dòng 2: n + 1 số d[0] … d[n].",
    "Số phép nhân ít nhất.",
    [("3\n10 30 5 60", "4500"), ("1\n4 5", "0")],
    ["4\n1 2 3 4 5"],
    ("Phép nhân cuối cùng luôn ghép hai nhóm liên tiếp, i..k và k+1..j.",
     "f[i][j] = min theo k của f[i][k] + f[k+1][j] + d[i−1]·d[k]·d[j]; tính từ đoạn ngắn tới đoạn dài."),
    lambda r: (lambda n: f"{n}\n{_so(r, n + 1, 1, 30)}")(r.randint(2, 7)), r'''
from functools import lru_cache
n = int(input())
d = list(map(int, input().split()))

@lru_cache(None)
def f(i, j):
    if i == j:
        return 0
    return min(f(i, k) + f(k + 1, j) + d[i - 1] * d[k] * d[j] for k in range(i, j))

print(f(1, n))
''')

_tt("bo_ngoac", "ngoac_ngan_xep", 1, "Bỏ ít ngoặc nhất",
    "Cho một dãy gồm các ký tự ( và ). Phải xoá ít nhất bao nhiêu ký tự để dãy còn lại là dãy ngoặc đúng? Dãy rỗng cũng là đúng.",
    "Một dòng gồm các ký tự ( và ).",
    "Số ký tự phải xoá.",
    [("())(()", "2"), ("(())", "0")],
    [")", ")))((("],
    ("Gặp ) mà không còn ( nào đang chờ thì chắc chắn phải xoá dấu ) đó.",
     "Đáp án = số ) thừa + số ( còn chờ ở cuối; chỉ có một loại ngoặc nên một biến đếm là đủ."),
    lambda r: "".join(r.choice("()") for _ in range(r.randint(4, 16))), r'''
cho = thua = 0
for c in input().strip():
    if c == "(":
        cho += 1
    elif cho:
        cho -= 1
    else:
        thua += 1
print(cho + thua)
''')

_tt("ngoac_dai", "ngoac_ngan_xep", 3, "Đoạn ngoặc đúng dài nhất",
    "Tìm độ dài đoạn liên tiếp dài nhất là dãy ngoặc đúng.",
    "Một dòng gồm các ký tự ( và ).",
    "Độ dài lớn nhất, có thể bằng 0.",
    [(")()())", "4"), ("(((", "0")],
    ["()", "()(()"],
    ("Cho vào ngăn xếp vị trí của các ngoặc, không phải bản thân ký tự.",
     "Giữ ở đáy ngăn xếp vị trí của dấu ) thừa gần nhất; sau mỗi lần ghép cặp, độ dài là i − đỉnh ngăn xếp."),
    lambda r: "".join(r.choice("()") for _ in range(r.randint(6, 20))), r'''
nx, dai = [-1], 0
for i, c in enumerate(input().strip()):
    if c == "(":
        nx.append(i)
    else:
        nx.pop()
        if nx:
            dai = max(dai, i - nx[-1])
        else:
            nx.append(i)
print(dai)
''')

_tt("may_tinh", "bieu_thuc", 3, "Máy tính bỏ túi",
    "Tính giá trị biểu thức gồm số nguyên không âm, các phép + - * và dấu ngoặc tròn. Không dùng eval.",
    "Một dòng là biểu thức, không có dấu cách.",
    "Giá trị của biểu thức.",
    [("2+3*(4-1)", "11"), ("10-3-2", "5")],
    ["7", "((2))*(1-5)"],
    ("Dùng hai ngăn xếp: một cho số, một cho phép toán.",
     "Trước khi đẩy một phép toán, hãy tính hết các phép đang chờ có độ ưu tiên lớn hơn hoặc bằng nó."),
    lambda r: _bieu_thuc(r, 3), r'''
def tinh():
    y, x, p = so.pop(), so.pop(), phep.pop()
    so.append(x + y if p == "+" else x - y if p == "-" else x * y)

s = input().strip()
uu_tien = {"(": 0, "+": 1, "-": 1, "*": 2}
so, phep, i = [], [], 0
while i < len(s):
    c = s[i]
    if c.isdigit():
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1
        so.append(int(s[i:j]))
        i = j
        continue
    if c == "(":
        phep.append(c)
    elif c == ")":
        while phep[-1] != "(":
            tinh()
        phep.pop()
    else:
        while phep and uu_tien[phep[-1]] >= uu_tien[c]:
            tinh()
        phep.append(c)
    i += 1
while phep:
    tinh()
print(so[0])
''')

_tt("dao_nhom", "dslk", 2, "Đảo danh sách theo nhóm",
    "Chia danh sách thành các nhóm k phần tử liên tiếp từ đầu và đảo ngược từng nhóm. Nhóm cuối không đủ k phần tử thì giữ nguyên.",
    "Dòng 1: n k. Dòng 2: n số nguyên.",
    "Danh sách sau khi đảo.",
    [("7 3\n1 2 3 4 5 6 7", "3 2 1 6 5 4 7"), ("4 2\n1 2 3 4", "2 1 4 3")],
    ["2 3\n1 2", "3 1\n1 2 3"],
    ("Với danh sách liên kết, đảo một nhóm nghĩa là lần lượt đổi hướng mũi tên của k nút.",
     "Phải đếm đủ k nút trước rồi mới đảo; nhớ nối nút cuối của nhóm trước với nút đầu mới của nhóm này."),
    lambda r: (lambda n: f"{n} {r.randint(1, 5)}\n{_so(r, n, 1, 50)}")(r.randint(3, 14)), r'''
n, k = map(int, input().split())
a = list(map(int, input().split()))
for i in range(0, n - k + 1, k):
    a[i:i + k] = a[i:i + k][::-1]
print(*a)
''')

_tt("nguoi_cuoi", "josephus", 2, "Người ở lại cuối cùng",
    "n người đứng thành vòng, đánh số từ 1. Bắt đầu đếm từ người 1, cứ đếm tới k thì người đó ra khỏi vòng rồi đếm tiếp từ người kế. In thứ tự rời vòng.",
    "Hai số n k.",
    "Thứ tự rời vòng; số cuối là người ở lại.",
    [("7 3", "3 6 2 7 5 1 4"), ("1 5", "1")],
    ["5 1", "4 10"],
    ("Dùng hàng đợi: người được đếm mà chưa tới k thì chuyển xuống cuối hàng.",
     "Cách khác: vị trí bị loại kế tiếp là (vị trí hiện tại + k − 1) mod số người còn lại."),
    lambda r: f"{r.randint(3, 15)} {r.randint(1, 9)}", r'''
n, k = map(int, input().split())
con, vt, kq = list(range(1, n + 1)), 0, []
while con:
    vt = (vt + k - 1) % len(con)
    kq.append(con.pop(vt))
print(*kq)
''')

_tt("max_cua_so", "cua_so", 2, "Lớn nhất trong cửa sổ trượt",
    "Cửa sổ dài k trượt từ đầu tới cuối dãy, mỗi lần một ô. In số lớn nhất trong từng cửa sổ.",
    "Dòng 1: n k, k ≤ n. Dòng 2: n số nguyên.",
    "Các số lớn nhất, cách nhau bởi dấu cách.",
    [("8 3\n1 3 -1 -3 5 3 6 7", "3 3 5 5 6 7"), ("3 1\n4 2 6", "4 2 6")],
    ["3 3\n1 2 3"],
    ("Số đứng trước và nhỏ hơn một số mới thì không bao giờ còn là lớn nhất nữa.",
     "Giữ hàng đợi hai đầu các vị trí có giá trị giảm dần; đầu hàng là lớn nhất, bỏ nó khi ra ngoài cửa sổ."),
    lambda r: (lambda n: f"{n} {r.randint(1, n)}\n{_so(r, n, -20, 20)}")(r.randint(4, 16)), r'''
from collections import deque
n, k = map(int, input().split())
a = list(map(int, input().split()))
hang, kq = deque(), []
for i, x in enumerate(a):
    while hang and a[hang[-1]] <= x:
        hang.pop()
    hang.append(i)
    if hang[0] == i - k:
        hang.popleft()
    if i >= k - 1:
        kq.append(a[hang[0]])
print(*kq)
''')

_tt("ngay_am_hon", "cua_so", 2, "Chờ ngày ấm hơn",
    "Cho nhiệt độ từng ngày. Với mỗi ngày, phải chờ bao nhiêu ngày nữa mới có ngày ấm hơn hẳn? Không có thì ghi 0.",
    "Dòng 1: n. Dòng 2: n nhiệt độ.",
    "n số, cách nhau bởi dấu cách.",
    [("8\n73 74 75 71 69 72 76 73", "1 1 4 2 1 1 0 0"), ("3\n30 20 10", "0 0 0")],
    ["1\n5", "3\n7 7 8"],
    ("Những ngày chưa gặp ngày ấm hơn luôn có nhiệt độ không tăng: giữ chúng trong ngăn xếp.",
     "Khi gặp ngày mới, lấy ra mọi ngày lạnh hơn ở đỉnh ngăn xếp; đáp án của chúng là hiệu hai vị trí."),
    lambda r: _day(r, 4, 15, 15, 40), r'''
n = int(input())
a = list(map(int, input().split()))
kq, nx = [0] * n, []
for i, x in enumerate(a):
    while nx and a[nx[-1]] < x:
        j = nx.pop()
        kq[j] = i - j
    nx.append(i)
print(*kq)
''')

_tt("bang_quang_cao", "cua_so", 3, "Bảng quảng cáo lớn nhất",
    "Một dãy nhà sát nhau, nhà i rộng 1 và cao h[i]. Tìm diện tích hình chữ nhật lớn nhất nằm trọn trong mặt tiền các nhà.",
    "Dòng 1: n. Dòng 2: n chiều cao không âm.",
    "Diện tích lớn nhất.",
    [("6\n2 1 5 6 2 3", "10"), ("1\n0", "0")],
    ["4\n3 3 3 3"],
    ("Hình chữ nhật tốt nhất luôn cao đúng bằng một nhà nào đó; hãy hỏi nhà ấy kéo dài được tới đâu về hai phía.",
     "Giữ ngăn xếp các nhà cao dần; khi gặp nhà thấp hơn, nhà ở đỉnh đã biết cả hai biên."),
    lambda r: _day(r, 4, 14, 0, 12), r'''
input()
h = list(map(int, input().split())) + [0]
nx, tot = [], 0
for i, x in enumerate(h):
    while nx and h[nx[-1]] >= x:
        cao = h[nx.pop()]
        tot = max(tot, cao * (i - (nx[-1] + 1 if nx else 0)))
    nx.append(i)
print(tot)
''')

_tt("ngan_xep_min", "cau_truc_khac", 2, "Ngăn xếp biết số nhỏ nhất",
    "Thực hiện các lệnh: PUSH x, POP, MIN. Mỗi lệnh phải chạy trong O(1).",
    "Dòng 1: q. Mỗi dòng sau một lệnh.",
    "Với mỗi lệnh MIN, in số nhỏ nhất trong ngăn xếp, hoặc RONG nếu ngăn xếp rỗng. POP khi rỗng thì bỏ qua.",
    [("6\nPUSH 5\nPUSH 2\nMIN\nPOP\nMIN\nPOP", "2\n5")],
    ["3\nPOP\nMIN\nPUSH 1", "3\nPUSH 7\nMIN\nMIN"],
    ("Khi POP số nhỏ nhất, phải biết ngay số nhỏ nhất trước đó.",
     "Mỗi phần tử lưu kèm số nhỏ nhất tính từ đáy tới nó."),
    lambda r: (lambda l: f"{len(l)}\n" + "\n".join(l))(["PUSH 9", "MIN"] + [r.choice(["PUSH {}", "PUSH {}", "POP", "MIN", "MIN"]).format(r.randint(1, 20)) for _ in range(r.randint(5, 14))]), r'''
nx = []
for _ in range(int(input())):
    lenh = input().split()
    if lenh[0] == "PUSH":
        x = int(lenh[1])
        nx.append((x, min(x, nx[-1][1]) if nx else x))
    elif lenh[0] == "POP":
        if nx:
            nx.pop()
    else:
        print(nx[-1][1] if nx else "RONG")
''')

_tt("dem_dao", "duyet", 1, "Đếm đảo",
    "Bản đồ gồm đất # và nước . ; hai ô đất kề cạnh nhau thuộc cùng một đảo. In số đảo và diện tích đảo lớn nhất.",
    "Dòng 1: n m. Tiếp theo n dòng, mỗi dòng m ký tự.",
    "Số đảo và diện tích đảo lớn nhất (0 nếu không có đảo).",
    [("4 5\n##...\n##...\n..#..\n...##", "3 4"), ("1 2\n..", "0 0")],
    ["1 1\n#"],
    ("Mỗi ô đất chưa thăm là điểm bắt đầu của một đảo mới.",
     "Từ ô đó duyệt BFS hoặc DFS sang bốn hướng, đánh dấu đã thăm và đếm số ô."),
    lambda r: _luoi(r, "..##."), r'''
n, m = map(int, input().split())
o = [list(input().strip()) for _ in range(n)]
dem = lon = 0
for i in range(n):
    for j in range(m):
        if o[i][j] != "#":
            continue
        dem += 1
        o[i][j] = "."
        nx, dt = [(i, j)], 0
        while nx:
            x, y = nx.pop()
            dt += 1
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < n and 0 <= b < m and o[a][b] == "#":
                    o[a][b] = "."
                    nx.append((a, b))
        lon = max(lon, dt)
print(dem, lon)
''')

_tt("me_cung", "duyet", 2, "Thoát khỏi mê cung",
    "Tìm số bước ít nhất từ S tới E, mỗi bước sang ô kề cạnh và không đi vào tường #.",
    "Dòng 1: n m. Tiếp theo n dòng, mỗi dòng m ký tự gồm . # S E.",
    "Số bước ít nhất, hoặc -1 nếu không tới được.",
    [("3 4\nS.#.\n..#E\n....", "6"), ("1 3\nS#E", "-1")],
    ["1 2\nSE"],
    ("Mọi bước dài như nhau nên BFS tới ô nào lần đầu là đã đi ngắn nhất tới ô đó.",
     "Dùng hàng đợi, lưu khoảng cách của ô ngay khi cho vào hàng để không thêm một ô hai lần."),
    lambda r: _me_cung(r), r'''
from collections import deque
n, m = map(int, input().split())
o = [input().strip() for _ in range(n)]
s = next((i, j) for i in range(n) for j in range(m) if o[i][j] == "S")
xa, hang, kq = {s: 0}, deque([s]), -1
while hang:
    x, y = hang.popleft()
    if o[x][y] == "E":
        kq = xa[x, y]
        break
    for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= a < n and 0 <= b < m and o[a][b] != "#" and (a, b) not in xa:
            xa[a, b] = xa[x, y] + 1
            hang.append((a, b))
print(kq)
''')

_tt("hai_doi", "tinh_chat", 2, "Chia hai đội",
    "Có những cặp học sinh không muốn cùng đội. Có chia được cả lớp thành hai đội không?",
    "Dòng 1: n m. Mỗi dòng sau: một cặp không muốn cùng đội, đánh số từ 1.",
    "Nếu chia được, in đội của từng người (1 hoặc 2); trong mỗi nhóm liên quan với nhau, người có số nhỏ nhất vào đội 1. Không được thì in KHONG.",
    [("4 3\n1 2\n2 3\n3 4", "1 2 1 2"), ("3 3\n1 2\n2 3\n1 3", "KHONG")],
    ["3 0"],
    ("Đây là câu hỏi đồ thị có hai phía hay không.",
     "Xếp người đầu vào đội 1, mọi người kề vào đội 2, cứ thế lan ra; gặp hai người kề nhau cùng đội thì không chia được."),
    lambda r: _canh(r, r.randint(4, 9), 0.6), r'''
n, m = map(int, input().split())
ke = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v = map(int, input().split())
    ke[u].append(v)
    ke[v].append(u)
doi, duoc = [0] * (n + 1), True
for s in range(1, n + 1):
    if doi[s]:
        continue
    doi[s] = 1
    nx = [s]
    while nx:
        u = nx.pop()
        for v in ke[u]:
            if not doi[v]:
                doi[v] = 3 - doi[u]
                nx.append(v)
            elif doi[v] == doi[u]:
                duoc = False
if duoc:
    print(*doi[1:])
else:
    print("KHONG")
''')

_tt("duong_re", "dijkstra", 2, "Đường đi rẻ nhất",
    "Mạng lưới đường hai chiều, mỗi đường có chi phí không âm. Tìm chi phí ít nhất từ thành phố s tới mọi thành phố.",
    "Dòng 1: n m s. Mỗi dòng sau: u v c.",
    "n số: chi phí tới thành phố 1..n; không tới được thì ghi -1.",
    [("4 4 1\n1 2 4\n1 3 1\n3 2 2\n2 4 5", "0 3 1 8"), ("2 0 2", "-1 0")],
    ["3 3 1\n1 2 0\n2 3 0\n1 3 1"],
    ("Thành phố chưa chốt có chi phí tạm nhỏ nhất thì chi phí đó đã là tốt nhất.",
     "Dùng đống cực tiểu chứa (chi phí, đỉnh); lấy ra một mục cũ hơn giá trị hiện có thì bỏ qua."),
    lambda r: (lambda n: _canh(r, n, 1.4, 20).replace("\n", f" {r.randint(1, n)}\n", 1))(r.randint(4, 9)), r'''
import heapq
n, m, s = map(int, input().split())
ke = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v, c = map(int, input().split())
    ke[u].append((v, c))
    ke[v].append((u, c))
xa = [float("inf")] * (n + 1)
xa[s] = 0
dong = [(0, s)]
while dong:
    d, u = heapq.heappop(dong)
    if d > xa[u]:
        continue
    for v, c in ke[u]:
        if d + c < xa[v]:
            xa[v] = d + c
            heapq.heappush(dong, (xa[v], v))
print(*[x if x < float("inf") else -1 for x in xa[1:]])
''')

_tt("co_lai", "bellman", 3, "Vòng đổi tiền có lãi",
    "Đồ thị có hướng, cung có thể mang số âm. Cho biết có chu trình nào có tổng âm hay không; nếu không thì in khoảng cách ngắn nhất từ đỉnh 1.",
    "Dòng 1: n m. Mỗi dòng sau: u v c.",
    "CO CHU TRINH AM nếu có chu trình âm ở bất cứ đâu; ngược lại n khoảng cách, X nếu không tới được.",
    [("3 3\n1 2 4\n2 3 -2\n1 3 5", "0 4 2"), ("3 3\n1 2 1\n2 3 -3\n3 1 1", "CO CHU TRINH AM")],
    ["2 0", "3 2\n2 3 -5\n3 2 4"],
    ("Dijkstra sai khi có cung âm. Đường ngắn nhất không có chu trình thì dài không quá n − 1 cung.",
     "Để tìm chu trình ở mọi nơi, cho mọi đỉnh xuất phát bằng 0; nếu lượt thứ n còn giảm được thì có chu trình âm."),
    lambda r: _cung(r, r.randint(3, 7), -3, 12), r'''
n, m = map(int, input().split())
cung = [tuple(map(int, input().split())) for _ in range(m)]

def chay(d):
    doi = False
    for _ in range(n):
        doi = False
        for u, v, c in cung:
            if d[u] + c < d[v]:
                d[v] = d[u] + c
                doi = True
    return doi

if chay([0] * (n + 1)):
    print("CO CHU TRINH AM")
else:
    d = [float("inf")] * (n + 1)
    d[1] = 0
    chay(d)
    print(*[x if x < float("inf") else "X" for x in d[1:]])
''')

_tt("keo_dien", "cay_khung", 2, "Kéo điện cho các làng",
    "Mỗi đường dây có thể kéo nối hai làng với một chi phí. Chọn các đường dây để mọi làng được nối với nhau với tổng chi phí ít nhất.",
    "Dòng 1: n m. Mỗi dòng sau: u v c.",
    "Tổng chi phí ít nhất, hoặc -1 nếu không nối hết được.",
    [("4 5\n1 2 3\n2 3 1\n3 4 4\n1 4 9\n1 3 2", "7"), ("3 1\n1 2 5", "-1")],
    ["1 0"],
    ("Xét các đường dây từ rẻ tới đắt; chỉ lấy đường nối hai nhóm làng còn rời nhau.",
     "Dùng cấu trúc các tập rời nhau để biết hai làng đã cùng nhóm chưa; đủ n − 1 đường là xong."),
    lambda r: _canh(r, r.randint(3, 8), 1.6, 25), r'''
n, m = map(int, input().split())
canh = sorted((c, u, v) for u, v, c in (map(int, input().split()) for _ in range(m)))
cha = list(range(n + 1))

def goc(x):
    while cha[x] != x:
        cha[x] = cha[cha[x]]
        x = cha[x]
    return x

tong = so_canh = 0
for c, u, v in canh:
    a, b = goc(u), goc(v)
    if a != b:
        cha[a] = b
        tong += c
        so_canh += 1
print(tong if so_canh == n - 1 else -1)
''')

_tt("mon_truoc", "topo", 2, "Thứ tự học các môn",
    "Môn u phải học trước môn v. Tìm thứ tự học hết n môn; có nhiều cách thì chọn thứ tự từ điển nhỏ nhất.",
    "Dòng 1: n m. Mỗi dòng sau: u v, nghĩa là u học trước v.",
    "Thứ tự học, hoặc VONG nếu các yêu cầu tạo thành vòng.",
    [("4 3\n4 2\n2 1\n3 1", "3 4 2 1"), ("2 2\n1 2\n2 1", "VONG")],
    ["3 0"],
    ("Môn học được ngay là môn không còn môn nào phải học trước.",
     "Giữ các môn học được ngay trong đống cực tiểu; học xong môn u thì giảm số môn chờ của các môn sau nó."),
    lambda r: "\n".join(d.rsplit(" ", 1)[0] if i else d for i, d in enumerate(_cung(r, r.randint(4, 8), 1, 1, r.random() < 0.7).split("\n"))), r'''
import heapq
n, m = map(int, input().split())
sau, cho = [[] for _ in range(n + 1)], [0] * (n + 1)
for _ in range(m):
    u, v = map(int, input().split())
    sau[u].append(v)
    cho[v] += 1
dong = [v for v in range(1, n + 1) if not cho[v]]
kq = []
while dong:
    u = heapq.heappop(dong)
    kq.append(u)
    for v in sau[u]:
        cho[v] -= 1
        if not cho[v]:
            heapq.heappush(dong, v)
if len(kq) == n:
    print(*kq)
else:
    print("VONG")
''')

_tt("la_bst", "bst", 2, "Có phải thứ tự duyệt trước của BST?",
    "Cho n số khác nhau. Có cây nhị phân tìm kiếm nào có dãy duyệt trước (gốc, trái, phải) đúng là dãy này không?",
    "Dòng 1: n. Dòng 2: n số khác nhau.",
    "YES hoặc NO.",
    [("5\n8 5 1 7 10", "YES"), ("4\n8 10 5 12", "NO")],
    ["1\n1", "3\n1 2 3"],
    ("Số đầu là gốc. Các số nhỏ hơn gốc phải đứng liền nhau trước các số lớn hơn gốc.",
     "Khi đã rẽ sang cây con phải của x, mọi số sau đó phải lớn hơn x; ngăn xếp giúp biết cận dưới này."),
    lambda r: _duyet_truoc(r), r'''
input()
nx, can, dung = [], float("-inf"), True
for x in map(int, input().split()):
    if x < can:
        dung = False
    while nx and nx[-1] < x:
        can = nx.pop()
    nx.append(x)
print("YES" if dung else "NO")
''')

_tt("trung_vi", "dong", 3, "Trung vị của dòng số",
    "Các số tới lần lượt. Sau mỗi số, in trung vị dưới của các số đã có: số thứ ⌈t/2⌉ khi sắp t số tăng dần.",
    "Dòng 1: n. Dòng 2: n số nguyên theo thứ tự tới.",
    "n trung vị, cách nhau bởi dấu cách.",
    [("5\n5 15 1 3 8", "5 5 5 3 5"), ("1\n4", "4")],
    ["4\n1 2 3 4", "4\n4 3 2 1"],
    ("Sắp lại sau mỗi số quá tốn; chỉ cần biết hai số nằm ở giữa.",
     "Nửa nhỏ để trong đống cực đại, nửa lớn trong đống cực tiểu; giữ nửa nhỏ bằng hoặc hơn nửa lớn đúng một phần tử."),
    lambda r: _day(r, 4, 14), r'''
import heapq
input()
nho, lon, kq = [], [], []
for x in map(int, input().split()):
    heapq.heappush(lon, -heapq.heappushpop(nho, -x))
    if len(lon) > len(nho):
        heapq.heappush(nho, -heapq.heappop(lon))
    kq.append(-nho[0])
print(*kq)
''')

_tt("tong_doan", "fenwick", 2, "Cập nhật và tính tổng đoạn",
    "Thực hiện hai loại lệnh trên dãy: C i x cộng thêm x vào a[i]; T l r hỏi tổng a[l] + … + a[r]. Vị trí đánh số từ 1.",
    "Dòng 1: n q. Dòng 2: n số. Mỗi dòng sau một lệnh.",
    "Mỗi lệnh T in một dòng.",
    [("5 3\n1 2 3 4 5\nT 2 4\nC 3 10\nT 1 3", "9\n16")],
    ["1 2\n7\nT 1 1\nC 1 -7"],
    ("Mảng tổng tiền tố hỏi nhanh nhưng cập nhật chậm; cây Fenwick làm cả hai trong O(log n).",
     "Cập nhật: i tăng thêm i & −i. Tính tổng 1..i: i bớt đi i & −i. Tổng đoạn là hiệu hai tổng tiền tố."),
    lambda r: (lambda n, q: f"{n} {q}\n{_so(r, n, -9, 20)}\nT 1 {n}\n" + "\n".join(r.choice([f"C {r.randint(1, n)} {r.randint(-9, 20)}", "T {} {}".format(*sorted((r.randint(1, n), r.randint(1, n))))]) for _ in range(q - 1)))(r.randint(3, 10), r.randint(4, 10)), r'''
n, q = map(int, input().split())
cay = [0] * (n + 1)

def cong(i, x):
    while i <= n:
        cay[i] += x
        i += i & -i

def tong(i):
    s = 0
    while i:
        s += cay[i]
        i -= i & -i
    return s

for i, x in enumerate(map(int, input().split()), 1):
    cong(i, x)
for _ in range(q):
    lenh, a, b = input().split()
    a, b = int(a), int(b)
    if lenh == "C":
        cong(a, b)
    else:
        print(tong(b) - tong(a - 1))
''')

_tt("duyet_sau", "khoi_phuc_cay", 3, "Từ duyệt trước và giữa ra duyệt sau",
    "Cho dãy duyệt trước và duyệt giữa của một cây nhị phân có các giá trị khác nhau. In dãy duyệt sau.",
    "Dòng 1: n. Dòng 2: duyệt trước. Dòng 3: duyệt giữa.",
    "Dãy duyệt sau.",
    [("5\n1 2 4 5 3\n4 2 5 1 3", "4 5 2 3 1"), ("1\n9\n9", "9")],
    ["3\n1 2 3\n3 2 1"],
    ("Số đầu của duyệt trước là gốc; vị trí của nó trong duyệt giữa chia cây thành hai cây con.",
     "Duyệt sau của cây = duyệt sau cây con trái, duyệt sau cây con phải, rồi tới gốc."),
    lambda r: _hai_duyet(r), r'''
input()
truoc = input().split()
giua = {x: i for i, x in enumerate(input().split())}
goc = iter(truoc)
kq = []

def dung(trai, phai):
    if trai > phai:
        return
    x = next(goc)
    dung(trai, giua[x] - 1)
    dung(giua[x] + 1, phai)
    kq.append(x)

dung(0, len(truoc) - 1)
print(*kq)
''')

_tt("vi_tri_mau", "tim_xau", 2, "Tìm mọi vị trí của mẫu",
    "In mọi vị trí bắt đầu, tính từ 0, mà mẫu P xuất hiện trong văn bản T. Các lần xuất hiện có thể chồng lên nhau.",
    "Dòng 1: T. Dòng 2: P. Cả hai gồm chữ thường.",
    "Các vị trí tăng dần, hoặc KHONG CO.",
    [("abababa\naba", "0 2 4"), ("hello\nxyz", "KHONG CO")],
    ["aaaa\naa", "a\nab"],
    ("Khi lệch, KMP không lùi trong T mà dùng phần đã khớp của P.",
     "Tính pi[i], độ dài tiền tố dài nhất của P cũng là hậu tố của P[0..i]; khớp hết P thì lùi về pi[cuối]."),
    lambda r: "".join(r.choice("aab") for _ in range(r.randint(8, 20))) + "\n" + "".join(r.choice("aab") for _ in range(r.randint(1, 3))), r'''
T, P = input().strip(), input().strip()
pi, k = [0] * len(P), 0
for i in range(1, len(P)):
    while k and P[i] != P[k]:
        k = pi[k - 1]
    k += P[i] == P[k]
    pi[i] = k
kq, k = [], 0
for i, c in enumerate(T):
    while k and (k == len(P) or c != P[k]):
        k = pi[k - 1]
    k += c == P[k]
    if k == len(P):
        kq.append(i - k + 1)
if kq:
    print(*kq)
else:
    print("KHONG CO")
''')

_tt("chu_ky", "tim_xau", 3, "Đoạn lặp ngắn nhất",
    "Tìm xâu ngắn nhất mà lặp lại một số nguyên lần thì được đúng xâu S.",
    "Một xâu S gồm chữ thường.",
    "Đoạn lặp và số lần lặp.",
    [("abcabcabc", "abc 3"), ("abcd", "abcd 1")],
    ["aaaa", "ababa"],
    ("Độ dài đoạn lặp phải là ước của độ dài S.",
     "Với hàm tiền tố pi của KMP, đặt p = n − pi[n−1]; nếu n chia hết cho p thì đoạn lặp dài p, ngược lại là cả S."),
    lambda r: "".join(r.choice("ab") for _ in range(r.randint(1, 4))) * r.randint(1, 5), r'''
S = input().strip()
n = len(S)
pi, k = [0] * n, 0
for i in range(1, n):
    while k and S[i] != S[k]:
        k = pi[k - 1]
    k += S[i] == S[k]
    pi[i] = k
p = n - pi[-1]
if n % p:
    p = n
print(S[:p], n // p)
''')

_tt("nhom_dao_chu", "dao_chu", 1, "Gom các từ đảo chữ",
    "Hai từ là đảo chữ của nhau nếu dùng đúng các chữ cái như nhau. Gom các từ thành nhóm đảo chữ.",
    "Một dòng gồm các từ khác nhau, chữ thường.",
    "Mỗi nhóm một dòng, các từ theo thứ tự nhập; nhóm có từ xuất hiện sớm hơn thì in trước.",
    [("eat tea tan ate nat bat", "eat tea ate\ntan nat\nbat")],
    ["a", "ab ba c"],
    ("Hai từ đảo chữ của nhau sẽ giống hệt nhau sau khi sắp các chữ cái.",
     "Dùng từ điển với khoá là các chữ cái đã sắp, giá trị là danh sách từ."),
    lambda r: " ".join(dict.fromkeys("".join(r.choice("abc") for _ in range(r.randint(2, 3))) for _ in range(r.randint(4, 12)))), r'''
nhom = {}
for tu in input().split():
    nhom.setdefault("".join(sorted(tu)), []).append(tu)
for ds in nhom.values():
    print(*ds)
''')

_tt("xoan", "xoan_oc", 1, "Đi theo vòng xoắn ốc",
    "In các số của ma trận theo vòng xoắn ốc: bắt đầu từ góc trên trái, đi sang phải, xuống dưới, sang trái, lên trên rồi vào trong.",
    "Dòng 1: n m. Tiếp theo n dòng, mỗi dòng m số.",
    "n × m số trên một dòng.",
    [("3 3\n1 2 3\n4 5 6\n7 8 9", "1 2 3 6 9 8 7 4 5"), ("1 4\n1 2 3 4", "1 2 3 4")],
    ["3 1\n1\n2\n3", "2 3\n1 2 3\n4 5 6"],
    ("Giữ bốn biên: trên, dưới, trái, phải; đi hết một cạnh thì thu biên đó vào.",
     "Trước khi đi sang trái hoặc lên trên, kiểm tra còn hàng hoặc cột không để khỏi in lặp."),
    lambda r: _hcn(r, 1, 30), r'''
n, m = map(int, input().split())
a = [input().split() for _ in range(n)]
tren, duoi, trai, phai = 0, n - 1, 0, m - 1
kq = []
while tren <= duoi and trai <= phai:
    kq += a[tren][trai:phai + 1]
    tren += 1
    kq += [a[i][phai] for i in range(tren, duoi + 1)]
    phai -= 1
    if tren <= duoi:
        kq += [a[duoi][j] for j in range(phai, trai - 1, -1)]
        duoi -= 1
    if trai <= phai:
        kq += [a[i][trai] for i in range(duoi, tren - 1, -1)]
        trai += 1
print(*kq)
''')

_tt("viec_co_luong", "lap_lich_trong_so", 3, "Chọn việc có lương cao nhất",
    "Mỗi việc có giờ bắt đầu, giờ kết thúc và tiền công. Không làm hai việc chồng giờ nhau, nhưng việc này kết thúc đúng lúc việc kia bắt đầu thì được. Tìm tổng tiền công lớn nhất.",
    "Dòng 1: n. Mỗi dòng sau: s f p.",
    "Tổng tiền công lớn nhất.",
    [("4\n1 3 5\n2 5 6\n4 6 5\n6 7 4", "14"), ("1\n0 1 9", "9")],
    ["2\n1 5 10\n5 6 1"],
    ("Chọn việc kết thúc sớm nhất không còn đúng khi tiền công khác nhau.",
     "Sắp theo giờ kết thúc; f[i] = max(bỏ việc i, p_i + f[số việc kết thúc ≤ s_i]), tìm số đó bằng tìm nhị phân."),
    lambda r: "\n".join(f"{d} {r.randint(1, 30)}" if i else d for i, d in enumerate(_doan(r).split("\n"))), r'''
from bisect import bisect_right
viec = sorted((tuple(map(int, input().split())) for _ in range(int(input()))), key=lambda v: v[1])
het = [v[1] for v in viec]
f = [0]
for i, (s, _, p) in enumerate(viec):
    f.append(max(f[i], p + f[bisect_right(het, s, 0, i)]))
print(f[-1])
''')

_tt("tre_nhat", "tre_han", 2, "Trễ hạn ít nhất",
    "Một máy làm n việc nối tiếp nhau từ thời điểm 0. Việc i mất t_i giờ và có hạn d_i; độ trễ là max(0, lúc xong − d_i). Sắp thứ tự để độ trễ lớn nhất là nhỏ nhất.",
    "Dòng 1: n. Mỗi dòng sau: t d.",
    "Độ trễ lớn nhất nhỏ nhất có thể.",
    [("3\n1 2\n2 4\n3 5", "1"), ("2\n4 9\n3 9", "0")],
    ["1\n5 1"],
    ("Làm việc ngắn trước không phải lúc nào cũng đúng; thử đổi chỗ hai việc kề nhau xem điều gì quyết định.",
     "Làm việc có hạn sớm trước, rồi cộng dồn thời gian và lấy độ trễ lớn nhất."),
    lambda r: (lambda n: f"{n}\n" + "\n".join(f"{r.randint(1, 9)} {r.randint(3, 20)}" for _ in range(n)))(r.randint(2, 6)), r'''
viec = sorted((tuple(map(int, input().split())) for _ in range(int(input()))), key=lambda v: v[1])
gio = tre = 0
for t, d in viec:
    gio += t
    tre = max(tre, gio - d)
print(tre)
''')


# ---------- Vá lỗ hổng: có sẵn mã lỗi (ma_dau), người học sửa cho qua mọi test. Bài CTF nào dẫn tới bài nào: xem ctf.py ----------
def _va(khoa, bai, muc, ten, de, vao, ra, mau, them, goi_y, sinh, loi_giai, ma_dau):
    _tt(khoa, bai, muc, ten, de, vao, ra, mau, them, goi_y, sinh, loi_giai, "va_")
    BAI_TAP["va_" + khoa]["ma_dau"] = ma_dau.strip("\n")


_va("sql", "hk_sql", 1, "Vá SQL injection",
    "Chương trình đăng nhập dưới đây ghép dữ liệu người dùng vào câu SQL. Sửa để mọi đầu vào chỉ được coi là dữ liệu, kể cả tên có dấu nháy như o'brien.",
    "Dòng 1: tên. Dòng 2: mật khẩu.",
    "Vai trò nếu đúng tên và mật khẩu, ngược lại TU CHOI.",
    [("lan\nhoa123", "user"), ("admin'--\nx", "TU CHOI")],
    ["' OR '1'='1\n' OR '1'='1", "o'brien\nxanh", "admin\nS3cret", "admin\nsai"],
    ("Đặt dấu ? vào chỗ cần giá trị thay vì ghép chuỗi.",
     "Truyền các giá trị ở đối số thứ hai: db.execute(\"... WHERE ten = ? AND mat_khau = ?\", (ten, mat_khau))."),
    lambda r: r.choice(["lan\nhoa123", "admin\nS3cret", "o'brien\nxanh", "lan\nsai", "x' OR 1=1--\ny", "lan'/*\n*/ OR '1'='1", "lan\n' OR 'a'='a"]), r'''
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE nguoi_dung (ten, mat_khau, vai_tro)")
db.executemany("INSERT INTO nguoi_dung VALUES (?, ?, ?)",
               [("lan", "hoa123", "user"), ("admin", "S3cret", "admin"), ("o'brien", "xanh", "user")])
ten, mat_khau = input(), input()
dong = db.execute("SELECT vai_tro FROM nguoi_dung WHERE ten = ? AND mat_khau = ?", (ten, mat_khau)).fetchone()
print(dong[0] if dong else "TU CHOI")
''', r'''
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE nguoi_dung (ten, mat_khau, vai_tro)")
db.executemany("INSERT INTO nguoi_dung VALUES (?, ?, ?)",
               [("lan", "hoa123", "user"), ("admin", "S3cret", "admin"), ("o'brien", "xanh", "user")])
ten, mat_khau = input(), input()
dong = db.execute(f"SELECT vai_tro FROM nguoi_dung WHERE ten = '{ten}' AND mat_khau = '{mat_khau}'").fetchone()
print(dong[0] if dong else "TU CHOI")
''')

_va("tep", "hk_duong_dan", 2, "Vá lỗi thoát thư mục",
    "Chương trình tính đường dẫn của tệp người dùng xin. Sửa để chỉ chấp nhận tệp nằm trong /var/www/tai-lieu.",
    "Một dòng: tên tệp người dùng nhập.",
    "Đường dẫn đã rút gọn, hoặc TU CHOI nếu nó ra ngoài thư mục.",
    [("huong-dan.txt", "/var/www/tai-lieu/huong-dan.txt"), ("....//....//....//etc/passwd", "/var/www/tai-lieu/..../..../..../etc/passwd"), ("../../../etc/passwd", "TU CHOI")],
    ["../tai-lieu-mat/luong.txt", "/etc/passwd", "anh/../noi-quy.txt", "a/b/../../../x"],
    ("Đừng xoá ../; hãy ghép và rút gọn đường dẫn trước bằng posixpath.join và posixpath.normpath.",
     "Kiểm tra kết quả bắt đầu bằng thư mục gốc cộng dấu /. Thiếu dấu / thì /var/www/tai-lieu-mat cũng lọt."),
    lambda r: r.choice(["", "", "../", "anh/", "anh/../", "anh/../../", "../tai-lieu/", "../tai-lieu-mat/", "/etc/", "....//"]) + r.choice(["a.txt", "b/c.txt", "noi-quy.txt"]), r'''
import posixpath
GOC = "/var/www/tai-lieu"
duong = posixpath.normpath(posixpath.join(GOC, input()))
print(duong if duong.startswith(GOC + "/") else "TU CHOI")
''', r'''
import posixpath
GOC = "/var/www/tai-lieu"
ten = input().replace("../", "")
duong = posixpath.normpath(posixpath.join(GOC, ten))
print(duong)
''')

_va("xss", "hk_xss", 1, "Vá lỗi chèn mã vào trang",
    "Chương trình in lời chào có tên người dùng vào trang HTML. Sửa để tên luôn hiện ra như chữ, không trở thành thẻ hay thuộc tính.",
    "Một dòng: tên.",
    "Đoạn HTML, trong đó & < > \" ' của tên được thay bằng thực thể HTML.",
    [("Lan", "<p title=\"Lan\">Hello, Lan!</p>"), ("<script>alert(1)</script>", "<p title=\"&lt;script&gt;alert(1)&lt;/script&gt;\">Hello, &lt;script&gt;alert(1)&lt;/script&gt;!</p>")],
    ["\" onmouseover=\"alert(1)", "Tom & Jerry", "O'Brien"],
    ("Thư viện chuẩn có sẵn hàm html.escape.",
     "Tên xuất hiện ở hai chỗ: trong thuộc tính title và giữa hai thẻ. Cả hai đều phải qua html.escape(ten)."),
    lambda r: r.choice(["An", "Binh", "<b>", "&lt;", "\"x\"", "'y'"]) + r.choice(["", " ", " & "]) + r.choice(["<img src=x onerror=alert(1)>", "Chi", "\">", "Dung"]), r'''
import html
ten = html.escape(input())
print(f'<p title="{ten}">Hello, {ten}!</p>')
''', r'''
ten = input()
print(f'<p title="{ten}">Hello, {ten}!</p>')
''')

_va("lenh", "hk_cmd", 2, "Vá lỗi tiêm lệnh",
    "Chương trình dựng lệnh ping từ tên máy người dùng nhập. Sửa để chỉ nhận tên máy gồm chữ cái a–z, chữ số, dấu chấm và gạch ngang, không bắt đầu bằng gạch ngang.",
    "Một dòng: tên máy.",
    "Danh sách đối số của lệnh, hoặc TU CHOI.",
    [("may-1.lab", "['ping', '-c', '1', 'may-1.lab']"), ("a.lab | cat co.txt", "TU CHOI"), ("-f", "TU CHOI")],
    ["x;ls", "10.0.0.5", "lab\tid", "a.lab$(id)", "a--b"],
    ("Liệt kê thứ được phép dễ đúng hơn liệt kê thứ bị cấm: dùng re.fullmatch.",
     "Tên bắt đầu bằng - sẽ bị hiểu là tuỳ chọn của ping, nên ký tự đầu phải là chữ hoặc số."),
    lambda r: r.choice(["", "", "", "-", "."]) + r.choice(["may1", "lab", "10.0.0.7", "a-b.c"]) + r.choice(["", "", "", " ", ";id", "|ls", "`id`", ".vn"]), r'''
import re
may = input()
if re.fullmatch(r"[a-z0-9][a-z0-9.-]*", may):
    print(["ping", "-c", "1", may])
else:
    print("TU CHOI")
''', r'''
may = input()
for c in ";&$`<>":
    if c in may:
        print("TU CHOI")
        break
else:
    print(["ping", "-c", "1", may])
''')

_va("hoa_don", "ce_ma_phien", 1, "Vá lỗi xem hoá đơn người khác",
    "Chương trình trả về hoá đơn theo số. Sửa để mỗi người chỉ xem được hoá đơn của mình; riêng admin xem được tất cả.",
    "Dòng 1: người đang đăng nhập. Dòng 2: số hoá đơn.",
    "Số tiền, hoặc KHONG THAY nếu hoá đơn không có hoặc không được xem.",
    [("lan\n1001", "250"), ("lan\n1002", "KHONG THAY"), ("admin\n1002", "900")],
    ["minh\n1003", "minh\n9999", "admin\n9999"],
    ("So chủ của hoá đơn với người đang đăng nhập ngay tại chỗ đọc dữ liệu.",
     "Hoá đơn có thật nhưng không được xem cũng trả về KHONG THAY, để không lộ số nào đang tồn tại."),
    lambda r: f"{r.choice(['lan', 'minh', 'nga', 'admin'])}\n{r.randint(1000, 1006)}", r'''
HOA_DON = {1001: ("lan", 250), 1002: ("minh", 900), 1003: ("minh", 120), 1004: ("nga", 75), 1005: ("lan", 310)}
nguoi, so = input(), int(input())
chu, tien = HOA_DON.get(so, (None, None))
print(tien if chu and nguoi in (chu, "admin") else "KHONG THAY")
''', r'''
HOA_DON = {1001: ("lan", 250), 1002: ("minh", 900), 1003: ("minh", 120), 1004: ("nga", 75), 1005: ("lan", 310)}
nguoi, so = input(), int(input())
chu, tien = HOA_DON.get(so, (None, None))
print(tien if chu else "KHONG THAY")
''')

_va("ssrf", "ce_ssrf", 3, "Vá lỗi gọi vào mạng nội bộ",
    "Máy chủ tải ảnh theo địa chỉ người dùng nhập. Bảng DNS giả cho biết mỗi tên máy ứng với IP nào; máy chủ cũng hiểu IPv4 viết thành một số nguyên. Chỉ cho gọi http hoặc https tới địa chỉ không phải mạng riêng, loopback hay link-local.",
    "Một dòng: địa chỉ.",
    "CHO PHEP kèm địa chỉ IP, hoặc TU CHOI.",
    [("http://anh.example/meo.png", "CHO PHEP 93.184.215.14"), ("http://169.254.169.254/", "TU CHOI"), ("http://2852039166/flag", "TU CHOI")],
    ["http://noi-bo.example/", "ftp://anh.example/", "http://khong-co.example/", "https://8.8.8.8/a", "http://2130706433/"],
    ("Kiểm tra IP sau khi phân giải, không kiểm tra chuỗi người dùng gõ.",
     "Lớp ipaddress.ip_address có sẵn is_private, is_loopback và is_link_local; tên không phân giải được thì từ chối."),
    lambda r: r.choice(["http", "http", "https", "file"]) + "://" + r.choice(["anh.example", "noi-bo.example", "8.8.4.4", "10.1.2.3", "192.168.1.9", "127.0.0.1", "134744072", "3232235777", "la.example"]) + r.choice(["/", "/a.png", ""]), r'''
import ipaddress
from urllib.parse import urlsplit
DNS = {"anh.example": "93.184.215.14", "noi-bo.example": "10.0.0.5"}
u = urlsplit(input())
may = u.hostname or ""
try:
    ip = ipaddress.ip_address(int(may) if may.isdigit() else DNS.get(may, may))
    duoc = u.scheme in ("http", "https") and not (ip.is_private or ip.is_loopback or ip.is_link_local)
except ValueError:
    duoc = False
print("CHO PHEP " + str(ip) if duoc else "TU CHOI")
''', r'''
import ipaddress
from urllib.parse import urlsplit
DNS = {"anh.example": "93.184.215.14", "noi-bo.example": "10.0.0.5"}
dia_chi = input()
if "127.0.0.1" in dia_chi or "169.254.169.254" in dia_chi:
    print("TU CHOI")
else:
    may = urlsplit(dia_chi).hostname
    print("CHO PHEP " + str(ipaddress.ip_address(int(may) if may.isdigit() else DNS.get(may, may))))
''')
