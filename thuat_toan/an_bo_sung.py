"""
BỔ SUNG TỪ "ALGORITHMS NOTES FOR PROFESSIONALS" (AN) — các thuật toán chưa có trong giáo trình.
Mỗi hàm ghi chương AN tương ứng. Các nội dung trùng giáo trình (BFS, DFS, Dijkstra, A*, Kruskal,
Prim, Bellman–Ford, Floyd–Warshall, LCS, LIS, edit distance, Catalan, Pascal, TSP, knapsack, …)
đã nằm ở các chương 1–7.
"""

import ast
import bisect
import cmath
import math
import operator
import random
from collections import Counter, OrderedDict, defaultdict
from concurrent.futures import ThreadPoolExecutor

from ._chung import so_nguyen, day_so, chuoi, canh as doc_canh

# ==============================================================================
# QUY HOẠCH ĐỘNG  [AN Ch.14]
# ==============================================================================

CONG_VIEC_MAU = [("A", 2, 5, 6), ("B", 6, 7, 4), ("C", 7, 9, 2), ("D", 1, 3, 5), ("E", 5, 8, 11), ("F", 4, 6, 5)]


def lap_lich_co_trong_so(viec):
    """[AN 14.2] Weighted job scheduling, đúng bảng Acc_Prof O(n²) của AN.
    viec: list (tên, bắt đầu, kết thúc, lợi nhuận). Trả về (lợi nhuận lớn nhất, các việc được chọn, Acc_Prof)."""
    v = sorted(viec, key=lambda x: x[2])
    n = len(v)
    acc = [x[3] for x in v]
    truoc = [-1] * n
    for i in range(1, n):
        for j in range(i):
            if v[j][2] <= v[i][1] and acc[j] + v[i][3] > acc[i]:
                acc[i], truoc[i] = acc[j] + v[i][3], j
    if not n:
        return 0, [], []
    i = max(range(n), key=lambda k: acc[k])
    best, chon = acc[i], []
    while i != -1:
        chon.append(v[i][0])
        i = truoc[i]
    return best, chon[::-1], list(zip([x[0] for x in v], acc))


def lap_lich_nlogn(viec):
    """Cùng bài toán, O(n log n): f[i] = max(f[i−1], p_i + f[p(i)]) với p(i) tìm bằng nhị phân."""
    v = sorted(viec, key=lambda x: x[2])
    ket_thuc = [x[2] for x in v]
    f = [0] * (len(v) + 1)
    for i, (_, s, e, p) in enumerate(v, 1):
        k = bisect.bisect_right(ket_thuc, s, 0, i - 1)
        f[i] = max(f[i - 1], p + f[k])
    return f[-1]


def xau_con_chung_dai_nhat(a, b):
    """[AN 14.5] Longest common substring (liên tiếp), O(mn). Trả về (độ dài, xâu)."""
    best, kt = 0, 0
    truoc = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        moi = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                moi[j] = truoc[j - 1] + 1
                if moi[j] > best:
                    best, kt = moi[j], i
        truoc = moi
    return best, a[kt - best:kt]


# ==============================================================================
# THAM LAM  [AN Ch.18, 27]
# ==============================================================================

CHIEN_LUOC_CACHE = ["FIFO", "LIFO", "LRU", "LFU", "LFD", "FWF"]


def mo_phong_cache(yeu_cau, k, chien_luoc, ban_dau=()):
    """[AN 18.1, 27.1] Mô phỏng bộ nhớ đệm k trang theo từng ô (slot).
    Khi hoà, đuổi trang ở ô có chỉ số nhỏ nhất (như AN). LFU đếm cả các lần truy cập trước.
    Trả về (số lần trượt, vết [(yêu cầu, nội dung các ô, trượt?)])."""
    if chien_luoc not in CHIEN_LUOC_CACHE:
        raise ValueError(f"Chiến lược phải là một trong {CHIEN_LUOC_CACHE}.")
    o = list(ban_dau)[:k] + [None] * (k - len(ban_dau[:k]))
    vao = {p: t - len(o) for t, p in enumerate(o) if p is not None}   # thời điểm nạp
    dung = dict(vao)                                                    # lần dùng gần nhất
    dem = Counter(p for p in o if p is not None)
    truot, vet = 0, []
    for t, x in enumerate(yeu_cau):
        dem[x] += 1
        if x in o:
            dung[x] = t
            vet.append((x, list(o), False))
            continue
        truot += 1
        if None in o:
            i = o.index(None)
        elif chien_luoc == "FWF":
            o = [None] * k
            i = 0
        else:
            if chien_luoc == "FIFO":
                diem = [vao[p] for p in o]
            elif chien_luoc == "LIFO":
                diem = [-vao[p] for p in o]
            elif chien_luoc == "LRU":
                diem = [dung[p] for p in o]
            elif chien_luoc == "LFU":
                diem = [dem[p] for p in o]
            else:  # LFD: trang dùng lại xa nhất trong tương lai
                def ke_tiep(p):
                    for u in range(t + 1, len(yeu_cau)):
                        if yeu_cau[u] == p:
                            return u
                    return math.inf
                diem = [-ke_tiep(p) for p in o]
            i = min(range(k), key=lambda j: (diem[j], j))
        o[i] = x
        vao[x] = dung[x] = t
        vet.append((x, list(o), True))
    return truot, vet


def may_ban_ve(gia, tra, menh_gia=(1, 2, 5, 10, 20)):
    """[AN 18.2] Máy bán vé trả lại tiền thừa bằng tham lam (đồng lớn nhất còn ≤ D).
    (Mã giả AN viết `while D > c`, sai khi D đúng bằng c; ở đây dùng ≥.) Trả về danh sách đồng xu."""
    if tra < gia:
        raise ValueError("Tiền trả phải không nhỏ hơn giá vé.")
    D, xu = tra - gia, []
    for c in sorted(set(menh_gia), reverse=True):
        while D >= c:
            xu.append(c)
            D -= c
    if D:
        raise ValueError("Không trả được tiền thừa với các mệnh giá này.")
    return xu


def tre_han_lon_nhat(t, d, thu_tu):
    """Lịch chạy liên tiếp theo thứ tự cho trước; trả về (L = max(0, f_j − d_j), danh sách f)."""
    tg, f = 0, {}
    for j in thu_tu:
        tg += t[j]
        f[j] = tg
    return max([0] + [f[j] - d[j] for j in thu_tu]), f


def giam_tre_han(t, d, chien_luoc="EDF"):
    """[AN 18.4] Minimizing lateness. EDF (hạn sớm nhất trước) là tối ưu; SPT và slack thì không."""
    n = range(len(t))
    khoa = {"EDF": lambda j: d[j], "SPT": lambda j: t[j], "SLACK": lambda j: d[j] - t[j]}[chien_luoc]
    thu_tu = sorted(n, key=lambda j: (khoa(j), j))
    return tre_han_lon_nhat(t, d, thu_tu)[0], thu_tu


def giam_tre_han_vet_can(t, d):
    """Kiểm chứng (n ≤ 8): thử mọi hoán vị."""
    import itertools
    return min(tre_han_lon_nhat(t, d, p)[0] for p in itertools.permutations(range(len(t))))


# ==============================================================================
# HÌNH HỌC  [AN Ch.21, 51]
# ==============================================================================

def bresenham(x0, y0, x1, y1):
    """[AN 21.1] Vẽ đoạn thẳng chỉ bằng phép cộng số nguyên (mọi hướng, mọi độ dốc)."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, diem = dx + dy, []
    while True:
        diem.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return diem
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def xoan_oc(M):
    """[AN 51] In ma trận m×n theo vòng xoắn ốc từ ngoài vào."""
    kq = []
    if not M:
        return kq
    tren, duoi, trai, phai = 0, len(M) - 1, 0, len(M[0]) - 1
    while tren <= duoi and trai <= phai:
        kq += [M[tren][j] for j in range(trai, phai + 1)]
        kq += [M[i][phai] for i in range(tren + 1, duoi + 1)]
        if tren < duoi:
            kq += [M[duoi][j] for j in range(phai - 1, trai - 1, -1)]
        if trai < phai:
            kq += [M[i][trai] for i in range(duoi - 1, tren, -1)]
        tren, duoi, trai, phai = tren + 1, duoi - 1, trai + 1, phai - 1
    return kq


# ==============================================================================
# ĐA LUỒNG  [AN Ch.24]
# ==============================================================================

def nhan_ma_tran(A, B):
    return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]


def nhan_ma_tran_da_luong(A, B, so_luong=4):
    """[AN 24.1] Mỗi luồng tính một khối hàng của C (P-SQUARE-MATRIX-MULTIPLY)."""
    cot = list(zip(*B))

    def hang(r):
        return [sum(a * b for a, b in zip(r, c)) for c in cot]

    with ThreadPoolExecutor(so_luong) as ex:
        return list(ex.map(hang, A))


def nhan_ma_tran_vecto_da_luong(A, x, so_luong=4):
    """[AN 24.2] MAT-VEC song song theo hàng."""
    with ThreadPoolExecutor(so_luong) as ex:
        return list(ex.map(lambda r: sum(a * b for a, b in zip(r, x)), A))


def sap_xep_tron_da_luong(a, sau=2):
    """[AN 24.3] Merge sort sinh luồng cho hai nửa tới độ sâu `sau`."""
    if len(a) <= 1:
        return list(a)
    m = len(a) // 2
    if sau > 0:
        with ThreadPoolExecutor(2) as ex:
            f1 = ex.submit(sap_xep_tron_da_luong, a[:m], sau - 1)
            f2 = ex.submit(sap_xep_tron_da_luong, a[m:], sau - 1)
            L, R = f1.result(), f2.result()
    else:
        L, R = sap_xep_tron_da_luong(a[:m], 0), sap_xep_tron_da_luong(a[m:], 0)
    kq, i, j = [], 0, 0
    while i < len(L) and j < len(R):
        if L[i] <= R[j]:
            kq.append(L[i])
            i += 1
        else:
            kq.append(R[j])
            j += 1
    return kq + L[i:] + R[j:]


# ==============================================================================
# TÌM XÂU  [AN Ch.25, 39.2, 40]
# ==============================================================================

def bang_lps(p):
    """[AN 25.1] lps[i] = độ dài tiền tố thực sự dài nhất của p[0..i] đồng thời là hậu tố."""
    lps, j = [0] * len(p), 0
    for i in range(1, len(p)):
        while j and p[i] != p[j]:
            j = lps[j - 1]
        if p[i] == p[j]:
            j += 1
        lps[i] = j
    return lps


def kmp(t, p):
    """[AN 25, 40.1] Trả về (vị trí khớp, số phép so sánh ký tự)."""
    if not p:
        return list(range(len(t) + 1)), 0
    lps, j, kq, ss = bang_lps(p), 0, [], 0
    for i, c in enumerate(t):
        while True:
            ss += 1
            if c == p[j]:
                j += 1
                break
            if j == 0:
                break
            j = lps[j - 1]
        if j == len(p):
            kq.append(i - j + 1)
            j = lps[j - 1]
    return kq, ss


def tim_xau_ngay_tho(t, p):
    """Đối chiếu: thử mọi vị trí. Trả về (vị trí, số phép so sánh)."""
    kq, ss = [], 0
    for i in range(len(t) - len(p) + 1):
        j = 0
        while j < len(p):
            ss += 1
            if t[i + j] != p[j]:
                break
            j += 1
        if j == len(p):
            kq.append(i)
    return kq, ss


def rabin_karp(t, p, co_so=256, mod=101):
    """[AN 39.2, 40.2] Băm lăn. Trả về (vị trí khớp, số lần trùng băm giả)."""
    m, n = len(p), len(t)
    if m == 0 or m > n:
        return ([] if m else list(range(n + 1))), 0
    h = pow(co_so, m - 1, mod)
    hp = ht = 0
    for i in range(m):
        hp = (hp * co_so + ord(p[i])) % mod
        ht = (ht * co_so + ord(t[i])) % mod
    kq, gia = [], 0
    for i in range(n - m + 1):
        if hp == ht:
            if t[i:i + m] == p:
                kq.append(i)
            else:
                gia += 1
        if i < n - m:
            ht = ((ht - ord(t[i]) * h) * co_so + ord(t[i + m])) % mod
    return kq, gia


def la_dao_chu(a, b, bo_khoang_trang=True, khong_phan_biet_hoa=True):
    """[AN 49] Hai xâu là đảo chữ (anagram) nếu có cùng bảng đếm ký tự."""
    def chuan(s):
        if khong_phan_biet_hoa:
            s = s.lower()
        return Counter(c for c in s if not (bo_khoang_trang and c.isspace()))
    return chuan(a) == chuan(b)


def nhom_dao_chu(tu):
    nhom = defaultdict(list)
    for w in tu:
        nhom["".join(sorted(w.lower()))].append(w)
    return [g for g in nhom.values()]


# ==============================================================================
# SẮP XẾP BỔ SUNG  [AN Ch.28, 30.6, 32–37]
# ==============================================================================

def sap_xep_dem(a):
    """[AN 34] Counting sort ổn định, hỗ trợ số âm (dịch theo min). Trả về (dãy, mảng đếm)."""
    if not a:
        return [], []
    lo = min(a)
    dem = [0] * (max(a) - lo + 1)
    for x in a:
        dem[x - lo] += 1
    cong_don = list(dem)
    for i in range(1, len(cong_don)):
        cong_don[i] += cong_don[i - 1]
    kq = [None] * len(a)
    for x in reversed(a):
        cong_don[x - lo] -= 1
        kq[cong_don[x - lo]] = x
    return kq, dem


def sap_xep_thung(a, so_thung=None):
    """[AN 32] Bucket sort: chia vào các thùng theo khoảng giá trị, sắp xếp chèn từng thùng."""
    if not a:
        return [], []
    k = so_thung or max(1, int(math.sqrt(len(a))))
    lo, hi = min(a), max(a)
    rong = (hi - lo) / k or 1
    thung = [[] for _ in range(k)]
    for x in a:
        thung[min(k - 1, int((x - lo) / rong))].append(x)
    for b in thung:
        for i in range(1, len(b)):
            x, j = b[i], i - 1
            while j >= 0 and b[j] > x:
                b[j + 1] = b[j]
                j -= 1
            b[j + 1] = x
    return [x for b in thung for x in b], thung


def sap_xep_chu_trinh(a):
    """[AN 36] Cycle sort: số lần ghi vào mảng là tối thiểu. Trả về (dãy, số lần ghi)."""
    a, ghi = list(a), 0
    for bd in range(len(a) - 1):
        x = a[bd]
        vt = bd + sum(1 for y in a[bd + 1:] if y < x)
        if vt == bd:
            continue
        while x == a[vt]:
            vt += 1
        a[vt], x = x, a[vt]
        ghi += 1
        while vt != bd:
            vt = bd + sum(1 for y in a[bd + 1:] if y < x)
            while x == a[vt]:
                vt += 1
            a[vt], x = x, a[vt]
            ghi += 1
    return a, ghi


def sap_xep_chan_le(a):
    """[AN 37] Odd-even (brick) sort: luân phiên so sánh cặp (lẻ, chẵn) và (chẵn, lẻ). Trả về (dãy, số pha)."""
    a, xong, pha = list(a), False, 0
    while not xong:
        xong = True
        for bd in (1, 0):
            for i in range(bd, len(a) - 1, 2):
                if a[i] > a[i + 1]:
                    a[i], a[i + 1] = a[i + 1], a[i]
                    xong = False
            pha += 1
    return a, pha


def sap_xep_nhanh_lomuto(a):
    """[AN 33.3] Quicksort với phân hoạch Lomuto (chốt cuối). Trả về (dãy, số phép so sánh)."""
    a, ss = list(a), 0
    st = [(0, len(a) - 1)]
    while st:
        lo, hi = st.pop()
        if lo >= hi:
            continue
        chot, i = a[hi], lo
        for j in range(lo, hi):
            ss += 1
            if a[j] < chot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        st += [(lo, i - 1), (i + 1, hi)]
    return a, ss


def sap_xep_tron_duoi_len(a):
    """[AN 30.6] Merge sort từ dưới lên: trộn các đoạn độ dài 1, 2, 4, … Trả về (dãy, số lượt)."""
    a, w, luot = list(a), 1, 0
    n = len(a)
    while w < n:
        b = []
        for lo in range(0, n, 2 * w):
            L, R = a[lo:lo + w], a[lo + w:lo + 2 * w]
            i = j = 0
            while i < len(L) and j < len(R):
                if L[i] <= R[j]:
                    b.append(L[i])
                    i += 1
                else:
                    b.append(R[j])
                    j += 1
            b += L[i:] + R[j:]
        a, w, luot = b, 2 * w, luot + 1
    return a, luot


def sap_xep_lua_chon_khoa(ban_ghi):
    """Sắp xếp lựa chọn (đổi chỗ xa) theo khoá: KHÔNG ổn định — dùng minh hoạ AN 28.1."""
    a = list(ban_ghi)
    for i in range(len(a)):
        m = min(range(i, len(a)), key=lambda j: a[j][0])
        a[i], a[m] = a[m], a[i]
    return a


# ==============================================================================
# HÀM BĂM  [AN Ch.43]
# ==============================================================================

A_KNUTH = (math.sqrt(5) - 1) / 2


def bam_chia(k, m):
    """[AN 43.2] Phương pháp chia: h(k) = k mod m."""
    return k % m


def bam_nhan(k, m, A=A_KNUTH):
    """[AN 43.2] Phương pháp nhân: h(k) = ⌊m · (k·A mod 1)⌋, A ≈ (√5 − 1)/2 (Knuth)."""
    return int(m * ((k * A) % 1))


def bam_xau(s, m, co_so=31):
    """Băm đa thức cho xâu: Σ s[i]·cơ_số^(n−1−i) mod m (giống String.hashCode)."""
    h = 0
    for c in s:
        h = (h * co_so + ord(c)) % m
    return h


def bang_bam(khoa, m, ham="chia", xu_ly="chuoi"):
    """Bảng băm m ô; xu_ly: 'chuoi' (danh sách nối) hoặc 'do_tuyen_tinh'.
    Trả về (các ô, số va chạm)."""
    if xu_ly == "do_tuyen_tinh" and len(set(khoa)) > m:
        raise ValueError("Dò tuyến tính cần số khoá ≤ số ô.")
    h = {"chia": bam_chia, "nhan": bam_nhan}[ham]
    va_cham = 0
    if xu_ly == "chuoi":
        o = [[] for _ in range(m)]
        for k in khoa:
            b = o[h(k, m)]
            if k in b:
                continue
            va_cham += bool(b)
            b.append(k)
        return o, va_cham
    o = [None] * m
    for k in khoa:
        i = h(k, m)
        while o[i] is not None and o[i] != k:
            va_cham += 1
            i = (i + 1) % m
        o[i] = k
    return o, va_cham


# ==============================================================================
# GIẢI PHƯƠNG TRÌNH  [AN Ch.46]
# ==============================================================================

_PHEP = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
         ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos}
_HAM = {k: getattr(math, k) for k in ("sin", "cos", "tan", "exp", "log", "sqrt", "atan", "sinh", "cosh", "tanh", "fabs")}
_HAM["cbrt"] = lambda v: math.copysign(abs(v) ** (1 / 3), v)
_HAM["abs"] = abs
_HANG = {"pi": math.pi, "e": math.e}


def bien_dich_ham(bt):
    """Biên dịch an toàn biểu thức một biến x (chỉ + − * / ** , hằng số, sin, cos, exp, log, sqrt, …)."""
    bt = bt.replace("^", "**")
    if len(bt) > 200:
        raise ValueError("Biểu thức quá dài.")
    try:
        cay = ast.parse(bt, mode="eval")
    except SyntaxError:
        raise ValueError(f"Biểu thức không hợp lệ: {bt}")

    def kiem(n):
        if isinstance(n, ast.Expression):
            return kiem(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return
        if isinstance(n, ast.Name) and (n.id == "x" or n.id in _HANG):
            return
        if isinstance(n, ast.BinOp) and type(n.op) in _PHEP:
            if isinstance(n.op, ast.Pow) and isinstance(n.right, ast.Constant) and abs(n.right.value) > 50:
                raise ValueError("Số mũ quá lớn.")
            return kiem(n.left), kiem(n.right)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _PHEP:
            return kiem(n.operand)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _HAM and len(n.args) == 1 and not n.keywords:
            return kiem(n.args[0])
        raise ValueError("Biểu thức chỉ được dùng x, số, + − * / ^ và các hàm " + ", ".join(sorted(_HAM)) + ".")

    kiem(cay)

    def tinh(n, x):
        if isinstance(n, ast.Expression):
            return tinh(n.body, x)
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Name):
            return x if n.id == "x" else _HANG[n.id]
        if isinstance(n, ast.BinOp):
            return _PHEP[type(n.op)](tinh(n.left, x), tinh(n.right, x))
        if isinstance(n, ast.UnaryOp):
            return _PHEP[type(n.op)](tinh(n.operand, x))
        return _HAM[n.func.id](tinh(n.args[0], x))

    def f(x):
        v = tinh(cay, x)
        if isinstance(v, complex):
            raise ValueError("Biểu thức cho giá trị phức.")
        return float(v)

    return f


def chia_doi(f, a, b, eps=1e-5, toi_da=200):
    """[AN 46.2] Bisection; dừng khi |f(c)| < eps (như AN). Trả về (nghiệm, số vòng)."""
    if f(a) * f(b) >= 0:
        raise ValueError("Cần f(a)·f(b) < 0.")
    for k in range(1, toi_da + 1):
        c = (a + b) / 2
        if abs(f(c)) < eps:
            return c, k
        if f(a) * f(c) < 0:
            b = c
        else:
            a = c
    return c, toi_da


def day_cung(f, a, b, eps=1e-5, toi_da=200):
    """[AN 46.2] False position (regula falsi)."""
    if f(a) * f(b) >= 0:
        raise ValueError("Cần f(a)·f(b) < 0.")
    for k in range(1, toi_da + 1):
        c = (a * f(b) - b * f(a)) / (f(b) - f(a))
        if abs(f(c)) < eps:
            return c, k
        if f(a) * f(c) < 0:
            b = c
        else:
            a = c
    return c, toi_da


def newton_raphson(f, x0, eps=1e-5, toi_da=100, df=None):
    """[AN 46.2] x ← x − f(x)/f'(x); đạo hàm xấp xỉ bằng sai phân trung tâm nếu không cho."""
    df = df or (lambda x: (f(x + 1e-7) - f(x - 1e-7)) / 2e-7)
    x = x0
    for k in range(1, toi_da + 1):
        d = df(x)
        if d == 0:
            raise ValueError("Đạo hàm bằng 0, Newton dừng.")
        x -= f(x) / d
        if abs(f(x)) < eps:
            return x, k
    return x, toi_da


def day_cat(f, x0, x1, eps=1e-5, toi_da=100):
    """[AN 46.2] Secant."""
    for k in range(1, toi_da + 1):
        if f(x1) == f(x0):
            raise ValueError("Hai điểm cho cùng giá trị, phương pháp dây cát dừng.")
        x0, x1 = x1, x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0))
        if abs(f(x1)) < eps:
            return x1, k
    return x1, toi_da


def jacobi(A, b, eps=1e-6, toi_da=500, gauss_seidel=False):
    """[AN 46.1] Lặp Jacobi / Gauss–Seidel (dùng ngay giá trị mới). Trả về (x, số vòng)."""
    n = len(A)
    if any(A[i][i] == 0 for i in range(n)):
        raise ValueError("Đường chéo chính phải khác 0.")
    x = [0.0] * n
    for k in range(1, toi_da + 1):
        moi = list(x)
        nguon = moi if gauss_seidel else x
        for i in range(n):
            moi[i] = (b[i] - sum(A[i][j] * nguon[j] for j in range(n) if j != i)) / A[i][i]
        if max(abs(moi[i] - x[i]) for i in range(n)) < eps:
            return moi, k
        x = moi
        if any(math.isinf(v) or math.isnan(v) or abs(v) > 1e100 for v in x):
            raise ValueError("Phép lặp phân kỳ (ma trận nên chéo trội).")
    return x, toi_da


# ==============================================================================
# LUỸ THỪA MA TRẬN CHO TRUY HỒI TUYẾN TÍNH  [AN Ch.52]
# ==============================================================================

def _nhan_mod(A, B, m):
    return [[sum(a * b for a, b in zip(r, c)) % m for c in zip(*B)] for r in A]


def truy_hoi_tuyen_tinh(he_so, dau, n, m=10 ** 9 + 7):
    """[AN 52] f(n) = c1·f(n−1) + … + ck·f(n−k) (mod m), với f(0..k−1) = dau. O(k³ log n)."""
    k = len(he_so)
    if len(dau) != k:
        raise ValueError("Số giá trị đầu phải bằng số hệ số.")
    if n < k:
        return dau[n] % m
    T = [list(he_so)] + [[1 if j == i else 0 for j in range(k)] for i in range(k - 1)]
    R = [[1 if i == j else 0 for j in range(k)] for i in range(k)]
    e = n - k + 1
    while e:
        if e & 1:
            R = _nhan_mod(R, T, m)
        T = _nhan_mod(T, T, m)
        e >>= 1
    v = [[x] for x in reversed(dau)]
    return _nhan_mod(R, v, m)[0][0]


# ==============================================================================
# PHỦ ĐỈNH  [AN Ch.53]
# ==============================================================================

def phu_dinh_an(n, canh):
    """[AN 53.1] Đúng mã giả AN: duyệt đỉnh theo bậc giảm, thêm v nếu chưa kề đỉnh nào trong C;
    rồi bỏ khỏi C các đỉnh kề một đỉnh khác trong C.
    LƯU Ý: kết quả này thường KHÔNG phải phủ đỉnh (xem kiểm tra trong runner)."""
    ke = [set() for _ in range(n)]
    for u, v in canh:
        ke[u].add(v)
        ke[v].add(u)
    C = set()
    for v in sorted(range(n), key=lambda x: (-len(ke[x]), x)):
        if not ke[v] & C:
            C.add(v)
    for v in sorted(C):
        if ke[v] & C:
            C.discard(v)
    return sorted(C)


def la_phu_dinh(canh, C):
    s = set(C)
    return all(u in s or v in s for u, v in canh)


def phu_dinh_xap_xi_2(canh):
    """Xấp xỉ tỉ số 2 chuẩn: lấy một cạnh chưa phủ, thêm cả hai đầu mút."""
    C = set()
    for u, v in canh:
        if u not in C and v not in C:
            C |= {u, v}
    return sorted(C)


def phu_dinh_tham_lam_bac(n, canh):
    """Tham lam: lặp lại chọn đỉnh phủ nhiều cạnh chưa phủ nhất."""
    con = set(map(tuple, canh))
    C = []
    while con:
        dem = Counter(x for e in con for x in e)
        v = min(dem, key=lambda x: (-dem[x], x))
        C.append(v)
        con = {e for e in con if v not in e}
    return sorted(C)


def phu_dinh_toi_uu(n, canh):
    """Vét cạn theo kích thước tăng dần (n ≤ 20)."""
    import itertools
    for k in range(n + 1):
        for C in itertools.combinations(range(n), k):
            if la_phu_dinh(canh, C):
                return list(C)
    return list(range(n))


# ==============================================================================
# DTW VÀ FFT  [AN Ch.54, 55]
# ==============================================================================

def dtw(a, b):
    """[AN 54] Table[i][j] = |a_i − b_j| + min(trái, trên, chéo). Trả về (khoảng cách, bảng, đường đi)."""
    n, m = len(a), len(b)
    T = [[math.inf] * (m + 1) for _ in range(n + 1)]
    T[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            T[i][j] = abs(a[i - 1] - b[j - 1]) + min(T[i - 1][j], T[i - 1][j - 1], T[i][j - 1])
    i, j, duong = n, m, [(n - 1, m - 1)]
    while (i, j) != (1, 1):
        if i == 1:
            j -= 1
        elif j == 1:
            i -= 1
        elif T[i - 1][j - 1] <= T[i - 1][j] and T[i - 1][j - 1] <= T[i][j - 1]:
            i, j = i - 1, j - 1
        elif T[i - 1][j] < T[i][j - 1]:
            i -= 1
        else:
            j -= 1
        duong.append((i - 1, j - 1))
    return T[n][m], T, duong[::-1]


def fft(a, nghich=False):
    """[AN 55] Radix-2 DIT đệ quy; len(a) phải là luỹ thừa của 2. nghich=True: biến đổi ngược (chưa chia n)."""
    n = len(a)
    if n == 1:
        return [complex(a[0])]
    if n & (n - 1):
        raise ValueError("Độ dài phải là luỹ thừa của 2.")
    chan, le = fft(a[0::2], nghich), fft(a[1::2], nghich)
    dau = 1 if nghich else -1
    kq = [0j] * n
    for k in range(n // 2):
        w = cmath.exp(dau * 2j * math.pi * k / n) * le[k]
        kq[k], kq[k + n // 2] = chan[k] + w, chan[k] - w
    return kq


def ifft(X):
    return [x / len(X) for x in fft(X, nghich=True)]


def dft_ngay_tho(a):
    n = len(a)
    return [sum(a[t] * cmath.exp(-2j * math.pi * k * t / n) for t in range(n)) for k in range(n)]


def nhan_da_thuc_fft(p, q):
    """Nhân hai đa thức hệ số nguyên bằng FFT, O(n log n)."""
    n = 1
    while n < len(p) + len(q) - 1:
        n *= 2
    P, Q = fft(list(p) + [0] * (n - len(p))), fft(list(q) + [0] * (n - len(q)))
    return [round(c.real) for c in ifft([x * y for x, y in zip(P, Q)])][:len(p) + len(q) - 1]


def nhan_da_thuc_ngay_tho(p, q):
    kq = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            kq[i + j] += a * b
    return kq


# ==============================================================================
# DANH MỤC
# ==============================================================================

def _doc_cong_viec(s):
    viec = []
    for i, phan in enumerate(x for x in s.replace("\n", ";").split(";") if x.strip()):
        so = phan.replace(",", " ").split()
        if len(so) == 4:
            ten, so = so[0], so[1:]
        elif len(so) == 3:
            ten = chr(65 + i) if i < 26 else f"J{i}"
        else:
            raise ValueError("Mỗi việc viết 'tên bắt_đầu kết_thúc lợi_nhuận', cách nhau bởi dấu chấm phẩy.")
        try:
            s0, e0, p0 = map(int, so)
        except ValueError:
            raise ValueError("Thời gian và lợi nhuận phải là số nguyên.")
        if e0 < s0:
            raise ValueError("Thời điểm kết thúc phải ≥ bắt đầu.")
        viec.append((ten, s0, e0, p0))
    if len(viec) > 300:
        raise ValueError("Tối đa 300 việc.")
    return viec


def _chay_lap_lich(p):
    mac_dinh = "; ".join(f"{t} {s} {e} {pr}" for t, s, e, pr in CONG_VIEC_MAU)
    viec = _doc_cong_viec(chuoi(p, "viec", mac_dinh, 5000))
    best, chon, acc = lap_lich_co_trong_so(viec)
    return {"so_luong": best, "cong_thuc": "Lợi nhuận lớn nhất (các việc không chồng nhau)",
            "ket_qua": [f"Chọn: {', '.join(chon)}", f"Bản O(n log n) cho cùng kết quả: {lap_lich_nlogn(viec)}"],
            "bang": {"cot": ["Việc (sắp theo kết thúc)", "Acc_Prof"], "hang": [list(r) for r in acc]}}


def _chay_xau_con(p):
    a = chuoi(p, "a", "GeeksforGeeks", 2000)
    b = chuoi(p, "b", "GeeksQuiz", 2000)
    d, s = xau_con_chung_dai_nhat(a, b)
    return {"so_luong": d, "cong_thuc": "Độ dài xâu con chung (liên tiếp) dài nhất", "ket_qua": [repr(s)]}


def _chay_cache(p):
    yc = chuoi(p, "yeu_cau", "a a d e b b a c f d e a f b e c", 2000).replace(",", " ").split()
    k = so_nguyen(p, "k", 3, 1, 20)
    bd = chuoi(p, "ban_dau", "a b c", 200).replace(",", " ").split()
    if len(yc) > 500:
        raise ValueError("Tối đa 500 yêu cầu.")
    hang = [[cl, mo_phong_cache(yc, k, cl, tuple(bd))[0]] for cl in CHIEN_LUOC_CACHE]
    chon = chuoi(p, "vet", "LFD", 10).strip().upper()
    if chon not in CHIEN_LUOC_CACHE:
        raise ValueError(f"Chiến lược lần vết là một trong {CHIEN_LUOC_CACHE}.")
    _, vet = mo_phong_cache(yc, k, chon, tuple(bd))
    return {"so_luong": min(h[1] for h in hang), "cong_thuc": "Ít lần trượt nhất (LFD là tối ưu ngoại tuyến)",
            "ghi_chu": f"Ví dụ AN 18.1: FIFO 13 lần trượt, LFD 8 lần trượt. Bảng dưới là vết của {chon} (✗ = trượt).",
            "bang": {"cot": ["Chiến lược", "Số lần trượt"], "hang": hang},
            "luoi": {"kieu": "bang", "tieu_de": f"Vết {chon}: mỗi cột một yêu cầu, hàng cuối đánh dấu trượt",
                     "o": [[x for x, _, _ in vet]] + [[(o[i] or "·") for _, o, _ in vet] for i in range(k)] + [["✗" if t else "" for _, _, t in vet]],
                     "dam": [[False] * len(vet)] + [[t and vet[c][1][i] == vet[c][0] for c, (_, _, t) in enumerate(vet)] for i in range(k)] + [[False] * len(vet)]}}


def _chay_may_ve(p):
    gia = so_nguyen(p, "gia", 13, 0, 10 ** 6)
    tra = so_nguyen(p, "tra", 50, 0, 10 ** 6)
    mg = day_so(p, "menh_gia", "1 2 5 10 20", toi_da=20, toi_thieu=1)
    if any(x <= 0 for x in mg):
        raise ValueError("Mệnh giá phải dương.")
    xu = may_ban_ve(gia, tra, mg)
    return {"so_luong": len(xu), "cong_thuc": f"Số đồng xu trả lại cho {tra - gia}", "ket_qua": [" + ".join(map(str, xu)) or "không trả"]}


def _chay_tre_han(p):
    t = day_so(p, "t", "3 2 1 4 3 2", toi_da=200, toi_thieu=1)
    d = day_so(p, "d", "6 8 9 9 10 11", toi_da=200, toi_thieu=1)
    if len(t) != len(d):
        raise ValueError("Hai dãy t và d phải cùng độ dài.")
    hang = []
    for cl, ten in [("EDF", "Hạn sớm nhất trước"), ("SPT", "Thời gian xử lý ngắn nhất trước"), ("SLACK", "Độ chùng d − t nhỏ nhất trước")]:
        L, tt = giam_tre_han(t, d, cl)
        hang.append([ten, L, " ".join(str(j + 1) for j in tt)])
    if len(t) <= 8:
        hang.append(["Vét cạn mọi thứ tự", giam_tre_han_vet_can(t, d), ""])
    L0, _ = tre_han_lon_nhat(t, d, range(len(t)))
    return {"so_luong": hang[0][1], "cong_thuc": "Độ trễ lớn nhất nhỏ nhất (EDF)",
            "ghi_chu": f"Lịch theo thứ tự chỉ số 1..n có độ trễ {L0}.",
            "bang": {"cot": ["Chiến lược", "Độ trễ lớn nhất", "Thứ tự việc"], "hang": hang}}


def _chay_bresenham(p):
    x0, y0 = so_nguyen(p, "x0", 1, 0, 60), so_nguyen(p, "y0", 1, 0, 60)
    x1, y1 = so_nguyen(p, "x1", 14, 0, 60), so_nguyen(p, "y1", 6, 0, 60)
    d = bresenham(x0, y0, x1, y1)
    W, H = max(x0, x1) + 2, max(y0, y1) + 2
    o = [["" for _ in range(W)] for _ in range(H)]
    for x, y in d:
        o[H - 1 - y][x] = "■"
    return {"so_luong": len(d), "cong_thuc": "Số điểm ảnh được tô", "ket_qua": [" ".join(f"({x},{y})" for x, y in d)],
            "luoi": {"kieu": "bang", "o": o, "tieu_de": "Trục y hướng lên"}}


def _chay_xoan_oc(p):
    m, n = so_nguyen(p, "m", 4, 1, 20), so_nguyen(p, "n", 5, 1, 20)
    M = [[i * n + j + 1 for j in range(n)] for i in range(m)]
    kq = xoan_oc(M)
    vt = {v: i + 1 for i, v in enumerate(kq)}
    return {"so_luong": len(kq), "cong_thuc": "Số phần tử đã in", "ket_qua": [" ".join(map(str, kq))],
            "luoi": {"kieu": "bang", "o": [[f"{M[i][j]}·{vt[M[i][j]]}" for j in range(n)] for i in range(m)],
                     "tieu_de": "giá trị·thứ tự in"}}


def _chay_da_luong(p):
    n = so_nguyen(p, "n", 60, 2, 150)
    so_luong = so_nguyen(p, "so_luong", 4, 1, 16)
    rng = random.Random(n)
    A = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(n)]
    B = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(n)]
    x = [rng.randint(-5, 5) for _ in range(n)]
    import time
    t0 = time.perf_counter()
    C1 = nhan_ma_tran(A, B)
    t1 = time.perf_counter()
    C2 = nhan_ma_tran_da_luong(A, B, so_luong)
    t2 = time.perf_counter()
    a = [rng.randint(0, 10 ** 6) for _ in range(20000)]
    t3 = time.perf_counter()
    s = sap_xep_tron_da_luong(a, 2)
    t4 = time.perf_counter()
    return {"so_luong": "khớp" if C1 == C2 and s == sorted(a) and nhan_ma_tran_vecto_da_luong(A, x, so_luong) == [r[0] for r in nhan_ma_tran(A, [[v] for v in x])] else "SAI",
            "cong_thuc": "Kết quả song song so với tuần tự",
            "ghi_chu": "CPython có GIL nên luồng không tăng tốc phép tính thuần Python; mã minh hoạ cách chia việc như AN Ch.24.",
            "bang": {"cot": ["Phép tính", "Thời gian (ms)"], "hang": [
                [f"Nhân ma trận {n}×{n} tuần tự", round((t1 - t0) * 1000, 1)],
                [f"Nhân ma trận {n}×{n}, {so_luong} luồng", round((t2 - t1) * 1000, 1)],
                ["Merge sort 20 000 phần tử, 4 luồng lá", round((t4 - t3) * 1000, 1)]]}}


def _chay_tim_xau(p):
    t = chuoi(p, "van_ban", "abcabdabcabcabdabcabdabd", 20000)
    pt = chuoi(p, "mau", "abcabd", 500)
    if not pt:
        raise ValueError("Mẫu không được rỗng.")
    vk, sk = kmp(t, pt)
    vn, sn = tim_xau_ngay_tho(t, pt)
    vr, gia = rabin_karp(t, pt)
    return {"so_luong": len(vk), "cong_thuc": "Số lần xuất hiện của mẫu",
            "ket_qua": [f"Vị trí (từ 0): {vk}", f"Bảng lps của mẫu: {bang_lps(pt)}"],
            "bang": {"cot": ["Thuật toán", "Vị trí", "Ghi chú"], "hang": [
                ["Ngây thơ", str(vn), f"{sn} phép so sánh"], ["KMP", str(vk), f"{sk} phép so sánh"],
                ["Rabin–Karp (cơ số 256, mod 101)", str(vr), f"{gia} lần trùng băm giả"]]}}


def _chay_dao_chu(p):
    a = chuoi(p, "a", "Listen", 500)
    b = chuoi(p, "b", "Silent", 500)
    ds = chuoi(p, "danh_sach", "eat tea tan ate nat bat", 2000).replace(",", " ").split()
    return {"so_luong": "Có" if la_dao_chu(a, b) else "Không", "cong_thuc": f"'{a}' và '{b}' là đảo chữ của nhau?",
            "ket_qua": ["Nhóm đảo chữ: " + " | ".join(" ".join(g) for g in nhom_dao_chu(ds))]}


def _chay_sap_xep_an(p):
    a = day_so(p, "day", "29 25 3 49 9 37 21 43 3 -4 18 0", toi_da=2000, toi_thieu=1)
    if max(a) - min(a) > 10 ** 6:
        raise ValueError("Khoảng giá trị tối đa 10⁶ (để sắp xếp đếm chạy được).")
    dem, mang_dem = sap_xep_dem(a)
    thung, cac_thung = sap_xep_thung(a)
    ct, ghi = sap_xep_chu_trinh(a)
    cl, pha = sap_xep_chan_le(a)
    lm, ss = sap_xep_nhanh_lomuto(a)
    dl, luot = sap_xep_tron_duoi_len(a)
    dung = sorted(a)
    hang = [["Đếm (AN 34)", dem == dung, f"mảng đếm dài {len(mang_dem)}"],
            ["Thùng (AN 32)", thung == dung, f"{len(cac_thung)} thùng: " + " | ".join(" ".join(map(str, b)) for b in cac_thung[:12])],
            ["Chu trình (AN 36)", ct == dung, f"{ghi} lần ghi"],
            ["Chẵn–lẻ (AN 37)", cl == dung, f"{pha} pha"],
            ["Nhanh, Lomuto (AN 33.3)", lm == dung, f"{ss} phép so sánh"],
            ["Trộn từ dưới lên (AN 30.6)", dl == dung, f"{luot} lượt trộn"]]
    ban_ghi = [(x % 3, i) for i, x in enumerate(a[:12])]
    on_dinh = sorted(ban_ghi, key=lambda r: r[0])
    kod = sap_xep_lua_chon_khoa(ban_ghi)
    return {"so_luong": " ".join(map(str, dung)) if len(dung) <= 40 else len(dung), "cong_thuc": "Dãy đã sắp xếp",
            "ghi_chu": "Tính ổn định (AN 28.1), khoá = giá trị mod 3, kèm chỉ số ban đầu — "
                       f"ổn định: {on_dinh}; sắp xếp lựa chọn: {kod} → {'ổn định' if kod == on_dinh else 'KHÔNG ổn định'}.",
            "bang": {"cot": ["Thuật toán", "Đúng?", "Chi tiết"], "hang": hang}}


def _chay_bam(p):
    khoa = day_so(p, "khoa", "54 26 93 17 77 31 44 55 20 65", toi_da=500)
    m = so_nguyen(p, "m", 11, 1, 1000)
    hang = []
    for ham in ("chia", "nhan"):
        for xl in ("chuoi", "do_tuyen_tinh"):
            if xl == "do_tuyen_tinh" and len(set(khoa)) > m:
                continue
            o, vc = bang_bam(khoa, m, ham, xl)
            hien = " | ".join(f"{i}:{' '.join(map(str, b)) if isinstance(b, list) else ('' if b is None else b)}" for i, b in enumerate(o)) if m <= 30 else "…"
            hang.append([f"{'k mod m' if ham == 'chia' else '⌊m(kA mod 1)⌋'}, {'nối chuỗi' if xl == 'chuoi' else 'dò tuyến tính'}", vc, hien])
    return {"so_luong": min(h[1] for h in hang), "cong_thuc": "Số va chạm ít nhất",
            "ket_qua": [f"Băm xâu 'algorithm' (cơ số 31, mod {m}): {bam_xau('algorithm', m)}"],
            "bang": {"cot": ["Hàm băm, xử lý va chạm", "Va chạm", "Bảng"], "hang": hang}}


def _chay_phuong_trinh(p):
    bt = chuoi(p, "f", "x^3 - x - 2", 200)
    try:
        a = float(chuoi(p, "a", "1", 30).replace(",", "."))
        b = float(chuoi(p, "b", "2", 30).replace(",", "."))
    except ValueError:
        raise ValueError("a và b phải là số thực.")
    f = bien_dich_ham(bt)
    hang = []
    for ten, ham in [("Chia đôi", lambda: chia_doi(f, a, b)), ("Dây cung (regula falsi)", lambda: day_cung(f, a, b)),
                     ("Newton–Raphson (x₀ = b)", lambda: newton_raphson(f, b)), ("Dây cát (secant)", lambda: day_cat(f, a, b)),
                     ("Lặp đơn x = cbrt(x + 2)" if bt.replace(" ", "") in ("x^3-x-2", "x**3-x-2") else None, None)]:
        if ten is None:
            continue
        if ham is None:
            x, k = 1.0, 0
            while k < 100:
                k += 1
                x = _HAM["cbrt"](x + 2)
                if abs(f(x)) < 1e-5:
                    break
            hang.append([ten, round(x, 6), k])
            continue
        try:
            x, k = ham()
            hang.append([ten, round(x, 6), k])
        except (ValueError, ZeroDivisionError, OverflowError) as e:
            hang.append([ten, "—", str(e)])
    ok = [h for h in hang if h[1] != "—"]
    if not ok:
        raise ValueError("Không phương pháp nào tìm được nghiệm.")
    return {"so_luong": ok[0][1], "cong_thuc": f"Nghiệm của {bt} = 0 (|f| < 10⁻⁵)",
            "bang": {"cot": ["Phương pháp", "Nghiệm", "Số vòng lặp"], "hang": hang}}


def _chay_he_tuyen_tinh(p):
    dong = [r for r in chuoi(p, "A", "10 -1 2 0; -1 11 -1 3; 2 -1 10 -1; 0 3 -1 8", 2000).split(";") if r.strip()]
    try:
        A = [[float(x) for x in r.replace(",", " ").split()] for r in dong]
    except ValueError:
        raise ValueError("Ma trận A gồm các số, mỗi hàng cách nhau bởi dấu chấm phẩy.")
    b = day_so(p, "b", "6 25 -11 15", kieu=float, toi_da=20)
    n = len(A)
    if n > 20 or any(len(r) != n for r in A) or len(b) != n:
        raise ValueError("A phải vuông (≤ 20) và b cùng kích thước.")
    xj, kj = jacobi(A, b)
    xg, kg = jacobi(A, b, gauss_seidel=True)
    return {"so_luong": kg, "cong_thuc": "Số vòng lặp Gauss–Seidel (sai số 10⁻⁶)",
            "bang": {"cot": ["Phương pháp", "Nghiệm", "Số vòng"], "hang": [
                ["Jacobi", ", ".join(f"{v:.6f}" for v in xj), kj], ["Gauss–Seidel", ", ".join(f"{v:.6f}" for v in xg), kg]]}}


def _chay_truy_hoi(p):
    hs = day_so(p, "he_so", "1 1", toi_da=10, toi_thieu=1)
    dau = day_so(p, "dau", "0 1", toi_da=10, toi_thieu=1)
    n = so_nguyen(p, "n", 100, 0, 10 ** 18)
    m = so_nguyen(p, "m", 10 ** 9 + 7, 2, 10 ** 18)
    v = truy_hoi_tuyen_tinh(hs, dau, n, m)
    dau_tien = [truy_hoi_tuyen_tinh(hs, dau, i, m) for i in range(min(n + 1, 15))]
    return {"so_luong": v, "cong_thuc": f"f({n}) mod {m}, f(n) = " + " + ".join(f"{c}·f(n−{i + 1})" for i, c in enumerate(hs)),
            "ket_qua": [f"Các số hạng đầu: {dau_tien}"]}


def _chay_phu_dinh(p):
    n = so_nguyen(p, "n", 7, 1, 20)
    canh = doc_canh(p, "canh", "0-1, 0-2, 1-3, 2-3, 3-4, 4-5, 4-6, 5-6", toi_da=200)
    if any(u >= n or v >= n for u, v in canh):
        raise ValueError("Đỉnh trong danh sách cạnh phải nhỏ hơn n.")
    hang = []
    for ten, C in [("Mã giả AN 53.1", phu_dinh_an(n, canh)), ("Xấp xỉ 2 (hai đầu mút)", phu_dinh_xap_xi_2(canh)),
                   ("Tham lam theo bậc", phu_dinh_tham_lam_bac(n, canh)), ("Tối ưu (vét cạn)", phu_dinh_toi_uu(n, canh))]:
        hang.append([ten, len(C), " ".join(map(str, C)) or "∅", "có" if la_phu_dinh(canh, C) else "KHÔNG"])
    return {"so_luong": hang[-1][1], "cong_thuc": "Kích thước phủ đỉnh nhỏ nhất",
            "ghi_chu": "Phủ đỉnh là NP-khó; mã giả của AN không bảo đảm cho ra phủ đỉnh (thường chọn một tập độc lập).",
            "bang": {"cot": ["Thuật toán", "|C|", "C", "Là phủ đỉnh?"], "hang": hang}}


def _chay_dtw(p):
    a = day_so(p, "a", "1 2 3 5 5 5 6", kieu=float, toi_da=200, toi_thieu=1)
    b = day_so(p, "b", "1 1 2 2 3 5", kieu=float, toi_da=200, toi_thieu=1)
    d, T, duong = dtw(a, b)
    tren = set((i + 1, j + 1) for i, j in duong)
    fmt = lambda v: "∞" if v == math.inf else (int(v) if float(v).is_integer() else round(v, 3))
    kq = {"so_luong": fmt(d), "cong_thuc": "Khoảng cách DTW (AN 54: bằng 1)",
          "ket_qua": ["Ghép cặp (i, j): " + " ".join(f"({i},{j})" for i, j in duong)]}
    if len(a) <= 25 and len(b) <= 25:
        kq["luoi"] = {"kieu": "bang", "tieu_de": "Bảng DTW, ô đậm nằm trên đường ghép tối ưu",
                      "o": [[""] + ["0"] + [fmt(x) for x in b]] + [[fmt(([0] + a)[i])] + [fmt(T[i][j]) for j in range(len(b) + 1)] for i in range(len(a) + 1)],
                      "dam": [[False] * (len(b) + 2)] + [[False] + [(i, j) in tren for j in range(len(b) + 1)] for i in range(len(a) + 1)]}
    return kq


def _chay_fft(p):
    x = day_so(p, "tin_hieu", "1 1 1 1 0 0 0 0", kieu=float, toi_da=1024, toi_thieu=1)
    pp = day_so(p, "p", "1 2 3", toi_da=2000, toi_thieu=1)
    qq = day_so(p, "q", "4 5", toi_da=2000, toi_thieu=1)
    n = len(x)
    if n & (n - 1):
        raise ValueError("Độ dài tín hiệu phải là luỹ thừa của 2.")
    X = fft(x)
    D = dft_ngay_tho(x) if n <= 256 else X
    sai = max(abs(a - b) for a, b in zip(X, D))
    ve = max(abs(a - b) for a, b in zip(ifft(X), x))
    c = lambda z: f"{z.real:.4f}{'+' if z.imag >= 0 else '−'}{abs(z.imag):.4f}i"
    hang = [[k, c(X[k]), f"{abs(X[k]):.4f}", f"{math.degrees(cmath.phase(X[k])):.1f}°"] for k in range(min(n, 64))]
    tich = nhan_da_thuc_fft(pp, qq)
    return {"so_luong": f"{sai:.1e}", "cong_thuc": "Sai lệch lớn nhất FFT so với DFT O(n²)",
            "ket_qua": [f"IFFT khôi phục tín hiệu, sai lệch {ve:.1e}",
                        f"Nhân đa thức {pp} × {qq} = {tich} (ngây thơ: {nhan_da_thuc_ngay_tho(pp, qq) == tich and 'khớp' or 'KHÔNG khớp'})"],
            "bang": {"cot": ["k", "X[k]", "|X[k]|", "Pha"], "hang": hang}}


DANH_MUC = {
    "lap_lich_trong_so": ("Lập lịch có trọng số (weighted job scheduling)", "Quy hoạch động & tham lam", "AN 14.2",
                          [("viec", "Việc: tên bắt_đầu kết_thúc lợi_nhuận; …", "; ".join(f"{t} {s} {e} {pr}" for t, s, e, pr in CONG_VIEC_MAU))], _chay_lap_lich),
    "xau_con_chung":     ("Xâu con chung dài nhất (liên tiếp)", "Quy hoạch động & tham lam", "AN 14.5",
                          [("a", "Xâu a", "GeeksforGeeks"), ("b", "Xâu b", "GeeksQuiz")], _chay_xau_con),
    "cache":             ("Bộ nhớ đệm: FIFO, LIFO, LRU, LFU, LFD, FWF", "Quy hoạch động & tham lam", "AN 18.1, 27.1",
                          [("yeu_cau", "Dãy yêu cầu", "a a d e b b a c f d e a f b e c"), ("k", "Số trang k", 3), ("ban_dau", "Bộ đệm ban đầu", "a b c"), ("vet", "Lần vết chiến lược", "LFD")], _chay_cache),
    "may_ban_ve":        ("Máy bán vé trả tiền thừa", "Quy hoạch động & tham lam", "AN 18.2",
                          [("gia", "Giá vé M", 13), ("tra", "Tiền trả P", 50), ("menh_gia", "Mệnh giá", "1 2 5 10 20")], _chay_may_ve),
    "tre_han":           ("Giảm độ trễ lớn nhất (minimizing lateness)", "Quy hoạch động & tham lam", "AN 18.4",
                          [("t", "Thời gian xử lý t", "3 2 1 4 3 2"), ("d", "Hạn d", "6 8 9 9 10 11")], _chay_tre_han),
    "tim_xau":           ("Tìm xâu: KMP, Rabin–Karp, ngây thơ", "Xâu & băm", "AN 25, 39.2, 40",
                          [("van_ban", "Văn bản", "abcabdabcabcabdabcabdabd"), ("mau", "Mẫu", "abcabd")], _chay_tim_xau),
    "dao_chu":           ("Kiểm tra đảo chữ (anagram)", "Xâu & băm", "AN 49",
                          [("a", "Xâu a", "Listen"), ("b", "Xâu b", "Silent"), ("danh_sach", "Danh sách từ để nhóm", "eat tea tan ate nat bat")], _chay_dao_chu),
    "bam":               ("Hàm băm và bảng băm", "Xâu & băm", "AN 43",
                          [("khoa", "Các khoá", "54 26 93 17 77 31 44 55 20 65"), ("m", "Số ô m", 11)], _chay_bam),
    "sap_xep_an":        ("Đếm, thùng, chu trình, chẵn–lẻ, Lomuto, trộn dưới lên; tính ổn định", "Sắp xếp bổ sung", "AN 28, 30.6, 32–34, 36–37",
                          [("day", "Dãy số nguyên", "29 25 3 49 9 37 21 43 3 -4 18 0")], _chay_sap_xep_an),
    "phuong_trinh":      ("Giải phương trình phi tuyến f(x) = 0", "Tính toán số", "AN 46.2",
                          [("f", "f(x)", "x^3 - x - 2"), ("a", "a", "1"), ("b", "b", "2")], _chay_phuong_trinh),
    "he_tuyen_tinh":     ("Hệ phương trình tuyến tính: Jacobi, Gauss–Seidel", "Tính toán số", "AN 46.1",
                          [("A", "Ma trận A (hàng cách nhau bởi ;)", "10 -1 2 0; -1 11 -1 3; 2 -1 10 -1; 0 3 -1 8"), ("b", "Vế phải b", "6 25 -11 15")], _chay_he_tuyen_tinh),
    "truy_hoi":          ("Truy hồi tuyến tính bằng luỹ thừa ma trận", "Tính toán số", "AN 52",
                          [("he_so", "Hệ số c1 … ck", "1 1"), ("dau", "f(0) … f(k−1)", "0 1"), ("n", "n", 100), ("m", "mod", 10 ** 9 + 7)], _chay_truy_hoi),
    "fft":               ("Biến đổi Fourier nhanh và nhân đa thức", "Tính toán số", "AN 55",
                          [("tin_hieu", "Tín hiệu (độ dài 2^k)", "1 1 1 1 0 0 0 0"), ("p", "Đa thức p (hệ số bậc thấp trước)", "1 2 3"), ("q", "Đa thức q", "4 5")], _chay_fft),
    "dtw":               ("Dynamic Time Warping", "Tính toán số", "AN 54",
                          [("a", "Dãy Sample", "1 2 3 5 5 5 6"), ("b", "Dãy Test", "1 1 2 2 3 5")], _chay_dtw),
    "bresenham":         ("Vẽ đoạn thẳng Bresenham", "Hình học & khác", "AN 21",
                          [("x0", "x0", 1), ("y0", "y0", 1), ("x1", "x1", 14), ("y1", "y1", 6)], _chay_bresenham),
    "xoan_oc":           ("In ma trận theo vòng xoắn ốc", "Hình học & khác", "AN 51",
                          [("m", "Số hàng", 4), ("n", "Số cột", 5)], _chay_xoan_oc),
    "phu_dinh":          ("Phủ đỉnh nhỏ nhất", "Hình học & khác", "AN 53",
                          [("n", "Số đỉnh", 7), ("canh", "Cạnh u-v", "0-1, 0-2, 1-3, 2-3, 3-4, 4-5, 4-6, 5-6")], _chay_phu_dinh),
    "da_luong":          ("Thuật toán đa luồng: nhân ma trận, merge sort", "Hình học & khác", "AN 24",
                          [("n", "Kích thước ma trận", 60), ("so_luong", "Số luồng", 4)], _chay_da_luong),
}
