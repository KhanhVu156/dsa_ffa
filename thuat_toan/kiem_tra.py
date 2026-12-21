"""Kiểm tra tính đúng của từng bài: chạy trên dữ liệu ngẫu nhiên rồi đối chiếu với một
cách tính độc lập (vét cạn, thư viện chuẩn) hoặc với tính chất mà lời giải đúng phải có."""

import cmath
import collections
import functools
import heapq
import itertools
import math
import random

from logic import liet_ke_chinh_hop, sinh_ke_tiep_chinh_hop_generator
from . import an_bo_sung as an, ch1_co_ban as c1, ch2_sap_xep as c2, ch3_liet_ke as c3
from . import ch4_mo_hinh as c4, ch5_cau_truc as c5, ch6_do_thi as c6, ch7_cay as c7

KIEM_TRA = collections.defaultdict(list)     # khoá -> [(mô tả, số lần thử, hàm(rng) -> bool)]


def kt(khoa, mo_ta, lan=100):
    def ghi(ham):
        KIEM_TRA[khoa].append((mo_ta, lan, ham))
        return ham
    return ghi


def kiem_tra(khoa, seed=None):
    """Chạy mọi phép kiểm tra của một bài. Trả về (đạt hết?, seed, [{name, trials, status, msg}])."""
    seed = random.randrange(10 ** 6) if seed is None else seed
    kq = []
    for mo_ta, lan, ham in KIEM_TRA[khoa]:
        rng, dat, loi, thu = random.Random(seed), True, "", 0
        try:
            while dat and thu < lan:
                thu += 1
                dat = bool(ham(rng))
            if not dat:
                loi = f"Sai ở lần thử {thu}"
        except Exception as e:                # thuật toán lỗi cũng là không đạt, không làm hỏng trang
            dat, loi = False, f"Lỗi ở lần thử {thu}: {type(e).__name__}"
        kq.append({"name": mo_ta, "trials": thu, "status": dat, "msg": loi})
    return all(r["status"] for r in kq), seed, kq


# ---------- Sinh dữ liệu ----------
def day(r, n=20, lo=-20, hi=20, it_nhat=0):
    return [r.randint(lo, hi) for _ in range(r.randint(it_nhat, n))]


def xau(r, n=12, chu="abc", it_nhat=0):
    return "".join(r.choice(chu) for _ in range(r.randint(it_nhat, n)))


def do_thi(r, n, p=0.4):
    return [(u, v) for u, v in itertools.combinations(range(n), 2) if r.random() < p]


def do_thi_ts(r, n, p=0.5):
    """Đồ thị vô hướng liên thông có trọng số dương."""
    canh = {(r.randrange(v), v) for v in range(1, n)} | set(do_thi(r, n, p))
    return [(u, v, r.randint(1, 20)) for u, v in sorted(canh)]


def cung(r, n, p=0.3):
    return [(u, v) for u in range(n) for v in range(n) if u != v and r.random() < p]


def kc_vet_can(n, canh, s):
    """Khoảng cách ngắn nhất bằng cách thử mọi đường đi đơn (n nhỏ)."""
    ke, d = collections.defaultdict(list), [math.inf] * n
    for u, v, w in canh:
        ke[u].append((v, w))

    def di(u, tong, tham):
        d[u] = min(d[u], tong)
        for v, w in ke[u]:
            if v not in tham:
                di(v, tong + w, tham | {v})
    di(s, 0, {s})
    return d


def toi_duoc(n, canh):
    R = [[i == j for j in range(n)] for i in range(n)]
    for u, v in canh:
        R[u][v] = True
    for k, i, j in itertools.product(range(n), repeat=3):
        R[i][j] = R[i][j] or (R[i][k] and R[k][j])
    return R


def tap_con(ds):
    return itertools.chain.from_iterable(itertools.combinations(ds, k) for k in range(len(ds) + 1))


def cai_tui_vet_can(W, do_vat):
    return max(sum(v for _, v in t) for t in tap_con(do_vat) if sum(w for w, _ in t) <= W)


def do_vat_ngau_nhien(r):
    return r.randint(5, 25), [(r.randint(1, 10), r.randint(1, 30)) for _ in range(r.randint(1, 8))]


def la_day_con(ngan, dai):
    it = iter(dai)
    return all(c in it for c in ngan)


def gan(a, b, eps=1e-6):
    return abs(a - b) <= eps * max(1, abs(a), abs(b))


def la_ma_tien_to(ma):
    return all(not b.startswith(a) for a, b in itertools.permutations(ma.values(), 2))


def bit_huffman(s):
    """Tổng bit tối ưu = tổng các lần ghép hai tần suất nhỏ nhất."""
    f = sorted(collections.Counter(s).values())
    tong = len(s) if len(f) == 1 else 0
    while len(f) > 1:
        g = f.pop(0) + f.pop(0)
        tong += g
        f = sorted(f + [g])
    return tong


def sudoku_dung(b, de):
    du = set(range(1, 10))
    khoi = [{b[r + i][c + j] for i in range(3) for j in range(3)} for r in (0, 3, 6) for c in (0, 3, 6)]
    return (all(set(h) == du for h in b) and all(set(c) == du for c in zip(*b)) and all(k == du for k in khoi)
            and all(de[i][j] in (0, b[i][j]) for i in range(9) for j in range(9)))


# ==================== Chương 1 ====================
@kt("euclid", "Khớp math.gcd của Python", 300)
def _(r):
    a, b = r.randint(0, 10 ** 6), r.randint(1, 10 ** 6)
    return c1.ucln(a, b)[0] == math.gcd(a, b)


@kt("mang_co_ban", "Max, min, số phần tử âm và dãy đảo khớp hàm có sẵn")
def _(r):
    a = day(r, it_nhat=1)
    return (c1.tim_max(a)[0], c1.tim_min(a), c1.dem_am(a), c1.dao_nguoc_tai_cho(list(a))) == \
        (max(a), min(a), len([x for x in a if x < 0]), a[::-1])


@kt("fizzbuzz", "Từng số từ 1 đến n đúng quy tắc", 20)
def _(r):
    n = r.randint(1, 200)
    return c1.fizz_buzz(n) == [("Fizz" * (i % 3 == 0) + "Buzz" * (i % 5 == 0)) or str(i) for i in range(1, n + 1)]


@kt("nguyen_to", "Khớp sàng Eratosthenes trên mọi số dưới 2 000", 1)
def _(r):
    sang = [False, False] + [True] * 1998
    for i in range(2, 45):
        for j in range(i * i, 2000, i):
            sang[j] = False
    return all(c1.la_nguyen_to(n)[0] == sang[n] for n in range(2000))


@kt("doan_con", "Cả ba cách khớp với max của mọi đoạn con")
def _(r):
    a = day(r, 14, it_nhat=1)
    dung = max(sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))
    return c1.doan_con_cach1(a)[0] == c1.doan_con_cach2(a)[0] == c1.kadane(a)[0] == dung


@kt("fibonacci", "Cả ba cách thoả F(n) = F(n−1) + F(n−2) và F(1) = F(2) = 1", 1)
def _(r):
    f = [0, 1]
    while len(f) <= 18:
        f.append(f[-1] + f[-2])
    return all(c1.fib_lap(n) == c1.fib_de_quy(n)[0] == c1.fib_ghi_nho(n)[0] == f[n] for n in range(1, 19))


@kt("tuan_tu_tb", "Tìm đúng vị trí đầu tiên và đếm đúng số phép so sánh")
def _(r):
    a, x = day(r), r.randint(-20, 20)
    return c1.tim_kiem_tuan_tu(a, x) == ((a.index(x), a.index(x) + 1) if x in a else (-1, len(a)))


@kt("tuan_tu_tb", "Trung bình thực nghiệm lệch không quá 5% so với (n + 1)/2", 3)
def _(r):
    return abs(c1.so_sanh_trung_binh_tuan_tu(200, 8000, r.randrange(10 ** 6)) - 100.5) < 5


@kt("dem_cap", "Cả ba cách khớp với đếm mọi cặp")
def _(r):
    a, x = day(r, lo=-5, hi=5), r.randint(-8, 8)
    dung = sum(p + q == x for p, q in itertools.combinations(a, 2))
    return c1.dem_cap_n2(a, x) == c1.dem_cap_nlogn(a, x) == c1.dem_cap_bam(a, x) == dung


@kt("lang_gieng", "Khoảng cách trả về là nhỏ nhất và nhãn thuộc mẫu gần nhất")
def _(r):
    dl = [(r.uniform(0, 9), r.uniform(0, 9), r.choice("ABC")) for _ in range(15)]
    m = (r.uniform(0, 9), r.uniform(0, 9))
    nhan, d, _ = c1.phan_loai_1nn(m, dl)
    kc, n = min((math.dist(m, x[:2]), x[2]) for x in dl)
    return gan(d, kc) and nhan == n


# ==================== Chương 2 ====================
def _dang_ky_sap_xep():
    ham = {"doi_cho": c2.sap_xep_doi_cho, "lua_chon": c2.sap_xep_lua_chon, "chen": c2.sap_xep_chen,
           "noi_bot": c2.sap_xep_noi_bot, "nhanh": c2.sap_xep_nhanh}
    for khoa, f in ham.items():
        for dich in {khoa, "bon_sap_xep"} if khoa != "nhanh" else {khoa}:
            ten = "" if dich == khoa else {"doi_cho": "Đổi chỗ: ", "lua_chon": "Lựa chọn: ", "chen": "Chèn: ", "noi_bot": "Nổi bọt: "}[khoa]
            kt(dich, ten + "dãy ngẫu nhiên khớp sorted()" if ten else "Dãy ngẫu nhiên khớp sorted()")(
                lambda r, f=f: (lambda a: f(a)["ket_qua"] == sorted(a))(day(r, 30)))
        if khoa != "nhanh":
            kt(khoa, "Sắp giảm dần khớp sorted(reverse=True)")(
                lambda r, f=f: (lambda a: f(a, giam_dan=True)["ket_qua"] == sorted(a, reverse=True))(day(r, 30)))


_dang_ky_sap_xep()


@kt("nhanh", "Dãy đã sắp, dãy ngược và dãy toàn phần tử bằng nhau", 1)
def _(r):
    return all(c2.sap_xep_nhanh(a)["ket_qua"] == sorted(a) for a in (list(range(200)), list(range(200, 0, -1)), [7] * 200, [], [1]))


@kt("co_so", "Dãy có cả số âm khớp sorted()")
def _(r):
    a = day(r, 30, -9999, 9999)
    return c2.sap_xep_co_so_co_am(a) == sorted(a)


@kt("tim_kiem", "Cả ba cách tìm đúng vị trí, kể cả khi không có")
def _(r):
    a, x = sorted(set(day(r, 30, 0, 60))), r.randint(-3, 63)
    dung = a.index(x) if x in a else -1
    return c2.tim_tuyen_tinh(a, x)[0] == c2.tim_nhi_phan(a, x)[0] == c2.tim_noi_suy(a, x)[0] == dung


@kt("bai_tap_ch2", "Vị trí đầu, cuối, số lần và số phần tử nhỏ hơn x")
def _(r):
    a, x = sorted(day(r, 20, 0, 8)), r.randint(0, 8)
    vt = [i for i, v in enumerate(a) if v == x]
    return c2.vi_tri_dau_cuoi(a, x) == ((vt[0], vt[-1], len(vt)) if vt else (-1, -1, 0)) and c2.dem_nho_hon(a, x) == sum(v < x for v in a)


@kt("bai_tap_ch2", "Phần tử lớn thứ K, cặp có tổng S và căn bậc hai nguyên")
def _(r):
    a, N = day(r, 20, 0, 30, 1), r.randint(0, 10 ** 9)
    K, S = r.randint(1, len(a)), r.randint(0, 60)
    cap = c2.hai_phan_tu_tong_s(a, S)
    co = any(p + q == S for p, q in itertools.combinations(a, 2))
    return (c2.lon_thu_k_lua_chon(a, K) == c2.lon_thu_k_quickselect(a, K) == sorted(a)[-K]
            and (cap is not None and sum(cap) == S if co else cap is None) and c2.can_bac_hai_nguyen(N) == math.isqrt(N))


@kt("bai_tap_ch2", "Phần tử xuất hiện nhiều nhất và kiểm tra dãy đã sắp")
def _(r):
    a = day(r, 12, 0, 4, 1)
    dem = collections.Counter(a)
    return c2.phan_tu_nhieu_nhat_sap_xep(a) == min(dem.items(), key=lambda t: (-t[1], t[0])) and c2.da_sap_xep(a) == (a == sorted(a))


@kt("tron_day", "Khớp heapq.merge của Python")
def _(r):
    a, b = sorted(day(r)), sorted(day(r))
    return c2.tron_hai_day(a, b) == list(heapq.merge(a, b))


@kt("sinh_vien", "Điểm giảm dần, cùng điểm thì tên tăng dần")
def _(r):
    ds = [(str(i), r.choice(["An", "Binh", "Chi", "Dung"]), r.randint(5, 8)) for i in range(r.randint(0, 15))]
    return c2.sap_xep_sinh_vien(ds) == sorted(ds, key=lambda s: (-s[2], s[1]))


@kt("knn", "Nhãn dự đoán chiếm đa số trong k mẫu gần nhất (tính lại độc lập)")
def _(r):
    dl = [(r.uniform(0, 20), r.uniform(0, 3000), r.choice(["đạt", "chưa đạt"])) for _ in range(12)]
    m, k = (r.uniform(0, 20), r.uniform(0, 3000)), r.choice([1, 3, 5])
    lo, hi = [min(c) for c in list(zip(*dl))[:2]], [max(c) for c in list(zip(*dl))[:2]]
    ch = lambda x: [(x[j] - lo[j]) / (hi[j] - lo[j]) for j in (0, 1)]
    gan_nhat = sorted(dl, key=lambda x: math.dist(ch(x), ch(m)))[:k]
    return c2.k_lang_gieng(dl, m, k)[0] == collections.Counter(x[2] for x in gan_nhat).most_common(1)[0][0]


@kt("top_k", "Khớp heapq.nlargest của Python")
def _(r):
    a = day(r, 40, 0, 99, 1)
    K = r.randint(1, len(a))
    return c2.top_k_lua_chon(a, K)[0] == list(c2.top_k_sap_xep(a, K)) == heapq.nlargest(K, a)


# ==================== Chương 3 ====================
@kt("chinh_hop", "Khớp itertools.permutations với mọi 0 ≤ k ≤ n ≤ 6", 1)
def _(r):
    return all(liet_ke_chinh_hop(n, k) == [list(p) for p in itertools.permutations(range(1, n + 1), k)] for n in range(7) for k in range(n + 1))


@kt("chinh_hop", "Bản đệ quy và bản sinh kế tiếp cho cùng danh sách", 1)
def _(r):
    return all(liet_ke_chinh_hop(n, k) == [list(x) for x in sinh_ke_tiep_chinh_hop_generator(n, k)] for n in range(7) for k in range(n + 1))


@kt("chinh_hop", "Số lượng bằng n!/(n − k)! và không có kết quả trùng", 1)
def _(r):
    return all(len(kq) == len(set(map(tuple, kq))) == math.perm(7, k) for k in range(8) for kq in [liet_ke_chinh_hop(7, k)])


@kt("nhi_phan", "Khớp itertools.product với mọi n ≤ 10", 1)
def _(r):
    return all(c3.sinh_xau_nhi_phan(n) == c3.liet_ke_nhi_phan_de_quy(n) == [list(t) for t in itertools.product((0, 1), repeat=n)] for n in range(11))


@kt("to_hop", "Khớp itertools.combinations với mọi k ≤ n ≤ 9", 1)
def _(r):
    return all(c3.sinh_to_hop(n, k) == [list(t) for t in itertools.combinations(range(1, n + 1), k)] for n in range(10) for k in range(n + 1))


@kt("hoan_vi", "Khớp itertools.permutations với mọi n ≤ 7", 1)
def _(r):
    return all(c3.sinh_hoan_vi(n) == [list(t) for t in itertools.permutations(range(1, n + 1))] for n in range(1, 8))


@kt("chinh_hop_lap", "Khớp itertools.product với mọi n, k ≤ 5", 1)
def _(r):
    return all(c3.sinh_chinh_hop_lap(n, k) == [list(t) for t in itertools.product(range(1, n + 1), repeat=k)] for n in range(1, 6) for k in range(6))


@kt("ha_noi", "Mô phỏng lại: mọi nước đi hợp lệ, đủ 2ⁿ − 1 nước, đĩa về cọc C", 1)
def _(r):
    for n in range(11):
        coc = {"A": list(range(n, 0, -1)), "B": [], "C": []}
        nuoc = c3.thap_ha_noi(n)
        for d, tu, den in nuoc:
            if coc[tu].pop() != d or (coc[den] and coc[den][-1] < d):
                return False
            coc[den].append(d)
        if len(nuoc) != 2 ** n - 1 or coc["C"] != list(range(n, 0, -1)):
            return False
    return True


@kt("luy_thua", "Khớp toán tử ** của Python")
def _(r):
    a, n = r.randint(-9, 9), r.randint(0, 200)
    return c3.luy_thua_nhanh(a, n)[0] == a ** n


@kt("hau", "Không hai quân nào ăn nhau và số lời giải khớp vét cạn hoán vị (n = 4…7)", 1)
def _(r):
    dung = lambda x: all(abs(x[i] - x[j]) != j - i for i, j in itertools.combinations(range(len(x)), 2))
    return all(sorted(map(tuple, c3.n_quan_hau(n)["loi_giai"])) == [p for p in itertools.permutations(range(1, n + 1)) if dung(p)] for n in range(4, 8))


@kt("ma_di_tuan", "Đi qua mọi ô đúng một lần, mỗi bước đúng luật quân mã", 6)
def _(r):
    n = r.choice([5, 6, 7, 8])
    b = c3.ma_di_tuan(n, warnsdorff=True)["ban_co"]
    vt = {b[i][j]: (i, j) for i in range(n) for j in range(n)}
    return sorted(vt) == list(range(1, n * n + 1)) and all(
        sorted(abs(p - q) for p, q in zip(vt[i], vt[i + 1])) == [1, 2] for i in range(1, n * n))


@kt("tap_con", "Khớp với lọc mọi tập con", 30)
def _(r):
    n, s = r.randint(1, 10), r.randint(0, 40)
    return sorted(map(tuple, c3.tap_con_tong_s(n, s)[0])) == sorted(t for t in tap_con(range(1, n + 1)) if sum(t) == s)


@kt("phan_tich", "Tổng đúng, không tăng, không trùng, đủ số lượng theo quy hoạch động", 1)
def _(r):
    f = [1] + [0] * 20
    for v in range(1, 21):
        for s in range(v, 21):
            f[s] += f[s - v]
    for n in range(1, 21):
        kq = c3.phan_tich_so(n)
        if len(set(map(tuple, kq))) != len(kq) or len(kq) != f[n] or any(sum(p) != n or sorted(p, reverse=True) != p for p in kq):
            return False
    return True


@kt("ngoac", "Khớp với lọc mọi xâu ngoặc độ dài 2m (m ≤ 6)", 1)
def _(r):
    def dung(s):
        cao = list(itertools.accumulate(1 if c == "(" else -1 for c in s))
        return not cao or (min(cao) >= 0 and cao[-1] == 0)
    return all(sorted(c3.day_ngoac_dung(m)) == sorted("".join(s) for s in itertools.product("()", repeat=2 * m) if dung(s)) for m in range(1, 7))


@kt("tsp", "Nhánh cận và Held–Karp khớp với thử mọi hành trình", 25)
def _(r):
    n = r.randint(3, 6)
    C = [[0 if i == j else r.randint(1, 30) for j in range(n)] for i in range(n)]
    dung = min(sum(C[a][b] for a, b in zip((0,) + p, p + (0,))) for p in itertools.permutations(range(1, n)))
    kq = c3.nguoi_du_lich(C)
    ht = kq["hanh_trinh"]
    return kq["chi_phi"] == c3.tsp_quy_hoach_dong(C)[0] == dung == sum(C[a][b] for a, b in zip(ht, ht[1:]))


@kt("cai_tui", "Nhánh cận và quy hoạch động khớp với thử mọi tập đồ vật", 60)
def _(r):
    W, dv = do_vat_ngau_nhien(r)
    kq = c3.cai_tui_nhanh_can(W, dv)
    return (kq["gia_tri"] == c3.cai_tui_quy_hoach_dong(W, dv) == cai_tui_vet_can(W, dv) == sum(v for _, v in kq["chon"])
            and sum(w for w, _ in kq["chon"]) <= W)


@kt("sudoku", "Lời giải đúng luật và giữ nguyên các số đã cho", 3)
def _(r):
    de, _ = c3.tao_de_sudoku(45, seed=r.randrange(10 ** 6))
    return sudoku_dung(c3.giai_sudoku(de, dung_mrv=True)["loi_giai"], de)


@kt("sudoku", "Hai cách chọn ô cho cùng lời giải trên đề của giáo trình", 1)
def _(r):
    de = c3.DE_SUDOKU_MAU
    a, b = (c3.giai_sudoku(de, dung_mrv=m)["loi_giai"] for m in (False, True))
    return a == b and sudoku_dung(a, de)


@kt("sudoku_csp", "Mọi tổ hợp LCV và forward checking đều cho lời giải đúng luật", 3)
def _(r):
    de, _ = c3.tao_de_sudoku(45, seed=r.randrange(10 ** 6))
    return all(sudoku_dung(c3.giai_sudoku_nang_cao(de, lcv=a, forward_checking=b)["loi_giai"], de) for a in (False, True) for b in (False, True))


@kt("tao_sudoku", "Lời giải đi kèm đúng luật và đề chỉ có một lời giải", 3)
def _(r):
    de, lg = c3.tao_de_sudoku(45, seed=r.randrange(10 ** 6))
    return sudoku_dung(lg, de) and c3.giai_sudoku_nang_cao(de, forward_checking=True, dem_toi_da=2)["so_loi_giai"] == 1


@kt("hau_csp", "Số lời giải khớp dãy đã biết 2, 10, 4, 40 (n = 4…7)", 1)
def _(r):
    return [len(c3.n_quan_hau_csp(n, tim_tat_ca=True)["loi_giai"]) for n in range(4, 8)] == [2, 10, 4, 40]


@kt("to_mau", "Tô được khi và chỉ khi vét cạn tìm được cách tô; hai đỉnh kề khác màu", 50)
def _(r):
    n, k = r.randint(2, 6), r.randint(2, 3)
    e = do_thi(r, n, 0.6)
    mau = c3.to_mau_do_thi(n, e, k)["mau"]
    co = any(all(t[u] != t[v] for u, v in e) for t in itertools.product(range(k), repeat=n))
    return (mau is not None) == co and (mau is None or all(mau[u] != mau[v] for u, v in e))


@kt("lich_thi", "Không sinh viên nào trùng ca và số ca là ít nhất (vét cạn)", 40)
def _(r):
    mon = ["Toán", "Lý", "Hoá", "Văn", "Sử"]
    dk = {f"SV{i}": r.sample(mon, r.randint(1, 3)) for i in range(4)}
    kq = c3.xep_lich_thi(dk)
    ds = sorted({m for v in dk.values() for m in v})
    dung = lambda lich: all(len({lich[m] for m in v}) == len(v) for v in dk.values())
    it = next(k for k in range(1, 6) if any(dung(dict(zip(ds, t))) for t in itertools.product(range(k), repeat=len(ds))))
    return dung(kq["lich"]) and kq["so_ca"] == it


@kt("pascal", "Mọi số khớp math.comb (30 hàng)", 1)
def _(r):
    return c3.tam_giac_pascal(30) == [[math.comb(n, k) for k in range(n + 1)] for n in range(30)]


@kt("catalan", "Khớp công thức C(2n, n)/(n + 1) với n ≤ 60", 1)
def _(r):
    return c3.so_catalan(60) == [math.comb(2 * n, n) // (n + 1) for n in range(61)]


# ==================== Chương 4 ====================
@kt("sap_xep_tron", "Kết quả khớp sorted(), số nghịch thế khớp đếm mọi cặp")
def _(r):
    a = day(r, 30)
    return c4.sap_xep_tron(a)["ket_qua"] == sorted(a) and c4.dem_nghich_the(a) == sum(x > y for x, y in itertools.combinations(a, 2))


@kt("min_max", "Khớp min() và max()")
def _(r):
    a = day(r, 40, it_nhat=1)
    return c4.min_max_chia_de_tri(a)[:2] == (min(a), max(a))


@kt("luy_thua_mod", "Khớp pow(a, n, M) của Python", 200)
def _(r):
    a, n, M = r.randint(0, 10 ** 9), r.randint(0, 10 ** 12), r.randint(1, 10 ** 9)
    return c4.luy_thua_mod(a, n, M)[0] == pow(a, n, M)


@kt("fib_ma_tran", "Khớp với cộng dồn tuần tự tới n = 300", 1)
def _(r):
    a, b = 0, 1
    for n in range(301):
        if c4.fib_ma_tran(n) != a:
            return False
        a, b = b, a + b
    return True


@kt("doi_tien", "Quy hoạch động dùng ít tờ nhất (so với tìm theo chiều rộng) và trả đúng số tiền", 60)
def _(r):
    mg, S = sorted({1} | {r.randint(2, 15) for _ in range(3)}), r.randint(1, 60)
    muc, tham, buoc = {0}, {0}, 0
    while S not in muc:
        muc = {x + m for x in muc for m in mg if x + m <= S} - tham
        tham |= muc
        buoc += 1
    q = c4.doi_tien_qhd(mg, S)
    return sum(q.values()) == buoc and sum(m * c for m, c in q.items()) == S


@kt("doi_tien", "Tham lam trả đúng số tiền nhưng không bao giờ tốt hơn quy hoạch động")
def _(r):
    mg, S = sorted({1} | {r.randint(2, 30) for _ in range(3)}), r.randint(1, 100)
    t, du = c4.doi_tien_tham_lam(mg, S)
    return du == 0 and sum(m * c for m, c in t.items()) == S and sum(t.values()) >= sum(c4.doi_tien_qhd(mg, S).values())


@kt("hoat_dong", "Không chồng nhau và nhiều nhất có thể (so với mọi tập con)", 60)
def _(r):
    hd = [(s, s + r.randint(1, 6)) for s in (r.randint(0, 15) for _ in range(r.randint(1, 8)))]
    roi = lambda t: all(a[1] <= b[0] for a, b in zip(t, t[1:]))
    chon = sorted(c4.chon_hoat_dong(hd))
    return roi(chon) and len(chon) == max(len(t) for t in tap_con(sorted(hd)) if roi(t))


@kt("huffman", "Mã tiền tố, giải mã ra đúng văn bản gốc, tổng bit tối ưu")
def _(r):
    s = xau(r, 40, "abcdef", 1)
    ma, bit, _ = c4.huffman(s)
    nguoc, ra, x = {v: k for k, v in ma.items()}, "", ""
    for c in "".join(ma[c] for c in s):
        x += c
        if x in nguoc:
            ra, x = ra + nguoc[x], ""
    return la_ma_tien_to(ma) and ra == s and bit == bit_huffman(s)


@kt("lis", "Độ dài khớp vét cạn mọi dãy con; dãy trả về tăng ngặt", 60)
def _(r):
    a = day(r, 10, 0, 15)
    dung = max(len(t) for t in tap_con(a) if all(x < y for x, y in zip(t, t[1:])))
    d, ds, _ = c4.lis_n2(a)
    return d == c4.lis_nlogn(a) == dung == len(ds) and la_day_con(ds, a) and all(x < y for x, y in zip(ds, ds[1:]))


@kt("cai_tui_qhd", "Cả hai bản khớp vét cạn; đồ vật được chọn vừa túi", 60)
def _(r):
    W, dv = do_vat_ngau_nhien(r)
    v, chon, _ = c4.cai_tui_bang(W, dv)
    return (v == c4.cai_tui_mot_chieu(W, dv) == cai_tui_vet_can(W, dv) == sum(dv[i - 1][1] for i in chon)
            and sum(dv[i - 1][0] for i in chon) <= W)


@kt("chia_hai", "Chênh lệch nhỏ nhất khớp vét cạn và hai phần ghép lại đủ mảng", 60)
def _(r):
    a = day(r, 9, 0, 20, 1)
    d, p, q = c4.chia_hai_phan(a)
    return sorted(p + q) == sorted(a) and abs(sum(p) - sum(q)) == d == min(abs(sum(a) - 2 * sum(t)) for t in tap_con(a))


@kt("lcs", "Xâu trả về là xâu con chung và dài nhất (vét cạn)", 60)
def _(r):
    x, y = xau(r, 9), xau(r, 9)
    d, s, _ = c4.lcs(x, y)
    return la_day_con(s, x) and la_day_con(s, y) and len(s) == d == max(len(t) for t in tap_con(x) if la_day_con(t, y))


@kt("luoi", "Tổng nhỏ nhất khớp với thử mọi đường đi", 60)
def _(r):
    m, n = r.randint(1, 5), r.randint(1, 5)
    C = [[r.randint(0, 9) for _ in range(n)] for _ in range(m)]

    def di(i, j):
        if (i, j) == (m - 1, n - 1):
            return C[i][j]
        return C[i][j] + min(di(a, b) for a, b in ((i + 1, j), (i, j + 1)) if a < m and b < n)
    v, duong, _ = c4.duong_di_luoi(C)
    return v == di(0, 0) == sum(C[i][j] for i, j in duong)


@kt("nhan_ma_tran", "Số phép nhân khớp với thử mọi cách đặt ngoặc", 40)
def _(r):
    p = [r.randint(1, 30) for _ in range(r.randint(2, 7))]

    def thu(i, j):
        return 0 if i == j else min(thu(i, k) + thu(k + 1, j) + p[i] * p[k + 1] * p[j + 1] for k in range(i, j))
    return c4.nhan_day_ma_tran(p)[0] == thu(0, len(p) - 2)


@kt("edit", "Khớp định nghĩa đệ quy; số phép biến đổi bằng khoảng cách")
def _(r):
    x, y = xau(r, 8), xau(r, 8)

    @functools.lru_cache(None)
    def d(i, j):
        if not i or not j:
            return i + j
        return min(d(i - 1, j) + 1, d(i, j - 1) + 1, d(i - 1, j - 1) + (x[i - 1] != y[j - 1]))
    kc, phep, _ = c4.khoang_cach_chinh_sua(x, y)
    return kc == d(len(x), len(y)) == c4.khoang_cach_chinh_sua(y, x)[0]


def _mo_hinh(r):
    tu = "abcd"
    mh = {}
    for t in tu:
        p = [r.random() + 0.01 for _ in tu]
        mh[t] = {v: x / sum(p) for v, x in zip(tu, p)}
    return mh


@kt("giai_ma", "Chùm k = 1 trùng tham lam; chùm giữ mọi câu đạt điểm tối ưu của vét cạn", 40)
def _(r):
    mh = _mo_hinh(r)
    tot = max(math.prod(mh[a][b] for a, b in zip(("a",) + t, t)) for t in itertools.product("abcd", repeat=3))
    return (c4.giai_ma_chum(mh, "a", 3, 1)[0] == c4.giai_ma_tham_lam(mh, "a", 3)[0]
            and gan(c4.giai_ma_chum(mh, "a", 3, 64)[1], tot, 1e-9) and c4.giai_ma_tham_lam(mh, "a", 3)[1] <= tot + 1e-12)


@kt("viterbi", "Xác suất khớp với thử mọi dãy nhãn; bản log cho cùng dãy", 60)
def _(r):
    cau = [r.choice(["tôi", "ăn", "cơm"]) for _ in range(r.randint(1, 6))]
    pi, A, B = c4.VITERBI_PI, c4.VITERBI_A, c4.VITERBI_B

    def xs(t):
        return pi[t[0]] * B[t[0]][cau[0]] * math.prod(A[t[i - 1]][t[i]] * B[t[i]][cau[i]] for i in range(1, len(t)))
    ds, p, _, _ = c4.viterbi(cau)
    return gan(p, max(map(xs, itertools.product(pi, repeat=len(cau)))), 1e-9) and gan(xs(ds), p, 1e-9) and gan(xs(c4.viterbi(cau, log=True)[0]), p, 1e-9)


@kt("hmm", "Mọi phân phối xác suất ước lượng được có tổng bằng 1", 30)
def _(r):
    kho = [[(r.choice("xyz"), r.choice("NV")) for _ in range(r.randint(2, 6))] for _ in range(10)]
    pi, A, B = c4.huan_luyen_hmm(kho)
    return all(gan(sum(p.values()), 1) for p in [pi, *A.values(), *B.values()])


@kt("hmm", "Tỉ lệ nhãn đầu câu khớp với đếm trực tiếp trên kho dữ liệu", 30)
def _(r):
    kho = [[(r.choice("xyz"), r.choice("NV")) for _ in range(3)] for _ in range(30)]
    pi, _, _ = c4.huan_luyen_hmm(kho)
    return all(abs(p - sum(c[0][1] == t for c in kho) / 30) < 0.01 for t, p in pi.items())


# ==================== Chương 5 ====================
@kt("dslk", "300 thao tác ngẫu nhiên cho kết quả giống list của Python", 10)
def _(r):
    ds, mau = c5.DanhSachLienKet(), []
    for _ in range(300):
        t, x = r.randrange(4), r.randint(0, 9)
        if t == 0:
            ds.them_dau(x); mau.insert(0, x)
        elif t == 1:
            ds.them_cuoi(x); mau.append(x)
        elif t == 2:
            if ds.xoa(x) != (x in mau):
                return False
            if x in mau:
                mau.remove(x)
        else:
            ds.dao_nguoc(); mau.reverse()
        if ds.danh_sach() != mau or ds.so_nut != len(mau):
            return False
    return True


@kt("josephus", "Khớp mô phỏng bằng list và công thức truy hồi")
def _(r):
    n, k = r.randint(1, 40), r.randint(1, 12)
    con, i, loai, f = list(range(1, n + 1)), 0, [], 0
    while len(con) > 1:
        i = (i + k - 1) % len(con)
        loai.append(con.pop(i))
    for m in range(2, n + 1):
        f = (f + k) % m
    return c5.josephus(n, k) == (loai, con[0]) and con[0] == f + 1


@kt("ngoac_ngan_xep", "Khớp với cách xoá dần các cặp ngoặc kề nhau", 400)
def _(r):
    s = t = xau(r, 8, "()[]{}")
    for _ in range(5):
        for c in ("()", "[]", "{}"):
            t = t.replace(c, "")
    return c5.kiem_tra_ngoac(s) == (not t)


@kt("bieu_thuc", "Giá trị khớp với Python trên biểu thức ngẫu nhiên có ngoặc", 200)
def _(r):
    def sinh(sau):
        if sau == 0 or r.random() < 0.25:
            v = r.randint(0, 9)
            return str(v), v
        (a, x), (b, y), op = sinh(sau - 1), sinh(sau - 1), r.choice("+-*")
        return f"( {a} {op} {b} )", {"+": x + y, "-": x - y, "*": x * y}[op]
    s, v = sinh(4)
    return c5.tinh_hau_to(c5.trung_to_sang_hau_to(s)) == v


@kt("bieu_thuc", "Độ ưu tiên và chiều kết hợp đúng khi không có ngoặc", 200)
def _(r):
    s = str(r.randint(1, 9)) + "".join(f" {r.choice('+-*')} {r.randint(1, 9)}" for _ in range(6))
    return c5.tinh_hau_to(c5.trung_to_sang_hau_to(s)) == eval(s, {"__builtins__": {}})     # s chỉ gồm chữ số và + - * do hàm này sinh


@kt("hoan_tac", "Hoàn tác và làm lại khớp với danh sách mọi phiên bản")
def _(r):
    lenh, ban, vt, mau = [], [""], 0, []
    for _ in range(25):
        t = r.randrange(4)
        if t < 2:
            moi = ban[vt] + (c := xau(r, 4, it_nhat=1)) if t == 0 else ban[vt][:max(0, len(ban[vt]) - 2)]
            lenh.append(f"go {c}" if t == 0 else "xoa 2")
            ban, vt = ban[:vt + 1] + [moi], vt + 1
        else:
            lenh.append("undo" if t == 2 else "redo")
            vt = max(0, vt - 1) if t == 2 else min(len(ban) - 1, vt + 1)
        mau.append(ban[vt])
    return [v for _, v in c5.soan_thao_hoan_tac(lenh)] == mau


@kt("cau_truc_khac", "MinStack luôn trả đúng giá trị nhỏ nhất", 30)
def _(r):
    s, mau = c5.MinStack(), []
    for _ in range(80):
        if mau and r.random() < 0.4:
            s.pop(); mau.pop()
        else:
            x = r.randint(-50, 50)
            s.push(x); mau.append(x)
        if mau and s.min() != min(mau):
            return False
    return True


@kt("cau_truc_khac", "Hàng đợi hai ngăn xếp giống collections.deque; kiểm tra đối xứng đúng", 30)
def _(r):
    q, mau = c5.HangDoiHaiNganXep(), collections.deque()
    for _ in range(80):
        if r.random() < 0.6:
            x = r.randint(0, 99)
            q.them(x); mau.append(x)
        elif q.lay() != (mau.popleft() if mau else None):
            return False
    s = xau(r, 5, "ab")
    return c5.doi_xung_ngan_xep(s) == (s == s[::-1])


@kt("hang_doi_vong", "Giống collections.deque có giới hạn sức chứa", 30)
def _(r):
    n = r.randint(1, 6)
    q, mau = c5.HangDoiVong(n), collections.deque()
    for _ in range(100):
        if r.random() < 0.6:
            x = r.randint(0, 99)
            q.them(x)
            if len(mau) < n:
                mau.append(x)
        elif q.lay() != (mau.popleft() if mau else None):
            return False
        if q.noi_dung() != list(mau):
            return False
    return True


@kt("cua_so", "Max từng cửa sổ và phần tử lớn hơn kế tiếp khớp cách tính trực tiếp")
def _(r):
    a = day(r, 20, it_nhat=1)
    k = r.randint(1, len(a))
    return (c5.max_cua_so_truot(a, k) == [max(a[i:i + k]) for i in range(len(a) - k + 1)]
            and c5.phan_tu_lon_hon_ke_tiep(a) == [next((y for y in a[i + 1:] if y > x), -1) for i, x in enumerate(a)])


@kt("mo_phong", "Thêm máy phục vụ thì thời gian chờ trung bình không tăng", 5)
def _(r):
    s = r.randrange(10 ** 6)
    cho = [c5.mo_phong_hang_doi(m, 1000, seed=s) for m in range(1, 6)]
    return all(a >= b >= 0 for a, b in zip(cho, cho[1:]))


@kt("mo_phong", "Một máy: khớp công thức Lindley W = max(0, W + phục vụ − khoảng cách đến)", 10)
def _(r):
    s = r.randrange(10 ** 6)
    g, t, xong, tong = random.Random(s), 0.0, 0.0, 0.0
    for _ in range(500):
        t += g.expovariate(1.0)
        tong += max(0.0, xong - t)
        xong = max(t, xong) + g.expovariate(1 / 2.5)
    return gan(c5.mo_phong_hang_doi(1, 500, seed=s), tong / 500)


@kt("phat_lai", "Luôn giữ đúng n kinh nghiệm mới nhất như deque(maxlen=n)")
def _(r):
    n = r.randint(1, 8)
    b, mau = c5.BoNhoPhatLai(n, seed=0), collections.deque(maxlen=n)
    for _ in range(r.randint(1, 40)):
        x = r.randint(0, 999)
        b.them(x); mau.append(x)
    return b.theo_thoi_gian() == list(mau) and set(b.lay_mau(len(mau))) <= set(mau)


# ==================== Chương 6 ====================
@kt("bieu_dien", "Chuyển đổi qua lại không mất cạnh; tổng bậc bằng 2m")
def _(r):
    n = r.randint(1, 10)
    e = do_thi(r, n)
    ke, A = c6.danh_sach_ke(n, e), c6.ma_tran_ke(n, e)
    return (c6.ma_tran_sang_danh_sach(A) == ke and c6.danh_sach_sang_ma_tran(ke) == A
            and sum(map(len, ke)) == 2 * len(e) and {(u, v) for u in range(n) for v in ke[u] if u < v} == set(e))


@kt("duyet", "DFS và BFS thăm đúng các đỉnh tới được; BFS cho số cạnh ít nhất")
def _(r):
    n = r.randint(1, 7)
    e = do_thi(r, n)
    ke = c6.danh_sach_ke(n, e)
    d = kc_vet_can(n, [(u, v, 1) for a, b in e for u, v in ((a, b), (b, a))], 0)
    toi = [u for u in range(n) if d[u] < math.inf]
    tt, db, _, _ = c6.bfs(ke, 0)
    return sorted(tt) == sorted(c6.dfs_ngan_xep(ke, 0)[0]) == toi and all(db[u] == d[u] for u in toi) and c6.dfs_ngan_xep(ke, 0)[0] == c6.dfs(ke, 0)


@kt("tinh_chat", "Liên thông, chu trình, hai phía khớp với kiểm tra trực tiếp")
def _(r):
    n = r.randint(1, 7)
    e = do_thi(r, n, 0.3)
    ke = c6.danh_sach_ke(n, e)
    R = toi_duoc(n, e + [(v, u) for u, v in e])
    tp = sorted({tuple(v for v in range(n) if R[u][v]) for u in range(n)})
    hai = any(all(m[u] != m[v] for u, v in e) for m in itertools.product((0, 1), repeat=n))
    return (sorted(map(tuple, c6.thanh_phan_lien_thong(ke))) == tp and bool(c6.co_chu_trinh_vo_huong(n, e)) == (len(e) > n - len(tp))
            and c6.hai_phia(ke)[0] == hai)


@kt("dijkstra", "Khoảng cách khớp với thử mọi đường đi đơn", 60)
def _(r):
    n = r.randint(2, 6)
    e = do_thi_ts(r, n)
    return c6.dijkstra(c6.danh_sach_ke(n, e), 0)[0] == kc_vet_can(n, e + [(v, u, w) for u, v, w in e], 0)


@kt("bellman", "Có cung âm nhưng không có chu trình âm: khớp với thử mọi đường đi đơn", 60)
def _(r):
    n = r.randint(2, 6)
    h = [r.randint(0, 10) for _ in range(n)]            # w + h[u] − h[v] không tạo chu trình âm
    e = [(u, v, r.randint(0, 9) + h[u] - h[v]) for u, v in cung(r, n, 0.5)]
    d, _, am = c6.bellman_ford(n, e, 0)
    return not am and d == kc_vet_can(n, e, 0) == list(c6.floyd_warshall(n, e)[0])


@kt("bellman", "Phát hiện được chu trình âm", 30)
def _(r):
    n = r.randint(3, 6)
    e = [(i, (i + 1) % n, r.randint(1, 5)) for i in range(n)]
    e[-1] = (n - 1, 0, -sum(w for _, _, w in e[:-1]) - 1)
    return bool(c6.bellman_ford(n, e, 0)[2])


@kt("cay_khung", "Prim và Kruskal khớp với thử mọi cây khung", 40)
def _(r):
    n = r.randint(2, 6)
    e = do_thi_ts(r, n, 0.4)
    dung = min(sum(w for *_, w in t) for t in itertools.combinations(e, n - 1)
               if all(toi_duoc(n, [(u, v) for u, v, _ in t] + [(v, u) for u, v, _ in t])[0]))
    p, k = c6.prim(c6.danh_sach_ke(n, e), 0), c6.kruskal(n, e)
    return p[0] == k[0] == dung and len(p[1]) == len(k[1]) == n - 1


@kt("topo", "Mọi cung đi từ đỉnh đứng trước tới đỉnh đứng sau")
def _(r):
    n = r.randint(1, 9)
    ten = r.sample(range(n), n)
    e = [(ten[u], ten[v]) for u, v in do_thi(r, n)]
    return all(sorted(t) == list(range(n)) and all(t.index(u) < t.index(v) for u, v in e)
               for t in (c6.sap_xep_topo_dfs(n, e), c6.sap_xep_topo_kahn(n, e)))


@kt("topo", "Kosaraju và Tarjan khớp với quan hệ tới được lẫn nhau")
def _(r):
    n = r.randint(1, 7)
    e = cung(r, n)
    R = toi_duoc(n, e)
    dung = sorted({tuple(v for v in range(n) if R[u][v] and R[v][u]) for u in range(n)})
    return all(sorted(map(tuple, f(n, e))) == dung for f in (c6.tplt_manh_kosaraju, c6.tplt_manh_tarjan))


@kt("luong", "Luồng cực đại bằng lát cắt nhỏ nhất (thử mọi lát cắt)", 60)
def _(r):
    n = r.randint(2, 6)
    e = [(u, v, r.randint(1, 10)) for u, v in cung(r, n, 0.5)]
    cat = min(sum(w for u, v, w in e if u in S and v not in S) for t in tap_con(range(1, n - 1)) for S in [{0, *t}])
    return c6.luong_cuc_dai(n, e, 0, n - 1)[0] == cat


@kt("euler", "Đi qua mỗi cạnh đúng một lần và quay về điểm đầu")
def _(r):
    n, e = r.randint(3, 8), set()
    for _ in range(3):                                  # hợp (XOR) các chu trình qua đỉnh 0 giữ mọi bậc chẵn
        c = [0] + r.sample(range(1, n), r.randint(2, n - 1))
        e ^= {tuple(sorted(p)) for p in zip(c, c[1:] + c[:1])}
    dinh = {x for p in e for x in p}
    R = toi_duoc(n, list(e) + [(v, u) for u, v in e])
    if not e or not all(R[min(dinh)][v] for v in dinh):
        return True
    ct = c6.chu_trinh_euler(n, sorted(e))
    return ct[0] == ct[-1] and sorted(tuple(sorted(p)) for p in zip(ct, ct[1:])) == sorted(e)


def _bfs_luoi(bd, S, G):
    d, q = {S: 0}, collections.deque([S])
    while q:
        i, j = q.popleft()
        for v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= v[0] < len(bd) and 0 <= v[1] < len(bd[0]) and bd[v[0]][v[1]] != "#" and v not in d:
                d[v] = d[(i, j)] + 1
                q.append(v)
    return d.get(G)


def _dang_ky_a_sao(khoa, co, lan):
    @kt(khoa, f"A sao và Dijkstra khớp độ dài của BFS trên bản đồ {co} × {co}", lan)
    def _(r):
        bd, S, G = c6.sinh_ban_do_ngau_nhien(co, co, r.uniform(0.1, 0.35), r.randrange(10 ** 6))
        d = _bfs_luoi(bd, S, G)
        a, b = (c6.tim_duong_luoi(bd, S, G, m) for m in ("a_sao", "dijkstra"))
        return d is None or (a["do_dai"] == b["do_dai"] == d and len(a["da_xet"]) <= len(b["da_xet"]))


_dang_ky_a_sao("a_sao", 12, 40)
_dang_ky_a_sao("a_sao_ngau_nhien", 30, 8)


@kt("a_sao", "Đường đi liền mạch, không xuyên tường", 40)
def _(r):
    bd, S, G = c6.sinh_ban_do_ngau_nhien(10, 10, 0.2, r.randrange(10 ** 6))
    if _bfs_luoi(bd, S, G) is None:
        return True
    d = c6.tim_duong_luoi(bd, S, G)["duong"]
    return (d[0], d[-1]) == (S, G) and all(bd[i][j] != "#" for i, j in d) and all(abs(a - c) + abs(b - e) == 1 for (a, b), (c, e) in zip(d, d[1:]))


# ==================== Chương 7 ====================
@kt("bst", "Chèn rồi xoá ngẫu nhiên: duyệt giữa luôn khớp sorted()")
def _(r):
    tap = set(day(r, 25, 0, 99, 1))
    g = c7.xay_bst(r.sample(sorted(tap), len(tap)))
    if c7.duyet_giua(g) != sorted(tap):
        return False
    for v in r.sample(sorted(tap), len(tap) // 2):
        g = c7.xoa(g, v)
        tap.discard(v)
        if c7.duyet_giua(g) != sorted(tap) or c7.tim(g, v)[0]:
            return False
    return c7.la_bst(g) and all(c7.tim(g, v)[0] for v in tap)


@kt("khoi_phuc_cay", "Cây khôi phục cho lại đúng hai dãy duyệt; bản lặp khớp bản đệ quy")
def _(r):
    def sinh(ds):
        if not ds:
            return None
        k = r.randrange(len(ds))
        return c7.Nut(ds[0], sinh(ds[1:k + 1]), sinh(ds[k + 1:]))
    g = sinh(r.sample(range(100), r.randint(1, 15)))
    t, i = c7.duyet_truoc(g), c7.duyet_giua(g)
    h = c7.khoi_phuc_truoc_giua(t, i)
    return (c7.duyet_truoc(h) == t and c7.duyet_giua(h) == i and c7.duyet_truoc_lap(g) == t and c7.duyet_giua_lap(g) == i
            and c7.duyet_sau_lap(g) == c7.duyet_sau(g) and c7.la_bst(g) == (i == sorted(i)))


@kt("khoi_phuc_cay", "Tổ tiên chung gần nhất khớp với đường đi từ gốc; duyệt theo mức đủ nút")
def _(r):
    g = c7.xay_bst(r.sample(range(100), r.randint(2, 15)))
    a, b = r.sample(c7.duyet_giua(g), 2)
    chung = [x for x, y in zip(c7.tim(g, a)[1], c7.tim(g, b)[1]) if x == y]
    muc, tang = [], [g]
    while tang:
        muc += [x.gt for x in tang]
        tang = [c for x in tang for c in (x.trai, x.phai) if c]
    return c7.lca_tong_quat(g, a, b).gt == chung[-1] and c7.duyet_theo_muc(g) == muc


@kt("avl", "Sau mỗi lần chèn, xoá: đúng thứ tự và mọi nút lệch không quá 1", 25)
def _(r):
    def cao(x):
        if x is None:
            return 0
        a, b = cao(x.trai), cao(x.phai)
        return -99 if min(a, b) < 0 or abs(a - b) > 1 else 1 + max(a, b)
    g, tap = None, set()
    for _ in range(60):
        x = r.randint(0, 40)
        if x in tap and r.random() < 0.7:
            g = c7.xoa_avl(g, x)
            tap.discard(x)
        else:
            g = c7.chen_avl(g, x)
            tap.add(x)
        if c7.duyet_giua(g) != sorted(tap) or cao(g) < 0:
            return False
    return True


@kt("chieu_cao", "Dãy tăng: cây thường cao n, cây AVL không quá 1,44·log₂(n + 2)", 20)
def _(r):
    n = r.randint(1, 400)
    return c7.chieu_cao_bst(range(n)) == n and math.log2(n + 1) <= c7.chieu_cao_avl_tang_dan(n) <= 1.4405 * math.log2(n + 2)


@kt("dong", "Vun đống khớp sorted(); lấy ra luôn là phần tử lớn nhất")
def _(r):
    a, h, mau = day(r, 30), c7.Dong(), []
    for x in a:
        h.them(x); mau.append(x)
        if r.random() < 0.3:
            m = max(mau)
            mau.remove(m)
            if h.lay() != m:
                return False
        if any(h.a[(i - 1) // 2] < h.a[i] for i in range(1, len(h.a))):
            return False
    return c7.sap_xep_vun_dong(a)[0] == sorted(a)


@kt("fenwick", "Cập nhật và tổng đoạn khớp sum() trên mảng thường", 20)
def _(r):
    a = day(r, 30, it_nhat=1)
    f, s = c7.CayFenwick(a), c7.CayPhanDoan(a)
    for _ in range(40):
        i, x = r.randrange(len(a)), r.randint(-20, 20)
        f.cong(i, x - a[i]); s.gan(i, x)
        a[i] = x
        t, p = sorted((r.randrange(len(a)), r.randrange(len(a))))
        if not f.tong_doan(t, p) == s.tong_doan(t, p) == sum(a[t:p + 1]):
            return False
    return True


@kt("huffman_dong", "Mã tiền tố và tổng số bit tối ưu")
def _(r):
    s = xau(r, 60, "abcdefgh", 1)
    ma, bit, _ = c7.huffman_dong(s)
    return la_ma_tien_to(ma) and bit == bit_huffman(s) == sum(len(ma[c]) for c in s)


@kt("cay_quyet_dinh", "Gini và entropy khớp công thức; cây phân loại đúng mọi mẫu không mâu thuẫn", 60)
def _(r):
    nh = [r.choice("ABC") for _ in range(r.randint(1, 20))]
    p = [nh.count(c) / len(nh) for c in set(nh)]
    bang = {(a, b, c): r.choice(["có", "không"]) for a in "xyz" for b in "mn" for c in "pq"}
    mau = [{"t1": a, "t2": b, "t3": c, "nhãn": v} for (a, b, c), v in bang.items() if r.random() < 0.7] or [{"t1": "x", "t2": "m", "t3": "p", "nhãn": "có"}]
    return (gan(c7.gini(nh), 1 - sum(x * x for x in p)) and gan(c7.entropy(nh), sum(x * math.log2(1 / x) for x in p))
            and all(c7.phan_loai_cay(c7.xay_cay_quyet_dinh(mau, ["t1", "t2", "t3"], tc), m) == m["nhãn"] for tc in ("gini", "entropy") for m in mau))


@kt("qua_khop", "Cây không giới hạn độ sâu nhớ đúng mọi mẫu huấn luyện", 5)
def _(r):
    X, y = c7.sinh_du_lieu_so(80, r.randrange(10 ** 6), 0.1)
    c = c7.xay_cay_so(X, y)
    return all(c7.du_doan_so(c, x) == t for x, t in zip(X, y))


@kt("qua_khop", "Dự đoán của rừng là nhãn được nhiều cây bầu nhất", 3)
def _(r):
    X, y = c7.sinh_du_lieu_so(60, r.randrange(10 ** 6), 0.1)
    rung = c7.rung_ngau_nhien(X, y, 9, 0, 3)
    return all(c7.du_doan_rung(rung, x) == (sum(c7.du_doan_so(c, x) for c in rung) > 4) for x in X)


@kt("minimax_cay", "Giá trị khớp với tính trực tiếp từng mức; alpha-beta không đổi kết quả")
def _(r):
    b, d = r.choice([(2, 2), (2, 3), (2, 4), (3, 2), (3, 3)])
    la = [r.randint(-9, 9) for _ in range(b ** d)]
    v = la
    for m in range(d, 0, -1):
        f = max if m % 2 == 1 else min
        v = [f(v[i:i + b]) for i in range(0, len(v), b)]
    return c7.minimax_cay(la, b)[:2] == (v[0], v[0])


def _dang_ky_caro(khoa, k, trong):
    HANG = [[i * k + j for j in range(k)] for i in range(k)] + [[i * k + j for i in range(k)] for j in range(k)] \
        + [[i * (k + 1) for i in range(k)], [(i + 1) * (k - 1) for i in range(k)]]

    def gia_tri(b, la_X):
        for h in HANG:
            if b[h[0]] != " " and len({b[i] for i in h}) == 1:
                return 1 if b[h[0]] == "X" else -1
        if " " not in b:
            return 0
        return (max if la_X else min)(gia_tri(b[:i] + "XO"[not la_X] + b[i + 1:], not la_X) for i, c in enumerate(b) if c == " ")

    @kt(khoa, f"Minimax và alpha-beta khớp bộ giải viết riêng trên thế cờ {k} × {k} còn {trong} ô trống", 15)
    def _(r):
        n = k * k
        quan = ["X" if i % 2 == 0 else "O" for i in range(n - trong)] + [" "] * trong
        r.shuffle(quan)
        la_X, g = (n - trong) % 2 == 0, c7.CoCaro(k)
        return g.minimax(list(quan), la_X) == g.alpha_beta(list(quan), la_X) == gia_tri("".join(quan), la_X)


_dang_ky_caro("caro", 3, 5)
_dang_ky_caro("caro_4", 4, 5)


@kt("caro", "Từ bàn trống, hai bên chơi đúng thì hoà", 1)
def _(r):
    return c7.dem_nut_caro("ab")[0] == 0


@kt("caro_4", "Giới hạn độ sâu: alpha-beta cho cùng giá trị với minimax", 6)
def _(r):
    b = [" "] * 16
    for i, o in enumerate(r.sample(range(16), 6)):
        b[o] = "XO"[i % 2]
    g = c7.CoCaro(4)
    return gan(g.minimax(b, True, sau=3), g.alpha_beta(b, True, sau=3), 1e-12)


# ==================== Bổ sung ====================
@kt("lap_lich_trong_so", "Lợi nhuận khớp với thử mọi tập công việc", 60)
def _(r):
    v = [(str(i), s, s + r.randint(1, 6), r.randint(1, 20)) for i, s in enumerate(r.randint(0, 15) for _ in range(r.randint(1, 8)))]
    xep = sorted(v, key=lambda x: (x[1], x[2]))
    dung = max(sum(x[3] for x in t) for t in tap_con(xep) if all(a[2] <= b[1] for a, b in zip(t, t[1:])))
    return an.lap_lich_co_trong_so(v)[0] == an.lap_lich_nlogn(v) == dung


@kt("xau_con_chung", "Xâu trả về nằm trong cả hai xâu và dài nhất (thử mọi đoạn)")
def _(r):
    a, b = xau(r), xau(r)
    d, s = an.xau_con_chung_dai_nhat(a, b)
    return s in a and s in b and len(s) == d == max(j - i for i in range(len(a) + 1) for j in range(i, len(a) + 1) if a[i:j] in b)


@kt("cache", "FIFO và LRU khớp mô phỏng độc lập; LFD không bao giờ kém hơn", 60)
def _(r):
    yc, k = [r.choice("abcdef") for _ in range(30)], r.randint(1, 4)

    def truot(lru):
        o, dem = collections.OrderedDict(), 0
        for x in yc:
            if x in o:
                if lru:
                    o.move_to_end(x)
            else:
                dem += 1
                if len(o) == k:
                    o.popitem(last=False)
                o[x] = 1
        return dem
    kq = {c: an.mo_phong_cache(yc, k, c)[0] for c in an.CHIEN_LUOC_CACHE}
    return kq["FIFO"] == truot(False) and kq["LRU"] == truot(True) and all(kq["LFD"] <= v for v in kq.values())


@kt("may_ban_ve", "Tổng tiền thừa đúng và ít đồng nhất (quy hoạch động)")
def _(r):
    gia = r.randint(1, 60)
    tra = gia + r.randint(0, 60)
    f = [0]
    for s in range(1, tra - gia + 1):
        f.append(1 + min(f[s - c] for c in (1, 2, 5, 10, 20) if c <= s))
    xu = an.may_ban_ve(gia, tra)
    return sum(xu) == tra - gia and len(xu) == f[-1]


@kt("tre_han", "Độ trễ lớn nhất nhỏ nhất, so với thử mọi thứ tự", 40)
def _(r):
    n = r.randint(1, 6)
    t, d = [r.randint(1, 6) for _ in range(n)], [r.randint(1, 20) for _ in range(n)]
    tre = lambda p: max(0, *(f - d[i] for i, f in zip(p, itertools.accumulate(t[i] for i in p))))
    return an.giam_tre_han(t, d)[0] == min(map(tre, itertools.permutations(range(n))))


@kt("tim_xau", "Cả ba cách tìm đúng mọi vị trí (so từng đoạn)", 200)
def _(r):
    t, p = xau(r, 40, "ab"), xau(r, 4, "ab", 1)
    dung = [i for i in range(len(t) - len(p) + 1) if t.startswith(p, i)]
    return an.kmp(t, p)[0] == an.tim_xau_ngay_tho(t, p)[0] == an.rabin_karp(t, p)[0] == dung


@kt("dao_chu", "Khớp với so sánh hai dãy ký tự đã sắp", 200)
def _(r):
    a = xau(r, 6)
    b = "".join(r.sample(a, len(a))) if r.random() < 0.5 else xau(r, 6)
    return an.la_dao_chu(a, b) == (sorted(a) == sorted(b))


@kt("bam", "Mọi khoá đều nằm trong bảng và đúng ô (nối chuỗi) với h(k) = k mod m")
def _(r):
    k, m = r.sample(range(1000), r.randint(1, 11)), 11
    o, _ = an.bang_bam(k, m)
    do, _ = an.bang_bam(k, m, xu_ly="do_tuyen_tinh")
    return all(sorted(o[i] or []) == sorted(x for x in k if x % m == i) for i in range(m)) and sorted(x for x in do if x is not None) == sorted(k)


def _dang_ky_sap_xep_an():
    for ten, f in (("Đếm", an.sap_xep_dem), ("Thùng", an.sap_xep_thung), ("Chu trình", an.sap_xep_chu_trinh),
                   ("Chẵn–lẻ", an.sap_xep_chan_le), ("Nhanh kiểu Lomuto", an.sap_xep_nhanh_lomuto), ("Trộn dưới lên", an.sap_xep_tron_duoi_len)):
        kt("sap_xep_an", f"{ten}: khớp sorted()")(lambda r, f=f: (lambda a: f(a)[0] == sorted(a))(day(r, 25)))


_dang_ky_sap_xep_an()


@kt("phuong_trinh", "Bốn phương pháp đều hội tụ về nghiệm đã biết của x³ + ax = c", 40)
def _(r):
    x0, a = r.uniform(0.5, 3), r.uniform(0.5, 4)        # hàm tăng ngặt nên x0 là nghiệm duy nhất
    f = lambda x: x ** 3 + a * x - (x0 ** 3 + a * x0)
    return all(abs(x - x0) < 1e-3 for x, _ in (an.chia_doi(f, 0, 4), an.day_cung(f, 0, 4), an.newton_raphson(f, 4), an.day_cat(f, 3, 4)))


@kt("he_tuyen_tinh", "Thay nghiệm vào hệ chéo trội ngẫu nhiên: A·x = b", 40)
def _(r):
    n = r.randint(1, 5)
    A = [[r.randint(-3, 3) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        A[i][i] = sum(map(abs, A[i])) + 2
    b = [r.randint(-20, 20) for _ in range(n)]
    return all(abs(sum(p * q for p, q in zip(h, x)) - c) < 1e-3 for gs in (False, True) for x in [an.jacobi(A, b, gauss_seidel=gs)[0]] for h, c in zip(A, b))


@kt("truy_hoi", "Khớp với tính tuần tự từng số hạng")
def _(r):
    k, n, M = r.randint(1, 4), r.randint(0, 80), 10 ** 9 + 7
    c, f = [r.randint(0, 9) for _ in range(k)], [r.randint(0, 9) for _ in range(k)]
    day_f = list(f)
    while len(day_f) <= n:
        day_f.append(sum(c[i] * day_f[-1 - i] for i in range(k)) % M)
    return an.truy_hoi_tuyen_tinh(c, f, n) == day_f[n]


@kt("fft", "FFT khớp công thức định nghĩa; biến đổi ngược trả lại dãy đầu", 30)
def _(r):
    n = 2 ** r.randint(0, 5)
    x = [r.uniform(-1, 1) for _ in range(n)]
    X = an.fft(x)
    dft = [sum(x[j] * cmath.exp(-2j * cmath.pi * i * j / n) for j in range(n)) for i in range(n)]
    return all(abs(a - b) < 1e-8 for a, b in zip(X, dft)) and all(abs(a - b) < 1e-8 for a, b in zip(an.ifft(X), x))


@kt("fft", "Tích hai đa thức khớp với nhân từng cặp hệ số", 60)
def _(r):
    p, q = day(r, 15, -9, 9, 1), day(r, 15, -9, 9, 1)
    kq = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            kq[i + j] += a * b
    return an.nhan_da_thuc_fft(p, q) == kq


@kt("dtw", "Khoảng cách khớp với thử mọi cách ghép", 60)
def _(r):
    a, b = day(r, 5, 0, 9, 1), day(r, 5, 0, 9, 1)

    def di(i, j):
        c = abs(a[i] - b[j])
        tiep = [di(x, y) for x, y in ((i + 1, j), (i, j + 1), (i + 1, j + 1)) if x < len(a) and y < len(b)]
        return c + (min(tiep) if tiep else 0)
    d, _, duong = an.dtw(a, b)
    return d == di(0, 0) == sum(abs(a[i] - b[j]) for i, j in duong)


@kt("bresenham", "Đúng hai đầu, liền mạch, mọi điểm cách đường thẳng không quá nửa ô", 200)
def _(r):
    x0, y0, x1, y1 = (r.randint(-20, 20) for _ in range(4))
    d, dx, dy = an.bresenham(x0, y0, x1, y1), x1 - x0, y1 - y0
    m = max(abs(dx), abs(dy))
    return (d[0] == (x0, y0) and d[-1] == (x1, y1) and len(d) == m + 1
            and all(max(abs(a - c), abs(b - e)) == 1 for (a, b), (c, e) in zip(d, d[1:]))
            and all(2 * abs(dy * (x - x0) - dx * (y - y0)) <= m for x, y in d))


@kt("xoan_oc", "Khớp với cách bóc hàng đầu rồi xoay ma trận")
def _(r):
    m, n = r.randint(1, 6), r.randint(1, 6)
    M = [[i * n + j for j in range(n)] for i in range(m)]
    con, kq = [list(h) for h in M], []
    while con:
        kq += con[0]
        con = [list(h) for h in zip(*con[1:])][::-1]
    return an.xoan_oc(M) == kq


@kt("phu_dinh", "Nghiệm tối ưu là phủ đỉnh nhỏ nhất; xấp xỉ không quá 2 lần; tham lam là phủ đỉnh", 60)
def _(r):
    n = r.randint(2, 7)
    e = do_thi(r, n) or [(0, 1)]
    phu = lambda C: all(u in C or v in C for u, v in e)
    it = min(len(t) for t in tap_con(range(n)) if phu(t))
    tu, xx, tl = an.phu_dinh_toi_uu(n, e), an.phu_dinh_xap_xi_2(e), an.phu_dinh_tham_lam_bac(n, e)
    return phu(tu) and len(tu) == it and phu(xx) and len(xx) <= 2 * it and phu(tl)


@kt("da_luong", "Bản đa luồng khớp tính trực tiếp và sorted()", 10)
def _(r):
    n = r.randint(1, 8)
    A, B = ([[r.randint(-5, 5) for _ in range(n)] for _ in range(n)] for _ in range(2))
    x, a = [r.randint(-5, 5) for _ in range(n)], day(r, 100)
    return (an.nhan_ma_tran_da_luong(A, B) == [[sum(p * q for p, q in zip(h, c)) for c in zip(*B)] for h in A]
            and an.nhan_ma_tran_vecto_da_luong(A, x) == [sum(p * q for p, q in zip(h, x)) for h in A] and an.sap_xep_tron_da_luong(a) == sorted(a))
