"""Kiểm tra tính đúng của từng bài: chạy trên dữ liệu ngẫu nhiên rồi đối chiếu với một
cách tính độc lập (vét cạn, thư viện chuẩn) hoặc với tính chất mà lời giải đúng phải có."""

import ast
import cmath
import collections
import ctypes
import datetime
import functools
import heapq
import html
import inspect
import io
import ipaddress
import itertools
import json
import math
import random
import re
import shlex
import struct
import urllib.parse

from logic import liet_ke_chinh_hop, sinh_ke_tiep_chinh_hop_generator
from . import an_bo_sung as an, ch0_python as p0, ch0_python_nc as pn, ch0_nhap_mon as c0, ch0_cpp as pp, ch1_co_ban as c1, ch2_sap_xep as c2, ch3_liet_ke as c3, hacking as hk, hacking_ceh as ce, hacking_moi as hm, kien_truc as kien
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


# ---------- Nhập môn Python ----------
def _bieu_thuc_py(r, ten=()):
    """Biểu thức không ngoặc, số chia khác 0."""
    tu = [r.choice([r.randint(0, 50), *ten])]
    for _ in range(r.randint(0, 6)):
        tu += [r.choice(["+", "-", "*", "/", "//", "%"]), r.randint(1, 9)]
    return tu


@kt("py_bieu_thuc", "Khớp với eval của Python")
def _(r):
    tu = _bieu_thuc_py(r)
    v, dung = p0.tinh(tu), eval(" ".join(map(str, tu)))
    return v == dung and type(v) is type(dung)


@kt("py_bien", "Khớp với việc chạy cùng đoạn mã bằng exec của Python")
def _(r):
    dong, co, that = [], [], {}
    for _ in range(r.randint(1, 6)):
        ten = r.choice("abc")
        dong.append((ten, _bieu_thuc_py(r, co)[:3]))
        co.append(ten)
    exec("\n".join(f"{t} = {' '.join(map(str, v))}" for t, v in dong), {}, that)
    return p0.chay_phep_gan(dong) == that


@kt("py_chuoi", "Khớp với cách Python đọc chuỗi trong mã nguồn")
def _(r):
    ma = "".join(r.choice(["a", " ", "\\n", "\\t", "\\\\", "\\\"", "\\'"]) for _ in range(r.randint(0, 12)))
    return "".join(p0.doc_chuoi(ma)) == ast.literal_eval(f'"{ma}"')


@kt("py_khuon", "Khớp với str.format của Python")
def _(r):
    bien = {"a": r.randint(-99, 99), "b": round(r.uniform(-9, 9), 4), "c": xau(r, 5, "xyz'")}
    khuon = "".join(r.choice(["{a}", "{b}", "{c}", "{b:.2f}", "{a:.1f}", "{c!r}", " va ", "x"]) for _ in range(r.randint(0, 8)))
    return p0.dien_khuon(khuon, bien) == khuon.format(**bien)


@kt("py_nhap", "Mở gói khớp với phép gán nhiều tên; đổi số khớp với int và float")
def _(r):
    v = [str(r.choice([r.randint(-99, 99), round(r.uniform(-9, 9), 2), "abc", "1e3"])) for _ in range(3)]
    a, b, c = v
    so = [p0.doi_ra_so(x) for x in v]
    return p0.mo_goi(["a", "b", "c"], v) == {"a": a, "b": b, "c": c} and all((x == "abc") if y is None else y == float(x) and isinstance(y, int) == x.lstrip("-").isdecimal() for x, y in zip(v, so))


@kt("py_tep", "Khớp với tệp trong bộ nhớ io.StringIO của Python")
def _(r):
    nd, che_do = xau(r, 20, "ab\n"), r.choice("rwa")
    tep, that = p0.Tep(nd, che_do), io.StringIO("" if che_do == "w" else nd)
    if che_do == "a":
        that.seek(0, 2)
    for _ in range(r.randint(1, 8)):
        lenh = r.choice(["read", "readline", "seek"]) if che_do == "r" else r.choice(["write", "write", "seek"][:3 if che_do == "w" else 2])
        x = {"seek": r.randint(0, len(tep.chu)), "write": xau(r, 4, "xy\n")}.get(lenh)
        kq, dung = (getattr(t, lenh)(*[] if x is None else [x]) for t in (tep, that))
        if lenh in ("read", "readline") and kq != dung or tep.vi_tri != that.tell():
            return False
    return tep.chu == that.getvalue()


@kt("py_ham", "Khớp với công thức viết liền một dòng")
def _(r):
    t, c, n, q = (r.randint(-99, 99) for _ in range(4))
    return p0.cau_do(t, c, n, q) == t + (c - n * (q / 2))


@kt("py_logic", "Khớp với eval của Python trên biểu thức ngẫu nhiên")
def _(r):
    def sinh(sau):
        x = r.random()
        if sau == 0 or x < 0.3:
            a, b = r.choice([(r.randint(0, 3), r.randint(0, 3)), (f'"{xau(r, 2, "ab")}"', f'"{xau(r, 2, "ab")}"')])
            return r.choice([[True], [False], [a, r.choice(["==", "!=", "<", ">", "<=", ">="]), b]])
        if x < 0.5:
            return ["not"] + sinh(sau - 1)
        t = sinh(sau - 1) + [r.choice(["and", "or"])] + sinh(sau - 1)
        return ["(", *t, ")"] if r.random() < 0.6 else t
    tu = sinh(4)
    return p0.rut_gon(tu)[-1][0] is eval(" ".join(map(str, tu)))


@kt("py_if", "Khớp với bảng tra theo dấu của hiệu; cửa khớp với từ điển")
def _(r):
    n, x, b = (r.randint(0, 5) for _ in range(3))
    dau = lambda v: (v > 0) - (v < 0)
    dung = [{1: "Nên đi xe con.", -1: "Không nên đi xe con.", 0: "Chưa quyết được."}[dau(x - n)],
            {1: "Nhiều xe buýt quá.", -1: "Có lẽ đi xe buýt được.", 0: "Vẫn chưa quyết được."}[dau(b - x)], "Vậy thì đi xe buýt." if n > b else "Thôi, ở nhà."]
    cua, chon = r.choice("123"), r.choice("123")
    ket = {"11": "Rồng tỉnh giấc khi bạn lấy trứng.", "12": "Bạn rón rén đi qua và thoát ra ngoài.", "13": "Bạn đứng yên. Rồng vẫn ngủ.", "23": "Bạn lạc trong mê cung."}
    return p0.chon_xe(n, x, b) == dung and p0.hai_canh_cua(cua, chon) == ket.get(cua + chon, "Bạn đụng đầu vào tường." if cua == "3" else "Bạn tìm thấy cây đèn và quay lại.")


@kt("py_lap", "while, for và range cho cùng một dãy; tổng khớp sum()")
def _(r):
    g, b = r.randint(0, 60), r.randint(1, 9)
    a = p0.day_bang_while(g, b)
    return a == p0.day_bang_for(g, b) == list(range(0, g, b)) and p0.cong_don(a) == sum(a)


@kt("py_danh_sach", "Khớp với chỉ số, cắt lát và join có sẵn; không làm mất món nào")
def _(r):
    a, kho = [xau(r, 3, "xyz", 1) for _ in range(r.randint(1, 8))], [xau(r, 3, "pqr", 1) for _ in range(r.randint(0, 5))]
    can, tat_ca = r.randint(0, 12), a + kho[::-1]
    i, d, c = r.randrange(-len(a), len(a)), r.randint(0, 9), r.randint(0, 9)
    dung = p0.lay_mot(a, i) == a[i] and p0.cat_lat(a, d, c) == a[d:c] and p0.noi_chuoi("#", a) == "#".join(a)
    n = max(len(a), min(can, len(tat_ca)))
    return dung and p0.them_cho_du(a, kho, can) == tat_ca[:n] and kho[::-1] == tat_ca[n:]


@kt("py_tu_dien", "Khớp với cách tìm trong danh sách các cặp và collections.Counter")
def _(r):
    ma, mon = ({r.choice(k): r.choice(v) for _ in range(4)} for k, v in (("abcde", "XYZT"), ("XYZT", "pqrs")))
    t, tu = r.choice("abcdeg"), xau(r, 20, "abc")
    dung = [b for x, y in ma.items() for z, b in mon.items() if x == t and y == z]
    return p0.tra_hai_buoc(ma, mon, t, None) == (dung[0] if dung else None) and p0.dem_tu(tu) == collections.Counter(tu)


@kt("py_lop", "Người thắng và số lượt khớp với công thức chia làm tròn lên")
def _(r):
    m1, s1, m2, s2 = (r.randint(1, 60) for _ in range(4))
    a, b = p0.NhanVat("A", m1, s1), p0.NhanVat("B", m2, s2)
    ca, cb = -(-m2 // s1), -(-m1 // s2)             # số đòn mỗi bên cần
    return p0.dau(a, b) == ((a, 2 * ca - 1) if ca <= cb else (b, 2 * cb))


@kt("py_ke_thua", "Lớp tìm được khớp với cách Python tra phương thức trên lớp thật")
def _(r):
    cha, co, that = {}, {}, {}
    for t in "ABCDE":
        cha[t], co[t] = r.choice([None, *that]), r.sample("xyz", r.randint(0, 2))
        that[t] = type(t, (that[cha[t]],) if cha[t] else (), {m: t for m in co[t]})
    t, m = r.choice("ABCDE"), r.choice("xyz")
    lop, duong = p0.tim_phuong_thuc(t, cha, co, m)
    mro = [k.__name__ for k in that[t].__mro__[:-1]]
    return lop == getattr(that[t], m, None) and duong == (mro[:mro.index(lop) + 1] if lop else mro)


@kt("py_tro_choi", "Đường đi khớp với việc tra bảng chuyển trạng thái")
def _(r):
    bang = {("sanh", "noi_dua"): "kho", ("sanh", "chay"): "thua", ("sanh", "danh"): "thua", ("kho", "417"): "hanh_lang", ("hanh_lang", "dat_nhe"): "cua_thoat", ("hanh_lang", "nem"): "thua"}
    dung, hd = ["sanh"], [r.choice(["noi_dua", "417", "dat_nhe", "3", "chay", "nem", "9"][:r.randint(1, 7)]) for _ in range(r.randint(0, 12))]
    for h in hd:
        if dung[-1] not in ("thang", "thua"):
            dung.append(("thang" if h == "3" else "thua") if dung[-1] == "cua_thoat" else bang.get((dung[-1], h), dung[-1]))
    return p0.DongCo(p0.tao_ban_do(), "sanh").choi(hd) == dung


@kt("py_kiem_thu", "Phòng đi đúng theo bản đồ ngẫu nhiên; bộ chạy test đếm đúng test hỏng")
def _(r):
    phong, ke = [p0.Phong(str(i)) for i in range(5)], [{h: r.randrange(5) for h in "NSEW" if r.random() < 0.6} for _ in range(5)]
    for p, k in zip(phong, ke):
        p.them_loi_di({h: phong[v] for h, v in k.items()})
    i, h = r.randrange(5), r.choice("NSEW")
    toi = phong[i].di(h)

    def hong():
        assert False
    chon = [r.random() < 0.5 for _ in range(6)]
    kq = [k for _, k in p0.chay_kiem_thu([(hong, int)[c] for c in chon])]
    return (toi is None if h not in ke[i] else toi is phong[ke[i][h]]) and kq == [("failed", "passed")[c] for c in chon]


@kt("py_tu_vung", "Các câu mẫu của sách cho đúng danh sách cặp; số và từ lạ được nhận ra")
def _(r):
    mau = {"go north": "verb direction", "kill the princess": "verb stop noun", "eat the bear": "verb stop noun", "bear IAS princess": "noun error noun",
           "open the door and smack the bear in the nose": "error stop noun error error stop noun stop stop error"}
    cau, loai = r.choice(list(mau.items()))
    n = r.randint(0, 99999)
    k = p0.quet(f"{cau} {n}")
    return " ".join(x for x, _ in k) == loai + " number" and " ".join(str(x) for _, x in k) == f"{cau} {n}"


@kt("py_cau", "Câu ghép từ ngữ pháp được phân tích đúng; câu thiếu phần thì báo lỗi")
def _(r):
    dem = lambda: r.choice(["", "the ", "in the ", "of "])
    cn, dt, bn = r.choice(["", "bear", "princess"]), r.choice(["go", "eat", "kill"]), r.choice(["door", "north", "cabinet"])
    phan = [dem() + x for x in (cn, dt, bn) if x]
    c = p0.phan_tich(p0.quet(" ".join(phan)))
    if (c.chu_ngu, c.dong_tu, c.bo_ngu) != (cn or "player", dt, bn):
        return False
    try:
        p0.phan_tich(p0.quet(" ".join(phan[:-1])))
        return False
    except p0.LoiCuPhap:
        return True


@kt("py_web", "Giải mã khớp với urllib.parse; chữ người dùng không tạo được thẻ HTML")
def _(r):
    s = xau(r, 10, "a +%4<é&=")
    d = {x: xau(r, 6, "ab <>&é+%") for x in ("name", "greet")}
    trang = p0.phuc_vu("POST", "/hello", urllib.parse.urlencode(d))[1]
    return p0.giai_ma_url(s) == urllib.parse.unquote_plus(s) and p0.tach_tham_so(urllib.parse.urlencode(d)) == d and trang == f"<h1>{html.escape(d['greet'], False)}, {html.escape(d['name'], False)}</h1>"


# ---------- Nhập môn C ----------
@kt("c_printf", "Khớp với phép định dạng % có sẵn của Python")
def _(r):
    gia_tri = {"d": lambda: r.randint(-999, 999), "f": lambda: round(r.uniform(-9, 9), 3), "s": lambda: xau(r, 5, "abc", 1), "c": lambda: r.choice("xyz")}
    ma = [r.choice("dfsc%") for _ in range(r.randint(0, 6))]
    khuon, ds = "".join(xau(r, 4, "ab ") + "%" + m for m in ma), [gia_tri[m]() for m in ma if m != "%"]
    return c0.in_dinh_dang(khuon, [str(x) for x in ds]) == khuon % tuple(ds)


@kt("c_kieu", "Khớp với các kiểu int8, uint8, int16, int32 thật của C (ctypes)")
def _(r):
    x = r.randint(-2 ** 40, 2 ** 40)
    return all(c0.luu_vao_kieu(x, so_bit, dau)[0] == kieu(x).value for kieu, so_bit, dau in
               ((ctypes.c_int8, 8, True), (ctypes.c_uint8, 8, False), (ctypes.c_int16, 16, True), (ctypes.c_int32, 32, True)))


@kt("c_toan_tu", "Thương khớp cách cắt phần lẻ, dư khớp math.fmod, bit khớp &, |, ^")
def _(r):
    a, b = r.randint(-128, 127), r.choice([-1, 1]) * r.randint(1, 127)
    bit = [int("".join(map(str, v)), 2) for v in c0.toan_tu_bit(a, b)]
    return c0.chia_kieu_c(a, b) == (math.trunc(a / b), math.fmod(a, b)) and bit == [(a & b) % 256, (a | b) % 256, (a ^ b) % 256]


@kt("c_if", "Khớp với cách tra khoảng điểm trong bảng mốc")
def _(r):
    d = r.choice([0, 5, 6.5, 8, 10, r.uniform(-2, 12)])
    ten = ["Loại yếu", "Loại trung bình", "Loại khá", "Loại giỏi"][sum(d >= m for m in (5, 6.5, 8))] if 0 <= d <= 10 else "Điểm sai"
    return c0.xep_loai(d) == ten


@kt("c_switch", "Khớp với đoạn lệnh tính từ case khớp tới break đầu tiên")
def _(r):
    chon, br = r.randint(0, 5), [r.random() < 0.5 for _ in range(3)] + [True]
    dau = chon - 1 if 1 <= chon <= 3 else 3
    return c0.chay_switch(chon, [1, 2, 3], list("ABCD"), br) == list("ABCD")[dau:br.index(True, dau) + 1]


@kt("c_while", "Khớp với cách xử lý số như chuỗi ký tự")
def _(r):
    n = r.randint(1, 10 ** r.randint(1, 18))
    return c0.tach_chu_so(n) == (sum(map(int, str(n))), int(str(n)[::-1]), len(str(n)))


@kt("c_for", "Tổng bảng nhân và số dấu sao khớp công thức", 40)
def _(r):
    h, c = r.randint(1, 15), r.randint(1, 15)
    return sum(map(sum, c0.bang_nhan(h, c))) == h * (h + 1) * c * (c + 1) // 4 and "".join(c0.tam_giac_sao(h)) == "*" * (h * (h + 1) // 2)


@kt("c_mang", "Khớp với list.insert của Python")
def _(r):
    a, x, du = day(r), r.randint(-20, 20), r.randint(1, 5)
    vt, o = r.randint(0, len(a)), a + [0] * du
    n = c0.chen_vao_mang(o, len(a), vt, x)
    a.insert(vt, x)
    return o == a + [0] * (du - 1) and n == len(a)


@kt("c_chuoi", "Vùng đích là phần đầu của chuỗi nguồn và luôn có ký tự kết thúc")
def _(r):
    s, k = xau(r), r.randint(1, 15)
    v = c0.chep_chuoi([*s, "\\0"], k)
    n = c0.do_dai_chuoi(v)
    return len(v) == k and "".join(v[:n]) == s[:k - 1]


@kt("c_doi_so", "Khớp với shlex.split của Python")
def _(r):
    s = xau(r, 20, 'ab "')
    s += '"' * (s.count('"') % 2)
    return c0.tach_doi_so(s) == shlex.split(s)


@kt("c_ham", "Bản sao không làm đổi biến gốc; con trỏ đổi chỗ được")
def _(r):
    a, b = r.randint(-99, 99), r.randint(-99, 99)
    return c0.thu_hai_cach_doi_cho(a, b) == ([a, b], [b, a])


@kt("c_pham_vi", "Khớp với math.factorial; biến static đếm đủ mọi lời gọi")
def _(r):
    ds, tinh = day(r, 5, 0, 20), {"so_lan_goi": 0}
    return [c0.giai_thua(n, tinh) for n in ds] == [math.factorial(n) for n in ds] and tinh["so_lan_goi"] == sum(max(n, 1) for n in ds)


@kt("c_con_tro", "Tổng khớp sum(), đảo khớp cách cắt dãy; các ô bên ngoài giữ nguyên")
def _(r):
    a = day(r, 20, it_nhat=1)
    o = [7, 7] + a + [7]
    return c0.tong_bang_con_tro(o, 2, len(a)) == sum(a) and c0.dao_bang_con_tro(o, 2, len(a) + 1) is None and o == [7, 7] + a[::-1] + [7]


@kt("c_con_tro_ham", "Khớp với sorted() dùng khoá tương ứng")
def _(r):
    a = day(r, 20, 0, 99)
    return (c0.sap_xep_theo(a, c0.tang) == sorted(a) and c0.sap_xep_theo(a, c0.giam) == sorted(a, reverse=True)
            and c0.sap_xep_theo(a, c0.theo_hang_don_vi) == sorted(a, key=lambda x: x % 10))


@kt("c_struct", "Vị trí trường và sizeof khớp với struct thật của C (ctypes)")
def _(r):
    kieu = {1: ctypes.c_int8, 2: ctypes.c_int16, 4: ctypes.c_int32, 8: ctypes.c_double}
    co = [r.choice([1, 2, 4, 8]) for _ in range(r.randint(1, 8))]
    S = type("S", (ctypes.Structure,), {"_fields_": [(f"f{i}", kieu[c]) for i, c in enumerate(co)]})
    vi_tri, byte = c0.bo_cuc_struct(co)
    return vi_tri == [getattr(S, f"f{i}").offset for i in range(len(co))] and len(byte) == ctypes.sizeof(S)


@kt("c_heap", "Khối mới nằm ở đoạn trống đầu tiên đủ dài; các khối không đè lên nhau")
def _(r):
    lenh, giu, mau = [], {}, "." * 20
    for ten in "abcdefgh":
        if giu and r.random() < 0.4:
            t = r.choice(sorted(giu))
            mau = mau.replace(t, ".")
            giu.pop(t)
            lenh.append((t, 0))
        so = r.randint(1, 8)
        lenh.append((ten, so))
        p = mau.find("." * so)
        if p >= 0:
            mau, giu[ten] = mau[:p] + ten * so + mau[p + so:], (p, so)
    heap, con_giu, _ = c0.chay_lenh_bo_nho(lenh, 20)
    return "".join(heap) == mau and con_giu == giu


@kt("c_mang_dong", "Đủ phần tử đúng thứ tự; số lần chép khớp tổng các sức chứa cũ", 40)
def _(r):
    n = r.randint(1, 200)
    for mo_rong in (c0.gap_doi, c0.them_bon_o):
        o, so, chep = c0.them_lien_tiep(n, mo_rong)
        cu, tong = 1, 0
        while cu < n:
            cu, tong = mo_rong(cu), tong + cu
        if o[:so] != list(range(1, n + 1)) or (len(o), chep) != (cu, tong):
            return False
    return True


@kt("c_nhap", "Khớp với biểu thức chính quy và int() của Python", 300)
def _(r):
    d = r.choice([xau(r, 6, "12 -+a"), str(r.randint(-2 ** 33, 2 ** 33)), str(r.choice([-1, 1]) * 2 ** 31)])
    loi, so = c0.doc_so_nguyen(d)
    dung = re.fullmatch(r" *[+-]?[0-9]+", d) is not None and -2 ** 31 <= int(d) < 2 ** 31
    return (loi == "") == dung and (not dung or so == int(d))


@kt("c_phong_thu", "Báo lỗi đúng khi một tổng dồn vượt giới hạn của int")
def _(r):
    a = [r.choice([r.randint(-9, 9), r.randint(-2 ** 31, 2 ** 31 - 1)]) for _ in range(r.randint(0, 6))]
    tran = any(not -2 ** 31 <= t < 2 ** 31 for t in itertools.accumulate(a))
    return c0.trung_binh(a) == ((-2, 0) if not a else (-1, 0) if tran else (0, sum(a) / len(a)))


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


# ---------- Hacking ----------
@kt("hk_ke_hoach", "Khớp với cách chọn tham lam theo rủi ro trong giới hạn giờ")
def _(r):
    hs = [(f"s{i}", r.randint(1, 5), r.randint(1, 5), r.randint(1, 10)) for i in range(r.randint(1, 8))]
    pham = [h[0] for h in hs if r.random() < 0.7]
    gio = r.randint(0, 30)
    lich, ngoai, du = hk.lap_ke_hoach(hs, pham, gio)
    ds = sorted([(t * k, c, ten) for ten, t, k, c in hs if ten in pham], key=lambda x: (-x[0], x[1]))
    g, exp = gio, []
    for risk, c, ten in ds:
        if c <= g:
            g -= c
            exp.append((ten, risk, c))
    return [tuple(x) for x in lich] == exp and set(ngoai) == {h[0] for h in hs if h[0] not in pham} and du == g


@kt("hk_lenh", "grep, cut, sort, uniq, head, wc khớp với cách làm bằng Python")
def _(r):
    import itertools
    dong = [r.choice(["10.0.0.9", "10.0.0.7 a", "err x", "ok y", "10.0.0.9 z"]) for _ in range(r.randint(3, 12))]
    s = sorted(dong)
    return (hk.chay_lenh(["grep", "10.0.0.9"], dong) == [d for d in dong if "10.0.0.9" in d]
            and hk.chay_lenh(["grep", "-v", "err"], dong) == [d for d in dong if "err" not in d]
            and hk.chay_lenh(["sort"], dong) == s
            and hk.chay_lenh(["sort", "-r"], dong) == sorted(dong, reverse=True)
            and hk.chay_lenh(["head", "-3"], dong) == dong[:3]
            and hk.chay_lenh(["wc", "-l"], dong) == [str(len(dong))]
            and hk.chay_lenh(["cut", "-d ", "-f1"], dong) == [d.split(" ")[0] for d in dong]
            and hk.chay_lenh(["uniq", "-c"], s) == [f"{len(list(g)):7} {k}" for k, g in itertools.groupby(s)])


@kt("hk_duong_dan", "Chuẩn hoá đường dẫn khớp posixpath.normpath")
def _(r):
    import posixpath
    goc = "/var/www/html"
    xin = "/".join(r.choice(["a", "b", "..", ".", "x/y", "../..", "c"]) for _ in range(r.randint(1, 6)))
    if r.random() < 0.3:
        xin = "/" + xin
    that, duoc = hk.trong_thu_muc(goc, xin)
    exp = posixpath.normpath(goc + "/" + xin.lstrip("/"))
    return that == exp and duoc == (exp == goc or exp.startswith(goc + "/"))


@kt("hk_quyen", "Khớp quy tắc chỉ xét một nhóm bit quyền của Linux")
def _(r):
    q = r.randint(0, 0o777)
    ai = r.choice(["joe", "an", "root"])
    nhom_cua_ai = r.sample(["sales", "dev", "ops"], r.randint(0, 2))
    for _ten, bit in (("đọc", 4), ("ghi", 2), ("chạy", 1)):
        got = hk.duoc_phep(q, "joe", "sales", ai, nhom_cua_ai, bit)
        if ai == "root":
            exp = bit != 1 or q & 0o111 != 0
        elif ai == "joe":
            exp = q >> 6 & bit != 0
        elif "sales" in nhom_cua_ai:
            exp = q >> 3 & bit != 0
        else:
            exp = q & bit != 0
        if got != exp:
            return False
    return True


@kt("hk_tien_trinh", "kill xử lý đúng SIGKILL/SIGTERM/STOP và nhận nuôi con mồ côi")
def _(r):
    import copy
    tt = {1: {"cha": 0, "ten": "init", "trang_thai": "S", "chan": False, "cho_tat": False}}
    for pid in range(2, 2 + r.randint(2, 6)):
        tt[pid] = {"cha": r.choice(list(tt)), "ten": "p", "trang_thai": "S", "chan": r.random() < 0.5, "cho_tat": False}
    goc = copy.deepcopy(tt)
    pid = r.choice([p for p in tt if p != 1])
    con = [p for p, v in tt.items() if v["cha"] == pid]
    if hk.gui_tin_hieu(tt, pid, 9) != "kết thúc" or pid in tt:
        return False
    if any(tt[c]["cha"] != 1 for c in con):
        return False
    tt2 = copy.deepcopy(goc)
    chan = [p for p in tt2 if p != 1 and tt2[p]["chan"]]
    if chan and (hk.gui_tin_hieu(tt2, chan[0], 15) != "chương trình bỏ qua SIGTERM" or chan[0] not in tt2):
        return False
    return hk.gui_tin_hieu(goc, 1, 9) == "nhân hệ điều hành bảo vệ PID 1"


@kt("hk_bien_shell", "Mở rộng biến khớp các ví dụ chuẩn của Bash")
def _(r):
    b = {"MYFILENAME": "/home/digby/myfile.txt"}
    b["FILE"] = hk.mo_rong("${MYFILENAME##*/}", b)
    b["DIR"] = hk.mo_rong("${MYFILENAME%/*}", b)
    b["NAME"] = hk.mo_rong("${FILE%.*}", b)
    b["EXT"] = hk.mo_rong("${FILE##*.}", b)
    s = {"S": "a.b.c.d"}
    return (b["FILE"] == "myfile.txt" and b["DIR"] == "/home/digby" and b["NAME"] == "myfile" and b["EXT"] == "txt"
            and hk.mo_rong("${X:-def}", {}) == "def" and hk.mo_rong("$X-${Y}", {"X": "a", "Y": "b"}) == "a-b"
            and hk.mo_rong("${S#*.}", s) == "b.c.d" and hk.mo_rong("${S##*.}", s) == "d"
            and hk.mo_rong("${S%.*}", s) == "a.b.c" and hk.mo_rong("${S%%.*}", s) == "a")


@kt("hk_tai_khoan", "Tìm đúng UID 0 lạ, thiếu shadow, mật khẩu rỗng/MD5/quá hạn")
def _(r):
    passwd = ["root:x:0:0::/root:/bin/bash", "an:x:1000:1000::/home/an:/bin/bash", "evil:x:0:0::/home/evil:/bin/bash",
              "svc:x:1:1::/svc:/usr/sbin/nologin", "b:x:1001:1001::/home/b:/bin/bash"]
    shadow = ["root:$y$a:20000:0:99999:7:::", "an::20000:0:99999:7:::", "evil:$1$x:20000:0:99999:7:::",
              "svc:*:0:0:0:0:::", "b:$y$z:10000:0:30:7:::"]
    exp = {("an", "không có mật khẩu"), ("evil", "có UID 0, tức là có quyền root"),
           ("evil", "băm bằng MD5 đã lỗi thời"), ("b", "mật khẩu quá hạn đổi")}
    return set(hk.soat_tai_khoan(passwd, shadow, 20446)) == exp


@kt("hk_mang_con", "Mặt nạ, địa chỉ mạng và quảng bá khớp module ipaddress")
def _(r):
    import ipaddress
    ip = ".".join(str(r.randint(0, 255)) for _ in range(4))
    k = r.randint(1, 32)
    mat_na, mang, qb = hk.mang_con(ip, k)
    net = ipaddress.ip_network(f"{ip}/{k}", strict=False)
    return (mat_na == int(net.netmask) and mang == int(net.network_address)
            and qb == int(net.broadcast_address) and hk.cung_mang(ip, mang, mat_na) and hk.so_ra_ip(hk.ip_ra_so(ip)) == ip)


@kt("hk_tcp", "Bắt tay ba bước, đóng bằng FIN, tổng byte dữ liệu khớp")
def _(r):
    data = bytes(r.randint(0, 255) for _ in range(r.randint(0, 30)))
    goi = hk.phien_tcp({80}, 80, data, 1000, 5000, r.randint(1, 8))
    co = [g[1] for g in goi]
    return (hk.phien_tcp({80}, 81, b"xyz", 1, 2, 8)[-1][1] == "RST, ACK"
            and co[:3] == ["SYN", "SYN, ACK", "ACK"] and co[-3:] == ["FIN, ACK", "FIN, ACK", "ACK"]
            and sum(len(g[4]) for g in goi) == len(data))


@kt("hk_goi_ip", "Giải mã header IP khớp với gói đóng bằng struct")
def _(r):
    import struct
    ihl, tl, ident, ttl = r.randint(5, 8), r.randint(40, 1000), r.randint(0, 65535), r.randint(1, 255)
    proto = r.choice([1, 6, 17])
    src = bytes(r.randint(0, 255) for _ in range(4))
    dst = bytes(r.randint(0, 255) for _ in range(4))
    dai = ihl * 4
    goi = struct.pack(">BBHHHBBH", (4 << 4) | ihl, 7, tl, ident, 0, ttl, proto, 0) + src + dst
    goi = goi + bytes(dai - len(goi)) + bytes(r.randint(0, 255) for _ in range(max(0, tl - dai)))
    kq = hk.giai_ma_ip(goi)
    return (kq["phiên bản"] == 4 and kq["độ dài header"] == dai and kq["tổng độ dài"] == tl and kq["TTL"] == ttl
            and kq["giao thức"] == {1: "ICMP", 6: "TCP", 17: "UDP"}[proto]
            and kq["nguồn"] == ".".join(map(str, src)) and kq["đích"] == ".".join(map(str, dst)))


@kt("hk_quet_cong", "Trạng thái cổng khớp quy tắc TCP/UDP của nmap")
def _(r):
    may = {("tcp", 22): "nghe", ("tcp", 81): "chan", ("udp", 53): "nghe", ("udp", 161): "chan"}
    hoi = [("tcp", 22), ("tcp", 80), ("tcp", 81), ("udp", 53), ("udp", 162), ("udp", 161)]
    kq = {row[0]: row[2] for row in hk.quet_cong(may, hoi, set())}
    return (kq["22/tcp"] == "open" and kq["80/tcp"] == "closed" and kq["81/tcp"] == "filtered"
            and kq["53/udp"] == "open|filtered" and kq["162/udp"] == "closed" and kq["161/udp"] == "open|filtered")


@kt("hk_arp", "Phát hiện IP đổi MAC, MAC gom nhiều IP, và tôn trọng mục tĩnh")
def _(r):
    tin = [("192.168.1.1", "aa"), ("192.168.1.2", "bb"), ("192.168.1.1", "cc"), ("192.168.1.3", "cc")]
    bang, doi, trung = hk.theo_doi_arp(tin, {})
    bang2, doi2, _ = hk.theo_doi_arp([("10.0.0.1", "aa"), ("10.0.0.1", "bb")], {"10.0.0.1": "aa"})
    return (doi == [("192.168.1.1", "aa", "cc")] and bang["192.168.1.1"] == "cc"
            and set(trung.get("cc", [])) == {"192.168.1.1", "192.168.1.3"}
            and doi2 == [("10.0.0.1", "aa", "bb")] and bang2["10.0.0.1"] == "aa")


@kt("hk_tuong_lua", "Luật khớp đầu tiên thắng, không khớp thì từ chối")
def _(r):
    m32, net66, _ = hk.mang_con("192.168.1.66", 32)
    m24, net24, _ = hk.mang_con("192.168.1.0", 24)
    luat = [("deny", "tcp", 22, net66, m32), ("allow", "tcp", 22, net24, m24), ("allow", "tcp", 80, 0, 0)]
    return (hk.loc_goi(luat, ("tcp", 22, "192.168.1.10")) == ("allow", 2)
            and hk.loc_goi(luat, ("tcp", 22, "192.168.1.66")) == ("deny", 1)
            and hk.loc_goi(luat, ("tcp", 22, "203.0.113.9")) == ("deny", 0)
            and hk.loc_goi(luat, ("tcp", 80, "203.0.113.9")) == ("allow", 3))


@kt("hk_bam", "Tìm đúng mật khẩu yếu bằng từ điển và biến thể")
def _(r):
    tu_dien = ["password", "qwerty", "123456"]
    kho = [("a", "m0", hk.bam("pa$$word", "m0")), ("b", "m1", hk.bam("xy9Qz", "m1")), ("c", "m2", hk.bam("qwerty", "m2"))]
    yeu, so = hk.soat_mat_khau(kho, tu_dien)
    return dict(yeu) == {"a": "pa$$word", "c": "qwerty"} and so > 0


@kt("hk_do_manh", "Số cách và nhận xét khớp công thức vét cạn")
def _(r):
    pw = r.choice(["abc", "AB12", "x!y", "Abc123!", "password", "con-voi-xanh-nhay-mua"])
    pho = ["password", "123456"]
    so, giay, nx = hk.do_manh(pw, pho, 10 ** 9)
    bang = sum(c for ok, c in ((any(x.islower() for x in pw), 26), (any(x.isupper() for x in pw), 26),
                               (any(x.isdigit() for x in pw), 10), (any(not x.isalnum() for x in pw), 33)) if ok)
    exp = bang ** len(pw)
    if pw.lower() in pho:
        return so == exp and giay == 0 and nx == "có trong từ điển"
    return so == exp and giay == exp // (2 * 10 ** 9) and nx == ("ngắn hơn 15 ký tự" if len(pw) < 15 else "đạt")


@kt("hk_wep", "Biết bản rõ một gói thì giải được mọi gói dùng lại IV")
def _(r):
    L = r.randint(4, 20)
    ks = bytes(r.randint(0, 255) for _ in range(L))
    ro = [bytes(r.randint(0, 255) for _ in range(L)) for _ in range(4)]
    xor = lambda a, b: bytes(x ^ y for x, y in zip(a, b))
    goi = [("A", xor(ro[0], ks)), ("A", xor(ro[1], ks)), ("B", xor(ro[2], ks)), ("A", xor(ro[3], ks))]
    doc = dict(hk.dung_lai_iv(goi, 0, ro[0]))
    return doc == {1: ro[1], 3: ro[3]} and 2 not in doc


@kt("hk_rsa", "Khoá và mã hoá lai khớp pow() của Python")
def _(r):
    primes = [11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]
    p, q = r.sample(primes, 2)
    e = r.choice([3, 5, 7, 17])
    phi = (p - 1) * (q - 1)
    import math
    if math.gcd(e, phi) != 1:
        return True
    n, d = hk.tao_khoa(p, q, e)
    if d != pow(e, -1, phi):
        return False
    m = r.randint(1, n - 1)
    return hk.luy_thua_du(m, e, n) == pow(m, e, n) and hk.luy_thua_du(pow(m, e, n), d, n) == m


@kt("hk_phien", "Nhận yêu cầu hợp lệ, từ chối phát lại / hết hạn / sai chữ ký")
def _(r):
    khoa = b"k"
    may = hk.MayChu(khoa, 60)
    ky = lambda nd, so, luc: hk.ky(khoa, f"{nd}|{so}|{luc}")
    return (may.nhan(100, "x", "n1", 100, ky("x", "n1", 100)) == "nhận"
            and may.nhan(130, "x", "n1", 100, ky("x", "n1", 100)) == "phát lại"
            and may.nhan(200, "x", "n2", 100, ky("x", "n2", 100)) == "hết hạn"
            and may.nhan(150, "x", "n3", 150, "saixx") == "sai chữ ký")


@kt("hk_sql", "Câu lệnh có tham số chặn ' OR '1'='1 mà ghép chuỗi thì không")
def _(r):
    bang = [{"ten": "an", "mat_khau": "ok"}, {"ten": "admin", "mat_khau": "sct"}]
    _, noi = hk.tim_noi_chuoi(bang, "an", "' OR '1'='1")
    _, thamso = hk.tim_tham_so(bang, "an", "' OR '1'='1")
    _, dung = hk.tim_tham_so(bang, "an", "ok")
    return set(noi) == {"an", "admin"} and thamso == [] and dung == ["an"]


@kt("hk_lua_dao", "Đọc đúng tên miền thật và bắt các dấu hiệu lừa đảo")
def _(r):
    tc = ["nganhang.example"]
    d = hk.soat_url("https://nganhang.example@203.0.113.7/", tc)
    return (hk.may_chu_cua("https://nganhang.example@203.0.113.7/login") == "203.0.113.7"
            and hk.may_chu_cua("https://www.nganhang.example/x") == "www.nganhang.example"
            and hk.soat_url("https://nganhang.example/a", tc) == []
            and "tên miền lạ" in hk.soat_url("https://nganhanq.example/", tc)
            and "có @ để che tên miền thật" in d and "dùng địa chỉ IP thay cho tên" in d)


@kt("hk_nhat_ky", "Báo động khi đủ số lần sai trong cửa sổ thời gian")
def _(r):
    sk = [(0, "1.1.1.1", False), (10, "1.1.1.1", False), (20, "1.1.1.1", False), (25, "1.1.1.1", False),
          (30, "1.1.1.1", True), (1000, "2.2.2.2", False)]
    cb = hk.soi_dang_nhap(sk, 4, 60)
    kinds = [c[2] for c in cb]
    return "dò mật khẩu" in kinds and "vào được sau nhiều lần sai" in kinds and all(c[1] == "1.1.1.1" for c in cb)


@kt("hk_toan_ven", "Mã khác biệt khớp rpm -V (S kích thước, M quyền, 5 nội dung)")
def _(r):
    goc = {"a": (0o644, "xxx"), "b": (0o644, "same"), "c": (0o600, "keep")}
    nay = {"a": (0o644, "xxxy"), "b": (0o755, "same"), "c": (0o600, "keep"), "d": (0o644, "new")}
    khac = dict(hk.so_ban_chup(hk.chup(goc), hk.chup(nay)))
    return khac == {"a": "S.5", "b": ".M.", "d": "mới"} and "c" not in khac


@kt("hk_selinux", "Quyền tệp thường xét trước, rồi luật SELinux theo chế độ")
def _(r):
    luat = {("httpd_t", "content_t"): {"read"}}
    return (hk.selinux(("httpd_t", "content_t", "read", True), luat, "enforcing")[0] is True
            and hk.selinux(("httpd_t", "home_t", "read", True), luat, "enforcing")[0] is False
            and hk.selinux(("httpd_t", "content_t", "read", False), luat, "enforcing")[0] is False
            and hk.selinux(("httpd_t", "home_t", "read", True), luat, "permissive")[0] is True
            and hk.selinux(("httpd_t", "home_t", "read", True), luat, "disabled")[0] is True)


@kt("hk_leo_thang", "Phát hiện thư mục ai cũng ghi được và tệp SUID lạ")
def _(r):
    quyen = {"/opt": 0o755, "/opt/x": 0o777, "/tmp": 0o1777, "/usr/bin/passwd": 0o4755, "/home/u/.z": 0o4755, "/srv/a.sh": 0o755}
    dv = [("bk", "root", "/opt/x/run.sh"), ("web", "root", "/srv/a.sh"), ("st", "u", "/opt/x/c.sh")]
    loi = dict(hk.soat_leo_thang(dv, quyen, ["/usr/bin/passwd"]))
    return (loi.get("bk", "").startswith("ai cũng ghi được") and "web" not in loi
            and loi.get("/home/u/.z") == "SUID lạ" and "/usr/bin/passwd" not in loi)


@kt("hk_beacon", "Nhận ra liên lạc đều đặn, bỏ qua truy cập lộn xộn")
def _(r):
    kn = {("m", "c2"): [0, 300, 600, 900, 1200], ("m", "web"): [0, 5, 500, 2000]}
    nghi = {x[1] for x in hk.tim_lien_lac_deu(kn, 4, 10)}
    return "c2" in nghi and "web" not in nghi


@kt("hk_phap_y", "Phát hiện tiến trình bị giấu và cha giả mạo")
def _(r):
    quet = {700: (600, "services.exe"), 912: (700, "svchost.exe"), 4732: (1, "explorer.exe"),
            7124: (4732, "nc64.exe"), 8800: (4732, "svchost.exe")}
    ds = {k: v for k, v in quet.items() if k != 7124}
    an = hk.tien_trinh_an(ds, quet)
    sai = hk.sai_cha(quet, {"svchost.exe": "services.exe"})
    return an == [7124] and 8800 in sai and 912 not in sai


@kt("hk_deauth", "Đếm deauth theo cửa sổ trượt, báo đúng đích vượt ngưỡng")
def _(r):
    dests = ["A", "B", "C"]
    khung = [(i, r.choice(["deauth", "data", "deauth"]), "AP", r.choice(dests)) for i in range(r.randint(5, 25))]
    nguong, cua_so = r.randint(2, 5), r.randint(3, 15)
    gan, seen, exp = {}, set(), []
    for luc, loai, _n, dch in khung:
        if loai != "deauth":
            continue
        q = gan.setdefault(dch, [])
        while q and q[0] <= luc - cua_so:
            q.pop(0)
        q.append(luc)
        if len(q) >= nguong and dch not in seen:
            seen.add(dch)
            exp.append((dch, luc, len(q)))
    return [tuple(x) for x in hk.soat_deauth(khung, nguong, cua_so)] == exp


@kt("hk_wps", "Số lần dò khớp công thức tách hai pha, chữ số kiểm đúng, không quá 11000")
def _(r):
    bay = r.randint(0, 9999999)
    pin = "%07d%d" % (bay, hk.wps_checksum(bay))
    exp = int(pin[:4]) + 1 + int(pin[4:7]) + 1
    return hk.wps_do_pin(pin) == exp and hk.wps_pin_hop_le(pin) and exp <= 11000


@kt("hk_wpa", "Dò ra đúng mật khẩu nếu có trong từ điển, không thì trả None")
def _(r):
    ssid = "".join(r.choice("abc") for _ in range(4))
    words = ["".join(r.choice("xyz123") for _ in range(r.randint(4, 8))) for _ in range(r.randint(2, 5))]
    an, sn, ma, mc = b"anonce12", b"snonce34", b"\xaa" * 6, b"\xcc" * 6
    that = r.choice(words + ["ngoai" + str(r.randint(0, 9))])
    mic = hk.wpa_mic(that, ssid, an, sn, ma, mc)
    tim = hk.wpa_do((ssid, an, sn, ma, mc, mic), words)
    if any(hk.wpa_mic(w, ssid, an, sn, ma, mc) == mic for w in words):
        return tim == next(w for w in words if hk.wpa_mic(w, ssid, an, sn, ma, mc) == mic)
    return tim is None


@kt("hk_dns", "Nhận câu khớp id + tên + cổng và tới sớm nhất, không khớp thì bỏ")
def _(r):
    hoi = {"id": r.randint(0, 65535), "ten": r.choice(["a.test", "b.test"]), "cong": r.randint(1, 65535)}
    mk = lambda: (r.randint(0, 10), r.choice([hoi["id"], r.randint(0, 65535)]), r.choice([hoi["ten"], "x.test"]), r.choice([hoi["cong"], r.randint(1, 65535)]), "ip%d" % r.randint(0, 9))
    gia, that = mk(), mk()
    hople = [x for x in (gia, that) if x[1] == hoi["id"] and x[2] == hoi["ten"] and x[3] == hoi["cong"]]
    exp = min(hople, key=lambda x: x[0])[4] if hople else None
    return hk.dns_dua(hoi, gia, that) == exp


@kt("hk_xss", "Thoát ký tự thì không ô nhập nào chạy được mã; không thoát thì thẻ có mã sẽ chạy")
def _(r):
    chay = ["<script>x</script>", "<img src=y onerror=z>", "hi<svg onload=a>", "<a href=javascript:x>"]
    s = r.choice(chay + ["Nam", "<b>đậm</b>", "a&b", "onerror=1"])
    ra, chay_loc = hk.co_xss(s, True)
    return hk.co_xss(s, False)[1] == (s in chay) and not chay_loc and html.unescape(ra) == f"<p>Xin chào {s}</p>"


@kt("hk_cmd", "Có ký tự shell thì tiêm được lệnh; truyền đối số riêng thì không")
def _(r):
    host = r.choice(["8.8.8.8", "a.com; rm -rf /", "x && id", "`whoami`", "$(cat /etc/passwd)", "ok|nc"])
    co_meta = any(c in host for c in ";|&`") or "$(" in host
    return (bool(hk.lenh_tiem(host)) == co_meta) and hk.cmd_an_toan(host) == ["ping", "-c", "1", host] and host in hk.cmd_ghep(host)


# ---------- Kiến trúc máy tính ----------
@kt("kt_bu_hai", "Mã, giải mã và cộng khớp số nguyên của Python; chỉ báo tràn khi tổng ra ngoài miền")
def _(r):
    n = r.randint(2, 16)
    x, y = (r.randint(-2 ** (n - 1), 2 ** (n - 1) - 1) for _ in range(2))
    a, b = kien.ma_bu_hai(x, n), kien.ma_bu_hai(y, n)
    tong, tran = kien.cong_bu_hai(a, b)
    return ("".join(map(str, a)) == f"{x % 2 ** n:0{n}b}" and kien.giai_bu_hai(a) == x
            and tran == (not -2 ** (n - 1) <= x + y < 2 ** (n - 1)) and (kien.giai_bu_hai(tong) - x - y) % 2 ** n == 0)


@kt("kt_float", "32 bit trùng với kiểu float của C (mô-đun struct), đọc lại đúng giá trị")
def _(r):
    x = r.choice([r.uniform(-1000, 1000), r.randint(-10 ** 9, 10 ** 9), r.uniform(1, 2) * 2.0 ** r.randint(-126, 126), 0.1, 16777217, 1.9999999999])
    tu, bat_ky = kien.ma_float(x), r.getrandbits(32)
    that = struct.unpack(">f", struct.pack(">I", bat_ky))[0]
    lai = kien.giai_float(bat_ky)
    return tu == struct.unpack(">I", struct.pack(">f", x))[0] and (lai == that or math.isnan(lai) and math.isnan(that))


@kt("kt_nhan", "Tích bằng phép nhân của Python, đúng n vòng")
def _(r):
    n = r.randint(2, 16)
    a, b = r.randrange(2 ** n), r.randrange(2 ** n)
    tich, nk = kien.nhan_tuan_tu(a, b, n)
    return tich == a * b and len(nk) == n and sum(c for c, *_ in nk) == bin(b).count("1")


@kt("kt_bo_cong", "Cộng, trừ và bit nhớ ra khớp số học trên n bit")
def _(r):
    n, tru = r.randint(2, 16), r.randint(0, 1)
    a, b = r.randrange(2 ** n), r.randrange(2 ** n)
    bit = lambda x: [int(c) for c in f"{x:0{n}b}"]
    tong, nho = kien.cong_tru(bit(a), bit(b), tru)
    return int("".join(map(str, tong)), 2) == (a - b if tru else a + b) % 2 ** n and nho == (a >= b if tru else a + b >= 2 ** n)


@kt("kt_den_bao", "Đèn sáng đúng theo số nhịp đã bật liên tục, chia lấy dư cho 4")
def _(r):
    ct, dem = [int(r.random() < 0.85) for _ in range(r.randint(1, 40))], 0
    for bat, (_, _, _, den) in zip(ct, kien.den_bao(ct)):
        if den != [int(bat and dem % 4 >= k) for k in (1, 2, 3)]:
            return False
        dem = dem + 1 if bat else 0
    return True


@kt("kt_lc3", "Chương trình nhân của sách cho đúng tích với mọi cặp số, đúng số lệnh")
def _(r):
    a, b = r.randint(-300, 300), r.randint(1, 60)
    o = [int(t, 16) for t in kien._MA_MAY.split()][:7] + [a % 65536, b]
    thanh_ghi, so_lenh = kien.chay_lc3({0x3050 + i: x for i, x in enumerate(o)}, 0x3050)
    return kien.mo_rong_dau(thanh_ghi[3], 16) == a * b and so_lenh == 4 + 3 * b


@kt("kt_hop_ngu", "Dịch ra đúng mã máy in ở hình 7.3 của Patt và Patel", 1)
def _(r):
    ct = kien._doc_hop_ngu("""AND R2,R2,#0
LD R3,PTR
TRAP x23
LDR R1,R3,#0
TEST ADD R4,R1,#-4
BRz OUTPUT
NOT R1,R1
ADD R1,R1,R0
NOT R1,R1
BRnp GETCHAR
ADD R2,R2,#1
GETCHAR ADD R3,R3,#1
LDR R1,R3,#0
BRnzp TEST
OUTPUT LD R0,ASCII
ADD R0,R0,R2
TRAP x21
TRAP x25
ASCII .FILL x0030
PTR .FILL x4000""")
    bang = kien.lap_bang_nhan(ct, 0x3000)
    ma = [kien.dich_lenh(lenh, th, 0x3000 + i, bang) for i, (_, lenh, th) in enumerate(ct)]
    return bang == {"TEST": 0x3004, "GETCHAR": 0x300B, "OUTPUT": 0x300E, "ASCII": 0x3012, "PTR": 0x3013} and ma == [int(b, 2) for b in """
        0101010010100000 0010011000010001 1111000000100011 0110001011000000 0001100001111100 0000010000001000 1001001001111111
        0001001001000000 1001001001111111 0000101000000001 0001010010100001 0001011011100001 0110001011000000 0000111111110110
        0010000000000011 0001000000000010 1111000000100001 1111000000100101 0000000000110000 0100000000000000""".split()]


@kt("kt_mips", "Tách lại 32 bit ra đúng các trường; ba lệnh mẫu khớp trang 99 của Patterson và Hennessy")
def _(r):
    ten = r.choice([*kien.OP_MIPS, *kien.FUNCT_MIPS])
    rs, rt, rd, so = r.randrange(32), r.randrange(32), r.randrange(32), r.randint(-32768, 32767)
    b = f"{kien.ma_hoa_mips(ten, rs, rt, rd, so):032b}"
    op, s, t, d, funct = (int(b[i:j], 2) for i, j in ((0, 6), (6, 11), (11, 16), (16, 21), (26, 32)))
    dung = (op, d, funct) == (0, rd, kien.FUNCT_MIPS[ten]) if ten in kien.FUNCT_MIPS else op == kien.OP_MIPS[ten] and kien.mo_rong_dau(int(b[16:], 2), 16) == so
    mau = [kien.ma_hoa_mips(*kien._doc_mips(x)) for x in kien._MIPS.split("\n")]
    return (s, t) == (rs, rt) and dung and mau == [0b10001101001010000000010010110000, 0b00000010010010000100000000100000, 0b10101101001010000000010010110000]


@kt("kt_hieu_nang", "Số chu kỳ bằng tổng CPI khi liệt kê từng lệnh một")
def _(r):
    n = r.randint(1, 5)
    c, k, f = [r.randint(1, 30) for _ in range(n)], [r.randint(1, 9) for _ in range(n)], r.randint(1, 5)
    tung_lenh = [cpi for so, cpi in zip(c, k) for _ in range(so)]
    ck, tb, tg = kien.thoi_gian_cpu(c, k, f)
    return ck == sum(tung_lenh) and math.isclose(tb, sum(tung_lenh) / len(tung_lenh)) and math.isclose(tg * f, ck)


@kt("kt_amdahl", "Khớp công thức 1 / ((1 − f) + f / n), tăng dần và không vượt giới hạn")
def _(r):
    tong = r.randint(1, 500)
    phan, lan = r.randint(0, tong), sorted(r.randint(1, 1000) for _ in range(6))
    f, tang = phan / tong, [t for _, _, t in kien.amdahl(tong, phan, lan)]
    return (all(math.isclose(t, 1 / ((1 - f) + f / n)) for t, n in zip(tang, lan)) and all(a <= b + 1e-9 for a, b in zip(tang, tang[1:]))
            and (phan == tong or tang[-1] <= tong / (tong - phan) + 1e-9))


@kt("kt_duong_ong", "Lịch chạy là sớm nhất có thể so với mô phỏng từng chu kỳ")
def _(r):
    ct = []
    for _ in range(r.randint(1, 8)):
        ten, x, y, z = r.choice(["add", "lw", "sw"]), r.randint(0, 3), r.randint(0, 3), r.randint(0, 3)
        ct.append({"add": (ten, x, [y, z]), "lw": (ten, x, [y]), "sw": (ten, 0, [y, z])}[ten])
    tiep = r.randint(0, 1)
    # mỗi chu kỳ cho lệnh kế tiếp vào EX nếu mọi toán hạng đã sẵn sàng
    ex, san, ky = [], {}, 3
    while len(ex) < len(ct):
        ten, dich, nguon = ct[len(ex)]
        if all(san.get(x, 0) <= ky + (tiep and ten == "sw" and k == 0) for k, x in enumerate(nguon)):
            ex.append(ky)
            if dich:
                san[dich] = ky + (3 if not tiep else 2 if ten == "lw" else 1)
        ky += 1
    return kien.xep_duong_ong(ct, tiep) == ex


@kt("kt_du_doan", "Khớp máy trạng thái viết bằng bảng; vòng lặp 9 lần rẽ đúng 80% và 90% như sách")
def _(r):
    kq = [r.random() < 0.6 for _ in range(r.randint(1, 60))]
    bang, tt, sai = {0: (0, 1), 1: (0, 2), 2: (1, 3), 3: (2, 3)}, 0, []
    for i, x in enumerate(kq):
        if (tt in (2, 3)) != x:
            sai.append(i)
        tt = bang[tt][x]
    mot = [i for i, x in enumerate(kq) if x != (i > 0 and kq[i - 1])]
    lap = ([True] * 9 + [False]) * 5
    cuoi = [sum(i >= 40 for i in kien.du_doan_re(lap, b)) for b in (1, 2)]
    return kien.du_doan_re(kq, 2) == sai and kien.du_doan_re(kq, 1) == mot and cuoi == [2, 1]


@kt("kt_cache", "Trúng khi và chỉ khi từ lần dùng trước có ít hơn số đường khối khác cùng tập")
def _(r):
    ds, so_tap, so_duong = [r.randrange(24) for _ in range(r.randint(1, 50))], r.randint(1, 8), r.randint(1, 4)
    trung, _ = kien.cache_tap(ds, so_tap, so_duong)
    for i, x in enumerate(ds):
        truoc = max((j for j in range(i) if ds[j] == x), default=None)
        if trung[i] != (truoc is not None and len({y for y in ds[truoc + 1:i] if y % so_tap == x % so_tap}) < so_duong):
            return False
    return [kien.cache_tap([0, 8, 0, 6, 8], *c)[0].count(False) for c in ((4, 1), (2, 2), (1, 4))] == [5, 4, 3]


@kt("kt_bo_nho_ao", "Giữ nguyên độ lệch, mỗi trang một khung riêng; TLB trúng như một cache LRU")
def _(r):
    ds = [r.randrange(8) * 4096 + r.randrange(4096) for _ in range(r.randint(1, 40))]
    bang, tlb = {t: k for t, k in zip(r.sample(range(8), 4), r.sample(range(30), 4))}, r.randint(1, 4)
    cu = dict(bang)
    kq = kien.dich_dia_chi(ds, bang, tlb, 4096)
    trung, _ = kien.cache_tap([x // 4096 for x in ds], 1, tlb)
    thay = set(cu)
    for (x, t, l, loai, that), co in zip(kq, trung):
        if that % 4096 != x % 4096 or that // 4096 != bang[t] or cu.get(t, bang[t]) != bang[t] or (loai == "TLB") != co or (loai == "lỗi trang") != (t not in thay):
            return False
        thay.add(t)
    return len(set(bang.values())) == len(bang)


@kt("kt_raid", "Hỏng đĩa nào cũng khôi phục đủ; vị trí khối chẵn lẻ như hình 6.14")
def _(r):
    n = r.randint(3, 8)
    khoi = [r.randrange(256) for _ in range((n - 1) * r.randint(1, 6))]
    bang, hong = kien.xep_raid5(khoi, n), r.randrange(n)
    lai = [x for i, h in enumerate(bang) for d, x in enumerate(h) if d != (n - 1 - i) % n]
    return lai == khoi and kien.khoi_phuc(bang, hong) == [h[hong] for h in bang]


# ---------- Python nâng cao ----------
@kt("py_comprehension", "Cách dài, cách gọn và map/filter cho cùng danh sách")
def _(r):
    a, b, k = r.randint(-30, 10), r.randint(0, 40), r.randint(1, 6)
    dung = list(map(lambda x: x * x, filter(lambda x: x % k == 0, range(a, b + 1))))
    return pn.binh_phuong_vong_lap(a, b, k) == pn.binh_phuong_gon(a, b, k) == dung


@kt("py_args", "Cách chia đối số, kể cả khi báo lỗi, khớp với inspect.signature của Python")
def _(r):
    ts = r.sample("abc", r.randint(0, 3)) + ["*x"] * r.randint(0, 1) + ["**y"] * r.randint(0, 1) or ["a"]
    vt, tn = [r.randint(0, 9) for _ in range(r.randint(0, 4))], {t: r.randint(0, 9) for t in r.sample("abcde", r.randint(0, 3))}
    try:
        g = inspect.signature(eval(f"lambda {', '.join(ts)}: 0")).bind(*vt, **tn)
        g.apply_defaults()
        dung = dict(g.arguments)
    except TypeError:
        dung = None
    try:
        return pn.gan_doi_so(ts, vt, tn) == dung
    except ValueError:
        return dung is None


@kt("py_decorator", "Các lớp chạy từ trên xuống và dừng ở lớp đầu tiên cấm người gọi")
def _(r):
    cam, ten, nk = [r.choice("abcd") for _ in range(r.randint(1, 5))], r.choice("abcdef"), []
    f = pn.boc_nhieu_lop(lambda ten, mon: mon, cam, nk)
    try:
        duoc = f(ten, "x") == "x"
    except PermissionError:
        duoc = False
    n = cam.index(ten) + 1 if ten in cam else len(cam)
    return duoc == (ten not in cam) and nk == ["kiểm tra " + c for c in cam[:n]]


@kt("py_generator", "Độ dài mỗi phần trả ra bằng số nguyên âm của phần trước")
def _(r):
    tu = [xau(r, 8, "aeiouxyz", 1) for _ in range(r.randint(1, 6))]
    kq = [tu[0]]
    for t in tu[1:]:
        kq.append(t[:len(re.findall("[aeiou]", kq[-1]))])
    return pn.chay_rut_ngan(tu) == kq


@kt("py_ngoai_le", "Đúng khối except theo loại lỗi; else chỉ chạy khi không lỗi; finally luôn chạy cuối")
def _(r):
    a, b, nk = r.choice(["7", "-3", "x", "2.5"]), r.choice(["0", "4", "", "ba"]), []
    kq = pn.chia(a, b, nk)
    la_so = all(re.fullmatch(r"-?\d+", t) for t in (a, b))
    giua = "except ValueError" if not la_so else "except ZeroDivisionError" if b == "0" else "else"
    return nk == ["try", giua, "finally"] and kq == (int(a) / int(b) if giua == "else" else None)


@kt("py_with", "Mở bao nhiêu đóng bấy nhiêu, ngược thứ tự mở, dù có lỗi hay không")
def _(r):
    ten, loi, nk, nem = [f"f{i}" for i in range(r.randint(0, 5))], r.random() < 0.5, [], False
    try:
        pn.dung_with(ten, loi, nk)
    except ValueError:
        nem = True
    giua = ["thân with"] + ([] if loi else ["hết thân with"])
    return nem == loi and nk == ["mở " + t for t in ten] + giua + ["đóng " + t for t in ten[::-1]]


@kt("py_json", "json.loads đọc chuỗi tạo ra được đúng dữ liệu mà json.dumps cho")
def _(r):
    def tao(sau):
        x = r.randint(0, 7 if sau else 5)
        if x < 6:
            return [None, True, False, r.randint(-99, 99), r.random(), xau(r, 5, 'aé"\\\n\t')][x]
        return [tao(sau - 1) for _ in range(r.randint(0, 3))] if x == 6 else {r.choice(["k", 'n"', 5, None, True]): tao(sau - 1) for _ in range(r.randint(0, 3))}
    x = tao(3)
    return json.loads(pn.ma_hoa_json(x)) == json.loads(json.dumps(x))


@kt("py_mui_gio", "Giờ UTC khớp với datetime.astimezone của Python")
def _(r):
    d, lech = datetime.datetime(2000, 1, 1) + datetime.timedelta(minutes=r.randint(0, 9 * 10 ** 6)), r.randint(-14 * 60, 14 * 60)
    u = d.replace(tzinfo=datetime.timezone(datetime.timedelta(minutes=lech))).astimezone(datetime.timezone.utc)
    return pn.ve_utc(d.toordinal(), d.hour, d.minute, lech) == (u.toordinal(), u.hour, u.minute)


@kt("py_mro", "MRO khớp với type.mro() của Python, kể cả khi Python từ chối tạo lớp")
def _(r):
    cha, that = {}, {}
    for t in "ABCDE":
        cs = r.sample(list(that), min(len(that), r.randint(0, 3)))
        cha[t] = cs
        try:
            that[t] = type(t, tuple(that[c] for c in cs), {})
        except TypeError:
            try:
                pn.tinh_mro(t, cha)
                return False
            except ValueError:
                return True
        if pn.tinh_mro(t, cha) + ["object"] != [k.__name__ for k in that[t].__mro__]:
            return False
    return True


@kt("py_lru", "Số lần trúng, trượt và số mục đang giữ khớp với functools.lru_cache")
def _(r):
    k, nho = r.randint(1, 5), {}
    f = functools.lru_cache(maxsize=k)(lambda x: x * x)
    kq = [(f(x), pn.goi_co_nho(lambda v: v * v, x, nho, k)) for x in day(r, 30, 0, 7)]
    tt = f.cache_info()
    return all(a == b for a, (b, _) in kq) and sum(t for _, (_, t) in kq) == tt.hits and len(nho) == tt.currsize


@kt("py_asyncio", "Thời điểm xong bằng việc dài nhất; mọi mốc giờ khớp với tổng cộng dồn của từng việc")
def _(r):
    viec, nk = {t: day(r, r.randint(1, 4), 0, 9) for t in "ABCD"[:r.randint(1, 4)]}, []
    gio = pn.vong_lap_su_kien([pn.cong_viec(t, c, nk) for t, c in viec.items()], nk)
    moc = sorted((g, t) for t, c in viec.items() for g in itertools.accumulate([0, *c]))
    return gio == max(map(sum, viec.values())) and sorted((g, s[0]) for g, s in nk) == moc and [g for g, _ in nk] == sorted(g for g, _ in nk)


@kt("py_xuc_xac", "Đếm đủ mọi lần gieo, khớp với cách đếm bằng Counter trên cùng hạt giống", 30)
def _(r):
    a, b, n, h = r.randint(2, 12), r.randint(2, 12), r.randint(1, 200), r.randrange(10 ** 6)
    dem = pn.dem_tong_hai_vien(pn.XucXac(a), pn.XucXac(b), n, random.Random(h))
    may = random.Random(h)
    dung = collections.Counter(may.randint(1, a) + may.randint(1, b) for _ in range(n))
    return sum(dem) == n and dem == [dung[t] for t in range(2, a + b + 1)]


# ---------- C++ hiện đại ----------
@kt("cpp_khoi_tao", "Ngoặc tròn tạo đúng số phần tử, ngoặc nhọn giữ đúng danh sách và từ chối số thực")
def _(r):
    n, x, ds = r.randint(0, 9), r.randint(-9, 9), list(map(str, day(r, r.randint(0, 5), -9, 9)))
    le = [*ds, "2.5"]
    return (pp.khoi_tao_vector("(", [str(n), str(x)]) == str([x] * n) and pp.khoi_tao_vector("{", ds) == str([int(t) for t in ds])
            and "lỗi biên dịch" in pp.khoi_tao_vector("{", le) and pp.khoi_tao_int("(", [f"{x}.75"]) == str(math.trunc(float(f"{x}.75"))) and "lỗi" in pp.khoi_tao_int("{", ["7.0"]))


@kt("cpp_raii", "Mỗi đối tượng đã tạo bị huỷ đúng một lần, cặp tạo và huỷ lồng nhau đúng như dấu ngoặc")
def _(r):
    lenh, sau, so = ["{"], 1, 0
    for _ in range(r.randint(0, 25)):
        x = r.random()
        if x < 0.5:
            so += 1
            lenh.append(f"v{so}")
        elif x < 0.7:
            sau += 1
            lenh.append("{")
        elif sau > 1:
            sau -= 1
            lenh.append("}")
        if r.random() < 0.03:
            lenh.append("throw")
    nk, chong = pp.chay_pham_vi(lenh + ["}"] * sau), []
    for d in nk:
        viec, _, ten = d.partition(" ")
        if viec == "tạo":
            chong.append(ten)
        elif viec == "huỷ" and chong.pop() != ten:
            return False
    tao = lenh[:lenh.index("throw")] if "throw" in lenh else lenh
    return not chong and [d[4:] for d in nk if d.startswith("tạo")] == [t for t in tao if t[0] == "v"]


@kt("cpp_vtable", "Ô của bảng thuộc Derived khi và chỉ khi Derived có hàm cùng chữ ký; hàm không ảo không có ô")
def _(r):
    ham = [f"{t}({k}){c}" for t in "fg" for k in ("", "int") for c in ("", " const")]
    cha, con = [[(r.random() < 0.6, h) for h in r.sample(ham, r.randint(0, 6))] for _ in range(2)]
    ten_con = {h for _, h in con}
    return pp.lap_vtable(cha, con) == {h: "Derived" if h in ten_con else "Base" for ao, h in cha if ao}


@kt("cpp_variadic", "Tập phiên bản bằng tập mọi phần đuôi của các bộ kiểu, mỗi bộ chỉ sinh một lần")
def _(r):
    goi, ban = [[r.choice(["int", "double"]) for _ in range(r.randint(0, 5))] for _ in range(4)], []
    dung = all(pp.in_tung_doi_so(g, ban) == len(g) + 1 for g in goi)
    duoi = {tuple(g[i:]) for g in goi for i in range(len(g) + 1)}
    return dung and len(ban) == len(set(ban)) == len(duoi)


@kt("cpp_suy_kieu", "Khớp với bảng ví dụ in trong mục 1 của Effective Modern C++")
def _(r):
    bang = {"T&": ("int int&", "const int const int&", "const int const int&"), "const T&": ("int const int&",) * 3,
            "T": ("int int",) * 3, "T&&": ("int& int&", "const int& const int&", "const int& const int&", "int int&&")}
    dang = r.choice(list(bang))
    doi_so = [("int", True), ("const int", True), ("const int&", True), ("int", False)]
    return all(" ".join(pp.suy_kieu(dang, *d)) == b for d, b in zip(doi_so, bang[dang]))


@kt("cpp_forward", "Chỉ còn di chuyển khi từ chỗ có rvalue cuối cùng trở đi mọi lớp đều forward")
def _(r):
    lv, lop = r.random() < 0.5, [r.choice(["forward", "forward", "khong", "move"]) for _ in range(r.randint(0, 6))]
    cuoi = next((t for t in reversed(lop) if t != "forward"), "khong" if lv else "move")
    return pp.chuyen_qua_cac_lop(lv, lop) == ("move" if cuoi == "move" else "copy")


@kt("cpp_move", "Số phần tử phải chuyển bằng tổng các luỹ thừa của 2 nhỏ hơn n")
def _(r):
    n = r.randint(1, 300)
    chuyen = sum(2 ** i for i in range(20) if 2 ** i < n)
    return pp.day_vao_vector(n, True) == (n, chuyen) and pp.day_vao_vector(n, False) == (n + chuyen, 0)


@kt("cpp_unique", "Không lúc nào có hai con trỏ giữ chung một đối tượng; mỗi đối tượng hoặc còn sống hoặc bị xoá đúng một lần")
def _(r):
    lenh, co = [], ["a"]
    for _ in range(r.randint(1, 15)):
        ten = r.choice("abcd")
        nguon = r.choice([t for t in co if t != ten] or [None])
        viec = r.choice(["new", "null", "move", "copy"]) if nguon else "new"
        lenh.append((ten, viec, nguon if viec in ("move", "copy") else None))
        co.append(ten)
    giu, nk = pp.chay_unique(lenh)
    song, xoa = [d for d in giu.values() if d], re.findall(r"xoá (#\d+)", " ".join(nk))
    return sorted(song + xoa) == sorted(f"#{i + 1}" for i in range(sum(v == "new" for _, v, _ in lenh)))


@kt("cpp_shared", "Bộ đếm luôn bằng số shared_ptr đang trỏ tới đối tượng")
def _(r):
    lenh, co = [("p", "new", None), ("w", "weak", "p")], ["p"]
    for _ in range(r.randint(1, 15)):
        ten, nguon = r.choice("pqrs"), r.choice(co)
        viec = r.choice(["new", "null", "copy", "move", "weak", "lock"])
        if viec == "weak":
            ten = "w"
        elif viec == "move" and nguon == ten:
            viec = "copy"
        lenh.append((ten, viec, "w" if viec == "lock" else nguon if viec in ("copy", "move", "weak") else None))
        co += [ten] if ten != "w" else []
    giu, dem, _ = pp.chay_shared(lenh)
    return all(v == sum(d == k for t, d in giu.items() if t != "w") for k, v in dem.items())


@kt("cpp_lambda", "Bắt theo giá trị dùng ước cũ, bắt theo tham chiếu dùng ước mới")
def _(r):
    a, u, v = day(r, 12, 0, 60), r.randint(1, 9), r.randint(1, 9)
    return pp.loc_bang_lambda(a, u, v, "=") == [x for x in a if x % u == 0] and pp.loc_bang_lambda(a, u, v, "&") == [x for x in a if x % v == 0]


@kt("cpp_stl", "Khớp với itertools.groupby; sort trước thì ra đúng tập các giá trị khác nhau")
def _(r):
    a = day(r, r.randint(0, 15), 0, 4)
    return pp.unique_copy(a) == [k for k, _ in itertools.groupby(a)] and pp.unique_copy(sorted(a)) == sorted(set(a))


@kt("cpp_luong", "Biến thường khớp với mô phỏng độc lập và không vượt quá số lần tăng; atomic luôn đủ")
def _(r):
    n = r.randint(1, 3)
    lich = [0] * 3 * n + [1] * 3 * n
    r.shuffle(lich)
    vi_tri = [[i for i, x in enumerate(lich) if x == l] for l in (0, 1)]
    khoang = sorted((v[k + 2], v[k]) for v in vi_tri for k in range(0, 3 * n, 3))       # (lúc ghi, lúc đọc)
    gt = [(-1, 0)]
    for ghi, doc in khoang:
        gt.append((ghi, 1 + next(x for t, x in reversed(gt) if t < doc)))
    return pp.dem_hai_luong(lich, False) == gt[-1][1] <= 2 * n and pp.dem_hai_luong([0, 1] * n, True) == 2 * n


# ---------- Hacking theo CEH ----------
@kt("ce_chuoi", "Độ dài chuỗi khớp cách thử mọi dãy con")
def _(r):
    sk = [(t, r.choice("ab"), r.randint(1, 7)) for t in r.sample(range(50), r.randint(1, 10))]
    kq = ce.chuoi_tan_cong(sk)
    for may in {m for _, m, _ in sk}:
        g = [x for _, m, x in sorted(sk) if m == may]
        if kq[may] != max(k for k in range(1, len(g) + 1) if any(all(a < b for a, b in zip(c, c[1:])) for c in itertools.combinations(g, k))):
            return False
    return len(kq) == len({m for _, m, _ in sk})


@kt("ce_thu", "Tìm đúng chỗ đứt khi chèn thêm các dòng bịa vào dưới một chuỗi thật")
def _(r):
    n, bia, luc = r.randint(1, 6), r.randint(0, 3), 1000
    nhan = []
    for i in range(n):
        nhan.append((luc, f"m{i + 1}", f"m{i}"))
        luc -= r.randint(0, 9)
    gia = [(r.randint(0, 2000), "x", f"bia{i}") for i in range(bia)]
    if bia and r.random() < .5:
        gia[0] = (5000, "x", f"m{n}")               # tên nối đúng nhưng giờ chạy ngược
    return ce.lan_vet_thu(nhan + gia) == (n, f"m{n}")


@kt("ce_he", "Đi qua số chặng bất kỳ dưới 60 vẫn đoán đúng hệ và số chặng")
def _(r):
    ten, ttl, w = r.choice(ce.HE)
    chang = r.randint(0, 59)
    he, h = ce.doan_he(ttl - chang, w)
    la = ce.doan_he(ttl - chang, 1)[0]
    return set(he) == {t for t, x, c in ce.HE if (x, c) == (ttl, w)} and ten in he and h == chang and set(la) == {t for t, x, _ in ce.HE if x == ttl}


@kt("ce_kieu_quet", "Báo đúng những nguồn chạm đủ số cổng khác nhau, gói lặp lại không tính")
def _(r):
    kieu = {"NULL": "", "FIN": "F", "Xmas": "UPF", "Maimon": "FA", "SYN": "S"}
    goi, can, nguong = [], set(), r.randint(2, 6)
    for ip in "abc":
        k, n = r.choice(list(kieu)), r.randint(1, 8)
        goi += [(ip, c, set(kieu[k])) for c in r.sample(range(1, 99), n)] * r.randint(1, 3)
        if n >= nguong:
            can.add((ip, k, n))
    r.shuffle(goi)
    return set(ce.soat_quet(goi, nguong)) == can


@kt("ce_vung", "Phân loại địa chỉ nội bộ khớp mô-đun ipaddress; chỉ khách trong danh sách nhận được vùng")
def _(r):
    dau = r.choice(["10", "127", "172.16", "172.31", "172.32", "192.168", "192.169", "169.254", "8.8", "11", "0"])
    ip = ".".join((dau.split(".") + [str(r.randint(0, 255)) for _ in range(4)])[:4])
    mang = ["0.0.0.0/8", "10.0.0.0/8", "127.0.0.0/8", "169.254.0.0/16", "172.16.0.0/12", "192.168.0.0/16"]
    that = any(ipaddress.ip_address(ip) in ipaddress.ip_network(m) for m in mang)
    vung = [("a", ip), ("b", "203.0.113.1")]
    return (ce.la_noi_bo(ip) == that and ce.ban_ghi_lo(vung) == ["a"] * that and ce.chuyen_vung(vung, "x", ["y"]) is None
            and ce.chuyen_vung(vung, "y", ["y"]) == vung == ce.chuyen_vung(vung, "x", []))


@kt("ce_cvss", "Khớp điểm của các vectơ đã công bố; hại nặng hơn thì điểm không giảm", 200)
def _(r):
    mau = {"NLNNUHHH": 9.8, "NLNNCHHH": 10.0, "NLNRCLLN": 6.1, "NLNNUHNN": 7.5, "LLLNUHHH": 7.8, "NHNNUHHH": 8.1, "NLLNUHHH": 8.8,
           "NHNRULNN": 3.1, "NLNNUNNN": 0.0, "NLNRUHHH": 8.8, "PLNNUHHH": 6.8, "NLNNCNLN": 5.8}
    ten = ("AV", "AC", "PR", "UI", "S", "C", "I", "A")
    v, d = r.choice(list(mau.items()))
    x = dict(zip(ten, (r.choice(t) for t in ("NALP", "LH", "NLH", "NR", "U", "HLN", "HLN", "HLN"))))
    y = {**x, r.choice("CIA"): "H"}
    return ce.cvss(dict(zip(ten, v))) == d and 0 <= ce.cvss(x) <= ce.cvss(y) <= 10


@kt("ce_cau_vong", "Tra ra mọi PIN nằm trên các chuỗi; ngoài chuỗi thì báo không có", 40)
def _(r):
    dai, dau = r.randint(1, 6), [f"{x:02d}" for x in r.sample(range(100), r.randint(1, 8))]
    bang, phu = ce.lap_bang(dau, dai, 2), set()
    for x in dau:
        for i in range(dai):
            phu.add(x)
            x = ce.rut(ce.bam_md5(x), i, 2)
    pin = f"{r.randrange(100):02d}"
    return ce.tra_bang(bang, ce.bam_md5(pin), dai, 2) == (pin if pin in phu else None)


@kt("ce_tran", "Địa chỉ trở về bị đè đúng phần tràn tới; canary bắt được mọi lần tràn đổi nó; kiểm độ dài thì luôn an toàn")
def _(r):
    n, can = r.randint(1, 12), bytes(r.randrange(256) for _ in range(4))
    nhap = bytes(r.randint(65, 90) for _ in range(r.randint(0, 30)))
    dia_chi = bytearray(ce.TRO_VE.to_bytes(4, "little"))
    de = nhap[n + 4:n + 8]
    dia_chi[:len(de)] = de
    ten, ve = ce.goi_ham(nhap, n, False, b"")
    co = ce.goi_ham(nhap, n, False, can)[0].startswith("canary")
    tran = nhap[n:n + 4]
    return (ve == int.from_bytes(dia_chi, "little") and (ten == "trở về đúng chỗ") == (ve == ce.TRO_VE) and co == (tran != can[:len(tran)])
            and ce.goi_ham(nhap, n, True, b"") == ("trở về đúng chỗ", ce.TRO_VE))


@kt("ce_giau", "Đọc lại đúng tin, mỗi byte ảnh lệch không quá 1; ví dụ giấu chữ H khớp sách")
def _(r):
    tin = bytes(r.randrange(256) for _ in range(r.randint(1, 6)))
    anh = [r.randrange(256) for _ in range(8 * len(tin) + r.randint(0, 9))]
    ra = ce.giau_tin(anh, tin)
    sach = ce.giau_tin([0b00100111, 0b11101001, 0b11001000, 0b00100111, 0b11001000, 0b11101001, 0b11001000, 0b00100111, 0b11101001], b"H")
    return (ce.lay_tin(ra, len(tin)) == tin and all(abs(a - b) <= 1 for a, b in zip(anh, ra)) and len(ra) == len(anh)
            and sach == [0b00100110, 0b11101001, 0b11001000, 0b00100110, 0b11001001, 0b11101000, 0b11001000, 0b00100110, 0b11101001])


@kt("ce_yara", "Vị trí khớp trùng với biểu thức chính quy trên byte")
def _(r):
    tep = bytes(r.randrange(3) for _ in range(r.randint(0, 30)))
    cac = {str(i): [r.choice([0, 1, 2, None]) for _ in range(r.randint(1, 5))] for i in range(3)}
    tim = {t: re.search(b"".join(b"." if x is None else re.escape(bytes([x])) for x in m), tep, re.S) for t, m in cac.items()}
    dung = {t: x.start() if x else -1 for t, x in tim.items()}
    can = r.randint(1, 3)
    return ce.quet_yara(tep, cac, can) == (sum(v >= 0 for v in dung.values()) >= can, dung)


@kt("ce_mac", "Bảng đủ chỗ thì chỉ phát tràn khi chưa gặp đích; có giới hạn MAC thì kẻ bơm MAC giả bị khoá, người khác không ảnh hưởng")
def _(r):
    khung = [(r.randint(1, 3), "", "") for _ in range(20)]
    khung = [(c, f"m{c}{r.randint(0, 1)}", f"m{r.randint(1, 3)}{r.randint(0, 1)}") for c, _, _ in khung]
    ra, day = ce.chuyen_mach(khung, 100, 0)
    thay = set()
    for (c, nguon, dich), kq in zip(khung, ra):
        thay.add(nguon)
        if kq != (f"cổng {dich[1]}" if dich in thay else "mọi cổng"):
            return False
    lu = [(9, f"gia{i}", "z") for i in range(50)]
    tran, _ = ce.chuyen_mach(lu + khung, 10, 0)
    ra2, _ = ce.chuyen_mach(lu + khung, 10, 2)
    return day == len(thay) and ra2[2:50] == ["chặn"] * 48 and ra2[50:] == ra and set(tran[50:]) == {"mọi cổng"}


@kt("ce_syn", "Hàng chờ đủ rộng thì không ai bị từ chối; bị dội thì khách thật bị từ chối nhưng SYN cookie vẫn nối được")
def _(r):
    khach = [f"k{i}" for i in range(r.randint(1, 5))]
    lu = r.randint(5, 40)
    goi = [(0, "SYN", f"gia{i}") for i in range(lu)] + [(1, "SYN", k) for k in khach] + [(2, "ACK", k) for k in khach]
    rong, chat = ce.hang_cho(goi, lu + len(khach), 75), ce.hang_cho(goi, lu, 75)
    muon = ce.hang_cho([(t + 75 * (t > 0), l, k) for t, l, k in goi], lu, 75)
    gia_mao = ce.hang_cho_cookie([(0, "ACK", "ke_xau")], b"k")
    return rong == (khach, []) and chat == ([], khach) and muon == (khach, []) and ce.hang_cho_cookie(goi, b"k") == khach and gia_mao == []


@kt("ce_manh", "Ráp mảnh tới lộn xộn ra đúng văn bản gốc; mảnh trễ quá hạn thì mất phần trước")
def _(r):
    s = xau(r, 30, "abcxyz /", 2)
    cat = sorted({0, len(s), *(r.randint(0, len(s)) for _ in range(4))})
    manh = [(a, s[a:b]) for a, b in zip(cat, cat[1:])]
    r.shuffle(manh)
    du = [(i, a, c) for i, (a, c) in enumerate(manh)]
    k = r.randint(1, len(s) - 1)
    return ce.rap_manh(du, 100) == s and ce.rap_manh([(0, 0, s[:k]), (15, k, s[k:])], 10) == "" and ce.rap_manh([(0, 0, s[:k]), (15, k, s[k:])], 20) == s


@kt("ce_ma_phien", "Mã tăng theo bước cố định lộ đúng bước; ví dụ trong sách nhảy 1894 rồi 1704")
def _(r):
    dau, buoc, k = r.choice(["VW", "sess", "u7x"]), r.randint(1, 500), r.randint(10 ** 6, 9 * 10 ** 6)
    ma = [f"{dau}{k + i * buoc}" for i in range(r.randint(2, 6))]
    sach = ce.soat_ma_phien(["VW30422101518909", "VW30422101520803", "VW30422101522507"])[1]
    that = [f"{r.getrandbits(128):032x}" for _ in range(8)]
    return ce.soat_ma_phien(ma)[1] == [buoc] * (len(ma) - 1) and sach == [1894, 1704] and max(ce.soat_ma_phien(that)[1]) > 2 ** 64


@kt("ce_ssrf", "Tên máy tách ra khớp thư viện urllib; không địa chỉ nào được tải mà trỏ vào mạng nội bộ")
def _(r):
    may = r.choice(["tin.example", "la.example", "nha.example", "127.0.0.1"])
    url = f"{r.choice(['https', 'http', 'ftp'])}://{r.choice(['', 'an@', 'tin.example@', 'a:b@'])}{may}{r.choice(['', ':443', ':8080'])}{r.choice(['', '/', '/a@b', '?x=/@tin.example'])}"
    dns = {"tin.example": "203.0.113.5", "nha.example": "10.1.2.3"}
    u = urllib.parse.urlsplit(url)
    duoc = ce.xet_url(url, ["tin.example", "nha.example"], dns) is None
    return ce.tach_url(url) == (u.scheme, u.hostname) and duoc == (u.scheme == "https" and u.hostname == "tin.example")


@kt("ce_sql_mu", "Lấy lại đúng chuỗi, mỗi ký tự tốn 6 hoặc 7 câu; bị khoá sớm thì chỉ lộ phần đầu")
def _(r):
    s = "".join(chr(r.randint(32, 126)) for _ in range(r.randint(1, 12)))
    ra, cau = ce.do_mu(s, 10 ** 6)
    nguong = r.randint(1, 60)
    phan, dung = ce.do_mu(s, nguong)
    return ra == s and 6 * len(s) <= cau <= 7 * len(s) and s.startswith(phan) and dung <= nguong and len(phan) >= min(len(s), nguong // 7)


@kt("ce_quyen_app", "Đủ quyền nền thì không báo gì; quyền thừa đúng bằng hiệu hai tập")
def _(r):
    loai, moi = r.choice(list(ce.NEN)), ["CAMERA", "CONTACTS", "SMS", "INTERNET", "MICROPHONE", "LOCATION", "STORAGE", "ACCESSIBILITY"]
    q = set(r.sample(moi, r.randint(0, 6)))
    thua, nguy = ce.soat_quyen(loai, q)
    return (set(thua) | (q & ce.NEN[loai]) == q and not set(thua) & ce.NEN[loai] and ce.soat_quyen(loai, ce.NEN[loai]) == ([], [])
            and (bool(thua) or not nguy) and ("nghe lén" in nguy) == ({"MICROPHONE", "INTERNET"} <= q and loai != "nhan_tin"))


@kt("ce_modbus", "Khung đóng gói bằng mô-đun struct đọc lại đúng; chỉ lệnh ghi từ máy lạ bị báo")
def _(r):
    ham, may, du = r.choice([1, 2, 3, 4, 5, 6, 15, 16, 99]), r.randint(0, 255), bytes(r.randrange(256) for _ in range(r.randint(0, 6)))
    goi = struct.pack(">HHHBB", r.randrange(65536), 0, 2 + len(du), may, ham) + du
    ip = r.choice(["a", "b"])
    kq = "mã hàm lạ" if ham == 99 else "ghi trái phép" if ham in (5, 6, 15, 16) and ip == "b" else "hợp lệ"
    return ce.doc_modbus(goi) == (may, ham) and ce.soat_modbus([(ip, goi), (ip, goi + b"0"), (ip, goi[:5])], ["a"]) == [kq, "khung hỏng", "khung hỏng"]


@kt("ce_iam", "So dấu * khớp biểu thức chính quy; câu Deny luôn thắng dù đứng ở đâu", 300)
def _(r):
    mau, chu = xau(r, 6, "ab*"), xau(r, 8, "ab")
    cs = [(r.choice(["Allow", "Allow", "Deny"]), xau(r, 3, "ab*"), xau(r, 3, "ab*")) for _ in range(r.randint(0, 4))]
    re_sao = lambda m, s: re.fullmatch(".*".join(map(re.escape, m.split("*"))), s) is not None
    hd, tn = xau(r, 3, "ab"), xau(r, 3, "ab")
    khop = {h for h, a, b in cs if re_sao(a, hd) and re_sao(b, tn)}
    dung = "cấm rõ ràng" if "Deny" in khop else "cho phép" if khop else "không ai cho phép"
    return ce.khop_sao(mau, chu) == re_sao(mau, chu) and ce.xet_quyen(cs, hd, tn) == dung


@kt("ce_ecb", "Giải mã CBC ra bản rõ; ECB lặp khối đúng như bản rõ; hỏng một khối mã chỉ sai hai khối")
def _(r):
    tin, khoa, iv = b"".join(r.choice([b"ABCDEFGH", b"12345678"]) for _ in range(6)) + b"x" * r.randint(0, 9), b"k", r.randbytes(8)
    ecb, cbc = ce.ma_ecb(tin, khoa), ce.ma_cbc(tin, khoa, iv)
    hong = list(cbc)
    hong[1] = bytes([hong[1][0] ^ 1]) + hong[1][1:]
    giai = lambda ds: [ce.xor(ce.ma_khoi(b, khoa, range(3, -1, -1)), t) for b, t in zip(ds, [iv] + ds)]
    sai = [i for i, (a, b) in enumerate(zip(giai(cbc), giai(hong))) if a != b]
    return ce.giai_cbc(cbc, khoa, iv) == tin and len(set(ecb)) == len(set(ce.cat_khoi(tin))) and len(set(cbc)) == len(cbc) and sai == [1, 2]


@kt("ce_dh", "Hai bên ra cùng khoá bằng g^(ab); kẻ đứng giữa biết cả hai khoá riêng")
def _(r):
    p = r.choice([23, 101, 7919, 104729])
    g, a, b, m = r.randint(2, p - 1), *(r.randint(1, 10 ** 5) for _ in range(3))
    A, B, k1, k2 = ce.trao_khoa(p, g, a, b)
    ka, kb, _, _ = ce.dung_giua(p, g, a, b, m)
    return k1 == k2 == pow(g, a * b, p) and (A, B) == (pow(g, a, p), pow(g, b, p)) and ka == pow(A, m, p) and kb == pow(B, m, p)


# ---------- Hacking: rủi ro và chuẩn mới ----------
@kt("hm_loi", "Hoàn lại thì tổng tiền không đổi dù lỗi ở bước nào; không hoàn lại thì mất đúng phần đã trừ")
def _(r):
    dau = {t: r.randint(0, 100) for t in "abcd"}
    so, hong = r.randint(1, 50), r.randint(0, 2)
    buoc = [("a", -so), (r.choice("bcd"), so)]
    kin, xong = hm.chuyen_tien(dict(dau), buoc, hong, True)
    ho, _ = hm.chuyen_tien(dict(dau), buoc, hong, False)
    return (sum(kin.values()) == sum(dau.values()) and xong == (hong == 0) and (xong or kin == dau)
            and sum(dau.values()) - sum(ho.values()) == (so if hong == 2 else 0)
            and [hm.cho_vao(x, m) for x in (True, False, None) for m in (True, False)] == [True, True, False, False, True, False])


@kt("hm_goi", "Khoảng cách tên khớp tìm kiếm vét cạn; mỗi kiểu sửa gói bị báo đúng loại", 60)
def _(r):
    a, b = xau(r, 4, "ab"), xau(r, 4, "ab")

    def sua(s):
        yield from (s[:i] + c + s[i:] for i in range(len(s) + 1) for c in "ab")
        yield from (s[:i] + s[i + 1:] for i in range(len(s)))
        yield from (s[:i] + c + s[i + 1:] for i in range(len(s)) for c in "ab")
        yield from (s[:i] + s[i + 1] + s[i] + s[i + 2:] for i in range(len(s) - 1))
    mot = set(sua(a))
    duyet = {("express", "4.19.2"): "aa", ("lodash", "4.17.21"): "bb"}
    goi = [("express", "4.19.2", "aa"), ("express", "4.19.2", "ab"), ("express", "^4.19.2", "aa"), ("express", "4.19.3", "aa"), (r.choice(["expres", "expresss", "exprses", "exprass"]), "4.19.2", "aa"), ("zzz", "1.0", "aa")]
    d = hm.khoang_cach_ten(a, b)
    return ((d == 0) == (a == b) and (d == 1) == (b in mot and a != b) and d == hm.khoang_cach_ten(b, a)
            and hm.soat_goi(goi, duyet) == ["hợp lệ", "tệp bị đổi", "chưa ghim phiên bản", "chưa duyệt", "tên nhái express", "chưa duyệt"])


@kt("hm_tro_ly", "Sau khi đọc nguồn lạ, không lời gọi nào có hại chạy được nếu chưa duyệt đúng đối số; việc khác vẫn chạy")
def _(r):
    cc = ["gui_thu", "xoa_tep", "chuyen_tien", "tom_tat", "mo_lich"]
    viec = [("doc", r.choice(["nguoi_dung", "web", "email"])) if r.random() < .3 else ("goi", r.choice(cc), r.choice("xy")) for _ in range(8)]
    duyet = {(c, d) for c in cc for d in "xy" if r.random() < .3}
    kin, ho = hm.tro_ly(viec, duyet, True), hm.tro_ly(viec, duyet, False)
    for i, v in enumerate(viec):
        la = any(w[0] == "doc" and w[1] != "nguoi_dung" for w in viec[:i])
        chan = v[0] == "goi" and la and v[1] in cc[:3] and v[1:] not in duyet
        if kin[i] != ("đã đọc" if v[0] == "doc" else "chờ người duyệt" if chan else "cho chạy"):
            return False
    return "chờ người duyệt" not in ho


@kt("hm_uy_quyen", "Quyền còn lại đúng bằng phần chung của mọi tầng; quyền mất ghi đúng tầng đầu tiên thiếu nó")
def _(r):
    tang = [(str(i), {q for q in "abcdef" if r.random() < .7}) for i in range(r.randint(1, 5))]
    con, mat = hm.quyen_hieu_luc(tang)
    dau = {q: next((ai for ai, s in tang if q not in s), None) for q in tang[0][1]}
    return con == set.intersection(*(s for _, s in tang)) and mat == {q: ai for q, ai in dau.items() if ai}


@kt("hm_passkey", "Không trang nào khác trang thật đăng nhập được, dù tên giống tới đâu")
def _(r):
    that = xau(r, 6, "abo", 3) + ".example"
    gia = r.choice([that + ".xau.example", "x" + that, that.replace(".", "-") + ".example", "cu." + that, that[1:]])
    kho = {that: b"k1", "khac.example": b"k2"}
    kq = hm.dang_nhap_passkey(kho, that, gia, str(r.random()))
    return hm.dang_nhap_passkey(kho, that, that, "1") == "vào được" and kq == ("máy chủ từ chối: sai trang" if gia.startswith("cu.") else "trình duyệt không thấy khoá")


@kt("hm_mat_khau", "Đủ dài và không bị cấm thì nhận, bất kể loại ký tự; chữ có dấu gõ kiểu tổ hợp vẫn đếm đúng", 300)
def _(r):
    mk, mot = "".join(r.choice("aB1! é") for _ in range(r.randint(0, 20))), r.random() < .5
    cam = {mk.lower()} if r.random() < .3 else {"khac"}
    dung = "quá ngắn" if len(mk) < (15 if mot else 8) else "trong danh sách cấm" if mk.lower() in cam else "nhận"
    return hm.xet_mat_khau(mk, cam, mot) == dung == hm.xet_mat_khau(mk.replace("é", "e\u0301"), cam, mot)


@kt("hm_oauth", "PKCE ra đúng ví dụ trong RFC 7636; so cả chuỗi chỉ nhận một địa chỉ; bí mật khác thì không đổi được mã")
def _(r):
    dk, duoi = "https://app.example/ve", xau(r, 6, "a./?", 1)
    bi_mat, trom = xau(r, 60, "abc-._~", 43), xau(r, 60, "abc-._~", 43)
    thach = hm.pkce_s256(bi_mat)
    return (hm.pkce_s256("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk") == "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM" and len(thach) == 43
            and hm.cap_ma(dk, dk, True) and not hm.cap_ma(dk, dk + duoi, True) and hm.cap_ma(dk, dk + duoi, False)
            and hm.doi_ma(thach, bi_mat) and hm.doi_ma(thach, trom) == (trom == bi_mat))


@kt("hm_luong_tu", "Thứ tự xếp khớp cách mô phỏng từng năm: dữ liệu tạo trước ngày chuyển xong còn phải giữ kín khi máy đã có")
def _(r):
    z = r.randint(1, 15)
    he = [(f"h{i}", r.choice(["ECDH", "ECDSA", "AES-256"]), r.randint(0, 20), r.randint(0, 12)) for i in range(6)]
    kq = hm.xep_chuyen_doi(he, 2026, 2026 + z)
    tre = {}
    for ten, tt, x, y in he:            # đếm số năm kể từ khi có máy mà hệ thống còn hại được
        if tt != "AES-256":
            tre[ten] = sum(nam < (y + x if tt == "ECDH" else y) for nam in range(z, 60))
    return {t: max(0, k) for k, t, _ in kq} == tre and [k for k, *_ in kq] == sorted((k for k, *_ in kq), reverse=True)


from . import kiem_tra_it  # noqa: E402,F401  (đặt cuối tệp: mô-đun này dùng lại kt() ở trên)
