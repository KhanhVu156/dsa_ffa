"""
CHƯƠNG 2 — SẮP XẾP VÀ TÌM KIẾM  [GT 2.1–2.8]

Các hàm sắp xếp KHÔNG sửa dãy vào; trả về dict:
    ket_qua (dãy đã sắp), so_sanh, doi_cho (hoặc di_chuyen), vet (lần vết từng bước).
Dãy dùng chung cho các ví dụ: (8, 3, 5, 1, 9, 2)  [GT 2.1.3].
"""

import bisect
import math
import random
import statistics
from collections import Counter

from ._chung import so_nguyen, day_so, chuoi

DAY_MAU = [8, 3, 5, 1, 9, 2]


# ==============================================================================
# 2.2 BỐN THUẬT TOÁN SẮP XẾP ĐƠN GIẢN
# ==============================================================================

def sap_xep_doi_cho(a, giam_dan=False):
    """[GT 2.2.1] So sánh a[i] với mọi a[j] phía sau, nhỏ hơn thì đổi chỗ ngay."""
    a = list(a)
    n, so_sanh, doi_cho, vet = len(a), 0, 0, []
    truoc = (lambda u, v: u > v) if giam_dan else (lambda u, v: u < v)
    for i in range(n - 1):
        doi_buoc = 0
        for j in range(i + 1, n):
            so_sanh += 1
            if truoc(a[j], a[i]):
                a[i], a[j] = a[j], a[i]
                doi_buoc += 1
        doi_cho += doi_buoc
        vet.append((i + 1, list(a), doi_buoc))
    return {"ket_qua": a, "so_sanh": so_sanh, "doi_cho": doi_cho, "vet": vet}


def sap_xep_lua_chon(a, giam_dan=False):
    """[GT 2.2.2] Vòng trong chỉ ghi nhớ vị trí nhỏ nhất, hết vòng mới đổi chỗ một lần."""
    a = list(a)
    n, so_sanh, doi_cho, vet = len(a), 0, 0, []
    truoc = (lambda u, v: u > v) if giam_dan else (lambda u, v: u < v)
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            so_sanh += 1
            if truoc(a[j], a[m]):
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            doi_cho += 1
        vet.append((i + 1, list(a), int(m != i)))
    return {"ket_qua": a, "so_sanh": so_sanh, "doi_cho": doi_cho, "vet": vet}


def sap_xep_chen(a, giam_dan=False):
    """[GT 2.2.3] Chèn a[i] vào đoạn đầu đã sắp, đẩy lùi các phần tử lớn hơn.
    Đếm mỗi lần kiểm tra a[j] > x là một phép so sánh (khi j >= 0)."""
    a = list(a)
    n, so_sanh, di_chuyen, vet = len(a), 0, 0, []
    sau = (lambda u, v: u < v) if giam_dan else (lambda u, v: u > v)
    for i in range(1, n):
        x, j, dc = a[i], i - 1, 0
        while j >= 0:
            so_sanh += 1
            if not sau(a[j], x):
                break
            a[j + 1] = a[j]
            dc += 1
            j -= 1
        a[j + 1] = x
        di_chuyen += dc
        vet.append((i + 1, list(a), dc))
    return {"ket_qua": a, "so_sanh": so_sanh, "doi_cho": di_chuyen, "vet": vet}


def sap_xep_noi_bot(a, giam_dan=False):
    """[GT 2.2.4] Duyệt từ cuối về đầu, đổi chỗ cặp kề sai thứ tự; lượt nào
    không đổi chỗ thì dừng sớm."""
    a = list(a)
    n, so_sanh, doi_cho, vet = len(a), 0, 0, []
    truoc = (lambda u, v: u > v) if giam_dan else (lambda u, v: u < v)
    for i in range(n - 1):
        doi = False
        for j in range(n - 1, i, -1):
            so_sanh += 1
            if truoc(a[j], a[j - 1]):
                a[j], a[j - 1] = a[j - 1], a[j]
                doi_cho += 1
                doi = True
        vet.append((i + 1, list(a), int(doi)))
        if not doi:
            break
    return {"ket_qua": a, "so_sanh": so_sanh, "doi_cho": doi_cho, "vet": vet}


# ==============================================================================
# 2.3 SẮP XẾP NHANH
# ==============================================================================

def phan_hoach_hoare(a, l, r, so_dem=None):
    """[GT 2.3.2] Phân hoạch hai con trỏ, chốt = a[(l+r)//2] (giá trị).
    Sửa a tại chỗ; trả về (i, j, chốt, danh sách thao tác)."""
    chot = a[(l + r) // 2]
    i, j = l, r
    thao_tac = []
    while i <= j:
        while True:
            if so_dem is not None:
                so_dem[0] += 1
            if not a[i] < chot:
                break
            i += 1
        while True:
            if so_dem is not None:
                so_dem[0] += 1
            if not a[j] > chot:
                break
            j -= 1
        if i <= j:
            if i < j:
                a[i], a[j] = a[j], a[i]
                thao_tac.append((i, j, list(a)))
            i += 1
            j -= 1
    return i, j, chot, thao_tac


def sap_xep_nhanh(a, chot_dau=False):
    """[GT 2.3.4] Sắp xếp nhanh. chot_dau=True [Bài 2.2]: lấy chốt a[l]
    (dãy đã sắp là trường hợp xấu nhất). Khử đệ quy bằng ngăn xếp tường minh để
    không tràn ngăn xếp Python. Trả về dict: ket_qua, so_sanh, vet (mức, đoạn,
    chốt, dãy sau phân hoạch), do_sau (độ sâu đệ quy lớn nhất)."""
    a = list(a)
    dem = [0]
    vet = []
    do_sau = 0
    ngan_xep = [(0, len(a) - 1, 0)] if a else []
    while ngan_xep:
        l, r, muc = ngan_xep.pop()
        if l >= r:
            continue
        do_sau = max(do_sau, muc + 1)
        if chot_dau:
            a[l], a[(l + r) // 2] = a[(l + r) // 2], a[l]   # đưa a[l] về giữa để dùng chung phép phân hoạch
        i, j, chot, _ = phan_hoach_hoare(a, l, r, dem)
        vet.append((muc, (l, r), chot, list(a)))
        # đẩy đoạn phải trước để xử lý đoạn trái trước (giống thứ tự đệ quy)
        ngan_xep.append((i, r, muc + 1))
        ngan_xep.append((l, j, muc + 1))
    return {"ket_qua": a, "so_sanh": dem[0], "vet": vet, "do_sau": do_sau}


# ==============================================================================
# 2.4 SẮP XẾP KIỂU CƠ SỐ
# ==============================================================================

def sap_xep_co_so(a):
    """[GT 2.4] Radix sort LSD cơ số 10 cho số nguyên không âm.
    Trả về dict: ket_qua, vet = [(hàng, {chữ số: [các số trong thùng]}, dãy sau lượt)]."""
    a = list(a)
    if any(v < 0 for v in a):
        raise ValueError("Sắp xếp cơ số cơ bản chỉ nhận số nguyên không âm.")
    vet = []
    if not a:
        return {"ket_qua": a, "vet": vet}
    exp, hang = 1, 1
    while max(a) // exp > 0:
        thung = {d: [] for d in range(10)}
        for v in a:                              # phân phối ổn định
            thung[(v // exp) % 10].append(v)
        a = [v for d in range(10) for v in thung[d]]
        vet.append((hang, {d: ds for d, ds in thung.items() if ds}, list(a)))
        exp *= 10
        hang += 1
    return {"ket_qua": a, "vet": vet}


def sap_xep_co_so_dem(a):
    """[GT 2.4.3] Bản cài đặt dùng sắp xếp đếm phân phối (cộng dồn, duyệt lùi)."""
    a = list(a)
    if not a:
        return a
    exp = 1
    while max(a) // exp > 0:
        dem = [0] * 10
        for v in a:
            dem[(v // exp) % 10] += 1
        for d in range(1, 10):
            dem[d] += dem[d - 1]
        tmp = [0] * len(a)
        for i in range(len(a) - 1, -1, -1):
            d = (a[i] // exp) % 10
            dem[d] -= 1
            tmp[dem[d]] = a[i]
        a = tmp
        exp *= 10
    return a


def sap_xep_co_so_co_am(a):
    """[GT Bài 30] Tách phần âm, sắp theo trị tuyệt đối, đảo ngược, ghép với phần không âm."""
    am = sap_xep_co_so_dem([-v for v in a if v < 0])
    duong = sap_xep_co_so_dem([v for v in a if v >= 0])
    return [-v for v in reversed(am)] + duong


# ==============================================================================
# 2.6 TÌM KIẾM
# ==============================================================================

DAY_TIM_KIEM = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]


def tim_tuyen_tinh(a, x):
    """[GT 2.6.1] Trả về (chỉ số hoặc -1, số phép so sánh)."""
    for i in range(len(a)):
        if a[i] == x:
            return i, i + 1
    return -1, len(a)


def tim_nhi_phan(a, x):
    """[GT 2.6.2] Trả về (chỉ số hoặc -1, số bước, vết [(l, r, giữa, kết luận)])."""
    l, r = 0, len(a) - 1
    vet = []
    while l <= r:
        giua = l + (r - l) // 2
        if a[giua] == x:
            vet.append((l, r, giua, f"a[{giua}] = {a[giua]}, tìm thấy"))
            return giua, len(vet), vet
        if a[giua] < x:
            vet.append((l, r, giua, f"a[{giua}] = {a[giua]} < {x}, đặt l = {giua + 1}"))
            l = giua + 1
        else:
            vet.append((l, r, giua, f"a[{giua}] = {a[giua]} > {x}, đặt r = {giua - 1}"))
            r = giua - 1
    return -1, len(vet), vet


def tim_noi_suy(a, x):
    """[GT 2.6.3] Ước lượng vị trí bằng nội suy tuyến tính. Trả về (chỉ số hoặc -1, số bước)."""
    l, r, buoc = 0, len(a) - 1, 0
    while l <= r and a[l] <= x <= a[r]:
        buoc += 1
        if a[l] == a[r]:
            return (l if a[l] == x else -1), buoc
        giua = l + (x - a[l]) * (r - l) // (a[r] - a[l])
        if a[giua] == x:
            return giua, buoc
        if a[giua] < x:
            l = giua + 1
        else:
            r = giua - 1
    return -1, buoc


def vi_tri_dau_cuoi(a, x):
    """[GT Bài 28] Vị trí xuất hiện đầu tiên / cuối cùng của x trong dãy đã sắp, O(log n)."""
    def can_duoi(chat):
        l, r = 0, len(a)
        while l < r:
            m = (l + r) // 2
            if a[m] < x or (not chat and a[m] == x):
                l = m + 1
            else:
                r = m
        return l
    dau, sau = can_duoi(True), can_duoi(False)
    if dau == sau:
        return -1, -1, 0
    return dau, sau - 1, sau - dau


def dem_nho_hon(a_da_sap, x):
    """[GT Bài 22] Số phần tử nhỏ hơn x (bisect_left), O(log n)."""
    return bisect.bisect_left(a_da_sap, x)


def can_bac_hai_nguyen(N):
    """[GT Bài 29] Tìm kiếm nhị phân trên miền giá trị: t nhỏ nhất với t² > N, trả về t - 1."""
    if N < 0:
        raise ValueError("N phải không âm")
    l, r = 0, N + 1           # f(t) = t*t > N đơn điệu tăng
    while l < r:
        m = (l + r) // 2
        if m * m > N:
            r = m
        else:
            l = m + 1
    return l - 1


# ==============================================================================
# BÀI TẬP LẬP TRÌNH 21–27
# ==============================================================================

def da_sap_xep(a):
    """[GT Bài 21] O(n)."""
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def tron_hai_day(a, b):
    """[GT Bài 23] Trộn hai dãy đã sắp trong O(n + m)."""
    i = j = 0
    kq = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            kq.append(a[i]); i += 1
        else:
            kq.append(b[j]); j += 1
    return kq + a[i:] + b[j:]


def phan_tu_nhieu_nhat_n2(a):
    """[GT Bài 24] O(n²). Hoà thì lấy giá trị nhỏ nhất."""
    tot, so_lan = None, 0
    for v in a:
        c = sum(1 for w in a if w == v)
        if c > so_lan or (c == so_lan and v < tot):
            tot, so_lan = v, c
    return tot, so_lan


def phan_tu_nhieu_nhat_sap_xep(a):
    """[GT Bài 24] Sắp xếp rồi đếm các đoạn bằng nhau liên tiếp, O(n log n)."""
    b = sorted(a)
    tot, so_lan, i = None, 0, 0
    while i < len(b):
        j = i
        while j < len(b) and b[j] == b[i]:
            j += 1
        if j - i > so_lan:
            tot, so_lan = b[i], j - i
        i = j
    return tot, so_lan


def hai_phan_tu_tong_s(a, s):
    """[GT Bài 25] Sắp xếp rồi hai con trỏ, O(n log n) tổng. Trả về cặp giá trị hoặc None."""
    b = sorted(a)
    i, j = 0, len(b) - 1
    while i < j:
        t = b[i] + b[j]
        if t == s:
            return b[i], b[j]
        if t < s:
            i += 1
        else:
            j -= 1
    return None


def hai_phan_tu_tong_s_nhi_phan(a, s):
    """[GT Bài 25] Sắp xếp + tìm nhị phân phần bù, O(n log n)."""
    b = sorted(a)
    for i, v in enumerate(b):
        k = bisect.bisect_left(b, s - v, i + 1)
        if k < len(b) and b[k] == s - v:
            return v, b[k]
    return None


def lon_thu_k_lua_chon(a, K):
    """[GT Bài 26] K lượt lựa chọn, O(nK)."""
    b = list(a)
    for i in range(K):
        m = max(range(i, len(b)), key=lambda t: b[t])
        b[i], b[m] = b[m], b[i]
    return b[K - 1]


def lon_thu_k_sap_xep(a, K):
    """[GT Bài 26] O(n log n)."""
    return sorted(a, reverse=True)[K - 1]


def lon_thu_k_quickselect(a, K, seed=0):
    """[GT Bài 26] Dựa trên phép phân hoạch của sắp xếp nhanh, O(n) trung bình."""
    rng = random.Random(seed)
    b = list(a)
    k = len(b) - K                     # vị trí trong dãy tăng dần
    l, r = 0, len(b) - 1
    while True:
        if l == r:
            return b[l]
        p = rng.randint(l, r)
        b[p], b[r] = b[r], b[p]
        chot, s = b[r], l
        for t in range(l, r):          # phân hoạch Lomuto
            if b[t] < chot:
                b[s], b[t] = b[t], b[s]
                s += 1
        b[s], b[r] = b[r], b[s]
        if s == k:
            return b[s]
        if s < k:
            l = s + 1
        else:
            r = s - 1


def sap_xep_sinh_vien(ds):
    """[GT Bài 27] ds: list (mã, tên, điểm). Điểm giảm dần, hoà thì tên tăng dần,
    so sánh cặp khoá trong MỘT lần sắp xếp chèn (ổn định)."""
    b = list(ds)

    def truoc(p, q):
        return (p[2] > q[2]) or (p[2] == q[2] and p[1] < q[1])

    for i in range(1, len(b)):
        x, j = b[i], i - 1
        while j >= 0 and truoc(x, b[j]):
            b[j + 1] = b[j]
            j -= 1
        b[j + 1] = x
    return b


# ==============================================================================
# 2.7 K LÁNG GIỀNG GẦN NHẤT VÀ TOP-K
# ==============================================================================

SINH_VIEN_HUAN_LUYEN = [
    (2, 300, "chưa đạt"), (3, 450, "chưa đạt"), (4, 600, "chưa đạt"), (15, 1800, "đạt"),
    (16, 2000, "đạt"), (18, 2400, "đạt"), (5, 2200, "chưa đạt"), (17, 700, "đạt"),
]


def chuan_hoa_min_max(X):
    """[GT 2.7.2] Trả về (Z, cmin, cmax); cột hằng số -> 0."""
    m = len(X[0])
    cmin = [min(r[j] for r in X) for j in range(m)]
    cmax = [max(r[j] for r in X) for j in range(m)]
    Z = [[0.0 if cmax[j] == cmin[j] else (r[j] - cmin[j]) / (cmax[j] - cmin[j]) for j in range(m)] for r in X]
    return Z, cmin, cmax


def chuan_hoa_z(X):
    """[GT Bài 32] x' = (x - μ) / σ (σ tổng thể). Trả về (Z, mu, sigma)."""
    m = len(X[0])
    mu = [statistics.fmean(r[j] for r in X) for j in range(m)]
    sigma = [statistics.pstdev([r[j] for r in X]) for j in range(m)]
    Z = [[0.0 if sigma[j] == 0 else (r[j] - mu[j]) / sigma[j] for j in range(m)] for r in X]
    return Z, mu, sigma


def k_lang_gieng(du_lieu, mau_moi, k, chuan_hoa="min_max", trong_so=False, eps=1e-9):
    """[GT 2.7.3, Bài 2.5, 32, 33] du_lieu: list (đặc trưng..., nhãn).
    chuan_hoa: None | 'min_max' | 'z'; trong_so: phiếu 1/(d + eps).
    Trả về (nhãn dự đoán, [(chỉ số mẫu từ 1, nhãn, khoảng cách)] sắp tăng dần)."""
    X = [list(r[:-1]) for r in du_lieu]
    y = [r[-1] for r in du_lieu]
    z_moi = list(mau_moi)
    if chuan_hoa == "min_max":
        X, cmin, cmax = chuan_hoa_min_max(X)
        z_moi = [0.0 if cmax[j] == cmin[j] else (v - cmin[j]) / (cmax[j] - cmin[j]) for j, v in enumerate(z_moi)]
    elif chuan_hoa == "z":
        X, mu, sg = chuan_hoa_z(X)
        z_moi = [0.0 if sg[j] == 0 else (v - mu[j]) / sg[j] for j, v in enumerate(z_moi)]
    d = sorted(((math.dist(X[i], z_moi), i) for i in range(len(X))))
    xep_hang = [(i + 1, y[i], kc) for kc, i in d]
    phieu = Counter()
    for _, nhan, kc in xep_hang[:k]:
        phieu[nhan] += 1 / (kc + eps) if trong_so else 1
    return phieu.most_common(1)[0][0], xep_hang


def top_k_lua_chon(diem, K):
    """[GT 2.7.4] K lượt sắp xếp lựa chọn (giảm dần), O(nK). Trả về (top K, số so sánh)."""
    a = list(diem)
    so_sanh = 0
    for i in range(min(K, len(a))):
        m = i
        for j in range(i + 1, len(a)):
            so_sanh += 1
            if a[j] > a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a[:K], so_sanh


def top_k_sap_xep(diem, K):
    """[GT 2.7.4] Sắp xếp toàn bộ rồi lấy K phần tử đầu, O(n log n)."""
    return sorted(diem, reverse=True)[:K]


# ==============================================================================
# DANH MỤC
# ==============================================================================

_SAP_XEP_DON_GIAN = [
    ("Đổi chỗ", sap_xep_doi_cho, "O(n²)", "O(n²)", "không"),
    ("Lựa chọn", sap_xep_lua_chon, "O(n²)", "O(n²)", "không"),
    ("Chèn", sap_xep_chen, "O(n)", "O(n²)", "có"),
    ("Nổi bọt", sap_xep_noi_bot, "O(n)", "O(n²)", "có"),
]


def _chay_bon_thuat_toan(p):
    a = day_so(p, "a", "8 3 5 1 9 2", toi_da=2000)
    giam = so_nguyen(p, "giam_dan", 0, 0, 1) == 1
    hang = []
    for ten, ham, tot, xau, on_dinh in _SAP_XEP_DON_GIAN:
        kq = ham(a, giam)
        hang.append([ten, kq["so_sanh"], kq["doi_cho"], tot, xau, on_dinh])
    kq_chen = sap_xep_chen(a, giam)["ket_qua"]
    return {"so_luong": " ".join(map(str, kq_chen)) if len(a) <= 30 else f"{len(a)} phần tử",
            "cong_thuc": "Dãy sau khi sắp xếp " + ("giảm dần" if giam else "tăng dần"),
            "ghi_chu": "Cột 'đổi chỗ' của thuật toán chèn là số phép di chuyển.",
            "bang": {"cot": ["Thuật toán", "So sánh", "Đổi chỗ", "Tốt nhất", "Xấu nhất", "Ổn định"], "hang": hang}}


def _tao_chay_lan_vet(ham, ten_cot):
    def chay(p):
        a = day_so(p, "a", "8 3 5 1 9 2", toi_da=40)
        kq = ham(a)
        return {"so_luong": f"{kq['so_sanh']} so sánh, {kq['doi_cho']} {ten_cot.lower()}",
                "cong_thuc": f"Lần vết trên dãy {a}",
                "bang": {"cot": ["Bước", "Dãy sau bước", ten_cot],
                         "hang": [[b, " ".join(map(str, d)), c] for b, d, c in kq["vet"]]}}
    return chay


def _chay_nhanh(p):
    a = day_so(p, "a", "6 1 7 5 3 8 2 4", toi_da=3000)
    giua = sap_xep_nhanh(a)
    dau = sap_xep_nhanh(a, chot_dau=True)
    hang = [[m, f"[{l}..{r}]", c, " ".join(map(str, d)) if len(d) <= 30 else "…"] for m, (l, r), c, d in giua["vet"][:60]]
    return {"so_luong": giua["so_sanh"], "cong_thuc": "Số phép so sánh (chốt ở giữa đoạn)",
            "ghi_chu": f"Chốt đầu đoạn (Bài 2.2): {dau['so_sanh']} so sánh, độ sâu đệ quy {dau['do_sau']}"
                       f" — chốt ở giữa: độ sâu {giua['do_sau']}.",
            "bang": {"cot": ["Mức", "Đoạn", "Chốt", "Dãy sau phân hoạch"], "hang": hang}}


def _chay_co_so(p):
    a = day_so(p, "a", "329 457 657 839 436 720 355", toi_da=500)
    if any(v < 0 for v in a):
        kq = sap_xep_co_so_co_am(a)
        return {"so_luong": " ".join(map(str, kq)), "cong_thuc": "Sắp xếp cơ số có số âm (Bài 30)", "ket_qua": kq}
    kq = sap_xep_co_so(a)
    hang = [[f"Lượt {h}", "; ".join(f"thùng {d}: {', '.join(map(str, ds))}" for d, ds in t.items()), ", ".join(map(str, sau))]
            for h, t, sau in kq["vet"]]
    return {"so_luong": " ".join(map(str, kq["ket_qua"])), "cong_thuc": "Dãy sau khi sắp xếp cơ số",
            "bang": {"cot": ["Lượt", "Các thùng", "Nối lại"], "hang": hang}}


def _chay_tim_kiem(p):
    a = day_so(p, "a", " ".join(map(str, DAY_TIM_KIEM)), toi_da=5000, toi_thieu=1)
    x = so_nguyen(p, "x", 23, -10 ** 12, 10 ** 12)
    if not da_sap_xep(a):
        raise ValueError("Tìm kiếm nhị phân và nội suy cần dãy đã sắp xếp tăng dần.")
    i_tt, ss = tim_tuyen_tinh(a, x)
    i_np, b_np, vet = tim_nhi_phan(a, x)
    i_ns, b_ns = tim_noi_suy(a, x)
    return {"so_luong": i_np, "cong_thuc": f"Chỉ số của x = {x} (tính từ 0, −1 nếu không có)",
            "bang": {"cot": ["Thuật toán", "Kết quả", "Số bước / so sánh"],
                     "hang": [["Tuyến tính", i_tt, ss], ["Nhị phân", i_np, b_np], ["Nội suy", i_ns, b_ns]]},
            "ket_qua": [f"Bước {t + 1}: l={l}, r={r}, giữa={g} — {kl}" for t, (l, r, g, kl) in enumerate(vet)]}


def _chay_knn(p):
    x1 = so_nguyen(p, "so_bai", 14, 0, 100)
    x2 = so_nguyen(p, "so_phut", 800, 0, 100000)
    k = so_nguyen(p, "k", 3, 1, 8)
    tho, xh_tho = k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (x1, x2), k, chuan_hoa=None)
    mm, xh_mm = k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (x1, x2), k)
    z, _ = k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (x1, x2), k, chuan_hoa="z")
    w, _ = k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (x1, x2), k, trong_so=True)
    kc_mm = {i: kc for i, _, kc in xh_mm}
    hang_mm = {i: h + 1 for h, (i, _, _) in enumerate(xh_mm)}
    hang = [[i, nhan, f"{kc:.3f}", h + 1, f"{kc_mm[i]:.4f}", hang_mm[i]] for h, (i, nhan, kc) in enumerate(xh_tho)]
    return {"so_luong": mm, "cong_thuc": f"Dự đoán với k = {k} sau chuẩn hoá min-max",
            "ghi_chu": f"Dữ liệu thô: {tho} · chuẩn hoá z-score (Bài 32): {z} · phiếu có trọng số 1/d (Bài 33): {w}",
            "bang": {"cot": ["Mẫu", "Nhãn", "KC thô", "Hạng", "KC chuẩn hoá", "Hạng"], "hang": hang}}


def _chay_top_k(p):
    n = so_nguyen(p, "n", 100000, 1, 200000)
    K = so_nguyen(p, "K", 5, 1, 50)
    rng = random.Random(so_nguyen(p, "seed", 1, 0, 10 ** 9))
    diem = [rng.randint(0, 10 ** 6) for _ in range(n)]
    top, ss = top_k_lua_chon(diem, K)
    assert top == top_k_sap_xep(diem, K)
    return {"so_luong": ss, "cong_thuc": f"Số so sánh của {K} lượt lựa chọn trên n = {n}",
            "ghi_chu": f"Sắp xếp toàn bộ cần khoảng n·log₂n ≈ {round(n * math.log2(max(n, 2))):,} so sánh.",
            "ket_qua": top}


def _chay_bai_tap(p):
    a = day_so(p, "a", "5 3 8 3 1 9 3 8", toi_da=2000, toi_thieu=1)
    x = so_nguyen(p, "x", 11, -10 ** 9, 10 ** 9)
    K = so_nguyen(p, "K", 2, 1, len(a))
    b = sorted(a)
    dau, cuoi, so_lan = vi_tri_dau_cuoi(b, x)
    cap = hai_phan_tu_tong_s(a, x)
    return {"so_luong": lon_thu_k_quickselect(a, K), "cong_thuc": f"Phần tử lớn thứ K = {K}",
            "bang": {"cot": ["Bài", "Yêu cầu", "Kết quả"], "hang": [
                ["21", "Dãy đã sắp xếp?", "Có" if da_sap_xep(a) else "Không"],
                ["22", f"Số phần tử < {x}", dem_nho_hon(b, x)],
                ["24", "Phần tử xuất hiện nhiều nhất (giá trị, số lần)", phan_tu_nhieu_nhat_sap_xep(a)],
                ["25", f"Hai phần tử có tổng {x}", cap if cap else "Không có"],
                ["26", f"Lớn thứ {K}: O(nK) / O(n log n) / quickselect",
                 f"{lon_thu_k_lua_chon(a, K)} / {lon_thu_k_sap_xep(a, K)} / {lon_thu_k_quickselect(a, K)}"],
                ["28", f"Vị trí đầu/cuối của {x} trong dãy đã sắp", f"{dau} / {cuoi} ({so_lan} lần)"],
                ["29", f"⌊√|{x}|⌋ bằng tìm nhị phân", can_bac_hai_nguyen(abs(x))],
            ]}}


def _chay_tron(p):
    a = sorted(day_so(p, "a", "1 4 9 12", toi_da=1000))
    b = sorted(day_so(p, "b", "2 3 10 15 20", toi_da=1000))
    kq = tron_hai_day(a, b)
    return {"so_luong": len(kq), "cong_thuc": "Trộn hai dãy đã sắp, O(n + m)", "ket_qua": kq}


def _chay_sinh_vien(p):
    raw = chuoi(p, "ds", "SV1 An 8; SV2 Bình 9; SV3 Chi 8; SV4 Dũng 7.5; SV5 Anh 8", 3000)
    ds = []
    for muc in raw.split(";"):
        t = muc.split()
        if not t:
            continue
        if len(t) < 3:
            raise ValueError(f"Mục '{muc.strip()}' cần dạng 'mã tên điểm'.")
        try:
            ds.append((t[0], " ".join(t[1:-1]), float(t[-1])))
        except ValueError:
            raise ValueError(f"Điểm của '{muc.strip()}' không hợp lệ.")
    kq = sap_xep_sinh_vien(ds)
    return {"so_luong": len(kq), "cong_thuc": "Điểm giảm dần, hoà điểm thì tên tăng dần",
            "bang": {"cot": ["Hạng", "Mã", "Tên", "Điểm"], "hang": [[i + 1, m, t, d] for i, (m, t, d) in enumerate(kq)]}}


DANH_MUC = {
    "bon_sap_xep":   ("So sánh 4 thuật toán sắp xếp đơn giản", "Sắp xếp đơn giản", "GT 2.2, Bảng 2.5, Bài 2.1, 20",
                      [("a", "Dãy số", "8 3 5 1 9 2"), ("giam_dan", "Giảm dần? (0/1)", 0)], _chay_bon_thuat_toan),
    "doi_cho":       ("Sắp xếp kiểu đổi chỗ", "Sắp xếp đơn giản", "GT 2.2.1, Bảng 2.1", [("a", "Dãy số (≤ 40)", "8 3 5 1 9 2")], _tao_chay_lan_vet(sap_xep_doi_cho, "Đổi chỗ")),
    "lua_chon":      ("Sắp xếp kiểu lựa chọn", "Sắp xếp đơn giản", "GT 2.2.2, Bảng 2.2", [("a", "Dãy số (≤ 40)", "8 3 5 1 9 2")], _tao_chay_lan_vet(sap_xep_lua_chon, "Đổi chỗ")),
    "chen":          ("Sắp xếp chèn trực tiếp", "Sắp xếp đơn giản", "GT 2.2.3, Bảng 2.3", [("a", "Dãy số (≤ 40)", "8 3 5 1 9 2")], _tao_chay_lan_vet(sap_xep_chen, "Di chuyển")),
    "noi_bot":       ("Sắp xếp nổi bọt", "Sắp xếp đơn giản", "GT 2.2.4, Bảng 2.4", [("a", "Dãy số (≤ 40)", "8 3 5 1 9 2")], _tao_chay_lan_vet(sap_xep_noi_bot, "Có đổi chỗ")),
    "nhanh":         ("Sắp xếp nhanh (QuickSort)", "Sắp xếp nhanh & cơ số", "GT 2.3, Bảng 2.7, Bài 2.2", [("a", "Dãy số", "6 1 7 5 3 8 2 4")], _chay_nhanh),
    "co_so":         ("Sắp xếp kiểu cơ số (Radix)", "Sắp xếp nhanh & cơ số", "GT 2.4, Ví dụ 2.2, Bài 30", [("a", "Dãy số", "329 457 657 839 436 720 355")], _chay_co_so),
    "tim_kiem":      ("Tìm kiếm tuyến tính / nhị phân / nội suy", "Tìm kiếm", "GT 2.6, Bảng 2.9", [("a", "Dãy đã sắp", " ".join(map(str, DAY_TIM_KIEM))), ("x", "Giá trị x", 23)], _chay_tim_kiem),
    "bai_tap_ch2":   ("Bài tập 21–29: tìm kiếm & phần tử thứ K", "Tìm kiếm", "GT Bài 21–29", [("a", "Dãy số", "5 3 8 3 1 9 3 8"), ("x", "x / S", 11), ("K", "K", 2)], _chay_bai_tap),
    "tron_day":      ("Trộn hai dãy đã sắp", "Tìm kiếm", "GT Bài 23", [("a", "Dãy A", "1 4 9 12"), ("b", "Dãy B", "2 3 10 15 20")], _chay_tron),
    "sinh_vien":     ("Sắp xếp sinh viên theo cặp khoá", "Tìm kiếm", "GT Bài 27", [("ds", "Danh sách (mã tên điểm; ...)", "SV1 An 8; SV2 Bình 9; SV3 Chi 8; SV4 Dũng 7.5; SV5 Anh 8")], _chay_sinh_vien),
    "knn":           ("k láng giềng gần nhất + chuẩn hoá", "Ứng dụng AI", "GT 2.7, Bảng 2.12, Bài 2.5, 31–33", [("so_bai", "Số bài nộp", 14), ("so_phut", "Số phút", 800), ("k", "k", 3)], _chay_knn),
    "top_k":         ("Chọn K mục điểm cao nhất", "Ứng dụng AI", "GT 2.7.4, Bài 35", [("n", "n", 100000), ("K", "K", 5), ("seed", "Seed", 1)], _chay_top_k),
}
