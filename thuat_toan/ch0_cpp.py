"""
NHẬP MÔN — C++ HIỆN ĐẠI
TC: A Tour of C++, bản 2, Bjarne Stroustrup. EM: Effective Modern C++, Scott Meyers.

Các hàm diễn lại việc trình biên dịch và thư viện C++ làm (suy kiểu, dựng vtable, đếm tham chiếu…) để mô phỏng
từng bước. Chương trình C++17 hoàn chỉnh của mỗi bài nằm ở ma_khac/<khoá>.cpp.
"""

import re

from ._chung import chuoi, day_so, so_nguyen


def _dong(p, ten, mac_dinh, toi_da=12):
    ds = [d.strip() for d in chuoi(p, ten, mac_dinh, 600).splitlines() if d.strip()]
    if not 1 <= len(ds) <= toi_da:
        raise ValueError(f"Cần từ 1 đến {toi_da} dòng.")
    return ds


# ==============================================================================
# ĐỐI TƯỢNG VÀ LỚP
# ==============================================================================

def khoi_tao_int(ngoac, doi_so):
    """int x(…) hoặc int x{…}. Số có dấu chấm là double."""
    if not doi_so:
        return "0" if ngoac == "{" else "khai báo một hàm, không phải biến"
    if len(doi_so) > 1:
        return "lỗi biên dịch: int chỉ nhận một giá trị"
    if "." in doi_so[0] and ngoac == "{":
        return "lỗi biên dịch: { } cấm thu hẹp double thành int"
    return str(int(float(doi_so[0])))          # ( ) lặng lẽ cắt phần lẻ


def khoi_tao_vector(ngoac, doi_so):
    """vector<int> v(…) gọi hàm tạo (số phần tử, giá trị); v{…} là danh sách phần tử."""
    if ngoac == "{":
        if any("." in s for s in doi_so):
            return "lỗi biên dịch: { } cấm thu hẹp double thành int"
        return "[" + ", ".join(doi_so) + "]"
    if not doi_so:
        return "khai báo một hàm, không phải biến"
    if len(doi_so) > 2:
        return "lỗi biên dịch: vector không có hàm tạo nhận từng ấy số"
    so_phan_tu = int(float(doi_so[0]))
    gia_tri = str(int(float(doi_so[1]))) if len(doi_so) == 2 else "0"
    if so_phan_tu < 0:
        return "ném ngoại lệ length_error lúc chạy"
    return "[" + ", ".join([gia_tri] * so_phan_tu) + "]"


def chay_pham_vi(lenh):
    """Tên thường tạo đối tượng, { } mở và đóng phạm vi, throw ném ngoại lệ. Trả về nhật ký tạo và huỷ."""
    pham_vi, nhat_ky = [], []
    for t in lenh:
        if t == "{":
            pham_vi.append([])
        elif t == "}":
            huy_pham_vi(pham_vi.pop(), nhat_ky)
        elif t == "throw":
            nhat_ky.append("throw")
            while pham_vi:                     # tháo ngăn xếp: đóng từng phạm vi từ trong ra ngoài
                huy_pham_vi(pham_vi.pop(), nhat_ky)
            break
        else:
            pham_vi[-1].append(t)
            nhat_ky.append("tạo " + t)
    return nhat_ky


def huy_pham_vi(doi_tuong, nhat_ky):
    """Ra khỏi phạm vi: hàm huỷ chạy ngược thứ tự tạo."""
    while doi_tuong:
        nhat_ky.append("huỷ " + doi_tuong.pop())


def lap_vtable(lop_cha, lop_con):
    """Mỗi hàm ảo của lớp cha chiếm một ô. Lớp con chỉ thay được ô có chữ ký giống hệt."""
    vtable = {}
    for ao, chu_ky in lop_cha:
        if ao:
            vtable[chu_ky] = "Base"
    for _, chu_ky in lop_con:
        if chu_ky in vtable:
            vtable[chu_ky] = "Derived"
    return vtable


def _doc_ngoac(d):
    m = re.fullmatch(r"(int|vector)\s*([({])([-\d.,\s]*)([)}])", d)
    so = [t.strip() for t in m[3].split(",")] if m and m[3].strip() else []
    if not m or m[2] + m[4] not in ("()", "{}") or not all(re.fullmatch(r"-?\d{1,4}(\.\d{1,4})?", t) for t in so):
        raise ValueError(f"Dòng '{d}' sai. Ví dụ: vector(10, 20) hoặc int{{7.9}}")
    if m[1] == "vector" and m[2] == "(" and so and float(so[0]) > 40:
        raise ValueError("vector có tối đa 40 phần tử.")
    return m[1], m[2], [str(int(t)) if "." not in t else t for t in so]


def _chay_khoi_tao(p):
    hang = []
    for d in _dong(p, "dong", "vector(10, 20)\nvector{10, 20}\nint(7.9)\nint{7.9}\nint()\nint{}"):
        kieu, ngoac, so = _doc_ngoac(d)
        hang.append([d, (khoi_tao_int if kieu == "int" else khoi_tao_vector)(ngoac, so)])
    return {"so_luong": sum(re.match(r"[-\d\[]", h[1]) is not None for h in hang), "cong_thuc": f"Số dòng tạo được biến trên {len(hang)} dòng",
            "bang": {"cot": ["Dòng khai báo", "Kết quả"], "hang": hang}}


def _chay_raii(p):
    lenh = chuoi(p, "lenh", "{ a b { c } d throw e }", 300).split()
    sau = 0
    for i, t in enumerate(lenh):
        sau += (t == "{") - (t == "}")
        if not (t in "{}" or t.isidentifier()) or sau < 0 or (sau == 0 and i < len(lenh) - 1):
            raise ValueError("Cả chương trình phải nằm trong một cặp { }, ví dụ: { a { b } c }")
    if sau or not 2 <= len(lenh) <= 60:
        raise ValueError("Cả chương trình phải nằm trong một cặp { }, ví dụ: { a { b } c }")
    nhat_ky = chay_pham_vi(lenh)
    return {"so_luong": sum(d.startswith("huỷ") for d in nhat_ky), "cong_thuc": f"Số đối tượng đã huỷ, trên {sum(d.startswith('tạo') for d in nhat_ky)} đối tượng đã tạo", "ket_qua": nhat_ky}


def _doc_ham(p, ten, mac_dinh):
    ds = []
    for d in _dong(p, ten, mac_dinh):
        m = re.fullmatch(r"(virtual\s+)?(\w+)\s*\(([\w\s,*&:]*)\)\s*(const)?\s*(&&|&)?", d)
        if not m:
            raise ValueError(f"Hàm '{d}' sai. Ví dụ: virtual mf1(int) const")
        ds.append((bool(m[1]), " ".join(x for x in (f"{m[2]}({' '.join(m[3].split())})", m[4], m[5]) if x)))
    if len({c for _, c in ds}) < len(ds):
        raise ValueError("Một lớp không được khai báo hai hàm giống hệt nhau.")
    return ds


def _chay_vtable(p):
    cha = _doc_ham(p, "cha", "virtual mf1() const\nvirtual mf2(int)\nvirtual mf3() &\nmf4() const")
    con = _doc_ham(p, "con", "virtual mf1()\nvirtual mf2(unsigned int)\nvirtual mf3() &&\nmf4() const")
    vt = lap_vtable(cha, con)
    return {"so_luong": sum(c in vt for _, c in con), "cong_thuc": f"Số hàm của Derived thật sự ghi đè, trên {len(con)} hàm",
            "ket_qua": [f"{c} → {lop}::{c.split('(')[0]}" for c, lop in vt.items()],
            "bang": {"cot": ["Hàm trong Derived", "Ghi đè hàm của Base", "Nếu thêm override"], "hang": [[c, "có" if c in vt else "không", "biên dịch được" if c in vt else "báo lỗi"] for _, c in con]}}


# ==============================================================================
# TEMPLATE VÀ SUY KIỂU
# ==============================================================================

def in_tung_doi_so(kieu, cac_ban):
    """print(head, tail...): in phần tử đầu rồi gọi lại print với phần còn lại."""
    ten = "print<" + ", ".join(kieu) + ">" if kieu else "print()"
    if ten not in cac_ban:
        cac_ban.append(ten)            # lần đầu gặp bộ kiểu này: trình biên dịch sinh một hàm mới
    if not kieu:
        return 1
    return 1 + in_tung_doi_so(kieu[1:], cac_ban)


def gop_tham_chieu(a, b):
    """Tham chiếu tới tham chiếu: chỉ && với && mới còn &&."""
    return "&&" if a == b == "&&" else "&"


def suy_kieu(dang, kieu, la_lvalue):
    """f(expr) với template<typename T> void f(dạng param). Trả về (T, kiểu của param)."""
    goc = kieu.removesuffix("&")                      # bước đầu luôn bỏ phần tham chiếu của expr
    khong_const = goc.removeprefix("const ")
    if dang == "T":                                   # truyền giá trị: param là bản sao nên bỏ cả const
        return khong_const, khong_const
    if dang == "const T&":
        return khong_const, "const " + khong_const + "&"
    if dang == "T&":
        if not la_lvalue and goc == khong_const:
            return goc, "lỗi: T& không nhận giá trị tạm"
        return goc, goc + "&"
    if la_lvalue:                                     # T&& với lvalue: T là tham chiếu
        return goc + "&", goc + gop_tham_chieu("&", "&&")
    return goc, goc + "&&"


def chuyen_qua_cac_lop(la_lvalue, cac_lop):
    """Đối số đi qua nhiều hàm template<typename T> void f(T&& x). Trả về hàm tạo được gọi ở cuối."""
    for cach in cac_lop:
        ref = "&" if la_lvalue else ""                # T là Widget& hoặc Widget
        if cach == "forward":
            la_lvalue = gop_tham_chieu(ref or "&&", "&&") == "&"
        elif cach == "move":
            la_lvalue = False
        else:
            la_lvalue = True                          # x có tên nên bản thân x là lvalue
    return "copy" if la_lvalue else "move"


_KIEU_MAU = (("x", "int", True), ("cx", "const int", True), ("rx", "const int&", True), ("27", "int", False))


def _chay_variadic(p):
    cac_ban, hang = [], []
    for d in _dong(p, "goi", 'first: 1 2.2 hello\nsecond: 0.2 yuck 0 1 2\n7 8', 8):
        gt = d.split()
        if len(gt) > 10:
            raise ValueError("Mỗi lời gọi có tối đa 10 đối số.")
        kieu = ["int" if re.fullmatch(r"-?\d+", t) else "double" if re.fullmatch(r"-?\d+\.\d+", t) else "string" for t in gt]
        truoc = len(cac_ban)
        hang.append([f"print({', '.join(gt)})", in_tung_doi_so(kieu, cac_ban), len(cac_ban) - truoc])
    return {"so_luong": len(cac_ban), "cong_thuc": "Số phiên bản print mà trình biên dịch phải sinh ra", "ket_qua": cac_ban,
            "bang": {"cot": ["Lời gọi", "Số lần gọi print", "Số phiên bản mới"], "hang": hang}}


def _chay_suy_kieu(p):
    dang = " ".join(chuoi(p, "dang", "T&&", 20).split())
    if dang not in ("T", "T&", "const T&", "T&&"):
        raise ValueError("Dạng tham số phải là một trong: T, T&, const T&, T&&")
    hang = [[f"f({ten})", kieu, "lvalue" if lv else "rvalue", *suy_kieu(dang, kieu, lv)] for ten, kieu, lv in _KIEU_MAU]
    return {"so_luong": len({h[4] for h in hang}), "cong_thuc": "Số kiểu khác nhau của param sau khi suy",
            "bang": {"cot": ["Lời gọi", "Kiểu của đối số", "Loại giá trị", "T", "Kiểu của param"], "hang": hang}}


def _chay_forward(p):
    lop = chuoi(p, "cac_lop", "forward forward khong", 200).split()
    if not 1 <= len(lop) <= 12 or not set(lop) <= {"forward", "khong", "move"}:
        raise ValueError("Mỗi lớp hàm ghi một từ: forward, move hoặc khong (truyền thẳng tên biến).")
    hang = [[ten, *(chuyen_qua_cac_lop(lv, lop[:k]) for k in range(1, len(lop) + 1))] for ten, lv in (("w", True), ("std::move(w)", False))]
    return {"so_luong": sum(h[-1] == "move" for h in hang), "cong_thuc": "Số cách gọi tới cuối vẫn được di chuyển, trên 2 cách",
            "bang": {"cot": ["Đối số ban đầu", *(f"{i}. {t}" for i, t in enumerate(lop, 1))], "hang": hang}}


# ==============================================================================
# QUẢN LÝ TÀI NGUYÊN
# ==============================================================================

def day_vao_vector(n, move_noexcept):
    """push_back n lần: vector đầy thì xin chỗ gấp đôi rồi chuyển mọi phần tử cũ sang. Trả về (số copy, số move)."""
    so_phan_tu, suc_chua, copy, move = 0, 0, 0, 0
    for _ in range(n):
        if so_phan_tu == suc_chua:
            suc_chua = max(1, 2 * suc_chua)
            if move_noexcept:
                move += so_phan_tu
            else:
                copy += so_phan_tu     # move có thể ném lỗi giữa chừng nên vector chọn cách an toàn
        copy += 1                      # phần tử mới được chép vào chỗ trống
        so_phan_tu += 1
    return copy, move


def chay_unique(lenh):
    """p=new, q=move(p), p=null. Mỗi đối tượng chỉ có một con trỏ giữ. Trả về (con trỏ, nhật ký)."""
    giu, nhat_ky, so = {}, [], 0
    for ten, viec, nguon in lenh:
        moi = None
        if viec == "new":
            so += 1
            moi = f"#{so}"
        elif viec == "move":
            moi, giu[nguon] = giu.get(nguon), None      # nguồn thành null
        elif viec == "copy":
            nhat_ky.append(f"{ten} = {nguon}: lỗi biên dịch, unique_ptr không chép được")
            continue
        cu = giu.get(ten)
        giu[ten] = moi
        nhat_ky.append(f"{ten} giữ {moi or 'null'}" + (f", xoá {cu}" if cu else ""))
    return giu, nhat_ky


def chay_shared(lenh):
    """Bộ đếm của đối tượng tăng khi chép con trỏ, giảm khi con trỏ rời đi; về 0 thì đối tượng bị huỷ."""
    giu, dem, nhat_ky = {}, {}, []
    for ten, viec, nguon in lenh:
        if viec == "new":
            moi = f"#{len(dem) + 1}"
            dem[moi] = 1
        elif viec == "null":
            moi = None
        elif viec == "move":
            moi, giu[nguon] = giu[nguon], None          # chỉ đổi chủ, bộ đếm không đổi
        else:                                           # copy, weak, lock
            moi = giu[nguon] if dem.get(giu[nguon]) else None
            if moi and viec != "weak":
                dem[moi] += 1
        cu = giu.get(ten)
        giu[ten] = moi
        if cu and not ten.startswith("w"):              # con trỏ yếu không tính vào bộ đếm
            dem[cu] -= 1
        nhat_ky.append((ten, moi, dict(dem)))
    return giu, dem, nhat_ky


_LENH = re.compile(r"(\w+)=(?:(new|null)|(move|weak|lock)\((\w+)\)|(\w+))")


def _doc_con_tro(p, mac_dinh, cho_phep):
    ds, co = [], set()
    for t in chuoi(p, "lenh", mac_dinh, 300).split():
        m = _LENH.fullmatch(t)
        viec = m and (m[2] or m[3] or "copy")
        nguon = m and (m[4] or (m[5] if viec == "copy" else None))
        if not m or viec not in cho_phep or (nguon and nguon not in co) or (nguon == m[1] and viec != "copy"):
            raise ValueError(f"Lệnh '{t}' sai. Ví dụ: p=new q=p r=move(q) p=null, con trỏ nguồn phải được tạo trước.")
        if "weak" in cho_phep and (m[1][0] == "w") != (viec == "weak" or (viec == "null" and m[1] in co and m[1][0] == "w")):
            raise ValueError("Con trỏ yếu đặt tên bắt đầu bằng w và tạo bằng weak(...), ví dụ: w=weak(p)")
        if "weak" in cho_phep and nguon and (nguon[0] == "w") != (viec == "lock"):
            raise ValueError("Chỉ con trỏ yếu mới dùng lock(...), ví dụ: s=lock(w)")
        co.add(m[1])
        ds.append((m[1], viec, nguon))
    if not 1 <= len(ds) <= 30:
        raise ValueError("Cần từ 1 đến 30 lệnh.")
    return ds


def _chay_move(p):
    n = so_nguyen(p, "n", 10, 1, 500)
    hang = [[ten, *day_vao_vector(n, c)] for ten, c in (("move có noexcept", True), ("move không có noexcept", False))]
    return {"so_luong": hang[1][1] - hang[0][1], "cong_thuc": f"Số lần chép tránh được nhờ noexcept khi push_back {n} phần tử",
            "bang": {"cot": ["Lớp Widget", "Số lần copy", "Số lần move"], "hang": hang}}


def _chay_unique(p):
    giu, nhat_ky = chay_unique(_doc_con_tro(p, "p=new q=p q=move(p) p=new q=move(p)", {"new", "null", "move", "copy"}))
    con = [(t, d) for t, d in giu.items() if d]
    return {"so_luong": len(con), "cong_thuc": "Số đối tượng còn sống trước khi ra khỏi phạm vi",
            "ket_qua": nhat_ky + [f"Ra khỏi phạm vi: {t} xoá {d}" for t, d in reversed(con)]}


def _chay_shared(p):
    giu, dem, nhat_ky = chay_shared(_doc_con_tro(p, "p=new q=p r=move(q) w=weak(p) p=null s=lock(w) r=null s=null t=lock(w)", {"new", "null", "move", "copy", "weak", "lock"}))
    lenh = chuoi(p, "lenh", "p=new q=p r=move(q) w=weak(p) p=null s=lock(w) r=null s=null t=lock(w)", 300).split()
    return {"so_luong": sum(v == 0 for v in dem.values()), "cong_thuc": f"Số đối tượng đã bị huỷ trên {len(dem)} đối tượng",
            "bang": {"cot": ["Lệnh", "Con trỏ trỏ tới", "Bộ đếm sau lệnh"], "hang": [[l, moi or "null", " ".join(f"{k}:{v}" for k, v in d.items())] for l, (_, moi, d) in zip(lenh, nhat_ky)]}}


# ==============================================================================
# LAMBDA, THƯ VIỆN CHUẨN, LUỒNG
# ==============================================================================

def loc_bang_lambda(a, uoc, uoc_moi, cach_bat):
    """auto f = [uoc] hoặc [&uoc](int x) { return x % uoc == 0; }; rồi uoc đổi giá trị trước khi f được gọi."""
    bo_nho = {"uoc": uoc}
    if cach_bat == "=":
        bao_dong = {"uoc": bo_nho["uoc"]}      # chép giá trị ngay lúc tạo lambda
    else:
        bao_dong = bo_nho                      # chỉ giữ tham chiếu tới biến gốc
    bo_nho["uoc"] = uoc_moi
    return [x for x in a if x % bao_dong["uoc"] == 0]


def unique_copy(a):
    """Chỉ bỏ phần tử giống phần tử đứng ngay trước nó."""
    ra = []
    i = 0
    while i != len(a):                         # i là iterator, len(a) là end()
        if i == 0 or a[i] != a[i - 1]:
            ra.append(a[i])                    # back_inserter: thêm vào cuối
        i += 1
    return ra


def dem_hai_luong(lich, nguyen_tu):
    """Hai luồng cùng chạy ++dem. Mỗi ++ gồm đọc, cộng, ghi; lich cho biết luồng nào chạy bước kế tiếp."""
    dem, thanh_ghi, buoc = 0, [0, 0], [0, 0]
    for luong in lich:
        if nguyen_tu:
            dem += 1                           # atomic: ba bước không thể bị chen ngang
        elif buoc[luong] % 3 == 0:
            thanh_ghi[luong] = dem
        elif buoc[luong] % 3 == 1:
            thanh_ghi[luong] += 1
        else:
            dem = thanh_ghi[luong]
        buoc[luong] += 1
    return dem


def _chay_lambda(p):
    a = day_so(p, "a", "5 7 10 14 35", toi_da=60, toi_thieu=1)
    uoc, moi = so_nguyen(p, "uoc", 5, 1, 1000), so_nguyen(p, "uoc_moi", 7, 1, 1000)
    kq = {c: loc_bang_lambda(a, uoc, moi, c) for c in "=&"}
    return {"so_luong": len(kq["&"]), "cong_thuc": f"Số phần tử qua được bộ lọc bắt theo tham chiếu, sau khi uoc đổi từ {uoc} thành {moi}",
            "bang": {"cot": ["Cách bắt biến", "Phần tử qua bộ lọc"], "hang": [["[uoc] theo giá trị", " ".join(map(str, kq["="]))], ["[&uoc] theo tham chiếu", " ".join(map(str, kq["&"]))]]}}


def _chay_stl(p):
    a = day_so(p, "a", "3 1 3 3 2 1 2", toi_da=100, toi_thieu=1)
    kq = [["chỉ unique_copy", unique_copy(a)], ["sort rồi unique_copy", unique_copy(sorted(a))]]
    return {"so_luong": len(kq[1][1]), "cong_thuc": "Số giá trị khác nhau", "bang": {"cot": ["Cách làm", "Kết quả"], "hang": [[t, " ".join(map(str, x))] for t, x in kq]}}


def _chay_luong(p):
    lich = day_so(p, "lich", "1 2 1 2 1 2", toi_da=60, toi_thieu=1)
    if not set(lich) <= {1, 2} or lich.count(1) % 3 or lich.count(2) % 3:
        raise ValueError("Lịch chỉ gồm số 1 và 2; mỗi luồng cần đủ 3 bước cho một lần ++, ví dụ: 1 2 1 2 1 2")
    thu_tu, da = [], [0, 0]
    for x in lich:                             # atomic: cả lần ++ xảy ra tại bước cuối của nó
        da[x - 1] += 1
        if da[x - 1] % 3 == 0:
            thu_tu.append(x - 1)
    kq = dem_hai_luong([x - 1 for x in lich], False)
    return {"so_luong": kq, "cong_thuc": f"Giá trị cuối của biến thường sau {len(lich) // 3} lần ++",
            "bang": {"cot": ["Kiểu của biến đếm", "Giá trị cuối"], "hang": [["int", kq], ["std::atomic<int>", dem_hai_luong(thu_tu, True)]]}}


_DT, _TP, _TN, _LB = "Đối tượng và lớp", "Template và suy kiểu", "Quản lý tài nguyên", "Lambda, thư viện chuẩn, luồng"

DANH_MUC = {
    "cpp_khoi_tao": ("Khởi tạo bằng ( ) và { }", _DT, "TC Chương 1, EM Mục 7", [("dong", "Mỗi dòng một khai báo", "vector(10, 20)\nvector{10, 20}\nint(7.9)\nint{7.9}\nint()\nint{}")], _chay_khoi_tao),
    "cpp_raii":     ("RAII: hàm huỷ chạy khi ra khỏi phạm vi", _DT, "TC Chương 3–5", [("lenh", "Chương trình: tên đối tượng, { }, throw", "{ a b { c } d throw e }")], _chay_raii),
    "cpp_vtable":   ("Hàm ảo, vtable và override", _DT, "TC Chương 4, EM Mục 12", [("cha", "Các hàm của lớp Base", "virtual mf1() const\nvirtual mf2(int)\nvirtual mf3() &\nmf4() const"), ("con", "Các hàm của lớp Derived", "virtual mf1()\nvirtual mf2(unsigned int)\nvirtual mf3() &&\nmf4() const")], _chay_vtable),
    "cpp_variadic": ("Template và gói tham số", _TP, "TC Chương 6–7", [("goi", "Mỗi dòng một lời gọi print", "first: 1 2.2 hello\nsecond: 0.2 yuck 0 1 2\n7 8")], _chay_variadic),
    "cpp_suy_kieu": ("Suy kiểu cho template và auto", _TP, "EM Mục 1–2", [("dang", "Dạng tham số: T, T&, const T& hoặc T&&", "T&&")], _chay_suy_kieu),
    "cpp_forward":  ("Gộp tham chiếu và std::forward", _TP, "EM Mục 23, Mục 28", [("cac_lop", "Mỗi lớp hàm: forward, move hoặc khong", "forward forward khong")], _chay_forward),
    "cpp_move":     ("Di chuyển thay cho sao chép", _TN, "TC Chương 5, EM Mục 14", [("n", "Số lần push_back", 10)], _chay_move),
    "cpp_unique":   ("unique_ptr: mỗi đối tượng một chủ", _TN, "TC Chương 13, EM Mục 18", [("lenh", "Các lệnh: p=new q=move(p) q=p p=null", "p=new q=p q=move(p) p=new q=move(p)")], _chay_unique),
    "cpp_shared":   ("shared_ptr, weak_ptr và bộ đếm", _TN, "EM Mục 19–20", [("lenh", "Các lệnh: new, null, chép, move, weak, lock", "p=new q=p r=move(q) w=weak(p) p=null s=lock(w) r=null s=null t=lock(w)")], _chay_shared),
    "cpp_lambda":   ("Lambda: bắt biến theo giá trị hay tham chiếu", _LB, "TC Chương 6, EM Mục 31", [("a", "Dãy số cần lọc", "5 7 10 14 35"), ("uoc", "uoc lúc tạo lambda", 5), ("uoc_moi", "uoc lúc gọi lambda", 7)], _chay_lambda),
    "cpp_stl":      ("Iterator và thuật toán của thư viện chuẩn", _LB, "TC Chương 12", [("a", "Dãy số", "3 1 3 3 2 1 2")], _chay_stl),
    "cpp_luong":    ("Luồng, tranh chấp dữ liệu và atomic", _LB, "TC Chương 15, EM Mục 40", [("lich", "Luồng chạy ở từng bước (1 hoặc 2)", "1 2 1 2 1 2")], _chay_luong),
}
