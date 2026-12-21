"""
CHƯƠNG 5 — DANH SÁCH, NGĂN XẾP, HÀNG ĐỢI  [GT 5.1–5.6]
"""

import random
import re
from collections import deque

from ._chung import so_nguyen, day_so, chuoi


# ==============================================================================
# 5.2 DANH SÁCH LIÊN KẾT ĐƠN  [Bài 5.1, 19–23]
# ==============================================================================

class Nut:
    __slots__ = ("gia_tri", "tiep")

    def __init__(self, gia_tri, tiep=None):
        self.gia_tri = gia_tri
        self.tiep = tiep


class DanhSachLienKet:
    """[GT 5.2] Danh sách liên kết đơn có con trỏ đầu, cuối và biến đếm số nút."""

    def __init__(self, gia_tri=()):
        self.dau = None
        self.cuoi = None
        self.so_nut = 0
        for v in gia_tri:
            self.them_cuoi(v)

    def them_dau(self, x):
        """[5.2.3.1] O(1)."""
        self.dau = Nut(x, self.dau)
        if self.cuoi is None:
            self.cuoi = self.dau
        self.so_nut += 1

    def them_cuoi(self, x):
        """[5.2.3.3] O(1) nhờ con trỏ cuối."""
        nut = Nut(x)
        if self.cuoi is None:
            self.dau = self.cuoi = nut
        else:
            self.cuoi.tiep = nut
            self.cuoi = nut
        self.so_nut += 1

    def chen_sau(self, nut, x):
        """[5.2.3.2] Gán nut_moi.tiep TRƯỚC rồi mới gán nut.tiep — đảo thứ tự là mất đuôi."""
        moi = Nut(x)
        moi.tiep = nut.tiep
        nut.tiep = moi
        if nut is self.cuoi:
            self.cuoi = moi
        self.so_nut += 1

    def tim(self, x):
        """Tìm tuần tự, trả về nút đầu tiên có giá trị x hoặc None."""
        p = self.dau
        while p is not None and p.gia_tri != x:
            p = p.tiep
        return p

    def xoa(self, x):
        """[5.2.4] Xoá nút đầu tiên có giá trị x; cần biết nút đứng trước. Trả về True nếu xoá được."""
        truoc, p = None, self.dau
        while p is not None and p.gia_tri != x:
            truoc, p = p, p.tiep
        if p is None:
            return False
        if truoc is None:
            self.dau = p.tiep
        else:
            truoc.tiep = p.tiep
        if p is self.cuoi:
            self.cuoi = truoc
        self.so_nut -= 1
        return True

    def dao_nguoc(self):
        """[5.2.5] Ba con trỏ truoc, hien_tai, sau; O(n), không cấp phát nút mới."""
        truoc, p = None, self.dau
        self.cuoi = self.dau
        while p is not None:
            sau = p.tiep
            p.tiep = truoc
            truoc, p = p, sau
        self.dau = truoc

    def dem_duyet(self):
        """[Bài 20] Đếm lại bằng cách duyệt, O(n) (so với so_nut O(1))."""
        dem, p = 0, self.dau
        while p is not None:
            dem, p = dem + 1, p.tiep
        return dem

    def nut_giua(self):
        """[Bài 21] Hai con trỏ: chậm đi 1 bước, nhanh đi 2 bước. Danh sách chẵn trả nút giữa thứ hai."""
        cham = nhanh = self.dau
        while nhanh is not None and nhanh.tiep is not None:
            cham, nhanh = cham.tiep, nhanh.tiep.tiep
        return cham

    def danh_sach(self):
        kq, p, buoc = [], self.dau, 0
        while p is not None and buoc <= self.so_nut:      # chặn vòng lặp nếu có chu trình
            kq.append(p.gia_tri)
            p, buoc = p.tiep, buoc + 1
        return kq

    def __str__(self):
        return " → ".join(map(str, self.danh_sach())) or "(rỗng)"


def co_chu_trinh(dau):
    """[Bài 22] Floyd: rùa đi 1 bước, thỏ đi 2 bước; gặp nhau thì có chu trình."""
    rua = tho = dau
    while tho is not None and tho.tiep is not None:
        rua, tho = rua.tiep, tho.tiep.tiep
        if rua is tho:
            return True
    return False


def tron_danh_sach(a, b):
    """[Bài 23] Trộn hai danh sách liên kết đã sắp, nối lại các nút cũ (không cấp phát nút mới)."""
    gia = Nut(None)
    duoi, p, q = gia, a.dau, b.dau
    while p is not None and q is not None:
        if p.gia_tri <= q.gia_tri:
            duoi.tiep, p = p, p.tiep
        else:
            duoi.tiep, q = q, q.tiep
        duoi = duoi.tiep
    duoi.tiep = p if p is not None else q
    kq = DanhSachLienKet()
    kq.dau = gia.tiep
    kq.so_nut = a.so_nut + b.so_nut
    while duoi.tiep is not None:
        duoi = duoi.tiep
    kq.cuoi = duoi if kq.dau else None
    a.dau = a.cuoi = b.dau = b.cuoi = None
    a.so_nut = b.so_nut = 0
    return kq


class NutKep:
    __slots__ = ("gia_tri", "truoc", "tiep")

    def __init__(self, gia_tri):
        self.gia_tri, self.truoc, self.tiep = gia_tri, None, None


class DanhSachKep:
    """[GT 5.2.6] Danh sách liên kết kép: xoá nút đã biết địa chỉ trong O(1), duyệt hai chiều."""

    def __init__(self, gia_tri=()):
        self.dau = self.cuoi = None
        self.so_nut = 0
        for v in gia_tri:
            self.them_cuoi(v)

    def them_dau(self, x):
        n = NutKep(x)
        n.tiep = self.dau
        if self.dau:
            self.dau.truoc = n
        else:
            self.cuoi = n
        self.dau = n
        self.so_nut += 1
        return n

    def them_cuoi(self, x):
        n = NutKep(x)
        n.truoc = self.cuoi
        if self.cuoi:
            self.cuoi.tiep = n
        else:
            self.dau = n
        self.cuoi = n
        self.so_nut += 1
        return n

    def xoa_nut(self, n):
        if n.truoc:
            n.truoc.tiep = n.tiep
        else:
            self.dau = n.tiep
        if n.tiep:
            n.tiep.truoc = n.truoc
        else:
            self.cuoi = n.truoc
        self.so_nut -= 1

    def xuoi(self):
        kq, p = [], self.dau
        while p:
            kq.append(p.gia_tri); p = p.tiep
        return kq

    def nguoc(self):
        kq, p = [], self.cuoi
        while p:
            kq.append(p.gia_tri); p = p.truoc
        return kq


def thuc_hien_lenh_danh_sach(lenh):
    """[GT Bài 13] Thực hiện dãy lệnh 'dau x', 'cuoi x', 'xoa x', 'dao', 'chen_sau a x'.
    Trả về list (lệnh, trạng thái danh sách sau lệnh)."""
    ds = DanhSachLienKet()
    vet = []
    for l in lenh:
        t = l.split()
        if not t:
            continue
        try:
            if t[0] == "dau" and len(t) == 2:
                ds.them_dau(int(t[1]))
            elif t[0] == "cuoi" and len(t) == 2:
                ds.them_cuoi(int(t[1]))
            elif t[0] == "xoa" and len(t) == 2:
                if not ds.xoa(int(t[1])):
                    raise ValueError(f"không có giá trị {t[1]} để xoá")
            elif t[0] == "dao" and len(t) == 1:
                ds.dao_nguoc()
            elif t[0] == "chen_sau" and len(t) == 3:
                nut = ds.tim(int(t[1]))
                if nut is None:
                    raise ValueError(f"không có giá trị {t[1]}")
                ds.chen_sau(nut, int(t[2]))
            else:
                raise ValueError("lệnh không hợp lệ")
        except ValueError as e:
            raise ValueError(f"Lệnh '{l.strip()}': {e}")
        vet.append((l.strip(), str(ds)))
    return vet


# ==============================================================================
# 5.3 NGĂN XẾP VÀ ỨNG DỤNG
# ==============================================================================

MO_DONG = {")": "(", "]": "[", "}": "{"}


def kiem_tra_ngoac(bieu_thuc, ghi_vet=False):
    """[GT 5.3.3, Bài 15] Trả về True/False (và vết [(ký tự, ngăn xếp sau đó)] nếu ghi_vet)."""
    st, vet = [], []
    ok = True
    for c in bieu_thuc:
        if c in "([{":
            st.append(c)
        elif c in MO_DONG:
            if not st or st[-1] != MO_DONG[c]:
                ok = False
                if ghi_vet:
                    vet.append((c, "".join(st) + "  ✗"))
                break
            st.pop()
        else:
            continue
        if ghi_vet:
            vet.append((c, "".join(st) or "∅"))
    ok = ok and not st
    return (ok, vet) if ghi_vet else ok


UU_TIEN = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
PHAI_SANG_TRAI = {"^"}


def tach_token(bieu_thuc):
    """Tách số nguyên, toán tử + - * / ^ và ngoặc; báo lỗi ký tự lạ."""
    token = re.findall(r"\d+|[-+*/^()]|\S", bieu_thuc)
    for t in token:
        if not (t.isdigit() or t in UU_TIEN or t in "()"):
            raise ValueError(f"Ký tự không hợp lệ: '{t}'")
    return token


def trung_to_sang_hau_to(bieu_thuc):
    """[GT 5.3.4.1] Thuật toán sân ga của Dijkstra. Kiểm tra cú pháp [Bài 29]."""
    ra, st = [], []
    mong_doi_toan_hang = True
    for c in tach_token(bieu_thuc):
        if c.isdigit():
            if not mong_doi_toan_hang:
                raise ValueError("Thiếu toán tử giữa hai toán hạng.")
            ra.append(c)
            mong_doi_toan_hang = False
        elif c == "(":
            if not mong_doi_toan_hang:
                raise ValueError("Thiếu toán tử trước dấu '('.")
            st.append(c)
        elif c == ")":
            if mong_doi_toan_hang:
                raise ValueError("Thiếu toán hạng trước dấu ')'.")
            while st and st[-1] != "(":
                ra.append(st.pop())
            if not st:
                raise ValueError("Thừa dấu ')'.")
            st.pop()
        else:
            if mong_doi_toan_hang:
                raise ValueError(f"Thiếu toán hạng trước toán tử '{c}'.")
            while st and st[-1] != "(" and (
                    UU_TIEN[st[-1]] > UU_TIEN[c] or
                    (UU_TIEN[st[-1]] == UU_TIEN[c] and c not in PHAI_SANG_TRAI)):
                ra.append(st.pop())
            st.append(c)
            mong_doi_toan_hang = True
    if mong_doi_toan_hang:
        raise ValueError("Biểu thức kết thúc thiếu toán hạng.")
    while st:
        if st[-1] == "(":
            raise ValueError("Thiếu dấu ')'.")
        ra.append(st.pop())
    return " ".join(ra)


def tinh_hau_to(hau_to):
    """[GT 5.3.4.2] Toán hạng lấy ra TRƯỚC là toán hạng bên PHẢI. Chia nguyên cắt về 0 (như C++)."""
    st = []
    for c in hau_to.split():
        if c.lstrip("-").isdigit():
            st.append(int(c))
            continue
        if len(st) < 2:
            raise ValueError("Biểu thức hậu tố không hợp lệ.")
        b, a = st.pop(), st.pop()
        if c == "+":
            st.append(a + b)
        elif c == "-":
            st.append(a - b)
        elif c == "*":
            st.append(a * b)
        elif c == "^":
            if b < 0 or b > 10000:
                raise ValueError("Số mũ phải trong [0, 10000].")
            st.append(a ** b)
        elif c == "/":
            if b == 0:
                raise ValueError("Chia cho 0.")
            q = abs(a) // abs(b)
            st.append(q if (a >= 0) == (b >= 0) else -q)
        else:
            raise ValueError(f"Toán tử lạ '{c}'.")
    if len(st) != 1:
        raise ValueError("Biểu thức hậu tố không hợp lệ.")
    return st[0]


def duyet_cay_khu_de_quy(cay, goc):
    """[GT 5.3.5] Duyệt tiền thứ tự bằng ngăn xếp tường minh; đẩy các con theo thứ tự NGƯỢC."""
    kq, st = [], [goc]
    while st:
        u = st.pop()
        kq.append(u)
        for con in reversed(cay.get(u, [])):
            st.append(con)
    return kq


def doi_xung_ngan_xep(s):
    """[Bài 26] Đẩy nửa đầu vào ngăn xếp rồi so với nửa sau (bỏ dấu cách, không phân biệt hoa thường)."""
    s = [c for c in s.lower() if not c.isspace()]
    n = len(s)
    st = s[: n // 2]
    for c in s[(n + 1) // 2:]:
        if st.pop() != c:
            return False
    return True


class MinStack:
    """[Bài 30] Ngăn xếp phụ lưu giá trị nhỏ nhất tại mỗi độ cao: lấy min O(1)."""

    def __init__(self):
        self.a, self.m = [], []

    def push(self, x):
        self.a.append(x)
        self.m.append(x if not self.m else min(x, self.m[-1]))

    def pop(self):
        self.m.pop()
        return self.a.pop()

    def min(self):
        return self.m[-1]


class HangDoiHaiNganXep:
    """[Bài 25] Hàng đợi bằng hai ngăn xếp: chỉ đổ vao → ra khi ra rỗng, O(1) khấu hao."""

    def __init__(self):
        self.vao, self.ra = [], []

    def them(self, x):
        self.vao.append(x)

    def lay(self):
        if not self.ra:
            while self.vao:
                self.ra.append(self.vao.pop())
        return self.ra.pop() if self.ra else None

    def __len__(self):
        return len(self.vao) + len(self.ra)


def soan_thao_hoan_tac(lenh):
    """[Bài 28] Trình soạn thảo với hai ngăn xếp hoàn tác / làm lại.
    lenh: 'go <văn bản>', 'xoa <k>', 'undo', 'redo'. Trả về list (lệnh, nội dung)."""
    van_ban, hoan_tac, lam_lai, vet = "", [], [], []
    for l in lenh:
        l = l.strip()
        if not l:
            continue
        if l.startswith("go "):
            hoan_tac.append(van_ban); lam_lai.clear()
            van_ban += l[3:]
        elif l.startswith("xoa "):
            hoan_tac.append(van_ban); lam_lai.clear()
            van_ban = van_ban[:max(0, len(van_ban) - int(l[4:]))]
        elif l == "undo":
            if hoan_tac:
                lam_lai.append(van_ban); van_ban = hoan_tac.pop()
        elif l == "redo":
            if lam_lai:
                hoan_tac.append(van_ban); van_ban = lam_lai.pop()
        else:
            raise ValueError(f"Lệnh không hợp lệ: '{l}'")
        vet.append((l, van_ban))
    return vet


def phan_tu_lon_hon_ke_tiep(a):
    """[Bài 33] Ngăn xếp chỉ số giảm dần, O(n). -1 nếu không có."""
    kq, st = [-1] * len(a), []
    for i, v in enumerate(a):
        while st and a[st[-1]] < v:
            kq[st.pop()] = v
        st.append(i)
    return kq


# ==============================================================================
# 5.4 HÀNG ĐỢI VÒNG, DEQUE
# ==============================================================================

class HangDoiVong:
    """[GT 5.4.2] Mảng vòng lưu dau và so (số phần tử) thay vì cuoi."""

    def __init__(self, n):
        if n <= 0:
            raise ValueError("Sức chứa phải dương")
        self.n, self.a, self.dau, self.so = n, [None] * n, 0, 0

    def them(self, x):
        if self.so == self.n:
            return False
        self.a[(self.dau + self.so) % self.n] = x
        self.so += 1
        return True

    def lay(self):
        if self.so == 0:
            return None
        x = self.a[self.dau]
        self.dau = (self.dau + 1) % self.n
        self.so -= 1
        return x

    def noi_dung(self):
        return [self.a[(self.dau + i) % self.n] for i in range(self.so)]


def vet_hang_doi_vong(n, lenh):
    """[GT Ví dụ 5.4, Bài 17] lenh: 'them x' | 'lay'. Trả về list (lệnh, mảng, dau, so, ghi chú)."""
    q, vet = HangDoiVong(n), []
    for l in lenh:
        t = l.split()
        if not t:
            continue
        if t[0] == "them" and len(t) == 2:
            ok = q.them(int(t[1]))
            gc = "" if ok else "bị từ chối, hàng đầy"
        elif t[0] == "lay" and len(t) == 1:
            x = q.lay()
            gc = "hàng rỗng" if x is None else f"trả về {x}"
        else:
            raise ValueError(f"Lệnh không hợp lệ: '{l.strip()}'")
        vet.append((l.strip(), list(q.a), q.dau, q.so, gc))
    return vet


class Deque:
    """[Bài 31] Hàng đợi hai đầu bằng mảng vòng, bốn thao tác O(1)."""

    def __init__(self, n):
        self.n, self.a, self.dau, self.so = n, [None] * n, 0, 0

    def them_dau(self, x):
        if self.so == self.n:
            return False
        self.dau = (self.dau - 1) % self.n
        self.a[self.dau] = x
        self.so += 1
        return True

    def them_cuoi(self, x):
        if self.so == self.n:
            return False
        self.a[(self.dau + self.so) % self.n] = x
        self.so += 1
        return True

    def lay_dau(self):
        if not self.so:
            return None
        x = self.a[self.dau]
        self.dau = (self.dau + 1) % self.n
        self.so -= 1
        return x

    def lay_cuoi(self):
        if not self.so:
            return None
        self.so -= 1
        return self.a[(self.dau + self.so) % self.n]


def max_cua_so_truot(a, k):
    """[Bài 32] Deque giữ chỉ số có giá trị giảm dần; mỗi chỉ số vào/ra một lần: O(n)."""
    if k <= 0 or k > len(a):
        raise ValueError("Cần 1 ≤ k ≤ n")
    dq, kq = deque(), []
    for i, v in enumerate(a):
        while dq and a[dq[-1]] <= v:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            kq.append(a[dq[0]])
    return kq


def josephus(n, k):
    """[Bài 27] Danh sách liên kết vòng: đếm đến người thứ k thì loại.
    Trả về (thứ tự bị loại, người còn lại) — đánh số 1..n."""
    if n <= 0 or k <= 0:
        raise ValueError("n, k phải dương")
    dau = Nut(1)
    p = dau
    for i in range(2, n + 1):
        p.tiep = Nut(i)
        p = p.tiep
    p.tiep = dau                     # p là nút đứng trước người đếm 1
    loai = []
    while p.tiep is not p:
        for _ in range(k - 1):
            p = p.tiep
        loai.append(p.tiep.gia_tri)
        p.tiep = p.tiep.tiep
    return loai, p.gia_tri


# ==============================================================================
# 5.5 BỘ NHỚ PHÁT LẠI TRONG HỌC TĂNG CƯỜNG  [Bài 5.3, 34, 36]
# ==============================================================================

class BoNhoPhatLai:
    """[GT 5.5.3] Hàng đợi vòng có ghi đè: thêm O(1), bỏ cái cũ nhất O(1), lấy mẫu ngẫu nhiên O(k)."""

    def __init__(self, n, seed=None):
        self.n, self.a, self.vt, self.so = n, [None] * n, 0, 0
        self.rng = random.Random(seed)

    def them(self, kinh_nghiem):
        self.a[self.vt] = kinh_nghiem
        self.vt = (self.vt + 1) % self.n
        self.so = min(self.so + 1, self.n)

    def lay_mau(self, k):
        return [self.a[i] for i in self.rng.sample(range(self.so), k)]

    def du_de_hoc(self, k):
        return self.so >= k

    def theo_thoi_gian(self):
        """Khôi phục thứ tự thời gian bằng phép chia dư (cũ nhất trước)."""
        bat_dau = self.vt if self.so == self.n else 0
        return [self.a[(bat_dau + i) % self.n] for i in range(self.so)]


def lay_mau_uu_tien(trong_so, k, seed=None):
    """[Bài 36] Lấy k chỉ số (có hoàn lại) với xác suất tỉ lệ trọng số — bản O(n) mỗi lần."""
    rng = random.Random(seed)
    tong = sum(trong_so)
    if tong <= 0:
        raise ValueError("Tổng trọng số phải dương")
    kq = []
    for _ in range(k):
        r, tich_luy = rng.random() * tong, 0.0
        for i, w in enumerate(trong_so):
            tich_luy += w
            if r < tich_luy:
                kq.append(i)
                break
        else:
            kq.append(len(trong_so) - 1)
    return kq


def mo_phong_hang_doi(so_may, so_yeu_cau=2000, tb_den=1.0, tb_xu_ly=2.5, seed=0):
    """[Bài 38] Yêu cầu đến theo phân phối mũ, thời gian xử lý mũ; trả về thời gian chờ trung bình."""
    import heapq
    rng = random.Random(seed)
    t, ranh = 0.0, [0.0] * so_may
    heapq.heapify(ranh)
    tong_cho = 0.0
    for _ in range(so_yeu_cau):
        t += rng.expovariate(1 / tb_den)
        may = heapq.heappop(ranh)
        bat_dau = max(t, may)
        tong_cho += bat_dau - t
        heapq.heappush(ranh, bat_dau + rng.expovariate(1 / tb_xu_ly))
    return tong_cho / so_yeu_cau


# ==============================================================================
# DANH MỤC
# ==============================================================================

def _tach_lenh(raw):
    return [l for l in re.split(r"[,;\n]+", raw) if l.strip()]


def _chay_dslk(p):
    lenh = _tach_lenh(chuoi(p, "lenh", "cuoi 5, cuoi 9, dau 2, xoa 9, cuoi 7, chen_sau 2 4, dao", 2000))
    if len(lenh) > 200:
        raise ValueError("Tối đa 200 lệnh.")
    vet = thuc_hien_lenh_danh_sach(lenh)
    ds = DanhSachLienKet([int(x) for x in vet[-1][1].split(" → ")] if vet and vet[-1][1] != "(rỗng)" else [])
    giua = ds.nut_giua()
    return {"so_luong": vet[-1][1] if vet else "(rỗng)", "cong_thuc": "Danh sách sau dãy lệnh",
            "ghi_chu": f"Số nút: {ds.so_nut}; nút giữa (hai con trỏ, Bài 21): {giua.gia_tri if giua else '—'}. "
                       "Lệnh: dau x, cuoi x, xoa x, chen_sau a x, dao.",
            "bang": {"cot": ["Lệnh", "Danh sách"], "hang": [list(v) for v in vet]}}


def _chay_ngoac(p):
    s = chuoi(p, "bieu_thuc", "{[(a+b)*c]-[d/(e-f)]}", 1000)
    ok, vet = kiem_tra_ngoac(s, True)
    return {"so_luong": "Đúng" if ok else "Sai", "cong_thuc": "Các dấu ngoặc có khớp nhau?",
            "bang": {"cot": ["Ký tự", "Ngăn xếp sau bước"], "hang": [list(v) for v in vet]} if vet else None,
            "ket_qua": [] if vet else ["Không có dấu ngoặc nào."]}


def _chay_bieu_thuc(p):
    s = chuoi(p, "bieu_thuc", "3 + 4 * 2 - ( 1 + 1 )", 500)
    ht = trung_to_sang_hau_to(s)
    v = tinh_hau_to(ht)
    return {"so_luong": v, "cong_thuc": f"Giá trị của {s}", "ghi_chu": "Chia nguyên cắt về 0; ^ kết hợp từ phải sang trái.",
            "ket_qua": [f"Hậu tố: {ht}"]}


def _chay_hang_doi(p):
    n = so_nguyen(p, "n", 5, 1, 50)
    lenh = _tach_lenh(chuoi(p, "lenh", "them 1, them 2, them 3, them 4, them 5, them 6, lay, them 6", 2000))
    if len(lenh) > 300:
        raise ValueError("Tối đa 300 lệnh.")
    vet = vet_hang_doi_vong(n, lenh)
    return {"so_luong": len(vet), "cong_thuc": f"Lần vết hàng đợi vòng sức chứa {n}",
            "bang": {"cot": ["Thao tác", "Mảng", "dau", "so", "Ghi chú"],
                     "hang": [[l, str(["·" if x is None else x for x in a]), d, s, g] for l, a, d, s, g in vet]}}


def _chay_phat_lai(p):
    n = so_nguyen(p, "n", 5, 1, 100)
    m = so_nguyen(p, "so_them", 8, 0, 10000)
    bn = BoNhoPhatLai(n, seed=0)
    for i in range(1, m + 1):
        bn.them(i)
    return {"so_luong": str(bn.a if n <= 30 else bn.a[:30]), "cong_thuc": f"Mảng vật lý sau khi thêm 1..{m}",
            "ghi_chu": f"vt = {bn.vt}, so = {bn.so}. Thứ tự thời gian: {bn.theo_thoi_gian()[-30:]}",
            "ket_qua": [f"Lô mẫu ngẫu nhiên 3 phần tử: {bn.lay_mau(min(3, bn.so))}"] if bn.so else []}


def _chay_josephus(p):
    n = so_nguyen(p, "n", 7, 1, 5000)
    k = so_nguyen(p, "k", 3, 1, 5000)
    loai, con = josephus(n, k)
    return {"so_luong": con, "cong_thuc": f"Người còn lại (n = {n}, k = {k})", "ket_qua": [f"Thứ tự bị loại: {loai[:300]}"]}


def _chay_cua_so(p):
    a = day_so(p, "a", "1 3 -1 -3 5 3 6 7", toi_da=5000, toi_thieu=1)
    k = so_nguyen(p, "k", 3, 1, len(a))
    return {"so_luong": len(a) - k + 1, "cong_thuc": f"Số cửa sổ độ dài {k}",
            "bang": {"cot": ["Bài", "Kết quả"], "hang": [
                ["32 · max cửa sổ trượt (deque)", " ".join(map(str, max_cua_so_truot(a, k)))],
                ["33 · phần tử lớn hơn kế tiếp", " ".join(map(str, phan_tu_lon_hon_ke_tiep(a)))]]}}


def _chay_hoan_tac(p):
    lenh = _tach_lenh(chuoi(p, "lenh", "go xin, go  chào, undo, redo, xoa 3, undo", 2000))
    vet = soan_thao_hoan_tac(lenh)
    return {"so_luong": repr(vet[-1][1]) if vet else "''", "cong_thuc": "Nội dung cuối cùng",
            "bang": {"cot": ["Lệnh", "Văn bản"], "hang": [[l, repr(v)] for l, v in vet]}}


def _chay_cau_truc_khac(p):
    s = chuoi(p, "xau", "Able was I ere I saw Elba", 500)
    a = day_so(p, "a", "5 3 7 2 8", toi_da=200, toi_thieu=1)
    ms = MinStack()
    vet_min = []
    for v in a:
        ms.push(v)
        vet_min.append(f"push {v} → min {ms.min()}")
    q = HangDoiHaiNganXep()
    for v in a:
        q.them(v)
    thu_tu = [q.lay() for _ in range(len(a))]
    cay = {1: [2, 3], 2: [4, 5], 3: [6]}
    return {"so_luong": "Đối xứng" if doi_xung_ngan_xep(s) else "Không đối xứng", "cong_thuc": f"Xâu '{s}' (Bài 26)",
            "bang": {"cot": ["Bài", "Kết quả"], "hang": [
                ["30 · MinStack", "; ".join(vet_min)],
                ["25 · Hàng đợi bằng hai ngăn xếp (thứ tự lấy ra)", " ".join(map(str, thu_tu))],
                ["5.3.5 · Duyệt cây {1:[2,3], 2:[4,5], 3:[6]} khử đệ quy", " ".join(map(str, duyet_cay_khu_de_quy(cay, 1)))]]}}


def _chay_mo_phong(p):
    tb_den = day_so(p, "tb_den", "1.0", toi_da=1, toi_thieu=1, kieu=float)[0]
    tb_xl = day_so(p, "tb_xu_ly", "2.5", toi_da=1, toi_thieu=1, kieu=float)[0]
    if tb_den <= 0 or tb_xl <= 0:
        raise ValueError("Thời gian trung bình phải dương.")
    hang = [[m, round(mo_phong_hang_doi(m, 3000, tb_den, tb_xl), 3)] for m in range(1, 6)]
    return {"so_luong": hang[-1][1], "cong_thuc": "Thời gian chờ trung bình với 5 máy chủ",
            "ghi_chu": "Hệ quá tải (chờ tăng không giới hạn) khi số máy × khoảng cách đến < thời gian xử lý.",
            "bang": {"cot": ["Số máy chủ", "Thời gian chờ TB"], "hang": hang}}


DANH_MUC = {
    "dslk":          ("Danh sách liên kết đơn", "Danh sách liên kết", "GT 5.2, Ví dụ 5.1, Bài 13, 19–21", [("lenh", "Dãy lệnh", "cuoi 5, cuoi 9, dau 2, xoa 9, cuoi 7, chen_sau 2 4, dao")], _chay_dslk),
    "josephus":      ("Bài toán Josephus (danh sách vòng)", "Danh sách liên kết", "GT Bài 27", [("n", "Số người n", 7), ("k", "Bước đếm k", 3)], _chay_josephus),
    "ngoac_ngan_xep": ("Kiểm tra dấu ngoặc", "Ngăn xếp", "GT 5.3.3, Ví dụ 5.2, Bài 15", [("bieu_thuc", "Biểu thức", "{[(a+b)*c]-[d/(e-f)]}")], _chay_ngoac),
    "bieu_thuc":     ("Trung tố → hậu tố và tính giá trị", "Ngăn xếp", "GT 5.3.4, Ví dụ 5.3, Bài 16, 29", [("bieu_thuc", "Biểu thức trung tố", "3 + 4 * 2 - ( 1 + 1 )")], _chay_bieu_thuc),
    "hoan_tac":      ("Soạn thảo có hoàn tác / làm lại", "Ngăn xếp", "GT Bài 28", [("lenh", "Lệnh (go …, xoa k, undo, redo)", "go xin, go  chào, undo, redo, xoa 3, undo")], _chay_hoan_tac),
    "cau_truc_khac": ("MinStack, hàng đợi 2 ngăn xếp, đối xứng", "Ngăn xếp", "GT 5.3.5, Bài 25, 26, 30", [("xau", "Xâu kiểm tra đối xứng", "Able was I ere I saw Elba"), ("a", "Dãy số", "5 3 7 2 8")], _chay_cau_truc_khac),
    "hang_doi_vong": ("Hàng đợi vòng", "Hàng đợi", "GT 5.4.2, Ví dụ 5.4, Bài 17", [("n", "Sức chứa", 5), ("lenh", "Lệnh (them x, lay)", "them 1, them 2, them 3, them 4, them 5, them 6, lay, them 6")], _chay_hang_doi),
    "cua_so":        ("Cửa sổ trượt & phần tử lớn hơn kế tiếp", "Hàng đợi", "GT Bài 31–33", [("a", "Dãy số", "1 3 -1 -3 5 3 6 7"), ("k", "Độ dài cửa sổ k", 3)], _chay_cua_so),
    "mo_phong":      ("Mô phỏng hệ thống hàng đợi", "Hàng đợi", "GT Bài 38", [("tb_den", "Khoảng cách đến TB", "1.0"), ("tb_xu_ly", "Thời gian xử lý TB", "2.5")], _chay_mo_phong),
    "phat_lai":      ("Bộ nhớ phát lại (học tăng cường)", "Ứng dụng AI", "GT 5.5, Ví dụ 5.5, Bài 18, 34", [("n", "Sức chứa", 5), ("so_them", "Thêm các giá trị 1..m", 8)], _chay_phat_lai),
}
