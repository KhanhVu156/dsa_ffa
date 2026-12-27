"""
CƠ SỞ DỮ LIỆU VÀ SQL [PG: tài liệu PostgreSQL 19; SQ: tài liệu SQLite; UL: Use The Index, Luke]

Mỗi bài cài lại một phép của SQL bằng Python để xem được từng bước, rồi chạy câu SQL tương ứng trên SQLite trong bộ nhớ để so.
Câu SQL đều do trang này viết; dữ liệu người học nhập chỉ đi vào qua tham số ?.
"""

import sqlite3
from bisect import bisect_left, bisect_right, insort

from ._chung import so_nguyen
from .dich import mau, them, them_nhieu
from .hacking import _cac_dong, _cot


# ==============================================================================
# TRUY VẤN
# ==============================================================================

def truy_van(bang, lop, nguong, gioi_han):
    """SELECT ten, diem FROM bang WHERE lop = ? AND diem >= ? ORDER BY diem DESC, ten LIMIT ?"""
    con = []
    for dong in bang:                             # FROM
        ten, lop_nay, diem = dong
        if diem is None:                          # NULL >= số không phải là đúng
            continue
        if lop_nay == lop and diem >= nguong:     # WHERE
            con.append((ten, diem))               # SELECT
    con.sort(key=lambda d: (-d[1], d[0]))         # ORDER BY
    return con[:gioi_han]                         # LIMIT


def khong(a):
    return None if a is None else not a


def va(a, b):
    if a is False or b is False:                  # một vế sai là đủ sai
        return False
    return None if a is None or b is None else True


def bang_nhau(a, b):
    return None if a is None or b is None else a == b


def khong_trong(x, ds):
    """x NOT IN (ds) nghĩa là x <> ds[0] AND x <> ds[1] AND …"""
    kq = True
    for y in ds:
        kq = va(kq, khong(bang_nhau(x, y)))
    return kq


def loc_khong_trong(cot, ds):
    giu = []
    for x in cot:
        if khong_trong(x, ds) is True:            # WHERE bỏ cả dòng sai lẫn dòng không biết
            giu.append(x)
    return giu


def nhom_theo(bang, nguong):
    """SELECT lop, COUNT(*), COUNT(diem), AVG(diem) FROM bang GROUP BY lop HAVING AVG(diem) >= ?"""
    nhom = {}
    for ten, lop, diem in bang:
        o = nhom.setdefault(lop, [0, 0, 0])
        o[0] += 1                                 # COUNT(*) đếm mọi dòng
        if diem is not None:                      # COUNT(diem), AVG(diem) bỏ qua NULL
            o[1] += 1
            o[2] += diem
    kq = []
    for lop, (so_dong, so_diem, tong) in sorted(nhom.items()):
        tb = tong / so_diem if so_diem else None
        if tb is not None and tb >= nguong:       # HAVING chạy sau khi gom nhóm
            kq.append((lop, so_dong, so_diem, tb))
    return kq


def noi_long_nhau(a, b, trai):
    """Hai vòng lặp: xét mọi cặp dòng. trai: giữ cả dòng của a không có đôi (LEFT JOIN)."""
    kq, so_sanh = [], 0
    for ten, ma in a:
        co_doi = False
        for ma_b, mo_ta in b:
            so_sanh += 1
            if ma is not None and ma == ma_b:
                kq.append((ten, mo_ta))
                co_doi = True
        if trai and not co_doi:
            kq.append((ten, None))
    return kq, so_sanh


def noi_bam(a, b, trai):
    """Đọc b một lần để dựng bảng băm, rồi đọc a một lần để tra."""
    tra = {}
    for ma_b, mo_ta in b:
        tra.setdefault(ma_b, []).append(mo_ta)
    kq = []
    for ten, ma in a:
        doi = tra.get(ma, []) if ma is not None else []
        for mo_ta in doi:
            kq.append((ten, mo_ta))
        if trai and not doi:
            kq.append((ten, None))
    return kq, len(a) + len(b)


def cua_so(bang):
    """OVER (PARTITION BY lop ORDER BY diem DESC): số thứ tự, hạng, hạng liền, tổng dồn."""
    kq = []
    lop_cu = diem_cu = None
    for ten, lop, diem in sorted(bang, key=lambda d: (d[1], -d[2], d[0])):
        if lop != lop_cu:                         # sang nhóm mới thì đếm lại từ đầu
            stt = hang = hang_lien = 0
            lop_cu, diem_cu = lop, None
        stt += 1
        if diem != diem_cu:
            hang, hang_lien, diem_cu = stt, hang_lien + 1, diem
        tong = sum(d for _, l, d in bang if l == lop and d >= diem)   # khung mặc định lấy cả các dòng bằng điểm
        kq.append((lop, ten, diem, stt, hang, hang_lien, tong))
    return kq


def de_quy(quan_ly, goc):
    """WITH RECURSIVE: bắt đầu từ goc, mỗi vòng thêm cấp dưới trực tiếp của những người vừa thêm."""
    kq, moi, cap = [(goc, 0)], [goc], 0
    da_co = {goc}
    while moi:
        cap += 1
        them_vao = []
        for nguoi, sep in quan_ly:
            if sep in moi and nguoi not in da_co:       # không có chốt này thì dữ liệu vòng tròn chạy mãi
                da_co.add(nguoi)
                them_vao.append(nguoi)
        kq += [(n, cap) for n in them_vao]
        moi = them_vao
    return kq


# ==============================================================================
# THIẾT KẾ BẢNG
# ==============================================================================

def bao_dong(tap, phu_thuoc):
    """Mọi cột suy ra được từ các cột trong tap. phu_thuoc: [(vế trái, vế phải)], mỗi vế là tập cột."""
    dong = set(tap)
    doi = True
    while doi:
        doi = False
        for trai, phai in phu_thuoc:
            if trai <= dong and not phai <= dong:
                dong |= phai
                doi = True
    return dong


def tim_khoa(cot, phu_thuoc):
    """Các khoá: tập cột nhỏ nhất suy ra được mọi cột."""
    khoa = []
    for bit in sorted(range(1, 1 << len(cot)), key=int.bit_count):
        tap = {c for i, c in enumerate(cot) if bit >> i & 1}
        if any(k <= tap for k in khoa):           # đã chứa một khoá nhỏ hơn
            continue
        if bao_dong(tap, phu_thuoc) == set(cot):
            khoa.append(tap)
    return khoa


def vi_pham(cot, phu_thuoc):
    """Phụ thuộc vi phạm BCNF: vế trái không xác định được cả dòng."""
    loi = []
    for trai, phai in phu_thuoc:
        if not phai <= trai and bao_dong(trai, phu_thuoc) != set(cot):
            loi.append((trai, phai))
    return loi


# ==============================================================================
# CHỈ MỤC
# ==============================================================================

def chen_b(nut, k, suc):
    """Chèn k vào cây B+. Trả về None, hoặc (khoá đưa lên, nút phải) khi nút bị tách."""
    if "con" not in nut:                          # nút lá
        insort(nut["khoa"], k)
        if len(nut["khoa"]) <= suc:
            return None
        g = len(nut["khoa"]) // 2
        phai = {"khoa": nut["khoa"][g:]}
        nut["khoa"] = nut["khoa"][:g]
        return phai["khoa"][0], phai
    i = bisect_right(nut["khoa"], k)
    tach = chen_b(nut["con"][i], k, suc)
    if tach is None:
        return None
    nut["khoa"].insert(i, tach[0])
    nut["con"].insert(i + 1, tach[1])
    if len(nut["khoa"]) <= suc:
        return None
    g = len(nut["khoa"]) // 2
    len_tren = nut["khoa"][g]
    phai = {"khoa": nut["khoa"][g + 1:], "con": nut["con"][g + 1:]}
    nut["khoa"], nut["con"] = nut["khoa"][:g], nut["con"][:g + 1]
    return len_tren, phai


def dung_cay(ds, suc):
    goc = {"khoa": []}
    for k in ds:
        tach = chen_b(goc, k, suc)
        if tach:                                  # gốc bị tách: cây cao thêm một tầng
            goc = {"khoa": [tach[0]], "con": [goc, tach[1]]}
    return goc


def tim_b(goc, k):
    """(có k không, số nút phải đọc)"""
    nut, doc = goc, 1
    while "con" in nut:
        nut = nut["con"][bisect_right(nut["khoa"], k)]
        doc += 1
    return k in nut["khoa"], doc


def quet_chi_muc(chi_muc, lop, diem):
    """chi_muc: danh sách (lop, diem, ten) đã sắp. Trả về (số mục phải đọc, các tên). None là không lọc cột đó."""
    if lop is None:                               # thiếu cột đứng đầu: đọc cả chỉ mục
        dau, cuoi = 0, len(chi_muc)
    elif diem is None:
        dau = bisect_left(chi_muc, (lop,))
        cuoi = bisect_left(chi_muc, (lop + "\0",))
    else:
        dau = bisect_left(chi_muc, (lop, diem))
        cuoi = bisect_left(chi_muc, (lop, diem, "\U0010ffff"))
    kq = []
    for l, d, ten in chi_muc[dau:cuoi]:
        if diem is None or d == diem:
            kq.append(ten)
    return cuoi - dau, kq


# ==============================================================================
# GIAO DỊCH
# ==============================================================================

def phuc_hoi(dia, nhat_ky):
    """nhat_ky: (giao dịch, 'ghi', tên, cũ, mới) hoặc (giao dịch, 'commit'). dia: giá trị còn trên đĩa lúc mất điện."""
    xong = {muc[0] for muc in nhat_ky if muc[1] == "commit"}
    for muc in nhat_ky:                           # làm lại theo đúng thứ tự
        if muc[1] == "ghi":
            dia[muc[2]] = muc[4]
    for muc in reversed(nhat_ky):                 # gỡ những gì chưa commit, từ cuối về đầu
        if muc[1] == "ghi" and muc[0] not in xong:
            dia[muc[2]] = muc[3]
    return dia


def chay_lich(lich, dau, lap_lai):
    """lich: [(giao dịch, việc, …)]. lap_lai: REPEATABLE READ (chụp một lần); không thì READ COMMITTED (chụp ở mỗi câu lệnh)."""
    ban = {ten: [(0, gt)] for ten, gt in dau.items()}     # mỗi ô giữ nhiều phiên bản: (lúc commit, giá trị)
    chup, rieng, vua_doc, kq = {}, {}, {}, []
    for luc, (gd, viec, *doi_so) in enumerate(lich, 1):
        if gd not in chup or not lap_lai:
            chup[gd] = luc
        o = rieng.setdefault(gd, {})
        if viec == "doc":
            ten = doi_so[0]
            cu = [gt for t, gt in ban[ten] if t <= chup[gd]][-1]
            vua_doc[gd, ten] = o.get(ten, cu)
            kq.append(vua_doc[gd, ten])
        elif viec == "cong":                      # chương trình tự cộng vào số vừa đọc rồi ghi đè
            ten, them_vao = doi_so
            o[ten] = vua_doc[gd, ten] + them_vao
            kq.append(o[ten])
        elif lap_lai and any(ban[ten][-1][0] > chup[gd] for ten in o):
            kq.append("huỷ")                      # ô này đã bị giao dịch khác sửa sau lúc chụp
        else:
            for ten, gt in o.items():
                ban[ten].append((luc, gt))
            kq.append("commit")
    return kq, {ten: b[-1][1] for ten, b in ban.items()}


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

def _bang(cot, hang):
    return {"cot": cot, "hang": [["NULL" if o is None else o for o in h] for h in hang]}


def _sqlite(bang, cau, tham=()):
    """bang: {"ten(cot, …)": [dòng]}. Chạy một câu SQL trên SQLite trong bộ nhớ."""
    db = sqlite3.connect(":memory:")
    try:
        for dinh_nghia, dong in bang.items():
            db.execute("CREATE TABLE " + dinh_nghia)
            ten, so = dinh_nghia.split("(")[0], dinh_nghia.count(",") + 1
            db.executemany(f"INSERT INTO {ten} VALUES ({', '.join('?' * so)})", dong)
        return db.execute(cau, tham).fetchall()
    finally:
        db.close()


_KHOP = them("SQLite trả về đúng kết quả này.", "SQLite returns exactly this result.")
_LECH = them("SQLite trả về kết quả khác.", "SQLite returns a different result.")


def _doi_chieu(a, b):
    return _KHOP if [tuple(x) for x in a] == [tuple(x) for x in b] else _LECH


def _gia(s):
    if s.upper() == "NULL":
        return None
    try:
        v = float(s)
    except ValueError:
        raise ValueError(f"'{s}' phải là một số hoặc NULL.")
    if not abs(v) < 1e9:
        raise ValueError(f"'{s}' phải là một số hoặc NULL.")
    return int(v) if v == int(v) else v


mau("'{1}' phải là một số hoặc NULL.", "'{1}' must be a number or NULL.")
_SV = "An CNTT 8.5\nBinh CNTT 6\nChi DTVT 9\nDung DTVT NULL\nHa CNTT 8.5\nKhoa DTVT 7\nLan ATTT NULL"


def _doc_sv(p, du=False):
    bang = []
    for d in _cac_dong(p, "bang", _SV.replace("NULL", "5") if du else _SV):
        ten, lop, diem = _cot(d, 3, "An CNTT 8.5")
        diem = _gia(diem)
        if du and diem is None:
            raise ValueError("Bài này cần mọi dòng có điểm.")
        bang.append((ten, lop, diem))
    if not bang:
        raise ValueError("Bảng cần ít nhất một dòng.")
    return bang


def _chay_chon(p):
    bang, lop = _doc_sv(p), str(p.get("lop", "CNTT")).strip()[:20]
    nguong, gh = so_nguyen(p, "nguong", 6, -1000, 1000), so_nguyen(p, "gioi_han", 2, 0, 100)
    kq = truy_van(bang, lop, nguong, gh)
    cau = "SELECT ten, diem FROM sv WHERE lop = ? AND diem >= ? ORDER BY diem DESC, ten LIMIT ?"
    return {"so_luong": len(kq), "cong_thuc": "Số dòng câu SELECT trả về", "bang": _bang(["ten", "diem"], kq), "ket_qua": [cau.replace("?", f"'{lop}'", 1).replace("?", str(nguong), 1).replace("?", str(gh), 1)],
            "ghi_chu": _doi_chieu(_sqlite({"sv(ten, lop, diem)": bang}, cau, (lop, nguong, gh)), kq)}


def _chay_null(p):
    cot = [_gia(x) for x in str(p.get("cot", "1 2 3 NULL")).split()[:30]]
    ds = [_gia(x) for x in str(p.get("ds", "2 NULL")).split()[:30]]
    if not cot or not ds:
        raise ValueError("Cần ít nhất một giá trị ở mỗi ô.")
    kq = loc_khong_trong(cot, ds)
    viet = {True: "TRUE", False: "FALSE", None: "NULL"}
    cau = f"SELECT x FROM t WHERE x NOT IN ({', '.join('?' * len(ds))})"
    thieu = [y for y in ds if y is not None]
    return {"so_luong": len(kq), "cong_thuc": "Số dòng qua được WHERE x NOT IN (…)",
            "bang": _bang(["x", "x NOT IN (…)", "Có trong kết quả", "Khi bỏ NULL khỏi danh sách"],
                          [(x, viet[khong_trong(x, ds)], "có" if khong_trong(x, ds) else "không", "có" if khong_trong(x, thieu) else "không") for x in cot]),
            "ghi_chu": _doi_chieu(_sqlite({"t(x)": [(x,) for x in cot]}, cau, ds), [(x,) for x in kq])}


def _chay_nhom(p):
    bang, nguong = _doc_sv(p), so_nguyen(p, "nguong", 7, -1000, 1000)
    kq = nhom_theo(bang, nguong)
    cau = "SELECT lop, COUNT(*), COUNT(diem), AVG(diem) FROM sv GROUP BY lop HAVING AVG(diem) >= ? ORDER BY lop"
    that = _sqlite({"sv(ten, lop, diem)": bang}, cau, (nguong,))
    return {"so_luong": len(kq), "cong_thuc": f"Số nhóm còn lại sau HAVING trên {len({d[1] for d in bang})} nhóm", "ket_qua": [cau.replace("?", str(nguong))],
            "bang": _bang(["lop", "COUNT(*)", "COUNT(diem)", "AVG(diem)"], [(*h[:3], round(h[3], 4)) for h in kq]),
            "ghi_chu": _doi_chieu([(*h[:3], round(h[3], 6)) for h in that], [(*h[:3], round(h[3], 6)) for h in kq])}


_NGUOI, _LOP = "An 1\nBinh 2\nChi 1\nDung NULL\nHa 9", "1 CNTT\n2 DTVT\n3 ATTT"


def _chay_noi(p):
    a = [(t, _gia(m)) for t, m in (_cot(d, 2, "An 1") for d in _cac_dong(p, "nguoi", _NGUOI))]
    b = [(_gia(m), t) for m, t in (_cot(d, 2, "1 CNTT") for d in _cac_dong(p, "lop", _LOP))]
    trai = so_nguyen(p, "trai", 1, 0, 1) == 1
    kq, so_sanh = noi_long_nhau(a, b, trai)
    kq2, doc = noi_bam(a, b, trai)
    cau = f"SELECT ten, mo_ta FROM nguoi {'LEFT ' if trai else ''}JOIN lop ON nguoi.ma = lop.ma"
    that = _sqlite({"nguoi(ten, ma)": a, "lop(ma, mo_ta)": b}, cau)
    xep = lambda ds: sorted(ds, key=str)
    return {"so_luong": len(kq), "cong_thuc": "Số dòng sau khi nối", "bang": _bang(["ten", "mo_ta"], kq),
            "ket_qua": [cau, f"Vòng lặp lồng nhau: {so_sanh} lần so sánh", f"Bảng băm: đọc {doc} dòng"], "ghi_chu": _doi_chieu(xep(that), xep(kq) if xep(kq) == xep(kq2) else [])}


def _chay_cua_so(p):
    bang = _doc_sv(p, True)
    kq = cua_so(bang)
    cau = ("SELECT lop, ten, diem, ROW_NUMBER() OVER (w ROWS UNBOUNDED PRECEDING), RANK() OVER w, DENSE_RANK() OVER w, SUM(diem) OVER w FROM sv "
           "WINDOW w AS (PARTITION BY lop ORDER BY diem DESC) ORDER BY lop, diem DESC, ten")
    cau = cau.replace("ROW_NUMBER() OVER (w ROWS UNBOUNDED PRECEDING)", "ROW_NUMBER() OVER (PARTITION BY lop ORDER BY diem DESC, ten)")
    tron = lambda ds: [(*h[:6], round(h[6], 6)) for h in ds]
    return {"so_luong": len(kq), "cong_thuc": "Số dòng: hàm cửa sổ không gộp dòng nào", "ket_qua": [cau],
            "bang": _bang(["lop", "ten", "diem", "ROW_NUMBER", "RANK", "DENSE_RANK", "SUM"], tron(kq)), "ghi_chu": _doi_chieu(tron(_sqlite({"sv(ten, lop, diem)": bang}, cau)), tron(kq))}


_SEP = "Binh An\nChi An\nDung Binh\nHa Binh\nKhoa Dung\nLan Chi\nMinh Tu"


def _chay_de_quy(p):
    ql = [tuple(_cot(d, 2, "Binh An")) for d in _cac_dong(p, "quan_ly", _SEP)]
    goc = str(p.get("goc", "An")).strip()[:30]
    kq = de_quy(ql, goc)
    cau = "WITH RECURSIVE cay(ten) AS (SELECT ? UNION SELECT nv.ten FROM nv JOIN cay ON nv.sep = cay.ten) SELECT ten FROM cay"
    that = _sqlite({"nv(ten, sep)": ql}, cau, (goc,))
    return {"so_luong": len(kq) - 1, "cong_thuc": "Số người dưới quyền, trực tiếp và gián tiếp", "ket_qua": [cau.replace("?", f"'{goc}'")],
            "bang": _bang(["ten", "Cấp"], kq), "ghi_chu": _doi_chieu(sorted(that), sorted((t,) for t, _ in kq))}


_PT = "masv -> ten lop\nlop -> covan\nmasv mon -> diem"


def _chay_chuan_hoa(p):
    cot = str(p.get("cot", "masv ten lop covan mon diem")).split()
    if not 1 <= len(cot) <= 8 or len(set(cot)) < len(cot):
        raise ValueError("Cần từ 1 đến 8 cột khác tên nhau.")
    pt = []
    for d in _cac_dong(p, "pt", _PT, so_dong=12):
        trai, dau, phai = d.partition("->")
        trai, phai = set(trai.split()), set(phai.split())
        if not dau or not trai or not phai or not trai | phai <= set(cot):
            raise ValueError("Mỗi dòng viết như 'masv mon -> diem', chỉ dùng các cột đã khai báo.")
        pt.append((trai, phai))
    khoa, loi = tim_khoa(cot, pt), vi_pham(cot, pt)
    viet = lambda s: " ".join(c for c in cot if c in s)
    return {"so_luong": len(loi), "cong_thuc": "Số phụ thuộc vi phạm BCNF", "ket_qua": [f"Khoá: {viet(k)}" for k in khoa],
            "bang": _bang(["Phụ thuộc", "Vế trái suy ra được", "Kết luận"],
                          [(f"{viet(t)} → {viet(f)}", viet(bao_dong(t, pt)), "nên tách ra bảng riêng" if (t, f) in loi else "ổn") for t, f in pt])}


def _chay_chi_muc(p):
    n, suc, k = so_nguyen(p, "n", 40, 1, 400), so_nguyen(p, "suc", 4, 2, 50), so_nguyen(p, "k", 160, 0, 10 ** 6)
    ds = [i * 37 % 401 for i in range(1, n + 1)]
    cay = dung_cay(ds, suc)
    co, doc = tim_b(cay, k)
    tang, hang = [cay], []
    while tang:
        hang.append((len(hang) + 1, len(tang), " | ".join(" ".join(map(str, x["khoa"])) for x in tang[:12]) + (" …" if len(tang) > 12 else "")))
        tang = [c for x in tang for c in x.get("con", ())]
    return {"so_luong": doc, "cong_thuc": f"Số trang phải đọc qua chỉ mục, so với {-(-n // suc)} trang khi quét cả bảng", "bang": _bang(["Tầng", "Số nút", "Các khoá"], hang),
            "ghi_chu": f"Khoá {k}: {'tìm thấy' if co else 'không có'}."}


def _chay_ghep_cot(p):
    bang = _doc_sv(p, True)
    lop, diem = str(p.get("lop", "CNTT")).strip()[:20], _gia(str(p.get("diem", "6")).strip())
    if diem is None:
        raise ValueError("Bài này cần mọi dòng có điểm.")
    cm = sorted((l, d, t) for t, l, d in bang)
    hang = []
    for ten, l, d in ((f"lop = '{lop}'", lop, None), (f"lop = '{lop}' AND diem = {diem}", lop, diem), (f"diem = {diem}", None, diem)):
        doc, kq = quet_chi_muc(cm, l, d)
        hang.append((f"WHERE {ten}", doc, len(kq), "được" if l else "không, phải đọc cả chỉ mục"))
    return {"so_luong": hang[2][1], "cong_thuc": "Số mục phải đọc khi chỉ lọc theo cột thứ hai", "ket_qua": ["CREATE INDEX i ON sv(lop, diem, ten)"],
            "bang": _bang(["Điều kiện", "Số mục đọc", "Số dòng khớp", "Nhảy thẳng tới chỗ cần"], hang)}


_NK = "T1 ghi A 500 300\nT2 ghi C 50 80\nT1 ghi B 100 300\nT1 commit\nT2 ghi C 80 95"


def _chay_phuc_hoi(p):
    nk = []
    for d in _cac_dong(p, "nhat_ky", _NK):
        o = d.split()
        if len(o) == 2 and o[1] == "commit":
            nk.append(tuple(o))
        elif len(o) == 5 and o[1] == "ghi":
            nk.append((*o[:3], _gia(o[3]), _gia(o[4])))
        else:
            raise ValueError("Mỗi dòng là 'T1 ghi A 500 300' (cũ, mới) hoặc 'T1 commit'.")
    dia = {t: _gia(v) for t, v in (_cot(d, 2, "A 300") for d in _cac_dong(p, "dia", "A 300\nB 100\nC 95"))}
    for m in nk:
        if m[1] == "ghi":
            dia.setdefault(m[2], m[3])
    truoc = dict(dia)
    sau = phuc_hoi(dia, nk)
    chua = sorted({m[0] for m in nk} - {m[0] for m in nk if m[1] == "commit"})
    return {"so_luong": sum(truoc[t] != sau[t] for t in sau), "cong_thuc": "Số ô phải sửa lại khi khởi động",
            "bang": _bang(["Ô", "Trên đĩa lúc mất điện", "Sau phục hồi"], [(t, truoc[t], sau[t]) for t in sorted(sau)]), "ghi_chu": f"Giao dịch bị gỡ bỏ: {', '.join(chua) or '—'}"}


_LICH = "T1 doc x\nT2 doc x\nT1 cong x 10\nT1 commit\nT2 cong x 5\nT2 commit"


def _chay_co_lap(p):
    x = so_nguyen(p, "x", 100, -10 ** 6, 10 ** 6)
    lich, doc, xong = [], set(), set()
    for d in _cac_dong(p, "lich", _LICH, so_dong=24):
        o = d.split()
        if not (len(o) == 3 and o[1:] == ["doc", "x"] or len(o) == 4 and o[1:3] == ["cong", "x"] and o[3].lstrip("-").isdigit() and len(o[3]) < 9 or len(o) == 2 and o[1] == "commit"):
            raise ValueError("Mỗi dòng là 'T1 doc x', 'T1 cong x 10' hoặc 'T1 commit'.")
        if o[0] in xong or o[1] == "cong" and o[0] not in doc:
            raise ValueError("Mỗi giao dịch phải đọc x trước khi cộng, và không làm gì sau commit.")
        doc |= {o[0]} if o[1] == "doc" else set()
        xong |= {o[0]} if o[1] == "commit" else set()
        lich.append((o[0], "cong", "x", int(o[3])) if o[1] == "cong" else tuple(o))
    (a, cuoi_a), (b, cuoi_b) = chay_lich(lich, {"x": x}, False), chay_lich(lich, {"x": x}, True)
    return {"so_luong": sum(u != v for u, v in zip(a, b)), "cong_thuc": "Số bước cho kết quả khác nhau giữa hai mức cô lập",
            "bang": _bang(["Bước", "READ COMMITTED", "REPEATABLE READ"], [(" ".join(map(str, l)), u, v) for l, u, v in zip(lich, a, b)] + [("Giá trị cuối của x", cuoi_a["x"], cuoi_b["x"])])}


them_nhieu(
        ("Số dòng câu SELECT trả về", "Rows returned by the SELECT"), ("Số dòng qua được WHERE x NOT IN (…)", "Rows that pass WHERE x NOT IN (…)"), ("Có trong kết quả", "In the result"),
        ("Khi bỏ NULL khỏi danh sách", "With NULL removed from the list"), ("Số dòng sau khi nối", "Rows after the join"), ("Số dòng: hàm cửa sổ không gộp dòng nào", "Rows: window functions never merge rows"),
        ("Số người dưới quyền, trực tiếp và gián tiếp", "People below, directly or indirectly"), ("Số phụ thuộc vi phạm BCNF", "Dependencies that violate BCNF"), ("Phụ thuộc", "Dependency"),
        ("Vế trái suy ra được", "Left side determines"), ("nên tách ra bảng riêng", "move to its own table"), ("Số nút", "Nodes"), ("Các khoá", "Keys"), ("Tầng", "Level"),
        ("Số mục phải đọc khi chỉ lọc theo cột thứ hai", "Entries read when filtering on the second column only"), ("Điều kiện", "Condition"), ("Số mục đọc", "Entries read"), ("Số dòng khớp", "Rows matched"),
        ("Nhảy thẳng tới chỗ cần", "Jumps straight to the range"), ("không, phải đọc cả chỉ mục", "no, reads the whole index"), ("Số ô phải sửa lại khi khởi động", "Items corrected at restart"), ("Trên đĩa lúc mất điện", "On disk at the crash"),
        ("Sau phục hồi", "After recovery"), ("Số bước cho kết quả khác nhau giữa hai mức cô lập", "Steps whose result differs between the two isolation levels"), ("Giá trị cuối của x", "Final value of x"),
        ("Bài này cần mọi dòng có điểm.", "This lesson needs a score on every row."), ("Bảng cần ít nhất một dòng.", "The table needs at least one row."), ("Cần ít nhất một giá trị ở mỗi ô.", "Each box needs at least one value."),
        ("Cần từ 1 đến 8 cột khác tên nhau.", "Give 1 to 8 columns with different names."), ("Mỗi dòng viết như 'masv mon -> diem', chỉ dùng các cột đã khai báo.", "Write each line like 'masv mon -> diem', using only the declared columns."),
        ("Mỗi dòng là 'T1 ghi A 500 300' (cũ, mới) hoặc 'T1 commit'.", "Each line is 'T1 ghi A 500 300' (old, new) or 'T1 commit'."), ("Mỗi dòng là 'T1 doc x', 'T1 cong x 10' hoặc 'T1 commit'.", "Each line is 'T1 doc x', 'T1 cong x 10' or 'T1 commit'."),
        ("Mỗi giao dịch phải đọc x trước khi cộng, và không làm gì sau commit.", "Each transaction must read x before adding to it, and do nothing after commit."),
        # chú thích trong mã
        ("NULL >= số không phải là đúng", "NULL >= number is not true"), ("một vế sai là đủ sai", "one false side is enough"), ("x NOT IN (ds) nghĩa là x <> ds[0] AND x <> ds[1] AND …", "x NOT IN (ds) means x <> ds[0] AND x <> ds[1] AND …"),
        ("WHERE bỏ cả dòng sai lẫn dòng không biết", "WHERE drops both false and unknown rows"), ("COUNT(*) đếm mọi dòng", "COUNT(*) counts every row"), ("COUNT(diem), AVG(diem) bỏ qua NULL", "COUNT(diem) and AVG(diem) skip NULL"),
        ("HAVING chạy sau khi gom nhóm", "HAVING runs after grouping"), ("Hai vòng lặp: xét mọi cặp dòng. trai: giữ cả dòng của a không có đôi (LEFT JOIN).", "Two loops over every pair of rows. trai: also keep rows of a with no match (LEFT JOIN)."),
        ("Đọc b một lần để dựng bảng băm, rồi đọc a một lần để tra.", "Read b once to build a hash table, then read a once to look things up."), ("OVER (PARTITION BY lop ORDER BY diem DESC): số thứ tự, hạng, hạng liền, tổng dồn.", "OVER (PARTITION BY lop ORDER BY diem DESC): row number, rank, dense rank, running total."),
        ("sang nhóm mới thì đếm lại từ đầu", "a new partition restarts the counters"), ("khung mặc định lấy cả các dòng bằng điểm", "the default frame includes tied rows"),
        ("WITH RECURSIVE: bắt đầu từ goc, mỗi vòng thêm cấp dưới trực tiếp của những người vừa thêm.", "WITH RECURSIVE: start from goc; each round adds the direct reports of those just added."), ("không có chốt này thì dữ liệu vòng tròn chạy mãi", "without this guard, circular data never ends"),
        ("Mọi cột suy ra được từ các cột trong tap. phu_thuoc: [(vế trái, vế phải)], mỗi vế là tập cột.", "Every column determined by those in tap. phu_thuoc: [(left, right)], each a set of columns."), ("Các khoá: tập cột nhỏ nhất suy ra được mọi cột.", "Keys: minimal column sets that determine every column."),
        ("đã chứa một khoá nhỏ hơn", "already contains a smaller key"), ("Phụ thuộc vi phạm BCNF: vế trái không xác định được cả dòng.", "Dependencies that violate BCNF: the left side does not determine the whole row."),
        ("Chèn k vào cây B+. Trả về None, hoặc (khoá đưa lên, nút phải) khi nút bị tách.", "Insert k into the B+ tree. Returns None, or (key moved up, right node) when the node splits."), ("nút lá", "leaf node"), ("gốc bị tách: cây cao thêm một tầng", "the root split: the tree grows one level"),
        ("(có k không, số nút phải đọc)", "(is k present, nodes read)"), ("chi_muc: danh sách (lop, diem, ten) đã sắp. Trả về (số mục phải đọc, các tên). None là không lọc cột đó.", "chi_muc: sorted list of (lop, diem, ten). Returns (entries read, names). None means no filter on that column."),
        ("thiếu cột đứng đầu: đọc cả chỉ mục", "leading column missing: read the whole index"), ("nhat_ky: (giao dịch, 'ghi', tên, cũ, mới) hoặc (giao dịch, 'commit'). dia: giá trị còn trên đĩa lúc mất điện.", "nhat_ky: (transaction, 'ghi' = write, name, old, new) or (transaction, 'commit'). dia: values on disk at the crash."),
        ("làm lại theo đúng thứ tự", "redo in the original order"), ("gỡ những gì chưa commit, từ cuối về đầu", "undo what was not committed, last to first"),
        ("lich: [(giao dịch, việc, …)]. lap_lai: REPEATABLE READ (chụp một lần); không thì READ COMMITTED (chụp ở mỗi câu lệnh).", "lich: [(transaction, action, …)]. lap_lai: REPEATABLE READ (one snapshot); otherwise READ COMMITTED (a snapshot per statement)."),
        ("mỗi ô giữ nhiều phiên bản: (lúc commit, giá trị)", "each item keeps several versions: (commit time, value)"), ("chương trình tự cộng vào số vừa đọc rồi ghi đè", "the program adds to the value it read, then overwrites"),
        ("huỷ", "aborted"), ("ô này đã bị giao dịch khác sửa sau lúc chụp", "another transaction changed this item after the snapshot"), ("được", "yes"))
mau("Số nhóm còn lại sau HAVING trên {1} nhóm", "Groups left after HAVING, out of {1}")
mau("Vòng lặp lồng nhau: {1} lần so sánh", "Nested loops: {1} comparisons")
mau("Bảng băm: đọc {1} dòng", "Hash table: {1} rows read")
mau("Khoá: {1}", "Key: {1}")
mau("Số trang phải đọc qua chỉ mục, so với {1} trang khi quét cả bảng", "Pages read through the index, versus {1} for a full table scan")
mau("Khoá {1}: tìm thấy.", "Key {1}: found.")
mau("Khoá {1}: không có.", "Key {1}: not present.")
mau("Giao dịch bị gỡ bỏ: {1}", "Transactions rolled back: {1}")

_TV, _TK, _CM, _GD = them("Truy vấn SQL", "SQL queries"), them("Thiết kế bảng", "Table design"), them("Chỉ mục", "Indexes"), them("Giao dịch", "Transactions")
_NB = them("Bảng sv: tên, lớp, điểm", "Table sv: name, class, score")
_SVD = _SV.replace("NULL", "5")

DANH_MUC = {
    "sql_chon":      (them("SELECT: lọc, sắp xếp, lấy vài dòng", "SELECT: filter, sort, take a few rows"), _TV, "PG 7.2–7.6", [("bang", _NB, _SV), ("lop", them("Lớp cần lọc", "Class to keep"), "CNTT"), ("nguong", them("Điểm thấp nhất", "Lowest score"), 6), ("gioi_han", "LIMIT", 2)], _chay_chon),
    "sql_null":      (them("NULL và logic ba giá trị", "NULL and three-valued logic"), _TV, "PG 9.1, 9.25", [("cot", them("Các giá trị của cột x", "Values of column x"), "1 2 3 NULL"), ("ds", them("Danh sách trong NOT IN", "List inside NOT IN"), "2 NULL")], _chay_null),
    "sql_nhom":      (them("GROUP BY và HAVING", "GROUP BY and HAVING"), _TV, "PG 2.7, 7.2.3", [("bang", _NB, _SV), ("nguong", them("Điểm trung bình thấp nhất", "Lowest average"), 7)], _chay_nhom),
    "sql_noi":       (them("JOIN: vòng lặp lồng nhau và bảng băm", "JOIN: nested loops and hash join"), _TV, "PG 2.6, 7.2.1", [("nguoi", them("Bảng nguoi: tên, mã lớp", "Table nguoi: name, class id"), _NGUOI), ("lop", them("Bảng lop: mã lớp, mô tả", "Table lop: class id, description"), _LOP), ("trai", them("LEFT JOIN (1) hay JOIN (0)", "LEFT JOIN (1) or JOIN (0)"), 1)], _chay_noi),
    "sql_cua_so":    (them("Hàm cửa sổ: xếp hạng và cộng dồn", "Window functions: ranking and running totals"), _TV, "PG 3.5, 9.22", [("bang", _NB, _SVD)], _chay_cua_so),
    "sql_de_quy":    (them("WITH RECURSIVE: đi hết một cây", "WITH RECURSIVE: walking a whole tree"), _TV, "PG 7.8.2", [("quan_ly", them("Bảng nv: tên, tên sếp", "Table nv: name, boss"), _SEP), ("goc", them("Bắt đầu từ", "Start from"), "An")], _chay_de_quy),
    "sql_chuan_hoa": (them("Chuẩn hoá: khoá và phụ thuộc hàm", "Normalisation: keys and functional dependencies"), _TK, "PG 5.5", [("cot", them("Các cột của bảng", "Columns of the table"), "masv ten lop covan mon diem"), ("pt", them("Phụ thuộc hàm", "Functional dependencies"), _PT)], _chay_chuan_hoa),
    "sql_chi_muc":   (them("Chỉ mục B+: tìm một dòng trong vài lần đọc", "B+ index: find a row in a few reads"), _CM, "PG 11.2; SQ queryplanner 1.3", [("n", them("Số dòng của bảng", "Rows in the table"), 40), ("suc", them("Số khoá mỗi trang", "Keys per page"), 4), ("k", them("Khoá cần tìm", "Key to find"), 160)], _chay_chi_muc),
    "sql_ghep_cot":  (them("Chỉ mục nhiều cột: thứ tự cột quyết định", "Multicolumn index: column order matters"), _CM, "PG 11.3; SQ queryplanner 1.6; UL Ch.2", [("bang", _NB, _SVD), ("lop", them("Lớp cần tìm", "Class to find"), "CNTT"), ("diem", them("Điểm cần tìm", "Score to find"), "6")], _chay_ghep_cot),
    "sql_phuc_hoi":  (them("Nhật ký ghi trước: mất điện vẫn không mất tiền", "Write-ahead log: surviving a power cut"), _GD, "PG 28.3", [("nhat_ky", them("Nhật ký: giao dịch, ghi, ô, cũ, mới", "Log: transaction, ghi (write), item, old, new"), _NK), ("dia", them("Giá trị trên đĩa lúc mất điện", "Values on disk at the crash"), "A 300\nB 100\nC 95")], _chay_phuc_hoi),
    "sql_co_lap":    (them("Mức cô lập và cập nhật bị mất", "Isolation levels and lost updates"), _GD, "PG 13.2", [("x", them("Giá trị ban đầu của x", "Initial value of x"), 100), ("lich", them("Lịch chạy của các giao dịch (doc: đọc, cong: cộng)", "Schedule of the transactions (doc: read, cong: add)"), _LICH)], _chay_co_lap),
}
