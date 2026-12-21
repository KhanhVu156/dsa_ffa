"""
CHƯƠNG 1 — THUẬT TOÁN CƠ BẢN VÀ ĐỘ PHỨC TẠP  [GT 1.2–1.6, AN Ch.1]

Mỗi hàm trả về kèm biến đếm số phép toán / số lời gọi để sinh viên đối chiếu
số liệu thực tế với phân tích độ phức tạp lý thuyết.
"""

import bisect
import random

from ._chung import so_nguyen, day_so


# ==============================================================================
# 1.2 THUẬT TOÁN EUCLID, TÌM MAX, THAO TÁC MẢNG
# ==============================================================================

def ucln(a, b):
    """[GT 1.2.4, Bài 16] Euclid: (a, b) -> (b, a mod b) đến khi b = 0.
    Trả về (ước chung lớn nhất, số vòng lặp, bảng lần vết [(a, b, a mod b)])."""
    a, b = abs(a), abs(b)
    vet = []
    while b != 0:
        vet.append((a, b, a % b))
        a, b = b, a % b
    return a, len(vet), vet


def tim_max(a):
    """[GT 1.2] TÌM-MAX: duyệt một lượt, giữ giá trị lớn nhất. Trả về (max, chỉ số)."""
    if not a:
        raise ValueError("Mảng rỗng")
    best, vi_tri = a[0], 0
    for i in range(1, len(a)):
        if a[i] > best:
            best, vi_tri = a[i], i
    return best, vi_tri


def tim_min(a):
    """[GT Bài 14]"""
    if not a:
        raise ValueError("Mảng rỗng")
    best = a[0]
    for v in a[1:]:
        if v < best:
            best = v
    return best


def dem_am(a):
    """[GT Bài 14] Đếm số phần tử âm."""
    dem = 0
    for v in a:
        if v < 0:
            dem += 1
    return dem


def dao_nguoc_tai_cho(a):
    """[GT Bài 15] Đảo ngược mảng tại chỗ bằng hai con trỏ, không dùng mảng phụ."""
    i, j = 0, len(a) - 1
    while i < j:
        a[i], a[j] = a[j], a[i]
        i += 1
        j -= 1
    return a


def fizz_buzz(n):
    """[GT Bài 13, AN 1.2] In 1..n; số chia hết cho 3 -> Fizz, cho 5 -> Buzz, cả hai -> FizzBuzz."""
    kq = []
    for i in range(1, n + 1):
        s = ("Fizz" if i % 3 == 0 else "") + ("Buzz" if i % 5 == 0 else "")
        kq.append(s or str(i))
    return kq


# ==============================================================================
# 1.4.1 KIỂM TRA SỐ NGUYÊN TỐ  [Bài 18]
# ==============================================================================

def la_nguyen_to(n):
    """[GT 1.4.1] Thử các ước lẻ d với d*d <= n: O(sqrt n). Trả về (kết quả, số phép chia)."""
    if n < 2:
        return False, 0
    if n % 2 == 0:
        return n == 2, 1
    so_phep_chia = 1
    d = 3
    while d * d <= n:
        so_phep_chia += 1
        if n % d == 0:
            return False, so_phep_chia
        d += 2
    return True, so_phep_chia


def la_nguyen_to_ngay_tho(n):
    """[GT Bài 18] Thử mọi ước từ 2 đến n-1: O(n). Trả về (kết quả, số phép chia)."""
    if n < 2:
        return False, 0
    so_phep_chia = 0
    for d in range(2, n):
        so_phep_chia += 1
        if n % d == 0:
            return False, so_phep_chia
    return True, so_phep_chia


# ==============================================================================
# 1.4.2 ĐOẠN CON LIÊN TIẾP CÓ TỔNG LỚN NHẤT  [Bài 17]
# ==============================================================================

def doan_con_cach1(a):
    """O(n^3): mọi cặp (i, j), cộng lại từ đầu. Trả về (tổng, số phép cộng)."""
    n, best, dem = len(a), a[0], 0
    for i in range(n):
        for j in range(i, n):
            s = 0
            for k in range(i, j + 1):
                s += a[k]
                dem += 1
            best = max(best, s)
    return best, dem


def doan_con_cach2(a):
    """O(n^2): cộng dồn khi mở rộng đoạn sang phải."""
    n, best, dem = len(a), a[0], 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += a[j]
            dem += 1
            best = max(best, s)
    return best, dem


def kadane(a):
    """O(n): cur = tổng lớn nhất của đoạn kết thúc tại i.
    Trả về (tổng, số phép cộng, (đầu, cuối)) — chỉ số tính từ 0."""
    best = cur = a[0]
    dau = dau_best = cuoi_best = 0
    dem = 0
    for i in range(1, len(a)):
        dem += 1
        if cur + a[i] < a[i]:
            cur, dau = a[i], i
        else:
            cur += a[i]
        if cur > best:
            best, dau_best, cuoi_best = cur, dau, i
    return best, dem, (dau_best, cuoi_best)


# ==============================================================================
# 1.4.3 DÃY FIBONACCI  [Bài 19]
# ==============================================================================

def fib_de_quy(n):
    """Đệ quy thuần, O(1.618^n). Trả về (F_n, số lời gọi = 2F_n - 1)."""
    so_loi_goi = 0

    def fib(m):
        nonlocal so_loi_goi
        so_loi_goi += 1
        if m <= 2:
            return 1
        return fib(m - 1) + fib(m - 2)

    return fib(n), so_loi_goi


def fib_ghi_nho(n):
    """Đệ quy có ghi nhớ (memoization), O(n). Trả về (F_n, số lời gọi)."""
    bo_nho = {}
    so_loi_goi = 0

    def fib(m):
        nonlocal so_loi_goi
        so_loi_goi += 1
        if m <= 2:
            return 1
        if m not in bo_nho:
            bo_nho[m] = fib(m - 1) + fib(m - 2)
        return bo_nho[m]

    return fib(n), so_loi_goi


def fib_lap(n):
    """Vòng lặp chỉ giữ hai giá trị gần nhất: O(n) thời gian, O(1) bộ nhớ."""
    if n <= 2:
        return 1
    a, b = 1, 1
    for _ in range(3, n + 1):
        a, b = b, a + b
    return b


# ==============================================================================
# BÀI 20, 21: TÌM KIẾM TUẦN TỰ, ĐẾM CẶP CÓ TỔNG X
# ==============================================================================

def tim_kiem_tuan_tu(a, x):
    """Trả về (chỉ số hoặc -1, số phép so sánh)."""
    for i, v in enumerate(a):
        if v == x:
            return i, i + 1
    return -1, len(a)


def so_sanh_trung_binh_tuan_tu(n=1000, so_lan=10000, seed=0):
    """[GT Bài 20] Số phép so sánh trung bình khi x luôn có trong mảng, vị trí
    ngẫu nhiên đều. Lý thuyết: (n + 1) / 2."""
    rng = random.Random(seed)
    a = list(range(n))
    rng.shuffle(a)
    tong = sum(tim_kiem_tuan_tu(a, rng.randrange(n))[1] for _ in range(so_lan))
    return tong / so_lan


def dem_cap_n2(a, x):
    """[GT Bài 21] O(n^2): duyệt mọi cặp i < j."""
    n = len(a)
    return sum(1 for i in range(n) for j in range(i + 1, n) if a[i] + a[j] == x)


def dem_cap_nlogn(a, x):
    """[GT Bài 21] O(n log n): sắp xếp rồi tìm kiếm nhị phân phần bù cho từng phần tử."""
    b = sorted(a)
    dem = 0
    for i, v in enumerate(b):
        # đếm các j > i có b[j] == x - v
        lo = bisect.bisect_left(b, x - v, i + 1)
        hi = bisect.bisect_right(b, x - v, i + 1)
        dem += hi - lo
    return dem


def dem_cap_bam(a, x):
    """[GT Bài 21] O(n) trung bình: bảng băm đếm số lần đã gặp mỗi giá trị."""
    da_gap = {}
    dem = 0
    for v in a:
        dem += da_gap.get(x - v, 0)
        da_gap[v] = da_gap.get(v, 0) + 1
    return dem


# ==============================================================================
# 1.5 THUẬT TOÁN LÁNG GIỀNG GẦN NHẤT  [Bài 22–24]
# ==============================================================================

HOA_DIEN_VI = [
    (1.4, 0.2, "Setosa"), (1.3, 0.2, "Setosa"), (1.5, 0.2, "Setosa"),
    (4.7, 1.4, "Versicolor"), (4.5, 1.5, "Versicolor"), (4.9, 1.5, "Versicolor"),
    (6.0, 2.5, "Virginica"), (5.8, 2.2, "Virginica"), (6.3, 1.8, "Virginica"),
]


def khoang_cach(p, q):
    """[GT Bài 23] Khoảng cách Euclid với số chiều tuỳ ý."""
    return sum((x - y) ** 2 for x, y in zip(p, q)) ** 0.5


def phan_loai_1nn(mau_moi, du_lieu):
    """[GT 1.5.2, Bài 22, 24] du_lieu: list (đặc trưng..., nhãn).
    Trả về (nhãn, khoảng cách tới láng giềng gần nhất, số phép toán ~ n*d)."""
    kc_nho_nhat, ket_qua, so_phep_toan = float("inf"), None, 0
    for mau in du_lieu:
        dac_trung, nhan = mau[:-1], mau[-1]
        so_phep_toan += len(dac_trung)
        kc = khoang_cach(mau_moi, dac_trung)
        if kc < kc_nho_nhat:
            kc_nho_nhat, ket_qua = kc, nhan
    return ket_qua, kc_nho_nhat, so_phep_toan


# ==============================================================================
# DANH MỤC
# ==============================================================================

def _chay_euclid(p):
    a = so_nguyen(p, "a", 48, 0, 10 ** 18)
    b = so_nguyen(p, "b", 18, 0, 10 ** 18)
    g, vong, vet = ucln(a, b)
    return {"so_luong": g, "cong_thuc": f"UCLN({a}, {b})",
            "ghi_chu": f"{vong} vòng lặp. Cặp Fibonacci liên tiếp (ví dụ 89, 55) là trường hợp nhiều vòng nhất.",
            "bang": {"cot": ["Vòng", "a", "b", "a mod b"],
                     "hang": [[i + 1, x, y, r] for i, (x, y, r) in enumerate(vet)]}}


def _chay_mang(p):
    a = day_so(p, "a", "3 -1 7 0 -5 9 2", toi_da=1000, toi_thieu=1)
    mx, i = tim_max(a)
    return {"so_luong": mx, "cong_thuc": "Giá trị lớn nhất (TÌM-MAX)",
            "bang": {"cot": ["Thao tác", "Kết quả"],
                     "hang": [["TÌM-MAX", f"{mx} tại chỉ số {i}"], ["tim_min", tim_min(a)],
                              ["dem_am", dem_am(a)], ["Đảo ngược tại chỗ", " ".join(map(str, dao_nguoc_tai_cho(list(a))))]]}}


def _chay_fizzbuzz(p):
    n = so_nguyen(p, "n", 30, 1, 1000)
    kq = fizz_buzz(n)
    return {"so_luong": sum(1 for s in kq if not s.isdigit()), "cong_thuc": f"Số từ Fizz/Buzz trong 1..{n}", "ket_qua": kq}


def _chay_nguyen_to(p):
    n = so_nguyen(p, "n", 1_000_000_007, 0, 10 ** 13)
    kq, chia = la_nguyen_to(n)
    hang = [["Thử tới √n (1.4.1)", "Có" if kq else "Không", chia]]
    if n <= 2 * 10 ** 7:
        kq2, chia2 = la_nguyen_to_ngay_tho(n)
        hang.append(["Thử mọi ước tới n−1", "Có" if kq2 else "Không", chia2])
    else:
        hang.append(["Thử mọi ước tới n−1", "—", f"≈ {n - 2} (quá lớn, không chạy)"])
    return {"so_luong": "Nguyên tố" if kq else "Không nguyên tố", "cong_thuc": f"n = {n}",
            "bang": {"cot": ["Cách", "Nguyên tố?", "Số phép chia"], "hang": hang}}


def _chay_doan_con(p):
    a = day_so(p, "a", "-2 3 -1 4 -5 2", toi_da=400, toi_thieu=1)
    s1, d1 = doan_con_cach1(a)
    s2, d2 = doan_con_cach2(a)
    s3, d3, (i, j) = kadane(a)
    return {"so_luong": s3, "cong_thuc": "Tổng đoạn con liên tiếp lớn nhất",
            "ghi_chu": f"Đoạn tốt nhất: chỉ số {i + 1}..{j + 1} (tính từ 1) = {a[i:j + 1]}",
            "bang": {"cot": ["Cách", "Độ phức tạp", "Tổng", "Số phép cộng"],
                     "hang": [["Cách 1", "O(n³)", s1, d1], ["Cách 2", "O(n²)", s2, d2], ["Kadane", "O(n)", s3, d3]]}}


def _chay_fibonacci(p):
    n = so_nguyen(p, "n", 20, 1, 500)
    f_lap = fib_lap(n)
    hang = []
    if n <= 27:
        f, goi = fib_de_quy(n)
        hang.append(["Đệ quy thuần", "O(1.618ⁿ)", goi])
    else:
        hang.append(["Đệ quy thuần", "O(1.618ⁿ)", f"2F(n) − 1 = {2 * f_lap - 1} (không chạy)"])
    hang.append(["Ghi nhớ", "O(n)", fib_ghi_nho(min(n, 900))[1]])
    hang.append(["Vòng lặp", "O(n), bộ nhớ O(1)", f"{max(0, n - 2)} vòng"])
    return {"so_luong": f_lap, "cong_thuc": f"F({n})",
            "bang": {"cot": ["Cách", "Độ phức tạp", "Số lời gọi / vòng lặp"], "hang": hang}}


def _chay_tuan_tu(p):
    n = so_nguyen(p, "n", 1000, 1, 5000)
    lan = so_nguyen(p, "so_lan", 10000, 1, 20000)
    tb = so_sanh_trung_binh_tuan_tu(n, lan)
    return {"so_luong": round(tb, 2), "cong_thuc": "Số phép so sánh trung bình (thực nghiệm)",
            "ghi_chu": f"Lý thuyết (n + 1)/2 = {(n + 1) / 2}", "ket_qua": [f"Chênh lệch: {abs(tb - (n + 1) / 2):.2f}"]}


def _chay_dem_cap(p):
    a = day_so(p, "a", "1 5 7 -1 5 3 3", toi_da=2000)
    x = so_nguyen(p, "x", 6, -10 ** 9, 10 ** 9)
    return {"so_luong": dem_cap_bam(a, x), "cong_thuc": f"Số cặp i < j có a[i] + a[j] = {x}",
            "bang": {"cot": ["Cách", "Độ phức tạp", "Kết quả"],
                     "hang": [["Hai vòng lặp", "O(n²)", dem_cap_n2(a, x)],
                              ["Sắp xếp + tìm nhị phân", "O(n log n)", dem_cap_nlogn(a, x)],
                              ["Bảng băm", "O(n) trung bình", dem_cap_bam(a, x)]]}}


def _chay_1nn(p):
    dai = day_so(p, "dai", "4.8", toi_da=1, toi_thieu=1, kieu=float)[0]
    rong = day_so(p, "rong", "1.4", toi_da=1, toi_thieu=1, kieu=float)[0]
    nhan, kc, ops = phan_loai_1nn((dai, rong), HOA_DIEN_VI)
    return {"so_luong": nhan, "cong_thuc": f"Phân loại hoa ({dai}, {rong})",
            "ghi_chu": f"Khoảng cách tới láng giềng gần nhất: {kc:.3f} cm; số phép toán n·d = {ops}.",
            "bang": {"cot": ["Chiều dài", "Chiều rộng", "Loài", "Khoảng cách"],
                     "hang": [[d, r, l, round(khoang_cach((dai, rong), (d, r)), 3)] for d, r, l in HOA_DIEN_VI]}}


DANH_MUC = {
    "euclid":      ("Thuật toán Euclid (UCLN)", "Thuật toán cơ bản", "GT 1.2.4, Bài 16", [("a", "a", 48), ("b", "b", 18)], _chay_euclid),
    "mang_co_ban": ("TÌM-MAX, đếm âm, đảo ngược mảng", "Thuật toán cơ bản", "GT 1.2, Bài 14–15", [("a", "Dãy số", "3 -1 7 0 -5 9 2")], _chay_mang),
    "fizzbuzz":    ("FizzBuzz", "Thuật toán cơ bản", "GT Bài 13; AN 1.2", [("n", "n (≤ 1000)", 30)], _chay_fizzbuzz),
    "nguyen_to":   ("Kiểm tra số nguyên tố", "Ví dụ áp dụng", "GT 1.4.1, Bài 18", [("n", "n (≤ 10¹³)", 1_000_000_007)], _chay_nguyen_to),
    "doan_con":    ("Đoạn con tổng lớn nhất (3 cách)", "Ví dụ áp dụng", "GT 1.4.2, Bài 17", [("a", "Dãy số (≤ 400)", "-2 3 -1 4 -5 2")], _chay_doan_con),
    "fibonacci":   ("Dãy Fibonacci (3 cách)", "Ví dụ áp dụng", "GT 1.4.3, Bài 19", [("n", "n (≤ 500)", 20)], _chay_fibonacci),
    "tuan_tu_tb":  ("Số phép so sánh tìm kiếm tuần tự", "Ví dụ áp dụng", "GT Bài 20", [("n", "n", 1000), ("so_lan", "Số lần thử", 10000)], _chay_tuan_tu),
    "dem_cap":     ("Đếm cặp có tổng X (3 cách)", "Ví dụ áp dụng", "GT Bài 21", [("a", "Dãy số", "1 5 7 -1 5 3 3"), ("x", "X", 6)], _chay_dem_cap),
    "lang_gieng":  ("Láng giềng gần nhất (hoa diên vĩ)", "Ứng dụng AI", "GT 1.5, Bài 22–24", [("dai", "Chiều dài cánh hoa", "4.8"), ("rong", "Chiều rộng cánh hoa", "1.4")], _chay_1nn),
}
