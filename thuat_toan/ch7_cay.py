"""
CHƯƠNG 7 — CÂY NHỊ PHÂN  [GT 7.1–7.8]
Bổ sung đối chiếu: AN Ch.4–8 (Trees, BST, Check BST, Traversals, LCA), Ch.35 (Heap sort),
Ch.17 (Greedy: Huffman), Ch.49 (LCA).
"""

import math
import random
from collections import Counter, deque

from ._chung import so_nguyen, day_so, chuoi

# ==============================================================================
# 7.2–7.3 BIỂU DIỄN VÀ THAO TÁC TỔNG QUÁT
# ==============================================================================


class Nut:
    __slots__ = ("gt", "trai", "phai")

    def __init__(self, gt, trai=None, phai=None):
        self.gt, self.trai, self.phai = gt, trai, phai


def duyet_truoc(g, kq=None):
    kq = [] if kq is None else kq
    if g is not None:
        kq.append(g.gt)
        duyet_truoc(g.trai, kq)
        duyet_truoc(g.phai, kq)
    return kq


def duyet_giua(g, kq=None):
    kq = [] if kq is None else kq
    if g is not None:
        duyet_giua(g.trai, kq)
        kq.append(g.gt)
        duyet_giua(g.phai, kq)
    return kq


def duyet_sau(g, kq=None):
    kq = [] if kq is None else kq
    if g is not None:
        duyet_sau(g.trai, kq)
        duyet_sau(g.phai, kq)
        kq.append(g.gt)
    return kq


def duyet_theo_muc(g):
    """[GT 7.3.2] BFS trên cây."""
    if g is None:
        return []
    kq, q = [], deque([g])
    while q:
        u = q.popleft()
        kq.append(u.gt)
        if u.trai:
            q.append(u.trai)
        if u.phai:
            q.append(u.phai)
    return kq


def duyet_truoc_lap(g):
    """[Bài 35] Duyệt trước bằng ngăn xếp."""
    kq, st = [], [g] if g else []
    while st:
        u = st.pop()
        kq.append(u.gt)
        if u.phai:
            st.append(u.phai)
        if u.trai:
            st.append(u.trai)
    return kq


def duyet_giua_lap(g):
    """[Bài 35] Duyệt giữa bằng ngăn xếp: đi hết sang trái, lấy ra, sang phải."""
    kq, st, u = [], [], g
    while st or u:
        while u:
            st.append(u)
            u = u.trai
        u = st.pop()
        kq.append(u.gt)
        u = u.phai
    return kq


def duyet_sau_lap(g):
    """[Bài 35] Duyệt sau bằng một ngăn xếp: đánh dấu nút đã xử lý hai con."""
    kq, st = [], [(g, False)] if g else []
    while st:
        u, xong = st.pop()
        if xong:
            kq.append(u.gt)
            continue
        st.append((u, True))
        if u.phai:
            st.append((u.phai, False))
        if u.trai:
            st.append((u.trai, False))
    return kq


def dem_nut(g):
    return 0 if g is None else 1 + dem_nut(g.trai) + dem_nut(g.phai)


def chieu_cao(g):
    """Chiều cao = số nút trên đường dài nhất; cây rỗng có chiều cao 0."""
    return 0 if g is None else 1 + max(chieu_cao(g.trai), chieu_cao(g.phai))


def dem_la(g):
    if g is None:
        return 0
    if g.trai is None and g.phai is None:
        return 1
    return dem_la(g.trai) + dem_la(g.phai)


def dem_mot_con(g):
    """[Bài 32]"""
    if g is None:
        return 0
    return ((g.trai is None) != (g.phai is None)) + dem_mot_con(g.trai) + dem_mot_con(g.phai)


def tong_nut(g):
    """[Bài 33]"""
    return 0 if g is None else g.gt + tong_nut(g.trai) + tong_nut(g.phai)


def tong_la(g):
    """[Bài 33]"""
    if g is None:
        return 0
    if g.trai is None and g.phai is None:
        return g.gt
    return tong_la(g.trai) + tong_la(g.phai)


def in_thut_dong(g, muc=0, nhan="", kq=None):
    """[Bài 34] Mỗi mức thụt thêm bốn dấu cách."""
    kq = [] if kq is None else kq
    if g is not None:
        kq.append(" " * 4 * muc + nhan + str(g.gt))
        if g.trai or g.phai:
            if g.trai:
                in_thut_dong(g.trai, muc + 1, "L: ", kq)
            else:
                kq.append(" " * 4 * (muc + 1) + "L: ∅")
            if g.phai:
                in_thut_dong(g.phai, muc + 1, "R: ", kq)
            else:
                kq.append(" " * 4 * (muc + 1) + "R: ∅")
    return kq


def tu_mang(a):
    """[GT 7.2.2] Cây gần đầy lưu bằng mảng -> cây liên kết (con 2i+1, 2i+2)."""
    def tao(i):
        return Nut(a[i], tao(2 * i + 1), tao(2 * i + 2)) if i < len(a) else None
    return tao(0)


def khoi_phuc_truoc_giua(truoc, giua):
    """[Bài 23, 37] Khôi phục cây từ dãy duyệt trước và duyệt giữa (giá trị khác nhau)."""
    if sorted(truoc) != sorted(giua) or len(set(giua)) != len(giua):
        raise ValueError("Hai dãy phải gồm cùng các giá trị và không trùng lặp.")
    vi_tri = {v: i for i, v in enumerate(giua)}
    it = iter(truoc)

    def xay(lo, hi):
        if lo > hi:
            return None
        v = next(it)
        k = vi_tri[v]
        if not lo <= k <= hi:
            raise ValueError("Hai dãy duyệt không tương thích.")
        return Nut(v, xay(lo, k - 1), xay(k + 1, hi))

    return xay(0, len(giua) - 1)


def giong_nhau(a, b):
    """[Bài 44] Cùng hình dạng và cùng giá trị."""
    if a is None or b is None:
        return a is b
    return a.gt == b.gt and giong_nhau(a.trai, b.trai) and giong_nhau(a.phai, b.phai)


def la_cay_con(lon, nho):
    """[Bài 44] nho có phải cây con (toàn bộ một nhánh) của lon không."""
    if nho is None:
        return True
    if lon is None:
        return False
    return giong_nhau(lon, nho) or la_cay_con(lon.trai, nho) or la_cay_con(lon.phai, nho)


def lca_tong_quat(g, a, b):
    """[Bài 43, AN Ch.8] Tổ tiên chung gần nhất trong cây nhị phân bất kỳ (a, b có trong cây)."""
    if g is None or g.gt in (a, b):
        return g
    t, p = lca_tong_quat(g.trai, a, b), lca_tong_quat(g.phai, a, b)
    return g if t and p else (t or p)


# ==============================================================================
# 7.4 CÂY NHỊ PHÂN TÌM KIẾM
# ==============================================================================

def chen(g, gt):
    if g is None:
        return Nut(gt)
    if gt < g.gt:
        g.trai = chen(g.trai, gt)
    elif gt > g.gt:
        g.phai = chen(g.phai, gt)
    return g


def chen_lap(g, gt):
    """Chèn không đệ quy (dùng cho cây suy biến rất cao)."""
    moi = Nut(gt)
    if g is None:
        return moi
    u = g
    while True:
        if gt == u.gt:
            return g
        nhanh = "trai" if gt < u.gt else "phai"
        if getattr(u, nhanh) is None:
            setattr(u, nhanh, moi)
            return g
        u = getattr(u, nhanh)


def xay_bst(day):
    g = None
    for x in day:
        g = chen_lap(g, x)
    return g


def tim(g, gt):
    """[GT 7.4.1] Trả về (tìm thấy?, đường đi các giá trị đã so sánh)."""
    duong = []
    while g is not None:
        duong.append(g.gt)
        if gt == g.gt:
            return True, duong
        g = g.trai if gt < g.gt else g.phai
    return False, duong


def nho_nhat(g):
    while g.trai is not None:
        g = g.trai
    return g


def lon_nhat(g):
    while g.phai is not None:
        g = g.phai
    return g


def xoa(g, gt, nhat_ky=None):
    """[GT 7.4.3] Ba trường hợp; nhat_ky (list) nhận tên trường hợp đã gặp."""
    if g is None:
        if nhat_ky is not None:
            nhat_ky.append("không có trong cây")
        return None
    if gt < g.gt:
        g.trai = xoa(g.trai, gt, nhat_ky)
    elif gt > g.gt:
        g.phai = xoa(g.phai, gt, nhat_ky)
    else:
        if g.trai is None or g.phai is None:
            if nhat_ky is not None and not nhat_ky:
                nhat_ky.append("nút lá" if g.trai is None and g.phai is None else "một con")
            return g.phai if g.trai is None else g.trai
        kv = nho_nhat(g.phai)
        if nhat_ky is not None and not nhat_ky:
            nhat_ky.append(f"hai con, kế vị {kv.gt}")
        g.gt = kv.gt
        g.phai = xoa(g.phai, kv.gt, nhat_ky)
    return g


def la_bst(g, lo=-math.inf, hi=math.inf):
    """[Bài 30, AN Ch.6] Kiểm tra theo khoảng (lo, hi), O(n): điều kiện áp dụng cho cả cây con."""
    if g is None:
        return True
    if not lo < g.gt < hi:
        return False
    return la_bst(g.trai, lo, g.gt) and la_bst(g.phai, g.gt, hi)


def la_bst_sai(g):
    """Cách kiểm tra SAI hay gặp: chỉ so với hai con trực tiếp (để đối chiếu)."""
    if g is None:
        return True
    if g.trai and g.trai.gt >= g.gt or g.phai and g.phai.gt <= g.gt:
        return False
    return la_bst_sai(g.trai) and la_bst_sai(g.phai)


def lca_bst(g, a, b):
    """[Bài 43] Trong BST: đi xuống tới khi a, b tách về hai phía."""
    while g:
        if a < g.gt and b < g.gt:
            g = g.trai
        elif a > g.gt and b > g.gt:
            g = g.phai
        else:
            return g
    return None


# ==============================================================================
# 7.5 CÂY AVL
# ==============================================================================

class NutA:
    __slots__ = ("gt", "trai", "phai", "h")

    def __init__(self, gt):
        self.gt, self.trai, self.phai, self.h = gt, None, None, 1


def _h(x):
    return 0 if x is None else x.h


def _cap_nhat(x):
    x.h = 1 + max(_h(x.trai), _h(x.phai))


def he_so_can_bang(x):
    return 0 if x is None else _h(x.trai) - _h(x.phai)


def quay_phai(y):
    x, t = y.trai, y.trai.phai
    x.phai, y.trai = y, t
    _cap_nhat(y)          # y giờ là con: cập nhật TRƯỚC
    _cap_nhat(x)
    return x


def quay_trai(x):
    y, t = x.phai, x.phai.trai
    y.trai, x.phai = x, t
    _cap_nhat(x)
    _cap_nhat(y)
    return y


def _can_bang_lai(g, nhat_ky):
    _cap_nhat(g)
    c = he_so_can_bang(g)
    if c > 1:
        if he_so_can_bang(g.trai) < 0:
            nhat_ky.append(f"Trái–Phải tại {g.gt}: quay trái ở {g.trai.gt}, quay phải ở {g.gt}")
            g.trai = quay_trai(g.trai)
        else:
            nhat_ky.append(f"Trái–Trái tại {g.gt}: quay phải")
        return quay_phai(g)
    if c < -1:
        if he_so_can_bang(g.phai) > 0:
            nhat_ky.append(f"Phải–Trái tại {g.gt}: quay phải ở {g.phai.gt}, quay trái ở {g.gt}")
            g.phai = quay_phai(g.phai)
        else:
            nhat_ky.append(f"Phải–Phải tại {g.gt}: quay trái")
        return quay_trai(g)
    return g


def chen_avl(g, gt, nhat_ky=None):
    """[GT 7.5] Chèn rồi cân bằng lại; nhat_ky nhận mô tả các phép quay.
    (Xét hệ số của con thay cho so sánh với giá trị vừa chèn: tương đương khi chèn,
    và dùng lại được cho phép xoá.)"""
    nhat_ky = [] if nhat_ky is None else nhat_ky
    if g is None:
        return NutA(gt)
    if gt < g.gt:
        g.trai = chen_avl(g.trai, gt, nhat_ky)
    elif gt > g.gt:
        g.phai = chen_avl(g.phai, gt, nhat_ky)
    else:
        return g
    return _can_bang_lai(g, nhat_ky)


def xoa_avl(g, gt, nhat_ky=None):
    """[Bài 38] Xoá như BST rồi cân bằng lại trên đường về gốc."""
    nhat_ky = [] if nhat_ky is None else nhat_ky
    if g is None:
        return None
    if gt < g.gt:
        g.trai = xoa_avl(g.trai, gt, nhat_ky)
    elif gt > g.gt:
        g.phai = xoa_avl(g.phai, gt, nhat_ky)
    else:
        if g.trai is None or g.phai is None:
            return g.trai or g.phai
        kv = nho_nhat(g.phai)
        g.gt = kv.gt
        g.phai = xoa_avl(g.phai, kv.gt, nhat_ky)
    return _can_bang_lai(g, nhat_ky)


def la_avl(g):
    """Kiểm tra: là BST, chiều cao lưu đúng, mọi hệ số trong {−1, 0, 1}."""
    def kt(x):
        if x is None:
            return True, 0
        a, ht = kt(x.trai)
        b, hp = kt(x.phai)
        return a and b and abs(ht - hp) <= 1 and x.h == 1 + max(ht, hp), 1 + max(ht, hp)
    return la_bst(g) and kt(g)[0]


def chieu_cao_avl_tang_dan(n):
    """[Ví dụ 7.2] Chèn 1..n theo thứ tự tăng vào AVL, trả về chiều cao."""
    g = None
    for i in range(1, n + 1):
        g = chen_avl(g, i)
    return _h(g)


def chieu_cao_bst(day):
    """Chiều cao BST thường (tính không đệ quy, an toàn cho cây suy biến)."""
    g = xay_bst(day)
    if g is None:
        return 0
    h, q = 0, deque([(g, 1)])
    while q:
        u, d = q.popleft()
        h = max(h, d)
        for c in (u.trai, u.phai):
            if c:
                q.append((c, d + 1))
    return h


# ==============================================================================
# 7.6 ĐỐNG
# ==============================================================================

class Dong:
    """[GT 7.6] Đống trên mảng. cuc_dai=True: đống cực đại; False: đống cực tiểu [Bài 36]."""

    def __init__(self, cuc_dai=True):
        self.a = []
        self.cuc_dai = cuc_dai

    def _truoc(self, x, y):
        """x phải đứng trên y?"""
        return x > y if self.cuc_dai else x < y

    def them(self, x):
        a = self.a
        a.append(x)
        i = len(a) - 1
        while i > 0 and self._truoc(a[i], a[(i - 1) // 2]):
            cha = (i - 1) // 2
            a[cha], a[i] = a[i], a[cha]
            i = cha

    def lay(self):
        a = self.a
        if not a:
            return None
        goc = a[0]
        a[0] = a[-1]
        a.pop()
        i, n = 0, len(a)
        while True:
            t, p, chon = 2 * i + 1, 2 * i + 2, i
            if t < n and self._truoc(a[t], a[chon]):
                chon = t
            if p < n and self._truoc(a[p], a[chon]):
                chon = p
            if chon == i:
                return goc
            a[i], a[chon] = a[chon], a[i]
            i = chon

    def __len__(self):
        return len(self.a)


def la_dong_cuc_dai(a):
    return all(a[(i - 1) // 2] >= a[i] for i in range(1, len(a)))


def _day_xuong(a, i, n, dem):
    while True:
        t, p, lon = 2 * i + 1, 2 * i + 2, i
        if t < n:
            dem[0] += 1
            if a[t] > a[lon]:
                lon = t
        if p < n:
            dem[0] += 1
            if a[p] > a[lon]:
                lon = p
        if lon == i:
            return
        a[i], a[lon] = a[lon], a[i]
        i = lon


def sap_xep_vun_dong(day):
    """[Nhận xét 7.4, Bài 40, AN Ch.35] Tại chỗ: xây đống O(n) từ dưới lên, rồi đổi gốc về cuối.
    Trả về (dãy tăng dần, số phép so sánh)."""
    a, dem = list(day), [0]
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        _day_xuong(a, i, n, dem)
    for cuoi in range(n - 1, 0, -1):
        a[0], a[cuoi] = a[cuoi], a[0]
        _day_xuong(a, 0, cuoi, dem)
    return a, dem[0]


def dijkstra_dong(ke_ts, s):
    """[Bài 36] Dijkstra dùng đống cực tiểu tự cài (cặp (d, đỉnh))."""
    d = [math.inf] * len(ke_ts)
    d[s] = 0
    h = Dong(cuc_dai=False)
    h.them((0, s))
    while len(h):
        du, u = h.lay()
        if du > d[u]:
            continue
        for v, w in ke_ts[u]:
            if du + w < d[v]:
                d[v] = du + w
                h.them((d[v], v))
    return d


def huffman_dong(van_ban):
    """[Bài 42] Mã Huffman với đống cực tiểu tự cài.
    Trả về (bảng mã, số bit sau nén, số bit UTF-8 ban đầu)."""
    tan_so = Counter(van_ban)
    if not tan_so:
        return {}, 0, 0
    h = Dong(cuc_dai=False)
    for i, (k, f) in enumerate(sorted(tan_so.items())):
        h.them((f, i, k))
    dem = len(tan_so)
    if dem == 1:
        ma = {next(iter(tan_so)): "0"}
    else:
        while len(h) > 1:
            f1, _, a = h.lay()
            f2, _, b = h.lay()
            h.them((f1 + f2, dem, (a, b)))
            dem += 1
        ma = {}

        def gan(x, tien_to):
            if isinstance(x, tuple):
                gan(x[0], tien_to + "0")
                gan(x[1], tien_to + "1")
            else:
                ma[x] = tien_to
        gan(h.lay()[2], "")
    bit = sum(tan_so[k] * len(m) for k, m in ma.items())
    return ma, bit, 8 * len(van_ban.encode("utf-8"))


class CayFenwick:
    """[Bài 41] Cây chỉ số nhị phân: cập nhật cộng và tổng tiền tố O(log n)."""

    def __init__(self, a):
        self.n = len(a)
        self.t = [0] * (self.n + 1)
        for i, x in enumerate(a):
            self.cong(i, x)

    def cong(self, i, delta):
        i += 1
        while i <= self.n:
            self.t[i] += delta
            i += i & -i

    def tien_to(self, i):
        """Tổng a[0..i-1]."""
        s = 0
        while i > 0:
            s += self.t[i]
            i -= i & -i
        return s

    def tong_doan(self, l, r):
        """Tổng a[l..r] (bao gồm hai đầu)."""
        return self.tien_to(r + 1) - self.tien_to(l)


class CayPhanDoan:
    """[Bài 41] Cây phân đoạn (lặp, kích thước 2n): gán một phần tử, tổng đoạn."""

    def __init__(self, a):
        self.n = len(a)
        self.t = [0] * self.n + list(a)
        for i in range(self.n - 1, 0, -1):
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def gan(self, i, x):
        i += self.n
        self.t[i] = x
        while i > 1:
            i //= 2
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def tong_doan(self, l, r):
        s, l, r = 0, l + self.n, r + self.n + 1
        while l < r:
            if l & 1:
                s += self.t[l]
                l += 1
            if r & 1:
                r -= 1
                s += self.t[r]
            l //= 2
            r //= 2
        return s


# ==============================================================================
# 7.7.1 CÂY QUYẾT ĐỊNH
# ==============================================================================

DU_LIEU_DI_CHOI = [  # Bảng 7.6
    {"thời tiết": "nắng", "gió": "nhẹ", "nhãn": "có"},
    {"thời tiết": "nắng", "gió": "mạnh", "nhãn": "không"},
    {"thời tiết": "mây", "gió": "nhẹ", "nhãn": "có"},
    {"thời tiết": "mây", "gió": "mạnh", "nhãn": "có"},
    {"thời tiết": "mưa", "gió": "nhẹ", "nhãn": "không"},
    {"thời tiết": "mưa", "gió": "mạnh", "nhãn": "không"},
    {"thời tiết": "nắng", "gió": "nhẹ", "nhãn": "có"},
    {"thời tiết": "mưa", "gió": "mạnh", "nhãn": "không"},
]


def gini(nhan):
    """[Định nghĩa 7.5] 1 − Σ p_i²."""
    n = len(nhan)
    return 0.0 if n == 0 else 1 - sum((c / n) ** 2 for c in Counter(nhan).values())


def entropy(nhan):
    """[Bài 46] −Σ p_i log2 p_i."""
    n = len(nhan)
    return -sum(c / n * math.log2(c / n) for c in Counter(nhan).values()) if n else 0.0


def _nhom_theo(mau, thuoc_tinh):
    nhom = {}
    for m in mau:
        nhom.setdefault(m[thuoc_tinh], []).append(m)
    return nhom


def do_hon_tap_chia(mau, thuoc_tinh, ham=gini):
    """Trung bình có trọng số của độ hỗn tạp các nhóm con (Gini_chia)."""
    n = len(mau)
    return sum(len(g) / n * ham([m["nhãn"] for m in g]) for g in _nhom_theo(mau, thuoc_tinh).values())


def gini_chia(mau, thuoc_tinh):
    return do_hon_tap_chia(mau, thuoc_tinh, gini)


def do_loi_thong_tin(mau, thuoc_tinh):
    """[Bài 46] Entropy ban đầu − entropy sau chia."""
    return entropy([m["nhãn"] for m in mau]) - do_hon_tap_chia(mau, thuoc_tinh, entropy)


def xay_cay_quyet_dinh(mau, thuoc_tinh, tieu_chi="gini", do_sau_toi_da=None, _sau=0):
    """[GT 7.7.1] Cây cho thuộc tính rời rạc. Lá: ("lá", nhãn đa số, số mẫu);
    nút trong: ("hỏi", thuộc tính, {giá trị: cây con}, nhãn đa số)."""
    nhan = [m["nhãn"] for m in mau]
    da_so = Counter(nhan).most_common(1)[0][0]
    if len(set(nhan)) == 1 or not thuoc_tinh or (do_sau_toi_da is not None and _sau >= do_sau_toi_da):
        return ("lá", da_so, len(mau))
    if tieu_chi == "gini":
        tot = min(thuoc_tinh, key=lambda a: (gini_chia(mau, a), thuoc_tinh.index(a)))
    else:
        tot = max(thuoc_tinh, key=lambda a: (do_loi_thong_tin(mau, a), -thuoc_tinh.index(a)))
    con_lai = [a for a in thuoc_tinh if a != tot]
    nhanh = {v: xay_cay_quyet_dinh(g, con_lai, tieu_chi, do_sau_toi_da, _sau + 1)
             for v, g in sorted(_nhom_theo(mau, tot).items())}
    return ("hỏi", tot, nhanh, da_so)


def in_cay_quyet_dinh(cay, muc=0, kq=None):
    kq = [] if kq is None else kq
    if cay[0] == "lá":
        kq[-1] += f" → {cay[1]}" if kq else ""
        if not kq:
            kq.append(f"→ {cay[1]}")
        return kq
    for v, con in cay[2].items():
        kq.append(" " * 4 * muc + f"{cay[1]} = {v}")
        in_cay_quyet_dinh(con, muc + 1, kq)
    return kq


def phan_loai_cay(cay, mau):
    while cay[0] == "hỏi":
        v = mau.get(cay[1])
        if v not in cay[2]:
            return cay[3]          # giá trị chưa gặp: trả nhãn đa số tại nút
        cay = cay[2][v]
    return cay[1]


# --- Thuộc tính liên tục [Bài 47–49] -------------------------------------------

def sinh_du_lieu_so(n, seed=0, nhieu=0.1):
    """Dữ liệu 2 chiều tổng hợp: nhãn 1 nếu (x−5)² + (y−5)² < 9, đảo nhãn với xác suất `nhieu`."""
    rng = random.Random(seed)
    X, y = [], []
    for _ in range(n):
        a, b = rng.uniform(0, 10), rng.uniform(0, 10)
        lab = int((a - 5) ** 2 + (b - 5) ** 2 < 9)
        if rng.random() < nhieu:
            lab = 1 - lab
        X.append((a, b))
        y.append(lab)
    return X, y


def nguong_tot_nhat(X, y, chi_so):
    """[Bài 47] Thử mọi ngưỡng (trung điểm hai giá trị liên tiếp), trả về (Gini_chia, ngưỡng)."""
    cap = sorted(zip((x[chi_so] for x in X), y))
    n = len(cap)
    tong = Counter(y)
    trai = Counter()
    tot = (math.inf, None)
    for i in range(n - 1):
        trai[cap[i][1]] += 1
        if cap[i][0] == cap[i + 1][0]:
            continue
        nt = i + 1
        phai = {k: tong[k] - trai[k] for k in tong}
        g = nt / n * (1 - sum((c / nt) ** 2 for c in trai.values())) + \
            (n - nt) / n * (1 - sum((c / (n - nt)) ** 2 for c in phai.values()))
        if g < tot[0]:
            tot = (g, (cap[i][0] + cap[i + 1][0]) / 2)
    return tot


def xay_cay_so(X, y, do_sau_toi_da=None, chi_so_dung=None, rng=None, _sau=0):
    """Cây với thuộc tính số. chi_so_dung: số thuộc tính chọn ngẫu nhiên mỗi nút (rừng ngẫu nhiên)."""
    da_so = Counter(y).most_common(1)[0][0]
    if len(set(y)) == 1 or (do_sau_toi_da is not None and _sau >= do_sau_toi_da) or len(y) < 2:
        return ("lá", da_so)
    cac = list(range(len(X[0])))
    if chi_so_dung:
        cac = rng.sample(cac, chi_so_dung)
    ung_vien = [(g, jj, t) for jj in cac for g, t in [nguong_tot_nhat(X, y, jj)] if t is not None]
    if not ung_vien:
        return ("lá", da_so)
    _, j, t = min(ung_vien)
    L = [i for i in range(len(y)) if X[i][j] <= t]
    R = [i for i in range(len(y)) if X[i][j] > t]
    return ("chia", j, t,
            xay_cay_so([X[i] for i in L], [y[i] for i in L], do_sau_toi_da, chi_so_dung, rng, _sau + 1),
            xay_cay_so([X[i] for i in R], [y[i] for i in R], do_sau_toi_da, chi_so_dung, rng, _sau + 1))


def du_doan_so(cay, x):
    while cay[0] == "chia":
        cay = cay[3] if x[cay[1]] <= cay[2] else cay[4]
    return cay[1]


def do_chinh_xac(du_doan, y):
    return sum(a == b for a, b in zip(du_doan, y)) / len(y)


def rung_ngau_nhien(X, y, so_cay=25, seed=0, do_sau_toi_da=None):
    """[Bài 49] Mỗi cây học trên mẫu bootstrap, mỗi nút xét 1 thuộc tính ngẫu nhiên; bỏ phiếu."""
    rng = random.Random(seed)
    rung = []
    for _ in range(so_cay):
        idx = [rng.randrange(len(y)) for _ in range(len(y))]
        rung.append(xay_cay_so([X[i] for i in idx], [y[i] for i in idx], do_sau_toi_da, 1, rng))
    return rung


def du_doan_rung(rung, x):
    return Counter(du_doan_so(c, x) for c in rung).most_common(1)[0][0]


# ==============================================================================
# 7.7.2–7.7.4 MINIMAX VÀ CẮT TỈA ALPHA-BETA
# ==============================================================================

def minimax_cay(la, nhanh, la_max=True):
    """[Bài 28] Cây trò chơi đầy với `nhanh` con mỗi nút, lá cho theo thứ tự trái sang phải.
    Trả về (giá trị minimax, giá trị alpha-beta, chỉ số các lá bị cắt bỏ)."""
    n = len(la)
    sau = round(math.log(n, nhanh)) if n > 1 else 0
    if nhanh ** sau != n:
        raise ValueError(f"Số lá ({n}) phải là luỹ thừa của số nhánh ({nhanh}).")

    def mm(lo, kt, lmax):
        if kt - lo == 1:
            return la[lo]
        b = (kt - lo) // nhanh
        vals = [mm(lo + i * b, lo + (i + 1) * b, not lmax) for i in range(nhanh)]
        return max(vals) if lmax else min(vals)

    da_xet = set()

    def ab(lo, kt, lmax, a, be):
        if kt - lo == 1:
            da_xet.add(lo)
            return la[lo]
        b = (kt - lo) // nhanh
        tot = -math.inf if lmax else math.inf
        for i in range(nhanh):
            v = ab(lo + i * b, lo + (i + 1) * b, not lmax, a, be)
            if lmax:
                tot, a = max(tot, v), max(a, max(tot, v))
            else:
                tot, be = min(tot, v), min(be, min(tot, v))
            if be <= a:
                break
        return tot

    return mm(0, n, la_max), ab(0, n, la_max, -math.inf, math.inf), [i for i in range(n) if i not in da_xet]


HANG_3 = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
THU_TU_UU_TIEN = [4, 0, 2, 6, 8, 1, 3, 5, 7]   # [Bài 51] giữa, góc, cạnh


def _cac_hang(k):
    """Mọi hàng thắng (k quân liên tiếp) trên bàn k×k."""
    hang = [tuple(r * k + c for c in range(k)) for r in range(k)]
    hang += [tuple(r * k + c for r in range(k)) for c in range(k)]
    hang += [tuple(i * k + i for i in range(k)), tuple(i * k + k - 1 - i for i in range(k))]
    return hang


def thang(b, p, hang=HANG_3):
    for h in hang:
        for i in h:
            if b[i] != p:
                break
        else:                           # không gặp break: cả hàng là quân p
            return True
    return False


class CoCaro:
    """[GT 7.7.4, Bài 7.2 phần 2, Bài 50–53] Minimax/alpha-beta trên bàn k×k thắng k quân."""

    def __init__(self, k=3):
        self.k = k
        self.hang = HANG_3 if k == 3 else _cac_hang(k)
        self.so_nut = 0

    def ket_thuc(self, b):
        if thang(b, "X", self.hang):
            return 1
        if thang(b, "O", self.hang):
            return -1
        if " " not in b:
            return 0
        return None

    def luong_gia(self, b):
        """[Bài 52] Số hàng còn mở cho X trừ số hàng còn mở cho O, chia để nằm trong (−1, 1)."""
        mo_x = sum(all(b[i] != "O" for i in h) for h in self.hang)
        mo_o = sum(all(b[i] != "X" for i in h) for h in self.hang)
        return (mo_x - mo_o) / (len(self.hang) + 1)

    def minimax(self, b, la_X, thu_tu=None, sau=None):
        self.so_nut += 1
        kt = self.ket_thuc(b)
        if kt is not None:
            return kt
        if sau == 0:
            return self.luong_gia(b)
        tot = -2 if la_X else 2
        for i in thu_tu or range(len(b)):
            if b[i] == " ":
                b[i] = "X" if la_X else "O"
                v = self.minimax(b, not la_X, thu_tu, None if sau is None else sau - 1)
                b[i] = " "
                tot = max(tot, v) if la_X else min(tot, v)
        return tot

    def alpha_beta(self, b, la_X, alpha=-2, beta=2, thu_tu=None, sau=None, bo_nho=None):
        """bo_nho (dict): bảng ghi nhớ thế cờ [Bài 53], lưu kèm loại cận (chính xác/dưới/trên)."""
        self.so_nut += 1
        kt = self.ket_thuc(b)
        if kt is not None:
            return kt
        if sau == 0:
            return self.luong_gia(b)
        khoa = None
        if bo_nho is not None:
            khoa = ("".join(b), la_X, sau)
            if khoa in bo_nho:
                loai, v = bo_nho[khoa]
                if loai == 0 or (loai == 1 and v >= beta) or (loai == -1 and v <= alpha):
                    return v
        a0, b0 = alpha, beta
        tot = -2 if la_X else 2
        for i in thu_tu or range(len(b)):
            if b[i] == " ":
                b[i] = "X" if la_X else "O"
                v = self.alpha_beta(b, not la_X, alpha, beta, thu_tu, None if sau is None else sau - 1, bo_nho)
                b[i] = " "
                if la_X:
                    tot = max(tot, v)
                    alpha = max(alpha, tot)
                else:
                    tot = min(tot, v)
                    beta = min(beta, tot)
                if beta <= alpha:
                    break
        if bo_nho is not None:
            loai = 1 if tot >= b0 else (-1 if tot <= a0 else 0)
            bo_nho[khoa] = (loai, tot)
        return tot

    def nuoc_tot_nhat(self, b, la_X):
        """Máy chọn nước đi (alpha-beta, thứ tự ưu tiên giữa–góc–cạnh khi k = 3)."""
        thu_tu = THU_TU_UU_TIEN if self.k == 3 else None
        tot, nuoc = None, None
        for i in thu_tu or range(len(b)):
            if b[i] == " ":
                b[i] = "X" if la_X else "O"
                v = self.alpha_beta(b, not la_X, thu_tu=thu_tu)
                b[i] = " "
                if tot is None or (v > tot if la_X else v < tot):
                    tot, nuoc = v, i
        return nuoc, tot


def dem_nut_caro(thuat_toan="minimax", thu_tu=None, bo_nho=False, b=None):
    """Trả về (giá trị, số nút) khi giải cờ ca-rô 3×3 từ thế b (mặc định: bàn trống, X đi)."""
    b = list(b or " " * 9)
    la_X = b.count("X") == b.count("O")
    g = CoCaro(3)
    if thuat_toan == "minimax":
        v = g.minimax(b, la_X, thu_tu)
    else:
        v = g.alpha_beta(b, la_X, thu_tu=thu_tu, bo_nho={} if bo_nho else None)
    return v, g.so_nut


def the_co_ngau_nhien(so_nuoc, rng):
    """[Bài 7.2 phần 2.3] Đi ngẫu nhiên so_nuoc nước từ bàn trống (dừng nếu ván kết thúc)."""
    b, g = [" "] * 9, CoCaro(3)
    for t in range(so_nuoc):
        if g.ket_thuc(b) is not None:
            break
        b[rng.choice([i for i in range(9) if b[i] == " "])] = "X" if t % 2 == 0 else "O"
    return b


# ==============================================================================
# DANH MỤC
# ==============================================================================

def _cay_ra_luoi(g):
    """Vẽ cây vào lưới: hàng = mức, cột = vị trí duyệt giữa."""
    if g is None:
        return None
    vi_tri, cot = {}, [0]

    def gan(u, muc):
        if u is None:
            return
        gan(u.trai, muc + 1)
        vi_tri[id(u)] = (muc, cot[0])
        cot[0] += 1
        gan(u.phai, muc + 1)

    gan(g, 0)
    if cot[0] > 40:
        return None
    H = max(m for m, _ in vi_tri.values()) + 1
    o = [["" for _ in range(cot[0])] for _ in range(H)]
    st = [g]
    while st:
        u = st.pop()
        m, c = vi_tri[id(u)]
        o[m][c] = str(u.gt)
        st += [x for x in (u.trai, u.phai) if x]
    return {"kieu": "cay", "o": o, "tieu_de": "Hàng = mức, cột = thứ tự duyệt giữa"}


def _thong_tin_cay(g):
    return [f"Duyệt trước: {duyet_truoc(g)}", f"Duyệt giữa:  {duyet_giua(g)}", f"Duyệt sau:   {duyet_sau(g)}",
            f"Theo mức:    {duyet_theo_muc(g)}",
            f"Số nút {dem_nut(g)}, số lá {dem_la(g)}, nút một con {dem_mot_con(g)}, "
            f"tổng nút {tong_nut(g)}, tổng lá {tong_la(g)}"]


def _chay_bst(p):
    day = day_so(p, "day", "50 30 70 20 40 60 80", toi_da=200)
    xoa_ds = day_so(p, "xoa", "20 30 70", toi_da=50)
    x = so_nguyen(p, "tim", 40, -10 ** 9, 10 ** 9)
    g = xay_bst(day)
    if chieu_cao_bst(day) > 300:
        raise ValueError("Cây quá cao để hiển thị (tối đa 300 mức).")
    kq = [f"Chèn {day}"] + _thong_tin_cay(g)
    co, duong = tim(g, x)
    kq.append(f"Tìm {x}: {'thấy' if co else 'không thấy'}, đường so sánh {duong}")
    if g:
        kq.append(f"Nhỏ nhất {nho_nhat(g).gt}, lớn nhất {lon_nhat(g).gt}; là BST: {la_bst(g)}")
    for v in xoa_ds:
        nk = []
        g = xoa(g, v, nk)
        kq.append(f"Xoá {v} ({nk[0]}): duyệt giữa {duyet_giua(g)}, duyệt trước {duyet_truoc(g)}")
    kq += ["Cây (thụt đầu dòng):"] + in_thut_dong(g)
    return {"so_luong": chieu_cao(g), "cong_thuc": "Chiều cao cây (số nút trên đường dài nhất)",
            "ket_qua": kq, "luoi": _cay_ra_luoi(g)}


def _chay_khoi_phuc(p):
    truoc = day_so(p, "truoc", "50 30 20 40 70 60 80")
    giua = day_so(p, "giua", "20 30 40 50 60 70 80")
    g = khoi_phuc_truoc_giua(truoc, giua)
    a = so_nguyen(p, "a", 20, -10 ** 9, 10 ** 9)
    b = so_nguyen(p, "b", 40, -10 ** 9, 10 ** 9)
    kq = [f"Duyệt sau: {duyet_sau(g)}", f"Theo mức: {duyet_theo_muc(g)}",
          f"Là cây nhị phân tìm kiếm: {la_bst(g)} (kiểm tra sai chỉ nhìn hai con: {la_bst_sai(g)})"]
    if a in giua and b in giua:
        kq.append(f"Tổ tiên chung gần nhất của {a} và {b}: {lca_tong_quat(g, a, b).gt}")
    kq.append(f"Duyệt khử đệ quy: trước {duyet_truoc_lap(g)}, giữa {duyet_giua_lap(g)}, sau {duyet_sau_lap(g)}")
    return {"so_luong": chieu_cao(g), "cong_thuc": "Chiều cao cây khôi phục", "ket_qua": kq + in_thut_dong(g),
            "luoi": _cay_ra_luoi(g)}


def _chay_avl(p):
    day = day_so(p, "day", "10 20 30 40 50 25", toi_da=200)
    xoa_ds = day_so(p, "xoa", "", toi_da=50)
    g, hang = None, []
    for x in day:
        nk = []
        g = chen_avl(g, x, nk)
        hang.append([f"chèn {x}", "; ".join(nk) or "—", g.gt, _h(g), " ".join(map(str, duyet_truoc(g)))])
    for x in xoa_ds:
        nk = []
        g = xoa_avl(g, x, nk)
        hang.append([f"xoá {x}", "; ".join(nk) or "—", g.gt if g else "∅", _h(g), " ".join(map(str, duyet_truoc(g)))])
    return {"so_luong": _h(g), "cong_thuc": "Chiều cao cây AVL", "ghi_chu": f"Cây BST thường cùng dãy chèn cao {chieu_cao_bst(day)}.",
            "bang": {"cot": ["Thao tác", "Phép quay", "Gốc", "Chiều cao", "Duyệt trước"], "hang": hang},
            "luoi": _cay_ra_luoi(g)}


def _chay_chieu_cao(p):
    n_max = so_nguyen(p, "n_max", 10000, 10, 20000)
    seed = so_nguyen(p, "seed", 1, 0, 10 ** 9)
    hang = []
    n = 10
    while n <= n_max:
        rng = random.Random(seed)
        ngau = list(range(1, n + 1))
        rng.shuffle(ngau)
        hang.append([n, n, chieu_cao_bst(ngau), chieu_cao_avl_tang_dan(n), math.ceil(math.log2(n + 1)),
                     round(1.44 * math.log2(n), 2)])
        n *= 10
    return {"so_luong": hang[-1][3], "cong_thuc": f"Chiều cao AVL khi chèn 1..{hang[-1][0]} tăng dần",
            "bang": {"cot": ["n", "BST, chèn tăng dần", "BST, ngẫu nhiên", "AVL, chèn tăng dần", "⌈log₂(n+1)⌉", "1,44·log₂ n"],
                     "hang": hang}}


def _chay_dong(p):
    day = day_so(p, "day", "3 9 2 15 7 1 20", toi_da=200)
    them = day_so(p, "them", "18", toi_da=20)
    h, hang = Dong(), []
    for x in day:
        h.them(x)
        hang.append([f"thêm {x}", str(h.a)])
    for x in them:
        h.them(x)
        hang.append([f"thêm {x}", str(h.a)])
    m = h.lay()
    hang.append([f"lấy ra {m}", str(h.a)])
    h2 = Dong()
    for x in day + them:
        h2.them(x)
    ra = [h2.lay() for _ in range(len(h2))]
    sx, ss = sap_xep_vun_dong(day + them)
    return {"so_luong": m, "cong_thuc": "Phần tử lớn nhất lấy ra khỏi đống",
            "ket_qua": [f"Lấy ra liên tiếp: {ra}", f"Sắp xếp vun đống tại chỗ: {sx} ({ss} phép so sánh)",
                        f"Mảng ban đầu {day} có phải đống cực đại: {la_dong_cuc_dai(day)}"],
            "bang": {"cot": ["Thao tác", "Mảng"], "hang": hang}}


def _chay_fenwick(p):
    a = day_so(p, "day", "5 2 9 -3 5 20 10 -7 2 3", toi_da=1000, toi_thieu=1)
    l = so_nguyen(p, "l", 2, 0, len(a) - 1)
    r = so_nguyen(p, "r", 6, l, len(a) - 1)
    i = so_nguyen(p, "i", 4, 0, len(a) - 1)
    x = so_nguyen(p, "x", 100, -10 ** 12, 10 ** 12)
    fw, st = CayFenwick(a), CayPhanDoan(a)
    truoc = fw.tong_doan(l, r)
    fw.cong(i, x - a[i])
    st.gan(i, x)
    sau = fw.tong_doan(l, r)
    return {"so_luong": sau, "cong_thuc": f"Tổng a[{l}..{r}] sau khi gán a[{i}] = {x}",
            "ket_qua": [f"Trước cập nhật: {truoc}", f"Cây phân đoạn cho: {st.tong_doan(l, r)}",
                        f"Kiểm tra trực tiếp: {sum((a[:i] + [x] + a[i + 1:])[l:r + 1])}"]}


def _chay_huffman(p):
    vb = chuoi(p, "van_ban", "học học nữa học mãi, cấu trúc dữ liệu và giải thuật", 5000)
    ma, bit, goc = huffman_dong(vb)
    hang = sorted(([repr(k), vb.count(k), m] for k, m in ma.items()), key=lambda r: (-r[1], r[0]))
    return {"so_luong": bit, "cong_thuc": f"Số bit sau nén (UTF-8 ban đầu: {goc} bit, tỉ lệ {bit / goc:.1%})" if goc else "Văn bản rỗng",
            "bang": {"cot": ["Ký tự", "Tần số", "Mã"], "hang": hang}}


def _chay_cay_quyet_dinh(p):
    tieu_chi = chuoi(p, "tieu_chi", "gini", 10).strip().lower()
    if tieu_chi not in ("gini", "entropy"):
        raise ValueError("Tiêu chí là 'gini' hoặc 'entropy'.")
    mau_moi = chuoi(p, "mau", "nắng-mạnh; mây-nhẹ", 200)
    tt = ["thời tiết", "gió"]
    D = DU_LIEU_DI_CHOI
    cay = xay_cay_quyet_dinh(D, tt, tieu_chi)
    hang = [["Toàn tập", round(gini([m["nhãn"] for m in D]), 4), round(entropy([m["nhãn"] for m in D]), 4), ""]]
    for a in tt:
        hang.append([f"Chia theo {a}", round(gini_chia(D, a), 4), round(do_hon_tap_chia(D, a, entropy), 4),
                     round(do_loi_thong_tin(D, a), 4)])
    kq = ["Cây học được:"] + in_cay_quyet_dinh(cay)
    for s in mau_moi.split(";"):
        if s.strip():
            parts = [x.strip() for x in s.split("-")]
            if len(parts) != 2:
                raise ValueError("Mẫu mới viết dạng thời_tiết-gió, cách nhau bởi dấu chấm phẩy.")
            kq.append(f"Mẫu ({parts[0]}, {parts[1]}) → {phan_loai_cay(cay, dict(zip(tt, parts)))}")
    return {"so_luong": cay[1], "cong_thuc": "Thuộc tính được chọn làm gốc",
            "bang": {"cot": ["", "Gini", "Entropy", "Độ lợi thông tin"], "hang": hang}, "ket_qua": kq}


def _chay_qua_khop(p):
    n = so_nguyen(p, "n", 300, 20, 2000)
    nhieu = so_nguyen(p, "nhieu", 10, 0, 45) / 100
    seed = so_nguyen(p, "seed", 0, 0, 10 ** 9)
    Xh, yh = sinh_du_lieu_so(n, seed, nhieu)
    Xk, yk = sinh_du_lieu_so(n, seed + 1, nhieu)
    hang = []
    for d in range(1, 11):
        c = xay_cay_so(Xh, yh, d)
        hang.append([d, f"{do_chinh_xac([du_doan_so(c, x) for x in Xh], yh):.3f}",
                     f"{do_chinh_xac([du_doan_so(c, x) for x in Xk], yk):.3f}"])
    rung = rung_ngau_nhien(Xh, yh, 25, seed)
    acc_rung = do_chinh_xac([du_doan_rung(rung, x) for x in Xk], yk)
    tot = max(hang, key=lambda r: r[2])
    return {"so_luong": tot[0], "cong_thuc": "Độ sâu tối đa cho độ chính xác kiểm tra cao nhất",
            "ghi_chu": f"Rừng ngẫu nhiên 25 cây (bootstrap): độ chính xác kiểm tra {acc_rung:.3f}. "
                       "Dữ liệu: điểm trong hình tròn bán kính 3 tâm (5, 5) là lớp 1, có nhiễu nhãn.",
            "bang": {"cot": ["Độ sâu tối đa", "Chính xác (huấn luyện)", "Chính xác (kiểm tra)"], "hang": hang}}


def _chay_minimax_cay(p):
    la = day_so(p, "la", "3 12 8 2 4 6 14 5 2", toi_da=729, toi_thieu=1)
    nhanh = so_nguyen(p, "nhanh", 3, 2, 9)
    v, vab, cat = minimax_cay(la, nhanh)
    return {"so_luong": v, "cong_thuc": "Giá trị minimax của gốc (gốc là người chơi max)",
            "ket_qua": [f"Alpha-beta cho cùng giá trị: {vab}",
                        f"Các lá bị cắt bỏ (chỉ số từ 0): {cat or 'không có'}" + (f" — giá trị {[la[i] for i in cat]}" if cat else "")]}


def _chay_caro(p):
    the = chuoi(p, "the_co", "", 9).replace(".", " ").replace("_", " ").upper().ljust(9)
    if any(c not in "XO " for c in the) or not 0 <= the.count("X") - the.count("O") <= 1:
        raise ValueError("Thế cờ là 9 ký tự X, O, dấu chấm; X đi trước nên số X bằng hoặc hơn O một quân.")
    hang = []
    for ten, kw in [("Minimax", dict(thuat_toan="minimax")),
                    ("Alpha-beta", dict(thuat_toan="ab")),
                    ("Alpha-beta, thứ tự giữa–góc–cạnh (Bài 51)", dict(thuat_toan="ab", thu_tu=THU_TU_UU_TIEN)),
                    ("Alpha-beta + bảng ghi nhớ (Bài 53)", dict(thuat_toan="ab", bo_nho=True))]:
        v, n = dem_nut_caro(b=the, **kw)
        hang.append([ten, f"{n:,}".replace(",", " "), v])
    b = list(the)
    g = CoCaro(3)
    kq = []
    if g.ket_thuc(b) is None:
        nuoc, val = g.nuoc_tot_nhat(b, b.count("X") == b.count("O"))
        kq.append(f"Máy ({'X' if b.count('X') == b.count('O') else 'O'}) chọn ô {nuoc} (hàng {nuoc // 3}, cột {nuoc % 3}), giá trị {val}")
        b[nuoc] = "X" if b.count("X") == b.count("O") else "O"
    return {"so_luong": hang[0][2], "cong_thuc": "Giá trị thế cờ (1: X thắng, 0: hoà, −1: O thắng)",
            "bang": {"cot": ["Thuật toán", "Số nút sinh ra", "Giá trị"], "hang": hang}, "ket_qua": kq,
            "luoi": {"kieu": "co", "o": [[b[r * 3 + c] for c in range(3)] for r in range(3)], "tieu_de": "Thế cờ sau nước đi của máy"}}


def _chay_caro_4(p):
    sau_max = so_nguyen(p, "do_sau", 3, 1, 4)
    hang = []
    for d in range(1, sau_max + 1):
        g1, g2 = CoCaro(4), CoCaro(4)
        v1 = g1.minimax([" "] * 16, True, sau=d)
        v2 = g2.alpha_beta([" "] * 16, True, sau=d)
        hang.append([d, f"{g1.so_nut:,}".replace(",", " "), f"{g2.so_nut:,}".replace(",", " "), round(v1, 4), round(v2, 4)])
    return {"so_luong": hang[-1][2], "cong_thuc": f"Số nút alpha-beta ở độ sâu {sau_max}",
            "ghi_chu": "Hàm lượng giá: (số hàng còn mở cho X − số hàng còn mở cho O)/11. Độ sâu 5, 7 quá chậm cho web (cờ 4×4 có 16! thế).",
            "bang": {"cot": ["Độ sâu", "Minimax", "Alpha-beta", "Giá trị minimax", "Giá trị alpha-beta"], "hang": hang}}


DANH_MUC = {
    "bst":            ("Cây nhị phân tìm kiếm: chèn, tìm, xoá, duyệt", "Cây nhị phân & BST", "GT 7.3–7.4, Bảng 7.2, Ví dụ 7.1, Bài 21–22, 29–34; AN Ch.5, 7",
                       [("day", "Dãy chèn", "50 30 70 20 40 60 80"), ("tim", "Giá trị cần tìm", 40), ("xoa", "Dãy cần xoá", "20 30 70")], _chay_bst),
    "khoi_phuc_cay":  ("Khôi phục cây từ duyệt trước + giữa, LCA, kiểm tra BST", "Cây nhị phân & BST", "GT Bài 23, 30, 35, 37, 43; AN Ch.6, 8",
                       [("truoc", "Duyệt trước", "50 30 20 40 70 60 80"), ("giua", "Duyệt giữa", "20 30 40 50 60 70 80"), ("a", "Nút a", 20), ("b", "Nút b", 40)], _chay_khoi_phuc),
    "avl":            ("Cây AVL: chèn, xoá và các phép quay", "Cây cân bằng", "GT 7.5, Bảng 7.4, Bài 24, 38",
                       [("day", "Dãy chèn", "10 20 30 40 50 25"), ("xoa", "Dãy cần xoá", "")], _chay_avl),
    "chieu_cao":      ("Chiều cao BST thường và AVL", "Cây cân bằng", "GT Bảng 7.3, Ví dụ 7.2, Bài 7.1",
                       [("n_max", "n lớn nhất (≤ 20000)", 10000), ("seed", "Seed (dãy ngẫu nhiên)", 1)], _chay_chieu_cao),
    "dong":           ("Đống cực đại và sắp xếp vun đống", "Đống & cây đoạn", "GT 7.6, Ví dụ 7.3, Bài 25, 40; AN Ch.35",
                       [("day", "Dãy thêm vào đống", "3 9 2 15 7 1 20"), ("them", "Thêm tiếp", "18")], _chay_dong),
    "fenwick":        ("Cây Fenwick và cây phân đoạn", "Đống & cây đoạn", "GT Bài 41",
                       [("day", "Mảng", "5 2 9 -3 5 20 10 -7 2 3"), ("l", "l", 2), ("r", "r", 6), ("i", "Vị trí gán i", 4), ("x", "Giá trị mới", 100)], _chay_fenwick),
    "huffman_dong":   ("Mã Huffman bằng đống cực tiểu", "Đống & cây đoạn", "GT Bài 42; AN Ch.17",
                       [("van_ban", "Văn bản", "học học nữa học mãi, cấu trúc dữ liệu và giải thuật")], _chay_huffman),
    "cay_quyet_dinh": ("Cây quyết định: Gini và entropy", "Cây quyết định", "GT 7.7.1, Ví dụ 7.4, Bảng 7.6, Bài 7.2, 26–27, 45–46",
                       [("tieu_chi", "Tiêu chí (gini/entropy)", "gini"), ("mau", "Mẫu mới (thời_tiết-gió; …)", "nắng-mạnh; mây-nhẹ")], _chay_cay_quyet_dinh),
    "qua_khop":       ("Thuộc tính liên tục, quá khớp, rừng ngẫu nhiên", "Cây quyết định", "GT Bài 47–49",
                       [("n", "Số mẫu mỗi tập", 300), ("nhieu", "% nhiễu nhãn", 10), ("seed", "Seed", 0)], _chay_qua_khop),
    "minimax_cay":    ("Minimax và alpha-beta trên cây cho sẵn", "Minimax & alpha-beta", "GT 7.7.2–7.7.3, Hình 7.7, Bài 28",
                       [("la", "Các lá (trái → phải)", "3 12 8 2 4 6 14 5 2"), ("nhanh", "Số nhánh mỗi nút", 3)], _chay_minimax_cay),
    "caro":           ("Cờ ca-rô 3×3: minimax, alpha-beta, chơi với máy", "Minimax & alpha-beta", "GT 7.7.4, Bảng 7.7, Bài 7.2, 50, 51, 53",
                       [("the_co", "Thế cờ (9 ký tự X/O/., để trống = bàn trống)", "")], _chay_caro),
    "caro_4":         ("Cờ ca-rô 4×4 giới hạn độ sâu", "Minimax & alpha-beta", "GT Bài 52",
                       [("do_sau", "Độ sâu tối đa (≤ 4)", 3)], _chay_caro_4),
}
