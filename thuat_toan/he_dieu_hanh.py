"""
HỆ ĐIỀU HÀNH [OS: Operating Systems: Three Easy Pieces, bản 1.10; LK: tài liệu nhân Linux]

Mọi bài mô phỏng trên dữ liệu trong bộ nhớ, không tạo tiến trình hay đọc đĩa thật.
"""

from collections import deque
from itertools import permutations

from ._chung import day_so, so_nguyen
from .dich import mau, them, them_nhieu
from .hacking import _cac_dong, _cot, _so


# ==============================================================================
# TIẾN TRÌNH VÀ LẬP LỊCH
# ==============================================================================

def chay_fork(lenh):
    """lenh: 'fork' hoặc 'in X' theo thứ tự trong chương trình. Trả về (số tiến trình, các chữ được in)."""
    tien_trinh, in_ra, cha = [1], [], {1: 0}
    for viec in lenh:
        if viec == "fork":
            for pid in list(tien_trinh):          # mọi tiến trình đang chạy đều gặp dòng này
                moi = len(cha) + 1
                cha[moi] = pid
                tien_trinh.append(moi)
        else:
            for pid in tien_trinh:
                in_ra.append((pid, viec[3:]))
    return cha, in_ra


def lap_lich(viec, cach, luong=1):
    """viec: [(tên, lúc tới, thời gian chạy)]. cach: FCFS, SJF, STCF, RR. Trả về [(tên, từ, tới)]."""
    con = {ten: t for ten, _, t in viec}
    cho, den, luc, lich = [], deque(sorted(viec, key=lambda v: v[1])), 0, []
    while cho or den:
        while den and den[0][1] <= luc:
            cho.append(den.popleft()[0])
        if not cho:
            luc = den[0][1]                       # CPU rảnh tới khi có việc mới
            continue
        if cach in ("SJF", "STCF"):
            cho.sort(key=lambda t: con[t])        # việc ngắn nhất đứng đầu
        ten = cho.pop(0)
        chay = con[ten]
        if cach == "RR":
            chay = min(luong, chay)
        if cach == "STCF" and den:                # dừng lại xét khi có việc mới tới
            chay = min(chay, den[0][1] - luc)
        lich.append((ten, luc, luc + chay))
        luc += chay
        con[ten] -= chay
        while den and den[0][1] <= luc:
            cho.append(den.popleft()[0])
        if con[ten]:
            cho.append(ten)
    return lich


def do_lich(viec, lich):
    """(thời gian hoàn thành trung bình, thời gian phản hồi trung bình)"""
    xong = {ten: b for ten, _, b in lich}
    dau = {}
    for ten, a, _ in lich:
        dau.setdefault(ten, a)
    n = len(viec)
    return sum(xong[t] - d for t, d, _ in viec) / n, sum(dau[t] - d for t, d, _ in viec) / n


def mlfq(viec, luong, nang):
    """viec: {tên: thời gian chạy}, cùng tới lúc 0. luong: lượng thời gian của từng mức, mức 0 cao nhất. nang: chu kỳ đưa mọi việc lên mức 0."""
    hang = [deque(viec)] + [deque() for _ in luong[1:]]
    con, dung, luc, lich = dict(viec), dict.fromkeys(viec, 0), 0, []
    while any(hang):
        if nang and luc and luc % nang == 0:      # không ai bị bỏ đói mãi ở mức thấp
            hang[0].extend(t for h in hang[1:] for t in h)
            for h in hang[1:]:
                h.clear()
            dung = dict.fromkeys(viec, 0)
        muc = next(i for i, h in enumerate(hang) if h)
        ten = hang[muc].popleft()
        lich.append((ten, muc))
        luc += 1
        con[ten] -= 1
        dung[ten] += 1
        if con[ten] == 0:
            continue
        if dung[ten] < luong[muc]:
            hang[muc].appendleft(ten)             # chưa dùng hết phần thì chạy tiếp
        else:
            dung[ten] = 0
            hang[min(muc + 1, len(luong) - 1)].append(ten)
    return lich


def eevdf(viec, buoc):
    """viec: {tên: (trọng số, lát cắt)}, luôn muốn chạy. Mỗi bước chọn việc đủ điều kiện có hạn ảo sớm nhất."""
    tong = sum(w for w, _ in viec.values())
    ao = dict.fromkeys(viec, 0.0)                 # thời gian ảo: chạy 1 đơn vị thì tăng 1/trọng số
    han = {t: s / w for t, (w, s) in viec.items()}
    lich = []
    for _ in range(buoc):
        trung_binh = sum(viec[t][0] * ao[t] for t in viec) / tong
        duoc = [t for t in viec if ao[t] <= trung_binh + 1e-9]      # chưa nhận quá phần của mình
        t = min(duoc, key=lambda t: han[t])
        lich.append(t)
        ao[t] += 1 / viec[t][0]
        if ao[t] >= han[t] - 1e-9:                # dùng hết lát cắt thì đặt hạn mới
            han[t] = ao[t] + viec[t][1] / viec[t][0]
    return lich


# ==============================================================================
# BỘ NHỚ
# ==============================================================================

def dich_dia_chi(dia_chi, thu_muc, bit_lech=12, bit_muc=10):
    """Bảng trang hai cấp. thu_muc: {chỉ số 1: {chỉ số 2: khung}}. Trả về (địa chỉ thật hoặc None, các chỉ số)."""
    lech = dia_chi & ((1 << bit_lech) - 1)        # bit thấp giữ nguyên
    i2 = dia_chi >> bit_lech & ((1 << bit_muc) - 1)
    i1 = dia_chi >> (bit_lech + bit_muc)
    bang = thu_muc.get(i1)                        # lần đọc bộ nhớ thứ nhất
    khung = bang.get(i2) if bang is not None else None
    if khung is None:
        return None, (i1, i2, lech)               # lỗi trang
    return khung << bit_lech | lech, (i1, i2, lech)


def thay_trang(yeu_cau, so_khung, cach):
    """cach: FIFO, LRU, CLOCK, OPT. Trả về [(trang, có sẵn không, các khung)]."""
    khung, co, kim, kq = [], {}, 0, []
    for i, t in enumerate(yeu_cau):
        trung = t in khung
        if trung and cach == "LRU":
            khung.remove(t)
            khung.append(t)                       # vừa dùng thì về cuối hàng
        elif not trung and len(khung) < so_khung:
            khung.append(t)
        elif not trung and cach == "CLOCK":
            while co[khung[kim]]:                 # bit 1: tha lần này, xoá bit
                co[khung[kim]] = 0
                kim = (kim + 1) % so_khung
            khung[kim] = t
            kim = (kim + 1) % so_khung
        elif not trung and cach == "OPT":
            sau = yeu_cau[i + 1:]
            xa = max(khung, key=lambda x: sau.index(x) if x in sau else len(sau))
            khung[khung.index(xa)] = t            # bỏ trang lâu nhất nữa mới dùng
        elif not trung:
            khung.pop(0)
            khung.append(t)
        co[t] = 1
        kq.append((t, trung, list(khung)))
    return kq


def cap_phat(co, viec, cach):
    """viec: [('xin', tên, cỡ) hoặc ('tra', tên)]. cach: first, best, worst. Trả về [(các vùng trống, vị trí hoặc None)]."""
    trong, dung, kq = [(0, co)], {}, []           # vùng trống: (đầu, cỡ), xếp theo địa chỉ
    for loai, ten, *c in viec:
        vi_tri = None
        if loai == "tra" and ten in dung:
            trong.append(dung.pop(ten))
            trong.sort()
            gop = [trong[0]]
            for a, n in trong[1:]:
                if sum(gop[-1]) == a:             # hai vùng liền nhau thì gộp
                    gop[-1] = (gop[-1][0], gop[-1][1] + n)
                else:
                    gop.append((a, n))
            trong = gop
        elif loai == "xin":
            vua = [v for v in trong if v[1] >= c[0]]
            if vua:
                chon = {"first": vua[0], "best": min(vua, key=lambda v: v[1]), "worst": max(vua, key=lambda v: v[1])}[cach]
                i = trong.index(chon)
                vi_tri = chon[0]
                dung[ten] = (vi_tri, c[0])
                trong[i:i + 1] = [(vi_tri + c[0], chon[1] - c[0])] if chon[1] > c[0] else []
        kq.append((list(trong), vi_tri))
    return kq


# ==============================================================================
# CHẠY ĐỒNG THỜI
# ==============================================================================

def tang_dem(thu_tu, khoa):
    """Hai luồng cùng làm dem = dem + 1, mỗi luồng ba bước: đọc, cộng, ghi. thu_tu: luồng nào chạy ở mỗi nhịp."""
    dem, thanh_ghi, buoc, giu = 0, {}, {0: 0, 1: 0}, None
    for t in thu_tu:
        if khoa and giu not in (None, t):
            t = giu                               # khoá đang bị giữ: luồng này ngủ, luồng giữ khoá chạy tiếp
        elif buoc[t] == 3:
            t = 1 - t                             # luồng này xong rồi, nhịp dành cho luồng kia
        if buoc[t] == 0:
            giu = t if khoa else None
            thanh_ghi[t] = dem
        elif buoc[t] == 1:
            thanh_ghi[t] += 1
        else:
            dem = thanh_ghi[t]
            giu = None                            # ghi xong mới mở khoá
        buoc[t] += 1
    return dem


def san_xuat_tieu_thu(suc, thu_tu):
    """Hai semaphore: con_cho đếm ô trống, co_hang đếm ô có hàng. thu_tu: 'P' đặt hàng, 'C' lấy hàng. Trả về từng bước."""
    con_cho, co_hang, dem, so, kq = suc, 0, deque(), 0, []
    ngu = {"P": 0, "C": 0}
    for ai in thu_tu:
        ngu[ai] += 1                              # tới lượt thì xếp hàng, chưa làm được thì ngủ
        chay = True
        while chay:
            chay = False
            if ngu["P"] and con_cho:
                con_cho -= 1                      # wait(con_cho)
                so += 1
                dem.append(so)
                co_hang += 1                      # post(co_hang)
                ngu["P"] -= 1
                chay = True
            if ngu["C"] and co_hang:
                co_hang -= 1
                dem.popleft()
                con_cho += 1
                ngu["C"] -= 1
                chay = True
        kq.append((ai, list(dem), con_cho, co_hang, ngu["P"], ngu["C"]))
    return kq


def an_toan(con, giu, can_them):
    """Thuật toán chủ ngân hàng: thứ tự để mọi tiến trình đều xong, hoặc None nếu có thể bế tắc."""
    con, thu_tu = list(con), []
    cho = list(giu)
    while cho:
        for t in cho:
            if all(c <= r for c, r in zip(can_them[t], con)):
                con = [r + g for r, g in zip(con, giu[t])]      # làm xong thì trả hết tài nguyên
                thu_tu.append(t)
                cho.remove(t)
                break
        else:
            return None
    return thu_tu


# ==============================================================================
# ĐĨA VÀ HỆ THỐNG TỆP
# ==============================================================================

def dau_doc(yeu_cau, dau, cach, cuoi=199):
    """Thứ tự phục vụ các rãnh đĩa. cach: FCFS, SSTF, SCAN (đi lên trước), C-SCAN."""
    con, duong = list(yeu_cau), [dau]
    if cach == "FCFS":
        return duong + con
    if cach == "SSTF":
        while con:
            gan = min(con, key=lambda x: (abs(x - duong[-1]), x))
            con.remove(gan)
            duong.append(gan)
        return duong
    tren = sorted(x for x in con if x >= dau)
    duoi = sorted(x for x in con if x < dau)
    if not duoi:
        return duong + tren
    if cach == "SCAN":
        return duong + tren + [cuoi] + duoi[::-1]
    return duong + tren + [cuoi, 0] + duoi        # C-SCAN: quay về 0 rồi lại đi lên


def doc_khoi(so_khoi, truc_tiep=12, moi_khoi=1024):
    """Khối thứ so_khoi của tệp nằm sau mấy lần đọc con trỏ trong inode?"""
    if so_khoi < truc_tiep:
        return "trực tiếp", 0
    so_khoi -= truc_tiep
    if so_khoi < moi_khoi:
        return "gián tiếp một cấp", 1
    so_khoi -= moi_khoi
    if so_khoi < moi_khoi ** 2:
        return "gián tiếp hai cấp", 2
    so_khoi -= moi_khoi ** 2
    if so_khoi < moi_khoi ** 3:
        return "gián tiếp ba cấp", 3
    return "vượt cỡ tệp tối đa", None


def mo_tep(duong):
    """Các lần đọc đĩa để mở một tệp khi chưa có gì trong bộ đệm: inode rồi dữ liệu của từng thư mục."""
    doc = ["inode /"]
    phan = [x for x in duong.split("/") if x]
    cha = "/"
    for x in phan:
        doc.append(f"data {cha}")                 # tìm tên x trong nội dung thư mục cha
        cha = cha.rstrip("/") + "/" + x
        doc.append(f"inode {cha}")
    return doc


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

def _bang(cot, hang):
    return {"cot": cot, "hang": [list(h) for h in hang]}


def _tron(x):
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _chay_fork(p):
    lenh = _cac_dong(p, "lenh", "in A\nfork\nin B\nfork\nin C", so_dong=20)
    if any(d != "fork" and not (d.startswith("in ") and len(d) < 30) for d in lenh) or lenh.count("fork") > 6:
        raise ValueError("Mỗi dòng là 'fork' hoặc 'in X', tối đa 6 lần fork.")
    cha, ra = chay_fork(lenh)
    return {"so_luong": len(cha), "cong_thuc": "Số tiến trình khi chương trình chạy xong", "ket_qua": [f"{x}: {sum(y == x for _, y in ra)}" for x in dict.fromkeys(y for _, y in ra)] or ["—"],
            "bang": _bang(["Tiến trình", "Tiến trình cha", "In ra"], [(t, c or "—", " ".join(y for q, y in ra if q == t) or "—") for t, c in cha.items()])}


def _chay_lap_lich(p):
    viec = []
    for d in _cac_dong(p, "viec", "A 0 100\nB 10 10\nC 10 10", so_dong=10):
        t, a, b = _cot(d, 3, "A 0 100")
        viec.append((t[:10], _so(a, 0, 1000), _so(b, 1, 1000)))
    q = so_nguyen(p, "luong", 10, 1, 1000)
    if not viec or len({v[0] for v in viec}) < len(viec):
        raise ValueError("Cần ít nhất một việc, và tên các việc phải khác nhau.")
    if sum(v[2] for v in viec) / q > 400:
        raise ValueError("Lượng thời gian quá nhỏ so với các việc.")
    hang = []
    for cach in ("FCFS", "SJF", "STCF", "RR"):
        lich = lap_lich(viec, cach, q)
        a, b = do_lich(viec, lich)
        hang.append((cach, _tron(a), _tron(b), " ".join(f"{t}[{x}–{y}]" for t, x, y in lich[:12]) + (" …" if len(lich) > 12 else "")))
    return {"so_luong": min(hang, key=lambda h: float(h[1].replace(",", ".")))[0], "cong_thuc": "Cách có thời gian hoàn thành trung bình nhỏ nhất", "bang": _bang(["Cách", "Hoàn thành TB", "Phản hồi TB", "Lịch chạy"], hang)}


def _chay_mlfq(p):
    viec = {t[:10]: _so(n, 1, 100) for t, n in (_cot(d, 2, "A 20") for d in _cac_dong(p, "viec", "dai 14\nngan1 2\nngan2 3", so_dong=8))}
    luong = day_so(p, "luong", "2 4 8", 5, toi_thieu=1)
    nang = so_nguyen(p, "nang", 0, 0, 1000)
    if not viec or min(luong) < 1:
        raise ValueError("Cần ít nhất một việc và mỗi lượng thời gian từ 1 trở lên.")
    lich = mlfq(viec, luong, nang)
    return {"so_luong": len(lich), "cong_thuc": "Tổng số nhịp CPU", "bang": _bang(["Việc", "Cần chạy", "Xong ở nhịp", "Mức thấp nhất đã xuống"],
            [(t, n, max(i for i, (x, _) in enumerate(lich, 1) if x == t), max(m for x, m in lich if x == t)) for t, n in viec.items()]), "ket_qua": [f"Mức {m}: " + "".join(t[0] + t[-1] + " " if x == m else "·  " for t, x in lich[:60]).rstrip() for m in range(len(luong))]}


def _chay_eevdf(p):
    viec = {t[:10]: (_so(w, 1, 100), _so(s, 1, 100)) for t, w, s in (_cot(d, 3, "A 1 3") for d in _cac_dong(p, "viec", "go-phim 1 1\nbien-dich 1 4\nsao-luu 2 4", so_dong=8))}
    n = so_nguyen(p, "buoc", 40, 1, 400)
    if not viec:
        raise ValueError("Cần ít nhất một việc.")
    lich, tong = eevdf(viec, n), sum(w for w, _ in viec.values())

    def cho_lau(t):
        vt = [-1] + [i for i, x in enumerate(lich) if x == t] + [n]
        return max(b - a - 1 for a, b in zip(vt, vt[1:]))
    return {"so_luong": n, "cong_thuc": "Số nhịp CPU đã chia", "ket_qua": [" ".join(lich[:60])], "bang": _bang(["Việc", "Trọng số", "Lát cắt", "Số nhịp được chạy", "Phần công bằng", "Chờ lâu nhất"],
            [(t, w, s, lich.count(t), _tron(n * w / tong), cho_lau(t)) for t, (w, s) in viec.items()])}


def _chay_bang_trang(p):
    tm = {}
    for d in _cac_dong(p, "bang", "0 0 5\n0 1 9\n1 3 2", so_dong=30):
        a, b, k = _cot(d, 3, "0 1 9")
        tm.setdefault(_so(a, 0, 1023), {})[_so(b, 0, 1023)] = _so(k, 0, 2 ** 20 - 1)
    hang = []
    for x in str(p.get("dia_chi", "0x1ABC 0x403010 0x2000 0x800000")).split()[:20]:
        try:
            v = int(x, 0)
        except ValueError:
            v = -1
        if not 0 <= v < 2 ** 32:
            raise ValueError(f"'{x}' không phải địa chỉ 32 bit.")
        that, (i1, i2, l) = dich_dia_chi(v, tm)
        hang.append((f"0x{v:X}", i1, i2, f"0x{l:03X}", "lỗi trang" if that is None else f"0x{that:X}"))
    return {"so_luong": 4 * (1 + len(tm)), "cong_thuc": "Số KB các bảng trang chiếm (bảng một cấp luôn cần 4096 KB)", "bang": _bang(["Địa chỉ ảo", "Chỉ số cấp 1", "Chỉ số cấp 2", "Độ lệch", "Địa chỉ thật"], hang)}


def _chay_thay_trang(p):
    yc, k = day_so(p, "trang", "1 2 3 4 1 2 5 1 2 3 4 5", 100, toi_thieu=1), so_nguyen(p, "khung", 3, 1, 10)
    hang = [(c, *(sum(not t for _, t, _ in thay_trang(yc, n, c)) for n in (k, k + 1))) for c in ("FIFO", "CLOCK", "LRU", "OPT")]
    return {"so_luong": hang[0][1], "cong_thuc": f"Số lỗi trang của FIFO với {k} khung", "bang": _bang(["Cách", f"{k} khung", f"{k + 1} khung"], hang),
            "ghi_chu": "Thêm khung mà FIFO lại lỗi nhiều hơn: nghịch lý Belady." if hang[0][2] > hang[0][1] else "Dãy này không gặp nghịch lý Belady."}


def _chay_cap_phat(p):
    viec = []
    for d in _cac_dong(p, "viec", "xin a 20\nxin b 10\nxin c 30\nxin d 15\ntra b\ntra c\nxin e 25\nxin f 12", so_dong=40):
        o = d.split()
        if not (len(o) == 3 and o[0] == "xin" or len(o) == 2 and o[0] == "tra"):
            raise ValueError("Mỗi dòng là 'xin tên cỡ' hoặc 'tra tên'.")
        viec.append((o[0], o[1], _so(o[2], 1, 10 ** 6)) if o[0] == "xin" else tuple(o))
    ten = [v[1] for v in viec if v[0] == "xin"]
    if not viec or len(set(ten)) < len(ten):
        raise ValueError("Mỗi lần xin dùng một tên khác nhau.")
    co, hang = so_nguyen(p, "co", 100, 1, 10 ** 6), []
    for cach in ("first", "best", "worst"):
        kq = cap_phat(co, viec, cach)
        hong = [v[1] for v, (_, vt) in zip(viec, kq) if v[0] == "xin" and vt is None]
        trong = kq[-1][0]
        hang.append((cach + " fit", " ".join(f"{a}+{n}" for a, n in trong) or "∅", max((n for _, n in trong), default=0), " ".join(hong) or "—"))
    return {"so_luong": sum(n for _, n in kq[-1][0]), "cong_thuc": "Tổng chỗ trống cuối cùng của worst fit", "bang": _bang(["Cách", "Vùng trống (đầu+cỡ)", "Vùng lớn nhất", "Xin không được"], hang)}


def _chay_tranh_chap(p):
    thu_tu = [int(x) - 1 for x in str(p.get("thu_tu", "1 1 2 2 2 1")).split()]
    if sorted(thu_tu) != [0, 0, 0, 1, 1, 1]:
        raise ValueError("Cần đúng ba số 1 và ba số 2, xếp theo thứ tự bạn muốn.")
    moi = sorted(set(permutations([0, 0, 0, 1, 1, 1])))
    sai = [x for x in moi if tang_dem(x, False) != 2]
    a, b = tang_dem(thu_tu, False), tang_dem(thu_tu, True)
    return {"so_luong": len(sai), "cong_thuc": f"Số cách xen kẽ cho kết quả sai trên {len(moi)} cách", "ket_qua": [f"Thứ tự này, không khoá: dem = {a}", f"Thứ tự này, có khoá: dem = {b}"],
            "bang": _bang(["Thứ tự luồng", "Không khoá", "Có khoá"], [(" ".join(str(t + 1) for t in x), tang_dem(x, False), tang_dem(x, True)) for x in moi])}


def _chay_semaphore(p):
    suc, tt = so_nguyen(p, "suc", 2, 1, 10), "".join(str(p.get("thu_tu", "C P P P P C C C")).split()).upper()
    if not tt or len(tt) > 40 or set(tt) - {"P", "C"}:
        raise ValueError("Thứ tự chỉ gồm P (đặt hàng) và C (lấy hàng), tối đa 40 lượt.")
    kq = san_xuat_tieu_thu(suc, tt)
    return {"so_luong": sum(x[4] + x[5] > 0 for x in kq), "cong_thuc": "Số lượt có luồng phải ngủ", "bang": _bang(["Lượt", "Bộ đệm", "con_cho", "co_hang", "P đang ngủ", "C đang ngủ"], [(a, " ".join(map(str, d)) or "∅", *x) for a, d, *x in kq])}


def _chay_be_tac(p):
    con = day_so(p, "con", "3 3 2", 6, toi_thieu=1)
    giu, them_vao = {}, {}
    for d in _cac_dong(p, "tt", "P0 0 1 0 7 4 3\nP1 2 0 0 1 2 2\nP2 3 0 2 6 0 0\nP3 2 1 1 0 1 1\nP4 0 0 2 4 3 1", so_dong=10):
        t, *o = d.split()
        if len(o) != 2 * len(con) or t in giu:
            raise ValueError("Mỗi dòng: tên, số đang giữ rồi số cần thêm của từng loại tài nguyên.")
        o = [_so(x, 0, 1000) for x in o]
        giu[t], them_vao[t] = o[:len(con)], o[len(con):]
    if not giu or min(con) < 0:
        raise ValueError("Cần ít nhất một tiến trình, và số còn lại không âm.")
    tt = an_toan(con, giu, them_vao)
    return {"so_luong": len(tt or []), "cong_thuc": "Số tiến trình chắc chắn chạy xong", "ket_qua": ["An toàn: " + " → ".join(tt) if tt else "Không an toàn: có thể bế tắc"],
            "bang": _bang(["Tiến trình", "Đang giữ", "Cần thêm"], [(t, " ".join(map(str, giu[t])), " ".join(map(str, them_vao[t]))) for t in giu])}


def _chay_dia(p):
    yc, dau = day_so(p, "ranh", "98 183 37 122 14 124 65 67", 40, toi_thieu=1), so_nguyen(p, "dau", 53, 0, 199)
    if not 0 <= min(yc) <= max(yc) <= 199:
        raise ValueError("Số rãnh từ 0 đến 199.")
    hang = []
    for c in ("FCFS", "SSTF", "SCAN", "C-SCAN"):
        d = dau_doc(yc, dau, c)
        hang.append((c, sum(abs(a - b) for a, b in zip(d, d[1:])), " → ".join(map(str, d))))
    return {"so_luong": min(h[1] for h in hang), "cong_thuc": "Quãng đường ngắn nhất của đầu đọc (số rãnh)", "bang": _bang(["Cách", "Tổng quãng đường", "Đường đi"], hang)}


def _chay_inode(p):
    kb, duong = so_nguyen(p, "kb", 5000, 0, 5 * 10 ** 12), str(p.get("duong", "/home/an/bai.txt")).strip()[:200]
    if not duong.startswith("/"):
        raise ValueError("Đường dẫn phải bắt đầu bằng dấu /.")
    cach, them_lan = doc_khoi(kb // 4)
    doc = mo_tep(duong)
    if them_lan is None:
        raise ValueError("Vị trí này vượt cỡ tệp tối đa.")
    return {"so_luong": len(doc) + them_lan + 1, "cong_thuc": "Số lần đọc đĩa để mở tệp rồi đọc khối này", "ket_qua": [*doc, f"Khối {kb // 4}: con trỏ {cach}"],
            "bang": _bang(["Loại con trỏ", "Tệp lớn nhất"], [("trực tiếp", "48 KB"), ("gián tiếp một cấp", "4 MB + 48 KB"), ("gián tiếp hai cấp", "4 GB + 4 MB + 48 KB"), ("gián tiếp ba cấp", "4 TB + 4 GB + 4 MB + 48 KB")])}


them_nhieu(
    ("Mỗi dòng là 'fork' hoặc 'in X', tối đa 6 lần fork.", "Each line is 'fork' or 'in X' (print X), with at most 6 forks."), ("Số tiến trình khi chương trình chạy xong", "Processes when the program ends"), ("Tiến trình", "Process"), ("Tiến trình cha", "Parent"), ("In ra", "Prints"),
    ("Cần ít nhất một việc, và tên các việc phải khác nhau.", "Give at least one job, with different names."), ("Lượng thời gian quá nhỏ so với các việc.", "The time slice is too small for these jobs."), ("Cách có thời gian hoàn thành trung bình nhỏ nhất", "Policy with the lowest average turnaround time"),
    ("Cách", "Policy"), ("Hoàn thành TB", "Avg. turnaround"), ("Phản hồi TB", "Avg. response"), ("Lịch chạy", "Schedule"), ("Cần ít nhất một việc và mỗi lượng thời gian từ 1 trở lên.", "Give at least one job, and time slices of 1 or more."), ("Tổng số nhịp CPU", "Total CPU ticks"), ("Việc", "Job"),
    ("Cần chạy", "Needs"), ("Xong ở nhịp", "Done at tick"), ("Mức thấp nhất đã xuống", "Lowest level reached"), ("Cần ít nhất một việc.", "At least one job is needed."), ("Số nhịp CPU đã chia", "CPU ticks shared out"), ("Trọng số", "Weight"), ("Lát cắt", "Slice"), ("Số nhịp được chạy", "Ticks received"), ("Phần công bằng", "Fair share"), ("Chờ lâu nhất", "Longest wait"),
    ("Số KB các bảng trang chiếm (bảng một cấp luôn cần 4096 KB)", "KB used by the page tables (a single-level table always needs 4096 KB)"), ("Địa chỉ ảo", "Virtual address"), ("Chỉ số cấp 1", "Level 1 index"), ("Chỉ số cấp 2", "Level 2 index"), ("Độ lệch", "Offset"), ("Địa chỉ thật", "Physical address"), ("lỗi trang", "page fault"),
    ("Thêm khung mà FIFO lại lỗi nhiều hơn: nghịch lý Belady.", "More frames, yet FIFO faults more: Belady's anomaly."), ("Dãy này không gặp nghịch lý Belady.", "This sequence does not show Belady's anomaly."), ("Mỗi dòng là 'xin tên cỡ' hoặc 'tra tên'.", "Each line is 'xin name size' (allocate) or 'tra name' (free)."), ("Mỗi lần xin dùng một tên khác nhau.", "Use a different name for each allocation."),
    ("Tổng chỗ trống cuối cùng của worst fit", "Total free space left by worst fit"), ("Vùng trống (đầu+cỡ)", "Free regions (start+size)"), ("Vùng lớn nhất", "Largest region"), ("Xin không được", "Failed allocations"), ("Cần đúng ba số 1 và ba số 2, xếp theo thứ tự bạn muốn.", "Give exactly three 1s and three 2s, in any order you like."),
    ("Thứ tự luồng", "Thread order"), ("Không khoá", "No lock"), ("Có khoá", "With lock"), ("Thứ tự chỉ gồm P (đặt hàng) và C (lấy hàng), tối đa 40 lượt.", "The order uses only P (produce) and C (consume), at most 40 turns."), ("Số lượt có luồng phải ngủ", "Turns with a sleeping thread"), ("Lượt", "Turn"), ("Bộ đệm", "Buffer"), ("P đang ngủ", "P asleep"), ("C đang ngủ", "C asleep"),
    ("Mỗi dòng: tên, số đang giữ rồi số cần thêm của từng loại tài nguyên.", "Each line: name, amounts held, then amounts still needed, per resource."), ("Cần ít nhất một tiến trình, và số còn lại không âm.", "Give at least one process, and amounts left that are not negative."), ("Số tiến trình chắc chắn chạy xong", "Processes guaranteed to finish"),
    ("Không an toàn: có thể bế tắc", "Unsafe: deadlock is possible"), ("Đang giữ", "Holds"), ("Cần thêm", "Still needs"), ("Số rãnh từ 0 đến 199.", "Tracks run from 0 to 199."), ("Quãng đường ngắn nhất của đầu đọc (số rãnh)", "Shortest head travel (tracks)"), ("Tổng quãng đường", "Total travel"), ("Đường đi", "Path"),
    ("Đường dẫn phải bắt đầu bằng dấu /.", "The path must start with /."), ("Vị trí này vượt cỡ tệp tối đa.", "This position is beyond the largest possible file."), ("Số lần đọc đĩa để mở tệp rồi đọc khối này", "Disk reads to open the file and read this block"), ("Loại con trỏ", "Pointer type"), ("Tệp lớn nhất", "Largest file"),
    ("trực tiếp", "direct"), ("gián tiếp một cấp", "single indirect"), ("gián tiếp hai cấp", "double indirect"), ("gián tiếp ba cấp", "triple indirect"), ("vượt cỡ tệp tối đa", "beyond the largest file"),
    # chú thích trong mã
    ("lenh: 'fork' hoặc 'in X' theo thứ tự trong chương trình. Trả về (số tiến trình, các chữ được in).", "lenh: 'fork' or 'in X' (print X) in program order. Returns (process tree, printed text)."), ("mọi tiến trình đang chạy đều gặp dòng này", "every running process reaches this line"),
    ("viec: [(tên, lúc tới, thời gian chạy)]. cach: FCFS, SJF, STCF, RR. Trả về [(tên, từ, tới)].", "viec: [(name, arrival, run time)]. cach: FCFS, SJF, STCF, RR. Returns [(name, from, to)]."), ("CPU rảnh tới khi có việc mới", "the CPU idles until a new job arrives"), ("việc ngắn nhất đứng đầu", "shortest job first"), ("dừng lại xét khi có việc mới tới", "stop and reconsider when a new job arrives"),
    ("(thời gian hoàn thành trung bình, thời gian phản hồi trung bình)", "(average turnaround time, average response time)"), ("viec: {tên: thời gian chạy}, cùng tới lúc 0. luong: lượng thời gian của từng mức, mức 0 cao nhất. nang: chu kỳ đưa mọi việc lên mức 0.", "viec: {name: run time}, all arriving at 0. luong: time allotment per level, level 0 highest. nang: period for boosting every job to level 0."),
    ("không ai bị bỏ đói mãi ở mức thấp", "nobody starves at a low level forever"), ("chưa dùng hết phần thì chạy tiếp", "allotment not used up: keep running"), ("viec: {tên: (trọng số, lát cắt)}, luôn muốn chạy. Mỗi bước chọn việc đủ điều kiện có hạn ảo sớm nhất.", "viec: {name: (weight, slice)}, always runnable. Each step picks the eligible job with the earliest virtual deadline."),
    ("thời gian ảo: chạy 1 đơn vị thì tăng 1/trọng số", "virtual time: running 1 unit adds 1/weight"), ("chưa nhận quá phần của mình", "has not received more than its share"), ("dùng hết lát cắt thì đặt hạn mới", "slice used up: set a new deadline"),
    ("Bảng trang hai cấp. thu_muc: {chỉ số 1: {chỉ số 2: khung}}. Trả về (địa chỉ thật hoặc None, các chỉ số).", "Two-level page table. thu_muc: {index 1: {index 2: frame}}. Returns (physical address or None, the indexes)."), ("bit thấp giữ nguyên", "low bits stay the same"), ("lần đọc bộ nhớ thứ nhất", "first memory read"),
    ("cach: FIFO, LRU, CLOCK, OPT. Trả về [(trang, có sẵn không, các khung)].", "cach: FIFO, LRU, CLOCK, OPT. Returns [(page, hit, frames)]."), ("vừa dùng thì về cuối hàng", "just used: move to the back"), ("bit 1: tha lần này, xoá bit", "bit is 1: spare it once, clear the bit"), ("bỏ trang lâu nhất nữa mới dùng", "evict the page used furthest in the future"),
    ("viec: [('xin', tên, cỡ) hoặc ('tra', tên)]. cach: first, best, worst. Trả về [(các vùng trống, vị trí hoặc None)].", "viec: [('xin' = allocate, name, size) or ('tra' = free, name)]. cach: first, best, worst. Returns [(free regions, position or None)]."), ("vùng trống: (đầu, cỡ), xếp theo địa chỉ", "free region: (start, size), sorted by address"), ("hai vùng liền nhau thì gộp", "merge two adjacent regions"),
    ("Hai luồng cùng làm dem = dem + 1, mỗi luồng ba bước: đọc, cộng, ghi. thu_tu: luồng nào chạy ở mỗi nhịp.", "Two threads both do dem = dem + 1, in three steps: load, add, store. thu_tu: which thread runs at each tick."), ("khoá đang bị giữ: luồng này ngủ, luồng giữ khoá chạy tiếp", "the lock is held: this thread sleeps and the holder runs on"), ("ghi xong mới mở khoá", "unlock only after the store"), ("luồng này xong rồi, nhịp dành cho luồng kia", "this thread is done, so the other one takes the tick"),
    ("Hai semaphore: con_cho đếm ô trống, co_hang đếm ô có hàng. thu_tu: 'P' đặt hàng, 'C' lấy hàng. Trả về từng bước.", "Two semaphores: con_cho counts empty slots, co_hang counts full ones. thu_tu: 'P' produces, 'C' consumes. Returns each step."), ("tới lượt thì xếp hàng, chưa làm được thì ngủ", "take a turn; if it cannot proceed, sleep"),
    ("Thuật toán chủ ngân hàng: thứ tự để mọi tiến trình đều xong, hoặc None nếu có thể bế tắc.", "Banker's algorithm: an order in which every process finishes, or None if deadlock is possible."), ("làm xong thì trả hết tài nguyên", "when it finishes it returns everything"),
    ("Thứ tự phục vụ các rãnh đĩa. cach: FCFS, SSTF, SCAN (đi lên trước), C-SCAN.", "Order in which disk tracks are served. cach: FCFS, SSTF, SCAN (moving up first), C-SCAN."), ("C-SCAN: quay về 0 rồi lại đi lên", "C-SCAN: return to 0, then move up again"),
    ("Khối thứ so_khoi của tệp nằm sau mấy lần đọc con trỏ trong inode?", "How many pointer reads lead to block so_khoi of the file?"), ("Các lần đọc đĩa để mở một tệp khi chưa có gì trong bộ đệm: inode rồi dữ liệu của từng thư mục.", "Disk reads needed to open a file with an empty cache: each directory's inode, then its data."), ("tìm tên x trong nội dung thư mục cha", "look up the name x in the parent directory's data"))
mau("Mức {1}: {2}", "Level {1}: {2}")
mau("'{1}' không phải địa chỉ 32 bit.", "'{1}' is not a 32-bit address.")
mau("Số lỗi trang của FIFO với {1} khung", "FIFO page faults with {1} frames")
mau("{1} khung", "{1} frames")
mau("Số cách xen kẽ cho kết quả sai trên {1} cách", "Interleavings that give a wrong result, out of {1}")
mau("Thứ tự này, không khoá: dem = {1}", "This order, no lock: dem = {1}")
mau("Thứ tự này, có khoá: dem = {1}", "This order, with a lock: dem = {1}")
mau("An toàn: {1}", "Safe: {1}")
mau("Khối {1}: con trỏ trực tiếp", "Block {1}: direct pointer")
for _vi, _en in (("một", "single"), ("hai", "double"), ("ba", "triple")):
    mau(f"Khối {{1}}: con trỏ gián tiếp {_vi} cấp", f"Block {{1}}: {_en} indirect pointer")

_TT, _BN, _DT, _HT = them("Tiến trình và lập lịch", "Processes and scheduling"), them("Bộ nhớ", "Memory"), them("Chạy đồng thời", "Concurrency"), them("Đĩa và hệ thống tệp", "Disks and file systems")

DANH_MUC = {
    "hdh_fork":       (them("fork: một chương trình thành nhiều tiến trình", "fork: one program becomes many processes"), _TT, "OS Ch.5", [("lenh", them("Chương trình: fork hoặc in X", "Program: fork or in X (print X)"), "in A\nfork\nin B\nfork\nin C")], _chay_fork),
    "hdh_lap_lich":   (them("Lập lịch CPU: FCFS, SJF, STCF, RR", "CPU scheduling: FCFS, SJF, STCF, RR"), _TT, "OS Ch.7", [("viec", them("Việc: tên, lúc tới, thời gian chạy", "Job: name, arrival, run time"), "A 0 100\nB 10 10\nC 10 10"), ("luong", them("Lượng thời gian của RR", "RR time slice"), 10)], _chay_lap_lich),
    "hdh_mlfq":       (them("Hàng đợi phản hồi nhiều mức (MLFQ)", "Multi-level feedback queue (MLFQ)"), _TT, "OS Ch.8", [("viec", them("Việc: tên, thời gian chạy", "Job: name, run time"), "dai 14\nngan1 2\nngan2 3"), ("luong", them("Lượng thời gian của từng mức", "Time allotment per level"), "2 4 8"), ("nang", them("Chu kỳ đưa mọi việc lên mức cao (0 là không)", "Boost period (0 for none)"), 0)], _chay_mlfq),
    "hdh_eevdf":      (them("EEVDF: bộ lập lịch của Linux hiện nay", "EEVDF: today's Linux scheduler"), _TT, "LK sched-eevdf; OS Ch.9", [("viec", them("Việc: tên, trọng số, lát cắt", "Job: name, weight, slice"), "go-phim 1 1\nbien-dich 1 4\nsao-luu 2 4"), ("buoc", them("Số nhịp", "Ticks"), 40)], _chay_eevdf),
    "hdh_bang_trang": (them("Bảng trang hai cấp", "Two-level page tables"), _BN, "OS Ch.18, 20", [("bang", them("Ánh xạ: chỉ số cấp 1, cấp 2, khung", "Mapping: level 1 index, level 2 index, frame"), "0 0 5\n0 1 9\n1 3 2"), ("dia_chi", them("Địa chỉ ảo cần dịch", "Virtual addresses to translate"), "0x1ABC 0x403010 0x2000 0x800000")], _chay_bang_trang),
    "hdh_thay_trang": (them("Thay trang: đồng hồ và nghịch lý Belady", "Page replacement: clock and Belady's anomaly"), _BN, "OS Ch.22", [("trang", them("Dãy trang được dùng", "Page reference string"), "1 2 3 4 1 2 5 1 2 3 4 5"), ("khung", them("Số khung", "Frames"), 3)], _chay_thay_trang),
    "hdh_cap_phat":   (them("malloc bên trong: chọn vùng trống nào?", "Inside malloc: which free region?"), _BN, "OS Ch.17", [("co", them("Cỡ vùng nhớ", "Heap size"), 100), ("viec", them("Việc: xin tên cỡ, hoặc tra tên", "Requests: xin name size (allocate), or tra name (free)"), "xin a 20\nxin b 10\nxin c 30\nxin d 15\ntra b\ntra c\nxin e 25\nxin f 12")], _chay_cap_phat),
    "hdh_tranh_chap": (them("Tranh chấp dữ liệu và khoá", "Race conditions and locks"), _DT, "OS Ch.26, 28", [("thu_tu", them("Luồng chạy ở từng nhịp (1 hoặc 2)", "Thread running at each tick (1 or 2)"), "1 1 2 2 2 1")], _chay_tranh_chap),
    "hdh_semaphore":  (them("Semaphore: người đặt hàng và người lấy hàng", "Semaphores: producer and consumer"), _DT, "OS Ch.31", [("suc", them("Số ô của bộ đệm", "Buffer slots"), 2), ("thu_tu", them("Thứ tự tới lượt (P đặt, C lấy)", "Order of turns (P produces, C consumes)"), "C P P P P C C C")], _chay_semaphore),
    "hdh_be_tac":     (them("Bế tắc và thuật toán chủ ngân hàng", "Deadlock and the banker's algorithm"), _DT, "OS Ch.32", [("con", them("Tài nguyên còn trống", "Free resources"), "3 3 2"), ("tt", them("Tiến trình: tên, đang giữ, cần thêm", "Process: name, held, still needed"), "P0 0 1 0 7 4 3\nP1 2 0 0 1 2 2\nP2 3 0 2 6 0 0\nP3 2 1 1 0 1 1\nP4 0 0 2 4 3 1")], _chay_be_tac),
    "hdh_dia":        (them("Lập lịch đĩa: SSTF và thang máy", "Disk scheduling: SSTF and the elevator"), _HT, "OS Ch.37", [("ranh", them("Các rãnh cần đọc", "Tracks requested"), "98 183 37 122 14 124 65 67"), ("dau", them("Đầu đọc đang ở rãnh", "Head starts at track"), 53)], _chay_dia),
    "hdh_inode":      (them("inode: mở một tệp mất mấy lần đọc đĩa?", "inode: how many disk reads to open a file?"), _HT, "OS Ch.40", [("duong", them("Đường dẫn", "Path"), "/home/an/bai.txt"), ("kb", them("Đọc ở vị trí (KB)", "Read at position (KB)"), 5000)], _chay_inode),
}
