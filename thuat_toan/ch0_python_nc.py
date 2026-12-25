"""
NHẬP MÔN — PYTHON NÂNG CAO
PC: Python Crash Course, bản 3, Eric Matthes. SP: Serious Python, Julien Danjou.

Phần nào Python giấu bên trong (gói đối số, tìm phương thức, vòng lặp sự kiện…) được viết lại bằng Python
để mô phỏng từng bước. Tham số mặc định là ví dụ trong sách khi sách có.
"""

import ast
import heapq
import random
import re
from datetime import date

from ._chung import chuoi, so_nguyen


def _dong(p, ten, mac_dinh, toi_da=12):
    ds = [d.strip() for d in chuoi(p, ten, mac_dinh, 600).splitlines() if d.strip()]
    if not 1 <= len(ds) <= toi_da:
        raise ValueError(f"Cần từ 1 đến {toi_da} dòng.")
    return ds


def _tu(p, ten, mac_dinh, toi_da=12):
    ds = chuoi(p, ten, mac_dinh, 300).split()
    if not 1 <= len(ds) <= toi_da:
        raise ValueError(f"Cần từ 1 đến {toi_da} từ.")
    return ds


# ==============================================================================
# VIẾT MÃ CHẮC CHẮN
# ==============================================================================

def chia(tu_a, tu_b, nhat_ky):
    """Máy chia: ghi lại những khối nào của lệnh try được chạy."""
    nhat_ky.append("try")
    try:
        kq = int(tu_a) / int(tu_b)
    except ZeroDivisionError:
        nhat_ky.append("except ZeroDivisionError")
        kq = None
    except ValueError:
        nhat_ky.append("except ValueError")
        kq = None
    else:
        nhat_ky.append("else")         # chỉ chạy khi khối try không có lỗi
    finally:
        nhat_ky.append("finally")      # lúc nào cũng chạy
    return kq


class TaiNguyen:
    """Trình quản lý ngữ cảnh: with gọi __enter__ lúc vào, __exit__ lúc ra."""

    def __init__(self, ten, nhat_ky):
        self.ten = ten
        self.nhat_ky = nhat_ky

    def __enter__(self):
        self.nhat_ky.append("mở " + self.ten)
        return self

    def __exit__(self, loai_loi, loi, vet):
        self.nhat_ky.append("đóng " + self.ten)
        return False                   # False: lỗi đi tiếp ra ngoài


def dung_with(cac_ten, co_loi, nhat_ky):
    """with lồng nhau, mỗi tên một tầng."""
    if not cac_ten:
        nhat_ky.append("thân with")
        if co_loi:
            raise ValueError("let's try it")
        nhat_ky.append("hết thân with")
        return
    with TaiNguyen(cac_ten[0], nhat_ky):
        dung_with(cac_ten[1:], co_loi, nhat_ky)


# ký tự phải thoát trong chuỗi JSON: dấu nháy kép, gạch chéo ngược và 32 ký tự điều khiển
THOAT = {**{i: f"\\u{i:04x}" for i in range(32)}, ord("\n"): "\\n", ord('"'): '\\"', ord("\\"): "\\\\"}


def ma_hoa_json(x):
    """json.dumps thu gọn: đổi một giá trị Python thành chữ JSON."""
    if x is None:
        return "null"
    if x is True or x is False:
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return repr(x)
    if isinstance(x, str):
        return '"' + x.translate(THOAT) + '"'
    if isinstance(x, (list, tuple)):
        return "[" + ", ".join([ma_hoa_json(v) for v in x]) + "]"
    if isinstance(x, dict):
        cap = []
        for k, v in x.items():
            khoa = k if isinstance(k, str) else ma_hoa_json(k)           # khoá JSON luôn là chuỗi
            cap.append(ma_hoa_json(khoa) + ": " + ma_hoa_json(v))
        return "{" + ", ".join(cap) + "}"
    raise ValueError(f"TypeError: kiểu {type(x).__name__} không ghi được thành JSON.")


def ve_utc(ngay, gio, phut, lech):
    """Giờ địa phương → giờ UTC. ngay là số thứ tự của ngày, lech là số phút đi trước UTC."""
    tong = ngay * 1440 + gio * 60 + phut - lech
    ngay, du = divmod(tong, 1440)      # du âm cũng được: divmod lùi về ngày hôm trước
    gio, phut = divmod(du, 60)
    return ngay, gio, phut


def _chay_ngoai_le(p):
    hang = []
    for d in _dong(p, "phep_chia", "5 0\n5 2\n7 ba"):
        tu = d.split()
        if len(tu) != 2:
            raise ValueError(f"Dòng '{d}' phải có đúng hai từ, ví dụ: 5 2")
        nhat_ky = []
        kq = chia(*tu, nhat_ky)
        hang.append([d, " → ".join(nhat_ky), "None" if kq is None else f"{kq:g}"])
    return {"so_luong": sum(h[2] != "None" for h in hang), "cong_thuc": f"Số phép chia thành công trên {len(hang)} phép",
            "bang": {"cot": ["Hai chữ nhập vào", "Các khối đã chạy", "Kết quả"], "hang": hang}}


def _chay_with(p):
    nhat_ky, loi = [], "Không có lỗi."
    try:
        dung_with(_tu(p, "ten", "file1 file2", 6), so_nguyen(p, "co_loi", 1, 0, 1), nhat_ky)
    except ValueError as e:
        if str(e) != "let's try it":
            raise
        loi = f"Sau khi đóng hết, lỗi vẫn đi tiếp ra ngoài: ValueError: {e}"
    return {"so_luong": sum(d.startswith("đóng") for d in nhat_ky), "cong_thuc": "Số tài nguyên đã được đóng", "ghi_chu": loi, "ket_qua": nhat_ky}


def _chay_json(p):
    try:
        x = ast.literal_eval(chuoi(p, "gia_tri", "{'numbers': [2, 3, 5, 7, 11, 13], 'name': 'Eric', 'vip': True, 'note': None}", 300).strip())
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        raise ValueError("Hãy nhập một giá trị Python: số, chuỗi có nháy, True, None, danh sách hoặc từ điển.") from None
    s = ma_hoa_json(x)
    if re.search(r"\binf\b|\bnan\b", re.sub(r'"(\\.|[^"\\])*"', "", s)):
        raise ValueError("JSON không viết được vô cực.")
    phan = list(x.items()) if isinstance(x, dict) else [("", x)]
    return {"so_luong": len(s), "cong_thuc": "Số ký tự của chuỗi JSON", "ket_qua": [s],
            "bang": {"cot": ["Khoá", "Kiểu Python", "Viết trong JSON"], "hang": [[str(k), type(v).__name__, ma_hoa_json(v)] for k, v in phan]}}


_MOC = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)([+-])(\d\d):(\d\d)")


def _doc_moc(d):
    m = _MOC.fullmatch(d)
    if not m or not 1900 <= int(m[1]) <= 2100 or int(m[4]) > 23 or int(m[5]) > 59 or int(m[7]) > 14 or int(m[8]) > 59:
        raise ValueError(f"Mốc '{d}' sai định dạng. Ví dụ: 2017-10-29T02:30+02:00")
    try:
        ngay = date(int(m[1]), int(m[2]), int(m[3])).toordinal()
    except ValueError:
        raise ValueError(f"Mốc '{d}' có ngày không tồn tại.") from None
    return ngay, int(m[4]), int(m[5]), (int(m[7]) * 60 + int(m[8])) * (1 if m[6] == "+" else -1)


def _chay_mui_gio(p):
    kq = sorted((ve_utc(*_doc_moc(d)), d) for d in _dong(p, "moc", "2017-10-29T08:00+07:00\n2017-10-29T02:30+01:00\n2017-10-29T02:30+02:00"))
    return {"so_luong": len({u for u, _ in kq}), "cong_thuc": "Số thời điểm khác nhau",
            "bang": {"cot": ["Giờ địa phương", "Giờ UTC"], "hang": [[d, f"{date.fromordinal(n).isoformat()}T{g:02}:{ph:02}+00:00"] for (n, g, ph), d in kq]}}


# ==============================================================================
# VIẾT MÃ GỌN
# ==============================================================================

def binh_phuong_vong_lap(a, b, k):
    """Cách dài: tạo danh sách rỗng rồi thêm từng phần tử."""
    ds = []
    for x in range(a, b + 1):
        if x % k == 0:
            ds.append(x ** 2)
    return ds


def binh_phuong_gon(a, b, k):
    """Cách gọn: biểu thức, vòng lặp và điều kiện viết chung trong một cặp ngoặc vuông."""
    return [x ** 2 for x in range(a, b + 1) if x % k == 0]


def gan_doi_so(tham_so, vi_tri, theo_ten):
    """Python chia các đối số của lời gọi cho từng tham số của hàm."""
    bien, con = {}, list(vi_tri)
    for t in tham_so:
        if t.startswith("**"):
            bien[t[2:]] = {k: v for k, v in theo_ten.items() if k not in tham_so}
        elif t.startswith("*"):
            bien[t[1:]], con = tuple(con), []        # gom hết phần còn lại thành một bộ
        elif con:
            if t in theo_ten:
                raise ValueError(f"TypeError: tham số '{t}' nhận hai giá trị.")
            bien[t] = con.pop(0)
        elif t in theo_ten:
            bien[t] = theo_ten[t]
        else:
            raise ValueError(f"TypeError: thiếu đối số cho tham số '{t}'.")
    if con:
        raise ValueError(f"TypeError: thừa {len(con)} đối số theo vị trí.")
    la = [k for k in theo_ten if k not in tham_so]
    if la and not tham_so[-1].startswith("**"):
        raise ValueError(f"TypeError: hàm không có tham số '{la[0]}'.")
    return bien


def cam_nguoi_dung(ten_cam, nhat_ky):
    """Tạo ra một decorator chặn đúng một tên người dùng."""
    def trang_tri(f):
        def boc(ten, mon):
            nhat_ky.append("kiểm tra " + ten_cam)
            if ten == ten_cam:
                raise PermissionError("Người dùng này không được lấy đồ ăn")
            return f(ten, mon)
        return boc
    return trang_tri


def boc_nhieu_lop(f, cac_ten_cam, nhat_ky):
    """@cam("a") đặt trên @cam("b"): lớp gần def được bọc trước, lớp trên cùng chạy trước."""
    for ten_cam in reversed(cac_ten_cam):
        f = cam_nguoi_dung(ten_cam, nhat_ky)(f)
    return f


def rut_ngan(cac_tu):
    """Generator: yield trả ra một giá trị rồi dừng lại, send() đưa độ dài mới vào."""
    do_dai = len(cac_tu[0])
    for tu in cac_tu:
        do_dai = yield tu[:do_dai]


def chay_rut_ngan(cac_tu):
    """Độ dài của từ sau bằng số nguyên âm của từ trước."""
    may = rut_ngan(cac_tu)
    kq = [next(may)]                   # chạy tới lệnh yield đầu tiên
    try:
        while True:
            nguyen_am = sum(c in "aeiou" for c in kq[-1])
            kq.append(may.send(nguyen_am))
    except StopIteration:              # generator chạy hết
        return kq


def _chay_comprehension(p):
    a, b, k = so_nguyen(p, "a", 1, -1000, 1000), so_nguyen(p, "b", 10, -1000, 1000), so_nguyen(p, "k", 1, 1, 100)
    if b - a > 200:
        raise ValueError("Khoảng từ a tới b dài nhất là 200.")
    ds = binh_phuong_vong_lap(a, b, k)
    return {"so_luong": len(ds), "cong_thuc": f"Số phần tử của [x**2 for x in range({a}, {b + 1}) if x % {k} == 0]",
            "ket_qua": [str(ds), f"Hai cách cho cùng kết quả: {ds == binh_phuong_gon(a, b, k)}"]}


def _chay_args(p):
    tham_so = _tu(p, "tham_so", "first last **user_info", 8)
    ten = [t.lstrip("*") for t in tham_so]
    muc = [min(len(t) - len(t.lstrip("*")), 3) for t in tham_so]
    if not all(t.isidentifier() for t in ten) or len(set(ten)) < len(ten) or muc != sorted(muc) or 3 in muc or muc.count(1) > 1 or muc.count(2) > 1:
        raise ValueError("Danh sách tham số sai. Thứ tự đúng: tham số thường, rồi *args, rồi **kwargs.")
    vi_tri, theo_ten = [], {}
    for t in chuoi(p, "goi", "albert einstein location=princeton field=physics", 300).split():
        k, bang, v = t.partition("=")
        if bang and (not k.isidentifier() or k in theo_ten):
            raise ValueError(f"Đối số '{t}' sai hoặc bị lặp.")
        if not bang and theo_ten:
            raise ValueError("Đối số theo vị trí phải đứng trước đối số theo tên.")
        if bang:
            theo_ten[k] = v
        else:
            vi_tri.append(t)
    bien = gan_doi_so(tham_so, vi_tri, theo_ten)
    return {"so_luong": len(vi_tri) + len(theo_ten), "cong_thuc": f"Số đối số đã chia cho {len(tham_so)} tham số",
            "bang": {"cot": ["Tham số", "Giá trị bên trong hàm"], "hang": [[t, repr(bien[n])] for t, n in zip(tham_so, ten)]}}


def _chay_decorator(p):
    nhat_ky, cam, ten = [], _tu(p, "cam", "admin user123", 6), chuoi(p, "ten", "user123", 30).strip()
    lay = boc_nhieu_lop(lambda ten, mon: nhat_ky.append("chạy get_food") or mon, cam, nhat_ky)
    try:
        kq = "get_food trả về " + lay(ten, "pizza")
    except PermissionError as e:
        kq = f"PermissionError: {e}"
    return {"so_luong": sum(d.startswith("kiểm tra") for d in nhat_ky), "cong_thuc": f"Số lớp decorator đã chạy trên {len(cam)} lớp", "ghi_chu": kq, "ket_qua": nhat_ky}


def _chay_generator(p):
    tu = _tu(p, "cac_tu", "loremipsum dolorsit ametfoobar", 12)
    kq = chay_rut_ngan(tu)
    return {"so_luong": len(kq), "cong_thuc": "Số lần generator trả giá trị ra", "ket_qua": [str(kq)],
            "bang": {"cot": ["Từ gốc", "Trả ra", "Số nguyên âm gửi vào"], "hang": [[a, b, sum(c in "aeiou" for c in b)] for a, b in zip(tu, kq)]}}


# ==============================================================================
# BÊN TRONG PYTHON
# ==============================================================================

def tinh_mro(lop, cha):
    """Thứ tự tìm phương thức: chính lớp đó, rồi trộn MRO của các lớp cha và danh sách cha."""
    return [lop] + tron_mro([tinh_mro(c, cha) for c in cha[lop]] + [list(cha[lop])])


def tron_mro(cac_day):
    """Luôn lấy lớp đứng đầu một dãy mà không còn nằm ở phần sau của dãy nào."""
    kq = []
    cac_day = [d for d in cac_day if d]
    while cac_day:
        for d in cac_day:
            dau = d[0]
            if not any(dau in e[1:] for e in cac_day):
                break
        else:
            raise ValueError("TypeError: không xếp được MRO, thứ tự các lớp cha mâu thuẫn nhau.")
        kq.append(dau)
        cac_day = [e for e in ([x for x in d if x != dau] for d in cac_day) if e]
    return kq


def goi_co_nho(ham, x, nho, toi_da):
    """lru_cache: có sẵn thì lấy ra, chưa có thì tính; đầy thì bỏ kết quả lâu chưa dùng nhất."""
    if x in nho:
        nho[x] = nho.pop(x)            # chuyển xuống cuối: vừa dùng xong
        return nho[x], True
    if len(nho) >= toi_da:
        nho.pop(next(iter(nho)))
    nho[x] = ham(x)
    return nho[x], False


def cong_viec(ten, cac_lan_cho, nhat_ky):
    """Coroutine: mỗi yield là một chỗ chờ (await), nhường máy cho việc khác."""
    for lan, giay in enumerate(cac_lan_cho, 1):
        nhat_ky.append(f"{ten} bắt đầu chờ lần {lan}")
        yield giay
    nhat_ky.append(f"{ten} xong")


def vong_lap_su_kien(cac_viec, nhat_ky):
    """Một luồng duy nhất: luôn đánh thức việc có giờ hẹn sớm nhất. Trả về lúc mọi việc xong."""
    gio = 0
    hen = [(0, i) for i in range(len(cac_viec))]
    while hen:
        gio, i = heapq.heappop(hen)
        cho = next(cac_viec[i], None)
        nhat_ky[-1] = (gio, nhat_ky[-1])
        if cho is not None:
            heapq.heappush(hen, (gio + cho, i))
    return gio


class XucXac:
    """Một viên xúc xắc có so_mat mặt."""

    def __init__(self, so_mat=6):
        self.so_mat = so_mat

    def gieo(self, r):
        return r.randint(1, self.so_mat)


def dem_tong_hai_vien(vien_1, vien_2, n, r):
    """Gieo n lần, đếm số lần gặp mỗi tổng. dem[0] ứng với tổng 2."""
    dem = [0] * (vien_1.so_mat + vien_2.so_mat - 1)
    for _ in range(n):
        tong = vien_1.gieo(r) + vien_2.gieo(r)
        dem[tong - 2] += 1
    return dem


def _doc_lop(p):
    cha = {}
    for d in _dong(p, "cac_lop", "A\nB(A)\nC(A)\nD(B, C)", 10):
        m = re.fullmatch(r"(\w+)(?:\(([\w, ]*)\))?", d)
        ds = [t.strip() for t in (m[2] or "").split(",") if t.strip()] if m else []
        if not m or m[1] in cha or len(set(ds)) < len(ds) or not all(t in cha for t in ds):
            raise ValueError(f"Dòng '{d}' sai. Ví dụ: D(B, C), các lớp cha phải khai báo ở dòng trên.")
        cha[m[1]] = ds
    return cha


def _chay_mro(p):
    cha = _doc_lop(p)
    lop = chuoi(p, "lop", "D", 30).strip()
    if lop not in cha:
        raise ValueError(f"Không có lớp '{lop}'.")
    mro = tinh_mro(lop, cha)
    return {"so_luong": len(mro) + 1, "cong_thuc": f"Số lớp trong {lop}.mro(), kể cả object",
            "ket_qua": [" → ".join([*mro, "object"])],
            "bang": {"cot": ["Đang chạy trong lớp", "super() trỏ tới"], "hang": [[a, b] for a, b in zip(mro, [*mro[1:], "object"])]}}


def _chay_lru(p):
    goi = _tu(p, "goi", "2 2 3 4 3", 40)
    if not all(re.fullmatch(r"-?\d{1,6}", t) for t in goi):
        raise ValueError("Các đối số phải là số nguyên.")
    toi_da, nho, hang = so_nguyen(p, "toi_da", 2, 1, 20), {}, []
    for x in map(int, goi):
        kq, trung = goi_co_nho(lambda v: v * v, x, nho, toi_da)
        hang.append([f"binh_phuong({x})", kq, "trúng" if trung else "trượt", " ".join(map(str, nho))])
    trung = sum(h[2] == "trúng" for h in hang)
    return {"so_luong": trung, "cong_thuc": f"hits, còn misses = {len(hang) - trung}, maxsize = {toi_da}, currsize = {len(nho)}",
            "bang": {"cot": ["Lời gọi", "Kết quả", "Bộ nhớ đệm", "Đang giữ (cũ → mới)"], "hang": hang}}


def _chay_asyncio(p):
    viec = []
    for d in _dong(p, "viec", "A 3 1\nB 1 1 1\nC 2", 8):
        ten, *cho = d.split()
        if not cho or len(cho) > 10 or not all(re.fullmatch(r"\d{1,3}", t) for t in cho):
            raise ValueError(f"Dòng '{d}' sai. Ví dụ: A 3 1 là việc A chờ 3 giây rồi chờ 1 giây.")
        viec.append((ten, [int(t) for t in cho]))
    nhat_ky = []
    gio = vong_lap_su_kien([cong_viec(ten, cho, nhat_ky) for ten, cho in viec], nhat_ky)
    return {"so_luong": gio, "cong_thuc": f"Số giây để xong cả {len(viec)} việc. Làm lần lượt mất {sum(sum(c) for _, c in viec)} giây",
            "bang": {"cot": ["Giây thứ", "Sự kiện"], "hang": [list(x) for x in nhat_ky]}}


def _chay_xuc_xac(p):
    a, b = so_nguyen(p, "mat_1", 6, 2, 20), so_nguyen(p, "mat_2", 6, 2, 20)
    n, hat = so_nguyen(p, "n", 100, 1, 20000), so_nguyen(p, "hat_giong", 1, 0, 10 ** 6)
    dem = dem_tong_hai_vien(XucXac(a), XucXac(b), n, random.Random(hat))
    cach = [sum(1 for x in range(1, a + 1) if 1 <= t - x <= b) for t in range(2, a + b + 1)]
    return {"so_luong": max(range(len(dem)), key=dem.__getitem__) + 2, "cong_thuc": f"Tổng gặp nhiều nhất sau {n} lần gieo",
            "bang": {"cot": ["Tổng", "Số lần gặp", "Tỉ lệ gặp", "Tỉ lệ lý thuyết"], "hang": [[i + 2, d, f"{d / n:.1%}", f"{c / (a * b):.1%}"] for i, (d, c) in enumerate(zip(dem, cach))]}}


_CC, _GO, _BT = "Viết mã chắc chắn", "Viết mã gọn", "Bên trong Python"

DANH_MUC = {
    "py_comprehension": ("List comprehension", _GO, "PC Chương 4, SP Chương 8", [("a", "Từ số", 1), ("b", "Tới số", 10), ("k", "Chỉ lấy số chia hết cho", 1)], _chay_comprehension),
    "py_args":       ("Gom đối số với *args và **kwargs", _GO, "PC Chương 8", [("tham_so", "Các tham số của hàm", "first last **user_info"), ("goi", "Các đối số khi gọi", "albert einstein location=princeton field=physics")], _chay_args),
    "py_decorator":  ("Decorator: bọc thêm việc quanh một hàm", _GO, "SP Chương 7", [("cam", "Các tên bị cấm, từ trên xuống", "admin user123"), ("ten", "Người dùng gọi hàm", "user123")], _chay_decorator),
    "py_generator":  ("Generator: yield, next và send", _GO, "SP Chương 8", [("cac_tu", "Các từ", "loremipsum dolorsit ametfoobar")], _chay_generator),
    "py_ngoai_le":   ("Ngoại lệ: try, except, else, finally", _CC, "PC Chương 10", [("phep_chia", "Mỗi dòng hai chữ người dùng nhập", "5 0\n5 2\n7 ba")], _chay_ngoai_le),
    "py_with":       ("Câu lệnh with và trình quản lý ngữ cảnh", _CC, "SP Chương 13", [("ten", "Các tài nguyên cần mở", "file1 file2"), ("co_loi", "Có lỗi giữa chừng (1 / 0)", 1)], _chay_with),
    "py_json":       ("Lưu dữ liệu bằng JSON", _CC, "PC Chương 10", [("gia_tri", "Một giá trị Python", "{'numbers': [2, 3, 5, 7, 11, 13], 'name': 'Eric', 'vip': True, 'note': None}")], _chay_json),
    "py_mui_gio":    ("Thời gian và múi giờ", _CC, "SP Chương 4", [("moc", "Mỗi dòng một mốc giờ ISO 8601", "2017-10-29T08:00+07:00\n2017-10-29T02:30+01:00\n2017-10-29T02:30+02:00")], _chay_mui_gio),
    "py_mro":        ("Đa kế thừa, MRO và super()", _BT, "SP Chương 7", [("cac_lop", "Các lớp: Lớp(các lớp cha)", "A\nB(A)\nC(A)\nD(B, C)"), ("lop", "Lớp cần tính MRO", "D")], _chay_mro),
    "py_lru":        ("Nhớ kết quả với lru_cache", _BT, "SP Chương 10", [("goi", "Đối số của các lần gọi", "2 2 3 4 3"), ("toi_da", "Số kết quả giữ tối đa", 2)], _chay_lru),
    "py_asyncio":    ("Vòng lặp sự kiện và asyncio", _BT, "SP Chương 11", [("viec", "Mỗi dòng một việc: tên và các lần chờ (giây)", "A 3 1\nB 1 1 1\nC 2")], _chay_asyncio),
    "py_xuc_xac":    ("Mô phỏng ngẫu nhiên: gieo hai xúc xắc", _BT, "PC Chương 15", [("mat_1", "Số mặt viên 1", 6), ("mat_2", "Số mặt viên 2", 6), ("n", "Số lần gieo", 100), ("hat_giong", "Hạt giống ngẫu nhiên", 1)], _chay_xuc_xac),
}
