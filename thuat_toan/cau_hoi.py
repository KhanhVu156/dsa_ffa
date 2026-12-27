"""Tạo câu hỏi trắc nghiệm ngẫu nhiên cho từng bài. Ba loại: tính tay trên dữ liệu nhỏ
(đáp án do chính thuật toán của bài tính ra), điền dòng mã giả, nhận ra ý tưởng."""

import math
import random
import re

from logic import so_chinh_hop, liet_ke_chinh_hop
from . import DANH_MUC, CHUONG
from . import an_bo_sung as an, ch0_python as p0, ch0_python_nc as pn, ch0_nhap_mon as c0, ch0_cpp as pp, ch1_co_ban as c1, ch2_sap_xep as c2, ch3_liet_ke as c3, hacking as hk, hacking_ceh as ce, hacking_moi as hm, kien_truc as kien
from . import ch4_mo_hinh as c4, ch5_cau_truc as c5, ch6_do_thi as c6, ch7_cay as c7
from .bai_giang import BAI_GIANG
from .dich import dich
from .ma_gia import MA_GIA

TINH_TAY = {}     # khoá -> hàm(rng) -> (câu hỏi, đáp án đúng, [phương án sai], giải thích)

# Các bài gần trùng ý tưởng dù khác nhóm: không dùng làm phương án sai cho nhau
_GAN_GIONG = [{"huffman", "huffman_dong"}, {"cai_tui", "cai_tui_qhd", "chia_hai"}, {"hau", "hau_csp", "chinh_hop", "tap_con"},
              {"luy_thua", "luy_thua_mod", "fib_ma_tran", "truy_hoi"}, {"sap_xep_tron", "tron_day", "da_luong"},
              {"lcs", "xau_con_chung", "edit", "dtw"}, {"hoat_dong", "lap_lich_trong_so"}, {"doi_tien", "may_ban_ve"},
              {"dijkstra", "a_sao", "a_sao_ngau_nhien"}, {"min_max", "mang_co_ban"}, {"c_con_tro_ham", "noi_bot", "bon_sap_xep"}, {"to_mau", "lich_thi", "tinh_chat"},
              {"py_khuon", "c_printf"}, {"py_if", "c_if"}, {"py_lap", "c_for", "c_while"}, {"py_ham", "c_ham", "c_pham_vi"}, {"py_nhap", "c_doi_so"},
              {"py_bieu_thuc", "c_toan_tu"}, {"py_chuoi", "c_chuoi"}]


def hoi(khoa):
    def ghi(ham):
        TINH_TAY[khoa] = ham
        return ham
    return ghi


def day(r, n, lo=1, hi=20):
    return [r.randint(lo, hi) for _ in range(n)]


def khac(r, n, lo=1, hi=30):
    return r.sample(range(lo, hi + 1), n)


def ds(a):
    return "[" + ", ".join(map(str, a)) + "]"


def dao(r, a, lan=6):
    """Vài cách xếp sai của cùng dãy, làm phương án nhiễu."""
    kq = [a[::-1]]
    for _ in range(lan):
        b = list(a)
        if len(b) > 1:
            i = r.randrange(len(b) - 1)
            b[i], b[i + 1] = b[i + 1], b[i]
            if r.random() < 0.5:
                j = r.randrange(len(b) - 1)
                b[j], b[j + 1] = b[j + 1], b[j]
        kq.append(b)
    return [ds(b) for b in kq]


def co_khong(dung):
    return ("Có", ["Không"]) if dung else ("Không", ["Có"])


def _canh(e):
    return ", ".join(f"{t[0]}-{t[1]}" + (f":{t[2]}" if len(t) > 2 else "") for t in e)


def _lien_thong(r, n, them=2, ts=True):
    e = {(r.randrange(v), v) for v in range(1, n)}
    while len(e) < min(n - 1 + them, n * (n - 1) // 2):
        e.add(tuple(sorted(r.sample(range(n), 2))))
    return [(u, v, r.randint(1, 9)) if ts else (u, v) for u, v in sorted(e)]


# ==================== Nhập môn Python ====================
@hoi("py_bieu_thuc")
def _(r):
    a, b, c, d = r.randint(20, 60), r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    if r.random() < 0.4:
        a, b = r.randint(11, 50), r.randint(3, 9)
        return f"Trong Python 3, {a} // {b} và {a} % {b} lần lượt bằng bao nhiêu?", f"{a // b}, {a % b}", [f"{a % b}, {a // b}", f"{a / b:.2f}, {a % b}", f"{a // b + 1}, {a % b}"], f"{a} = {b} · {a // b} + {a % b}."
    v = p0.tinh([a, "-", b, "*", c, "%", d])
    return f"Trong Python, {a} - {b} * {c} % {d} bằng bao nhiêu?", v, [(a - b) * c % d, a - b * (c % d)], f"Nhân và chia dư cùng mức, làm từ trái sang phải: {b} * {c} = {b * c}, {b * c} % {d} = {b * c % d}, rồi mới trừ."


@hoi("py_bien")
def _(r):
    a, b = khac(r, 2, 2, 9)
    dong = r.choice([[("x", [a]), ("y", ["x"]), ("x", ["x", "+", b])], [("x", [a]), ("y", ["x", "+", b]), ("x", ["y", "*", 2])], [("x", [a]), ("y", [b]), ("x", ["y"]), ("y", ["x"])]])
    k = p0.chay_phep_gan(dong)
    viet = lambda x, y: f"x = {x}, y = {y}"
    ma = "; ".join(f"{t} = {' '.join(map(str, v))}" for t, v in dong)
    return f"Chạy lần lượt: {ma}. Cuối cùng x và y là gì?", viet(k["x"], k["y"]), [viet(k["y"], k["x"]), viet(a, b), viet(k["x"], k["x"]), viet(a + b, a + b), viet(b, a)], "Vế phải được tính với giá trị lúc đó; gán lại x không làm y đổi theo."


@hoi("py_chuoi")
def _(r):
    ma = "".join(r.choice(["ab", "c", "\\n", "\\t", "\\\\", '\\"']) for _ in range(4)) + "\\n"
    return f'len("{ma}") bằng bao nhiêu?', len(p0.doc_chuoi(ma)), [len(ma)], "Mỗi cặp gồm dấu gạch chéo ngược và ký tự sau nó chỉ là một ký tự trong chuỗi."


@hoi("py_khuon")
def _(r):
    ten, x = r.choice(["An", "Binh", "Chi"]), r.randint(100, 999) / 100
    if r.random() < 0.5:
        return f'Cho ten = "{ten}". Lệnh print(f"Chao {{ten!r}}") in ra gì?', p0.dien_khuon("Chao {ten!r}", {"ten": ten}), [f"Chao {ten}", "Chao ten", "Chao {ten!r}"], "!r in dạng thô nên có cả dấu nháy."
    return f'Cho x = {x}. Lệnh print(f"x la {{x:.1f}}") in ra gì?', p0.dien_khuon("x la {x:.1f}", {"x": x}), [f"x la {x}", "x la {x:.1f}", f"x la {int(x)}", f"x la {x:.3f}"], ".1f giữ một chữ số sau dấu chấm."


@hoi("py_nhap")
def _(r):
    a, b = khac(r, 2, 1, 9)
    if r.random() < 0.5:
        return f'Chạy python cong.py {a} {b} với script, a, b = argv. Biểu thức a + b cho kết quả gì?', f'"{a}{b}"', [str(a + b), f'"{a + b}"', "TypeError"], "Đối số dòng lệnh luôn là chuỗi, nên + là nối chuỗi. Muốn cộng số phải dùng int(a) + int(b)."
    n, m = khac(r, 2, 1, 4)
    ten = ", ".join(["script"] + list("abcd")[:n])
    return f"Chương trình có dòng {ten} = argv nhưng chỉ được chạy với {m} đối số sau tên tệp. Điều gì xảy ra?", "ValueError", ["Các tên thừa bằng None", "Các giá trị thừa bị bỏ qua", "NameError"], f"Có {n + 1} tên nhưng argv có {m + 1} giá trị."


@hoi("py_tep")
def _(r):
    dong = r.sample(["mot", "hai", "ba", "bon", "nam"], 3)
    nd = "".join(d + "\n" for d in dong)
    if r.random() < 0.5:
        k = r.randint(1, 3)
        t = p0.Tep(nd, "r")
        for _ in range(k):
            t.readline()
        return f"Tệp có ba dòng: {', '.join(dong)}. Sau khi gọi readline {k} lần rồi gọi read, kết quả của read là gì?", repr(t.read()), [repr(nd), repr(dong[-1] + "\n"), repr(""), repr(nd[len(dong[0]) + 1:])], "read đọc từ vị trí hiện tại tới hết tệp."
    che_do = r.choice("wa")
    t = p0.Tep(nd, che_do)
    t.write("moi\n")
    return f'Tệp có ba dòng: {", ".join(dong)}. Mở bằng chế độ "{che_do}", ghi "moi\\n" rồi đóng. Tệp còn mấy dòng?', t.chu.count("\n"), [1, 4, 3], 'Chế độ "w" xoá sạch nội dung cũ, chế độ "a" ghi tiếp vào cuối.'


@hoi("py_ham")
def _(r):
    a, b, c, d = r.randint(1, 20), r.randint(20, 50), r.randint(2, 9), 2 * r.randint(1, 9)
    v = p0.cong(a, p0.tru(b, p0.nhan(c, d // 2)))
    if r.random() < 0.3:
        return f"def f(x): print(x + {c}). Sau dòng kq = f({a}), biến kq bằng gì?", "None", [a + c, a, f"f({a})"], "Hàm in ra màn hình nhưng không có return nên trả về None."
    return f"cong(a, b), tru(a, b), nhan(a, b), chia(a, b) là bốn hàm cộng, trừ, nhân, chia. cong({a}, tru({b}, nhan({c}, chia({d}, 2)))) bằng bao nhiêu?", v, [a + (b - c) * d // 2, a - b + c * d // 2], f"Từ trong ra ngoài: {d // 2}, {c * d // 2}, {b - c * d // 2}, {v}."


@hoi("py_logic")
def _(r):
    ve = lambda: r.choice([[True], [False], [r.randint(1, 3), r.choice(["==", "!=", "<"]), r.randint(1, 3)], ['"a"', r.choice(["==", "!="]), r.choice(['"a"', '"b"'])]])
    tu = ve() + [r.choice(["and", "or"]), "not", "("] + ve() + [r.choice(["and", "or"])] + ve() + [")"]
    b = p0.rut_gon(tu)
    viet = lambda t: " ".join(map(str, t)).replace("( ", "(").replace(" )", ")")
    return f"Biểu thức {viet(tu)} cho kết quả gì?", str(b[-1][0]), [str(not b[-1][0])], f"Sau khi tính phép so sánh: {viet(b[0])}. Tính xong ngoặc: {viet(b[1])}."


@hoi("py_if")
def _(r):
    n, x, b = (r.choice([10, 20, 30]) for _ in range(3))
    k = p0.chon_xe(n, x, b)
    if r.random() < 0.5:
        return f"Hàm chon_xe trong bài trả về câu đầu tiên là gì khi nguoi = {n}, xe_con = {x}, xe_buyt = {b}?", k[0], ["Nên đi xe con.", "Không nên đi xe con.", "Chưa quyết được.", "Thôi, ở nhà."], "Xét từ trên xuống và dừng ở điều kiện đúng đầu tiên."
    d = r.randint(1, 10)
    dem = sum(d >= m for m in (3, 5, 8))
    return f"Cho x = {d}. Ba lệnh viết rời nhau: if x >= 3, if x >= 5, if x >= 8, mỗi lệnh in một dòng. Có mấy dòng được in?", dem, [min(dem, 1), 3], "Các if viết rời nhau được xét độc lập, khác với elif."


@hoi("py_lap")
def _(r):
    a, b, c = r.randint(0, 4), r.randint(8, 20), r.randint(1, 4)
    if r.random() < 0.5:
        k = list(range(a, b, c))
        return f"list(range({a}, {b}, {c})) có bao nhiêu phần tử?", len(k), [b - a, (b - a) // c], f"Dãy là {ds(k)}; không có {b}."
    g = p0.day_bang_while(b, c)
    return f"i = 0; while i < {b}: i = i + {c}. Khi vòng lặp dừng, i bằng bao nhiêu?", g[-1] + c, [b, g[-1]], f"Vòng cuối cùng bắt đầu với i = {g[-1]}, rồi i tăng thêm {c}."


@hoi("py_danh_sach")
def _(r):
    a = r.sample(["gau", "ho", "meo", "cho", "voi", "khi", "cao"], 6)
    if r.random() < 0.5:
        i = r.choice([-3, -2, -1, 1, 2, 3])
        return f"day = {ds(a)}. day[{i}] là gì?", p0.lay_mot(a, i), [a[i - 1], a[(i + 1) % 6], a[0]], "Chỉ số bắt đầu từ 0; chỉ số âm đếm từ cuối, −1 là phần tử cuối."
    d, c = r.randint(0, 2), r.randint(3, 5)
    k = p0.cat_lat(a, d, c)
    return f"day = {ds(a)}. day[{d}:{c}] là gì?", ds(k), [ds(a[d:c + 1]), ds(a[d + 1:c + 1]), ds(a[d:c - 1])], f"Lấy từ chỉ số {d} tới {c - 1}, không có phần tử ở chỉ số {c}."


@hoi("py_tu_dien")
def _(r):
    k = r.sample("abcdef", 3)
    v = khac(r, 3, 1, 9)
    d, hoi_k = dict(zip(k, v)), r.choice("abcdef")
    if r.random() < 0.5:
        s = "".join(r.choice("abc") for _ in range(7))
        c = s[0]
        return f"Đếm chữ trong {s!r} bằng dem[c] = dem.get(c, 0) + 1. Cuối cùng dem[{c!r}] bằng bao nhiêu?", p0.dem_tu(s)[c], [], "Mỗi lần gặp chữ đó, số đếm tăng 1; lần đầu tính từ 0."
    return f"d = {d}. d.get({hoi_k!r}, 0) bằng bao nhiêu?", d.get(hoi_k, 0), [0, *v], "get trả về giá trị của khoá, hoặc giá trị mặc định khi không có khoá."


@hoi("py_lop")
def _(r):
    m1, s1, m2, s2 = r.randint(10, 30), r.randint(3, 9), r.randint(10, 30), r.randint(3, 9)
    if r.random() < 0.4:
        return f"a = NhanVat('A', {m1}, {s1}); b = NhanVat('B', {m2}, {s2}). Sau a.danh(b), a.mau và b.mau lần lượt là gì?", f"{m1}, {m2 - s1}", [f"{m1 - s2}, {m2}", f"{m1 - s2}, {m2 - s1}", f"{m1}, {m2}"], "a.danh(b) chỉ trừ máu của b theo sức đánh của a; mỗi đối tượng có dữ liệu riêng."
    a = p0.NhanVat("A", m1, s1)
    thang, luot = p0.dau(a, p0.NhanVat("B", m2, s2))
    return f"A có máu {m1}, sức đánh {s1}; B có máu {m2}, sức đánh {s2}. A đánh trước rồi thay phiên. Ai thắng và sau mấy lượt?", f"{thang.ten}, {luot}", [f"{'AB'[thang.ten == 'A']}, {luot}", f"{thang.ten}, {luot + 1}", f"{thang.ten}, {luot - 1}"], f"A cần {-(-m2 // s1)} đòn, B cần {-(-m1 // s2)} đòn."


@hoi("py_ke_thua")
def _(r):
    x = r.randint(1, 3)
    if x == 1:
        cap = r.choice([("Con chó", "động vật", True), ("Chiếc xe", "động cơ", False), ("Sinh viên", "người", True), ("Căn nhà", "cửa sổ", False)])
        return f"{cap[0]} và {cap[1]}: nên dùng kế thừa hay hợp thành?", "Kế thừa" if cap[2] else "Hợp thành", ["Hợp thành" if cap[2] else "Kế thừa"], "“Là một” thì kế thừa, “có một” thì hợp thành."
    ten = r.choice(["ngam_dinh", "ghi_de", "sua_doi"])
    k = " · ".join(getattr(p0.Con(), ten)())
    return f"Lớp Con kế thừa Cha như trong bài. Con().{ten}() trả về gì?", k, ["Cha." + ten, "Con." + ten, f"Con: trước · Cha.{ten} · Con: sau", "AttributeError"], "ngam_dinh không được viết lại nên dùng bản của Cha; ghi_de bị thay; sua_doi gọi thêm bản của Cha qua super()."


@hoi("py_tro_choi")
def _(r):
    hd = r.choice([["noi_dua", "999"], ["noi_dua", "417"], ["noi_dua", "417", "dat_nhe"], ["chay"], ["noi_dua", "417", "nem"], ["noi_dua", "417", "dat_nhe", r.choice("12345")], ["dung_yen"]])
    d = p0.DongCo(p0.tao_ban_do(), "sanh").choi(hd)
    return f"Trong trò chơi của bài, bắt đầu ở sanh rồi làm lần lượt: {', '.join(hd)}. Cuối cùng ở đâu?", d[-1], ["sanh", "kho", "hanh_lang", "cua_thoat", "thua", "thang"], "Đường đi: " + " → ".join(d) + "."


@hoi("py_kiem_thu")
def _(r):
    if r.random() < 0.5:
        a, b = r.randint(1, 9), r.randint(1, 9)
        dung = r.random() < 0.5
        return f"def test_cong(): assert {a} + {b} == {a + b + (not dung)}. Kết quả của test này là gì?", "passed" if dung else "failed", ["failed" if dung else "passed"], f"{a} + {b} = {a + b}."
    n, h = r.randint(4, 9), r.randint(1, 3)

    def sai():
        raise AssertionError
    k = p0.chay_kiem_thu([sai] * h + [int] * (n - h))
    return f"Bộ chạy test gọi {n} hàm, trong đó {h} hàm ném AssertionError. Có bao nhiêu test đạt?", sum(v == "passed" for _, v in k), [0, n], "Một test hỏng không làm dừng các test còn lại."


@hoi("py_tu_vung")
def _(r):
    tu = r.choice(["north", "go", "the", "bear", str(r.randint(1, 99)), "smack", "KILL", "door", "nose"])
    loai = p0.quet(tu)[0][0]
    return f"Hàm quet trong bài ghi loại nào cho từ {tu!r}?", loai, ["direction", "verb", "stop", "noun", "number", "error"], "Tra bảng từ vựng trước, rồi thử đổi sang số, cuối cùng mới là error."


@hoi("py_cau")
def _(r):
    dt, tan, sau = r.choice(["eat", "kill"]), r.choice(["bear", "door"]), r.random() < 0.5
    cau = ("the princess " if sau else "") + f"{dt} the {tan}"
    c = p0.phan_tich(p0.quet(cau))
    viet = lambda *v: ", ".join(v)
    return f"Phân tích câu {cau!r}. Chủ ngữ, động từ, bổ ngữ lần lượt là gì?", viet(c.chu_ngu, c.dong_tu, c.bo_ngu), [viet("princess" if not sau else "player", dt, tan), viet(tan, dt, "player"), viet("the", dt, tan)], "Từ đệm bị bỏ qua; câu bắt đầu bằng động từ thì chủ ngữ là player."


@hoi("py_web")
def _(r):
    if r.random() < 0.5:
        yc = r.choice([("GET", "/"), ("GET", "/hello?name=An"), ("GET", "/xyz"), ("GET", "/hello"), ("POST", "/chao")])
        return f"Máy chủ trong bài trả về mã trạng thái nào cho yêu cầu {' '.join(yc)}?", str(p0.phuc_vu(*yc, "")[0]), ["200", "404", "500", "302"], "Đường dẫn / và /hello có hàm xử lý; các đường dẫn khác trả về 404."
    a, b = r.sample(["Hue", "pho", "tra", "sen"], 2)
    return f"Tham số name={a}+{b}%21 được giải mã thành chuỗi nào?", repr(p0.giai_ma_url(f"{a}+{b}%21")), [repr(f"{a}+{b}!"), repr(f"{a} {b}%21"), repr(f"{a}{b}!")], "Dấu + là dấu cách, %21 là ký tự có mã 0x21, tức dấu chấm than."


# ==================== Nhập môn C ====================
@hoi("c_printf")
def _(r):
    a, b = r.randint(2, 99), r.randint(2, 99)
    return f'Lệnh printf("%d%% cua %d", {a}, {b}); in ra gì?', c0.in_dinh_dang("%d%% cua %d", [a, b]), [f"{b}% cua {a}", f"{a}%% cua {b}", f"%d% cua {a}"], "%d lấy lần lượt từng đối số, còn %% in ra một dấu phần trăm."


@hoi("c_kieu")
def _(r):
    x, co_dau = r.randint(130, 600), r.random() < 0.5
    v = c0.luu_vao_kieu(x, 8, co_dau)[0]
    return f"Cất số {x} vào biến kiểu {'signed' if co_dau else 'unsigned'} char (8 bit) rồi đọc lại thì được số nào?", v, [x % 256 - 256 * (v == x % 256), 127, 255], f"{x} mod 256 = {x % 256}. Kiểu có dấu trừ thêm 256 khi kết quả từ 128 trở lên."


@hoi("c_toan_tu")
def _(r):
    a, b = r.randint(-30, 30), r.randint(2, 7)
    q, d = c0.chia_kieu_c(a, b)
    if r.random() < 0.5:
        return f"Trong C, {a} / {b} với hai số nguyên bằng bao nhiêu?", q, [q - 1, q + 1], "Phép chia hai số nguyên bỏ phần lẻ, không làm tròn."
    a, b = r.randint(1, 15), r.randint(1, 15)
    return f"Trong C, {a} & {b} bằng bao nhiêu?", a & b, [a | b, a ^ b, 1], f"Viết ở hệ 2: {a:04b} và {b:04b}. Mỗi bit kết quả bằng 1 khi cả hai bit bằng 1."


@hoi("c_if")
def _(r):
    d = r.choice([3, 4.5, 5, 6, 6.5, 7, 7.5, 8, 9, 10, 11])
    return f"Hàm XẾP-LOẠI trong bài trả về gì khi điểm bằng {d}?", c0.xep_loai(d), ["Loại khá", "Loại giỏi", "Loại trung bình", "Loại yếu", "Điểm sai"], "Xét từ trên xuống và dừng ở điều kiện đúng đầu tiên."


@hoi("c_switch")
def _(r):
    chon, br = r.randint(1, 4), [r.random() < 0.5 for _ in range(3)]
    ra = "".join(c0.chay_switch(chon, [1, 2, 3], list("ABCD"), [*br, True]))
    than = " ".join(f"case {i + 1}: in {c};{' break;' if b else ''}" for i, (c, b) in enumerate(zip("ABC", br)))
    return f"switch (x) {{ {than} default: in D; }} In ra gì khi x = {chon}?", ra, ["ABCD"[chon - 1:], "ABCD"[chon - 1], "D", "ABCD"], "Nhảy tới case khớp rồi chạy tiếp cho tới khi gặp break."


@hoi("c_while")
def _(r):
    n = r.randint(100, 99999)
    tong, _, vong = c0.tach_chu_so(n)
    if r.random() < 0.5:
        return f"Vòng lặp while (n > 0) n = n / 10; chạy bao nhiêu vòng khi n = {n}?", vong, [], "Mỗi vòng bỏ đi một chữ số."
    return f"Hàm TÁCH-CHỮ-SỐ cho tổng bằng bao nhiêu khi n = {n}?", tong, [], "Cộng các chữ số: " + " + ".join(str(n)) + "."


@hoi("c_for")
def _(r):
    n, m = r.randint(3, 9), r.randint(3, 9)
    if r.random() < 0.5:
        return f"for (i = 0; i < {n}; i++) for (j = 0; j < {m}; j++) dem++; làm dem tăng bao nhiêu?", n * m, [n + m, (n + 1) * (m + 1)], f"Vòng trong chạy {m} lần cho mỗi giá trị của i: {n} · {m}."
    return f"for (i = 1; i <= {n}; i++) for (j = 1; j <= i; j++) dem++; làm dem tăng bao nhiêu?", sum(map(len, c0.tam_giac_sao(n))), [n * n, n * (n - 1) // 2], f"1 + 2 + … + {n}."


@hoi("c_mang")
def _(r):
    a, cho = khac(r, 5), r.randint(8, 20)
    if r.random() < 0.5:
        k = r.randint(1, 4)
        return f"Mảng int a[{cho}], mỗi int 4 byte. a[{k}] cách đầu mảng bao nhiêu byte?", 4 * k, [k, 4 * (k + 1), 4 * cho], f"{k} · 4 = {4 * k}. Phần tử đầu tiên là a[0], cách 0 byte."
    vt, x, o = r.randint(0, 3), r.randint(31, 50), a + [0]
    c0.chen_vao_mang(o, 5, vt, x)
    return f"Chèn {x} vào chỉ số {vt} của mảng {ds(a)} thì được mảng nào?", ds(o), [ds(a[:vt + 1] + [x] + a[vt + 1:]), ds(a[:vt] + [x] + a[vt + 1:]), ds(a + [x])], "Các phần tử từ chỗ chèn trở đi dời sang phải một ô."


@hoi("c_chuoi")
def _(r):
    s, k = r.choice(["mang", "chuoi", "con tro", "bo nho", "lap trinh", "thuat toan"]), r.randint(3, 6)
    if r.random() < 0.5:
        return f'Khai báo char s[] = "{s}"; thì sizeof(s) bằng bao nhiêu?', len(s) + 1, [len(s)], "Mỗi ký tự một byte, cộng một byte cho ký tự kết thúc."
    v = c0.chep_chuoi([*s, "\\0"], k)
    n = c0.do_dai_chuoi(v)
    return f'Chép an toàn chuỗi "{s}" vào vùng đích có {k} ô char. Chuỗi trong vùng đích là gì?', f'"{"".join(v[:n])}"', [f'"{s[:k]}"', f'"{s[:k - 2]}"', f'"{s}"'], "Phải chừa một ô cho ký tự kết thúc."


@hoi("c_doi_so")
def _(r):
    tu = r.sample(["an", "binh", "chi", "dung", "20", "-v"], r.randint(2, 4))
    lenh = "./chao " + (f'"{tu[0]} {tu[1]}" ' + " ".join(tu[2:]) if r.random() < 0.5 else " ".join(tu))
    lenh = lenh.strip()
    return f"Chạy lệnh {lenh} thì argc bằng bao nhiêu?", len(c0.tach_doi_so(lenh)), [], "Tên chương trình cũng được tính; phần trong ngoặc kép là một đối số."


@hoi("c_ham")
def _(r):
    a, b = khac(r, 2)
    sao, tro = c0.thu_hai_cach_doi_cho(a, b)
    qua = r.random() < 0.5
    loi = "void f(int *p, int *q) { int t = *p; *p = *q; *q = t; } được gọi bằng f(&a, &b)" if qua else "void f(int x, int y) { int t = x; x = y; y = t; } được gọi bằng f(a, b)"
    viet = lambda v: f"a = {v[0]}, b = {v[1]}"
    return f"Cho a = {a}, b = {b}. Hàm {loi}. Sau đó a và b là gì?", viet(tro if qua else sao), [viet(sao if qua else tro), viet((a, a)), viet((b, b))], "Tham số thường là bản sao; con trỏ cho phép sửa biến của bên gọi."


@hoi("c_pham_vi")
def _(r):
    n, lan = r.randint(3, 7), r.randint(1, 3)
    tinh = {"so_lan_goi": 0}
    for _ in range(lan):
        c0.giai_thua(n, tinh)
    return f"Gọi giai_thua({n}) {lan} lần liên tiếp. Biến static so_lan_goi bắt đầu từ 0, cuối cùng bằng bao nhiêu?", tinh["so_lan_goi"], [n, lan], f"Mỗi lần tính cần {n} lời gọi lồng nhau, và biến static không bị đặt lại."


@hoi("c_con_tro")
def _(r):
    a, i, j = khac(r, 5), r.randint(1, 2), r.randint(1, 2)
    return f"int a[] = {{{ds(a)[1:-1]}}}; int *p = a + {i}; Biểu thức *(p + {j}) bằng bao nhiêu?", a[i + j], [a[i], a[j], a[i] + j], f"p + {j} trỏ tới a[{i + j}]."


@hoi("c_con_tro_ham")
def _(r):
    a = khac(r, 5, 10, 60)
    ham, viec = r.choice([(c0.tang, "return a - b;"), (c0.giam, "return b - a;"), (c0.theo_hang_don_vi, "return a % 10 - b % 10;")])
    k = c0.sap_xep_theo(a, ham)
    return f"Sắp xếp nổi bọt dãy {ds(a)} với hàm so sánh {viec} thì được dãy nào?", ds(k), [ds(sorted(a)), ds(sorted(a, reverse=True)), ds(a)] + dao(r, k), "Hai phần tử kề nhau bị đổi chỗ khi hàm so sánh trả về số dương."


@hoi("c_struct")
def _(r):
    t = [r.choice(["char", "short", "int", "double"]) for _ in range(3)]
    co = [c0._CO_KIEU[x] for x in t]
    than = " ".join(f"{x} {c};" for x, c in zip(t, "abc"))
    return f"Trên máy 64 bit thông thường, struct {{ {than} }} chiếm bao nhiêu byte?", len(c0.bo_cuc_struct(co)[1]), [sum(co)], f"Tổng dữ liệu là {sum(co)} byte; mỗi trường phải nằm ở vị trí chia hết cho cỡ của nó và tổng làm tròn lên bội của {max(co)}."


@hoi("c_heap")
def _(r):
    x, y, z = r.randint(2, 5), r.randint(2, 5), r.randint(1, 5)
    heap, giu, _ = c0.chay_lenh_bo_nho([("a", x), ("b", y), ("a", 0), ("c", z)], 20)
    if r.random() < 0.5:
        return f"Heap trống 20 ô, luôn cấp đoạn trống đầu tiên đủ dài. Chạy a = malloc({x}); b = malloc({y}); free(a); c = malloc({z}). Khối c bắt đầu ở ô số mấy (đếm từ 0)?", giu["c"][0], [0, x, x + y], f"Sau free(a) có {x} ô trống ở đầu; c cần {z} ô."
    return f"Chương trình chạy a = malloc({x}); b = malloc({y}); free(a); c = malloc({z}) rồi kết thúc. Bao nhiêu byte bị rò rỉ?", y + z, [x, x + y + z, y], "Hai khối b và c chưa được free."


@hoi("c_mang_dong")
def _(r):
    n = r.randint(5, 40)
    o, _, chep = c0.them_lien_tiep(n, c0.gap_doi)
    if r.random() < 0.5:
        return f"Mảng động có sức chứa ban đầu là 1, khi đầy thì mở rộng gấp đôi. Sau khi thêm {n} phần tử, sức chứa là bao nhiêu?", len(o), [n, len(o) * 2, len(o) // 2], f"Luỹ thừa của 2 nhỏ nhất không dưới {n}."
    return f"Mảng động có sức chứa ban đầu là 1, khi đầy thì mở rộng gấp đôi. Thêm {n} phần tử thì tổng cộng phải chép bao nhiêu lần?", chep, [n, len(o)], f"Số lần chép ở mỗi lần mở rộng là 1, 2, 4, …; tổng là {len(o)} − 1."


@hoi("c_nhap")
def _(r):
    n = r.randint(10, 999)
    d = r.choice([str(n), f"-{n}", f"{n}abc", "abc", f"{n} {n}", str(n * 10 ** 9), f"x{n}"])
    loi = c0.doc_so_nguyen(d)[0]
    return f"Hàm ĐỌC-SỐ trong bài cho kết quả gì với dòng nhập “{d}”?", loi or "Hợp lệ", ["Hợp lệ", "Không có chữ số nào", "Còn ký tự thừa sau số", "Vượt giới hạn của int"], "Kiểm tra lần lượt: có chữ số không, còn ký tự thừa không, có vừa kiểu int không."


@hoi("c_phong_thu")
def _(r):
    x = r.randint(1, 9)
    dung, sai = r.choice([(f"INT_MAX + {x}", [f"INT_MAX - {x}", f"INT_MIN + {x}", f"INT_MIN / {x + 1}"]), (f"INT_MIN - {x}", [f"INT_MIN + {x}", f"INT_MAX - {x}", f"INT_MAX / {x}"]),
                          (f"{x} / 0", [f"0 / {x}", f"{x} % {x + 1}", f"{x} - {x}"]), (f"a[{x}] với int a[{x}]", [f"a[{x - 1}] với int a[{x}]", f"a[0] với int a[{x}]"])])
    if r.random() < 0.5:
        a, b = 2 ** 31 - 1 - r.randint(1, 20), r.randint(1, 20)
        return (f"CỘNG-AN-TOÀN({a}, {b}) có báo lỗi không, biết INT_MAX = 2147483647?", *co_khong(c0.cong_an_toan(a, b)[0] != 0), f"INT_MAX − b = {2 ** 31 - 1 - b}; báo lỗi khi a lớn hơn số này.")
    return "Biểu thức nào gây ra hành vi không xác định trong C?", dung, sai, "Tràn số int, chia cho 0 và đọc ngoài mảng đều là hành vi không xác định."


# ==================== Chương 1 ====================
@hoi("euclid")
def _(r):
    g = r.randint(2, 12)
    a, b = g * r.randint(5, 15), g * r.randint(2, 9)
    u, vong, vet = c1.ucln(a, b)
    if r.random() < 0.5:
        return f"UCLN({a}, {b}) bằng bao nhiêu?", u, [], "Các cặp lần lượt là " + ", ".join(f"({x}, {y})" for x, y, _ in vet) + f", rồi ({u}, 0)."
    return f"Thuật toán Euclid chạy bao nhiêu vòng lặp với a = {a}, b = {b}?", vong, [], "Mỗi vòng thay (a, b) bằng (b, a mod b): " + ", ".join(f"({x}, {y})" for x, y, _ in vet) + "."


@hoi("mang_co_ban")
def _(r):
    a = khac(r, 6, -9, 20)
    lan = sum(a[i] > max(a[:i]) for i in range(1, 6))
    return f"Chạy TÌM-MAX trên {ds(a)}, biến max bắt đầu bằng phần tử đầu tiên. Sau đó max được gán lại bao nhiêu lần?", lan, [], "Chỉ gán lại khi gặp phần tử lớn hơn mọi phần tử đứng trước nó."


@hoi("fizzbuzz")
def _(r):
    n = r.randint(10, 99)
    return f"FizzBuzz in ra gì ở số {n}?", c1.fizz_buzz(n)[-1], ["Fizz", "Buzz", "FizzBuzz", str(n)], f"{n} mod 3 = {n % 3} và {n} mod 5 = {n % 5}."


@hoi("nguyen_to")
def _(r):
    n = r.choice([91, 97, 101, 103, 107, 109, 113, 119, 121, 127, 131, 133, 137, 139, 143, 149, 151, 157, 161, 163, 167, 169])
    u = next((d for d in range(3, n, 2) if d * d <= n and n % d == 0), None)
    d = math.isqrt(n)
    dung, sai = ("là số nguyên tố", ["là hợp số"]) if u is None else ("là hợp số", ["là số nguyên tố"])
    return f"Số {n} là số nguyên tố hay hợp số?", dung, sai, f"Chỉ cần thử các ước lẻ không quá √{n} ≈ {d}: " + ("không số nào chia hết." if u is None else f"{n} = {u} · {n // u}.")


@hoi("doan_con")
def _(r):
    a = day(r, 6, -6, 7)
    t, _, (i, j) = c1.kadane(a)
    return f"Tổng lớn nhất của một đoạn con liên tiếp, không rỗng, trong {ds(a)} là bao nhiêu?", t, [max(a), sum(a)], f"Một đoạn đạt tổng này là {ds(a[i:j + 1])}."


@hoi("fibonacci")
def _(r):
    n = r.randint(5, 9)
    if r.random() < 0.5:
        f = c1.fib_lap(n)
        return f"Với F(1) = F(2) = 1, tính F({n}) bằng đệ quy thuần cần tất cả bao nhiêu lời gọi hàm?", 2 * f - 1, [f, 2 * f, n], f"Số lời gọi là 2·F(n) − 1 = 2·{f} − 1."
    return f"Với F(1) = F(2) = 1, F({n}) bằng bao nhiêu?", c1.fib_lap(n), [c1.fib_lap(n - 1), c1.fib_lap(n + 1)], "Cộng dồn: " + ", ".join(str(c1.fib_lap(i)) for i in range(1, n + 1)) + "."


@hoi("tuan_tu_tb")
def _(r):
    n = r.choice([9, 19, 49, 99, 199, 999])
    return f"Tìm tuần tự một giá trị chắc chắn có trong mảng {n} phần tử, mọi vị trí đồng khả năng. Trung bình cần bao nhiêu phép so sánh?", (n + 1) // 2, [n, (n - 1) // 2, n + 1], f"(n + 1)/2 = {n + 1}/2."


@hoi("dem_cap")
def _(r):
    a, x = day(r, 6, 1, 7), r.randint(5, 10)
    cap = [f"{a[i]} + {a[j]}" for i in range(6) for j in range(i + 1, 6) if a[i] + a[j] == x]
    return f"Có bao nhiêu cặp vị trí i < j trong {ds(a)} có tổng bằng {x}?", c1.dem_cap_bam(a, x), [], "Các cặp: " + ("; ".join(cap) if cap else "không có") + "."


@hoi("lang_gieng")
def _(r):
    while True:
        m, d = (r.randint(0, 9), r.randint(0, 9)), [(r.randint(0, 9), r.randint(0, 9), t) for t in "ABCD"]
        kc = sorted(((x - m[0]) ** 2 + (y - m[1]) ** 2, t) for x, y, t in d)
        if kc[0][0] < kc[1][0]:
            break
    return (f"Mẫu mới ở ({m[0]}, {m[1]}). Các mẫu đã biết: " + ", ".join(f"{t}({x}, {y})" for x, y, t in d) + ". Láng giềng gần nhất theo khoảng cách Euclid là mẫu nào?",
            c1.phan_loai_1nn(m, d)[0], list("ABCD"), "Bình phương khoảng cách: " + ", ".join(f"{t} là {k}" for k, t in kc) + ".")


# ==================== Chương 2 ====================
def _dang_ky_luot(khoa, ham, viec):
    @hoi(khoa)
    def _(r):
        while True:
            a = khac(r, 6)
            vet = ham(a)["vet"]
            sau = list(vet[1][1])
            if sau != sorted(a):
                break
        return f"{viec} dãy {ds(a)} theo thứ tự tăng dần. Sau 2 bước đầu của vòng lặp ngoài, dãy là gì?", ds(sau), [ds(vet[0][1]), ds(vet[2][1]), ds(sorted(a))] + dao(r, sau), \
            f"Sau bước 1: {ds(vet[0][1])}. Sau bước 2: {ds(sau)}."


_dang_ky_luot("doi_cho", c2.sap_xep_doi_cho, "Sắp xếp đổi chỗ")
_dang_ky_luot("lua_chon", c2.sap_xep_lua_chon, "Sắp xếp lựa chọn")
_dang_ky_luot("chen", c2.sap_xep_chen, "Sắp xếp chèn")
_dang_ky_luot("noi_bot", c2.sap_xep_noi_bot, "Sắp xếp nổi bọt (duyệt từ cuối về đầu)")


@hoi("bon_sap_xep")
def _(r):
    n = r.randint(5, 12)
    if r.random() < 0.5:
        return f"Sắp xếp lựa chọn dùng bao nhiêu phép so sánh trên dãy {n} phần tử?", n * (n - 1) // 2, [n * n, n - 1, n * (n + 1) // 2], f"Luôn là n(n − 1)/2 = {n}·{n - 1}/2, dù dãy đã sắp hay chưa."
    return f"Sắp xếp chèn dùng bao nhiêu phép so sánh trên dãy {n} phần tử đã sắp tăng dần?", c2.sap_xep_chen(list(range(n)))["so_sanh"], [n * (n - 1) // 2, n, n * n], "Mỗi phần tử chỉ so sánh một lần rồi dừng, nên tổng là n − 1."


@hoi("nhanh")
def _(r):
    a = khac(r, 8)
    b = list(a)
    i, j, chot, _ = c2.phan_hoach_hoare(b, 0, 7)
    return f"Phân hoạch Hoare dãy {ds(a)}, chốt là phần tử giữa a[(l + r) div 2] với chỉ số từ 0, tức {chot}. Dãy sau lần phân hoạch đầu tiên là gì?", ds(b), [ds(a), ds(sorted(a))] + dao(r, b), \
        f"Hai con trỏ dừng ở i = {i}, j = {j}. Phần trái không lớn hơn {chot}, phần phải không nhỏ hơn {chot}."


@hoi("co_so")
def _(r):
    a = khac(r, 5, 100, 999)
    vet = c2.sap_xep_co_so(a)["vet"]
    k = r.randrange(2)
    return f"Sắp xếp cơ số dãy {ds(a)}. Sau lượt {['hàng đơn vị', 'hàng đơn vị rồi hàng chục'][k]}, dãy là gì?", ds(vet[k][2]), [ds(v[2]) for v in vet] + dao(r, vet[k][2]), "Các số vào cùng thùng giữ nguyên thứ tự đang có."


@hoi("tim_kiem")
def _(r):
    a = sorted(khac(r, 10, 1, 99))
    x = r.choice(a)
    _, b, vet = c2.tim_nhi_phan(a, x)
    return f"Tìm nhị phân x = {x} trong {ds(a)}, lấy giữa = l + (r − l) div 2. Phải xét bao nhiêu phần tử giữa?", b, [], "Lần lượt xét: " + ", ".join(str(a[v[2]]) for v in vet) + "."


@hoi("bai_tap_ch2")
def _(r):
    a = khac(r, 7)
    k = r.randint(2, 5)
    s = sorted(a, reverse=True)
    return f"Phần tử lớn thứ {k} của {ds(a)} là số nào?", c2.lon_thu_k_quickselect(a, k), [s[k - 2], s[k], s[-k]], f"Xếp giảm dần: {ds(s)}."


@hoi("tron_day")
def _(r):
    t = khac(r, 7)
    a, b = sorted(t[:4]), sorted(t[4:])
    i = j = dem = 0
    while i < 4 and j < 3:
        dem += 1
        if a[i] <= b[j]:
            i += 1
        else:
            j += 1
    return f"Trộn {ds(a)} với {ds(b)} cần bao nhiêu phép so sánh giữa hai phần tử?", dem, [7, 4], f"Khi một dãy hết thì phần còn lại được chép thẳng. Kết quả: {ds(c2.tron_hai_day(a, b))}."


@hoi("sinh_vien")
def _(r):
    ten = r.sample(["An", "Bình", "Chi", "Dũng", "Hà", "Lan"], 4)
    d = [(str(i), t, r.randint(7, 9)) for i, t in enumerate(ten)]
    # so theo chữ cái đầu: các tên trên có chữ đầu khác nhau và đều là chữ Latin cơ bản
    kq = [s[1] for s in c2.sap_xep_sinh_vien(d)]
    k = r.randrange(3)
    return "Sắp xếp theo điểm giảm dần, cùng điểm thì theo tên tăng dần: " + ", ".join(f"{t} {p}" for _, t, p in d) + f". Ai đứng thứ {k + 1}?", kq[k], ten, "Thứ tự đúng: " + ", ".join(kq) + "."


@hoi("knn")
def _(r):
    n = r.choice([3, 5, 7])
    nh = [r.choice(["đạt", "chưa đạt"]) for _ in range(n)]
    dung = "đạt" if nh.count("đạt") > n / 2 else "chưa đạt"
    return f"Với k = {n}, các láng giềng gần nhất có nhãn: " + ", ".join(nh) + ". Mẫu mới được gán nhãn gì?", dung, ["đạt", "chưa đạt"], f"“đạt” có {nh.count('đạt')} phiếu, “chưa đạt” có {nh.count('chưa đạt')} phiếu."


@hoi("top_k")
def _(r):
    n, k = r.randint(6, 12), r.randint(2, 4)
    return f"Chọn {k} phần tử lớn nhất trong {n} phần tử bằng {k} lượt lựa chọn. Cần bao nhiêu phép so sánh?", c2.top_k_lua_chon(list(range(n)), k)[1], [n * k, n * (n - 1) // 2], \
        " + ".join(str(n - 1 - i) for i in range(k)) + ": mỗi lượt bớt đi một phần tử."


# ==================== Chương 3 ====================
@hoi("chinh_hop")
def _(r):
    if r.random() < 0.5:
        n = r.randint(3, 7)
        k = r.randint(2, min(4, n - 1))
        return f"Có bao nhiêu chỉnh hợp không lặp chập {k} của {n} phần tử?", so_chinh_hop(n, k), [math.comb(n, k), n ** k, math.factorial(k)], " · ".join(str(n - i) for i in range(k)) + f" = {so_chinh_hop(n, k)}."
    ket = liet_ke_chinh_hop(4, 3)
    i = r.randrange(len(ket) - 1)
    return f"Liệt kê chỉnh hợp chập 3 của 4 theo thứ tự từ điển. Ngay sau {ds(ket[i])} là gì?", ds(ket[i + 1]), [ds(x) for x in ket[max(0, i - 2):i + 5]], "Tăng vị trí xa nhất về bên phải còn tăng được, rồi điền các số nhỏ nhất chưa dùng."


def _dang_ky_ke_tiep(khoa, ten, sinh, giai):
    @hoi(khoa)
    def _(r):
        ket = sinh(r)
        i = r.randrange(len(ket) - 1)
        return f"Liệt kê {ten} theo thứ tự từ điển. Ngay sau {ds(ket[i])} là gì?", ds(ket[i + 1]), [ds(x) for x in ket[max(0, i - 3):i + 6]], giai


_dang_ky_ke_tiep("nhi_phan", "xâu nhị phân độ dài 5", lambda r: c3.sinh_xau_nhi_phan(5), "Đổi số 0 đầu tiên từ phải sang thành 1, mọi số 1 bên phải nó thành 0.")
_dang_ky_ke_tiep("to_hop", "tổ hợp chập 3 của 7", lambda r: c3.sinh_to_hop(7, 3), "Tăng vị trí đầu tiên từ phải sang chưa đạt giá trị lớn nhất, các vị trí sau tăng liên tiếp từ nó.")
_dang_ky_ke_tiep("hoan_vi", "hoán vị của 5 phần tử", lambda r: c3.sinh_hoan_vi(5), "Tìm i xa nhất bên phải có x[i] < x[i+1], đổi chỗ với số nhỏ nhất lớn hơn nó ở bên phải, rồi đảo ngược phần đuôi.")
_dang_ky_ke_tiep("chinh_hop_lap", "chỉnh hợp có lặp chập 3 của 4", lambda r: c3.sinh_chinh_hop_lap(4, 3), "Giống cộng 1 trong hệ cơ số n, với các chữ số từ 1 tới n.")


@hoi("ha_noi")
def _(r):
    n = r.randint(3, 8)
    if r.random() < 0.5:
        return f"Chuyển {n} đĩa Tháp Hà Nội cần ít nhất bao nhiêu nước?", len(c3.thap_ha_noi(n)), [2 ** n, 2 ** (n - 1), n * n], f"2^{n} − 1."
    d = r.randint(1, n)
    return f"Trong lời giải ngắn nhất với {n} đĩa, đĩa thứ {d} (1 là nhỏ nhất) được chuyển bao nhiêu lần?", sum(x[0] == d for x in c3.thap_ha_noi(n)), [2 ** d, d], f"Đĩa d được chuyển 2^(n − d) = 2^{n - d} lần."


@hoi("luy_thua")
def _(r):
    a, n = r.randint(2, 3), r.randint(6, 40)
    v, x = [], n
    while x:
        v.append(x)
        x //= 2
    return f"Tính {a}^{n} bằng luỹ thừa nhanh. Kể cả lời gọi với số mũ 0, có bao nhiêu lời gọi đệ quy?", len(v) + 1, [n, len(v), len(v) + 3], "Số mũ lần lượt là " + ", ".join(map(str, v + [0])) + "."


@hoi("hau")
def _(r):
    n = r.randint(5, 8)
    x = r.sample(range(1, n + 1), n) if r.random() < 0.5 else r.choice(c3.n_quan_hau(n)["loi_giai"])
    cap = next(((i, j) for i in range(n) for j in range(i + 1, n) if abs(x[i] - x[j]) == j - i), None)
    d, s = co_khong(cap is None)
    return f"Đặt {n} quân hậu, quân ở hàng i nằm tại cột x[i], với x = {ds(x)}. Cách đặt này có hợp lệ không?", d, s, \
        "Mọi cặp đều khác cột và khác đường chéo." if cap is None else f"Quân ở hàng {cap[0] + 1} và hàng {cap[1] + 1} cùng đường chéo."


@hoi("ma_di_tuan")
def _(r):
    n = r.randint(5, 8)
    i, j = r.randint(1, n), r.randint(1, n)
    b = [(i + a, j + c) for a, c in c3.NUOC_MA if 1 <= i + a <= n and 1 <= j + c <= n]
    return f"Trên bàn {n} × {n}, quân mã ở hàng {i}, cột {j} có bao nhiêu nước đi?", len(b), [8], "Các ô tới được: " + ", ".join(map(str, b)) + "."


@hoi("tap_con")
def _(r):
    n, s = r.randint(5, 7), r.randint(6, 12)
    t = c3.tap_con_tong_s(n, s)[0]
    return f"Có bao nhiêu tập con của {{1, …, {n}}} có tổng bằng {s}?", len(t), [], "Các tập: " + "; ".join("{" + ", ".join(map(str, x)) + "}" for x in t) + "."


@hoi("phan_tich")
def _(r):
    n = r.randint(3, 7)
    t = c3.phan_tich_so(n)
    return f"Có bao nhiêu cách viết {n} thành tổng các số nguyên dương, không kể thứ tự (tính cả chính nó)?", len(t), [2 ** (n - 1), n], "Gồm: " + "; ".join("+".join(map(str, x)) for x in t[:8]) + ("; …" if len(t) > 8 else ".")


@hoi("ngoac")
def _(r):
    m = r.randint(2, 6)
    c = c3.so_catalan(7)
    return f"Có bao nhiêu dãy ngoặc đúng gồm {m} cặp ngoặc tròn?", len(c3.day_ngoac_dung(m)), [c[m - 1], c[m + 1], 2 ** m], f"Số Catalan C({2 * m}, {m})/({m} + 1)."


@hoi("tsp")
def _(r):
    n = 4
    w = {(i, j): r.randint(2, 15) for i in range(n) for j in range(i + 1, n)}
    C = [[0 if i == j else w[min(i, j), max(i, j)] for j in range(n)] for i in range(n)]
    k = c3.nguoi_du_lich(C)
    return "Bốn thành phố 0, 1, 2, 3 có chi phí hai chiều " + ", ".join(f"{i}-{j}: {c}" for (i, j), c in w.items()) + ". Chi phí nhỏ nhất để đi hết rồi quay về là bao nhiêu?", k["chi_phi"], \
        [sum(C[a][b] for a, b in zip(p, p[1:])) for p in ((0, 1, 2, 3, 0), (0, 1, 3, 2, 0), (0, 2, 1, 3, 0))], "Một hành trình tối ưu: " + " → ".join(map(str, k["hanh_trinh"])) + "."


def _do_vat(r):
    return r.randint(6, 10), [(r.randint(2, 6), r.randint(3, 15)) for _ in range(4)]


@hoi("cai_tui")
def _(r):
    W, dv = _do_vat(r)
    v = sorted(dv, key=lambda t: -t[1] / t[0])
    k = c3.cai_tui_nhanh_can(W, dv)
    con = W
    tl = 0
    for w, g in v:
        if w <= con:
            con, tl = con - w, tl + g
    return f"Túi chứa được {W}. Đồ vật (trọng lượng, giá trị): " + ", ".join(map(str, dv)) + ". Tổng giá trị lớn nhất là bao nhiêu?", k["gia_tri"], [tl, sum(g for _, g in dv)], "Một cách chọn tối ưu: " + ", ".join(map(str, k["chon"])) + "."


@hoi("sudoku")
def _(r):
    b = c3.DE_SUDOKU_MAU
    lg = c3.giai_sudoku(b, dung_mrv=True)["loi_giai"]
    while True:
        i, j = r.randrange(9), r.randrange(9)
        if b[i][j]:
            continue
        o = set(b[i]) | {b[k][j] for k in range(9)} | {b[i // 3 * 3 + p][j // 3 * 3 + q] for p in range(3) for q in range(3)}
        uv = [v for v in range(1, 10) if v not in o]
        break
    h, c = [v for v in b[i] if v], [b[k][j] for k in range(9) if b[k][j]]
    kh = [b[i // 3 * 3 + p][j // 3 * 3 + q] for p in range(3) for q in range(3) if b[i // 3 * 3 + p][j // 3 * 3 + q]]
    return f"Một ô trống có hàng chứa {ds(h)}, cột chứa {ds(c)}, khối chứa {ds(kh)}. Ô này còn bao nhiêu ứng viên?", len(uv), [], f"Các ứng viên: {ds(uv)}. Lời giải đặt số {lg[i][j]} vào ô này."


@hoi("sudoku_csp")
def _(r):
    m = {t: r.randint(1, 8) for t in "ABCD"}
    while sorted(m.values())[0] == sorted(m.values())[1]:
        m = {t: r.randint(1, 8) for t in "ABCD"}
    return "Bốn ô trống còn số ứng viên: " + ", ".join(f"{t} còn {v}" for t, v in m.items()) + ". Heuristic MRV điền ô nào trước?", min(m, key=m.get), list("ABCD"), "MRV luôn chọn ô có ít ứng viên nhất."


@hoi("tao_sudoku")
def _(r):
    k = r.randint(0, 3)
    dung = "Giữ ô trống, xoá tiếp ô khác" if k == 1 else "Trả giá trị lại cho ô vừa xoá"
    k = k or 2
    return f"Khi sinh đề, sau khi xoá thử một ô, bộ giải đếm được {k} lời giải. Phải làm gì?", dung, ["Giữ ô trống, xoá tiếp ô khác", "Trả giá trị lại cho ô vừa xoá", "Tạo lại lưới từ đầu"], "Đề hợp lệ phải có đúng một lời giải."


@hoi("hau_csp")
def _(r):
    i, j = sorted(r.sample(range(1, 9), 2))
    a, b = r.randint(1, 8), r.randint(1, 8)
    ly = "cùng cột" if a == b else "cùng đường chéo" if abs(a - b) == j - i else None
    d, s = co_khong(ly is None)
    return f"Trong mô hình CSP của 8 quân hậu, X[{i}] = {a} và X[{j}] = {b} có thoả ràng buộc giữa hai biến không?", d, s, f"|X[{i}] − X[{j}]| = {abs(a - b)}, còn khoảng cách hàng là {j - i}" + (f", nên hai quân {ly}." if ly else ", và hai cột khác nhau.")


@hoi("to_mau")
def _(r):
    e = _lien_thong(r, 5, r.randint(1, 5), ts=False)
    k = next(k for k in range(1, 6) if c3.to_mau_do_thi(5, e, k)["mau"])
    return f"Đồ thị 5 đỉnh (0–4) có các cạnh {_canh(e)}. Cần ít nhất bao nhiêu màu để hai đỉnh kề nhau luôn khác màu?", k, [2, 3, 4, 5], f"Một cách tô: {ds(c3.to_mau_do_thi(5, e, k)['mau'])} cho các đỉnh 0–4."


@hoi("lich_thi")
def _(r):
    mon = ["Toán", "Lý", "Hoá", "Văn"]
    dk = {t: r.sample(mon, 2) for t in ("An", "Bình", "Chi", "Dũng")}
    k = c3.xep_lich_thi(dk)
    return "Đăng ký thi: " + "; ".join(f"{t}: {', '.join(m)}" for t, m in dk.items()) + ". Cần ít nhất bao nhiêu ca để không ai trùng lịch?", k["so_ca"], [1, 2, 3, 4], "Một lịch: " + ", ".join(f"{m} ca {c}" for m, c in k["lich"].items()) + "."


@hoi("pascal")
def _(r):
    n = r.randint(4, 9)
    k = r.randint(1, n - 1)
    h = c3.tam_giac_pascal(n + 1)
    return f"C({n}, {k}) trong tam giác Pascal bằng bao nhiêu?", h[n][k], [h[n - 1][k - 1], h[n][k - 1]], f"C({n - 1}, {k - 1}) + C({n - 1}, {k}) = {h[n - 1][k - 1]} + {h[n - 1][k] if k < n else 0}."


@hoi("catalan")
def _(r):
    n = r.randint(3, 7)
    c = c3.so_catalan(n + 1)
    return f"Cho C₀ … C{n - 1} = {ds(c[:n])}. Số Catalan thứ {n} bằng bao nhiêu?", c[n], [sum(c[:n]), c[n - 1] * 2, c[n + 1]], " + ".join(f"{c[i]}·{c[n - 1 - i]}" for i in range(n)) + f" = {c[n]}."


# ==================== Chương 4 ====================
@hoi("sap_xep_tron")
def _(r):
    a = khac(r, 6)
    return f"Dãy {ds(a)} có bao nhiêu cặp nghịch thế (i < j mà a[i] > a[j])?", c4.dem_nghich_the(a), [], "Số phần tử nhỏ hơn đứng sau từng phần tử: " + ", ".join(str(sum(y < x for y in a[i + 1:])) for i, x in enumerate(a)) + "."


@hoi("min_max")
def _(r):
    n = r.choice([4, 8, 16, 32])
    return f"Tìm đồng thời min và max của {n} phần tử bằng chia để trị cần bao nhiêu phép so sánh?", c4.min_max_chia_de_tri(list(range(n)))[2], [2 * n - 2, n - 1, 3 * n // 2], f"3n/2 − 2 = {3 * n // 2} − 2, ít hơn 2n − 2 = {2 * n - 2} của cách trực tiếp."


@hoi("luy_thua_mod")
def _(r):
    a, n, M = r.randint(2, 7), r.randint(5, 20), r.choice([7, 11, 13])
    while a % M == 0:
        a = r.randint(2, 6)
    _, _, vet = c4.luy_thua_mod(a, n, M)
    return f"{a}^{n} mod {M} bằng bao nhiêu?", pow(a, n, M), list(range(M)), "Kết quả theo số mũ: " + ", ".join(f"{a}^{m} ≡ {v}" for m, v in sorted(vet)) + "."


@hoi("fib_ma_tran")
def _(r):
    n = r.randint(3, 9)
    f = [c4.fib_ma_tran(i) for i in range(n + 3)]
    return f"Phần tử hàng 1, cột 1 của ma trận [[1, 1], [1, 0]]^{n} là số nào?", f[n + 1], [f[n], f[n - 1], f[n + 2]], f"Ma trận luỹ thừa n là [[F(n+1), F(n)], [F(n), F(n−1)]] = [[{f[n + 1]}, {f[n]}], [{f[n]}, {f[n - 1]}]]."


@hoi("doi_tien")
def _(r):
    while True:
        mg = [1] + sorted(r.sample(range(3, 10), 2))
        S = r.randint(6, 20)
        t, q = sum(c4.doi_tien_tham_lam(mg, S)[0].values()), c4.doi_tien_qhd(mg, S)
        if t > sum(q.values()) or r.random() < 0.2:
            break
    return f"Với mệnh giá {ds(mg)}, trả số tiền {S} cần ít nhất bao nhiêu tờ?", sum(q.values()), [t], "Cách tốt nhất: " + " + ".join(f"{c} × {m}" for m, c in q.items()) + f". Tham lam dùng {t} tờ."


@hoi("hoat_dong")
def _(r):
    hd = [(s, s + r.randint(1, 5)) for s in (r.randint(0, 10) for _ in range(6))]
    k = c4.chon_hoat_dong(hd)
    return "Các hoạt động (bắt đầu, kết thúc): " + ", ".join(map(str, hd)) + ". Chọn được nhiều nhất bao nhiêu hoạt động không chồng nhau (được bắt đầu đúng lúc hoạt động trước kết thúc)?", len(k), [], "Chọn theo kết thúc sớm nhất: " + ", ".join(map(str, k)) + "."


def _huffman(ham):
    def _(r):
        f = khac(r, 4, 1, 9)
        s = "".join(c * k for c, k in zip("abcd", f))
        ma, bit, _ = ham(s)
        return "Văn bản có tần suất " + ", ".join(f"{c}: {k}" for c, k in zip("abcd", f)) + ". Mã hoá Huffman dùng tổng cộng bao nhiêu bit?", bit, [2 * len(s), 8 * len(s)], "Độ dài mã: " + ", ".join(f"{c} dài {len(m)}" for c, m in sorted(ma.items())) + ". Tổng là Σ tần suất × độ dài."
    return _


hoi("huffman")(_huffman(c4.huffman))
hoi("huffman_dong")(_huffman(c7.huffman_dong))


@hoi("lis")
def _(r):
    a = khac(r, 7)
    d, x, _ = c4.lis_n2(a)
    return f"Dãy con tăng dài nhất của {ds(a)} dài bao nhiêu?", d, [], f"Ví dụ: {ds(x)}."


@hoi("cai_tui_qhd")
def _(r):
    W, dv = _do_vat(r)
    _, _, f = c4.cai_tui_bang(W, dv)
    i, j = r.randint(2, 4), r.randint(4, W)
    w, v = dv[i - 1]
    return f"Đồ vật thứ {i} có trọng lượng {w}, giá trị {v}. Hàng {i - 1} của bảng, với j = 0…{W}, là {ds(f[i - 1])}. Vậy f[{i}][{j}] bằng bao nhiêu?", f[i][j], [f[i - 1][j], f[i - 1][j] + v], \
        (f"max(f[{i - 1}][{j}], f[{i - 1}][{j - w}] + {v}) = max({f[i - 1][j]}, {f[i - 1][j - w] + v})." if w <= j else f"Trọng lượng {w} > {j} nên không lấy được, giữ nguyên {f[i - 1][j]}.")


@hoi("chia_hai")
def _(r):
    a = day(r, 5, 1, 12)
    d, p, q = c4.chia_hai_phan(a)
    return f"Chia {ds(a)} thành hai phần. Chênh lệch tổng nhỏ nhất giữa hai phần là bao nhiêu?", d, [], f"Ví dụ: {ds(p)} và {ds(q)}, có tổng {sum(p)} và {sum(q)}."


@hoi("lcs")
def _(r):
    x, y = ("".join(r.choice("ABCD") for _ in range(6)) for _ in range(2))
    d, s, _ = c4.lcs(x, y)
    return f"Xâu con chung dài nhất (không cần liên tiếp) của {x} và {y} dài bao nhiêu?", d, [an.xau_con_chung_dai_nhat(x, y)[0]], f"Ví dụ: “{s}”." if s else "Hai xâu không có ký tự chung."


@hoi("luoi")
def _(r):
    C = [day(r, 3, 1, 9) for _ in range(3)]
    v, d, _ = c4.duong_di_luoi(C)
    return "Lưới chi phí có các hàng " + ", ".join(map(ds, C)) + ". Đi từ góc trên trái tới góc dưới phải, chỉ sang phải hoặc xuống. Tổng chi phí nhỏ nhất là bao nhiêu?", v, [], "Một đường tối ưu qua các ô có chi phí " + " + ".join(str(C[i][j]) for i, j in d) + "."


@hoi("nhan_ma_tran")
def _(r):
    p = [r.randint(1, 9) for _ in range(4)]
    a, b = p[0] * p[1] * p[2] + p[0] * p[2] * p[3], p[1] * p[2] * p[3] + p[0] * p[1] * p[3]
    return f"Nhân ba ma trận cỡ {p[0]}×{p[1]}, {p[1]}×{p[2]}, {p[2]}×{p[3]}. Số phép nhân vô hướng ít nhất là bao nhiêu?", c4.nhan_day_ma_tran(p)[0], [max(a, b), p[0] * p[1] * p[2] * p[3]], f"(A₁A₂)A₃ cần {a}, còn A₁(A₂A₃) cần {b}."


@hoi("edit")
def _(r):
    x = "".join(r.choice("abc") for _ in range(5))
    y = list(x)
    for _ in range(r.randint(1, 3)):
        i = r.randrange(len(y))
        y[i:i + 1] = r.choice([[], [r.choice("abc")], [y[i], r.choice("abc")]])
        y = y or ["a"]
    y = "".join(y)
    d = c4.khoang_cach_chinh_sua(x, y)[0]
    return f"Cần ít nhất bao nhiêu phép chèn, xoá hoặc thay để biến “{x}” thành “{y}”?", d, [abs(len(x) - len(y))], "Lập bảng f[i][j], lấy nhỏ nhất của ba ô: trên, trái và chéo."


@hoi("giai_ma")
def _(r):
    a = r.choice([55, 60, 65])
    p, q = r.sample([30, 35, 40, 45, 50], 1)[0], r.sample([55, 70, 80, 90], 1)[0]
    s1, s2 = a * p, (100 - a) * q
    t = lambda x: f"{x / 10000:.4f}".replace(".", ",")
    return f"Từ “tôi”: “ăn” có xác suất 0,{a}, “đi” có 0,{100 - a}. Sau “ăn”, từ tốt nhất có xác suất 0,{p}; sau “đi”, từ tốt nhất có 0,{q}. Giải mã tham lam cho câu có xác suất bao nhiêu?", \
        t(s1), [t(s2), t(a * q), t((100 - a) * p)], f"Tham lam chọn “ăn” trước vì 0,{a} lớn hơn, được 0,{a} × 0,{p}. Nhánh “đi” cho {t(s2)}" + (", tốt hơn nhưng bị bỏ lỡ." if s2 > s1 else ".")


@hoi("viterbi")
def _(r):
    cau = [r.choice(["tôi", "ăn", "cơm"]) for _ in range(3)]
    n, _, _, _ = c4.viterbi(cau)
    return ("Mô hình: π(N) = 0,7, π(V) = 0,3; chuyển N→N 0,3, N→V 0,7, V→N 0,6, V→V 0,4; N phát tôi 0,4, ăn 0,05, cơm 0,4; V phát tôi 0,1, ăn 0,5, cơm 0,02. "
            f"Dãy nhãn tốt nhất của câu “{' '.join(cau)}” là gì?", " ".join(n), [" ".join(x) for x, _ in c4.viterbi_vet_can(cau)], "Điền bảng f theo từng từ, lưu nhãn trước cho giá trị lớn nhất, rồi truy vết từ cuối.")


@hoi("hmm")
def _(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    g = math.gcd(a, a + b)
    ps = lambda x, y: f"{x // math.gcd(x, y)}/{y // math.gcd(x, y)}"
    return f"Trong kho dữ liệu, sau nhãn N có {a} lần là V và {b} lần là N. Nếu không làm trơn, xác suất chuyển N→V ước lượng bằng bao nhiêu?", ps(a, a + b), [ps(b, a + b), ps(a, b), ps(1, 2), ps(a, a + b + 1)], f"{a}/({a} + {b})" + (f" = {ps(a, a + b)}." if g > 1 else ".")


# ==================== Chương 5 ====================
@hoi("dslk")
def _(r):
    so = khac(r, 4, 1, 9)
    lenh = [f"cuoi {so[0]}", f"{r.choice(['dau', 'cuoi'])} {so[1]}", f"dau {so[2]}", f"cuoi {so[3]}", r.choice(["dao", f"xoa {so[1]}"])]
    kq = c5.thuc_hien_lenh_danh_sach(lenh)[-1][1]
    ten = {"dau": "thêm đầu", "cuoi": "thêm cuối", "xoa": "xoá", "dao": "đảo ngược"}
    b = kq.split(" → ")
    return "Danh sách rỗng, thực hiện lần lượt: " + ", ".join(" ".join([ten[x.split()[0]]] + x.split()[1:]) for x in lenh) + ". Danh sách cuối cùng là gì?", kq, [x[1:-1].replace(", ", " → ") for x in dao(r, b)], "Trước lệnh cuối: " + c5.thuc_hien_lenh_danh_sach(lenh)[-2][1] + "."


@hoi("josephus")
def _(r):
    n, k = r.randint(5, 9), r.randint(2, 4)
    loai, con = c5.josephus(n, k)
    return f"{n} người đánh số 1–{n} đứng vòng tròn, đếm từ người 1, cứ người thứ {k} thì bị loại. Ai còn lại cuối cùng?", con, list(range(1, n + 1)), "Thứ tự bị loại: " + ", ".join(map(str, loai)) + "."


@hoi("ngoac_ngan_xep")
def _(r):
    s = ""
    for _ in range(3):
        a, b = r.choice(["()", "[]", "{}"])
        s = r.choice([a + s + b, s + a + b])
    if r.random() < 0.5:
        i = r.randrange(6)
        s = s[:i] + r.choice("()[]{}") + s[i + 1:]
    d, x = co_khong(c5.kiem_tra_ngoac(s))
    return f"Biểu thức ngoặc {s} có hợp lệ không?", d, x, "Mỗi ngoặc đóng phải khớp với ngoặc mở gần nhất chưa đóng, và cuối cùng ngăn xếp phải rỗng."


@hoi("bieu_thuc")
def _(r):
    a, b, c, d = (r.randint(1, 9) for _ in range(4))
    s = r.choice([f"{a} + {b} * {c} - {d}", f"( {a} + {b} ) * {c} - {d}", f"{a} * ( {b} + {c} ) - {d}", f"{a} - {b} - {c} * {d}", f"{a} * {b} - ( {c} + {d} )"])
    h = c5.trung_to_sang_hau_to(s)
    return f"Dạng hậu tố của {s} là gì?", h, [c5.trung_to_sang_hau_to(t) for t in (f"{a} + {b} * {c} - {d}", f"( {a} + {b} ) * {c} - {d}", f"{a} * ( {b} + {c} ) - {d}", f"{a} - ( {b} - {c} * {d} )", f"{a} * {b} - {c} + {d}")], f"Tính ngược lại dãy hậu tố được {c5.tinh_hau_to(h)}, bằng giá trị biểu thức gốc."


@hoi("hoan_tac")
def _(r):
    l = [f"go {c}" for c in r.sample("abcde", 3)] + [r.choice(["undo", "undo", "redo", "go x"]) for _ in range(3)]
    v = c5.soan_thao_hoan_tac(l)
    t = [x or "(rỗng)" for _, x in v]
    return "Văn bản rỗng, thực hiện: " + ", ".join(x.replace("go ", "gõ ") for x in l) + ". Nội dung cuối cùng là gì?", t[-1], t + ["(rỗng)", t[2] + "x", t[2][::-1]], "Nội dung sau từng lệnh: " + ", ".join(t) + "."


@hoi("cau_truc_khac")
def _(r):
    a, k = khac(r, 5, 1, 20), r.randint(1, 3)
    s = c5.MinStack()
    for x in a:
        s.push(x)
    for _ in range(k):
        s.pop()
    return f"Đẩy lần lượt {ds(a)} vào MinStack rồi lấy ra {k} phần tử. Giá trị nhỏ nhất hiện tại là bao nhiêu?", s.min(), a, f"Còn lại {ds(a[:-k])}."


@hoi("hang_doi_vong")
def _(r):
    n = r.randint(4, 6)
    dau, so = r.randrange(n), r.randint(1, n - 1)
    return f"Hàng đợi vòng có sức chứa {n}, chỉ số từ 0, đang có đầu = {dau} và số phần tử = {so}. Phần tử mới được ghi vào ô nào?", (dau + so) % n, list(range(n)), f"(đầu + số) mod n = ({dau} + {so}) mod {n}."


@hoi("cua_so")
def _(r):
    a, k = khac(r, 6, 1, 20), r.randint(2, 3)
    m = c5.max_cua_so_truot(a, k)
    t = c5.phan_tu_lon_hon_ke_tiep(a)
    i = r.randrange(5)
    if r.random() < 0.5:
        return f"Với {ds(a)}, phần tử lớn hơn kế tiếp ở bên phải của {a[i]} là số nào? (−1 nếu không có)", t[i], a + [-1], f"Kết quả cho cả dãy: {ds(t)}."
    return f"Giá trị lớn nhất của từng cửa sổ độ dài {k} trên {ds(a)} là dãy nào?", ds(m), [ds([min(a[i:i + k]) for i in range(7 - k)]), ds(a[:7 - k]), ds(a[k - 1:])] + dao(r, m), f"Có {7 - k} cửa sổ, mỗi cửa sổ lấy số lớn nhất."


@hoi("mo_phong")
def _(r):
    d, x = sorted(r.sample(range(0, 12), 3)), [r.randint(2, 6) for _ in range(3)]
    het, cho = 0, []
    for t, p in zip(d, x):
        cho.append(max(0, het - t))
        het = max(het, t) + p
    return f"Một máy phục vụ ba yêu cầu đến lúc {ds(d)} với thời gian xử lý {ds(x)}. Yêu cầu thứ ba phải chờ bao lâu?", cho[2], [], f"Thời gian chờ của ba yêu cầu: {ds(cho)}."


@hoi("phat_lai")
def _(r):
    n, m = r.randint(3, 5), r.randint(6, 11)
    b = c5.BoNhoPhatLai(n, seed=0)
    for i in range(1, m + 1):
        b.them(i)
    return f"Bộ nhớ phát lại sức chứa {n}, thêm lần lượt 1, 2, …, {m}. Nội dung mảng theo thứ tự ô nhớ là gì?", ds(b.a), [ds(b.theo_thoi_gian()), ds(range(1, n + 1))] + dao(r, b.a), f"Giá trị x nằm ở ô (x − 1) mod {n}, giá trị mới ghi đè giá trị cũ."


# ==================== Chương 6 ====================
@hoi("bieu_dien")
def _(r):
    n = r.randint(5, 7)
    e = _lien_thong(r, n, 2, False)
    u = r.randrange(n)
    ke = c6.danh_sach_ke(n, e)
    return f"Đồ thị vô hướng có các cạnh {_canh(e)}. Bậc của đỉnh {u} là bao nhiêu?", len(ke[u]), [], f"Các đỉnh kề với {u}: " + ", ".join(map(str, ke[u])) + "."


@hoi("duyet")
def _(r):
    n = 6
    e = _lien_thong(r, n, 2, False)
    ke = c6.danh_sach_ke(n, e)
    b, d = c6.bfs(ke, 0)[0], c6.dfs(ke, 0)
    ten, dung, kia = r.choice([("BFS", b, d), ("DFS", d, b)])
    return f"Đồ thị vô hướng có các cạnh {_canh(e)}. Xuất phát từ đỉnh 0, ưu tiên đỉnh kề có số nhỏ hơn, {ten} thăm theo thứ tự nào?", ds(dung), [ds(kia)] + dao(r, dung)[1:], "BFS đi theo từng mức khoảng cách, DFS đi sâu hết một nhánh rồi mới lùi."


@hoi("tinh_chat")
def _(r):
    n = 7
    e = sorted({tuple(sorted(r.sample(range(n), 2))) for _ in range(r.randint(3, 6))})
    tp = c6.thanh_phan_lien_thong(c6.danh_sach_ke(n, e))
    return f"Đồ thị vô hướng 7 đỉnh (0–6) có các cạnh {_canh(e)}. Có bao nhiêu thành phần liên thông?", len(tp), [], "Các thành phần: " + ", ".join("{" + ", ".join(map(str, t)) + "}" for t in tp) + "."


@hoi("dijkstra")
def _(r):
    e = _lien_thong(r, 5, 3)
    d, cha, _ = c6.dijkstra(c6.danh_sach_ke(5, e), 0)
    t = r.randint(2, 4)
    return f"Đồ thị vô hướng có các cạnh (đỉnh-đỉnh:trọng số) {_canh(e)}. Khoảng cách ngắn nhất từ 0 tới {t} là bao nhiêu?", d[t], [w for u, v, w in e if {u, v} == {0, t}], "Một đường ngắn nhất: " + " → ".join(map(str, c6.truy_vet(cha, 0, t))) + "."


@hoi("bellman")
def _(r):
    h = [0] + [r.randint(0, 6) for _ in range(3)]
    e = [(u, v, r.randint(0, 6) + h[u] - h[v]) for u, v in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3))]
    d, cha, _ = c6.bellman_ford(4, e, 0)
    return "Đồ thị có hướng gồm các cung " + ", ".join(f"{u}→{v}: {w}" for u, v, w in e) + ". Khoảng cách ngắn nhất từ 0 tới 3 là bao nhiêu?", d[3], [], "Một đường ngắn nhất: " + " → ".join(map(str, c6.truy_vet(cha, 0, 3))) + "."


@hoi("cay_khung")
def _(r):
    e = _lien_thong(r, 5, 3)
    t, c, _ = c6.kruskal(5, e)
    return f"Đồ thị vô hướng có các cạnh (đỉnh-đỉnh:trọng số) {_canh(e)}. Tổng trọng số của cây bao trùm nhỏ nhất là bao nhiêu?", t, [sum(w for *_, w in e)], f"Kruskal chọn các cạnh {_canh(c)}."


@hoi("topo")
def _(r):
    n = 5
    ten = r.sample(range(n), n)
    e = sorted({(ten[i], ten[j]) for i, j in (sorted(r.sample(range(n), 2)) for _ in range(6))})
    t = c6.sap_xep_topo_kahn(n, e)
    sai = []
    for _ in range(60):
        p = r.sample(range(n), n)
        if any(p.index(u) > p.index(v) for u, v in e):
            sai.append(ds(p))
    return "Đồ thị có hướng gồm các cung " + ", ".join(f"{u}→{v}" for u, v in e) + ". Dãy nào là một thứ tự tô-pô?", ds(t), sai, "Trong thứ tự tô-pô, mọi cung đều đi từ đỉnh đứng trước tới đỉnh đứng sau. Mỗi dãy còn lại có ít nhất một cung đi ngược."


@hoi("luong")
def _(r):
    e = [(u, v, r.randint(1, 9)) for u, v in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3))]
    ra, vao = e[0][2] + e[1][2], e[3][2] + e[4][2]
    return "Mạng có các cung " + ", ".join(f"{u}→{v}: {w}" for u, v, w in e) + ". Luồng cực đại từ 0 tới 3 là bao nhiêu?", c6.luong_cuc_dai(4, e, 0, 3)[0], [ra, vao, ra + vao], f"Luồng không vượt quá lát cắt nào: ra khỏi 0 là {ra}, vào 3 là {vao}, tách {{0, 1}} là {e[1][2] + e[2][2] + e[3][2]}, tách {{0, 2}} là {e[0][2] + e[4][2]}."


@hoi("euler")
def _(r):
    n = 5
    e = _lien_thong(r, n, 4, False)
    if r.random() < 0.5:
        p = r.sample(range(n), n)
        e = sorted(tuple(sorted(x)) for x in zip(p, p[1:] + p[:1]))
    bac = [sum(u in x for x in e) for u in range(n)]
    d, s = co_khong(all(b % 2 == 0 for b in bac))
    return f"Đồ thị liên thông có các cạnh {_canh(e)}. Đồ thị này có chu trình Euler không?", d, s, f"Bậc của các đỉnh 0–4: {ds(bac)}. Cần mọi bậc đều chẵn."


@hoi("a_sao")
def _(r):
    u, g = (r.randint(0, 9), r.randint(0, 9)), (r.randint(0, 9), r.randint(0, 9))
    k = r.randint(1, 9)
    dx, dy = abs(u[0] - g[0]), abs(u[1] - g[1])
    return f"Trên lưới đi bốn hướng, ô {u} có g = {k}, đích ở {g}. Dùng khoảng cách Manhattan thì f = g + h bằng bao nhiêu?", k + dx + dy, [dx + dy, k + max(dx, dy), k], f"h = {dx} + {dy} = {dx + dy}, f = {k} + {dx + dy}."


@hoi("a_sao_ngau_nhien")
def _(r):
    n = r.randint(5, 40)
    return f"Trên lưới trống {n} × {n}, đi bốn hướng từ góc trên trái tới góc dưới phải, đường ngắn nhất gồm bao nhiêu bước?", 2 * (n - 1), [2 * n, n, n * n], f"Phải đi {n - 1} bước ngang và {n - 1} bước dọc."


# ==================== Chương 7 ====================
@hoi("bst")
def _(r):
    a = khac(r, 7, 1, 60)
    g = c7.xay_bst(a)
    if r.random() < 0.5:
        return f"Chèn lần lượt {ds(a)} vào cây nhị phân tìm kiếm rỗng. Chiều cao cây (tính theo số nút) là bao nhiêu?", c7.chieu_cao(g), [], f"Duyệt trước của cây: {ds(c7.duyet_truoc(g))}."
    x = r.choice(a[2:])
    dd = c7.tim(g, x)[1]
    return f"Chèn lần lượt {ds(a)} vào cây nhị phân tìm kiếm rỗng. Tìm {x} phải so sánh với bao nhiêu nút?", len(dd), [], "Đường đi: " + " → ".join(map(str, dd)) + "."


@hoi("khoi_phuc_cay")
def _(r):
    g = c7.xay_bst(khac(r, 6, 1, 40))
    t, i, s = c7.duyet_truoc(g), c7.duyet_giua(g), c7.duyet_sau(g)
    return f"Cây nhị phân có duyệt trước {ds(t)} và duyệt giữa {ds(i)}. Duyệt sau là dãy nào?", ds(s), [ds(t[::-1]), ds(i[::-1])] + dao(r, s), f"Gốc là {t[0]}; các số bên trái nó trong duyệt giữa thuộc cây con trái."


@hoi("avl")
def _(r):
    a = khac(r, 6, 1, 60)
    g = None
    for x in a:
        g = c7.chen_avl(g, x)
    return f"Chèn lần lượt {ds(a)} vào cây AVL rỗng. Giá trị ở gốc là bao nhiêu?", g.gt, a, f"Duyệt trước của cây cuối cùng: {ds(c7.duyet_truoc(g))}."


@hoi("chieu_cao")
def _(r):
    n = r.choice([7, 15, 31, 63, 127])
    if r.random() < 0.5:
        return f"Chèn 1, 2, …, {n} theo thứ tự tăng vào cây tìm kiếm thường. Chiều cao cây là bao nhiêu?", n, [n.bit_length(), n // 2, n - 1], "Mỗi giá trị mới đều đi hết sang phải nên cây thành một đường thẳng."
    return f"Chèn 1, 2, …, {n} theo thứ tự tăng vào cây AVL. Chiều cao cây là bao nhiêu?", c7.chieu_cao_avl_tang_dan(n), [n, n // 2], f"Với n = 2^h − 1 và chèn tăng dần, cây AVL thành cây đầy, cao log₂({n} + 1)."


@hoi("dong")
def _(r):
    a = khac(r, 6, 1, 40)
    h = c7.Dong()
    for x in a[:-1]:
        h.them(x)
    truoc = list(h.a)
    h.them(a[-1])
    return f"Đống cực đại đang là {ds(truoc)}. Thêm {a[-1]} thì mảng trở thành gì?", ds(h.a), [ds(truoc + [a[-1]]), ds(sorted(h.a, reverse=True))] + dao(r, h.a), "Đặt vào cuối mảng rồi đổi chỗ với cha chừng nào còn lớn hơn cha."


@hoi("fenwick")
def _(r):
    i = r.randint(1, 40)
    v, x = [], i
    while x:
        v.append(x)
        x -= x & -x
    return f"Tính tổng tiền tố tới vị trí {i} trên cây Fenwick phải đọc những ô nào?", ds(v), [ds(range(i, max(0, i - 3), -1)), ds(v[:-1] or [1]), ds([i, i // 2]), ds(v + [1]) if v[-1] != 1 else ds([1, i]), ds([i + 1, i])], "Mỗi bước bỏ bit 1 thấp nhất: i ← i − (i & −i), tới khi i = 0."


@hoi("cay_quyet_dinh")
def _(r):
    a, b = r.choice([(5, 5), (4, 1), (3, 1), (6, 4), (8, 0), (2, 3), (1, 9), (7, 3)])
    s = lambda x: f"{x:.3f}".rstrip("0").rstrip(".").replace(".", ",")
    g = c7.gini(["có"] * a + ["không"] * b)
    p = a / (a + b)
    return f"Một nhóm có {a} mẫu “có” và {b} mẫu “không”. Chỉ số Gini bằng bao nhiêu?", s(g), [s(p), s(1 - p), s(p * p + (1 - p) ** 2), s(p * (1 - p)), s(0.5), s(1)], f"1 − ({a}/{a + b})² − ({b}/{a + b})²."


@hoi("qua_khop")
def _(r):
    kt = sorted(khac(r, 4, 60, 95))
    vt = r.randrange(1, 3)
    test = kt[:vt] + [kt[3]] + kt[vt:3][::-1]
    train = sorted(khac(r, 3, 85, 99)) + [100]
    return "Cây sâu 1, 3, 5, 9 có độ chính xác huấn luyện " + ", ".join(f"{x}%" for x in train) + " và kiểm tra " + ", ".join(f"{x}%" for x in test) + ". Nên chọn độ sâu nào?", [1, 3, 5, 9][vt], [1, 3, 5, 9], "Chọn theo tập kiểm tra. Độ chính xác huấn luyện 100% là dấu hiệu cây đã học thuộc dữ liệu."


@hoi("minimax_cay")
def _(r):
    la = khac(r, 6, 1, 20)
    v = c7.minimax_cay(la, 2)[0] if len(la) == 4 else max(min(la[0:2]), min(la[2:4]), min(la[4:6]))
    n = [ds(la[i:i + 2]) for i in (0, 2, 4)]
    return f"Gốc là người chơi max có ba nút con min, với các lá {', '.join(n)}. Giá trị minimax của gốc là bao nhiêu?", v, la, "Giá trị ba nút min: " + ", ".join(str(min(la[i:i + 2])) for i in (0, 2, 4)) + ". Gốc lấy lớn nhất."


@hoi("caro")
def _(r):
    while True:
        o = list("XXXOOO   ")
        r.shuffle(o)
        g = c7.CoCaro(3)
        if g.ket_thuc(o) is None:
            v = g.alpha_beta(o, True)
            break
    ten = {1: "X thắng", 0: "Hoà", -1: "O thắng"}
    b = "".join(c if c != " " else "·" for c in o)
    return f"Thế cờ ba hàng {b[:3]} / {b[3:6]} / {b[6:]} (dấu · là ô trống), tới lượt X. Hai bên chơi tối ưu thì kết quả là gì?", ten[v], list(ten.values()), "Thử từng ô trống cho X, rồi mọi cách đáp lại của O."


@hoi("caro_4")
def _(r):
    b, d = r.randint(2, 5), r.randint(2, 4)
    return f"Cây trò chơi có {b} nước đi ở mỗi thế cờ và tìm tới độ sâu {d}. Không cắt tỉa thì phải lượng giá bao nhiêu lá?", b ** d, [b * d, d ** b, b ** (d - 1), b ** (d + 1)], f"{b}^{d} = {b ** d}. Vì số lá tăng theo hàm mũ nên phải giới hạn độ sâu."


# ==================== Bổ sung ====================
@hoi("lap_lich_trong_so")
def _(r):
    v = [(t, s, s + r.randint(1, 5), r.randint(2, 15)) for t, s in zip("ABCD", day(r, 4, 0, 8))]
    p, chon, _ = an.lap_lich_co_trong_so(v)
    return "Các việc (bắt đầu–kết thúc, lợi nhuận): " + ", ".join(f"{t} ({a}–{b}, {c})" for t, a, b, c in v) + ". Lợi nhuận lớn nhất khi không việc nào chồng nhau là bao nhiêu?", p, [sum(x[3] for x in v), max(x[3] for x in v)], "Chọn " + ", ".join(chon) + "."


@hoi("xau_con_chung")
def _(r):
    x, y = ("".join(r.choice("ABC") for _ in range(7)) for _ in range(2))
    d, s = an.xau_con_chung_dai_nhat(x, y)
    return f"Xâu con chung dài nhất gồm các ký tự liên tiếp của {x} và {y} dài bao nhiêu?", d, [c4.lcs(x, y)[0]], f"Ví dụ: “{s}”. Nếu không cần liên tiếp thì là {c4.lcs(x, y)[0]}."


@hoi("cache")
def _(r):
    yc, c = [r.choice("ABCD") for _ in range(8)], r.choice(["FIFO", "LRU"])
    t, vet = an.mo_phong_cache(yc, 3, c)[:2]
    return f"Bộ nhớ đệm 3 ô, ban đầu rỗng, dùng chiến lược {c}. Dãy yêu cầu {' '.join(yc)} gây ra bao nhiêu lần trượt?", t, [], "Trượt ở các yêu cầu thứ " + ", ".join(str(i + 1) for i, v in enumerate(vet) if v[2]) + "."


@hoi("may_ban_ve")
def _(r):
    g = r.randint(3, 45)
    t = r.choice([x for x in (20, 50, 100) if x > g])
    x = an.may_ban_ve(g, t)
    return f"Vé giá {g}, khách đưa {t}. Máy có các đồng 1, 2, 5, 10, 20 và luôn trả đồng lớn nhất có thể. Máy trả lại bao nhiêu đồng xu?", len(x), [], f"Tiền thừa {t - g} = " + " + ".join(map(str, x)) + "."


@hoi("tre_han")
def _(r):
    t, d = day(r, 3, 1, 6), khac(r, 3, 2, 12)
    L = an.giam_tre_han(t, d)[0]
    tt = sorted(range(3), key=lambda i: d[i])
    return "Ba việc có thời gian và hạn: " + ", ".join(f"({a}, {b})" for a, b in zip(t, d)) + ". Xếp theo hạn sớm nhất trước thì độ trễ lớn nhất là bao nhiêu?", L, [], "Thời điểm xong và hạn theo thứ tự làm: " + ", ".join(f"{sum(t[j] for j in tt[:k + 1])}/{d[i]}" for k, i in enumerate(tt)) + "."


@hoi("tim_xau")
def _(r):
    p = "".join(r.choice("AB") for _ in range(6))
    l = an.bang_lps(p)
    return f"Bảng tiền tố (lps) của mẫu {p} trong thuật toán KMP là gì?", ds(l), [ds([max(0, x - 1) for x in l]), ds([0] + l[:-1]), ds([0] * 6), ds(l[:-1] + [l[-1] + 1])] + dao(r, l), "lps[i] là độ dài tiền tố thực sự dài nhất của p[1..i] đồng thời là hậu tố của nó."


@hoi("dao_chu")
def _(r):
    a = "".join(r.choice("abcde") for _ in range(6))
    b = "".join(r.sample(a, 6))
    if r.random() < 0.5:
        i = r.randrange(6)
        b = b[:i] + r.choice("abcde") + b[i + 1:]
    d, s = co_khong(an.la_dao_chu(a, b))
    return f"“{a}” và “{b}” có phải là đảo chữ của nhau không?", d, s, f"Sắp các ký tự: {''.join(sorted(a))} và {''.join(sorted(b))}."


@hoi("bam")
def _(r):
    m, k = r.choice([5, 7]), khac(r, 5, 10, 60)
    o, _ = an.bang_bam(k[:4], m, xu_ly="do_tuyen_tinh")
    o2, _ = an.bang_bam(k, m, xu_ly="do_tuyen_tinh")
    return f"Bảng băm {m} ô, h(k) = k mod {m}, dò tuyến tính. Sau khi thêm {ds(k[:4])}, khoá {k[4]} rơi vào ô nào?", o2.index(k[4]), list(range(m)), f"h({k[4]}) = {k[4] % m}; các ô đã có khoá: " + ", ".join(str(i) for i, x in enumerate(o) if x is not None) + "."


@hoi("sap_xep_an")
def _(r):
    a = day(r, 8, 0, 4)
    c = [a.count(i) for i in range(5)]
    return f"Sắp xếp đếm dãy {ds(a)} với các giá trị từ 0 tới 4. Mảng đếm, trước khi cộng dồn, là gì?", ds(c), [ds([sum(c[:i + 1]) for i in range(5)]), ds(sorted(c))] + dao(r, c), "Ô thứ v chứa số lần giá trị v xuất hiện."


@hoi("phuong_trinh")
def _(r):
    a = r.randint(0, 4)
    b, k = a + r.choice([2, 4]), 0
    c = r.randint(a * a + 1, b * b - 1)
    g = (a + b) // 2
    while g * g == c:
        c = r.randint(a * a + 1, b * b - 1)
    dung = f"[{a}, {g}]" if g * g > c else f"[{g}, {b}]"
    return f"Tìm nghiệm của f(x) = x² − {c} trên [{a}, {b}] bằng phương pháp chia đôi. Sau bước đầu tiên, khoảng còn lại là gì?", dung, [f"[{a}, {g}]", f"[{g}, {b}]", f"[{a}, {b}]"], f"f({g}) = {g * g - c}, f({a}) = {a * a - c}. Giữ nửa có hai đầu trái dấu."


@hoi("he_tuyen_tinh")
def _(r):
    x, y = r.randint(1, 5), r.randint(1, 5)
    a, d = r.randint(2, 4), r.randint(2, 4)
    return f"Hệ {a}x + y = {a * x}, x + {d}y = {d * y}. Bắt đầu từ (0, 0), một vòng lặp Jacobi cho nghiệm xấp xỉ nào?", f"({x}, {y})", [f"({y}, {x})", f"({a * x}, {d * y})", "(0, 0)", f"({x + 1}, {y})", f"({x}, {y + 1})"], f"x = ({a * x} − 0)/{a}, y = ({d * y} − 0)/{d}. Jacobi dùng giá trị cũ cho cả hai ẩn."


@hoi("truy_hoi")
def _(r):
    c, f, n = day(r, 2, 1, 3), day(r, 2, 0, 3), r.randint(4, 6)
    v = list(f)
    while len(v) <= n:
        v.append(c[0] * v[-1] + c[1] * v[-2])
    return f"Cho f(0) = {f[0]}, f(1) = {f[1]}, f(n) = {c[0]}·f(n−1) + {c[1]}·f(n−2). Tính f({n}).", an.truy_hoi_tuyen_tinh(c, f, n), [v[n - 1], v[n - 2]], f"Dãy: {ds(v)}."


@hoi("fft")
def _(r):
    p, q = day(r, 2, 1, 6), day(r, 2, 1, 6)
    t = an.nhan_da_thuc_fft(p, q)
    return f"Nhân hai đa thức có hệ số (bậc thấp trước) {ds(p)} và {ds(q)}. Hệ số của tích là gì?", ds(t), [ds([p[0] * q[0], p[1] * q[1]]), ds([p[0] * q[0], p[0] * q[1], p[1] * q[1]]), ds([p[0] * q[0], p[1] * q[0], p[1] * q[1]]), ds([t[0], t[1] + 1, t[2]])] + dao(r, t), f"Hệ số giữa là {p[0]}·{q[1]} + {p[1]}·{q[0]}."


@hoi("dtw")
def _(r):
    a, b = day(r, 3, 1, 6), day(r, 3, 1, 6)
    d, _, g = an.dtw(a, b)
    return f"Khoảng cách DTW giữa {ds(a)} và {ds(b)} (chi phí ghép là |a − b|) bằng bao nhiêu?", d, [sum(abs(x - y) for x, y in zip(a, b))], "Một cách ghép tối ưu: " + ", ".join(f"{a[i]}–{b[j]}" for i, j in g) + "."


@hoi("bresenham")
def _(r):
    x0, y0, x1, y1 = day(r, 4, 0, 12)
    return f"Thuật toán Bresenham vẽ đoạn thẳng từ ({x0}, {y0}) tới ({x1}, {y1}) bằng bao nhiêu điểm ảnh, kể cả hai đầu?", len(an.bresenham(x0, y0, x1, y1)), [abs(x1 - x0) + abs(y1 - y0), max(abs(x1 - x0), abs(y1 - y0))], f"max(|Δx|, |Δy|) + 1 = max({abs(x1 - x0)}, {abs(y1 - y0)}) + 1."


@hoi("xoan_oc")
def _(r):
    M = [khac(r, 3, 1, 9) for _ in range(3)]
    k = an.xoan_oc(M)
    return "Ma trận có các hàng " + ", ".join(map(ds, M)) + ". In theo vòng xoắn ốc được dãy nào?", ds(k), [ds(sum(M, [])), ds(an.xoan_oc([list(c) for c in zip(*M)]))] + dao(r, k), "Hàng trên, cột phải, hàng dưới (phải sang trái), cột trái (dưới lên), rồi vào trong."


@hoi("phu_dinh")
def _(r):
    e = _lien_thong(r, 6, 2, False)
    C = sorted(an.phu_dinh_toi_uu(6, e))
    return f"Đồ thị có các cạnh {_canh(e)}. Cần chọn ít nhất bao nhiêu đỉnh để mỗi cạnh có ít nhất một đầu được chọn?", len(C), [], f"Ví dụ: chọn các đỉnh {ds(C)}."


@hoi("da_luong")
def _(r):
    n, p = r.randint(5, 20), r.randint(2, 4)
    return f"Chia {n} hàng của ma trận cho {p} luồng sao cho đều nhất. Luồng nhiều việc nhất phải tính bao nhiêu hàng?", -(-n // p), [n // p, n % p, n], f"⌈{n}/{p}⌉ = {-(-n // p)}."


# ==================== Câu hỏi chung ====================
_DOI = [(" < ", " > "), (" > ", " < "), (" ≤ ", " ≥ "), (" ≥ ", " ≤ "), (" + ", " − "), (" − ", " + "), ("min", "max"), ("max", "min"),
        ("ĐÚNG", "SAI"), ("SAI", "ĐÚNG"), (" and ", " or "), (" = ", " ≠ "), (" ≠ ", " = "), ("← 0", "← 1"), ("← 1", "← 0"),
        ("trái", "phải"), ("phải", "trái"), ("tăng dần", "giảm dần"), ("giảm dần", "tăng dần"), ("TRUE", "FALSE"), ("FALSE", "TRUE"), ("left", "right"), ("right", "left"),
        ("smallest", "largest"), ("largest", "smallest"), ("ascending", "descending"), ("div 2", "div 3"), ("nhỏ nhất", "lớn nhất"), ("lớn nhất", "nhỏ nhất")]


def _dien_ma_gia(r, khoa, lang):
    """Che một dòng lệnh của mã giả; phương án sai là chính dòng đó bị sửa một chỗ, hoặc các dòng khác."""
    dong = dich(MA_GIA[khoa], lang).split("\n")
    sach = [re.sub(r"\s*//.*", "", d) for d in dong]
    chon = [i for i, d in enumerate(sach) if d.startswith("    ") and re.search(r"←|\b(if|while|for|return)\b", d)]
    i = r.choice(chon or [i for i, d in enumerate(sach) if d.strip()])
    dung = sach[i].strip()
    sai = [dung.replace(a, b, 1) for a, b in _DOI if a in dung]
    r.shuffle(sai)
    con = [d.strip() for j, d in enumerate(sach) if j in chon and d.strip() != dung]
    khac_bai = [d.strip() for k in r.sample(list(MA_GIA), 4) for d in dich(MA_GIA[k], lang).split("\n") if "←" in d and "//" not in d]
    r.shuffle(con)
    thut = len(sach[i]) - len(sach[i].lstrip())
    che = "\n".join(dong[:i] + [" " * thut + "▢▢▢▢▢▢"] + dong[i + 1:])
    return "Dòng nào còn thiếu trong đoạn mã giả sau?", dung, sai[:3] + con + khac_bai, "Bạn có thể đối chiếu với phần Mã giả ở đầu bài.", che


# ---------- Python nâng cao ----------
@hoi("py_comprehension")
def _(r):
    n, k = r.randint(5, 9), r.choice([2, 3])
    dung = [x * x for x in range(1, n) if x % k == 0]
    return (f"[x**2 for x in range(1, {n}) if x % {k} == 0] cho danh sách nào?", ds(dung),
            [ds(b) for b in ([x * x for x in range(1, n)], [x for x in range(1, n) if x % k == 0], [x * x for x in range(1, n + k) if x % k == 0])], "range dừng trước số cuối; điều kiện if lọc x trước khi tính biểu thức.")


@hoi("py_args")
def _(r):
    n, m = r.randint(2, 5), r.randint(1, 3)
    if r.random() < 0.5:
        a = khac(r, n, 1, 20)
        return f"def f(x, *args) được gọi bằng f({', '.join(map(str, a))}). Bên trong hàm, args là gì?", f"({', '.join(map(str, a[1:]))}{',' if n == 2 else ''})", [str(tuple(a)), str(a[1:]), str(a[1])], "x nhận đối số đầu tiên, *args gom phần còn lại thành một tuple."
    return (f"def f(a, **kw) được gọi bằng f(1, {', '.join(f'{t}={i}' for i, t in enumerate('xyz'[:m], 2))}). Bên trong hàm, kw có mấy khoá?", m, [m + 1, 0, m + 2],
            "a nhận 1; mọi đối số theo tên còn lại vào từ điển kw.")


@hoi("py_decorator")
def _(r):
    a, b, c = r.sample(["A", "B", "C", "D", "E"], 3)
    return (f"Ba decorator đặt từ trên xuống là @{a}, @{b}, @{c} rồi tới def f. Khi gọi f(), các lớp bọc chạy theo thứ tự nào?", f"{a}, {b}, {c}",
            [f"{c}, {b}, {a}", f"{b}, {a}, {c}", f"{a}, {c}, {b}"], "Lớp gần def được bọc trước nên nằm trong cùng; lớp trên cùng nằm ngoài nên chạy trước.")


@hoi("py_generator")
def _(r):
    tu = r.sample(["loremipsum", "dolorsit", "ametfoobar", "computer", "algorithm", "generator", "education"], 2)
    kq = pn.chay_rut_ngan(tu)
    n = len(kq[1])
    return (f"Generator rút ngắn trong bài nhận hai từ {tu[0]} và {tu[1]}. Giá trị thứ hai nó trả ra là gì?", kq[1], [tu[1], tu[1][:n + 1], tu[1][:max(1, n - 1)]],
            f"{tu[0]} có {n} nguyên âm, nên send({n}) làm từ sau chỉ còn {n} chữ cái đầu.")


@hoi("py_ngoai_le")
def _(r):
    a, b = r.randint(2, 9), r.choice(["0", "0", "ba", "2", "4"])
    nk = []
    pn.chia(str(a), b, nk)
    return (f"Hàm chia trong bài được gọi với hai chuỗi '{a}' và '{b}'. Những khối nào được chạy?", " → ".join(nk),
            ["try → else → finally", "try → except ZeroDivisionError → finally", "try → except ValueError → finally", "try → else"], "Chia cho 0 gây ZeroDivisionError, chữ không phải số gây ValueError; không lỗi thì chạy else. finally luôn chạy.")


@hoi("py_with")
def _(r):
    a, b, c = r.sample(["db", "log", "tep", "khoa", "mang"], 3)
    return (f"with mo('{a}'), mo('{b}'), mo('{c}'): thân lệnh ném ra một lỗi. Các tài nguyên được đóng theo thứ tự nào?", f"{c}, {b}, {a}",
            [f"{a}, {b}, {c}", "Không cái nào được đóng", f"{c}"], "with đóng ngược thứ tự mở, và đóng cả khi có lỗi.")


@hoi("py_json")
def _(r):
    x, sai = r.choice([(True, ["True", '"true"', "1"]), (None, ["None", '""', "0"]), ((1, 2), ["(1, 2)", '"1, 2"', "{1, 2}"]), ({1: "a"}, ["{1: 'a'}", '{1: "a"}', '["1", "a"]']),
                       ({"b": False}, ['{"b": False}', "{b: false}", '{"b": "false"}']), ([None, 3], ["[None, 3]", "[3]", '["null", 3]']), ("a", ["a", "'a'", '["a"]'])])
    return f"json.dumps({x!r}) cho chuỗi nào?", pn.ma_hoa_json(x), sai, "JSON viết true, false, null; chuỗi và khoá luôn ở trong nháy kép; tuple thành danh sách."


@hoi("py_mui_gio")
def _(r):
    g, lech = r.randint(0, 23), r.choice([7, 9, 2, -5, -8])
    u = (g - lech) % 24
    return (f"Đồng hồ ở nơi có múi giờ UTC{lech:+d} chỉ {g} giờ. Lúc đó giờ UTC là mấy giờ?", f"{u}:00", [f"{(g + lech) % 24}:00", f"{(u + 1) % 24}:00", f"{(u + 12) % 24}:00"], "Giờ UTC bằng giờ địa phương trừ độ lệch, rồi lấy dư cho 24.")


@hoi("py_mro")
def _(r):
    a, b, c, d = r.sample("ABCDEFGH", 4)
    if r.random() < 0.5:
        return (f"class {a}; class {b}({a}); class {c}({a}); class {d}({b}, {c}). MRO của {d} là gì (bỏ qua object)?", f"{d}, {b}, {c}, {a}",
                [f"{d}, {b}, {a}, {c}", f"{d}, {c}, {b}, {a}", f"{a}, {b}, {c}, {d}"], "Lớp cha chung chỉ đứng sau tất cả lớp con của nó, và thứ tự các lớp cha viết trong ngoặc được giữ nguyên.")
    return (f"class {a}; class {b}({a}); class {c}({a}); class {d}({b}, {c}). Với một đối tượng {d}, super() viết trong lớp {b} trỏ tới lớp nào?", c, [a, d, b], "super() là lớp kế tiếp trong MRO của đối tượng, không hẳn là lớp cha.")


@hoi("py_lru")
def _(r):
    goi, nho = day(r, 6, 1, 3 if r.random() < 0.5 else 4), {}
    n = sum(pn.goi_co_nho(lambda x: x, x, nho, 2)[1] for x in goi)
    return f"Hàm có lru_cache(maxsize=2) được gọi lần lượt với {', '.join(map(str, goi))}. Trúng bộ nhớ đệm mấy lần?", n, [n + 1, n + 2, abs(n - 1) if n else 3], "Mỗi lúc chỉ giữ hai kết quả dùng gần nhất; thêm kết quả mới thì bỏ kết quả lâu chưa dùng nhất."


@hoi("py_asyncio")
def _(r):
    a = khac(r, 3, 1, 9)
    return (f"asyncio.gather chạy cùng lúc ba việc, mỗi việc chỉ có một lệnh await asyncio.sleep với {a[0]}, {a[1]} và {a[2]} giây. Mất khoảng mấy giây?", max(a),
            [sum(a), min(a), max(a) + min(a)], "Trong lúc một việc chờ, các việc khác vẫn chạy, nên chỉ mất bằng lần chờ dài nhất.")


@hoi("py_xuc_xac")
def _(r):
    t = r.choice([x for x in range(2, 13)])
    n = 6 - abs(t - 7)
    return f"Gieo hai xúc xắc 6 mặt có 36 kết quả. Bao nhiêu kết quả cho tổng bằng {t}?", n, [x for x in (n + 1, n - 1, n + 2) if x > 0], "Đếm các cặp (a, b) với a và b từ 1 tới 6: tổng 7 có 6 cặp, cách 7 bao nhiêu thì bớt bấy nhiêu."


# ---------- C++ hiện đại ----------
@hoi("cpp_khoi_tao")
def _(r):
    n, x = r.randint(3, 9), r.randint(1, 9)
    tron = r.random() < 0.5
    v = f"v({n}, {x})" if tron else f"v{{{n}, {x}}}"
    if r.random() < 0.3:
        return f"double d = {x}.5; dòng nào không biên dịch được?", "int a{d};", ["int a(d);", "int a = d;", "double a{d};"], "Ngoặc nhọn cấm phép đổi kiểu có thể làm mất dữ liệu."
    return (f"std::vector<int> {v}; Vector v có gì?", f"{n} phần tử, đều bằng {x}" if tron else f"2 phần tử: {n} và {x}",
            [f"2 phần tử: {n} và {x}" if tron else f"{n} phần tử, đều bằng {x}", f"{x} phần tử, đều bằng {n}", f"{n} phần tử, đều bằng 0"], "Ngoặc tròn gọi hàm tạo (số phần tử, giá trị); ngoặc nhọn là danh sách phần tử.")


@hoi("cpp_raii")
def _(r):
    a, b, c = r.sample("abcdxyz", 3)
    if r.random() < 0.5:
        return f"Trong một hàm, ba đối tượng được tạo theo thứ tự {a}, {b}, {c}. Khi hàm kết thúc, chúng bị huỷ theo thứ tự nào?", f"{c}, {b}, {a}", [f"{a}, {b}, {c}", f"{b}, {c}, {a}", "Không xác định"], "Tạo sau thì huỷ trước."
    return (f"Hàm tạo {a}, tạo {b}, ném ngoại lệ, rồi mới tới dòng tạo {c}. Hàm huỷ của những đối tượng nào được chạy?", f"{b}, {a}", [f"{c}, {b}, {a}", f"{a}", "Không đối tượng nào"], "Tháo ngăn xếp huỷ mọi đối tượng đã tạo xong; đối tượng chưa tạo thì không có gì để huỷ.")


@hoi("cpp_vtable")
def _(r):
    x = r.choice([("virtual void f(int) const;", "void f(int);", False), ("virtual void f(int);", "void f(int);", True), ("virtual void f(int);", "void f(long);", False), ("void f(int);", "void f(int);", False),
                  ("virtual void f() const;", "void f() const;", True), ("virtual void f() &;", "void f() &&;", False), ("virtual void f(double);", "void f(double);", True), ("virtual void f(char);", "void f(char) const;", False)])
    d, sai = co_khong(x[2])
    return f"Lớp Base có {x[0]} Lớp Derived có {x[1]} Hàm của Derived có ghi đè hàm của Base không?", d, sai, "Chỉ ghi đè khi hàm của Base là virtual, và tên, kiểu tham số, const, dấu & đều giống hệt."


@hoi("cpp_variadic")
def _(r):
    n = r.randint(2, 9)
    if r.random() < 0.5:
        return f"Template print(head, tail...) trong bài được gọi với {n} đối số. Tính cả lần gọi print() rỗng, print chạy mấy lần?", n + 1, [n, n - 1, 2 * n], "Mỗi lần gọi in một đối số rồi gọi lại với phần còn lại; lần cuối không còn đối số nào."
    k = r.randint(2, 6)
    return f"int tong = (v + ... + {k}) với gói v gồm các số từ 1 tới {n}. tong bằng bao nhiêu?", n * (n + 1) // 2 + k, [n * (n + 1) // 2, n + k, n * (n + 1) // 2 + k + 1], "Biểu thức gấp cộng mọi phần tử của gói với giá trị ban đầu."


@hoi("cpp_suy_kieu")
def _(r):
    dang = r.choice(["T", "T&", "const T&", "T&&"])
    ten, kieu, lv = r.choice([("x", "int", True), ("cx", "const int", True), ("rx", "const int&", True)] + ([("27", "int", False)] if dang != "T&" else []))
    dung = pp.suy_kieu(dang, kieu, lv)[1]
    return (f"int x = 27; const int cx = x; const int& rx = x; Với template<typename T> void f({dang} param), lời gọi f({ten}) làm param có kiểu gì?", dung,
            [k for k in ("int", "int&", "const int&", "int&&") if k != dung], "T bỏ cả & và const; T& và const T& giữ const; T&& thành lvalue reference khi đối số là lvalue.")


@hoi("cpp_forward")
def _(r):
    if r.random() < 0.5:
        a, b = r.choice(["&", "&&"]), r.choice(["&", "&&"])
        k = pp.gop_tham_chieu(a, b)
        return f"Khi thay T vào template sinh ra kiểu Widget{a} {b}, kiểu này gộp lại thành gì?", "Widget" + k, ["Widget&" if k == "&&" else "Widget&&", "Widget", "Lỗi biên dịch"], "Có ít nhất một dấu & đơn thì kết quả là &; chỉ && với && mới ra &&."
    lv, cach = r.random() < 0.5, r.choice(["std::forward<T>(x)", "x", "std::move(x)"])
    kq = pp.chuyen_qua_cac_lop(lv, [{"x": "khong", "std::move(x)": "move"}.get(cach, "forward")])
    return (f"template<typename T> void f(T&& x) {{ g({cach}); }} và g nhận Widget theo giá trị. Gọi f({'w' if lv else 'std::move(w)'}) thì g nhận bằng cách nào?", "Bằng sao chép" if kq == "copy" else "Bằng di chuyển",
            ["Bằng di chuyển" if kq == "copy" else "Bằng sao chép", "Lỗi biên dịch"], "x có tên nên là lvalue. forward trả lại loại ban đầu, move luôn cho rvalue.")


@hoi("cpp_move")
def _(r):
    n, an = r.choice([3, 5, 6, 9, 10, 17]), r.random() < 0.5
    c, m = pp.day_vao_vector(n, an)
    return (f"Vector rỗng, sức chứa tăng 1, 2, 4, 8… Gọi push_back(w) {n} lần, hàm tạo move {'có' if an else 'không có'} noexcept. Có mấy lần copy?", c, [m if an else n, c + 1, 2 * n + m],
            "Mỗi push_back(w) chép phần tử mới một lần. Khi mở rộng, phần tử cũ được move nếu move là noexcept, nếu không thì bị chép.")


@hoi("cpp_unique")
def _(r):
    a, b = r.sample("pqrst", 2)
    return r.choice([
        (f"auto {a} = std::make_unique<int>(1); auto {b} = std::move({a}); Sau hai lệnh này {a} là gì?", "nullptr", [f"Con trỏ tới cùng đối tượng với {b}", "Con trỏ treo", "Lỗi biên dịch"], "Di chuyển chuyển quyền sở hữu và để nguồn thành null."),
        (f"auto {a} = std::make_unique<int>(1); auto {b} = {a}; Điều gì xảy ra?", "Lỗi biên dịch", ["Hai con trỏ giữ chung đối tượng", f"{a} thành nullptr", "Đối tượng được chép"], "unique_ptr không chép được, vì hai chủ sẽ cùng xoá một đối tượng."),
        (f"{a} và {b} là hai unique_ptr đang giữ hai đối tượng khác nhau. Sau {a} = std::move({b}); còn mấy đối tượng sống?", 1, [2, 0], f"Đối tượng cũ của {a} bị xoá, {a} nhận đối tượng của {b}, {b} thành null."),
    ])


@hoi("cpp_shared")
def _(r):
    n, w, bo = r.randint(1, 4), r.randint(0, 3), r.randint(0, 1)
    dung = 1 + n - bo
    return (f"Tạo p bằng make_shared, chép p ra {n} shared_ptr, tạo {w} weak_ptr từ p{', rồi gán p = nullptr' if bo else ''}. Bộ đếm (use_count) của đối tượng là bao nhiêu?", dung,
            [x for x in (dung + w, dung + 1, dung - 1, dung + 2) if x != dung][:3], "Chỉ shared_ptr đang trỏ tới đối tượng mới được đếm; weak_ptr thì không.")


@hoi("cpp_lambda")
def _(r):
    a, b, bat = r.randint(2, 9), r.randint(10, 19), r.choice(["", "&"])
    x = r.randint(1, 9)
    return (f"int k = {a}; auto f = [{bat}k](int x) {{ return x + k; }}; k = {b}; Lời gọi f({x}) trả về bao nhiêu?", x + (b if bat else a), [x + (a if bat else b), x, a + b + x],
            "[k] chép giá trị lúc tạo lambda; [&k] đọc giá trị của k lúc gọi.")


@hoi("cpp_stl")
def _(r):
    a = day(r, 6, 1, 3)
    kq, xep = pp.unique_copy(a), pp.unique_copy(sorted(a))
    return f"unique_copy chạy thẳng trên dãy {ds(a)}, không sort trước. Kết quả là gì?", ds(kq), [ds(x) for x in (xep, sorted(a), a) if x != kq], "unique_copy chỉ bỏ phần tử giống phần tử đứng ngay trước nó."


@hoi("cpp_luong")
def _(r):
    lich = [0] * 3 + [1] * 3
    r.shuffle(lich)
    k = pp.dem_hai_luong(lich, False)
    return (f"dem = 0. Hai luồng cùng chạy ++dem một lần, mỗi lần gồm đọc, cộng, ghi. Các bước chạy theo thứ tự luồng {', '.join(str(x + 1) for x in lich)}. Cuối cùng dem bằng bao nhiêu?", k, [3 - k, 0],
            "Nếu luồng sau đọc trước khi luồng kia ghi xong thì cả hai cùng ghi 1.")


def _nhan_y_tuong(r, khoa):
    ten, nhom = DANH_MUC[khoa][:2]
    cam = set().union(*(s for s in _GAN_GIONG if khoa in s))
    ung = [k for _, dm in CHUONG for k, v in dm.items() if v[1] != nhom and k not in cam and (khoa in dm) == (r.random() < 0.7)]
    r.shuffle(ung)
    return f"Đoạn nào mô tả đúng ý tưởng của bài “{ten}”?", BAI_GIANG[khoa][0], [BAI_GIANG[k][0] for k in ung[:6]], "Các đoạn còn lại là ý tưởng của những bài khác."


def tao_cau_hoi(khoa, seed=None, lang="vi"):
    """Trả về {question, code, options, answer (chỉ số), explain, seed} cho một bài."""
    seed = random.randrange(10 ** 6) if seed is None else seed
    r = random.Random(f"{khoa}-{seed}")
    x, ma = r.random(), None
    if x < 0.65:
        cau, dung, sai, giai = TINH_TAY[khoa](r)
    elif x < 0.9:
        cau, dung, sai, giai, ma = _dien_ma_gia(r, khoa, lang)
    else:
        cau, dung, sai, giai = _nhan_y_tuong(r, khoa)
    if isinstance(dung, int):                       # bổ sung các số lân cận làm phương án nhiễu
        gan = [dung + d for d in (1, -1, 2, -2, 3, 4) if dung < 0 or dung + d >= 0]
        r.shuffle(gan)
        sai = [s for s in sai if isinstance(s, int)] + gan
    dung = str(dung)
    khac_nhau = [s for s in dict.fromkeys(map(str, sai)) if s != dung]
    if len(sai) > 3 and ma is None:                 # giữ vài phương án đầu (nhiễu có chủ ý), còn lại lấy ngẫu nhiên
        khac_nhau = khac_nhau[:2] + r.sample(khac_nhau[2:], len(khac_nhau) - 2) if len(khac_nhau) > 2 else khac_nhau
    lua = khac_nhau[:3] + [dung]
    r.shuffle(lua)
    am = lambda s: re.sub(r"(?<![\w)])-(?=\d)", "−", s)     # số âm viết bằng dấu trừ thật
    kq = {"question": am(cau), "code": ma, "options": [am(s) for s in lua], "explain": am(giai)}
    if lang == "en":            # mã giả đã dịch ở _dien_ma_gia; số thập phân đổi dấu phẩy thành dấu chấm
        doi = lambda s: re.sub(r"(?<=\d),(?=\d)", ".", dich(s, lang))
        kq = {**kq, "question": doi(kq["question"]), "options": [doi(s) for s in kq["options"]], "explain": doi(kq["explain"])}
    return {**kq, "answer": lua.index(dung), "seed": seed}


# ==================== Hacking ====================
@hoi("hk_ke_hoach")
def _(r):
    hs = [(f"s{i}", r.randint(1, 5), r.randint(1, 5), r.randint(1, 6)) for i in range(r.randint(3, 6))]
    pham = [h[0] for h in hs if r.random() < 0.8] or [hs[0][0]]
    gio = r.randint(3, 15)
    lich, ngoai, du = hk.lap_ke_hoach(hs, pham, gio)
    bang = "; ".join(f"{t}(rủi ro {a}×{b}, {c} giờ)" for t, a, b, c in hs)
    return (f"Có các hệ thống: {bang}. Chỉ được rà soát {', '.join(pham)} trong {gio} giờ, ưu tiên rủi ro cao. Xếp được mấy hệ thống?",
            len(lich), [len(pham), len(hs)], f"Chọn tham lam theo rủi ro giảm dần trong giới hạn giờ, còn {du} giờ chưa dùng.")


@hoi("hk_lenh")
def _(r):
    dong = [r.choice(["10.0.0.9 GET", "10.0.0.9 POST", "10.0.0.7 GET", "err here", "10.0.0.7 GET"]) for _ in range(r.randint(4, 9))]
    kq = hk.chay_ong(dong, "grep 10.0.0 | cut -d' ' -f1 | sort | uniq -c")
    return (f"Đầu vào {len(dong)} dòng nhật ký. Pipeline grep 10.0.0 | cut -d' ' -f1 | sort | uniq -c cho ra mấy dòng?",
            len(kq), [len(dong)], "uniq -c gộp các dòng giống nhau liền kề sau khi sort, mỗi IP một dòng kèm số đếm.")


@hoi("hk_duong_dan")
def _(r):
    goc = "/var/www/html"
    xin = r.choice(["../etc/passwd", "./img/../../a", "sub/../../secret", "a/b/../c", "../.."])
    that, duoc = hk.trong_thu_muc(goc, xin)
    return (f"Thư mục gốc là {goc}. Người dùng xin đường dẫn “{xin}”. Sau khi chuẩn hoá nó trỏ tới đâu?",
            that, [goc + "/" + xin, goc + "/" + xin.lstrip("./")], f"{'Vẫn nằm trong' if duoc else 'Đã thoát ra ngoài'} thư mục gốc.")


@hoi("hk_quyen")
def _(r):
    q = r.randint(0, 0o777)
    ai = r.choice(["chủ sở hữu", "thành viên nhóm", "người khác"])
    viec, bit = r.choice([("đọc", 4), ("ghi", 2), ("chạy", 1)])
    a = "joe" if ai == "chủ sở hữu" else "ke_la"
    g = ["sales"] if ai == "thành viên nhóm" else []
    ok = hk.duoc_phep(q, "joe", "sales", a, g, bit)
    return (f"Tệp có quyền {oct(q)[2:].zfill(3)} (chủ joe, nhóm sales). {ai.capitalize()} có {viec} được không?",
            "được" if ok else "không", ["được", "không"], f"Linux chỉ xét đúng một nhóm bit: {ai}.")


@hoi("hk_tien_trinh")
def _(r):
    pid = r.randint(2, 9)
    chan = r.random() < 0.5
    tt = {1: {"cha": 0, "ten": "init", "trang_thai": "S", "chan": False, "cho_tat": False},
          pid: {"cha": 1, "ten": "app", "trang_thai": "S", "chan": chan, "cho_tat": False}}
    th = r.choice([9, 15, 19])
    kq = hk.gui_tin_hieu(tt, pid, th)
    ten = {9: "SIGKILL", 15: "SIGTERM", 19: "SIGSTOP"}[th]
    return (f"Tiến trình đang {'chặn tín hiệu' if chan else 'chạy bình thường'}. Gửi {ten} thì điều gì xảy ra?",
            kq, ["kết thúc", "chương trình bỏ qua SIGTERM", "tạm dừng"],
            "SIGKILL luôn giết; SIGTERM bị bỏ qua khi chương trình đang chặn; SIGSTOP làm tạm dừng.")


@hoi("hk_bien_shell")
def _(r):
    path = r.choice(["/home/digby/report.tar.gz", "/var/log/app.log", "/etc/nginx/nginx.conf", "/srv/data/backup.sql"])
    op, mo = r.choice([("##*/", "bỏ đường dẫn, lấy tên tệp"), ("%/*", "lấy thư mục chứa"),
                       ("##*.", "lấy phần mở rộng cuối cùng"), ("#*/", "bỏ phần đầu tới dấu / đầu tiên")])
    kq = hk.mo_rong("${F" + op + "}", {"F": path})
    return (f'F="{path}". ${{F{op}}} cho ra gì?', kq,
            [path, path.rsplit("/", 1)[0], path.rsplit("/", 1)[-1]], f"Đây là cách cắt chuỗi của Bash: {mo}.")


@hoi("hk_tai_khoan")
def _(r):
    passwd = ["root:x:0:0::/root:/bin/bash", "an:x:1000:1000::/home/an:/bin/bash",
              "svc:x:0:0::/svc:/bin/bash", "b:x:1001:1001::/home/b:/bin/bash"]
    shadow = ["root:$y$a:20000:0:99999:7:::", "an::20000:0:99999:7:::",
              "svc:$6$z:20000:0:99999:7:::", "b:$1$x:20000:0:99999:7:::"]
    extra = r.randint(0, 3)
    for i in range(extra):
        passwd.append(f"u{i}:x:{2000+i}:1000::/home/u{i}:/bin/bash")
        shadow.append(f"u{i}:$6$ok:20000:0:99999:7:::")
    loi = hk.soat_tai_khoan(passwd, shadow, 20100)
    return (f"Soát {len(passwd)} tài khoản: an không có mật khẩu, svc có UID 0 lạ, b băm bằng MD5 (các tài khoản còn lại sạch). Công cụ báo mấy vấn đề?",
            len(loi), [len(passwd)], "Mỗi tài khoản có thể dính nhiều vấn đề; chỉ ba tài khoản lỗi mới bị báo.")


@hoi("hk_mang_con")
def _(r):
    ip = ".".join(str(r.randint(1, 254)) for _ in range(4))
    k = r.choice([8, 16, 24, 25, 26, 27, 28, 30])
    mat_na, mang, qb = hk.mang_con(ip, k)
    hoi_gi, ans = r.choice([("địa chỉ mạng", hk.so_ra_ip(mang)), ("địa chỉ quảng bá", hk.so_ra_ip(qb)), ("mặt nạ mạng", hk.so_ra_ip(mat_na))])
    return (f"Cho {ip}/{k}. {hoi_gi.capitalize()} là gì?", ans,
            [ip, hk.so_ra_ip(mang), hk.so_ra_ip(qb), hk.so_ra_ip(mat_na)], f"/{k} chia địa chỉ thành phần mạng và phần máy.")


@hoi("hk_tcp")
def _(r):
    n = r.randint(0, 40)
    data = bytes(r.randint(0, 255) for _ in range(n))
    goi = hk.phien_tcp({80}, 80, data, 1000, 5000, r.randint(2, 8))
    return (f"Một phiên TCP mở tới cổng đang nghe, truyền {n} byte dữ liệu rồi đóng. Tổng số gói (kể cả bắt tay và đóng) là bao nhiêu?",
            len(goi), [n + 6, 6], "3 gói bắt tay + các gói dữ liệu kèm ACK + 3 gói đóng.")


@hoi("hk_goi_ip")
def _(r):
    import struct
    proto = r.choice([1, 6, 17])
    ttl = r.randint(1, 64)
    src = bytes(r.randint(1, 254) for _ in range(4))
    dst = bytes(r.randint(1, 254) for _ in range(4))
    goi = struct.pack(">BBHHHBBH", 0x45, 0, 40, r.randint(0, 65535), 0, ttl, proto, 0) + src + dst + bytes(20)
    kq = hk.giai_ma_ip(goi)
    return (f"Header IP có byte giao thức = {proto}, TTL = {ttl}. Gói này dùng giao thức nào?",
            kq["giao thức"], ["ICMP", "TCP", "UDP"], "Số 1 là ICMP, 6 là TCP, 17 là UDP.")


@hoi("hk_quet_cong")
def _(r):
    gt = r.choice(["tcp", "udp"])
    tt = r.choice(["nghe", "chan", None])
    cong = 22 if gt == "tcp" else 53
    may = {} if tt is None else {(gt, cong): tt}
    row = hk.quet_cong(may, [(gt, cong)], set())[0]
    mota = {"nghe": "đang nghe", "chan": "bị tường lửa chặn", None: "không có gì nghe"}[tt]
    return (f"Quét cổng {cong}/{gt}, thực tế cổng {mota}. nmap sẽ báo trạng thái gì?",
            row[2], ["open", "closed", "filtered", "open|filtered"], "UDP không trả lời thì không chắc (open|filtered); TCP đóng trả RST nên closed.")


@hoi("hk_arp")
def _(r):
    victim = f"192.168.1.{r.randint(2, 9)}"
    tin = [(victim, "aa:bb")]
    n = r.randint(1, 4)
    for _ in range(n):
        tin.append((victim, r.choice(["ee:ff", "11:22", "cc:dd"])))
    _, doi, _ = hk.theo_doi_arp(tin, {})
    return (f"Bảng ARP học {victim}=aa:bb. Sau đó có {n} gói ARP báo {victim} mang MAC khác. Ghi nhận mấy lần đổi MAC?",
            len(doi), [n, 0], "Mỗi lần một IP gắn MAC khác với trước là một lần nghi bị đầu độc ARP; MAC lặp liền nhau không tính.")


@hoi("hk_tuong_lua")
def _(r):
    m24, net24, _ = hk.mang_con("10.0.0.0", 24)
    m32, evil, _ = hk.mang_con("10.0.0.66", 32)
    luat = [("deny", "tcp", 22, evil, m32), ("allow", "tcp", 22, net24, m24), ("deny", "tcp", 0, 0, 0)]
    ip = r.choice(["10.0.0.5", "10.0.0.66", "10.0.0.200"])
    cong = r.choice([22, 80])
    viec, idx = hk.loc_goi(luat, ("tcp", cong, ip))
    return ("Luật tường lửa (khớp đầu tiên): 1) chặn tcp/22 từ 10.0.0.66  2) cho tcp/22 từ 10.0.0.0/24  3) chặn mọi thứ. "
            f"Gói tcp/{cong} từ {ip} được xử lý thế nào?",
            viec, ["allow", "deny"], f"Khớp luật số {idx + 1}.")


@hoi("hk_bam")
def _(r):
    pws = r.sample(["password", "qwerty", "letmein", "dragon", "x9Kp2v", "Qz7mn", "admin"], 5)
    td = ["password", "qwerty", "letmein", "dragon", "admin"]
    kho = [(f"u{i}", f"m{i}", hk.bam(p, f"m{i}")) for i, p in enumerate(pws)]
    yeu, so = hk.soat_mat_khau(kho, td)
    return (f"Kho {len(pws)} băm mật khẩu, dò bằng từ điển {len(td)} từ (có thử biến thể như o→0, a→@). Bẻ được mấy mật khẩu?",
            len(yeu), [len(pws), len(td)], "Chỉ mật khẩu nằm trong từ điển hoặc là biến thể của chúng mới bị bẻ.")


@hoi("hk_do_manh")
def _(r):
    pw = r.choice(["abc", "hello", "P@ssw0rd", "123456", "con-meo-den-leo-cay-cao-vut", "Zx9", "password"])
    so, giay, nx = hk.do_manh(pw, ["password", "123456"], 10 ** 10)
    return (f'Đánh giá mật khẩu "{pw}": nhận xét của công cụ là gì?',
            nx, ["có trong từ điển", "ngắn hơn 15 ký tự", "đạt"], "Có trong từ điển thì yếu nhất; đủ dài (≥15) và không trong từ điển mới đạt.")


@hoi("hk_wep")
def _(r):
    L = 8
    ks = bytes(r.randint(0, 255) for _ in range(L))
    xor = lambda a, b: bytes(x ^ y for x, y in zip(a, b))
    n = r.randint(1, 4)
    ro = [bytes(r.randint(0, 255) for _ in range(L)) for _ in range(n + 1)]
    goi = [("IV1", xor(ro[0], ks))] + [("IV1", xor(ro[i + 1], ks)) for i in range(n)] + [("IV2", b"zzzzzzzz")]
    doc = hk.dung_lai_iv(goi, 0, ro[0])
    return (f"Biết bản rõ của 1 gói WEP. Trong luồng có thêm {n} gói dùng lại đúng IV đó và 1 gói dùng IV khác. Đọc thêm được mấy gói?",
            len(doc), [n + 1, n + 2], "Dùng lại IV làm lộ dòng khoá; mọi gói cùng IV đều giải được, gói IV khác thì không.")


@hoi("hk_rsa")
def _(r):
    primes = [11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
    while True:
        p, q = r.sample(primes, 2)
        e = r.choice([3, 5, 7])
        phi = (p - 1) * (q - 1)
        if math.gcd(e, phi) == 1:
            break
    n, d = hk.tao_khoa(p, q, e)
    return (f"RSA với p={p}, q={q}, e={e} nên φ(n)={phi}. Khoá bí mật d (nghịch đảo của e theo mod φ(n)) bằng bao nhiêu?",
            d, [phi - d, e, (d + 1) % phi], f"d·e ≡ 1 (mod {phi}); kiểm tra {d}·{e} = {d * e} = {d * e // phi}·{phi} + 1.")


@hoi("hk_phien")
def _(r):
    khoa = b"secret"
    may = hk.MayChu(khoa, 60)
    ky = lambda nd, so, luc: hk.ky(khoa, f"{nd}|{so}|{luc}")
    may.nhan(100, "gd", "n1", 100, ky("gd", "n1", 100))
    kieu = r.choice(["moi", "lai", "het", "sai"])
    bg, lg, so = {"moi": (130, 130, "n2"), "lai": (130, 130, "n1"), "het": (200, 100, "n3"), "sai": (130, 130, "n4")}[kieu]
    sig = "chu-ky-gia-mao" if kieu == "sai" else ky("gd", so, lg)
    mo = {"moi": "số n2 mới, trong hạn, chữ ký đúng", "lai": "số n1 đã nhận lúc trước",
          "het": "gửi lúc 100s nhưng tới lúc 200s (hạn 60s)", "sai": "chữ ký không khớp"}[kieu]
    kq = may.nhan(bg, "gd", so, lg, sig)
    return (f"Máy chủ chống phát lại. Yêu cầu: {mo}. Kết quả?",
            kq, ["nhận", "phát lại", "hết hạn", "sai chữ ký"], "Phải lần lượt: chữ ký đúng → còn trong hạn → số chưa dùng, mới được nhận.")


@hoi("hk_sql")
def _(r):
    bang = [{"ten": "an", "mat_khau": "x"}, {"ten": "admin", "mat_khau": "y"}]
    for i in range(r.randint(0, 2)):
        bang.append({"ten": f"u{i}", "mat_khau": "z"})
    nhap = "' OR '1'='1"
    _, noi = hk.tim_noi_chuoi(bang, "an", nhap)
    _, ts = hk.tim_tham_so(bang, "an", nhap)
    cach = r.choice(["ghép chuỗi", "câu lệnh tham số ?"])
    ans = len(noi) if cach == "ghép chuỗi" else len(ts)
    return (f"Bảng có {len(bang)} người dùng. Kẻ tấn công gõ mật khẩu  ' OR '1'='1  . Nếu đăng nhập dựng câu lệnh bằng {cach}, truy vấn trả về mấy dòng?",
            ans, [len(bang), 1, 0], "Ghép chuỗi làm điều kiện luôn đúng nên trả mọi dòng; câu lệnh tham số coi cả chuỗi đó là mật khẩu nên không khớp ai.")


@hoi("hk_lua_dao")
def _(r):
    that = r.choice(["phish-server.ru", "203.0.113.9", "login-secure.co"])
    brand = r.choice(["vietcombank.com.vn", "paypal.com", "facebook.com"])
    url = f"https://{brand}@{that}/dang-nhap"
    return (f"Người dùng thấy đường dẫn {url}. Trình duyệt thực sự kết nối tới máy chủ nào?",
            hk.may_chu_cua(url), [brand, that + "/dang-nhap", "dang-nhap"],
            "Phần trước dấu @ chỉ là tên đăng nhập; tên máy thật là phần đứng ngay sau @.")


@hoi("hk_nhat_ky")
def _(r):
    ip = "198.51.100.7"
    sai = r.randint(2, 7)
    sk = [(1000 + i * 5, ip, False) for i in range(sai)]
    co_vao = r.random() < 0.5
    if co_vao:
        sk.append((1000 + sai * 5, ip, True))
    cb = hk.soi_dang_nhap(sk, 4, 60)
    return (f"Nhật ký: {sai} lần đăng nhập sai liên tiếp từ {ip} trong 1 phút{', rồi 1 lần thành công' if co_vao else ''}. Hệ thống phát mấy cảnh báo?",
            len(cb), [sai, 1], "Đủ số lần sai trong cửa sổ là một cảnh báo dò mật khẩu; đăng nhập được ngay sau đó là cảnh báo thứ hai.")


@hoi("hk_toan_ven")
def _(r):
    mo, goc, nay = r.choice([
        ("nội dung khác nhưng cùng kích thước", {"/bin/ls": (0o755, "ELF-goc")}, {"/bin/ls": (0o755, "ELF-moi")}),
        ("quyền khác", {"/bin/ls": (0o755, "ELF-goc")}, {"/bin/ls": (0o4755, "ELF-goc")}),
        ("cả nội dung lẫn quyền, dài hơn", {"/bin/ls": (0o755, "ELF-goc")}, {"/bin/ls": (0o4755, "ELF-goc-chen-them")}),
        ("y hệt bản chuẩn", {"/bin/ls": (0o755, "ELF-goc")}, {"/bin/ls": (0o755, "ELF-goc")})])
    ans = dict(hk.so_ban_chup(hk.chup(goc), hk.chup(nay))).get("/bin/ls", "(không đổi)")
    return (f"So /bin/ls với bản chuẩn, thấy {mo}. Mã kiểm tra toàn vẹn (kiểu rpm -V) là gì?",
            ans, ["..5", ".M.", "SM5", "(không đổi)"], "S khác kích thước, M khác quyền, 5 khác nội dung, dấu chấm là khớp.")


@hoi("hk_selinux")
def _(r):
    luat = {("httpd_t", "html_t"): {"read"}}
    dac = r.random() < 0.8
    dich = r.choice(["html_t", "shadow_t"])
    che = r.choice(["enforcing", "permissive", "disabled"])
    ok, ly = hk.selinux(("httpd_t", dich, "read", dac), luat, che)
    return (f"Tiến trình nhãn httpd_t đọc tệp nhãn {dich}. Quyền tệp thường {'cho phép' if dac else 'CHẶN'}, SELinux ở chế độ {che}. Được đọc không?",
            "được" if ok else "không", ["được", "không"], f"Quyền tệp thường xét trước, rồi mới tới luật SELinux. Lý do: {ly}.")


@hoi("hk_leo_thang")
def _(r):
    quyen = {"/opt": 0o755, "/opt/app": 0o777, "/srv": 0o755, "/srv/run.sh": 0o755, "/usr/bin/sudo": 0o4755}
    dv = [("backup", "root", "/opt/app/job.sh"), ("web", "root", "/srv/run.sh")]
    extra = r.randint(0, 2)
    for i in range(extra):
        quyen[f"/tmp/x{i}"] = 0o4755
    loi = hk.soat_leo_thang(dv, quyen, ["/usr/bin/sudo"])
    return (f"Soát leo thang đặc quyền: /opt/app là thư mục ai cũng ghi (0777) mà dịch vụ root chạy script trong đó, cùng {extra} tệp SUID lạ. Công cụ báo mấy vấn đề?",
            len(loi), [extra, extra + 2], "Thư mục ai cũng ghi mà dịch vụ root dùng là 1 vấn đề; mỗi tệp SUID lạ là thêm 1 vấn đề.")


@hoi("hk_beacon")
def _(r):
    kn = {("m", "c2"): [0, 300, 600, 900, 1200]}
    noise = r.randint(0, 3)
    for i in range(noise):
        kn[("m", f"site{i}")] = sorted(r.sample(range(2000), r.randint(4, 6)))
    nghi = hk.tim_lien_lac_deu(kn, 4, 10)
    return (f"Một đích được liên lạc đều đặn mỗi 5 phút; thêm {noise} đích khác với thời điểm lộn xộn. Có mấy đích nghi là beacon của mã độc?",
            len(nghi), [noise + 1, noise], "Khoảng cách gần như bằng nhau là dấu hiệu của máy tự động, không phải người dùng.")


@hoi("hk_phap_y")
def _(r):
    full = {700: (600, "services.exe"), 4732: (1, "explorer.exe"), 8800: (4732, "svchost.exe")}
    an = r.randint(0, 3)
    for i in range(an):
        full[9000 + i] = (4732, "mal.exe")
    ds = {k: v for k, v in full.items() if v[1] != "mal.exe"}
    hidden = hk.tien_trinh_an(ds, full)
    return (f"Hệ điều hành liệt kê các tiến trình, nhưng tự quét bộ nhớ thấy thêm {an} tiến trình không có trong danh sách. Có mấy tiến trình bị giấu?",
            len(hidden), [an + 1, 0], "Chỗ khác nhau giữa danh sách của hệ điều hành và bản quét bộ nhớ chính là tiến trình mà rootkit giấu đi.")


@hoi("hk_deauth")
def _(r):
    nguong = r.randint(3, 5)
    cua_so = 20
    attacked = r.randint(0, 3)
    khung, t = [], 0
    for v in range(attacked):
        for _i in range(nguong):
            khung.append((t, "deauth", "AP", "May%d" % v))
            t += 1
    for v in range(r.randint(0, 2)):
        khung.append((t, "deauth", "AP", "Ok%d" % v))
        t += 1
    bao = hk.soat_deauth(khung, nguong, cua_so)
    return ("Trong cửa sổ %ds, có %d máy nhận đủ %d khung deauth, vài máy khác chỉ nhận 1 khung. Bộ dò gắn cờ mấy máy bị tấn công?" % (cua_so, attacked, nguong),
            len(bao), [attacked + 1, attacked + 2],
            "Chỉ máy có số khung deauth đạt ngưỡng trong cửa sổ trượt mới bị gắn cờ tấn công.")


@hoi("hk_wps")
def _(r):
    bay = r.randint(0, 9999999)
    pin = "%07d%d" % (bay, hk.wps_checksum(bay))
    so = hk.wps_do_pin(pin)
    return ("WPS tách PIN 8 chữ số thành nửa đầu 4 số và nửa sau 3 số (số cuối là chữ kiểm). Dò lần lượt từ đầu thì sau bao nhiêu lần ra PIN %s?" % pin,
            so, [10 ** 7, int(pin[:4]) + int(pin[4:7])],
            "Lỗ hổng: chỉ 10^4 + 10^3 lần thay vì 10^7, nên WPS vỡ trong vài giờ.")


@hoi("hk_wpa")
def _(r):
    words = ["123456", "admin", "thang5nam", "qwerty", "matkhau"]
    ssid, an, sn, ma, mc = "home", b"A", b"S", b"\x01" * 6, b"\x02" * 6
    that = words[r.randint(0, len(words) - 1)]
    mic = hk.wpa_mic(that, ssid, an, sn, ma, mc)
    tim = hk.wpa_do((ssid, an, sn, ma, mc, mic), words)
    pos = words.index(tim) + 1
    wr = [x for x in (pos + 1, pos - 1, pos + 2) if x != pos][:2]
    return ("Bắt được handshake WPA2, thử lần lượt %d mật khẩu trong từ điển. Mật khẩu đúng nằm ở vị trí thứ mấy thì dừng?" % len(words),
            pos, wr,
            "Tấn công từ điển chỉ thử các mật khẩu có sẵn; mật khẩu không nằm trong từ điển sẽ không bao giờ tìm ra.")


@hoi("hk_dns")
def _(r):
    idq = r.randint(1000, 9999)
    ten = r.choice(["bank.com", "mail.net", "shop.vn", "tin.org"])
    cong = r.randint(1024, 65000)
    hoi = {"id": idq, "ten": ten, "cong": cong}
    tg_gia = r.randint(0, 4)
    tg_that = tg_gia + r.randint(1, 5)
    ip = hk.dns_dua(hoi, (tg_gia, idq, ten, cong, "evil"), (tg_that, idq, ten, cong, "real"))
    win = 1 if ip == "evil" else 0
    return ("Câu hỏi DNS id=%d, tên %s, cổng %d. Gói giả (khớp đủ) tới lúc t=%d, gói thật tới lúc t=%d. Trình phân giải lưu IP của ai (1 = kẻ tấn công, 0 = máy chủ thật)?" % (idq, ten, cong, tg_gia, tg_that),
            win, [1 - win],
            "Gói trả lời khớp đủ id, tên, cổng và tới sớm nhất sẽ thắng cuộc đua; gói thật tới sau bị bỏ qua.")


@hoi("hk_xss")
def _(r):
    payloads = ["<script>x</script>", "<img src=y onerror=z>", "hi<svg onload=a>", "Nam", "a&b", "<b>in dam</b>"]
    k = r.randint(2, 4)
    chon = r.sample(payloads, k)
    chay = sum(1 for p in chon if hk.co_xss(p, False)[1])
    return ("Trang chèn thẳng %d chuỗi người dùng vào HTML mà không thoát ký tự. Có mấy chuỗi làm mã chạy được?" % k,
            chay, [chay + 1, (chay - 1) if chay > 0 else k],
            "Chuỗi chứa thẻ <script>, thuộc tính onX= hay javascript: sẽ chạy; thoát ký tự chặn hết.")


@hoi("hk_cmd")
def _(r):
    host = r.choice(["8.8.8.8", "a.com; rm -rf /; whoami", "x && id", "`id`", "$(id)", "ok|nc|sh"])
    tiem = hk.lenh_tiem(host)
    n = len(tiem)
    return ("Lệnh ping ghép thẳng chuỗi `%s` rồi đưa cho shell. Có mấy lệnh bị tiêm chạy thêm ngoài ping?" % host,
            n, [n + 1, (n - 1) if n > 0 else 2],
            "Ký tự ; | & $( ) hay dấu huyền tách dòng lệnh, biến đối số thành lệnh mới; truyền host như đối số riêng thì không bị.")


# ---------- Kiến trúc máy tính ----------
def _bit(ds):
    return "".join(map(str, ds))


@hoi("kt_bu_hai")
def _(r):
    n = r.choice([5, 6, 8])
    x = -r.randint(1, 2 ** (n - 1) - 1)
    dung = _bit(kien.ma_bu_hai(x, n))
    return (f"Viết {x} bằng {n} bit bù hai:", dung,
            [f"{-x:0{n}b}", _bit(1 - int(c) for c in f"{-x:0{n}b}"), "1" + f"{-x:0{n - 1}b}"], "Viết số dương tương ứng, đảo mọi bit rồi cộng 1.")


@hoi("kt_float")
def _(r):
    x = r.choice([-1, 1]) * r.randint(1, 63) / r.choice([1, 2, 4, 8])
    tu = kien.ma_float(x)
    mu = tu >> 23 & 255
    return (f"Trường số mũ (8 bit) của {x:g} trong IEEE 754 độ chính xác đơn có giá trị bao nhiêu?", mu, [mu - 127, mu + 1, mu - 1],
            "Chuẩn hoá về dạng 1,xxx nhân 2^e, rồi trường số mũ bằng e + 127.")


@hoi("kt_nhan")
def _(r):
    a, b = r.randint(2, 15), r.randint(2, 15)
    n = bin(b).count("1")
    return (f"Nhân {a} × {b} (số nhân là {b:04b}) bằng cộng và dịch bit. Có mấy lần cộng số bị nhân vào tích?", n, [n + 1, 4 if n != 4 else 0, b],
            "Chỉ cộng ở những vòng mà bit cuối của số nhân bằng 1.")


@hoi("kt_bo_cong")
def _(r):
    a, b, nho = (r.randint(0, 1) for _ in range(3))
    tong, ra = kien.bo_cong_day_du(a, b, nho)
    ten = lambda s, c: f"S = {s}, C = {c}"
    return (f"Bộ cộng đầy đủ nhận a = {a}, b = {b}, nhớ vào = {nho}. Tổng S và nhớ ra C là gì?", ten(tong, ra), [ten(1 - tong, ra), ten(tong, 1 - ra), ten(1 - tong, 1 - ra)],
            "S bằng 1 khi có lẻ số bit 1; C bằng 1 khi có ít nhất hai bit 1.")


@hoi("kt_den_bao")
def _(r):
    n = r.randint(5, 30)
    den = kien.den_bao([1] * n)[-1][3]
    sang = 2 * den[0] + 2 * den[1] + den[2]
    return (f"Biển báo bắt đầu ở trạng thái tắt hết (nhịp 1) và công tắc luôn bật. Ở nhịp {n} có mấy đèn sáng?", sang, [x for x in (0, 2, 4, 5) if x != sang],
            "Số đèn sáng lặp lại theo chu kỳ bốn nhịp: 0, 2, 4, 5.")


@hoi("kt_lc3")
def _(r):
    a, b = r.randint(2, 20), r.randint(2, 9)
    return (f"Chương trình LC-3 cộng dồn: R3 = 0; lặp R3 = R3 + R2, R1 = R1 − 1, BRp quay lại. Lúc đầu R2 = {a}, R1 = {b}. Khi dừng, R3 bằng bao nhiêu?",
            a * b, [a * (b - 1), a * (b + 1), a + b], "BRp chỉ quay lại khi kết quả vừa tính là số dương, nên vòng lặp chạy đúng R1 lần.")


@hoi("kt_hop_ngu")
def _(r):
    dc = 0x3000 + r.randint(0, 40)
    nhan = dc + r.randint(3, 60)
    d = nhan - dc - 1
    return (f"Lệnh LD R1, X nằm ở địa chỉ x{dc:04X}, nhãn X ở x{nhan:04X}. Trường khoảng cách trong mã máy bằng bao nhiêu (hệ 10)?", d, [d + 1, d + 2, d - 1],
            "Khoảng cách tính từ lệnh kế tiếp, vì PC đã tăng thêm 1 khi lệnh được thực hiện.")


@hoi("kt_mips")
def _(r):
    i = r.randint(2, 500)
    return (f"$t1 chứa địa chỉ đầu mảng số nguyên 32 bit A. Để nạp A[{i}] vào $t0 thì viết lệnh nào?", f"lw $t0, {4 * i}($t1)",
            [f"lw $t0, {i}($t1)", f"sw $t0, {4 * i}($t1)", f"lw $t1, {4 * i}($t0)"], "Mỗi số nguyên dài 4 byte nên khoảng cách bằng 4 nhân chỉ số.")


@hoi("kt_hieu_nang")
def _(r):
    c = [r.randint(1, 9) for _ in range(3)]
    ck = kien.thoi_gian_cpu(c, [1, 2, 3], 1)[0]
    return (f"Ba loại lệnh có CPI là 1, 2, 3. Đoạn mã có {c[0]}, {c[1]}, {c[2]} lệnh mỗi loại thì tốn bao nhiêu chu kỳ?", ck, [sum(c), 6 * sum(c), ck + sum(c)],
            "Nhân số lệnh từng loại với CPI của loại đó rồi cộng lại.")


@hoi("kt_amdahl")
def _(r):
    f, n = r.choice([50, 60, 75, 80, 90]), r.choice([2, 5, 10])
    t = f"{kien.amdahl(100, f, [n])[0][2]:.2f}"
    return (f"Một phần chiếm {f}% thời gian chạy được làm nhanh lên {n} lần. Cả chương trình nhanh lên mấy lần?", t,
            [f"{n:.2f}", f"{100 / (100 - f) + 0.5:.2f}", f"{n * f / 100 + 0.25:.2f}"], "Thời gian mới bằng phần cải tiến chia n, cộng phần giữ nguyên.")


@hoi("kt_duong_ong")
def _(r):
    n, k = r.randint(5, 20), r.randint(1, 4)
    return (f"Đường ống 5 tầng chạy {n} lệnh, trong đó {k} lần phải chờ một chu kỳ vì dùng ngay kết quả của lw. Tổng cộng mất bao nhiêu chu kỳ?", n + 4 + k, [n + k, n + 4, 5 * n],
            "Lệnh đầu mất 5 chu kỳ, mỗi lệnh sau thêm 1, rồi cộng các chu kỳ chờ.")


@hoi("kt_du_doan")
def _(r):
    n, bit = r.randint(4, 20), r.choice([1, 2])
    sai = sum(i >= 4 * (n + 1) for i in kien.du_doan_re(([True] * n + [False]) * 5, bit))
    return (f"Một nhánh rẽ {n} lần rồi không rẽ 1 lần, lặp đi lặp lại. Khi đã ổn định, bộ dự đoán {bit} bit sai mấy lần trong mỗi lượt?", sai, [3 - sai, 0, n],
            "Bộ 1 bit sai cả lúc thoát và lúc vào lại; bộ 2 bit chỉ sai lúc thoát.")


@hoi("kt_cache")
def _(r):
    ds = [r.choice([0, 2, 4, 6, 8]) for _ in range(5)]
    k = r.choice([1, 2])
    n = kien.cache_tap(ds, 4 // k, k)[0].count(False)
    return (f"Cache có 4 khối, mỗi tập {k} khối, thay theo LRU, lúc đầu rỗng. Truy cập các khối {', '.join(map(str, ds))} thì trượt mấy lần?", n, [x for x in (n - 1, n + 1, n - 2, n + 2) if 0 <= x <= 5][:3],
            "Lấy địa chỉ khối chia dư cho số tập để biết khối nằm ở tập nào, rồi lần lượt xét từng truy cập.")


@hoi("kt_bo_nho_ao")
def _(r):
    trang, khung, lech = r.randint(1, 9), r.randint(10, 15), r.randrange(4096)
    x = trang * 4096 + lech
    return (f"Trang dài 4 KB, bảng trang ghi trang {trang} nằm ở khung {khung}. Địa chỉ ảo 0x{x:X} đổi thành địa chỉ thật nào?", f"0x{khung * 4096 + lech:X}",
            [f"0x{x:X}", f"0x{khung * 4096 + (lech ^ 0x800):X}", f"0x{(khung + trang) * 4096 + lech:X}"], "Ba chữ số hệ 16 cuối là độ lệch nên giữ nguyên, chỉ thay số trang bằng số khung.")


@hoi("kt_raid")
def _(r):
    a, b, c = (r.randint(1, 15) for _ in range(3))
    mat = a ^ b ^ c
    return (f"Một hàng RAID 5 còn lại ba khối {a:04b}, {b:04b}, {c:04b}, khối thứ tư đã mất. Khối đó là gì?", f"{mat:04b}", [f"{mat ^ 1:04b}", f"{mat ^ 8:04b}", f"{mat ^ 15:04b}"],
            "XOR mọi khối còn lại trên hàng, kể cả khối chẵn lẻ, sẽ ra khối đã mất.")


# ---------- Hacking theo CEH ----------
@hoi("ce_chuoi")
def _(r):
    g = [r.randint(1, 7) for _ in range(6)]
    n = ce.chuoi_tan_cong([(i, "m", x) for i, x in enumerate(g)])["m"]
    return (f"Theo thời gian, một máy có các sự kiện thuộc giai đoạn {', '.join(map(str, g))}. Chuỗi giai đoạn tăng dần dài nhất gồm mấy sự kiện?", n, [len(set(g)), 6],
            "Chọn các sự kiện theo đúng thứ tự thời gian sao cho số giai đoạn luôn tăng; không cần đứng liền nhau.")


@hoi("ce_thu")
def _(r):
    n, k = r.randint(3, 6), r.randint(1, 3)
    return (f"Email có {n + k} dòng Received. Đọc từ trên xuống, dòng thứ {n + 1} do một máy khác với máy gửi ở dòng {n} ghi. Có mấy dòng tin được?", n, [n + k, k],
            "Chuỗi đứt ở đâu thì từ đó trở xuống đều có thể bịa.")


@hoi("ce_he")
def _(r):
    goc, chang = r.choice([64, 128, 255]), r.randint(3, 25)
    return (f"Nhận được gói có TTL = {goc - chang}. Gói đã đi qua khoảng bao nhiêu bộ định tuyến?", chang, [goc - chang, chang + 64], "TTL ban đầu thường là 64, 128 hoặc 255; lấy mốc gần nhất phía trên rồi trừ đi TTL nhận được.")


@hoi("ce_kieu_quet")
def _(r):
    ten, co = r.choice([("NULL", "không bật cờ nào"), ("FIN", "chỉ bật FIN"), ("Xmas", "bật FIN, PSH và URG"), ("Maimon", "bật FIN và ACK"), ("SYN", "chỉ bật SYN")])
    n = r.randint(20, 900)
    return (f"Một IP gửi tới {n} cổng khác nhau, gói nào cũng {co}. Đây là kiểu quét gì?", ten, [x for x in ("NULL", "FIN", "Xmas", "Maimon", "SYN") if x != ten][:3], "Tên kiểu quét đặt theo tổ hợp cờ TCP trong gói dò.")


@hoi("ce_vung")
def _(r):
    ds = [r.choice([f"10.{r.randint(0, 9)}.0.{r.randint(1, 9)}", f"192.168.1.{r.randint(1, 99)}", f"172.{r.randint(10, 40)}.0.1", f"203.0.113.{r.randint(1, 99)}"]) for _ in range(5)]
    n = len(ce.ban_ghi_lo([(x, x) for x in ds]))
    return (f"Chuyển vùng DNS trả về các địa chỉ {', '.join(ds)}. Có mấy địa chỉ thuộc mạng nội bộ?", n, [], "Địa chỉ riêng là 10.x.x.x, 172.16.x.x tới 172.31.x.x và 192.168.x.x.")


@hoi("ce_cvss")
def _(r):
    d = r.randint(0, 100) / 10
    ten = ce.muc_do(d)
    return (f"Một lỗ hổng có điểm CVSS {d}. Nó thuộc mức nào?", ten, [x for x in ("Nghiêm trọng", "Cao", "Trung bình", "Thấp", "Không") if x != ten][:3], "Thấp từ 0.1, trung bình từ 4.0, cao từ 7.0, nghiêm trọng từ 9.0.")


@hoi("ce_cau_vong")
def _(r):
    chuoi, dai = r.randint(2, 9) * 1000, r.randint(2, 9) * 100
    return (f"Bảng cầu vồng có {chuoi} chuỗi, mỗi chuỗi đi qua {dai} mật khẩu. Phải lưu bao nhiêu cặp?", chuoi, [chuoi * dai, chuoi + dai, dai], "Mỗi chuỗi chỉ lưu mật khẩu đầu và mật khẩu cuối, phần giữa tính lại khi tra.")


@hoi("ce_tran")
def _(r):
    n, k = r.choice([8, 12, 16, 24]), r.randint(1, 4)
    return (f"Bộ đệm {n} byte, ngay sau là EBP cũ 4 byte rồi địa chỉ trở về 4 byte, không có canary. Chép vào bao nhiêu byte thì bắt đầu đè đúng {k} byte của địa chỉ trở về?", n + 4 + k, [n + k, n + 8, n + 4],
            "Phải lấp đầy bộ đệm và 4 byte EBP cũ trước khi chạm tới địa chỉ trở về.")


@hoi("ce_giau")
def _(r):
    n = r.randint(2, 60)
    return (f"Mỗi byte ảnh giấu được 1 bit. Muốn giấu {n} ký tự (mỗi ký tự 1 byte) cần ít nhất bao nhiêu byte ảnh?", 8 * n, [n, 3 * n, 24 * n], "Một ký tự có 8 bit, mỗi bit nằm ở bit thấp nhất của một byte ảnh.")


@hoi("ce_yara")
def _(r):
    tep = [r.randint(1, 4) for _ in range(9)]
    i = r.randint(0, 6)
    mau = [tep[i], None, tep[i + 2]]
    v = ce.tim_mau(bytes(tep), mau)
    chu = lambda ds: " ".join("??" if x is None else f"{x:02X}" for x in ds)
    return (f"Tệp gồm các byte {chu(tep)}. Mẫu {chu(mau)} khớp lần đầu ở vị trí nào (đếm từ 0)?", v, [v + 1, i + 2], "Dấu ?? khớp với byte bất kỳ, hai byte còn lại phải trùng.")


@hoi("ce_mac")
def _(r):
    cho, that = r.randint(5, 9) * 1000, r.randint(10, 90)
    gia = r.randint(1, 4) * 1000
    return (f"Bảng CAM chứa {cho} địa chỉ, đã học {that} máy thật và {gia} địa chỉ giả. Cần thêm bao nhiêu địa chỉ giả để bảng đầy?", cho - that - gia, [cho - gia, cho - that, cho], "Mỗi địa chỉ, thật hay giả, đều chiếm một dòng trong bảng.")


@hoi("ce_syn")
def _(r):
    cho, han = r.choice([128, 256, 512]), r.choice([64, 32])
    return (f"Hàng chờ có {cho} chỗ, mỗi SYN không được trả lời giữ chỗ {han} giây. Chỉ cần bao nhiêu SYN giả mỗi giây là đủ giữ hàng chờ luôn đầy?", cho // han, [cho, han, cho * han], "Mỗi giây có sức chứa chia thời hạn chỗ được trả lại, kẻ tấn công lấp đúng chừng đó.")


@hoi("ce_manh")
def _(r):
    ids, may = r.sample([10, 20, 30, 60], 2)
    tre = r.choice([x for x in (5, 15, 25, 45, 70)])
    lot = ids < tre <= may
    return (f"IDS chờ ráp mảnh {ids} giây, máy đích chờ {may} giây. Mảnh thứ hai tới sau mảnh đầu {tre} giây. Chuyện gì xảy ra?",
            "Máy đích ráp được, IDS bỏ sót" if lot else "Cả hai đều ráp được" if tre <= min(ids, may) else "Cả hai đều bỏ" if tre > max(ids, may) else "IDS ráp được, máy đích bỏ",
            ["Máy đích ráp được, IDS bỏ sót", "Cả hai đều ráp được", "Cả hai đều bỏ", "IDS ráp được, máy đích bỏ"], "So độ trễ với từng thời hạn: trễ quá thời hạn bên nào thì bên đó bỏ mảnh đầu.")


@hoi("ce_ma_phien")
def _(r):
    k, b = r.randint(10000, 90000), r.randint(3, 400)
    return (f"Ba mã phiên cấp liên tiếp là S{k}, S{k + b}, S{k + 2 * b}. Mã kế tiếp nhiều khả năng là gì?", f"S{k + 3 * b}", [f"S{k + 2 * b + 1}", f"S{k + 4 * b}", f"S{k + b}"], "Các mã cách đều nhau nên cộng thêm một bước là đoán được: mã phiên phải ngẫu nhiên.")


@hoi("ce_ssrf")
def _(r):
    duoi = f"https://tin.example/{r.choice(['rss', 'anh', 'bai'])}{r.randint(1, 99)}"
    dung = r.choice(["http://127.0.0.1/admin", f"https://tin.example@10.0.0.{r.randint(1, 99)}/", "file:///etc/passwd", "http://169.254.169.254/"])
    return (f"Máy chủ chỉ được tải từ tin.example qua https. Địa chỉ nào sau đây là {'SSRF, phải chặn' if (chan := r.random() < .6) else 'hợp lệ'}?", dung if chan else duoi,
            [duoi, "https://tin.example/", "https://tin.example:443/a"] if chan else ["http://127.0.0.1/admin", "https://tin.example@10.0.0.5/", "file:///etc/passwd"], "Phần trước dấu @ là tên đăng nhập, máy thật nằm sau @; IP nội bộ và giao thức khác https đều phải chặn.")


@hoi("ce_sql_mu")
def _(r):
    n = r.choice([8, 16, 32, 64, 128])
    k = r.randint(4, 20)
    return (f"Mỗi ký tự có {n} khả năng. Hỏi đúng/sai theo kiểu tìm nhị phân thì lấy {k} ký tự cần bao nhiêu câu hỏi?", k * n.bit_length() - k, [k * n, k * n // 2], "Mỗi câu hỏi loại được một nửa số khả năng.")


@hoi("ce_quyen_app")
def _(r):
    loai, ten = r.choice([("den_pin", "đèn pin"), ("ban_do", "bản đồ"), ("tro_choi", "trò chơi"), ("may_anh", "máy ảnh")])
    q = r.sample(["CAMERA", "INTERNET", "SMS", "CONTACTS", "LOCATION", "MICROPHONE"], 4)
    thua = len(ce.soat_quyen(loai, set(q))[0])
    return (f"Ứng dụng {ten} xin các quyền {', '.join(q)}. Quyền hợp lý của loại này là {', '.join(sorted(ce.NEN[loai]))}. Có mấy quyền thừa?", thua, [4], "Quyền thừa là quyền được xin mà không nằm trong tập quyền hợp lý.")


@hoi("ce_modbus")
def _(r):
    ham, ip = r.choice(list(ce.HAM_MODBUS)), r.choice(["10.1.0.5", "10.1.0.99"])
    goi = bytes([0, r.randint(1, 99), 0, 0, 0, 6, 1, ham, 0, r.randint(0, 99), 0, 1])
    kq = ce.soat_modbus([(ip, goi)], ["10.1.0.5"])[0]
    return (f"Chỉ 10.1.0.5 được ghi. Máy {ip} gửi khung {goi.hex(' ').upper()}. Kết luận nào đúng?", kq, [x for x in ("hợp lệ", "ghi trái phép", "khung hỏng", "mã hàm lạ") if x != kq],
            "Mã hàm là byte thứ tám: 05, 06, 0F, 10 là lệnh ghi, 01 tới 04 là lệnh đọc.")


@hoi("ce_iam")
def _(r):
    cs = [("Allow", "s3:*", "anh/*")] + [r.choice([("Deny", "s3:Delete*", "*"), ("Allow", "s3:Get*", "*"), ("Deny", "*", "mat/*")])]
    hd, tn = r.choice(["s3:GetObject", "s3:DeleteObject", "s3:PutObject"]), r.choice(["anh/a.png", "mat/khoa.txt", "nhap/b.txt"])
    kq = ce.xet_quyen(cs, hd, tn)
    return (f"Chính sách: {'; '.join(' '.join(c) for c in cs)}. Yêu cầu {hd} trên {tn} được xử lý thế nào?", kq, [x for x in ("cho phép", "cấm rõ ràng", "không ai cho phép") if x != kq], "Có câu Deny khớp thì cấm; không thì cần một câu Allow khớp cả hành động lẫn tài nguyên.")


@hoi("ce_ecb")
def _(r):
    ds = [r.choice("ABC") for _ in range(7)]
    n = len(ce.ma_ecb("".join(c * 8 for c in ds).encode(), b"k")[:-1]) - len(set(ds))
    return (f"Bản rõ gồm các khối {' '.join(ds)}. Mã bằng ECB thì có mấy khối mã trùng với một khối đã xuất hiện trước đó?", n, [0, len(set(ds))], "ECB mã hai khối giống nhau thành hai khối giống nhau, nên số lần lặp giữ nguyên.")


@hoi("ce_dh")
def _(r):
    p, g = r.choice([(23, 5), (11, 2), (13, 2), (17, 3), (19, 2)])
    a, b = r.randint(2, 9), r.randint(2, 9)
    A, B, k, _ = ce.trao_khoa(p, g, a, b)
    return (f"Diffie–Hellman với p = {p}, g = {g}. An chọn a = {a}, Bình gửi B = {B}. Khoá chung là bao nhiêu?", k, [A, B, g * a % p], "An tính B^a mod p.")


# ---------- Hacking: rủi ro và chuẩn mới ----------
@hoi("hm_loi")
def _(r):
    a, b, so = r.randint(5, 20) * 10, r.randint(1, 9) * 10, r.randint(1, 5) * 10
    hoan = r.random() < .5
    cuoi, _ = hm.chuyen_tien({"a": a, "b": b}, [("a", -so), ("b", so)], 2, hoan)
    return (f"An có {a}, Bình có {b}. An chuyển {so}: đã trừ tiền của An thì gặp lỗi. Chương trình {'có' if hoan else 'không'} hoàn lại giao dịch. Tổng số tiền của hai người là bao nhiêu?",
            sum(cuoi.values()), [a + b - (0 if not hoan else so), a + b + so], "Có hoàn lại thì mọi số dư trở về như trước. Không hoàn lại thì mất đúng số tiền đã trừ mà chưa cộng.")


@hoi("hm_goi")
def _(r):
    that = r.choice(["requests", "numpy", "flask", "django", "pandas", "express", "lodash"])
    i = r.randrange(1, len(that) - 1)
    nhai = r.choice([that[:i] + that[i + 1:], that[:i] + that[i] + that[i:], that[:i] + that[i + 1] + that[i] + that[i + 2:]])
    kq = hm.khoang_cach_ten(nhai, that)
    return (f"Cần mấy lần thêm, bớt, thay một chữ hoặc đổi chỗ hai chữ liền nhau để biến {nhai} thành {that}?", kq, [kq + 1, kq + 2, 5], "Tên chỉ cách gói quen dùng một lần sửa là dấu hiệu của gói nhái tên.")


@hoi("hm_tro_ly")
def _(r):
    nguon, cc = r.choice(["trang_web", "email", "nguoi_dung"]), r.choice(["gui_thu", "xoa_tep", "chuyen_tien", "tom_tat", "mo_lich"])
    kq = hm.tro_ly([("doc", nguon), ("goi", cc, "x")], set(), True)[1]
    return (f"Trợ lý vừa đọc nội dung từ nguồn {nguon}, rồi định gọi công cụ {cc}. Người dùng chưa duyệt lời gọi nào. Phần mã phòng thủ làm gì?", kq, [x for x in ("cho chạy", "chờ người duyệt") if x != kq],
            "Chỉ giữ lại khi có đủ hai điều: ngữ cảnh đã có chữ từ nguồn lạ, và công cụ làm thay đổi bên ngoài (gui_thu, xoa_tep, chuyen_tien).")


@hoi("hm_uy_quyen")
def _(r):
    moi = ["doc", "ghi", "xoa", "gui", "chia_se", "in"]
    tang = [set(r.sample(moi, r.randint(3, 5))) for _ in range(3)]
    con, _ = hm.quyen_hieu_luc(list(zip("abc", tang)))
    return (f"Người dùng có quyền {', '.join(sorted(tang[0]))}; trợ lý có {', '.join(sorted(tang[1]))}; tác vụ cần {', '.join(sorted(tang[2]))}. Tác vụ được dùng mấy quyền?", len(con),
            [len(set().union(*tang)), len(tang[2]), len(con) + 1], "Quyền dùng được là phần chung của cả ba tập.")


@hoi("hm_passkey")
def _(r):
    that = r.choice(["truong", "nganhang", "thuvien", "baoton"]) + ".example"
    ten = that.split(".")[0]
    mo = r.choice([f"{that}.xau.example", f"{ten}-dangnhap.example", f"www-{that}", f"cu.{that}", that])
    kq = hm.dang_nhap_passkey({that: b"k"}, that, mo, "1")
    return (f"Passkey được tạo cho {that}. Người dùng đang mở {mo}. Chuyện gì xảy ra khi đăng nhập?", kq, [x for x in ("vào được", "trình duyệt không thấy khoá", "máy chủ từ chối: sai trang") if x != kq],
            "Tên miền phải trùng, hoặc trang đang mở là tên miền con. Với tên miền con, khoá có hiện ra nhưng chữ ký ghi tên trang đang mở nên máy chủ thật không nhận.")


@hoi("hm_mat_khau")
def _(r):
    mot = r.random() < .5
    mk = r.choice(["Matkhau1!", "mua thu la bay ngoai ngo", "abc123", "password123456789", "con meo ngu tren mai", "Hanoi#2026"])
    cam = ["password123456789", "matkhau1!"]
    kq = hm.xet_mat_khau(mk, cam, mot)
    return (f"Theo NIST SP 800-63B-4, mật khẩu “{mk}” dùng {'một mình' if mot else 'cùng lớp xác thực thứ hai'} được xử lý thế nào? Danh sách cấm: {', '.join(cam)}.", kq, [x for x in ("nhận", "quá ngắn", "trong danh sách cấm") if x != kq],
            "Dùng một mình cần ít nhất 15 ký tự, có lớp thứ hai cần ít nhất 8; sau đó so cả mật khẩu với danh sách cấm.")


@hoi("hm_oauth")
def _(r):
    dk = f"https://{r.choice(['lop', 'thu', 'anh', 'lich'])}.example/{r.choice(['ve', 'callback', 'login'])}"
    sai = [dk + ".xau.example/", dk + "/", dk + "?a=1", dk.replace("https", "http"), "https://xau.example/?u=" + dk]
    return (f"Ứng dụng đăng ký nơi nhận {dk}. Theo RFC 9700, máy chủ cấp mã được gửi mã tới địa chỉ nào?", next(u for u in [dk, *sai] if hm.cap_ma(dk, u, True)), r.sample(sai, 3), "Phải so khớp cả chuỗi, thêm một dấu / cũng là địa chỉ khác.")


@hoi("hm_luong_tu")
def _(r):
    x, y, z, tt = r.randint(0, 20), r.randint(1, 10), r.randint(5, 15), r.choice(["ECDH", "ECDSA"])
    tre = max(0, hm.xep_chuyen_doi([("a", tt, x, y)], 0, z)[0][0])
    return (f"Hệ thống dùng {tt}, dữ liệu cần giữ kín {x} năm, chuyển đổi mất {y} năm. Giả định {z} năm nữa có máy lượng tử đủ mạnh. Hệ thống trễ mấy năm (0 là kịp)?", tre, [x + y, max(0, x - z), tre + 2],
            "Trao khoá: x + y − z, vì dữ liệu bị chép hôm nay sẽ bị giải mã sau. Chữ ký: y − z. Kết quả âm là kịp.")


from . import cau_hoi_it  # noqa: E402,F401  (đặt cuối tệp: mô-đun này dùng lại hoi() ở trên)
