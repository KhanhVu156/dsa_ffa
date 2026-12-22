"""
CHƯƠNG 4 — CÁC MÔ HÌNH THUẬT TOÁN  [GT 4.1–4.5]
Chia để trị, tham lam, quy hoạch động và ứng dụng giải mã mô hình ngôn ngữ.
Bổ sung đối chiếu: AN Ch.26 (Edit Distance), Ch.30 (Merge Sort), Ch.45 (Knapsack),
Ch.47 (LCS), Ch.48 (LIS), Ch.52 (Matrix Exponentiation).
"""

import bisect
import heapq
import itertools
import math
from collections import Counter, defaultdict

from ._chung import so_nguyen, day_so, chuoi


# ==============================================================================
# 4.1 CHIA ĐỂ TRỊ
# ==============================================================================

def sap_xep_tron(a):
    """[GT 4.1.2, AN Ch.30] Sắp xếp trộn (ổn định nhờ dấu <=).
    Trả về dict: ket_qua, so_sanh, vet [(đoạn trái, đoạn phải, kết quả trộn)]."""
    a = list(a)
    so_sanh = 0
    vet = []

    def tron(l, m, r):
        nonlocal so_sanh
        i, j, t = l, m + 1, []
        while i <= m and j <= r:
            so_sanh += 1
            if a[i] <= a[j]:
                t.append(a[i]); i += 1
            else:
                t.append(a[j]); j += 1
        t.extend(a[i:m + 1])
        t.extend(a[j:r + 1])
        vet.append((a[l:m + 1], a[m + 1:r + 1], t))
        a[l:r + 1] = t

    def sx(l, r):
        if l >= r:
            return
        m = (l + r) // 2
        sx(l, m)
        sx(m + 1, r)
        tron(l, m, r)

    sx(0, len(a) - 1)
    return {"ket_qua": a, "so_sanh": so_sanh, "vet": vet}


def dem_nghich_the(a):
    """[GT Bài 27] Đếm cặp i < j có a[i] > a[j] trong O(n log n) bằng phép trộn."""
    def dem(b):
        if len(b) <= 1:
            return b, 0
        m = len(b) // 2
        L, x = dem(b[:m])
        R, y = dem(b[m:])
        kq, i, j, z = [], 0, 0, 0
        while i < len(L) and j < len(R):
            if L[i] <= R[j]:
                kq.append(L[i]); i += 1
            else:
                kq.append(R[j]); j += 1
                z += len(L) - i                 # mọi phần tử còn lại của L đều > R[j]
        kq += L[i:] + R[j:]
        return kq, x + y + z
    return dem(list(a))[1]


def min_max_chia_de_tri(a):
    """[GT 4.1.3] Trả về (min, max, số phép so sánh). T(n) = 3n/2 - 2 khi n là luỹ thừa của 2."""
    so_sanh = 0

    def mm(l, r):
        nonlocal so_sanh
        if l == r:
            return a[l], a[l]
        if r == l + 1:
            so_sanh += 1
            return (a[l], a[r]) if a[l] < a[r] else (a[r], a[l])
        m = (l + r) // 2
        n1, l1 = mm(l, m)
        n2, l2 = mm(m + 1, r)
        so_sanh += 2
        return min(n1, n2), max(l1, l2)

    if not a:
        raise ValueError("Mảng rỗng")
    nho, lon = mm(0, len(a) - 1)
    return nho, lon, so_sanh


def luy_thua_mod(a, n, M):
    """[GT 4.1.4, Bài 19] a^n mod M. Trả về (giá trị, số lời gọi đệ quy, vết [(n, kết quả)])."""
    vet = []

    def lt(k):
        if k == 0:
            vet.append((0, 1 % M))
            return 1 % M
        nua = lt(k // 2)
        kq = nua * nua % M
        if k % 2 == 1:
            kq = kq * a % M
        vet.append((k, kq))
        return kq

    v = lt(n)
    return v, len(vet) - 1, vet


def _nhan_ma_tran(X, Y, M=None):
    Z = [[sum(X[i][k] * Y[k][j] for k in range(len(Y))) for j in range(len(Y[0]))] for i in range(len(X))]
    return [[v % M for v in r] for r in Z] if M else Z


def luy_thua_ma_tran(A, n, M=None):
    """[GT Bài 28, AN Ch.52] A^n bằng bình phương liên tiếp, O(k³ log n)."""
    kq = [[int(i == j) for j in range(len(A))] for i in range(len(A))]
    while n > 0:
        if n & 1:
            kq = _nhan_ma_tran(kq, A, M)
        A = _nhan_ma_tran(A, A, M)
        n >>= 1
    return kq


def fib_ma_tran(n, M=None):
    """[GT Bài 28] [[1,1],[1,0]]^n = [[F(n+1), F(n)], [F(n), F(n-1)]]."""
    return luy_thua_ma_tran([[1, 1], [1, 0]], n, M)[0][1]


# ==============================================================================
# 4.2 THAM LAM
# ==============================================================================

MENH_GIA_VN = [500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000]


def doi_tien_tham_lam(menh_gia, S):
    """[GT 4.2.2] Luôn lấy tờ lớn nhất còn dùng được. Trả về (dict mệnh giá -> số tờ, phần dư)."""
    kq = {}
    for m in sorted(menh_gia, reverse=True):
        if S >= m:
            kq[m], S = S // m, S % m
    return kq, S


def doi_tien_qhd(menh_gia, S):
    """[GT Bài 30] f[s] = số tờ ít nhất để trả s. Trả về (dict mệnh giá -> số tờ) hoặc None."""
    INF = math.inf
    f = [0] + [INF] * S
    chon = [0] * (S + 1)
    for s in range(1, S + 1):
        for m in menh_gia:
            if m <= s and f[s - m] + 1 < f[s]:
                f[s], chon[s] = f[s - m] + 1, m
    if f[S] == INF:
        return None
    kq = Counter()
    while S > 0:
        kq[chon[S]] += 1
        S -= chon[S]
    return dict(kq)


HOAT_DONG_MAU = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)]


def chon_hoat_dong(hd, tieu_chi="ket_thuc"):
    """[GT 4.2.3, Bài 4.2] Tham lam chọn hoạt động không chồng lấn.
    tieu_chi: 'ket_thuc' (đúng), 'bat_dau', 'ngan_nhat', 'it_chong_lan' (ba tiêu chí sai)."""
    if tieu_chi == "ket_thuc":
        ds = sorted(hd, key=lambda t: t[1])
    elif tieu_chi == "bat_dau":
        ds = sorted(hd, key=lambda t: t[0])
    elif tieu_chi == "ngan_nhat":
        ds = sorted(hd, key=lambda t: t[1] - t[0])
    elif tieu_chi == "it_chong_lan":
        ds = sorted(hd, key=lambda t: sum(1 for u in hd if u is not t and u[0] < t[1] and t[0] < u[1]))
    else:
        raise ValueError("Tiêu chí không hợp lệ")
    kq = []
    for s, f in ds:
        if all(f <= u[0] or u[1] <= s for u in kq):
            kq.append((s, f))
    return sorted(kq, key=lambda t: t[1])


def chon_hoat_dong_vet_can(hd):
    """[GT Bài 29] Duyệt mọi tập con (n ≤ 20), trả về số hoạt động nhiều nhất."""
    n = len(hd)
    best = 0
    for mask in range(1 << n):
        chon = sorted((hd[i] for i in range(n) if mask >> i & 1), key=lambda t: t[1])
        if all(chon[i][1] <= chon[i + 1][0] for i in range(len(chon) - 1)):
            best = max(best, len(chon))
    return best


def huffman(van_ban):
    """[GT Bài 38] Mã Huffman: ghép hai cây tần suất nhỏ nhất bằng hàng đợi ưu tiên.
    Trả về (bảng mã {ký tự: mã}, số bit sau nén, số bit gốc 8 bit/ký tự UTF-8)."""
    tan_suat = Counter(van_ban)
    if not tan_suat:
        return {}, 0, 0
    dem = itertools.count()
    heap = [(f, next(dem), ch) for ch, f in tan_suat.items()]
    heapq.heapify(heap)
    if len(heap) == 1:
        ma = {heap[0][2]: "0"}
    else:
        while len(heap) > 1:
            f1, _, a = heapq.heappop(heap)
            f2, _, b = heapq.heappop(heap)
            heapq.heappush(heap, (f1 + f2, next(dem), (a, b)))
        ma = {}

        def gan(nut, tien_to):
            if isinstance(nut, tuple):
                gan(nut[0], tien_to + "0")
                gan(nut[1], tien_to + "1")
            else:
                ma[nut] = tien_to
        gan(heap[0][2], "")
    so_bit = sum(tan_suat[c] * len(ma[c]) for c in tan_suat)
    return ma, so_bit, len(van_ban.encode("utf-8")) * 8


# ==============================================================================
# 4.3 QUY HOẠCH ĐỘNG
# ==============================================================================

def lis_n2(a):
    """[GT 4.3.2.1, Bài 31, AN Ch.48] f[i] = độ dài dãy con tăng dài nhất kết thúc tại a[i].
    Trả về (độ dài, một dãy con, bảng f)."""
    n = len(a)
    if n == 0:
        return 0, [], []
    f, tu = [1] * n, [-1] * n
    for i in range(n):
        for j in range(i):
            if a[j] < a[i] and f[j] + 1 > f[i]:
                f[i], tu[i] = f[j] + 1, j
    k = max(range(n), key=lambda i: f[i])
    day = []
    while k != -1:
        day.append(a[k])
        k = tu[k]
    return max(f), day[::-1], f


def lis_nlogn(a):
    """[GT Bài 33] duoi[k] = phần tử cuối nhỏ nhất của dãy con tăng độ dài k+1."""
    duoi = []
    for v in a:
        k = bisect.bisect_left(duoi, v)
        if k == len(duoi):
            duoi.append(v)
        else:
            duoi[k] = v
    return len(duoi)


def cai_tui_bang(W, do_vat):
    """[GT 4.3.2.2, Bài 22, 32] Bảng f[i][j] đầy đủ có truy vết.
    Trả về (giá trị lớn nhất, chỉ số đồ vật được chọn từ 1, bảng f)."""
    n = len(do_vat)
    f = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = do_vat[i - 1]
        for j in range(W + 1):
            f[i][j] = f[i - 1][j]
            if w <= j and f[i - 1][j - w] + v > f[i][j]:
                f[i][j] = f[i - 1][j - w] + v
    chon, j = [], W
    for i in range(n, 0, -1):
        if f[i][j] != f[i - 1][j]:
            chon.append(i)
            j -= do_vat[i - 1][0]
    return f[n][W], sorted(chon), f


def cai_tui_mot_chieu(W, do_vat):
    """[GT Bài 32] Bộ nhớ O(W): duyệt j GIẢM dần để mỗi đồ vật chỉ lấy một lần."""
    f = [0] * (W + 1)
    for w, v in do_vat:
        for j in range(W, w - 1, -1):
            f[j] = max(f[j], f[j - w] + v)
    return f[W]


def chia_hai_phan(a):
    """[GT Bài 37] Chia mảng (số không âm) thành hai phần tổng chênh lệch nhỏ nhất:
    cái túi với sức chứa tổng/2. Trả về (chênh lệch, phần 1, phần 2)."""
    tong = sum(a)
    W = tong // 2
    _, chon, _ = cai_tui_bang(W, [(v, v) for v in a])
    p1 = [a[i - 1] for i in chon]
    p2 = [a[i] for i in range(len(a)) if i + 1 not in chon]
    return tong - 2 * sum(p1), p1, p2


def lcs(x, y):
    """[GT 4.3.3.1, Bài 23, AN Ch.47] Trả về (độ dài, một xâu con chung, bảng f)."""
    m, n = len(x), len(y)
    f = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            f[i][j] = f[i - 1][j - 1] + 1 if x[i - 1] == y[j - 1] else max(f[i - 1][j], f[i][j - 1])
    i, j, s = m, n, []
    while i > 0 and j > 0:
        if x[i - 1] == y[j - 1]:
            s.append(x[i - 1]); i -= 1; j -= 1
        elif f[i - 1][j] >= f[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return f[m][n], "".join(reversed(s)), f


LUOI_MAU = [[1, 3, 1, 2], [1, 5, 1, 3], [4, 2, 1, 1], [2, 1, 4, 1]]


def duong_di_luoi(C):
    """[GT 4.3.3.2] Chỉ đi sang phải / xuống dưới. Trả về (tổng nhỏ nhất, đường đi, bảng f)."""
    m, n = len(C), len(C[0])
    f = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            if i == 0 and j == 0:
                f[i][j] = C[0][0]
            elif i == 0:
                f[i][j] = f[i][j - 1] + C[i][j]
            elif j == 0:
                f[i][j] = f[i - 1][j] + C[i][j]
            else:
                f[i][j] = min(f[i - 1][j], f[i][j - 1]) + C[i][j]
    duong, i, j = [(m - 1, n - 1)], m - 1, n - 1
    while (i, j) != (0, 0):
        if i == 0 or (j > 0 and f[i][j - 1] <= f[i - 1][j]):
            j -= 1
        else:
            i -= 1
        duong.append((i, j))
    return f[m - 1][n - 1], duong[::-1], f


def nhan_day_ma_tran(kich_thuoc):
    """[GT Bài 34] kich_thuoc = [p0, p1, ..., pn], ma trận i có cỡ p[i-1] x p[i].
    f[i][j] = min_k f[i][k] + f[k+1][j] + p[i-1] p[k] p[j]. Trả về (số phép nhân, cách đặt ngoặc)."""
    n = len(kich_thuoc) - 1
    if n < 1:
        raise ValueError("Cần ít nhất một ma trận")
    p = kich_thuoc
    f = [[0] * (n + 1) for _ in range(n + 1)]
    tach = [[0] * (n + 1) for _ in range(n + 1)]
    for do_dai in range(2, n + 1):
        for i in range(1, n - do_dai + 2):
            j = i + do_dai - 1
            f[i][j] = math.inf
            for k in range(i, j):
                c = f[i][k] + f[k + 1][j] + p[i - 1] * p[k] * p[j]
                if c < f[i][j]:
                    f[i][j], tach[i][j] = c, k

    def ngoac(i, j):
        return f"A{i}" if i == j else f"({ngoac(i, tach[i][j])} × {ngoac(tach[i][j] + 1, j)})"
    return f[1][n], ngoac(1, n)


def khoang_cach_chinh_sua(x, y):
    """[GT Bài 35, AN Ch.26] Levenshtein. Trả về (khoảng cách, dãy phép biến đổi, bảng f)."""
    m, n = len(x), len(y)
    f = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        f[i][0] = i
    for j in range(n + 1):
        f[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            f[i][j] = min(f[i - 1][j] + 1, f[i][j - 1] + 1, f[i - 1][j - 1] + (x[i - 1] != y[j - 1]))
    ops, i, j = [], m, n
    while i > 0 or j > 0:
        if i > 0 and j > 0 and f[i][j] == f[i - 1][j - 1] + (x[i - 1] != y[j - 1]):
            if x[i - 1] != y[j - 1]:
                ops.append(f"thay '{x[i - 1]}' → '{y[j - 1]}' (vị trí {i})")
            i, j = i - 1, j - 1
        elif i > 0 and f[i][j] == f[i - 1][j] + 1:
            ops.append(f"xoá '{x[i - 1]}' (vị trí {i})")
            i -= 1
        else:
            ops.append(f"chèn '{y[j - 1]}' (sau vị trí {i})")
            j -= 1
    return f[m][n], ops[::-1], f


# ==============================================================================
# 4.4 GIẢI MÃ MÔ HÌNH NGÔN NGỮ
# ==============================================================================

MO_HINH_2_TU = {
    "tôi": {"ăn": 0.55, "đi": 0.45},
    "ăn": {"cơm": 0.42, "sáng": 0.33, "tối": 0.25},
    "đi": {"học": 0.56, "làm": 0.24, "chơi": 0.20},
}


def kiem_tra_mo_hinh(mo_hinh):
    """[GT Bài 4.4.1] Mỗi hàng có tổng xác suất bằng 1."""
    return all(abs(sum(h.values()) - 1) < 1e-9 for h in mo_hinh.values())


def giai_ma_tham_lam(mo_hinh, bat_dau, buoc):
    """[GT 4.4.2] Trả về (câu, điểm)."""
    cau, diem = [bat_dau], 1.0
    for _ in range(buoc):
        tiep = mo_hinh.get(cau[-1])
        if not tiep:
            break
        w, p = max(tiep.items(), key=lambda t: t[1])
        cau.append(w)
        diem *= p
    return cau, diem


def giai_ma_chum(mo_hinh, bat_dau, buoc, k, chuan_hoa_do_dai=False):
    """[GT 4.4.3, Bài 41] Beam search giữ k câu tốt nhất mỗi bước.
    chuan_hoa_do_dai: so sánh log(điểm) / số từ sinh thêm. Trả về (câu, điểm)."""
    chum = [([bat_dau], 1.0)]
    hoan_tat = []
    for _ in range(buoc):
        mo_rong = []
        for cau, d in chum:
            tiep = mo_hinh.get(cau[-1])
            if not tiep:
                hoan_tat.append((cau, d))
                continue
            for w, p in tiep.items():
                mo_rong.append((cau + [w], d * p))
        if not mo_rong:
            break
        khoa = (lambda t: math.log(t[1]) / (len(t[0]) - 1)) if chuan_hoa_do_dai else (lambda t: t[1])
        mo_rong.sort(key=khoa, reverse=True)
        chum = mo_rong[:k]
    ung_vien = chum + hoan_tat
    khoa = (lambda t: math.log(t[1]) / max(1, len(t[0]) - 1)) if chuan_hoa_do_dai else (lambda t: t[1])
    return max(ung_vien, key=khoa)


def liet_ke_cau(mo_hinh, bat_dau, buoc):
    """[GT Bảng 4.3, Bài 24] Mọi câu dài buoc+1 từ và điểm, sắp giảm dần."""
    ds = [([bat_dau], 1.0)]
    for _ in range(buoc):
        ds = [(c + [w], d * p) for c, d in ds for w, p in mo_hinh.get(c[-1], {}).items()]
    return sorted(ds, key=lambda t: -t[1])


VITERBI_PI = {"N": 0.7, "V": 0.3}
VITERBI_A = {"N": {"N": 0.3, "V": 0.7}, "V": {"N": 0.6, "V": 0.4}}
VITERBI_B = {"N": {"tôi": 0.4, "ăn": 0.05, "cơm": 0.4}, "V": {"tôi": 0.1, "ăn": 0.5, "cơm": 0.02}}


def viterbi(cau, pi=VITERBI_PI, A=VITERBI_A, B=VITERBI_B, log=False, xs_toi_thieu=1e-12):
    """[GT 4.4.4, Bài 42] f[i][t] = max_s f[i-1][s]·A[s][t]·B[t][w_i].
    log=True: cộng lô-ga-rit để tránh tràn dưới. Từ lạ có xác suất phát xs_toi_thieu.
    Trả về (dãy nhãn, xác suất hoặc log xác suất, bảng f, bảng truy vết)."""
    nhan = list(pi)
    if not cau:
        return [], (0.0 if log else 1.0), [], []
    phat = lambda t, w: B[t].get(w, xs_toi_thieu)
    if log:
        lg = lambda x: math.log(x) if x > 0 else -math.inf
        f = [{t: lg(pi[t]) + lg(phat(t, cau[0])) for t in nhan}]
    else:
        f = [{t: pi[t] * phat(t, cau[0]) for t in nhan}]
    tu = [{t: None for t in nhan}]
    for i in range(1, len(cau)):
        f.append({}); tu.append({})
        for t in nhan:
            if log:
                gt, tot = max(((f[i - 1][s] + lg(A[s][t]), s) for s in nhan), key=lambda q: q[0])
                f[i][t] = gt + lg(phat(t, cau[i]))
            else:
                gt, tot = max(((f[i - 1][s] * A[s][t], s) for s in nhan), key=lambda q: q[0])
                f[i][t] = gt * phat(t, cau[i])
            tu[i][t] = tot
    cuoi = max(nhan, key=lambda t: f[-1][t])
    day = [cuoi]
    for i in range(len(cau) - 1, 0, -1):
        day.append(tu[i][day[-1]])
    return day[::-1], f[-1][cuoi], f, tu


def viterbi_vet_can(cau, pi=VITERBI_PI, A=VITERBI_A, B=VITERBI_B):
    """[GT Bài 25] Duyệt cả |T|^L dãy nhãn. Trả về list (dãy, xác suất) giảm dần."""
    kq = []
    for day in itertools.product(list(pi), repeat=len(cau)):
        p = pi[day[0]] * B[day[0]].get(cau[0], 0)
        for i in range(1, len(cau)):
            p *= A[day[i - 1]][day[i]] * B[day[i]].get(cau[i], 0)
        kq.append((list(day), p))
    return sorted(kq, key=lambda t: -t[1])


KHO_GAN_NHAN = [
    [("tôi", "N"), ("ăn", "V"), ("cơm", "N")],
    [("mẹ", "N"), ("nấu", "V"), ("cơm", "N")],
    [("em", "N"), ("đi", "V"), ("học", "V")],
    [("tôi", "N"), ("đọc", "V"), ("sách", "N")],
    [("bạn", "N"), ("ăn", "V"), ("phở", "N")],
    [("mẹ", "N"), ("đi", "V"), ("chợ", "N")],
    [("em", "N"), ("học", "V"), ("toán", "N")],
    [("tôi", "N"), ("thích", "V"), ("đọc", "V"), ("sách", "N")],
]


def huan_luyen_hmm(kho, lam_tron=1e-3):
    """[GT Bài 43] Ước lượng π, A, B bằng đếm tần suất (làm trơn cộng lam_tron)."""
    nhan = sorted({t for c in kho for _, t in c})
    tu = sorted({w for c in kho for w, _ in c})
    dem_pi = Counter(c[0][1] for c in kho)
    dem_a = defaultdict(Counter)
    dem_b = defaultdict(Counter)
    for c in kho:
        for i, (w, t) in enumerate(c):
            dem_b[t][w] += 1
            if i:
                dem_a[c[i - 1][1]][t] += 1
    pi = {t: (dem_pi[t] + lam_tron) / (len(kho) + lam_tron * len(nhan)) for t in nhan}
    A = {s: {t: (dem_a[s][t] + lam_tron) / (sum(dem_a[s].values()) + lam_tron * len(nhan)) for t in nhan} for s in nhan}
    B = {t: {w: (dem_b[t][w] + lam_tron) / (sum(dem_b[t].values()) + lam_tron * len(tu)) for w in tu} for t in nhan}
    return pi, A, B


# ==============================================================================
# DANH MỤC
# ==============================================================================

def _so_le(x):
    return f"{x:.6g}"


def _chay_tron(p):
    a = day_so(p, "a", "38 27 43 3 9 82 10", toi_da=5000)
    kq = sap_xep_tron(a)
    n = len(a)
    return {"so_luong": kq["so_sanh"], "cong_thuc": f"Số phép so sánh (n log₂n ≈ {round(n * math.log2(n)) if n > 1 else 0})",
            "ghi_chu": f"Số cặp nghịch thế (Bài 27): {dem_nghich_the(a)}",
            "bang": {"cot": ["Nửa trái", "Nửa phải", "Sau khi trộn"],
                     "hang": [[" ".join(map(str, x)), " ".join(map(str, y)), " ".join(map(str, z))] for x, y, z in kq["vet"][:80]]}}


def _chay_min_max(p):
    a = day_so(p, "a", "7 2 9 4 1 6 8 3", toi_da=5000, toi_thieu=1)
    nho, lon, ss = min_max_chia_de_tri(a)
    return {"so_luong": f"min = {nho}, max = {lon}", "cong_thuc": "Tìm đồng thời nhỏ nhất và lớn nhất",
            "bang": {"cot": ["Cách", "Số phép so sánh"],
                     "hang": [["Chia để trị", ss], ["Duyệt trực tiếp", 2 * len(a) - 2], ["Công thức 3n/2 − 2", 3 * len(a) / 2 - 2]]}}


def _chay_luy_thua_mod(p):
    a = so_nguyen(p, "a", 3, 0, 10 ** 18)
    n = so_nguyen(p, "n", 45, 0, 10 ** 18)
    M = so_nguyen(p, "M", 10 ** 9 + 7, 1, 10 ** 18)
    v, goi, vet = luy_thua_mod(a, n, M)
    return {"so_luong": v, "cong_thuc": f"{a}^{n} mod {M}",
            "ghi_chu": f"{goi} lời gọi đệ quy thay vì {max(0, n - 1)} phép nhân. Kiểm tra: pow() = {pow(a, n, M)}",
            "bang": {"cot": ["Lời gọi với n", f"Kết quả (mod {M})"], "hang": [[k, r] for k, r in vet]}}


def _chay_fib_ma_tran(p):
    n = so_nguyen(p, "n", 90, 0, 10 ** 6)
    M = so_nguyen(p, "M", 0, 0, 10 ** 18)
    v = fib_ma_tran(n, M or None)
    s = str(v)
    return {"so_luong": s if len(s) <= 60 else s[:25] + "…" + s[-25:], "cong_thuc": f"F({n})" + (f" mod {M}" if M else ""),
            "ghi_chu": f"{len(s)} chữ số; [[1,1],[1,0]]ⁿ cần O(log n) phép nhân ma trận 2×2.",
            "ket_qua": [s if len(s) <= 2000 else s[:1000] + " … " + s[-1000:]]}


def _chay_doi_tien(p):
    mg = day_so(p, "menh_gia", " ".join(map(str, MENH_GIA_VN)), toi_da=20, toi_thieu=1)
    S = so_nguyen(p, "S", 386000, 0, 2_000_000)
    if any(m <= 0 for m in mg):
        raise ValueError("Mệnh giá phải dương.")
    mg = list(dict.fromkeys(mg))
    g = math.gcd(*mg)
    if S // g * len(mg) > 3_000_000:
        raise ValueError(f"Bảng quy hoạch động cần {S // g * len(mg)} bước, quá nhiều để chạy trên web. Hãy giảm S.")
    tl, du = doi_tien_tham_lam(mg, S)
    # rút gọn theo ước chung để bảng quy hoạch động nhỏ lại
    qhd = doi_tien_qhd([m // g for m in mg], S // g) if S % g == 0 else None
    qhd = {m * g: c for m, c in qhd.items()} if qhd else None
    hang = [["Tham lam", sum(tl.values()) if du == 0 else f"không trả đủ (dư {du})",
             ", ".join(f"{c}×{m:,}" for m, c in sorted(tl.items(), reverse=True))],
            ["Quy hoạch động", sum(qhd.values()) if qhd else "không trả được",
             ", ".join(f"{c}×{m:,}" for m, c in sorted(qhd.items(), reverse=True)) if qhd else ""]]
    return {"so_luong": sum(qhd.values()) if qhd else "—", "cong_thuc": f"Số tờ ít nhất để trả {S:,}",
            "bang": {"cot": ["Cách", "Số tờ", "Chi tiết"], "hang": hang}}


def _doc_hoat_dong(raw):
    import re
    ds = [(int(a), int(b)) for a, b in re.findall(r"\(?\s*(-?\d+)\s*[,\s]\s*(-?\d+)\s*\)?", raw)]
    if not ds or len(ds) > 40:
        raise ValueError("Cần 1–40 hoạt động dạng (bắt đầu, kết thúc).")
    if any(s > f for s, f in ds):
        raise ValueError("Thời điểm bắt đầu phải ≤ kết thúc.")
    return ds


def _chay_hoat_dong(p):
    hd = _doc_hoat_dong(chuoi(p, "hd", " ".join(f"({s},{f})" for s, f in HOAT_DONG_MAU), 1000))
    kq = chon_hoat_dong(hd)
    hang = [["Kết thúc sớm nhất (đúng)", len(kq), " ".join(map(str, kq))]]
    for ten, tc in [("Bắt đầu sớm nhất", "bat_dau"), ("Ngắn nhất", "ngan_nhat"), ("Ít chồng lấn nhất", "it_chong_lan")]:
        r = chon_hoat_dong(hd, tc)
        hang.append([ten, len(r), " ".join(map(str, r))])
    if len(hd) <= 18:
        hang.append(["Vét cạn mọi tập con", chon_hoat_dong_vet_can(hd), ""])
    return {"so_luong": len(kq), "cong_thuc": "Số hoạt động nhiều nhất",
            "bang": {"cot": ["Tiêu chí", "Số hoạt động", "Các hoạt động"], "hang": hang}}


def _chay_huffman(p):
    s = chuoi(p, "van_ban", "cấu trúc dữ liệu và giải thuật là môn học nền tảng", 5000)
    if not s:
        raise ValueError("Văn bản rỗng.")
    ma, bit, goc = huffman(s)
    tan = Counter(s)
    return {"so_luong": f"{bit} bit", "cong_thuc": "Kích thước sau mã hoá Huffman",
            "ghi_chu": f"Văn bản gốc UTF-8: {goc} bit; tỉ lệ {bit / goc:.1%}.",
            "bang": {"cot": ["Ký tự", "Tần suất", "Mã"],
                     "hang": [[repr(c), tan[c], ma[c]] for c in sorted(ma, key=lambda c: (-tan[c], c))]}}


def _chay_lis(p):
    a = day_so(p, "a", "3 10 2 1 20 4 6 21 8", toi_da=2000)
    d, day, f = lis_n2(a)
    return {"so_luong": d, "cong_thuc": "Độ dài dãy con tăng dài nhất",
            "ghi_chu": f"Một dãy con: {day}. Bản O(n log n) (Bài 33): {lis_nlogn(a)}",
            "bang": {"cot": ["i"] + [str(i + 1) for i in range(min(len(a), 25))],
                     "hang": [["aᵢ"] + a[:25], ["f[i]"] + f[:25]]}}


def _doc_do_vat(raw):
    import re
    ds = [(int(a), int(b)) for a, b in re.findall(r"\(?\s*(\d+)\s*[,\s]\s*(\d+)\s*\)?", raw)]
    if not ds or len(ds) > 100 or any(w <= 0 for w, _ in ds):
        raise ValueError("Cần 1–100 đồ vật dạng (w, v) với w > 0.")
    return ds


def _chay_cai_tui_qhd(p):
    W = so_nguyen(p, "W", 10, 0, 100000)
    ds = _doc_do_vat(chuoi(p, "do_vat", "(5,10) (4,40) (6,30) (3,50)", 2000))
    v, chon, f = cai_tui_bang(W, ds)
    kq = {"so_luong": v, "cong_thuc": f"Giá trị lớn nhất, W = {W}",
          "ghi_chu": f"Chọn đồ vật {chon}; bản một chiều O(W): {cai_tui_mot_chieu(W, ds)}"}
    if W <= 30:
        kq["bang"] = {"cot": ["i \\ j"] + [str(j) for j in range(W + 1)], "hang": [[i] + r for i, r in enumerate(f)]}
    else:
        kq["ket_qua"] = [f"Đồ vật {i}: {ds[i - 1]}" for i in chon]
    return kq


def _chay_lcs(p):
    x = chuoi(p, "x", "ABCBDAB", 300)
    y = chuoi(p, "y", "BDCABA", 300)
    d, s, f = lcs(x, y)
    kq = {"so_luong": d, "cong_thuc": f"LCS({x}, {y})", "ghi_chu": f"Một xâu con chung dài nhất: '{s}'"}
    if len(x) <= 20 and len(y) <= 20:
        kq["bang"] = {"cot": ["", "∅"] + list(y), "hang": [[x[i - 1] if i else "∅"] + f[i] for i in range(len(x) + 1)]}
    else:
        kq["ket_qua"] = [s]
    return kq


def _doc_ma_tran(raw):
    hang = [[int(t) for t in r.replace(",", " ").split()] for r in raw.split(";") if r.strip()]
    if not hang or any(len(r) != len(hang[0]) for r in hang) or len(hang) > 30 or len(hang[0]) > 30:
        raise ValueError("Ma trận cần các hàng cùng độ dài, ngăn cách bằng ';' (tối đa 30×30).")
    return hang


def _chay_luoi(p):
    C = _doc_ma_tran(chuoi(p, "C", "1 3 1 2; 1 5 1 3; 4 2 1 1; 2 1 4 1", 3000))
    v, duong, f = duong_di_luoi(C)
    tren = set(duong)
    return {"so_luong": v, "cong_thuc": "Tổng chi phí nhỏ nhất (chỉ sang phải / xuống)",
            "luoi": {"kieu": "bang", "o": f, "dam": [[(i, j) in tren for j in range(len(C[0]))] for i in range(len(C))],
                     "tieu_de": "Bảng f (ô đậm: đường đi tối ưu)"}}


def _chay_nhan_ma_tran(p):
    kt = day_so(p, "p", "10 30 5 60", toi_da=40, toi_thieu=2)
    if any(v <= 0 for v in kt):
        raise ValueError("Kích thước phải dương.")
    c, ng = nhan_day_ma_tran(kt)
    return {"so_luong": c, "cong_thuc": "Số phép nhân vô hướng ít nhất", "ket_qua": [ng]}


def _chay_edit(p):
    x = chuoi(p, "x", "kitten", 200)
    y = chuoi(p, "y", "sitting", 200)
    d, ops, f = khoang_cach_chinh_sua(x, y)
    kq = {"so_luong": d, "cong_thuc": f"Khoảng cách chỉnh sửa '{x}' → '{y}'", "ket_qua": ops or ["Hai xâu giống nhau"]}
    if len(x) <= 15 and len(y) <= 15:
        kq["bang"] = {"cot": ["", "∅"] + list(y), "hang": [[x[i - 1] if i else "∅"] + f[i] for i in range(len(x) + 1)]}
    return kq


def _chay_chia_hai(p):
    a = day_so(p, "a", "3 1 4 2 2 1", toi_da=60)
    if any(v < 0 for v in a) or sum(a) > 100000:
        raise ValueError("Cần số không âm, tổng ≤ 100 000.")
    d, p1, p2 = chia_hai_phan(a)
    return {"so_luong": d, "cong_thuc": "Chênh lệch tổng nhỏ nhất",
            "ket_qua": [f"Phần 1: {p1} (tổng {sum(p1)})", f"Phần 2: {p2} (tổng {sum(p2)})"]}


def _chay_giai_ma(p):
    k = so_nguyen(p, "k", 2, 1, 6)
    tl, dtl = giai_ma_tham_lam(MO_HINH_2_TU, "tôi", 2)
    hang = [["Tham lam", " ".join(tl), _so_le(dtl)]]
    for kk in sorted({1, 2, 3, k}):
        c, d = giai_ma_chum(MO_HINH_2_TU, "tôi", 2, kk)
        hang.append([f"Chùm k = {kk}", " ".join(c), _so_le(d)])
    return {"so_luong": " ".join(giai_ma_chum(MO_HINH_2_TU, "tôi", 2, k)[0]), "cong_thuc": f"Câu trả về với chùm k = {k}",
            "bang": {"cot": ["Thuật toán", "Câu", "Điểm"], "hang": hang},
            "ket_qua": [f"{' '.join(c)}: {_so_le(d)}" for c, d in liet_ke_cau(MO_HINH_2_TU, "tôi", 2)]}


def _chay_viterbi(p):
    cau = chuoi(p, "cau", "tôi ăn cơm", 300).split()
    if not cau or len(cau) > 60:
        raise ValueError("Câu cần 1–60 từ.")
    day, xs, f, tu = viterbi(cau)
    day_log, lxs, _, _ = viterbi(cau, log=True)
    hang = [[f"f[i][{t}]"] + [_so_le(f[i][t]) for i in range(len(cau))] for t in VITERBI_PI]
    hang.append(["nhãn trước"] + ["—"] + [", ".join(f"{t}←{tu[i][t]}" for t in VITERBI_PI) for i in range(1, len(cau))])
    ghi = f"Bản lô-ga-rit cho cùng dãy nhãn: {'có' if day_log == day else 'không'} (log P = {lxs:.4f})."
    if len(cau) <= 10:
        vc = viterbi_vet_can(cau)
        ghi += f" Vét cạn {len(vc)} dãy nhãn, tốt nhất: {' '.join(vc[0][0])}."
    return {"so_luong": " ".join(f"{w}/{t}" for w, t in zip(cau, day)), "cong_thuc": f"Dãy nhãn tốt nhất, P = {_so_le(xs)}",
            "ghi_chu": ghi, "bang": {"cot": [""] + cau, "hang": hang}}


def _chay_hmm(p):
    cau = chuoi(p, "cau", "mẹ đọc sách", 300).split()
    if not cau or len(cau) > 30:
        raise ValueError("Câu cần 1–30 từ.")
    pi, A, B = huan_luyen_hmm(KHO_GAN_NHAN)
    day, xs, _, _ = viterbi(cau, pi, A, B)
    return {"so_luong": " ".join(f"{w}/{t}" for w, t in zip(cau, day)), "cong_thuc": "Gán nhãn bằng HMM học từ kho mẫu",
            "ghi_chu": f"Kho huấn luyện {len(KHO_GAN_NHAN)} câu; π = { {t: round(v, 3) for t, v in pi.items()} }",
            "ket_qua": [" ".join(f"{w}/{t}" for w, t in c) for c in KHO_GAN_NHAN]}


DANH_MUC = {
    "sap_xep_tron":  ("Sắp xếp trộn + đếm nghịch thế", "Chia để trị", "GT 4.1.2, Bài 17, 26–27; AN Ch.30", [("a", "Dãy số", "38 27 43 3 9 82 10")], _chay_tron),
    "min_max":       ("Tìm đồng thời min và max", "Chia để trị", "GT 4.1.3, Bài 18", [("a", "Dãy số", "7 2 9 4 1 6 8 3")], _chay_min_max),
    "luy_thua_mod":  ("Luỹ thừa nhanh aⁿ mod M", "Chia để trị", "GT 4.1.4, Ví dụ 4.2, Bài 19", [("a", "a", 3), ("n", "n", 45), ("M", "M", 10 ** 9 + 7)], _chay_luy_thua_mod),
    "fib_ma_tran":   ("Fibonacci bằng luỹ thừa ma trận", "Chia để trị", "GT Bài 28; AN Ch.52", [("n", "n (≤ 10⁶)", 90), ("M", "Modulo (0 = không)", 0)], _chay_fib_ma_tran),
    "doi_tien":      ("Đổi tiền: tham lam so với quy hoạch động", "Tham lam", "GT 4.2.2, Ví dụ 4.3–4.4, Bài 20, 30", [("menh_gia", "Mệnh giá", " ".join(map(str, MENH_GIA_VN))), ("S", "Số tiền S", 386000)], _chay_doi_tien),
    "hoat_dong":     ("Chọn hoạt động", "Tham lam", "GT 4.2.3, Ví dụ 4.5, Bài 4.2, 29", [("hd", "Hoạt động (s,f)", " ".join(f"({s},{f})" for s, f in HOAT_DONG_MAU))], _chay_hoat_dong),
    "huffman":       ("Mã Huffman", "Tham lam", "GT Bài 38", [("van_ban", "Văn bản", "cấu trúc dữ liệu và giải thuật là môn học nền tảng")], _chay_huffman),
    "lis":           ("Dãy con tăng dài nhất", "Quy hoạch động", "GT 4.3.2.1, Ví dụ 4.7, Bài 21, 31, 33; AN Ch.48", [("a", "Dãy số", "3 10 2 1 20 4 6 21 8")], _chay_lis),
    "cai_tui_qhd":   ("Cái túi 0/1 (bảng quy hoạch động)", "Quy hoạch động", "GT 4.3.2.2, Ví dụ 4.8, Bài 22, 32; AN Ch.45", [("W", "Sức chứa W", 10), ("do_vat", "Đồ vật (w,v)", "(5,10) (4,40) (6,30) (3,50)")], _chay_cai_tui_qhd),
    "chia_hai":      ("Chia mảng hai phần chênh lệch ít nhất", "Quy hoạch động", "GT Bài 37", [("a", "Dãy số không âm", "3 1 4 2 2 1")], _chay_chia_hai),
    "lcs":           ("Xâu con chung dài nhất (LCS)", "Quy hoạch động", "GT 4.3.3.1, Ví dụ 4.9, Bài 23; AN Ch.47", [("x", "Xâu X", "ABCBDAB"), ("y", "Xâu Y", "BDCABA")], _chay_lcs),
    "luoi":          ("Đường đi tổng nhỏ nhất trên lưới", "Quy hoạch động", "GT 4.3.3.2, Hình 4.4", [("C", "Ma trận (hàng ngăn bởi ;)", "1 3 1 2; 1 5 1 3; 4 2 1 1; 2 1 4 1")], _chay_luoi),
    "nhan_ma_tran":  ("Nhân dãy ma trận", "Quy hoạch động", "GT Bài 34", [("p", "Kích thước p0 p1 … pn", "10 30 5 60")], _chay_nhan_ma_tran),
    "edit":          ("Khoảng cách chỉnh sửa", "Quy hoạch động", "GT Bài 35; AN Ch.26", [("x", "Xâu nguồn", "kitten"), ("y", "Xâu đích", "sitting")], _chay_edit),
    "giai_ma":       ("Giải mã tham lam / theo chùm", "Giải mã mô hình ngôn ngữ", "GT 4.4.1–4.4.3, Ví dụ 4.10, Bài 24, 39", [("k", "Độ rộng chùm k", 2)], _chay_giai_ma),
    "viterbi":       ("Thuật toán Viterbi", "Giải mã mô hình ngôn ngữ", "GT 4.4.4, Ví dụ 4.11, Bài 25, 42", [("cau", "Câu", "tôi ăn cơm")], _chay_viterbi),
    "hmm":           ("Huấn luyện HMM gán nhãn từ loại", "Giải mã mô hình ngôn ngữ", "GT Bài 43", [("cau", "Câu cần gán nhãn", "mẹ đọc sách")], _chay_hmm),
}
