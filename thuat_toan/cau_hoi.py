"""Tạo câu hỏi trắc nghiệm ngẫu nhiên cho từng bài. Ba loại: tính tay trên dữ liệu nhỏ
(đáp án do chính thuật toán của bài tính ra), điền dòng mã giả, nhận ra ý tưởng."""

import math
import random
import re

from logic import so_chinh_hop, liet_ke_chinh_hop
from . import DANH_MUC, CHUONG
from . import an_bo_sung as an, ch1_co_ban as c1, ch2_sap_xep as c2, ch3_liet_ke as c3
from . import ch4_mo_hinh as c4, ch5_cau_truc as c5, ch6_do_thi as c6, ch7_cay as c7
from .bai_giang import BAI_GIANG
from .dich import dich
from .ma_gia import MA_GIA

TINH_TAY = {}     # khoá -> hàm(rng) -> (câu hỏi, đáp án đúng, [phương án sai], giải thích)

# Các bài gần trùng ý tưởng dù khác nhóm: không dùng làm phương án sai cho nhau
_GAN_GIONG = [{"huffman", "huffman_dong"}, {"cai_tui", "cai_tui_qhd", "chia_hai"}, {"hau", "hau_csp", "chinh_hop", "tap_con"},
              {"luy_thua", "luy_thua_mod", "fib_ma_tran", "truy_hoi"}, {"sap_xep_tron", "tron_day", "da_luong"},
              {"lcs", "xau_con_chung", "edit", "dtw"}, {"hoat_dong", "lap_lich_trong_so"}, {"doi_tien", "may_ban_ve"},
              {"dijkstra", "a_sao", "a_sao_ngau_nhien"}, {"min_max", "mang_co_ban"}, {"to_mau", "lich_thi", "tinh_chat"}]


def hoi(khoa):
    def ghi(ham):
        TINH_TAY[khoa] = ham
        return ham
    return ghi


def day(r, n, lo=1, hi=20):
    return [r.randint(lo, hi) for _ in range(n)]


def khac(r, n, lo=1, hi=30):
    return r.sample(range(lo, hi + 1), n)


def ds(a):
    return "[" + ", ".join(map(str, a)) + "]"


def dao(r, a, lan=6):
    """Vài cách xếp sai của cùng dãy, làm phương án nhiễu."""
    kq = [a[::-1]]
    for _ in range(lan):
        b = list(a)
        if len(b) > 1:
            i = r.randrange(len(b) - 1)
            b[i], b[i + 1] = b[i + 1], b[i]
            if r.random() < 0.5:
                j = r.randrange(len(b) - 1)
                b[j], b[j + 1] = b[j + 1], b[j]
        kq.append(b)
    return [ds(b) for b in kq]


def co_khong(dung):
    return ("Có", ["Không"]) if dung else ("Không", ["Có"])


def _canh(e):
    return ", ".join(f"{t[0]}-{t[1]}" + (f":{t[2]}" if len(t) > 2 else "") for t in e)


def _lien_thong(r, n, them=2, ts=True):
    e = {(r.randrange(v), v) for v in range(1, n)}
    while len(e) < min(n - 1 + them, n * (n - 1) // 2):
        e.add(tuple(sorted(r.sample(range(n), 2))))
    return [(u, v, r.randint(1, 9)) if ts else (u, v) for u, v in sorted(e)]


# ==================== Chương 1 ====================
@hoi("euclid")
def _(r):
    g = r.randint(2, 12)
    a, b = g * r.randint(5, 15), g * r.randint(2, 9)
    u, vong, vet = c1.ucln(a, b)
    if r.random() < 0.5:
        return f"UCLN({a}, {b}) bằng bao nhiêu?", u, [], "Các cặp lần lượt là " + ", ".join(f"({x}, {y})" for x, y, _ in vet) + f", rồi ({u}, 0)."
    return f"Thuật toán Euclid chạy bao nhiêu vòng lặp với a = {a}, b = {b}?", vong, [], "Mỗi vòng thay (a, b) bằng (b, a mod b): " + ", ".join(f"({x}, {y})" for x, y, _ in vet) + "."


@hoi("mang_co_ban")
def _(r):
    a = khac(r, 6, -9, 20)
    lan = sum(a[i] > max(a[:i]) for i in range(1, 6))
    return f"Chạy TÌM-MAX trên {ds(a)}, biến max bắt đầu bằng phần tử đầu tiên. Sau đó max được gán lại bao nhiêu lần?", lan, [], "Chỉ gán lại khi gặp phần tử lớn hơn mọi phần tử đứng trước nó."


@hoi("fizzbuzz")
def _(r):
    n = r.randint(10, 99)
    return f"FizzBuzz in ra gì ở số {n}?", c1.fizz_buzz(n)[-1], ["Fizz", "Buzz", "FizzBuzz", str(n)], f"{n} mod 3 = {n % 3} và {n} mod 5 = {n % 5}."


@hoi("nguyen_to")
def _(r):
    n = r.choice([91, 97, 101, 103, 107, 109, 113, 119, 121, 127, 131, 133, 137, 139, 143, 149, 151, 157, 161, 163, 167, 169])
    u = next((d for d in range(3, n, 2) if d * d <= n and n % d == 0), None)
    d = math.isqrt(n)
    dung, sai = ("là số nguyên tố", ["là hợp số"]) if u is None else ("là hợp số", ["là số nguyên tố"])
    return f"Số {n} là số nguyên tố hay hợp số?", dung, sai, f"Chỉ cần thử các ước lẻ không quá √{n} ≈ {d}: " + ("không số nào chia hết." if u is None else f"{n} = {u} · {n // u}.")


@hoi("doan_con")
def _(r):
    a = day(r, 6, -6, 7)
    t, _, (i, j) = c1.kadane(a)
    return f"Tổng lớn nhất của một đoạn con liên tiếp, không rỗng, trong {ds(a)} là bao nhiêu?", t, [max(a), sum(a)], f"Một đoạn đạt tổng này là {ds(a[i:j + 1])}."


@hoi("fibonacci")
def _(r):
    n = r.randint(5, 9)
    if r.random() < 0.5:
        f = c1.fib_lap(n)
        return f"Với F(1) = F(2) = 1, tính F({n}) bằng đệ quy thuần cần tất cả bao nhiêu lời gọi hàm?", 2 * f - 1, [f, 2 * f, n], f"Số lời gọi là 2·F(n) − 1 = 2·{f} − 1."
    return f"Với F(1) = F(2) = 1, F({n}) bằng bao nhiêu?", c1.fib_lap(n), [c1.fib_lap(n - 1), c1.fib_lap(n + 1)], "Cộng dồn: " + ", ".join(str(c1.fib_lap(i)) for i in range(1, n + 1)) + "."


@hoi("tuan_tu_tb")
def _(r):
    n = r.choice([9, 19, 49, 99, 199, 999])
    return f"Tìm tuần tự một giá trị chắc chắn có trong mảng {n} phần tử, mọi vị trí đồng khả năng. Trung bình cần bao nhiêu phép so sánh?", (n + 1) // 2, [n, (n - 1) // 2, n + 1], f"(n + 1)/2 = {n + 1}/2."


@hoi("dem_cap")
def _(r):
    a, x = day(r, 6, 1, 7), r.randint(5, 10)
    cap = [f"{a[i]} + {a[j]}" for i in range(6) for j in range(i + 1, 6) if a[i] + a[j] == x]
    return f"Có bao nhiêu cặp vị trí i < j trong {ds(a)} có tổng bằng {x}?", c1.dem_cap_bam(a, x), [], "Các cặp: " + ("; ".join(cap) if cap else "không có") + "."


@hoi("lang_gieng")
def _(r):
    while True:
        m, d = (r.randint(0, 9), r.randint(0, 9)), [(r.randint(0, 9), r.randint(0, 9), t) for t in "ABCD"]
        kc = sorted(((x - m[0]) ** 2 + (y - m[1]) ** 2, t) for x, y, t in d)
        if kc[0][0] < kc[1][0]:
            break
    return (f"Mẫu mới ở ({m[0]}, {m[1]}). Các mẫu đã biết: " + ", ".join(f"{t}({x}, {y})" for x, y, t in d) + ". Láng giềng gần nhất theo khoảng cách Euclid là mẫu nào?",
            c1.phan_loai_1nn(m, d)[0], list("ABCD"), "Bình phương khoảng cách: " + ", ".join(f"{t} là {k}" for k, t in kc) + ".")


# ==================== Chương 2 ====================
def _dang_ky_luot(khoa, ham, viec):
    @hoi(khoa)
    def _(r):
        while True:
            a = khac(r, 6)
            vet = ham(a)["vet"]
            sau = list(vet[1][1])
            if sau != sorted(a):
                break
        return f"{viec} dãy {ds(a)} theo thứ tự tăng dần. Sau 2 bước đầu của vòng lặp ngoài, dãy là gì?", ds(sau), [ds(vet[0][1]), ds(vet[2][1]), ds(sorted(a))] + dao(r, sau), \
            f"Sau bước 1: {ds(vet[0][1])}. Sau bước 2: {ds(sau)}."


_dang_ky_luot("doi_cho", c2.sap_xep_doi_cho, "Sắp xếp đổi chỗ")
_dang_ky_luot("lua_chon", c2.sap_xep_lua_chon, "Sắp xếp lựa chọn")
_dang_ky_luot("chen", c2.sap_xep_chen, "Sắp xếp chèn")
_dang_ky_luot("noi_bot", c2.sap_xep_noi_bot, "Sắp xếp nổi bọt (duyệt từ cuối về đầu)")


@hoi("bon_sap_xep")
def _(r):
    n = r.randint(5, 12)
    if r.random() < 0.5:
        return f"Sắp xếp lựa chọn dùng bao nhiêu phép so sánh trên dãy {n} phần tử?", n * (n - 1) // 2, [n * n, n - 1, n * (n + 1) // 2], f"Luôn là n(n − 1)/2 = {n}·{n - 1}/2, dù dãy đã sắp hay chưa."
    return f"Sắp xếp chèn dùng bao nhiêu phép so sánh trên dãy {n} phần tử đã sắp tăng dần?", c2.sap_xep_chen(list(range(n)))["so_sanh"], [n * (n - 1) // 2, n, n * n], "Mỗi phần tử chỉ so sánh một lần rồi dừng, nên tổng là n − 1."


@hoi("nhanh")
def _(r):
    a = khac(r, 8)
    b = list(a)
    i, j, chot, _ = c2.phan_hoach_hoare(b, 0, 7)
    return f"Phân hoạch Hoare dãy {ds(a)}, chốt là phần tử giữa a[(l + r) div 2] với chỉ số từ 0, tức {chot}. Dãy sau lần phân hoạch đầu tiên là gì?", ds(b), [ds(a), ds(sorted(a))] + dao(r, b), \
        f"Hai con trỏ dừng ở i = {i}, j = {j}. Phần trái không lớn hơn {chot}, phần phải không nhỏ hơn {chot}."


@hoi("co_so")
def _(r):
    a = khac(r, 5, 100, 999)
    vet = c2.sap_xep_co_so(a)["vet"]
    k = r.randrange(2)
    return f"Sắp xếp cơ số dãy {ds(a)}. Sau lượt {['hàng đơn vị', 'hàng đơn vị rồi hàng chục'][k]}, dãy là gì?", ds(vet[k][2]), [ds(v[2]) for v in vet] + dao(r, vet[k][2]), "Các số vào cùng thùng giữ nguyên thứ tự đang có."


@hoi("tim_kiem")
def _(r):
    a = sorted(khac(r, 10, 1, 99))
    x = r.choice(a)
    _, b, vet = c2.tim_nhi_phan(a, x)
    return f"Tìm nhị phân x = {x} trong {ds(a)}, lấy giữa = l + (r − l) div 2. Phải xét bao nhiêu phần tử giữa?", b, [], "Lần lượt xét: " + ", ".join(str(a[v[2]]) for v in vet) + "."


@hoi("bai_tap_ch2")
def _(r):
    a = khac(r, 7)
    k = r.randint(2, 5)
    s = sorted(a, reverse=True)
    return f"Phần tử lớn thứ {k} của {ds(a)} là số nào?", c2.lon_thu_k_quickselect(a, k), [s[k - 2], s[k], s[-k]], f"Xếp giảm dần: {ds(s)}."


@hoi("tron_day")
def _(r):
    t = khac(r, 7)
    a, b = sorted(t[:4]), sorted(t[4:])
    i = j = dem = 0
    while i < 4 and j < 3:
        dem += 1
        if a[i] <= b[j]:
            i += 1
        else:
            j += 1
    return f"Trộn {ds(a)} với {ds(b)} cần bao nhiêu phép so sánh giữa hai phần tử?", dem, [7, 4], f"Khi một dãy hết thì phần còn lại được chép thẳng. Kết quả: {ds(c2.tron_hai_day(a, b))}."


@hoi("sinh_vien")
def _(r):
    ten = r.sample(["An", "Bình", "Chi", "Dũng", "Hà", "Lan"], 4)
    d = [(str(i), t, r.randint(7, 9)) for i, t in enumerate(ten)]
    # so theo chữ cái đầu: các tên trên có chữ đầu khác nhau và đều là chữ Latin cơ bản
    kq = [s[1] for s in c2.sap_xep_sinh_vien(d)]
    k = r.randrange(3)
    return "Sắp xếp theo điểm giảm dần, cùng điểm thì theo tên tăng dần: " + ", ".join(f"{t} {p}" for _, t, p in d) + f". Ai đứng thứ {k + 1}?", kq[k], ten, "Thứ tự đúng: " + ", ".join(kq) + "."


@hoi("knn")
def _(r):
    n = r.choice([3, 5, 7])
    nh = [r.choice(["đạt", "chưa đạt"]) for _ in range(n)]
    dung = "đạt" if nh.count("đạt") > n / 2 else "chưa đạt"
    return f"Với k = {n}, các láng giềng gần nhất có nhãn: " + ", ".join(nh) + ". Mẫu mới được gán nhãn gì?", dung, ["đạt", "chưa đạt"], f"“đạt” có {nh.count('đạt')} phiếu, “chưa đạt” có {nh.count('chưa đạt')} phiếu."


@hoi("top_k")
def _(r):
    n, k = r.randint(6, 12), r.randint(2, 4)
    return f"Chọn {k} phần tử lớn nhất trong {n} phần tử bằng {k} lượt lựa chọn. Cần bao nhiêu phép so sánh?", c2.top_k_lua_chon(list(range(n)), k)[1], [n * k, n * (n - 1) // 2], \
        " + ".join(str(n - 1 - i) for i in range(k)) + ": mỗi lượt bớt đi một phần tử."


# ==================== Chương 3 ====================
@hoi("chinh_hop")
def _(r):
    if r.random() < 0.5:
        n = r.randint(3, 7)
        k = r.randint(2, min(4, n - 1))
        return f"Có bao nhiêu chỉnh hợp không lặp chập {k} của {n} phần tử?", so_chinh_hop(n, k), [math.comb(n, k), n ** k, math.factorial(k)], " · ".join(str(n - i) for i in range(k)) + f" = {so_chinh_hop(n, k)}."
    ket = liet_ke_chinh_hop(4, 3)
    i = r.randrange(len(ket) - 1)
    return f"Liệt kê chỉnh hợp chập 3 của 4 theo thứ tự từ điển. Ngay sau {ds(ket[i])} là gì?", ds(ket[i + 1]), [ds(x) for x in ket[max(0, i - 2):i + 5]], "Tăng vị trí xa nhất về bên phải còn tăng được, rồi điền các số nhỏ nhất chưa dùng."


def _dang_ky_ke_tiep(khoa, ten, sinh, giai):
    @hoi(khoa)
    def _(r):
        ket = sinh(r)
        i = r.randrange(len(ket) - 1)
        return f"Liệt kê {ten} theo thứ tự từ điển. Ngay sau {ds(ket[i])} là gì?", ds(ket[i + 1]), [ds(x) for x in ket[max(0, i - 3):i + 6]], giai


_dang_ky_ke_tiep("nhi_phan", "xâu nhị phân độ dài 5", lambda r: c3.sinh_xau_nhi_phan(5), "Đổi số 0 đầu tiên từ phải sang thành 1, mọi số 1 bên phải nó thành 0.")
_dang_ky_ke_tiep("to_hop", "tổ hợp chập 3 của 7", lambda r: c3.sinh_to_hop(7, 3), "Tăng vị trí đầu tiên từ phải sang chưa đạt giá trị lớn nhất, các vị trí sau tăng liên tiếp từ nó.")
_dang_ky_ke_tiep("hoan_vi", "hoán vị của 5 phần tử", lambda r: c3.sinh_hoan_vi(5), "Tìm i xa nhất bên phải có x[i] < x[i+1], đổi chỗ với số nhỏ nhất lớn hơn nó ở bên phải, rồi đảo ngược phần đuôi.")
_dang_ky_ke_tiep("chinh_hop_lap", "chỉnh hợp có lặp chập 3 của 4", lambda r: c3.sinh_chinh_hop_lap(4, 3), "Giống cộng 1 trong hệ cơ số n, với các chữ số từ 1 tới n.")


@hoi("ha_noi")
def _(r):
    n = r.randint(3, 8)
    if r.random() < 0.5:
        return f"Chuyển {n} đĩa Tháp Hà Nội cần ít nhất bao nhiêu nước?", len(c3.thap_ha_noi(n)), [2 ** n, 2 ** (n - 1), n * n], f"2^{n} − 1."
    d = r.randint(1, n)
    return f"Trong lời giải ngắn nhất với {n} đĩa, đĩa thứ {d} (1 là nhỏ nhất) được chuyển bao nhiêu lần?", sum(x[0] == d for x in c3.thap_ha_noi(n)), [2 ** d, d], f"Đĩa d được chuyển 2^(n − d) = 2^{n - d} lần."


@hoi("luy_thua")
def _(r):
    a, n = r.randint(2, 3), r.randint(6, 40)
    v, x = [], n
    while x:
        v.append(x)
        x //= 2
    return f"Tính {a}^{n} bằng luỹ thừa nhanh. Kể cả lời gọi với số mũ 0, có bao nhiêu lời gọi đệ quy?", len(v) + 1, [n, len(v), len(v) + 3], "Số mũ lần lượt là " + ", ".join(map(str, v + [0])) + "."


@hoi("hau")
def _(r):
    n = r.randint(5, 8)
    x = r.sample(range(1, n + 1), n) if r.random() < 0.5 else r.choice(c3.n_quan_hau(n)["loi_giai"])
    cap = next(((i, j) for i in range(n) for j in range(i + 1, n) if abs(x[i] - x[j]) == j - i), None)
    d, s = co_khong(cap is None)
    return f"Đặt {n} quân hậu, quân ở hàng i nằm tại cột x[i], với x = {ds(x)}. Cách đặt này có hợp lệ không?", d, s, \
        "Mọi cặp đều khác cột và khác đường chéo." if cap is None else f"Quân ở hàng {cap[0] + 1} và hàng {cap[1] + 1} cùng đường chéo."


@hoi("ma_di_tuan")
def _(r):
    n = r.randint(5, 8)
    i, j = r.randint(1, n), r.randint(1, n)
    b = [(i + a, j + c) for a, c in c3.NUOC_MA if 1 <= i + a <= n and 1 <= j + c <= n]
    return f"Trên bàn {n} × {n}, quân mã ở hàng {i}, cột {j} có bao nhiêu nước đi?", len(b), [8], "Các ô tới được: " + ", ".join(map(str, b)) + "."


@hoi("tap_con")
def _(r):
    n, s = r.randint(5, 7), r.randint(6, 12)
    t = c3.tap_con_tong_s(n, s)[0]
    return f"Có bao nhiêu tập con của {{1, …, {n}}} có tổng bằng {s}?", len(t), [], "Các tập: " + "; ".join("{" + ", ".join(map(str, x)) + "}" for x in t) + "."


@hoi("phan_tich")
def _(r):
    n = r.randint(3, 7)
    t = c3.phan_tich_so(n)
    return f"Có bao nhiêu cách viết {n} thành tổng các số nguyên dương, không kể thứ tự (tính cả chính nó)?", len(t), [2 ** (n - 1), n], "Gồm: " + "; ".join("+".join(map(str, x)) for x in t[:8]) + ("; …" if len(t) > 8 else ".")


@hoi("ngoac")
def _(r):
    m = r.randint(2, 6)
    c = c3.so_catalan(7)
    return f"Có bao nhiêu dãy ngoặc đúng gồm {m} cặp ngoặc tròn?", len(c3.day_ngoac_dung(m)), [c[m - 1], c[m + 1], 2 ** m], f"Số Catalan C({2 * m}, {m})/({m} + 1)."


@hoi("tsp")
def _(r):
    n = 4
    w = {(i, j): r.randint(2, 15) for i in range(n) for j in range(i + 1, n)}
    C = [[0 if i == j else w[min(i, j), max(i, j)] for j in range(n)] for i in range(n)]
    k = c3.nguoi_du_lich(C)
    return "Bốn thành phố 0, 1, 2, 3 có chi phí hai chiều " + ", ".join(f"{i}-{j}: {c}" for (i, j), c in w.items()) + ". Chi phí nhỏ nhất để đi hết rồi quay về là bao nhiêu?", k["chi_phi"], \
        [sum(C[a][b] for a, b in zip(p, p[1:])) for p in ((0, 1, 2, 3, 0), (0, 1, 3, 2, 0), (0, 2, 1, 3, 0))], "Một hành trình tối ưu: " + " → ".join(map(str, k["hanh_trinh"])) + "."


def _do_vat(r):
    return r.randint(6, 10), [(r.randint(2, 6), r.randint(3, 15)) for _ in range(4)]


@hoi("cai_tui")
def _(r):
    W, dv = _do_vat(r)
    v = sorted(dv, key=lambda t: -t[1] / t[0])
    k = c3.cai_tui_nhanh_can(W, dv)
    con = W
    tl = 0
    for w, g in v:
        if w <= con:
            con, tl = con - w, tl + g
    return f"Túi chứa được {W}. Đồ vật (trọng lượng, giá trị): " + ", ".join(map(str, dv)) + ". Tổng giá trị lớn nhất là bao nhiêu?", k["gia_tri"], [tl, sum(g for _, g in dv)], "Một cách chọn tối ưu: " + ", ".join(map(str, k["chon"])) + "."


@hoi("sudoku")
def _(r):
    b = c3.DE_SUDOKU_MAU
    lg = c3.giai_sudoku(b, dung_mrv=True)["loi_giai"]
    while True:
        i, j = r.randrange(9), r.randrange(9)
        if b[i][j]:
            continue
        o = set(b[i]) | {b[k][j] for k in range(9)} | {b[i // 3 * 3 + p][j // 3 * 3 + q] for p in range(3) for q in range(3)}
        uv = [v for v in range(1, 10) if v not in o]
        break
    h, c = [v for v in b[i] if v], [b[k][j] for k in range(9) if b[k][j]]
    kh = [b[i // 3 * 3 + p][j // 3 * 3 + q] for p in range(3) for q in range(3) if b[i // 3 * 3 + p][j // 3 * 3 + q]]
    return f"Một ô trống có hàng chứa {ds(h)}, cột chứa {ds(c)}, khối chứa {ds(kh)}. Ô này còn bao nhiêu ứng viên?", len(uv), [], f"Các ứng viên: {ds(uv)}. Lời giải đặt số {lg[i][j]} vào ô này."


@hoi("sudoku_csp")
def _(r):
    m = {t: r.randint(1, 8) for t in "ABCD"}
    while sorted(m.values())[0] == sorted(m.values())[1]:
        m = {t: r.randint(1, 8) for t in "ABCD"}
    return "Bốn ô trống còn số ứng viên: " + ", ".join(f"{t} còn {v}" for t, v in m.items()) + ". Heuristic MRV điền ô nào trước?", min(m, key=m.get), list("ABCD"), "MRV luôn chọn ô có ít ứng viên nhất."


@hoi("tao_sudoku")
def _(r):
    k = r.randint(0, 3)
    dung = "Giữ ô trống, xoá tiếp ô khác" if k == 1 else "Trả giá trị lại cho ô vừa xoá"
    k = k or 2
    return f"Khi sinh đề, sau khi xoá thử một ô, bộ giải đếm được {k} lời giải. Phải làm gì?", dung, ["Giữ ô trống, xoá tiếp ô khác", "Trả giá trị lại cho ô vừa xoá", "Tạo lại lưới từ đầu"], "Đề hợp lệ phải có đúng một lời giải."


@hoi("hau_csp")
def _(r):
    i, j = sorted(r.sample(range(1, 9), 2))
    a, b = r.randint(1, 8), r.randint(1, 8)
    ly = "cùng cột" if a == b else "cùng đường chéo" if abs(a - b) == j - i else None
    d, s = co_khong(ly is None)
    return f"Trong mô hình CSP của 8 quân hậu, X[{i}] = {a} và X[{j}] = {b} có thoả ràng buộc giữa hai biến không?", d, s, f"|X[{i}] − X[{j}]| = {abs(a - b)}, còn khoảng cách hàng là {j - i}" + (f", nên hai quân {ly}." if ly else ", và hai cột khác nhau.")


@hoi("to_mau")
def _(r):
    e = _lien_thong(r, 5, r.randint(1, 5), ts=False)
    k = next(k for k in range(1, 6) if c3.to_mau_do_thi(5, e, k)["mau"])
    return f"Đồ thị 5 đỉnh (0–4) có các cạnh {_canh(e)}. Cần ít nhất bao nhiêu màu để hai đỉnh kề nhau luôn khác màu?", k, [2, 3, 4, 5], f"Một cách tô: {ds(c3.to_mau_do_thi(5, e, k)['mau'])} cho các đỉnh 0–4."


@hoi("lich_thi")
def _(r):
    mon = ["Toán", "Lý", "Hoá", "Văn"]
    dk = {t: r.sample(mon, 2) for t in ("An", "Bình", "Chi", "Dũng")}
    k = c3.xep_lich_thi(dk)
    return "Đăng ký thi: " + "; ".join(f"{t}: {', '.join(m)}" for t, m in dk.items()) + ". Cần ít nhất bao nhiêu ca để không ai trùng lịch?", k["so_ca"], [1, 2, 3, 4], "Một lịch: " + ", ".join(f"{m} ca {c}" for m, c in k["lich"].items()) + "."


@hoi("pascal")
def _(r):
    n = r.randint(4, 9)
    k = r.randint(1, n - 1)
    h = c3.tam_giac_pascal(n + 1)
    return f"C({n}, {k}) trong tam giác Pascal bằng bao nhiêu?", h[n][k], [h[n - 1][k - 1], h[n][k - 1]], f"C({n - 1}, {k - 1}) + C({n - 1}, {k}) = {h[n - 1][k - 1]} + {h[n - 1][k] if k < n else 0}."


@hoi("catalan")
def _(r):
    n = r.randint(3, 7)
    c = c3.so_catalan(n + 1)
    return f"Cho C₀ … C{n - 1} = {ds(c[:n])}. Số Catalan thứ {n} bằng bao nhiêu?", c[n], [sum(c[:n]), c[n - 1] * 2, c[n + 1]], " + ".join(f"{c[i]}·{c[n - 1 - i]}" for i in range(n)) + f" = {c[n]}."


# ==================== Chương 4 ====================
@hoi("sap_xep_tron")
def _(r):
    a = khac(r, 6)
    return f"Dãy {ds(a)} có bao nhiêu cặp nghịch thế (i < j mà a[i] > a[j])?", c4.dem_nghich_the(a), [], "Số phần tử nhỏ hơn đứng sau từng phần tử: " + ", ".join(str(sum(y < x for y in a[i + 1:])) for i, x in enumerate(a)) + "."


@hoi("min_max")
def _(r):
    n = r.choice([4, 8, 16, 32])
    return f"Tìm đồng thời min và max của {n} phần tử bằng chia để trị cần bao nhiêu phép so sánh?", c4.min_max_chia_de_tri(list(range(n)))[2], [2 * n - 2, n - 1, 3 * n // 2], f"3n/2 − 2 = {3 * n // 2} − 2, ít hơn 2n − 2 = {2 * n - 2} của cách trực tiếp."


@hoi("luy_thua_mod")
def _(r):
    a, n, M = r.randint(2, 7), r.randint(5, 20), r.choice([7, 11, 13])
    while a % M == 0:
        a = r.randint(2, 6)
    _, _, vet = c4.luy_thua_mod(a, n, M)
    return f"{a}^{n} mod {M} bằng bao nhiêu?", pow(a, n, M), list(range(M)), "Kết quả theo số mũ: " + ", ".join(f"{a}^{m} ≡ {v}" for m, v in sorted(vet)) + "."


@hoi("fib_ma_tran")
def _(r):
    n = r.randint(3, 9)
    f = [c4.fib_ma_tran(i) for i in range(n + 3)]
    return f"Phần tử hàng 1, cột 1 của ma trận [[1, 1], [1, 0]]^{n} là số nào?", f[n + 1], [f[n], f[n - 1], f[n + 2]], f"Ma trận luỹ thừa n là [[F(n+1), F(n)], [F(n), F(n−1)]] = [[{f[n + 1]}, {f[n]}], [{f[n]}, {f[n - 1]}]]."


@hoi("doi_tien")
def _(r):
    while True:
        mg = [1] + sorted(r.sample(range(3, 10), 2))
        S = r.randint(6, 20)
        t, q = sum(c4.doi_tien_tham_lam(mg, S)[0].values()), c4.doi_tien_qhd(mg, S)
        if t > sum(q.values()) or r.random() < 0.2:
            break
    return f"Với mệnh giá {ds(mg)}, trả số tiền {S} cần ít nhất bao nhiêu tờ?", sum(q.values()), [t], "Cách tốt nhất: " + " + ".join(f"{c} × {m}" for m, c in q.items()) + f". Tham lam dùng {t} tờ."


@hoi("hoat_dong")
def _(r):
    hd = [(s, s + r.randint(1, 5)) for s in (r.randint(0, 10) for _ in range(6))]
    k = c4.chon_hoat_dong(hd)
    return "Các hoạt động (bắt đầu, kết thúc): " + ", ".join(map(str, hd)) + ". Chọn được nhiều nhất bao nhiêu hoạt động không chồng nhau (được bắt đầu đúng lúc hoạt động trước kết thúc)?", len(k), [], "Chọn theo kết thúc sớm nhất: " + ", ".join(map(str, k)) + "."


def _huffman(ham):
    def _(r):
        f = khac(r, 4, 1, 9)
        s = "".join(c * k for c, k in zip("abcd", f))
        ma, bit, _ = ham(s)
        return "Văn bản có tần suất " + ", ".join(f"{c}: {k}" for c, k in zip("abcd", f)) + ". Mã hoá Huffman dùng tổng cộng bao nhiêu bit?", bit, [2 * len(s), 8 * len(s)], "Độ dài mã: " + ", ".join(f"{c} dài {len(m)}" for c, m in sorted(ma.items())) + ". Tổng là Σ tần suất × độ dài."
    return _


hoi("huffman")(_huffman(c4.huffman))
hoi("huffman_dong")(_huffman(c7.huffman_dong))


@hoi("lis")
def _(r):
    a = khac(r, 7)
    d, x, _ = c4.lis_n2(a)
    return f"Dãy con tăng dài nhất của {ds(a)} dài bao nhiêu?", d, [], f"Ví dụ: {ds(x)}."


@hoi("cai_tui_qhd")
def _(r):
    W, dv = _do_vat(r)
    _, _, f = c4.cai_tui_bang(W, dv)
    i, j = r.randint(2, 4), r.randint(4, W)
    w, v = dv[i - 1]
    return f"Đồ vật thứ {i} có trọng lượng {w}, giá trị {v}. Hàng {i - 1} của bảng, với j = 0…{W}, là {ds(f[i - 1])}. Vậy f[{i}][{j}] bằng bao nhiêu?", f[i][j], [f[i - 1][j], f[i - 1][j] + v], \
        (f"max(f[{i - 1}][{j}], f[{i - 1}][{j - w}] + {v}) = max({f[i - 1][j]}, {f[i - 1][j - w] + v})." if w <= j else f"Trọng lượng {w} > {j} nên không lấy được, giữ nguyên {f[i - 1][j]}.")


@hoi("chia_hai")
def _(r):
    a = day(r, 5, 1, 12)
    d, p, q = c4.chia_hai_phan(a)
    return f"Chia {ds(a)} thành hai phần. Chênh lệch tổng nhỏ nhất giữa hai phần là bao nhiêu?", d, [], f"Ví dụ: {ds(p)} và {ds(q)}, có tổng {sum(p)} và {sum(q)}."


@hoi("lcs")
def _(r):
    x, y = ("".join(r.choice("ABCD") for _ in range(6)) for _ in range(2))
    d, s, _ = c4.lcs(x, y)
    return f"Xâu con chung dài nhất (không cần liên tiếp) của {x} và {y} dài bao nhiêu?", d, [an.xau_con_chung_dai_nhat(x, y)[0]], f"Ví dụ: “{s}”." if s else "Hai xâu không có ký tự chung."


@hoi("luoi")
def _(r):
    C = [day(r, 3, 1, 9) for _ in range(3)]
    v, d, _ = c4.duong_di_luoi(C)
    return "Lưới chi phí có các hàng " + ", ".join(map(ds, C)) + ". Đi từ góc trên trái tới góc dưới phải, chỉ sang phải hoặc xuống. Tổng chi phí nhỏ nhất là bao nhiêu?", v, [], "Một đường tối ưu qua các ô có chi phí " + " + ".join(str(C[i][j]) for i, j in d) + "."


@hoi("nhan_ma_tran")
def _(r):
    p = [r.randint(1, 9) for _ in range(4)]
    a, b = p[0] * p[1] * p[2] + p[0] * p[2] * p[3], p[1] * p[2] * p[3] + p[0] * p[1] * p[3]
    return f"Nhân ba ma trận cỡ {p[0]}×{p[1]}, {p[1]}×{p[2]}, {p[2]}×{p[3]}. Số phép nhân vô hướng ít nhất là bao nhiêu?", c4.nhan_day_ma_tran(p)[0], [max(a, b), p[0] * p[1] * p[2] * p[3]], f"(A₁A₂)A₃ cần {a}, còn A₁(A₂A₃) cần {b}."


@hoi("edit")
def _(r):
    x = "".join(r.choice("abc") for _ in range(5))
    y = list(x)
    for _ in range(r.randint(1, 3)):
        i = r.randrange(len(y))
        y[i:i + 1] = r.choice([[], [r.choice("abc")], [y[i], r.choice("abc")]])
        y = y or ["a"]
    y = "".join(y)
    d = c4.khoang_cach_chinh_sua(x, y)[0]
    return f"Cần ít nhất bao nhiêu phép chèn, xoá hoặc thay để biến “{x}” thành “{y}”?", d, [abs(len(x) - len(y))], "Lập bảng f[i][j], lấy nhỏ nhất của ba ô: trên, trái và chéo."


@hoi("giai_ma")
def _(r):
    a = r.choice([55, 60, 65])
    p, q = r.sample([30, 35, 40, 45, 50], 1)[0], r.sample([55, 70, 80, 90], 1)[0]
    s1, s2 = a * p, (100 - a) * q
    t = lambda x: f"{x / 10000:.4f}".replace(".", ",")
    return f"Từ “tôi”: “ăn” có xác suất 0,{a}, “đi” có 0,{100 - a}. Sau “ăn”, từ tốt nhất có xác suất 0,{p}; sau “đi”, từ tốt nhất có 0,{q}. Giải mã tham lam cho câu có xác suất bao nhiêu?", \
        t(s1), [t(s2), t(a * q), t((100 - a) * p)], f"Tham lam chọn “ăn” trước vì 0,{a} lớn hơn, được 0,{a} × 0,{p}. Nhánh “đi” cho {t(s2)}" + (", tốt hơn nhưng bị bỏ lỡ." if s2 > s1 else ".")


@hoi("viterbi")
def _(r):
    cau = [r.choice(["tôi", "ăn", "cơm"]) for _ in range(3)]
    n, _, _, _ = c4.viterbi(cau)
    return ("Mô hình: π(N) = 0,7, π(V) = 0,3; chuyển N→N 0,3, N→V 0,7, V→N 0,6, V→V 0,4; N phát tôi 0,4, ăn 0,05, cơm 0,4; V phát tôi 0,1, ăn 0,5, cơm 0,02. "
            f"Dãy nhãn tốt nhất của câu “{' '.join(cau)}” là gì?", " ".join(n), [" ".join(x) for x, _ in c4.viterbi_vet_can(cau)], "Điền bảng f theo từng từ, lưu nhãn trước cho giá trị lớn nhất, rồi truy vết từ cuối.")


@hoi("hmm")
def _(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    g = math.gcd(a, a + b)
    ps = lambda x, y: f"{x // math.gcd(x, y)}/{y // math.gcd(x, y)}"
    return f"Trong kho dữ liệu, sau nhãn N có {a} lần là V và {b} lần là N. Nếu không làm trơn, xác suất chuyển N→V ước lượng bằng bao nhiêu?", ps(a, a + b), [ps(b, a + b), ps(a, b), ps(1, 2), ps(a, a + b + 1)], f"{a}/({a} + {b})" + (f" = {ps(a, a + b)}." if g > 1 else ".")


# ==================== Chương 5 ====================
@hoi("dslk")
def _(r):
    so = khac(r, 4, 1, 9)
    lenh = [f"cuoi {so[0]}", f"{r.choice(['dau', 'cuoi'])} {so[1]}", f"dau {so[2]}", f"cuoi {so[3]}", r.choice(["dao", f"xoa {so[1]}"])]
    kq = c5.thuc_hien_lenh_danh_sach(lenh)[-1][1]
    ten = {"dau": "thêm đầu", "cuoi": "thêm cuối", "xoa": "xoá", "dao": "đảo ngược"}
    b = kq.split(" → ")
    return "Danh sách rỗng, thực hiện lần lượt: " + ", ".join(" ".join([ten[x.split()[0]]] + x.split()[1:]) for x in lenh) + ". Danh sách cuối cùng là gì?", kq, [x[1:-1].replace(", ", " → ") for x in dao(r, b)], "Trước lệnh cuối: " + c5.thuc_hien_lenh_danh_sach(lenh)[-2][1] + "."


@hoi("josephus")
def _(r):
    n, k = r.randint(5, 9), r.randint(2, 4)
    loai, con = c5.josephus(n, k)
    return f"{n} người đánh số 1–{n} đứng vòng tròn, đếm từ người 1, cứ người thứ {k} thì bị loại. Ai còn lại cuối cùng?", con, list(range(1, n + 1)), "Thứ tự bị loại: " + ", ".join(map(str, loai)) + "."


@hoi("ngoac_ngan_xep")
def _(r):
    s = ""
    for _ in range(3):
        a, b = r.choice(["()", "[]", "{}"])
        s = r.choice([a + s + b, s + a + b])
    if r.random() < 0.5:
        i = r.randrange(6)
        s = s[:i] + r.choice("()[]{}") + s[i + 1:]
    d, x = co_khong(c5.kiem_tra_ngoac(s))
    return f"Biểu thức ngoặc {s} có hợp lệ không?", d, x, "Mỗi ngoặc đóng phải khớp với ngoặc mở gần nhất chưa đóng, và cuối cùng ngăn xếp phải rỗng."


@hoi("bieu_thuc")
def _(r):
    a, b, c, d = (r.randint(1, 9) for _ in range(4))
    s = r.choice([f"{a} + {b} * {c} - {d}", f"( {a} + {b} ) * {c} - {d}", f"{a} * ( {b} + {c} ) - {d}", f"{a} - {b} - {c} * {d}", f"{a} * {b} - ( {c} + {d} )"])
    h = c5.trung_to_sang_hau_to(s)
    return f"Dạng hậu tố của {s} là gì?", h, [c5.trung_to_sang_hau_to(t) for t in (f"{a} + {b} * {c} - {d}", f"( {a} + {b} ) * {c} - {d}", f"{a} * ( {b} + {c} ) - {d}", f"{a} - ( {b} - {c} * {d} )", f"{a} * {b} - {c} + {d}")], f"Tính ngược lại dãy hậu tố được {c5.tinh_hau_to(h)}, bằng giá trị biểu thức gốc."


@hoi("hoan_tac")
def _(r):
    l = [f"go {c}" for c in r.sample("abcde", 3)] + [r.choice(["undo", "undo", "redo", "go x"]) for _ in range(3)]
    v = c5.soan_thao_hoan_tac(l)
    t = [x or "(rỗng)" for _, x in v]
    return "Văn bản rỗng, thực hiện: " + ", ".join(x.replace("go ", "gõ ") for x in l) + ". Nội dung cuối cùng là gì?", t[-1], t + ["(rỗng)", t[2] + "x", t[2][::-1]], "Nội dung sau từng lệnh: " + ", ".join(t) + "."


@hoi("cau_truc_khac")
def _(r):
    a, k = khac(r, 5, 1, 20), r.randint(1, 3)
    s = c5.MinStack()
    for x in a:
        s.push(x)
    for _ in range(k):
        s.pop()
    return f"Đẩy lần lượt {ds(a)} vào MinStack rồi lấy ra {k} phần tử. Giá trị nhỏ nhất hiện tại là bao nhiêu?", s.min(), a, f"Còn lại {ds(a[:-k])}."


@hoi("hang_doi_vong")
def _(r):
    n = r.randint(4, 6)
    dau, so = r.randrange(n), r.randint(1, n - 1)
    return f"Hàng đợi vòng có sức chứa {n}, chỉ số từ 0, đang có đầu = {dau} và số phần tử = {so}. Phần tử mới được ghi vào ô nào?", (dau + so) % n, list(range(n)), f"(đầu + số) mod n = ({dau} + {so}) mod {n}."


@hoi("cua_so")
def _(r):
    a, k = khac(r, 6, 1, 20), r.randint(2, 3)
    m = c5.max_cua_so_truot(a, k)
    t = c5.phan_tu_lon_hon_ke_tiep(a)
    i = r.randrange(5)
    if r.random() < 0.5:
        return f"Với {ds(a)}, phần tử lớn hơn kế tiếp ở bên phải của {a[i]} là số nào? (−1 nếu không có)", t[i], a + [-1], f"Kết quả cho cả dãy: {ds(t)}."
    return f"Giá trị lớn nhất của từng cửa sổ độ dài {k} trên {ds(a)} là dãy nào?", ds(m), [ds([min(a[i:i + k]) for i in range(7 - k)]), ds(a[:7 - k]), ds(a[k - 1:])] + dao(r, m), f"Có {7 - k} cửa sổ, mỗi cửa sổ lấy số lớn nhất."


@hoi("mo_phong")
def _(r):
    d, x = sorted(r.sample(range(0, 12), 3)), [r.randint(2, 6) for _ in range(3)]
    het, cho = 0, []
    for t, p in zip(d, x):
        cho.append(max(0, het - t))
        het = max(het, t) + p
    return f"Một máy phục vụ ba yêu cầu đến lúc {ds(d)} với thời gian xử lý {ds(x)}. Yêu cầu thứ ba phải chờ bao lâu?", cho[2], [], f"Thời gian chờ của ba yêu cầu: {ds(cho)}."


@hoi("phat_lai")
def _(r):
    n, m = r.randint(3, 5), r.randint(6, 11)
    b = c5.BoNhoPhatLai(n, seed=0)
    for i in range(1, m + 1):
        b.them(i)
    return f"Bộ nhớ phát lại sức chứa {n}, thêm lần lượt 1, 2, …, {m}. Nội dung mảng theo thứ tự ô nhớ là gì?", ds(b.a), [ds(b.theo_thoi_gian()), ds(range(1, n + 1))] + dao(r, b.a), f"Giá trị x nằm ở ô (x − 1) mod {n}, giá trị mới ghi đè giá trị cũ."


# ==================== Chương 6 ====================
@hoi("bieu_dien")
def _(r):
    n = r.randint(5, 7)
    e = _lien_thong(r, n, 2, False)
    u = r.randrange(n)
    ke = c6.danh_sach_ke(n, e)
    return f"Đồ thị vô hướng có các cạnh {_canh(e)}. Bậc của đỉnh {u} là bao nhiêu?", len(ke[u]), [], f"Các đỉnh kề với {u}: " + ", ".join(map(str, ke[u])) + "."


@hoi("duyet")
def _(r):
    n = 6
    e = _lien_thong(r, n, 2, False)
    ke = c6.danh_sach_ke(n, e)
    b, d = c6.bfs(ke, 0)[0], c6.dfs(ke, 0)
    ten, dung, kia = r.choice([("BFS", b, d), ("DFS", d, b)])
    return f"Đồ thị vô hướng có các cạnh {_canh(e)}. Xuất phát từ đỉnh 0, ưu tiên đỉnh kề có số nhỏ hơn, {ten} thăm theo thứ tự nào?", ds(dung), [ds(kia)] + dao(r, dung)[1:], "BFS đi theo từng mức khoảng cách, DFS đi sâu hết một nhánh rồi mới lùi."


@hoi("tinh_chat")
def _(r):
    n = 7
    e = sorted({tuple(sorted(r.sample(range(n), 2))) for _ in range(r.randint(3, 6))})
    tp = c6.thanh_phan_lien_thong(c6.danh_sach_ke(n, e))
    return f"Đồ thị vô hướng 7 đỉnh (0–6) có các cạnh {_canh(e)}. Có bao nhiêu thành phần liên thông?", len(tp), [], "Các thành phần: " + ", ".join("{" + ", ".join(map(str, t)) + "}" for t in tp) + "."


@hoi("dijkstra")
def _(r):
    e = _lien_thong(r, 5, 3)
    d, cha, _ = c6.dijkstra(c6.danh_sach_ke(5, e), 0)
    t = r.randint(2, 4)
    return f"Đồ thị vô hướng có các cạnh (đỉnh-đỉnh:trọng số) {_canh(e)}. Khoảng cách ngắn nhất từ 0 tới {t} là bao nhiêu?", d[t], [w for u, v, w in e if {u, v} == {0, t}], "Một đường ngắn nhất: " + " → ".join(map(str, c6.truy_vet(cha, 0, t))) + "."


@hoi("bellman")
def _(r):
    h = [0] + [r.randint(0, 6) for _ in range(3)]
    e = [(u, v, r.randint(0, 6) + h[u] - h[v]) for u, v in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3))]
    d, cha, _ = c6.bellman_ford(4, e, 0)
    return "Đồ thị có hướng gồm các cung " + ", ".join(f"{u}→{v}: {w}" for u, v, w in e) + ". Khoảng cách ngắn nhất từ 0 tới 3 là bao nhiêu?", d[3], [], "Một đường ngắn nhất: " + " → ".join(map(str, c6.truy_vet(cha, 0, 3))) + "."


@hoi("cay_khung")
def _(r):
    e = _lien_thong(r, 5, 3)
    t, c, _ = c6.kruskal(5, e)
    return f"Đồ thị vô hướng có các cạnh (đỉnh-đỉnh:trọng số) {_canh(e)}. Tổng trọng số của cây bao trùm nhỏ nhất là bao nhiêu?", t, [sum(w for *_, w in e)], f"Kruskal chọn các cạnh {_canh(c)}."


@hoi("topo")
def _(r):
    n = 5
    ten = r.sample(range(n), n)
    e = sorted({(ten[i], ten[j]) for i, j in (sorted(r.sample(range(n), 2)) for _ in range(6))})
    t = c6.sap_xep_topo_kahn(n, e)
    sai = []
    for _ in range(60):
        p = r.sample(range(n), n)
        if any(p.index(u) > p.index(v) for u, v in e):
            sai.append(ds(p))
    return "Đồ thị có hướng gồm các cung " + ", ".join(f"{u}→{v}" for u, v in e) + ". Dãy nào là một thứ tự tô-pô?", ds(t), sai, "Trong thứ tự tô-pô, mọi cung đều đi từ đỉnh đứng trước tới đỉnh đứng sau. Mỗi dãy còn lại có ít nhất một cung đi ngược."


@hoi("luong")
def _(r):
    e = [(u, v, r.randint(1, 9)) for u, v in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3))]
    ra, vao = e[0][2] + e[1][2], e[3][2] + e[4][2]
    return "Mạng có các cung " + ", ".join(f"{u}→{v}: {w}" for u, v, w in e) + ". Luồng cực đại từ 0 tới 3 là bao nhiêu?", c6.luong_cuc_dai(4, e, 0, 3)[0], [ra, vao, ra + vao], f"Luồng không vượt quá lát cắt nào: ra khỏi 0 là {ra}, vào 3 là {vao}, tách {{0, 1}} là {e[1][2] + e[2][2] + e[3][2]}, tách {{0, 2}} là {e[0][2] + e[4][2]}."


@hoi("euler")
def _(r):
    n = 5
    e = _lien_thong(r, n, 4, False)
    if r.random() < 0.5:
        p = r.sample(range(n), n)
        e = sorted(tuple(sorted(x)) for x in zip(p, p[1:] + p[:1]))
    bac = [sum(u in x for x in e) for u in range(n)]
    d, s = co_khong(all(b % 2 == 0 for b in bac))
    return f"Đồ thị liên thông có các cạnh {_canh(e)}. Đồ thị này có chu trình Euler không?", d, s, f"Bậc của các đỉnh 0–4: {ds(bac)}. Cần mọi bậc đều chẵn."


@hoi("a_sao")
def _(r):
    u, g = (r.randint(0, 9), r.randint(0, 9)), (r.randint(0, 9), r.randint(0, 9))
    k = r.randint(1, 9)
    dx, dy = abs(u[0] - g[0]), abs(u[1] - g[1])
    return f"Trên lưới đi bốn hướng, ô {u} có g = {k}, đích ở {g}. Dùng khoảng cách Manhattan thì f = g + h bằng bao nhiêu?", k + dx + dy, [dx + dy, k + max(dx, dy), k], f"h = {dx} + {dy} = {dx + dy}, f = {k} + {dx + dy}."


@hoi("a_sao_ngau_nhien")
def _(r):
    n = r.randint(5, 40)
    return f"Trên lưới trống {n} × {n}, đi bốn hướng từ góc trên trái tới góc dưới phải, đường ngắn nhất gồm bao nhiêu bước?", 2 * (n - 1), [2 * n, n, n * n], f"Phải đi {n - 1} bước ngang và {n - 1} bước dọc."


# ==================== Chương 7 ====================
@hoi("bst")
def _(r):
    a = khac(r, 7, 1, 60)
    g = c7.xay_bst(a)
    if r.random() < 0.5:
        return f"Chèn lần lượt {ds(a)} vào cây nhị phân tìm kiếm rỗng. Chiều cao cây (tính theo số nút) là bao nhiêu?", c7.chieu_cao(g), [], f"Duyệt trước của cây: {ds(c7.duyet_truoc(g))}."
    x = r.choice(a[2:])
    dd = c7.tim(g, x)[1]
    return f"Chèn lần lượt {ds(a)} vào cây nhị phân tìm kiếm rỗng. Tìm {x} phải so sánh với bao nhiêu nút?", len(dd), [], "Đường đi: " + " → ".join(map(str, dd)) + "."


@hoi("khoi_phuc_cay")
def _(r):
    g = c7.xay_bst(khac(r, 6, 1, 40))
    t, i, s = c7.duyet_truoc(g), c7.duyet_giua(g), c7.duyet_sau(g)
    return f"Cây nhị phân có duyệt trước {ds(t)} và duyệt giữa {ds(i)}. Duyệt sau là dãy nào?", ds(s), [ds(t[::-1]), ds(i[::-1])] + dao(r, s), f"Gốc là {t[0]}; các số bên trái nó trong duyệt giữa thuộc cây con trái."


@hoi("avl")
def _(r):
    a = khac(r, 6, 1, 60)
    g = None
    for x in a:
        g = c7.chen_avl(g, x)
    return f"Chèn lần lượt {ds(a)} vào cây AVL rỗng. Giá trị ở gốc là bao nhiêu?", g.gt, a, f"Duyệt trước của cây cuối cùng: {ds(c7.duyet_truoc(g))}."


@hoi("chieu_cao")
def _(r):
    n = r.choice([7, 15, 31, 63, 127])
    if r.random() < 0.5:
        return f"Chèn 1, 2, …, {n} theo thứ tự tăng vào cây tìm kiếm thường. Chiều cao cây là bao nhiêu?", n, [n.bit_length(), n // 2, n - 1], "Mỗi giá trị mới đều đi hết sang phải nên cây thành một đường thẳng."
    return f"Chèn 1, 2, …, {n} theo thứ tự tăng vào cây AVL. Chiều cao cây là bao nhiêu?", c7.chieu_cao_avl_tang_dan(n), [n, n // 2], f"Với n = 2^h − 1 và chèn tăng dần, cây AVL thành cây đầy, cao log₂({n} + 1)."


@hoi("dong")
def _(r):
    a = khac(r, 6, 1, 40)
    h = c7.Dong()
    for x in a[:-1]:
        h.them(x)
    truoc = list(h.a)
    h.them(a[-1])
    return f"Đống cực đại đang là {ds(truoc)}. Thêm {a[-1]} thì mảng trở thành gì?", ds(h.a), [ds(truoc + [a[-1]]), ds(sorted(h.a, reverse=True))] + dao(r, h.a), "Đặt vào cuối mảng rồi đổi chỗ với cha chừng nào còn lớn hơn cha."


@hoi("fenwick")
def _(r):
    i = r.randint(1, 40)
    v, x = [], i
    while x:
        v.append(x)
        x -= x & -x
    return f"Tính tổng tiền tố tới vị trí {i} trên cây Fenwick phải đọc những ô nào?", ds(v), [ds(range(i, max(0, i - 3), -1)), ds(v[:-1] or [1]), ds([i, i // 2]), ds(v + [1]) if v[-1] != 1 else ds([1, i]), ds([i + 1, i])], "Mỗi bước bỏ bit 1 thấp nhất: i ← i − (i & −i), tới khi i = 0."


@hoi("cay_quyet_dinh")
def _(r):
    a, b = r.choice([(5, 5), (4, 1), (3, 1), (6, 4), (8, 0), (2, 3), (1, 9), (7, 3)])
    s = lambda x: f"{x:.3f}".rstrip("0").rstrip(".").replace(".", ",")
    g = c7.gini(["có"] * a + ["không"] * b)
    p = a / (a + b)
    return f"Một nhóm có {a} mẫu “có” và {b} mẫu “không”. Chỉ số Gini bằng bao nhiêu?", s(g), [s(p), s(1 - p), s(p * p + (1 - p) ** 2), s(p * (1 - p)), s(0.5), s(1)], f"1 − ({a}/{a + b})² − ({b}/{a + b})²."


@hoi("qua_khop")
def _(r):
    kt = sorted(khac(r, 4, 60, 95))
    vt = r.randrange(1, 3)
    test = kt[:vt] + [kt[3]] + kt[vt:3][::-1]
    train = sorted(khac(r, 3, 85, 99)) + [100]
    return "Cây sâu 1, 3, 5, 9 có độ chính xác huấn luyện " + ", ".join(f"{x}%" for x in train) + " và kiểm tra " + ", ".join(f"{x}%" for x in test) + ". Nên chọn độ sâu nào?", [1, 3, 5, 9][vt], [1, 3, 5, 9], "Chọn theo tập kiểm tra. Độ chính xác huấn luyện 100% là dấu hiệu cây đã học thuộc dữ liệu."


@hoi("minimax_cay")
def _(r):
    la = khac(r, 6, 1, 20)
    v = c7.minimax_cay(la, 2)[0] if len(la) == 4 else max(min(la[0:2]), min(la[2:4]), min(la[4:6]))
    n = [ds(la[i:i + 2]) for i in (0, 2, 4)]
    return f"Gốc là người chơi max có ba nút con min, với các lá {', '.join(n)}. Giá trị minimax của gốc là bao nhiêu?", v, la, "Giá trị ba nút min: " + ", ".join(str(min(la[i:i + 2])) for i in (0, 2, 4)) + ". Gốc lấy lớn nhất."


@hoi("caro")
def _(r):
    while True:
        o = list("XXXOOO   ")
        r.shuffle(o)
        g = c7.CoCaro(3)
        if g.ket_thuc(o) is None:
            v = g.alpha_beta(o, True)
            break
    ten = {1: "X thắng", 0: "Hoà", -1: "O thắng"}
    b = "".join(c if c != " " else "·" for c in o)
    return f"Thế cờ ba hàng {b[:3]} / {b[3:6]} / {b[6:]} (dấu · là ô trống), tới lượt X. Hai bên chơi tối ưu thì kết quả là gì?", ten[v], list(ten.values()), "Thử từng ô trống cho X, rồi mọi cách đáp lại của O."


@hoi("caro_4")
def _(r):
    b, d = r.randint(2, 5), r.randint(2, 4)
    return f"Cây trò chơi có {b} nước đi ở mỗi thế cờ và tìm tới độ sâu {d}. Không cắt tỉa thì phải lượng giá bao nhiêu lá?", b ** d, [b * d, d ** b, b ** (d - 1), b ** (d + 1)], f"{b}^{d} = {b ** d}. Vì số lá tăng theo hàm mũ nên phải giới hạn độ sâu."


# ==================== Bổ sung ====================
@hoi("lap_lich_trong_so")
def _(r):
    v = [(t, s, s + r.randint(1, 5), r.randint(2, 15)) for t, s in zip("ABCD", day(r, 4, 0, 8))]
    p, chon, _ = an.lap_lich_co_trong_so(v)
    return "Các việc (bắt đầu–kết thúc, lợi nhuận): " + ", ".join(f"{t} ({a}–{b}, {c})" for t, a, b, c in v) + ". Lợi nhuận lớn nhất khi không việc nào chồng nhau là bao nhiêu?", p, [sum(x[3] for x in v), max(x[3] for x in v)], "Chọn " + ", ".join(chon) + "."


@hoi("xau_con_chung")
def _(r):
    x, y = ("".join(r.choice("ABC") for _ in range(7)) for _ in range(2))
    d, s = an.xau_con_chung_dai_nhat(x, y)
    return f"Xâu con chung dài nhất gồm các ký tự liên tiếp của {x} và {y} dài bao nhiêu?", d, [c4.lcs(x, y)[0]], f"Ví dụ: “{s}”. Nếu không cần liên tiếp thì là {c4.lcs(x, y)[0]}."


@hoi("cache")
def _(r):
    yc, c = [r.choice("ABCD") for _ in range(8)], r.choice(["FIFO", "LRU"])
    t, vet = an.mo_phong_cache(yc, 3, c)[:2]
    return f"Bộ nhớ đệm 3 ô, ban đầu rỗng, dùng chiến lược {c}. Dãy yêu cầu {' '.join(yc)} gây ra bao nhiêu lần trượt?", t, [], "Trượt ở các yêu cầu thứ " + ", ".join(str(i + 1) for i, v in enumerate(vet) if v[2]) + "."


@hoi("may_ban_ve")
def _(r):
    g = r.randint(3, 45)
    t = r.choice([x for x in (20, 50, 100) if x > g])
    x = an.may_ban_ve(g, t)
    return f"Vé giá {g}, khách đưa {t}. Máy có các đồng 1, 2, 5, 10, 20 và luôn trả đồng lớn nhất có thể. Máy trả lại bao nhiêu đồng xu?", len(x), [], f"Tiền thừa {t - g} = " + " + ".join(map(str, x)) + "."


@hoi("tre_han")
def _(r):
    t, d = day(r, 3, 1, 6), khac(r, 3, 2, 12)
    L = an.giam_tre_han(t, d)[0]
    tt = sorted(range(3), key=lambda i: d[i])
    return "Ba việc có thời gian và hạn: " + ", ".join(f"({a}, {b})" for a, b in zip(t, d)) + ". Xếp theo hạn sớm nhất trước thì độ trễ lớn nhất là bao nhiêu?", L, [], "Thời điểm xong và hạn theo thứ tự làm: " + ", ".join(f"{sum(t[j] for j in tt[:k + 1])}/{d[i]}" for k, i in enumerate(tt)) + "."


@hoi("tim_xau")
def _(r):
    p = "".join(r.choice("AB") for _ in range(6))
    l = an.bang_lps(p)
    return f"Bảng tiền tố (lps) của mẫu {p} trong thuật toán KMP là gì?", ds(l), [ds([max(0, x - 1) for x in l]), ds([0] + l[:-1]), ds([0] * 6), ds(l[:-1] + [l[-1] + 1])] + dao(r, l), "lps[i] là độ dài tiền tố thực sự dài nhất của p[1..i] đồng thời là hậu tố của nó."


@hoi("dao_chu")
def _(r):
    a = "".join(r.choice("abcde") for _ in range(6))
    b = "".join(r.sample(a, 6))
    if r.random() < 0.5:
        i = r.randrange(6)
        b = b[:i] + r.choice("abcde") + b[i + 1:]
    d, s = co_khong(an.la_dao_chu(a, b))
    return f"“{a}” và “{b}” có phải là đảo chữ của nhau không?", d, s, f"Sắp các ký tự: {''.join(sorted(a))} và {''.join(sorted(b))}."


@hoi("bam")
def _(r):
    m, k = r.choice([5, 7]), khac(r, 5, 10, 60)
    o, _ = an.bang_bam(k[:4], m, xu_ly="do_tuyen_tinh")
    o2, _ = an.bang_bam(k, m, xu_ly="do_tuyen_tinh")
    return f"Bảng băm {m} ô, h(k) = k mod {m}, dò tuyến tính. Sau khi thêm {ds(k[:4])}, khoá {k[4]} rơi vào ô nào?", o2.index(k[4]), list(range(m)), f"h({k[4]}) = {k[4] % m}; các ô đã có khoá: " + ", ".join(str(i) for i, x in enumerate(o) if x is not None) + "."


@hoi("sap_xep_an")
def _(r):
    a = day(r, 8, 0, 4)
    c = [a.count(i) for i in range(5)]
    return f"Sắp xếp đếm dãy {ds(a)} với các giá trị từ 0 tới 4. Mảng đếm, trước khi cộng dồn, là gì?", ds(c), [ds([sum(c[:i + 1]) for i in range(5)]), ds(sorted(c))] + dao(r, c), "Ô thứ v chứa số lần giá trị v xuất hiện."


@hoi("phuong_trinh")
def _(r):
    a = r.randint(0, 4)
    b, k = a + r.choice([2, 4]), 0
    c = r.randint(a * a + 1, b * b - 1)
    g = (a + b) // 2
    while g * g == c:
        c = r.randint(a * a + 1, b * b - 1)
    dung = f"[{a}, {g}]" if g * g > c else f"[{g}, {b}]"
    return f"Tìm nghiệm của f(x) = x² − {c} trên [{a}, {b}] bằng phương pháp chia đôi. Sau bước đầu tiên, khoảng còn lại là gì?", dung, [f"[{a}, {g}]", f"[{g}, {b}]", f"[{a}, {b}]"], f"f({g}) = {g * g - c}, f({a}) = {a * a - c}. Giữ nửa có hai đầu trái dấu."


@hoi("he_tuyen_tinh")
def _(r):
    x, y = r.randint(1, 5), r.randint(1, 5)
    a, d = r.randint(2, 4), r.randint(2, 4)
    return f"Hệ {a}x + y = {a * x}, x + {d}y = {d * y}. Bắt đầu từ (0, 0), một vòng lặp Jacobi cho nghiệm xấp xỉ nào?", f"({x}, {y})", [f"({y}, {x})", f"({a * x}, {d * y})", "(0, 0)", f"({x + 1}, {y})", f"({x}, {y + 1})"], f"x = ({a * x} − 0)/{a}, y = ({d * y} − 0)/{d}. Jacobi dùng giá trị cũ cho cả hai ẩn."


@hoi("truy_hoi")
def _(r):
    c, f, n = day(r, 2, 1, 3), day(r, 2, 0, 3), r.randint(4, 6)
    v = list(f)
    while len(v) <= n:
        v.append(c[0] * v[-1] + c[1] * v[-2])
    return f"Cho f(0) = {f[0]}, f(1) = {f[1]}, f(n) = {c[0]}·f(n−1) + {c[1]}·f(n−2). Tính f({n}).", an.truy_hoi_tuyen_tinh(c, f, n), [v[n - 1], v[n - 2]], f"Dãy: {ds(v)}."


@hoi("fft")
def _(r):
    p, q = day(r, 2, 1, 6), day(r, 2, 1, 6)
    t = an.nhan_da_thuc_fft(p, q)
    return f"Nhân hai đa thức có hệ số (bậc thấp trước) {ds(p)} và {ds(q)}. Hệ số của tích là gì?", ds(t), [ds([p[0] * q[0], p[1] * q[1]]), ds([p[0] * q[0], p[0] * q[1], p[1] * q[1]]), ds([p[0] * q[0], p[1] * q[0], p[1] * q[1]]), ds([t[0], t[1] + 1, t[2]])] + dao(r, t), f"Hệ số giữa là {p[0]}·{q[1]} + {p[1]}·{q[0]}."


@hoi("dtw")
def _(r):
    a, b = day(r, 3, 1, 6), day(r, 3, 1, 6)
    d, _, g = an.dtw(a, b)
    return f"Khoảng cách DTW giữa {ds(a)} và {ds(b)} (chi phí ghép là |a − b|) bằng bao nhiêu?", d, [sum(abs(x - y) for x, y in zip(a, b))], "Một cách ghép tối ưu: " + ", ".join(f"{a[i]}–{b[j]}" for i, j in g) + "."


@hoi("bresenham")
def _(r):
    x0, y0, x1, y1 = day(r, 4, 0, 12)
    return f"Thuật toán Bresenham vẽ đoạn thẳng từ ({x0}, {y0}) tới ({x1}, {y1}) bằng bao nhiêu điểm ảnh, kể cả hai đầu?", len(an.bresenham(x0, y0, x1, y1)), [abs(x1 - x0) + abs(y1 - y0), max(abs(x1 - x0), abs(y1 - y0))], f"max(|Δx|, |Δy|) + 1 = max({abs(x1 - x0)}, {abs(y1 - y0)}) + 1."


@hoi("xoan_oc")
def _(r):
    M = [khac(r, 3, 1, 9) for _ in range(3)]
    k = an.xoan_oc(M)
    return "Ma trận có các hàng " + ", ".join(map(ds, M)) + ". In theo vòng xoắn ốc được dãy nào?", ds(k), [ds(sum(M, [])), ds(an.xoan_oc([list(c) for c in zip(*M)]))] + dao(r, k), "Hàng trên, cột phải, hàng dưới (phải sang trái), cột trái (dưới lên), rồi vào trong."


@hoi("phu_dinh")
def _(r):
    e = _lien_thong(r, 6, 2, False)
    C = sorted(an.phu_dinh_toi_uu(6, e))
    return f"Đồ thị có các cạnh {_canh(e)}. Cần chọn ít nhất bao nhiêu đỉnh để mỗi cạnh có ít nhất một đầu được chọn?", len(C), [], f"Ví dụ: chọn các đỉnh {ds(C)}."


@hoi("da_luong")
def _(r):
    n, p = r.randint(5, 20), r.randint(2, 4)
    return f"Chia {n} hàng của ma trận cho {p} luồng sao cho đều nhất. Luồng nhiều việc nhất phải tính bao nhiêu hàng?", -(-n // p), [n // p, n % p, n], f"⌈{n}/{p}⌉ = {-(-n // p)}."


# ==================== Câu hỏi chung ====================
_DOI = [(" < ", " > "), (" > ", " < "), (" ≤ ", " ≥ "), (" ≥ ", " ≤ "), (" + ", " − "), (" − ", " + "), ("min", "max"), ("max", "min"),
        ("ĐÚNG", "SAI"), ("SAI", "ĐÚNG"), (" and ", " or "), (" = ", " ≠ "), (" ≠ ", " = "), ("← 0", "← 1"), ("← 1", "← 0"),
        ("trái", "phải"), ("phải", "trái"), ("tăng dần", "giảm dần"), ("giảm dần", "tăng dần"), ("TRUE", "FALSE"), ("FALSE", "TRUE"), ("left", "right"), ("right", "left"),
        ("smallest", "largest"), ("largest", "smallest"), ("ascending", "descending"), ("div 2", "div 3"), ("nhỏ nhất", "lớn nhất"), ("lớn nhất", "nhỏ nhất")]


def _dien_ma_gia(r, khoa, lang):
    """Che một dòng lệnh của mã giả; phương án sai là chính dòng đó bị sửa một chỗ, hoặc các dòng khác."""
    dong = dich(MA_GIA[khoa], lang).split("\n")
    sach = [re.sub(r"\s*//.*", "", d) for d in dong]
    chon = [i for i, d in enumerate(sach) if d.startswith("    ") and re.search(r"←|\b(if|while|for|return)\b", d)]
    i = r.choice(chon or [i for i, d in enumerate(sach) if d.strip()])
    dung = sach[i].strip()
    sai = [dung.replace(a, b, 1) for a, b in _DOI if a in dung]
    r.shuffle(sai)
    con = [d.strip() for j, d in enumerate(sach) if j in chon and d.strip() != dung]
    khac_bai = [d.strip() for k in r.sample(list(MA_GIA), 4) for d in dich(MA_GIA[k], lang).split("\n") if "←" in d and "//" not in d]
    r.shuffle(con)
    thut = len(sach[i]) - len(sach[i].lstrip())
    che = "\n".join(dong[:i] + [" " * thut + "▢▢▢▢▢▢"] + dong[i + 1:])
    return "Dòng nào còn thiếu trong đoạn mã giả sau?", dung, sai[:3] + con + khac_bai, "Bạn có thể đối chiếu với phần Mã giả ở đầu bài.", che


def _nhan_y_tuong(r, khoa):
    ten, nhom = DANH_MUC[khoa][:2]
    cam = set().union(*(s for s in _GAN_GIONG if khoa in s))
    ung = [k for _, dm in CHUONG for k, v in dm.items() if v[1] != nhom and k not in cam and (khoa in dm) == (r.random() < 0.7)]
    r.shuffle(ung)
    return f"Đoạn nào mô tả đúng ý tưởng của bài “{ten}”?", BAI_GIANG[khoa][0], [BAI_GIANG[k][0] for k in ung[:6]], "Các đoạn còn lại là ý tưởng của những bài khác."


def tao_cau_hoi(khoa, seed=None, lang="vi"):
    """Trả về {question, code, options, answer (chỉ số), explain, seed} cho một bài."""
    seed = random.randrange(10 ** 6) if seed is None else seed
    r = random.Random(f"{khoa}-{seed}")
    x, ma = r.random(), None
    if x < 0.65:
        cau, dung, sai, giai = TINH_TAY[khoa](r)
    elif x < 0.9:
        cau, dung, sai, giai, ma = _dien_ma_gia(r, khoa, lang)
    else:
        cau, dung, sai, giai = _nhan_y_tuong(r, khoa)
    if isinstance(dung, int):                       # bổ sung các số lân cận làm phương án nhiễu
        gan = [dung + d for d in (1, -1, 2, -2, 3, 4) if dung < 0 or dung + d >= 0]
        r.shuffle(gan)
        sai = [s for s in sai if isinstance(s, int)] + gan
    dung = str(dung)
    khac_nhau = [s for s in dict.fromkeys(map(str, sai)) if s != dung]
    if len(sai) > 3 and ma is None:                 # giữ vài phương án đầu (nhiễu có chủ ý), còn lại lấy ngẫu nhiên
        khac_nhau = khac_nhau[:2] + r.sample(khac_nhau[2:], len(khac_nhau) - 2) if len(khac_nhau) > 2 else khac_nhau
    lua = khac_nhau[:3] + [dung]
    r.shuffle(lua)
    am = lambda s: re.sub(r"(?<![\w)])-(?=\d)", "−", s)     # số âm viết bằng dấu trừ thật
    kq = {"question": am(cau), "code": ma, "options": [am(s) for s in lua], "explain": am(giai)}
    if lang == "en":            # mã giả đã dịch ở _dien_ma_gia; số thập phân đổi dấu phẩy thành dấu chấm
        doi = lambda s: re.sub(r"(?<=\d),(?=\d)", ".", dich(s, lang))
        kq = {**kq, "question": doi(kq["question"]), "options": [doi(s) for s in kq["options"]], "explain": doi(kq["explain"])}
    return {**kq, "answer": lua.index(dung), "seed": seed}
