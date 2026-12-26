"""
CÁC THUẬT TOÁN BỔ SUNG (mở rộng ngoài bài toán chỉnh hợp DT035)

Nguồn tham khảo:
  [GT]  Giáo trình Cấu trúc dữ liệu và Giải thuật (INT1306), Chương 3:
        3.2 Sinh kế tiếp, 3.3 Đệ quy, 3.4 Quay lui, 3.5 Nhánh và cận,
        3.6 Bài toán thoả ràng buộc (Sudoku), 3.7 Bài tập chương 3.
  [AN]  Algorithms Notes for Professionals:
        Ch.23 Catalan Number, Ch.44 Travelling Salesman (Dynamic Programming),
        Ch.45 Knapsack Problem, Ch.50 Pascal's Triangle.

Quy ước: mọi hàm liệt kê trả về danh sách cấu hình (list of list); các hàm
quay lui / nhánh cận trả về kèm số nút đã duyệt để so sánh hiệu quả cắt nhánh.
"""

import math
import itertools
import re

from logic import liet_ke_cat_nhanh, liet_ke_chinh_hop, so_chinh_hop, unrank_chinh_hop
from ._chung import day_so, so_nguyen

# ==============================================================================
# 1. SINH KẾ TIẾP  [GT 3.2]
# ==============================================================================

def sinh_xau_nhi_phan(n):
    """[GT 3.2.2] Liệt kê 2^n xâu nhị phân độ dài n theo thứ tự từ điển.
    Quy tắc: tìm từ phải sang số 0 đầu tiên, đổi thành 1, các số 1 bên phải về 0."""
    if n < 0:
        return []
    x = [0] * n
    ket_qua = [list(x)]
    while True:
        i = n - 1
        while i >= 0 and x[i] == 1:
            x[i] = 0
            i -= 1
        if i < 0:            # đã là xâu 11...1
            break
        x[i] = 1
        ket_qua.append(list(x))
    return ket_qua


def liet_ke_nhi_phan_de_quy(n):
    """[GT 3.3.3] Liệt kê xâu nhị phân bằng đệ quy: thử 0 rồi 1 cho từng vị trí."""
    if n < 0:
        return []
    x = [0] * n
    ket_qua = []

    def thu(i):
        if i == n:
            ket_qua.append(list(x))
            return
        for v in (0, 1):
            x[i] = v
            thu(i + 1)

    thu(0)
    return ket_qua


def to_hop_ke_tiep(x, n):
    """[GT 3.2.3] Trả về tổ hợp kế tiếp của x (dãy tăng), hoặc None nếu x là cuối."""
    k = len(x)
    x = list(x)
    i = k - 1
    while i >= 0 and x[i] == n - k + i + 1:   # chỉ số từ 0 => n-k+i+1
        i -= 1
    if i < 0:
        return None
    x[i] += 1
    for j in range(i + 1, k):
        x[j] = x[j - 1] + 1
    return x


def sinh_to_hop(n, k):
    """[GT 3.2.3] Liệt kê C(n,k) tổ hợp chập k của {1..n} theo thứ tự từ điển."""
    if k < 0 or k > n:
        return []
    x = list(range(1, k + 1))
    ket_qua = []
    while x is not None:
        ket_qua.append(x)
        x = to_hop_ke_tiep(x, n)
    return ket_qua


def hoan_vi_ke_tiep(x):
    """[GT 3.2.4] Trả về hoán vị kế tiếp của x, hoặc None nếu x giảm dần (cuối).
    B1: tìm i phải nhất có x[i] < x[i+1]; B2: tìm j phải nhất có x[j] > x[i];
    B3: đổi chỗ x[i], x[j]; B4: đảo ngược đoạn x[i+1..]."""
    x = list(x)
    n = len(x)
    i = n - 2
    while i >= 0 and x[i] > x[i + 1]:
        i -= 1
    if i < 0:
        return None
    j = n - 1
    while x[j] < x[i]:
        j -= 1
    x[i], x[j] = x[j], x[i]
    x[i + 1:] = reversed(x[i + 1:])
    return x


def sinh_hoan_vi(n):
    """[GT 3.2.4] Liệt kê n! hoán vị của {1..n} theo thứ tự từ điển."""
    if n < 0:
        return []
    x = list(range(1, n + 1))
    ket_qua = []
    while x is not None:
        ket_qua.append(x)
        x = hoan_vi_ke_tiep(x)
    return ket_qua


def sinh_chinh_hop_lap(n, k):
    """Chỉnh hợp CÓ lặp chập k của n (n^k dãy), tổng quát hoá của sinh xâu nhị
    phân [GT 3.2.2]: cộng thêm 1 trong hệ cơ số n (giá trị 1..n)."""
    if n < 0 or k < 0 or (n == 0 and k > 0):
        return []
    x = [1] * k
    ket_qua = [list(x)]
    while True:
        i = k - 1
        while i >= 0 and x[i] == n:
            x[i] = 1
            i -= 1
        if i < 0:
            break
        x[i] += 1
        ket_qua.append(list(x))
    return ket_qua


# ==============================================================================
# 2. ĐỆ QUY  [GT 3.3, Bài 23, 24]
# ==============================================================================

def thap_ha_noi(n, a='A', b='B', c='C'):
    """[GT 3.3.2] Trả về dãy nước đi (đĩa, từ, đến); đúng 2^n - 1 nước."""
    nuoc_di = []

    def chuyen(m, nguon, trung_gian, dich):
        if m == 0:
            return
        chuyen(m - 1, nguon, dich, trung_gian)
        nuoc_di.append((m, nguon, dich))
        chuyen(m - 1, trung_gian, nguon, dich)

    chuyen(n, a, b, c)
    return nuoc_di


def luy_thua_nhanh(a, n):
    """[GT Bài 23] Tính a^n bằng đệ quy với O(log n) phép nhân.
    Trả về (giá trị, số phép nhân)."""
    if n < 0:
        raise ValueError("n phải không âm")
    so_phep_nhan = 0

    def tinh(m):
        nonlocal so_phep_nhan
        if m == 0:
            return 1
        nua = tinh(m // 2)
        kq = nua * nua
        so_phep_nhan += 1
        if m % 2 == 1:
            kq *= a
            so_phep_nhan += 1
        return kq

    return tinh(n), so_phep_nhan


# ==============================================================================
# 3. QUAY LUI  [GT 3.4, Bài 21, 25, 3.2]
# ==============================================================================

def n_quan_hau(n, lay_toi_da=None):
    """[GT 3.4.3] Quay lui với ba mảng đánh dấu cột / chéo xuôi / chéo ngược.
    Trả về dict: so_loi_giai, so_nut (số lời gọi đệ quy), loi_giai (cột 1..n)."""
    x = [0] * n
    cot = [False] * n
    cheo1 = [False] * (2 * n)          # theo i + j
    cheo2 = [False] * (2 * n)          # theo i - j + n
    so_loi_giai = 0
    so_nut = 0
    loi_giai = []

    def dat(i):
        nonlocal so_loi_giai, so_nut
        so_nut += 1
        if i == n:
            so_loi_giai += 1
            if lay_toi_da is None or len(loi_giai) < lay_toi_da:
                loi_giai.append([v + 1 for v in x])
            return
        for j in range(n):
            if not cot[j] and not cheo1[i + j] and not cheo2[i - j + n]:
                x[i] = j
                cot[j] = cheo1[i + j] = cheo2[i - j + n] = True
                dat(i + 1)
                cot[j] = cheo1[i + j] = cheo2[i - j + n] = False

    if n >= 1:
        dat(0)
    return {"so_loi_giai": so_loi_giai, "so_nut": so_nut, "loi_giai": loi_giai}


def n_quan_hau_vet_can(n):
    """[GT Bài 3.2] Cách 1: sinh mọi hoán vị rồi kiểm tra đường chéo.
    Trả về (số lời giải, số hoán vị đã xét)."""
    so_loi_giai = 0
    so_hoan_vi = 0
    for p in itertools.permutations(range(n)):
        so_hoan_vi += 1
        if len({i + p[i] for i in range(n)}) == n and len({i - p[i] for i in range(n)}) == n:
            so_loi_giai += 1
    return so_loi_giai, so_hoan_vi


def tap_con_tong_s(n, s):
    """[GT Bài 21] Liệt kê mọi tập con của {1..n} có tổng bằng s (quay lui,
    cắt nhánh khi tổng đã vượt s). Trả về (danh sách tập con, số nút)."""
    ket_qua = []
    chon = []
    so_nut = 0

    def thu(i, tong):
        nonlocal so_nut
        so_nut += 1
        if tong == s:
            ket_qua.append(list(chon))
            return
        for v in range(i, n + 1):
            if tong + v > s:        # các giá trị sau càng lớn => cắt cả đoạn
                break
            chon.append(v)
            thu(v + 1, tong + v)
            chon.pop()

    if s >= 0:
        thu(1, 0)
    return ket_qua, so_nut


def phan_tich_so(n):
    """[GT Bài 25] Liệt kê mọi cách viết n thành tổng các số nguyên dương
    không tăng dần (phân hoạch số nguyên)."""
    if n < 0:
        return []
    ket_qua = []
    x = []

    def thu(con_lai, toi_da):
        if con_lai == 0:
            ket_qua.append(list(x))
            return
        for v in range(min(con_lai, toi_da), 0, -1):
            x.append(v)
            thu(con_lai - v, v)
            x.pop()

    thu(n, n)
    return ket_qua


def day_ngoac_dung(m):
    """[AN Ch.23] Ứng dụng số Catalan: liệt kê C_m dãy m cặp ngoặc đúng
    bằng quay lui (chỉ mở khi còn ngoặc mở, chỉ đóng khi số đóng < số mở)."""
    ket_qua = []
    x = []

    def thu(mo, dong):
        if mo == m and dong == m:
            ket_qua.append("".join(x))
            return
        if mo < m:
            x.append("(")
            thu(mo + 1, dong)
            x.pop()
        if dong < mo:
            x.append(")")
            thu(mo, dong + 1)
            x.pop()

    if m >= 0:
        thu(0, 0)
    return ket_qua


# ==============================================================================
# 4. NHÁNH VÀ CẬN  [GT 3.5, Bài 3.3, 31]
# ==============================================================================

# Bảng 3.5: ma trận chi phí 8 thành phố (đối xứng, cạnh rẻ nhất = 11)
MA_TRAN_TSP_MAU = [
    [0, 12, 29, 22, 13, 24, 31, 18],
    [12, 0, 19, 30, 25, 27, 17, 21],
    [29, 19, 0, 15, 28, 33, 20, 26],
    [22, 30, 15, 0, 16, 11, 34, 23],
    [13, 25, 28, 16, 0, 14, 32, 19],
    [24, 27, 33, 11, 14, 0, 21, 15],
    [31, 17, 20, 34, 32, 21, 0, 13],
    [18, 21, 26, 23, 19, 15, 13, 0],
]


def nguoi_du_lich(C, dung_can=True, uu_tien_gan=False):
    """[GT 3.5.2] Bài toán người du lịch bằng quay lui / nhánh và cận.
    - dung_can: cắt nhánh khi f + (n-k)*c_min >= kỷ lục.
    - uu_tien_gan [Bài 31]: thử thành phố gần nhất trước để sớm có kỷ lục tốt.
    Trả về dict: chi_phi, hanh_trinh (kể cả quay về 0), so_nut."""
    n = len(C)
    if n == 0:
        return {"chi_phi": 0, "hanh_trinh": [], "so_nut": 0}
    if n == 1:
        return {"chi_phi": 0, "hanh_trinh": [0, 0], "so_nut": 1}
    c_min = min(C[i][j] for i in range(n) for j in range(n) if i != j)
    ky_luc = math.inf
    tot_nhat = []
    x = [0]
    tham = [False] * n
    tham[0] = True
    so_nut = 0

    def thu(k, f):
        nonlocal ky_luc, tot_nhat, so_nut
        so_nut += 1
        if k == n:
            tong = f + C[x[-1]][0]
            if tong < ky_luc:
                ky_luc = tong
                tot_nhat = x[:]
            return
        ung_vien = range(1, n)
        if uu_tien_gan:
            ung_vien = sorted(ung_vien, key=lambda j: C[x[-1]][j])
        for j in ung_vien:
            if not tham[j]:
                f_moi = f + C[x[-1]][j]
                if not dung_can or f_moi + (n - k) * c_min < ky_luc:
                    tham[j] = True
                    x.append(j)
                    thu(k + 1, f_moi)
                    x.pop()
                    tham[j] = False

    thu(1, 0)
    return {"chi_phi": ky_luc, "hanh_trinh": tot_nhat + [0], "so_nut": so_nut}


def tsp_quy_hoach_dong(C):
    """[AN 44.2] Held–Karp: dp[mask][i] = chi phí nhỏ nhất đi từ 0, thăm tập
    mask, kết thúc ở i. Độ phức tạp O(2^n * n^2) thay vì O(n!).
    Trả về (chi phí, hành trình)."""
    n = len(C)
    if n == 0:
        return 0, []
    if n == 1:
        return 0, [0, 0]
    FULL = 1 << n
    INF = math.inf
    dp = [[INF] * n for _ in range(FULL)]
    truoc = [[-1] * n for _ in range(FULL)]
    dp[1][0] = 0
    for mask in range(FULL):
        if not mask & 1:
            continue
        for i in range(n):
            cur = dp[mask][i]
            if cur == INF or not (mask >> i) & 1:
                continue
            for j in range(n):
                if (mask >> j) & 1:
                    continue
                nm = mask | (1 << j)
                if cur + C[i][j] < dp[nm][j]:
                    dp[nm][j] = cur + C[i][j]
                    truoc[nm][j] = i
    full = FULL - 1
    best, cuoi = INF, -1
    for i in range(1, n):
        if dp[full][i] + C[i][0] < best:
            best, cuoi = dp[full][i] + C[i][0], i
    # Truy vết
    hanh_trinh = []
    mask, i = full, cuoi
    while i != -1:
        hanh_trinh.append(i)
        mask, i = mask ^ (1 << i), truoc[mask][i]
    hanh_trinh.reverse()
    return best, hanh_trinh + [0]


def cai_tui_nhanh_can(W, do_vat, dung_can=True):
    """[GT Bài 3.3] Cái túi 0/1 bằng nhánh và cận.
    do_vat: list (w, v). Sắp xếp theo v/w giảm dần; cận trên = tham lam phân số.
    Mỗi nút quyết định lấy / không lấy một đồ vật; nhánh 'lấy' thử trước.
    Trả về dict: gia_tri, chon (các (w,v) đã chọn), so_nut."""
    ds = sorted(do_vat, key=lambda t: t[1] / t[0], reverse=True)
    n = len(ds)
    tot_nhat = 0
    chon_tot = []
    chon = []
    so_nut = 0

    def can_tren(i, w_con, gia_tri):
        gt_can = gia_tri
        while i < n and ds[i][0] <= w_con:
            w_con -= ds[i][0]
            gt_can += ds[i][1]
            i += 1
        if i < n:
            gt_can += ds[i][1] * w_con / ds[i][0]
        return gt_can

    def thu(i, w_con, gia_tri):
        nonlocal tot_nhat, chon_tot, so_nut
        so_nut += 1
        if gia_tri > tot_nhat:
            tot_nhat = gia_tri
            chon_tot = list(chon)
        if i == n:
            return
        if dung_can and can_tren(i, w_con, gia_tri) <= tot_nhat:
            return
        w, v = ds[i]
        if w <= w_con:
            chon.append(ds[i])
            thu(i + 1, w_con - w, gia_tri + v)
            chon.pop()
        thu(i + 1, w_con, gia_tri)

    thu(0, W, 0)
    return {"gia_tri": tot_nhat, "chon": chon_tot, "so_nut": so_nut}


def cai_tui_quy_hoach_dong(W, do_vat):
    """[AN Ch.45] Cái túi 0/1 bằng quy hoạch động O(n*W), dùng để đối chiếu."""
    dp = [0] * (W + 1)
    for w, v in do_vat:
        for c in range(W, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[W]


# ==============================================================================
# 5. BÀI TOÁN THOẢ RÀNG BUỘC: SUDOKU  [GT 3.6]
# ==============================================================================

# Hình 3.6: đề có 30 số cho trước, 51 ô trống
DE_SUDOKU_MAU = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]


def _hop_le_sudoku(b, r, c, v):
    for i in range(9):
        if b[r][i] == v or b[i][c] == v:
            return False
    br, bc = 3 * (r // 3), 3 * (c // 3)
    for i in range(br, br + 3):
        for j in range(bc, bc + 3):
            if b[i][j] == v:
                return False
    return True


def kiem_tra_de_sudoku(b):
    """Đề hợp lệ: 9x9, giá trị 0..9, các số cho trước không mâu thuẫn."""
    if len(b) != 9 or any(len(row) != 9 for row in b):
        return False
    for r in range(9):
        for c in range(9):
            v = b[r][c]
            if not isinstance(v, int) or v < 0 or v > 9:
                return False
            if v:
                b[r][c] = 0
                ok = _hop_le_sudoku(b, r, c, v)
                b[r][c] = v
                if not ok:
                    return False
    return True


def giai_sudoku(de, dung_mrv=False):
    """[GT 3.6.3 / 3.6.4] Giải Sudoku bằng quay lui.
    - dung_mrv=False: chọn ô trống đầu tiên theo thứ tự quét.
    - dung_mrv=True : heuristic MRV, chọn ô có ít ứng viên nhất.
    Trả về dict: giai_duoc, loi_giai (lưới 9x9), so_loi_goi."""
    b = [list(row) for row in de]
    so_loi_goi = 0

    def ung_vien(r, c):
        return [v for v in range(1, 10) if _hop_le_sudoku(b, r, c, v)]

    def giai():
        nonlocal so_loi_goi
        so_loi_goi += 1
        if dung_mrv:
            o_chon, uv_chon = None, None
            for r in range(9):
                for c in range(9):
                    if b[r][c] == 0:
                        uv = ung_vien(r, c)
                        if uv_chon is None or len(uv) < len(uv_chon):
                            o_chon, uv_chon = (r, c), uv
                            if len(uv) <= 1:
                                break
                if uv_chon is not None and len(uv_chon) <= 1:
                    break
            if o_chon is None:
                return True
            r, c = o_chon
            for v in uv_chon:
                b[r][c] = v
                if giai():
                    return True
                b[r][c] = 0
            return False
        for r in range(9):
            for c in range(9):
                if b[r][c] == 0:
                    for v in range(1, 10):
                        if _hop_le_sudoku(b, r, c, v):
                            b[r][c] = v
                            if giai():
                                return True
                            b[r][c] = 0
                    return False
        return True

    ok = giai()
    return {"giai_duoc": ok, "loi_giai": b if ok else None, "so_loi_goi": so_loi_goi}


# ==============================================================================
# 6. CÔNG THỨC ĐẾM  [AN Ch.50, Ch.23]
# ==============================================================================

def tam_giac_pascal(so_hang):
    """[AN Ch.50] Tam giác Pascal: C(n,k) = C(n-1,k-1) + C(n-1,k)."""
    tam_giac = []
    for i in range(max(0, so_hang)):
        hang = [1] * (i + 1)
        for j in range(1, i):
            hang[j] = tam_giac[i - 1][j - 1] + tam_giac[i - 1][j]
        tam_giac.append(hang)
    return tam_giac


def so_catalan(n):
    """[AN Ch.23] Số Catalan bằng quy hoạch động:
    C_0 = 1, C_{m+1} = sum_{i=0..m} C_i * C_{m-i}. Trả về [C_0..C_n]."""
    if n < 0:
        return []
    c = [0] * (n + 1)
    c[0] = 1
    for m in range(1, n + 1):
        c[m] = sum(c[i] * c[m - 1 - i] for i in range(m))
    return c


# ==============================================================================
# 7. BÀI TẬP VẬN DỤNG CHƯƠNG 3  [GT Bài 27–29, 32, 34–37]
# ==============================================================================

NUOC_MA = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]


def ma_di_tuan(n, warnsdorff=False, xuat_phat=(0, 0), gioi_han_nut=2_000_000):
    """[GT Bài 27] Mã đi tuần bằng quay lui; tuỳ chọn heuristic Warnsdorff
    (ưu tiên ô có ít nước đi tiếp nhất). Trả về dict: thanh_cong, ban_co
    (ban_co[r][c] = thứ tự bước, từ 1), so_nut, vuot_gioi_han."""
    ban = [[0] * n for _ in range(n)]
    so_nut = 0

    class _Dung(Exception):
        pass

    def trong(r, c):
        return 0 <= r < n and 0 <= c < n and ban[r][c] == 0

    def bac(r, c):
        return sum(1 for dr, dc in NUOC_MA if trong(r + dr, c + dc))

    def thu(r, c, buoc):
        nonlocal so_nut
        so_nut += 1
        if so_nut > gioi_han_nut:
            raise _Dung()
        ban[r][c] = buoc
        if buoc == n * n:
            return True
        ung_vien = [(r + dr, c + dc) for dr, dc in NUOC_MA if trong(r + dr, c + dc)]
        if warnsdorff:
            ung_vien.sort(key=lambda o: bac(*o))       # sort ổn định: hoà thì giữ thứ tự
        for rr, cc in ung_vien:
            if thu(rr, cc, buoc + 1):
                return True
        ban[r][c] = 0
        return False

    vuot = False
    try:
        ok = n >= 1 and thu(xuat_phat[0], xuat_phat[1], 1)
    except _Dung:
        ok, vuot = False, True
    return {"thanh_cong": ok, "ban_co": ban if ok else None, "so_nut": so_nut, "vuot_gioi_han": vuot}


def giai_csp(bien, mien, lang_gieng, hop_le, mrv=False, forward_checking=False,
             tim_tat_ca=False, gioi_han_nut=5_000_000):
    """Bộ giải CSP tổng quát bằng quay lui [GT 3.6.1].
    - bien: danh sách biến; mien: dict biến -> list giá trị;
    - lang_gieng: dict biến -> list biến có ràng buộc với nó;
    - hop_le(x, a, y, b): True nếu gán x=a, y=b không vi phạm ràng buộc.
    Trả về dict: loi_giai (list các phép gán dict), so_nut."""
    gan = {}
    mien_ht = {x: list(mien[x]) for x in bien}
    loi_giai = []
    so_nut = 0

    def nhat_quan(x, a):
        return all(hop_le(x, a, y, gan[y]) for y in lang_gieng[x] if y in gan)

    def chon_bien():
        con = [x for x in bien if x not in gan]
        if not con:
            return None
        if not mrv:
            return con[0]
        if forward_checking:
            return min(con, key=lambda x: len(mien_ht[x]))
        return min(con, key=lambda x: sum(1 for a in mien_ht[x] if nhat_quan(x, a)))

    def thu():
        nonlocal so_nut
        so_nut += 1
        if so_nut > gioi_han_nut:
            raise RuntimeError("Vượt giới hạn số nút")
        x = chon_bien()
        if x is None:
            loi_giai.append(dict(gan))
            return not tim_tat_ca
        for a in list(mien_ht[x]):
            if not nhat_quan(x, a):
                continue
            gan[x] = a
            bi_loai, rong = [], False
            if forward_checking:
                for y in lang_gieng[x]:
                    if y in gan:
                        continue
                    for b in list(mien_ht[y]):
                        if not hop_le(x, a, y, b):
                            mien_ht[y].remove(b)
                            bi_loai.append((y, b))
                    if not mien_ht[y]:
                        rong = True
                        break
            if not rong and thu():
                return True
            for y, b in bi_loai:
                mien_ht[y].append(b)
            del gan[x]
        return False

    thu()
    return {"loi_giai": loi_giai, "so_nut": so_nut}


def n_quan_hau_csp(n, **tuy_chon):
    """[GT Bài 37] Mô hình n quân hậu thành CSP rồi giải bằng giai_csp:
    biến = hàng, miền = cột, mọi cặp hàng có ràng buộc khác cột, khác chéo."""
    bien = list(range(n))
    mien = {i: list(range(n)) for i in bien}
    lang_gieng = {i: [j for j in bien if j != i] for i in bien}

    def hop_le(i, a, j, b):
        return a != b and abs(i - j) != abs(a - b)

    return giai_csp(bien, mien, lang_gieng, hop_le, **tuy_chon)


def to_mau_do_thi(so_dinh, canh, so_mau, mrv=True, forward_checking=False):
    """[GT Bài 28] Tô màu đồ thị bằng quay lui (+ MRV). Màu đánh số 1..so_mau.
    Trả về dict: mau (list, None nếu không tô được), so_nut."""
    bien = list(range(so_dinh))
    lang_gieng = {v: [] for v in bien}
    for u, v in canh:
        if u != v:
            lang_gieng[u].append(v)
            lang_gieng[v].append(u)
    kq = giai_csp(bien, {v: list(range(1, so_mau + 1)) for v in bien}, lang_gieng,
                  lambda x, a, y, b: a != b, mrv=mrv, forward_checking=forward_checking)
    mau = [kq["loi_giai"][0][v] for v in bien] if kq["loi_giai"] else None
    return {"mau": mau, "so_nut": kq["so_nut"]}


def xep_lich_thi(dang_ky):
    """[GT Bài 29] dang_ky: dict sinh viên -> list môn thi. Hai môn có chung sinh
    viên thì không được cùng ca => tô màu đồ thị xung đột với số màu ít nhất.
    Trả về dict: so_ca, lich (dict môn -> ca), mon (danh sách môn)."""
    mon = sorted({m for ds in dang_ky.values() for m in ds})
    chi_so = {m: i for i, m in enumerate(mon)}
    canh = set()
    for ds in dang_ky.values():
        for a, b in itertools.combinations(sorted(set(ds)), 2):
            canh.add((chi_so[a], chi_so[b]))
    if not mon:
        return {"so_ca": 0, "lich": {}, "mon": []}
    for k in range(1, len(mon) + 1):
        kq = to_mau_do_thi(len(mon), sorted(canh), k)
        if kq["mau"]:
            return {"so_ca": k, "lich": {m: kq["mau"][chi_so[m]] for m in mon}, "mon": mon}


# ---------- Sudoku nâng cao: LCV, forward checking, sinh đề, đo hiệu quả ----------

_O_SUDOKU = [(r, c) for r in range(9) for c in range(9)]
_LIEN_QUAN = {
    (r, c): sorted({(r, j) for j in range(9)} | {(i, c) for i in range(9)} |
                   {(3 * (r // 3) + i, 3 * (c // 3) + j) for i in range(3) for j in range(3)}
                   - {(r, c)})
    for r, c in _O_SUDOKU
}


def giai_sudoku_nang_cao(de, lcv=False, forward_checking=False, dem_toi_da=1,
                         gioi_han_loi_goi=None):
    """[GT Bài 34, 35] Quay lui + MRV, tuỳ chọn:
    - lcv: thử giá trị loại bỏ ít ứng viên của ô liên quan nhất trước;
    - forward_checking: sau mỗi phép gán, loại giá trị khỏi miền các ô liên quan,
      miền nào rỗng thì quay lui ngay.
    dem_toi_da > 1 dùng để đếm lời giải (kiểm tra đề có nghiệm duy nhất).
    Trả về dict: so_loi_giai, loi_giai (lời giải đầu tiên), so_loi_goi."""
    b = [list(row) for row in de]
    so_loi_goi = 0
    so_loi_giai = 0
    dau_tien = None

    def ung_vien(o):
        da_co = {b[r][c] for r, c in _LIEN_QUAN[o]}
        return {v for v in range(1, 10) if v not in da_co}

    mien = {o: ung_vien(o) for o in _O_SUDOKU if b[o[0]][o[1]] == 0} if forward_checking else None

    def giai():
        nonlocal so_loi_goi, so_loi_giai, dau_tien
        so_loi_goi += 1
        if gioi_han_loi_goi and so_loi_goi > gioi_han_loi_goi:
            raise RuntimeError("Vượt giới hạn số lời gọi")
        o_chon, uv_chon = None, None
        for o in _O_SUDOKU:
            if b[o[0]][o[1]] == 0:
                uv = mien[o] if forward_checking else ung_vien(o)
                if uv_chon is None or len(uv) < len(uv_chon):
                    o_chon, uv_chon = o, uv
                    if len(uv) <= 1:
                        break
        if o_chon is None:
            so_loi_giai += 1
            if dau_tien is None:
                dau_tien = [list(row) for row in b]
            return so_loi_giai >= dem_toi_da
        gia_tri = sorted(uv_chon)
        if lcv:
            trong = [p for p in _LIEN_QUAN[o_chon] if b[p[0]][p[1]] == 0]
            def so_bi_loai(v):
                return sum(1 for p in trong if v in (mien[p] if forward_checking else ung_vien(p)))
            gia_tri.sort(key=so_bi_loai)
        r, c = o_chon
        for v in gia_tri:
            b[r][c] = v
            bi_loai, rong = [], False
            if forward_checking:
                for p in _LIEN_QUAN[o_chon]:
                    if b[p[0]][p[1]] == 0 and v in mien[p]:
                        mien[p].discard(v)
                        bi_loai.append(p)
                        if not mien[p]:
                            rong = True
            if not rong and giai():
                return True
            for p in bi_loai:
                mien[p].add(v)
            b[r][c] = 0
        return False

    giai()
    return {"so_loi_giai": so_loi_giai, "loi_giai": dau_tien, "so_loi_goi": so_loi_goi}


def tao_de_sudoku(so_o_trong=50, seed=None):
    """[GT Bài 32] Sinh đề Sudoku: tạo lời giải đầy đủ ngẫu nhiên, rồi lần lượt
    xoá các ô (thứ tự ngẫu nhiên) miễn đề vẫn có NGHIỆM DUY NHẤT (đếm tới 2 lời giải).
    Trả về (đề, lời giải)."""
    import random
    rng = random.Random(seed)
    b = [[0] * 9 for _ in range(9)]

    def lap_day(i=0):
        if i == 81:
            return True
        r, c = divmod(i, 9)
        vals = list(range(1, 10))
        rng.shuffle(vals)
        for v in vals:
            if _hop_le_sudoku(b, r, c, v):
                b[r][c] = v
                if lap_day(i + 1):
                    return True
        b[r][c] = 0
        return False

    lap_day()
    loi_giai = [list(row) for row in b]
    thu_tu = list(_O_SUDOKU)
    rng.shuffle(thu_tu)
    da_xoa = 0
    for r, c in thu_tu:
        if da_xoa >= so_o_trong:
            break
        giu = b[r][c]
        b[r][c] = 0
        if giai_sudoku_nang_cao(b, forward_checking=True, dem_toi_da=2)["so_loi_giai"] == 1:
            da_xoa += 1
        else:
            b[r][c] = giu
    return b, loi_giai


def do_hieu_qua_sudoku(so_de=100, so_o_trong=50, seed=0, gioi_han_quet=2_000_000):
    """[GT Bài 36] Đo số lời gọi trung bình của bốn phiên bản trên các đề ngẫu nhiên:
    quét tuần tự, MRV, MRV + LCV, MRV + forward checking."""
    tong = {"quet": 0, "mrv": 0, "mrv_lcv": 0, "mrv_fc": 0}
    for i in range(so_de):
        de, _ = tao_de_sudoku(so_o_trong, seed=seed + i)
        tong["quet"] += giai_sudoku(de)["so_loi_goi"]
        tong["mrv"] += giai_sudoku(de, dung_mrv=True)["so_loi_goi"]
        tong["mrv_lcv"] += giai_sudoku_nang_cao(de, lcv=True)["so_loi_goi"]
        tong["mrv_fc"] += giai_sudoku_nang_cao(de, forward_checking=True)["so_loi_goi"]
    return {k: v / max(1, so_de) for k, v in tong.items()}


# ==============================================================================
# DANH MỤC THUẬT TOÁN CHO GIAO DIỆN WEB / API
# ==============================================================================

def _chay_nhi_phan(p):
    n = so_nguyen(p, "n", 4, 0, 16)
    a, b = sinh_xau_nhi_phan(n), liet_ke_nhi_phan_de_quy(n)
    return {"so_luong": len(a), "cong_thuc": f"2^{n} = {2 ** n}",
            "ghi_chu": "Bản sinh kế tiếp và bản đệ quy cho cùng kết quả: " + ("Có" if a == b else "KHÔNG"),
            "ket_qua": ["".join(map(str, x)) for x in a]}


def _chay_to_hop(p):
    n = so_nguyen(p, "n", 5, 0, 20)
    k = so_nguyen(p, "k", 3, 0, n)
    if math.comb(n, k) > 200000:
        raise ValueError("C(n,k) quá lớn để hiển thị (tối đa 200 000).")
    kq = sinh_to_hop(n, k)
    return {"so_luong": len(kq), "cong_thuc": f"C({n},{k}) = {math.comb(n, k)}", "ket_qua": kq}


def _chay_hoan_vi(p):
    n = so_nguyen(p, "n", 4, 0, 8)
    kq = sinh_hoan_vi(n)
    return {"so_luong": len(kq), "cong_thuc": f"{n}! = {math.factorial(n)}", "ket_qua": kq}


def _chay_chinh_hop(p):
    n = so_nguyen(p, "n", 3, 0, 8)
    k = so_nguyen(p, "k", 2, 0, n)
    dau, ke = so_nguyen(p, "dau", 0, 0, 8), day_so(p, "ke", "", 2)
    if ke and len(set(ke)) != 2:
        raise ValueError("Cặp số không đứng cạnh nhau phải gồm đúng hai số khác nhau.")
    tong = so_chinh_hop(n, k)
    thu = so_nguyen(p, "thu", 0, 0, tong)
    kq = {"so_luong": tong, "cong_thuc": f"A({n},{k}) = {n}!/({n}−{k})!"}
    if dau or ke:
        ds, cat = liet_ke_cat_nhanh(n, k, {**({"not_first": dau} if dau else {}), **({"not_adjacent": ke} if ke else {})})
        kq.update(so_luong=len(ds), cong_thuc=f"Số dãy thoả ràng buộc trên {tong} dãy", ket_qua=ds, ghi_chu=f"Đã bỏ sớm {cat} nhánh ngay khi vi phạm, không phải sinh đủ rồi mới lọc.")
    else:
        kq["ket_qua"] = liet_ke_chinh_hop(n, k)
    if thu:
        kq["bang"] = {"cot": ["Thứ tự (chưa tính ràng buộc)", "Dãy tính thẳng, không cần liệt kê"], "hang": [[thu, str(unrank_chinh_hop(n, k, thu - 1))]]}
    return kq


def _chay_chinh_hop_lap(p):
    n = so_nguyen(p, "n", 3, 0, 10)
    k = so_nguyen(p, "k", 2, 0, 10)
    if n ** k > 200000:
        raise ValueError("n^k quá lớn để hiển thị (tối đa 200 000).")
    kq = sinh_chinh_hop_lap(n, k)
    return {"so_luong": len(kq), "cong_thuc": f"{n}^{k} = {n ** k}", "ket_qua": kq}


def _chay_ha_noi(p):
    n = so_nguyen(p, "n", 3, 0, 16)
    kq = thap_ha_noi(n)
    return {"so_luong": len(kq), "cong_thuc": f"2^{n} - 1 = {2 ** n - 1}",
            "ket_qua": [f"Đĩa {d}: {a} → {c}" for d, a, c in kq]}


def _chay_luy_thua(p):
    a = so_nguyen(p, "a", 2, -1000, 1000)
    n = so_nguyen(p, "n", 10, 0, 10000)
    v, so_nhan = luy_thua_nhanh(a, n)
    s = str(v)
    return {"so_luong": so_nhan, "cong_thuc": f"{a}^{n} ({len(s.lstrip('-'))} chữ số)",
            "ghi_chu": f"{so_nhan} phép nhân, so với {max(0, n - 1)} phép nhân của cách nhân lặp.",
            "ket_qua": [s if len(s) <= 400 else s[:200] + " … " + s[-200:]]}


def _chay_hau(p):
    n = so_nguyen(p, "n", 8, 1, 12)
    kq = n_quan_hau(n, lay_toi_da=200)
    ghi_chu = f"Quay lui duyệt {kq['so_nut']} nút, vét cạn phải xét {math.factorial(n)} hoán vị."
    return {"so_luong": kq["so_loi_giai"], "cong_thuc": f"Số lời giải với n = {n}",
            "ghi_chu": ghi_chu, "ket_qua": kq["loi_giai"],
            "luoi": _luoi_hau(kq["loi_giai"][0]) if kq["loi_giai"] else None}


def _chay_tap_con(p):
    n = so_nguyen(p, "n", 10, 0, 30)
    s = so_nguyen(p, "s", 15, 0, 500)
    # mỗi nút là một tập con có tổng ≤ s nên đếm trước được số nút, O(n·s)
    dem = [1] + [0] * s
    for v in range(1, n + 1):
        for t in range(s, v - 1, -1):
            dem[t] += dem[t - v]
    if sum(dem) > 1_000_000:
        raise ValueError(f"Phải duyệt {sum(dem)} nút, quá nhiều để chạy trên web. Hãy giảm n hoặc S.")
    kq, so_nut = tap_con_tong_s(n, s)
    return {"so_luong": len(kq), "cong_thuc": f"Tập con của {{1..{n}}} có tổng {s}",
            "ghi_chu": f"Số nút đã duyệt: {so_nut} (so với 2^{n} = {2 ** n} tập con).", "ket_qua": kq}


def _chay_phan_tich(p):
    n = so_nguyen(p, "n", 6, 0, 40)
    kq = phan_tich_so(n)
    return {"so_luong": len(kq), "cong_thuc": f"p({n}) = {len(kq)}",
            "ket_qua": [" + ".join(map(str, x)) if x else "(rỗng)" for x in kq]}


def _chay_ngoac(p):
    m = so_nguyen(p, "n", 3, 0, 12)
    kq = day_ngoac_dung(m)
    return {"so_luong": len(kq), "cong_thuc": f"Catalan C_{m} = {so_catalan(m)[m]}", "ket_qua": kq}


def _chay_tsp(p):
    C = MA_TRAN_TSP_MAU
    khong_can = nguoi_du_lich(C, dung_can=False)
    co_can = nguoi_du_lich(C, dung_can=True)
    gan_truoc = nguoi_du_lich(C, dung_can=True, uu_tien_gan=True)
    dp_cost, dp_tour = tsp_quy_hoach_dong(C)
    fmt = lambda t: " → ".join(map(str, t))
    return {"so_luong": co_can["chi_phi"], "cong_thuc": "Chi phí hành trình tối ưu (bảng 3.5, 8 thành phố)",
            "ket_qua": [
                f"Quay lui thuần: {khong_can['so_nut']} nút, chi phí {khong_can['chi_phi']}, {fmt(khong_can['hanh_trinh'])}",
                f"Nhánh và cận: {co_can['so_nut']} nút, chi phí {co_can['chi_phi']}, {fmt(co_can['hanh_trinh'])}",
                f"Nhánh và cận + thử thành phố gần trước: {gan_truoc['so_nut']} nút, chi phí {gan_truoc['chi_phi']}",
                f"Quy hoạch động Held–Karp: chi phí {dp_cost}, {fmt(dp_tour)}",
            ]}


def _chay_cai_tui(p):
    W = 26
    do_vat = [(12, 24), (7, 13), (11, 23), (8, 15), (9, 16)]
    co = cai_tui_nhanh_can(W, do_vat, True)
    khong = cai_tui_nhanh_can(W, do_vat, False)
    return {"so_luong": co["gia_tri"], "cong_thuc": f"Giá trị lớn nhất, W = {W}, đồ vật (w,v) = {do_vat}",
            "ket_qua": [
                f"Nhánh và cận: {co['so_nut']} nút, chọn {co['chon']}",
                f"Không dùng cận: {khong['so_nut']} nút, giá trị {khong['gia_tri']}",
                f"Quy hoạch động (đối chiếu): giá trị {cai_tui_quy_hoach_dong(W, do_vat)}",
            ]}


def _chay_sudoku(p):
    quet = giai_sudoku(DE_SUDOKU_MAU, dung_mrv=False)
    mrv = giai_sudoku(DE_SUDOKU_MAU, dung_mrv=True)
    return {"so_luong": mrv["so_loi_goi"], "cong_thuc": "Số lời gọi đệ quy với heuristic MRV",
            "ghi_chu": f"Quét tuần tự: {quet['so_loi_goi']} lời gọi; MRV: {mrv['so_loi_goi']} lời gọi.",
            "luoi": {"kieu": "sudoku", "o": mrv["loi_giai"],
                     "dam": [[bool(v) for v in row] for row in DE_SUDOKU_MAU],
                     "tieu_de": "Lời giải (số đậm là số cho trước)"}}


def _chay_pascal(p):
    n = so_nguyen(p, "n", 8, 1, 30)
    kq = tam_giac_pascal(n)
    return {"so_luong": n, "cong_thuc": "C(n,k) = C(n-1,k-1) + C(n-1,k)",
            "ket_qua": [" ".join(map(str, h)) for h in kq]}


def _chay_catalan(p):
    n = so_nguyen(p, "n", 10, 0, 60)
    c = so_catalan(n)
    return {"so_luong": c[n], "cong_thuc": f"C_{n} = C(2n,n)/(n+1) = {math.comb(2 * n, n) // (n + 1)}",
            "ket_qua": [f"C_{i} = {v}" for i, v in enumerate(c)]}


def _luoi_hau(x):
    n = len(x)
    return {"kieu": "co", "tieu_de": f"Bàn cờ lời giải đầu tiên: {x}",
            "o": [["♛" if x[r] == c + 1 else "" for c in range(n)] for r in range(n)]}


def _chay_ma_di_tuan(p):
    n = so_nguyen(p, "n", 6, 1, 12)
    r0 = so_nguyen(p, "r", 0, 0, n - 1)
    c0 = so_nguyen(p, "c", 0, 0, n - 1)
    wd = ma_di_tuan(n, warnsdorff=True, xuat_phat=(r0, c0), gioi_han_nut=300_000)
    bt = ma_di_tuan(n, warnsdorff=False, xuat_phat=(r0, c0), gioi_han_nut=300_000)
    mo_ta = lambda k: (f"{k['so_nut']} nút" + (" (vượt giới hạn 300 000, dừng)" if k["vuot_gioi_han"] else "")
                       + ("" if k["thanh_cong"] or k["vuot_gioi_han"] else ", không có hành trình"))
    ban = wd["ban_co"] or bt["ban_co"]
    return {"so_luong": wd["so_nut"], "cong_thuc": f"Số nút với Warnsdorff, bàn {n}×{n}",
            "bang": {"cot": ["Phương pháp", "Số nút duyệt"],
                     "hang": [["Quay lui thuần", mo_ta(bt)], ["Quay lui + Warnsdorff", mo_ta(wd)]]},
            "luoi": {"kieu": "co", "o": ban, "tieu_de": "Thứ tự các bước của quân mã"} if ban else None,
            "ket_qua": [] if ban else ["Không tìm được hành trình."]}


def _chay_to_mau(p):
    from ._chung import canh as doc_canh
    n = so_nguyen(p, "so_dinh", 10, 1, 60)
    k = so_nguyen(p, "so_mau", 3, 1, 10)
    ds = doc_canh(p, "canh", MAC_DINH_PETERSEN)
    if any(u >= n or v >= n for u, v in ds):
        raise ValueError("Đỉnh trong danh sách cạnh phải nhỏ hơn số đỉnh.")
    co = to_mau_do_thi(n, ds, k, mrv=True)
    khong = to_mau_do_thi(n, ds, k, mrv=False)
    fc = to_mau_do_thi(n, ds, k, mrv=True, forward_checking=True)
    return {"so_luong": "Tô được" if co["mau"] else "Không tô được",
            "cong_thuc": f"Tô {n} đỉnh bằng {k} màu",
            "bang": {"cot": ["Phương pháp", "Số nút"],
                     "hang": [["Quay lui thuần", khong["so_nut"]], ["Quay lui + MRV", co["so_nut"]],
                              ["MRV + forward checking", fc["so_nut"]]]},
            "ket_qua": [f"Đỉnh {v}: màu {m}" for v, m in enumerate(co["mau"])] if co["mau"] else []}


def _doc_dang_ky(raw):
    dang_ky = {}
    for dong in re.split(r"[;\n]+", raw):
        if not dong.strip():
            continue
        if ":" not in dong:
            raise ValueError(f"Dòng '{dong.strip()}' cần dạng 'Tên: môn1, môn2'.")
        ten, mon = dong.split(":", 1)
        ds = [m.strip() for m in mon.split(",") if m.strip()]
        dang_ky[ten.strip()] = ds
    if len(dang_ky) > 100:
        raise ValueError("Tối đa 100 sinh viên.")
    return dang_ky


def _chay_lich_thi(p):
    from ._chung import chuoi
    dk = _doc_dang_ky(chuoi(p, "dang_ky", MAC_DINH_DANG_KY, 3000))
    kq = xep_lich_thi(dk)
    if len(kq["mon"]) > 30:
        raise ValueError("Tối đa 30 môn thi.")
    theo_ca = {}
    for m, ca in kq["lich"].items():
        theo_ca.setdefault(ca, []).append(m)
    return {"so_luong": kq["so_ca"], "cong_thuc": "Số ca thi ít nhất (= sắc số của đồ thị xung đột)",
            "ket_qua": [f"Ca {ca}: {', '.join(ms)}" for ca, ms in sorted(theo_ca.items())]}


def _chay_tao_sudoku(p):
    o = so_nguyen(p, "so_o_trong", 50, 1, 64)
    seed = so_nguyen(p, "seed", 2024, 0, 10 ** 9)
    de, lg = tao_de_sudoku(o, seed)
    trong = sum(v == 0 for row in de for v in row)
    return {"so_luong": trong, "cong_thuc": "Số ô trống của đề (nghiệm duy nhất)",
            "ghi_chu": "Nếu số ô trống nhỏ hơn yêu cầu: xoá thêm ô nào cũng làm đề có nhiều nghiệm.",
            "luoi": {"kieu": "sudoku", "o": [[v or "" for v in row] for row in de],
                     "dam": [[bool(v) for v in row] for row in de], "tieu_de": "Đề sinh ra"},
            "ket_qua": [" ".join(map(str, row)) for row in lg]}


def _chay_csp_sudoku(p):
    rows = [["Quét tuần tự (3.6.3)", giai_sudoku(DE_SUDOKU_MAU)["so_loi_goi"]],
            ["MRV (3.6.4)", giai_sudoku(DE_SUDOKU_MAU, dung_mrv=True)["so_loi_goi"]],
            ["MRV + LCV (Bài 34)", giai_sudoku_nang_cao(DE_SUDOKU_MAU, lcv=True)["so_loi_goi"]],
            ["MRV + forward checking (Bài 35)", giai_sudoku_nang_cao(DE_SUDOKU_MAU, forward_checking=True)["so_loi_goi"]]]
    so_de = so_nguyen(p, "so_de", 5, 0, 20)
    ghi_chu = None
    if so_de:
        tb = do_hieu_qua_sudoku(so_de, 50, seed=so_nguyen(p, "seed", 0, 0, 10 ** 9))
        for row, k in zip(rows, ["quet", "mrv", "mrv_lcv", "mrv_fc"]):
            row.append(round(tb[k], 1))
        ghi_chu = f"Cột cuối: trung bình trên {so_de} đề ngẫu nhiên 50 ô trống (Bài 36)."
    cot = ["Phiên bản", "Lời gọi (đề hình 3.6)"] + ([f"TB {so_de} đề ngẫu nhiên"] if so_de else [])
    return {"so_luong": rows[3][1], "cong_thuc": "Số lời gọi với MRV + forward checking",
            "ghi_chu": ghi_chu, "bang": {"cot": cot, "hang": rows}, "ket_qua": []}


def _chay_hau_csp(p):
    n = so_nguyen(p, "n", 8, 1, 10)
    rows = [["Chương trình chuyên dụng (3.4.3)", n_quan_hau(n)["so_nut"]],
            ["CSP tổng quát", n_quan_hau_csp(n, tim_tat_ca=True)["so_nut"]],
            ["CSP + MRV + forward checking", n_quan_hau_csp(n, mrv=True, forward_checking=True, tim_tat_ca=True)["so_nut"]]]
    return {"so_luong": n_quan_hau(n)["so_loi_giai"], "cong_thuc": f"Số lời giải {n} quân hậu",
            "bang": {"cot": ["Cách giải (tìm mọi lời giải)", "Số nút"], "hang": rows}, "ket_qua": []}


MAC_DINH_PETERSEN = "0-1, 1-2, 2-3, 3-4, 4-0, 0-5, 1-6, 2-7, 3-8, 4-9, 5-7, 7-9, 9-6, 6-8, 8-5"
MAC_DINH_DANG_KY = "An: Toán, Lý; Bình: Lý, Hoá; Chi: Toán, Hoá; Dũng: Văn, Sử; Em: Sử, Toán"


# khoá -> (tên hiển thị, nhóm, nguồn, danh sách tham số [(tên, nhãn, mặc định)], hàm chạy)
DANH_MUC = {
    "nhi_phan":      ("Sinh xâu nhị phân", "Sinh kế tiếp", "GT 3.2.2, 3.3.3", [("n", "Độ dài n (≤ 16)", 4)], _chay_nhi_phan),
    "to_hop":        ("Sinh tổ hợp chập k của n", "Sinh kế tiếp", "GT 3.2.3", [("n", "n (≤ 20)", 5), ("k", "k", 3)], _chay_to_hop),
    "hoan_vi":       ("Sinh hoán vị", "Sinh kế tiếp", "GT 3.2.4", [("n", "n (≤ 8)", 4)], _chay_hoan_vi),
    "chinh_hop_lap": ("Chỉnh hợp có lặp", "Sinh kế tiếp", "Mở rộng GT 3.2.2", [("n", "n (≤ 10)", 3), ("k", "k (≤ 10)", 2)], _chay_chinh_hop_lap),
    "ha_noi":        ("Tháp Hà Nội", "Đệ quy", "GT 3.3.2, Bài 24", [("n", "Số đĩa n (≤ 16)", 3)], _chay_ha_noi),
    "luy_thua":      ("Luỹ thừa nhanh a^n", "Đệ quy", "GT Bài 23", [("a", "Cơ số a", 2), ("n", "Số mũ n (≤ 10000)", 10)], _chay_luy_thua),
    "chinh_hop":     ("Chỉnh hợp không lặp", "Quay lui", "GT 3.2, 3.3, Bài 22", [("n", "n (≤ 8)", 3), ("k", "k (≤ n)", 2), ("dau", "Số không được đứng đầu (0 là không cấm)", 0), ("ke", "Cặp số không được đứng cạnh nhau, ví dụ 2 3", ""), ("thu", "Xem thẳng dãy thứ mấy (0 là không xem)", 0)], _chay_chinh_hop),
    "hau":           ("Bài toán n quân hậu", "Quay lui", "GT 3.4.3", [("n", "n (1..12)", 8)], _chay_hau),
    "ma_di_tuan":    ("Mã đi tuần (Warnsdorff)", "Quay lui", "GT Bài 27", [("n", "Kích thước bàn n (≤ 12)", 6), ("r", "Hàng xuất phát", 0), ("c", "Cột xuất phát", 0)], _chay_ma_di_tuan),
    "tap_con":       ("Tập con có tổng bằng S", "Quay lui", "GT Bài 21", [("n", "n (≤ 30)", 10), ("s", "Tổng S", 15)], _chay_tap_con),
    "phan_tich":     ("Phân tích số nguyên", "Quay lui", "GT Bài 25", [("n", "n (≤ 40)", 6)], _chay_phan_tich),
    "ngoac":         ("Dãy ngoặc đúng (Catalan)", "Quay lui", "AN Ch.23", [("n", "Số cặp ngoặc (≤ 12)", 3)], _chay_ngoac),
    "tsp":           ("Người du lịch (TSP)", "Nhánh và cận", "GT 3.5.2, Bài 31; AN 44.2", [], _chay_tsp),
    "cai_tui":       ("Cái túi 0/1", "Nhánh và cận", "GT Bài 3.3; AN Ch.45", [], _chay_cai_tui),
    "sudoku":        ("Giải Sudoku (quét / MRV)", "Thoả ràng buộc", "GT 3.6", [], _chay_sudoku),
    "sudoku_csp":    ("Sudoku: LCV, forward checking", "Thoả ràng buộc", "GT Bài 33–36", [("so_de", "Số đề ngẫu nhiên để đo (≤ 20)", 5), ("seed", "Seed", 0)], _chay_csp_sudoku),
    "tao_sudoku":    ("Sinh đề Sudoku nghiệm duy nhất", "Thoả ràng buộc", "GT Bài 32", [("so_o_trong", "Số ô trống mong muốn", 50), ("seed", "Seed ngẫu nhiên", 2024)], _chay_tao_sudoku),
    "hau_csp":       ("n quân hậu như bài toán CSP", "Thoả ràng buộc", "GT Bài 37", [("n", "n (≤ 10)", 8)], _chay_hau_csp),
    "to_mau":        ("Tô màu đồ thị", "Thoả ràng buộc", "GT Bài 28", [("so_dinh", "Số đỉnh", 10), ("so_mau", "Số màu k", 3), ("canh", "Danh sách cạnh u-v", MAC_DINH_PETERSEN)], _chay_to_mau),
    "lich_thi":      ("Xếp lịch thi", "Thoả ràng buộc", "GT Bài 29", [("dang_ky", "Đăng ký (Tên: môn, môn; ...)", MAC_DINH_DANG_KY)], _chay_lich_thi),
    "pascal":        ("Tam giác Pascal", "Công thức đếm", "AN Ch.50", [("n", "Số hàng (≤ 30)", 8)], _chay_pascal),
    "catalan":       ("Số Catalan", "Công thức đếm", "AN Ch.23", [("n", "n (≤ 60)", 10)], _chay_catalan),
}

