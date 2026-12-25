"""Kiến trúc máy tính: từ bit, mạch số, bộ lệnh tới đường ống, bộ nhớ và đĩa.

PH: Patterson & Hennessy, Computer Organization and Design (4th ed.)
PP: Patt & Patel, Introduction to Computing Systems (2nd ed.)
Tham số mặc định là ví dụ in trong hai sách."""

import re

from ._chung import chuoi, day_so, so_nguyen


def _nhi_phan(x, n):
    return format(x % 2 ** n, f"0{n}b")


def _cac_dong(p, ten, mac_dinh, toi_da=12):
    ds = [d.strip() for d in chuoi(p, ten, mac_dinh, 1500).split("\n") if d.strip()]
    if not 1 <= len(ds) <= toi_da:
        raise ValueError(f"Cần từ 1 đến {toi_da} dòng.")
    return ds


# ---------- Bit và số ----------
def ma_bu_hai(x, n):
    """Viết số nguyên x bằng n bit bù hai, bit cao nhất đứng đầu."""
    if x < 0:
        x += 2 ** n                    # bằng đảo mọi bit của |x| rồi cộng 1
    bit = []
    for _ in range(n):
        bit.insert(0, x % 2)
        x //= 2
    return bit


def giai_bu_hai(bit):
    """Giá trị của dãy bit bù hai: bit đầu mang trọng số âm."""
    gia_tri = -bit[0]
    for b in bit[1:]:
        gia_tri = gia_tri * 2 + b
    return gia_tri


def cong_bu_hai(a, b):
    """Cộng hai dãy bit cùng độ dài từ phải sang trái. Trả về (tổng, có tràn số không)."""
    tong, nho = [0] * len(a), 0
    for i in range(len(a) - 1, -1, -1):
        s = a[i] + b[i] + nho
        tong[i], nho = s % 2, s // 2
    tran = a[0] == b[0] and tong[0] != a[0]      # hai số cùng dấu mà tổng khác dấu
    return tong, tran


def _chay_bu_hai(p):
    n = so_nguyen(p, "n", 5, 2, 16)
    lo, hi = -2 ** (n - 1), 2 ** (n - 1) - 1
    x, y = so_nguyen(p, "x", 9, lo, hi), so_nguyen(p, "y", 11, lo, hi)
    a, b = ma_bu_hai(x, n), ma_bu_hai(y, n)
    tong, tran = cong_bu_hai(a, b)
    viet = lambda bit: "".join(map(str, bit))
    return {"so_luong": giai_bu_hai(tong), "cong_thuc": f"Kết quả {n} bit của {x} + {y}. Miền biểu diễn: {lo} tới {hi}",
            "ket_qua": ["Tràn số: kết quả sai" if tran else "Không tràn số"],
            "bang": {"cot": ["Giá trị", "Bù hai", "Giá trị"], "hang": [["x", viet(a), x], ["y", viet(b), y], ["x + y", viet(tong), giai_bu_hai(tong)]]}}


def ma_float(x):
    """Mã số thực thành 32 bit IEEE 754: 1 bit dấu, 8 bit số mũ, 23 bit phần lẻ."""
    if x == 0:
        return 0
    dau, m, mu = int(x < 0), abs(x), 0
    while m >= 2:                      # chuẩn hoá về dạng 1,xxx nhân 2^mu
        m, mu = m / 2, mu + 1
    while m < 1:
        m, mu = m * 2, mu - 1
    phan_le, m = 0, m - 1              # số 1 đứng đầu không cần lưu
    for _ in range(23):
        m *= 2
        phan_le = phan_le * 2 + int(m)
        m -= int(m)
    tu = (dau * 2 ** 8 + mu + 127) * 2 ** 23 + phan_le
    if m > 0.5 or m == 0.5 and phan_le % 2:      # làm tròn tới số gần nhất
        tu += 1
    return tu


def giai_float(tu):
    """Đọc lại 32 bit thành số thực."""
    dau, mu, phan_le = tu >> 31, tu >> 23 & 255, tu % 2 ** 23
    if mu == 255:
        return float("nan") if phan_le else (-1) ** dau * float("inf")
    if mu == 0:                        # số rất nhỏ: không có số 1 đứng đầu
        return (-1) ** dau * phan_le / 2 ** 23 * 2.0 ** -126
    return (-1) ** dau * (1 + phan_le / 2 ** 23) * 2.0 ** (mu - 127)


def _chay_float(p):
    try:
        x = float(chuoi(p, "x", "-6.625", 40).replace(",", "."))
    except ValueError:
        raise ValueError("Hãy nhập một số thực, ví dụ -6.625.")
    if x and not 2.0 ** -126 <= abs(x) <= 3.4e38:
        raise ValueError("Số phải bằng 0 hoặc có độ lớn từ 1.2e-38 tới 3.4e38.")
    tu = ma_float(x)
    b, lai = f"{tu:032b}", giai_float(tu)
    return {"so_luong": f"0x{tu:08X}", "cong_thuc": f"Mã IEEE 754 độ chính xác đơn của {x}",
            "bang": {"cot": ["Trường", "Bit", "Giá trị"], "hang": [["Dấu", b[0], "−" if tu >> 31 else "+"], ["Số mũ", b[1:9], int(b[1:9], 2) - 127 if x else 0], ["Phần lẻ", b[9:], f"{(tu % 2 ** 23) / 2 ** 23:.10g}"]]},
            "ket_qua": [f"Đọc lại được: {lai!r}", f"Sai số do làm tròn: {abs(lai - x):.3g}"]}


def nhan_tuan_tu(so_bi_nhan, so_nhan, n):
    """Nhân hai số n bit như phần cứng: chỉ cộng và dịch bit."""
    tich, nhat_ky = 0, []
    for _ in range(n):
        cong = so_nhan % 2             # bit cuối của số nhân
        if cong:
            tich += so_bi_nhan
        so_bi_nhan <<= 1
        so_nhan >>= 1
        nhat_ky.append((cong, so_nhan, so_bi_nhan, tich))
    return tich, nhat_ky


def _chay_nhan(p):
    n = so_nguyen(p, "n", 4, 2, 16)
    a, b = so_nguyen(p, "a", 2, 0, 2 ** n - 1), so_nguyen(p, "b", 3, 0, 2 ** n - 1)
    tich, nhat_ky = nhan_tuan_tu(a, b, n)
    hang = [[0, "—", _nhi_phan(b, n), _nhi_phan(a, 2 * n), _nhi_phan(0, 2 * n)]]
    hang += [[i, "+" if c else "0", _nhi_phan(sn, n), _nhi_phan(sbn, 2 * n), _nhi_phan(t, 2 * n)] for i, (c, sn, sbn, t) in enumerate(nhat_ky, 1)]
    return {"so_luong": tich, "cong_thuc": f"{a} × {b} sau {n} vòng cộng và dịch",
            "bang": {"cot": ["Vòng", "Cộng", "Số nhân", "Số bị nhân", "Tích"], "hang": hang}}


# ---------- Mạch số ----------
def bo_cong_day_du(a, b, nho):
    """Bộ cộng đầy đủ một bit, dựng từ cổng XOR, AND, OR."""
    tong = a ^ b ^ nho
    nho_ra = a & b | a & nho | b & nho
    return tong, nho_ra


def cong_tru(a, b, tru):
    """Nối n bộ cộng một bit. Để trừ: đảo mọi bit của b và cho nhớ vào bằng 1."""
    n, nho = len(a), tru
    tong = [0] * n
    for i in range(n - 1, -1, -1):
        tong[i], nho = bo_cong_day_du(a[i], b[i] ^ tru, nho)
    return tong, nho


def _chay_bo_cong(p):
    n = so_nguyen(p, "n", 8, 2, 16)
    a, b = so_nguyen(p, "a", 13, 0, 2 ** n - 1), so_nguyen(p, "b", 5, 0, 2 ** n - 1)
    tru = so_nguyen(p, "tru", 1, 0, 1)
    tong, nho = cong_tru([int(c) for c in _nhi_phan(a, n)], [int(c) for c in _nhi_phan(b, n)], tru)
    bit = "".join(map(str, tong))
    return {"so_luong": int(bit, 2), "cong_thuc": f"{a} {'−' if tru else '+'} {b}, lấy {n} bit cuối",
            "ket_qua": [f"  {_nhi_phan(a, n)}", f"{'−' if tru else '+'} {_nhi_phan(b, n)}", f"= {bit}", f"Nhớ ra: {nho}"]}


def den_bao(cong_tac):
    """Máy trạng thái của biển báo năm đèn: hai bit q1, q0 nhớ trạng thái, mỗi nhịp đồng hồ đổi một lần."""
    q1, q0, nhat_ky = 0, 0, []
    for bat in cong_tac:
        den = [bat & (q1 | q0), bat & q1, bat & q1 & q0]      # nhóm đèn 1–2, 3–4 và đèn 5
        nhat_ky.append((bat, q1, q0, den))
        q1, q0 = bat & (q1 ^ q0), bat & (1 - q0)
    return nhat_ky


def _chay_den(p):
    ct = chuoi(p, "cong_tac", "1111101111", 40).replace(" ", "")
    if not re.fullmatch("[01]+", ct):
        raise ValueError("Công tắc là dãy 0 và 1, ví dụ 1111101111.")
    nk = den_bao([int(c) for c in ct])
    return {"so_luong": sum(d[2] for *_, d in nk), "cong_thuc": f"Số nhịp cả năm đèn cùng sáng trong {len(nk)} nhịp",
            "bang": {"cot": ["Nhịp", "Công tắc", "Trạng thái", "Đèn 1–2", "Đèn 3–4", "Đèn 5"],
                     "hang": [[i, bat, f"{q1}{q0}", *("●" if x else "○" for x in d)] for i, (bat, q1, q0, d) in enumerate(nk)]}}


# ---------- Bộ lệnh ----------
def mo_rong_dau(x, n):
    """Đọc n bit thấp của x như số bù hai."""
    x %= 2 ** n
    return x - 2 ** n if x >= 2 ** (n - 1) else x


def chay_lc3(bo_nho, pc, toi_da=300):
    """Vòng lệnh của LC-3: nạp, giải mã, thực hiện, tới khi gặp HALT."""
    r, dau, so_lenh = [0] * 8, 0, 0
    while so_lenh < toi_da:
        lenh = bo_nho.get(pc, 0)
        pc, so_lenh = pc + 1, so_lenh + 1
        ma, d, s = lenh >> 12, lenh >> 9 & 7, lenh >> 6 & 7
        xa, gan = pc + mo_rong_dau(lenh, 9), r[s] + mo_rong_dau(lenh, 6)
        if ma == 15:                   # TRAP: ở đây chỉ dùng để dừng
            break
        if ma == 0:                    # BR: ba bit n, z, p chọn điều kiện
            if d & (4 if dau < 0 else 2 if dau == 0 else 1):
                pc = xa
        elif ma == 12:                 # JMP
            pc = r[s]
        elif ma in (3, 7):             # ST, STR
            bo_nho[(xa if ma == 3 else gan) % 65536] = r[d]
        else:
            if ma in (1, 5):           # ADD, AND: bit 5 bằng 1 thì toán hạng hai là hằng số
                y = mo_rong_dau(lenh, 5) if lenh & 32 else r[lenh & 7]
                kq = r[s] + y if ma == 1 else r[s] & y
            elif ma == 9:              # NOT
                kq = ~r[s]
            elif ma == 14:             # LEA
                kq = xa
            elif ma in (2, 6):         # LD, LDR
                kq = bo_nho.get((xa if ma == 2 else gan) % 65536, 0)
            else:
                raise ValueError(f"Chưa hỗ trợ mã lệnh {ma:04b}.")
            r[d] = kq % 65536
            dau = mo_rong_dau(kq, 16)
    return r, so_lenh


_MA_MAY = "2207 2405 56E0 16C2 127F 03FD F025 007B 0006"


def _chay_lc3(p):
    try:
        goc = int(chuoi(p, "goc", "3050", 6).strip().lstrip("xX"), 16)
        o = [int(t, 16) for t in chuoi(p, "ma", _MA_MAY, 400).split()]
    except ValueError:
        raise ValueError("Địa chỉ và mã máy viết bằng hệ 16, mỗi lệnh bốn chữ số.")
    if not 1 <= len(o) <= 60 or max(o) > 65535 or min(o) < 0 or not 0 <= goc <= 65000:
        raise ValueError("Cần từ 1 đến 60 lệnh 16 bit.")
    bo_nho = {goc + i: x for i, x in enumerate(o)}
    r, so_lenh = chay_lc3(bo_nho, goc)
    return {"so_luong": so_lenh, "cong_thuc": "Số lệnh đã thực hiện",
            "ket_qua": ["Đã dừng lại sau 300 lệnh vì chương trình chưa gặp HALT."] if so_lenh >= 300 else [],
            "bang": {"cot": ["Thanh ghi", "Hệ 16", "Giá trị"], "hang": [[f"R{i}", f"x{x:04X}", mo_rong_dau(x, 16)] for i, x in enumerate(r)]}}


def lap_bang_nhan(chuong_trinh, goc):
    """Lượt 1: ghi địa chỉ của từng nhãn."""
    bang, dia_chi = {}, goc
    for nhan, _lenh, _toan_hang in chuong_trinh:
        if nhan:
            bang[nhan] = dia_chi
        dia_chi += 1
    return bang


MA_LENH = {"ADD": 1, "AND": 5, "NOT": 9, "LD": 2, "ST": 3, "LEA": 14, "LDR": 6, "STR": 7, "JMP": 12, "TRAP": 15}


def dich_lenh(lenh, th, dia_chi, bang):
    """Lượt 2: dịch một lệnh LC-3 thành 16 bit. Thanh ghi viết R0–R7, hằng số viết #5 hoặc x25."""
    def so(t, n):
        gia_tri = bang[t] - dia_chi - 1 if t in bang else int(t[1:], 16 if t[0] == "x" else 10)
        if not -2 ** (n - 1) <= gia_tri < 2 ** (n if n in (8, 16) else n - 1):
            raise ValueError(f"Giá trị {t} không vừa {n} bit.")
        return gia_tri % 2 ** n

    if lenh == ".FILL":
        return bang[th[0]] if th[0] in bang else so(th[0], 16)
    if lenh.startswith("BR"):
        dk = lenh[2:] or "nzp"
        return sum(b for c, b in (("n", 4), ("z", 2), ("p", 1)) if c in dk) << 9 | so(th[0], 9)
    ma = MA_LENH[lenh] << 12
    if lenh == "TRAP":
        return ma | so(th[0], 8)
    if lenh == "JMP":
        return ma | int(th[0][1]) << 6
    ma |= int(th[0][1]) << 9
    if lenh in ("LD", "ST", "LEA"):
        return ma | so(th[1], 9)       # khoảng cách tính từ lệnh kế tiếp
    ma |= int(th[1][1]) << 6
    if lenh == "NOT":
        return ma | 63
    if lenh in ("LDR", "STR"):
        return ma | so(th[2], 6)
    return ma | (int(th[2][1]) if th[2][0] == "R" else 32 | so(th[2], 5))


_SO_TOAN_HANG = {"ADD": 3, "AND": 3, "NOT": 2, "LDR": 3, "STR": 3, "LD": 2, "ST": 2, "LEA": 2, "JMP": 1, "TRAP": 1, ".FILL": 1}
_HOP_NGU = """      LD   R1, SIX
      LD   R2, NUMBER
      AND  R3, R3, #0
AGAIN ADD  R3, R3, R2
      ADD  R1, R1, #-1
      BRp  AGAIN
      TRAP x25
NUMBER .FILL #123
SIX   .FILL x0006"""


def _doc_hop_ngu(van_ban):
    """Tách mỗi dòng thành (nhãn, lệnh, toán hạng); chú thích sau dấu ; bị bỏ."""
    ds = []
    for d in van_ban.split("\n"):
        t = d.split(";")[0].replace(",", " ").split()
        if not t:
            continue
        la_lenh = lambda x: x in _SO_TOAN_HANG or bool(re.fullmatch("BRn?z?p?", x))
        nhan = "" if la_lenh(t[0]) else t.pop(0)
        th = t[1:]
        reg = {"ADD": 2, "AND": 2, "NOT": 2, "LDR": 2, "STR": 2, "LD": 1, "ST": 1, "LEA": 1, "JMP": 1}.get(t[0] if t else "", 0)
        if (not t or not la_lenh(t[0]) or len(th) != _SO_TOAN_HANG.get(t[0], 1)
                or not all(re.fullmatch("R[0-7]", x) for x in th[:reg])
                or not all(re.fullmatch(r"R[0-7]|#-?\d{1,6}|x-?[0-9A-Fa-f]{1,4}|[A-Za-z]\w*", x) for x in th[reg:])):
            raise ValueError(f"Không đọc được dòng: {d.strip()}")
        ds.append((nhan, t[0], th))
    if not 1 <= len(ds) <= 40:
        raise ValueError("Cần từ 1 đến 40 lệnh.")
    return ds


def _chay_hop_ngu(p):
    try:
        goc = int(chuoi(p, "goc", "3050", 6).strip().lstrip("xX"), 16)
    except ValueError:
        raise ValueError("Địa chỉ bắt đầu viết bằng hệ 16, ví dụ 3050.")
    if not 0 <= goc <= 65000:
        raise ValueError("Địa chỉ bắt đầu viết bằng hệ 16, ví dụ 3050.")
    ct = _doc_hop_ngu(chuoi(p, "ma", _HOP_NGU, 2000))
    bang, hang = lap_bang_nhan(ct, goc), []
    for i, (nhan, lenh, th) in enumerate(ct):
        try:
            tu = dich_lenh(lenh, th, goc + i, bang)
        except (ValueError, IndexError) as e:
            raise ValueError(str(e) if "bit" in str(e) else f"Nhãn chưa khai báo ở lệnh: {lenh} {', '.join(th)}")
        hang.append([f"x{goc + i:04X}", nhan, f"{lenh} {', '.join(th)}", f"{tu:016b}", f"{tu:04X}"])
    return {"so_luong": len(hang), "cong_thuc": "Số từ 16 bit được sinh ra",
            "ket_qua": [f"{t} = x{x:04X}" for t, x in bang.items()],
            "bang": {"cot": ["Địa chỉ", "Nhãn", "Hợp ngữ", "Mã máy", "Hệ 16"], "hang": hang}}


OP_MIPS = {"addi": 8, "lw": 35, "sw": 43, "beq": 4}
FUNCT_MIPS = {"add": 32, "sub": 34, "and": 36, "or": 37, "slt": 42}


def ma_hoa_mips(ten, rs, rt, rd, so):
    """Ghép các trường của một lệnh MIPS thành số 32 bit."""
    if ten in FUNCT_MIPS:              # dạng R: op = 0, trường funct chọn phép tính
        truong = [(0, 6), (rs, 5), (rt, 5), (rd, 5), (0, 5), (FUNCT_MIPS[ten], 6)]
    else:                              # dạng I: 16 bit cuối là hằng số hoặc địa chỉ
        truong = [(OP_MIPS[ten], 6), (rs, 5), (rt, 5), (so % 2 ** 16, 16)]
    tu = 0
    for gia_tri, rong in truong:
        tu = tu << rong | gia_tri
    return tu


_REG = {t: i for i, t in enumerate("zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}


def _doc_mips(d):
    """Trả về (tên, rs, rt, rd, hằng số) của một dòng hợp ngữ MIPS."""
    loi = ValueError(f"Không đọc được lệnh MIPS: {d}")
    t = d.split("#")[0].replace(",", " ").replace("(", " ").replace(")", " ").split()
    try:
        ten = t[0]
        r = lambda i: _REG[t[i][1:]] if t[i][0] == "$" else _REG[""]
        if len(t) != 4:
            raise loi
        if ten in FUNCT_MIPS:
            return ten, r(2), r(3), r(1), 0
        if ten in ("lw", "sw"):
            kq = ten, r(3), r(1), 0, int(t[2])
        elif ten == "beq":
            kq = ten, r(1), r(2), 0, int(t[3])
        elif ten == "addi":
            kq = ten, r(2), r(1), 0, int(t[3])
        else:
            raise loi
    except (KeyError, IndexError, ValueError):
        raise loi from None
    if not -32768 <= kq[4] <= 32767:
        raise ValueError("Hằng số phải vừa 16 bit, từ -32768 tới 32767.")
    return kq


_MIPS = "lw $t0, 1200($t1)\nadd $t0, $s2, $t0\nsw $t0, 1200($t1)"


def _chay_mips(p):
    hang = []
    for d in _cac_dong(p, "ma", _MIPS):
        lenh = _doc_mips(d)
        tu = ma_hoa_mips(*lenh)
        b = f"{tu:032b}"
        cat = (6, 11, 16, 21, 26, 32) if lenh[0] in FUNCT_MIPS else (6, 11, 16, 32)
        hang.append([d, "R" if lenh[0] in FUNCT_MIPS else "I", " ".join(b[i:j] for i, j in zip((0,) + cat, cat)), f"0x{tu:08X}"])
    return {"so_luong": hang[0][3], "cong_thuc": "Mã máy của lệnh đầu tiên",
            "bang": {"cot": ["Lệnh", "Dạng", "Các trường", "Hệ 16"], "hang": hang}}


# ---------- Hiệu năng ----------
def thoi_gian_cpu(so_lenh, cpi, tan_so):
    """Thời gian CPU = số lệnh × CPI × thời gian một chu kỳ. Trả về (số chu kỳ, CPI trung bình, thời gian)."""
    chu_ky = 0
    for c, k in zip(so_lenh, cpi):
        chu_ky += c * k
    cpi_tb = chu_ky / sum(so_lenh)
    return chu_ky, cpi_tb, chu_ky / tan_so


def _chay_hieu_nang(p):
    cpi = day_so(p, "cpi", "1 2 3", 8, float, 1)
    ghz = so_nguyen(p, "ghz", 1, 1, 10)
    hang = []
    for i, d in enumerate(_cac_dong(p, "so_lenh", "2 1 2\n4 1 1"), 1):
        c = day_so({"so_lenh": d}, "so_lenh", "2 1 2", 8)
        if len(c) != len(cpi) or min(c) < 0 or not sum(c) or min(cpi) <= 0:
            raise ValueError("Mỗi dòng cần đủ số lệnh không âm cho từng loại, và CPI phải dương.")
        ck, tb, tg = thoi_gian_cpu(c, cpi, ghz)
        hang.append([i, sum(c), f"{ck:g}", f"{tb:.3g}", f"{tg:.4g}"])
    nhanh = min(hang, key=lambda h: float(h[4]))
    return {"so_luong": nhanh[0], "cong_thuc": "Số thứ tự của đoạn mã chạy nhanh nhất",
            "bang": {"cot": ["Đoạn mã", "Số lệnh", "Số chu kỳ", "CPI trung bình", "Thời gian (ns)"], "hang": hang}}


def amdahl(tong, phan, cac_lan):
    """Tăng tốc riêng phần chiếm `phan` giây lên n lần thì cả chương trình nhanh lên mấy lần?"""
    kq = []
    for n in cac_lan:
        moi = phan / n + (tong - phan)           # phần không cải tiến giữ nguyên
        kq.append((n, moi, tong / moi))
    return kq


def _chay_amdahl(p):
    tong = so_nguyen(p, "tong", 100, 1, 10 ** 6)
    phan = so_nguyen(p, "phan", 80, 0, tong)
    lan = day_so(p, "lan", "2 4 8 16 100 1000", 20, int, 1)
    if min(lan) < 1:
        raise ValueError("Số lần tăng tốc phải từ 1 trở lên.")
    kq = amdahl(tong, phan, lan)
    gioi_han = f"{tong / (tong - phan):.4g}" if tong > phan else "∞"
    return {"so_luong": gioi_han, "cong_thuc": "Giới hạn tăng tốc của cả chương trình, dù cải tiến phần đó bao nhiêu",
            "bang": {"cot": ["Tăng tốc phần đó", "Thời gian mới (giây)", "Cả chương trình nhanh lên"], "hang": [[f"{n}×", f"{m:.4g}", f"{t:.4g}×"] for n, m, t in kq]}}


# ---------- Đường ống ----------
def xep_duong_ong(chuong_trinh, chuyen_tiep):
    """chuong_trinh: [(tên lệnh, thanh ghi đích, [thanh ghi nguồn])]. Trả về chu kỳ mỗi lệnh vào tầng EX."""
    ex, ghi_cuoi = [], {}
    for i, (ten, dich, nguon) in enumerate(chuong_trinh):
        luc = ex[-1] + 1 if ex else 3
        for k, x in enumerate(nguon):
            if x not in ghi_cuoi:
                continue
            j = ghi_cuoi[x]
            if not chuyen_tiep:
                cho = 3                # đợi lệnh trước ghi thanh ghi ở tầng WB
            elif chuong_trinh[j][0] == "lw":
                cho = 2                # dữ liệu chỉ có sau tầng MEM
            else:
                cho = 1                # lấy thẳng từ đầu ra của ALU
            if chuyen_tiep and ten == "sw" and k == 0:
                cho -= 1               # giá trị cần lưu tới tầng MEM mới dùng
            luc = max(luc, ex[j] + cho)
        ex.append(luc)
        if dich:
            ghi_cuoi[dich] = i
    return ex


_DUONG_ONG = "lw $t1, 0($t0)\nlw $t2, 4($t0)\nadd $t3, $t1, $t2\nsw $t3, 12($t0)\nlw $t4, 8($t0)\nadd $t5, $t1, $t4\nsw $t5, 16($t0)"


def _chay_duong_ong(p):
    dong = _cac_dong(p, "ma", _DUONG_ONG)
    chuyen_tiep = so_nguyen(p, "chuyen_tiep", 1, 0, 1)
    ct = []
    for d in dong:
        ten, rs, rt, rd, _ = _doc_mips(d)
        if ten == "beq":
            raise ValueError("Bài này chỉ xét lệnh tính toán, lw và sw.")
        dich, nguon = {"lw": (rt, [rs]), "sw": (0, [rt, rs]), "addi": (rt, [rs])}.get(ten, (rd, [rs, rt]))
        ct.append((ten, dich, nguon))            # $zero là số 0: không ai ghi được
    ex = xep_duong_ong(ct, chuyen_tiep)
    tong, hang = ex[-1] + 2, []
    for i, (d, e) in enumerate(zip(dong, ex)):
        o = [""] * tong
        vao = ex[i - 1] - 1 if i else 1
        o[vao - 1:e - 2] = ["IF"] + ["–"] * (e - 2 - vao)
        o[e - 2:e + 2] = ["ID", "EX", "MEM", "WB"]
        hang.append([d] + o)
    return {"so_luong": tong, "cong_thuc": f"Số chu kỳ để chạy xong {len(ct)} lệnh, trong đó có {tong - len(ct) - 4} chu kỳ chờ",
            "bang": {"cot": ["Lệnh"] + list(range(1, tong + 1)), "hang": hang}}


def du_doan_re(ket_qua, so_bit):
    """Bộ đếm bão hoà so_bit bit: nửa trên đoán là rẽ, đoán xong mới biết kết quả thật để sửa. Trả về các lần đoán sai."""
    lon_nhat, dem, sai = 2 ** so_bit - 1, 0, []
    for i, re_that in enumerate(ket_qua):
        doan = dem > lon_nhat // 2
        if doan != re_that:
            sai.append(i)
        if re_that:
            dem = min(dem + 1, lon_nhat)
        else:
            dem = max(dem - 1, 0)
    return sai


def _chay_du_doan(p):
    mau = chuoi(p, "mau", "TTTTTTTTTN", 40).replace(" ", "").upper()
    if not re.fullmatch("[TN]+", mau):
        raise ValueError("Kết quả rẽ nhánh là dãy T (rẽ) và N (không rẽ).")
    lan = so_nguyen(p, "lan", 5, 1, 20)
    ds = [c == "T" for c in mau] * lan
    hang = []
    for bit in (1, 2, 3):
        sai = du_doan_re(ds, bit)
        cuoi = sum(i >= len(ds) - len(mau) for i in sai)
        hang.append([bit, len(sai), f"{100 - 100 * len(sai) / len(ds):.1f}%", f"{100 - 100 * cuoi / len(mau):.1f}%"])
    return {"so_luong": hang[1][3], "cong_thuc": "Tỉ lệ đoán đúng của bộ 2 bit ở lượt lặp cuối",
            "bang": {"cot": ["Số bit", "Số lần sai", "Đúng cả quá trình", "Đúng ở lượt cuối"], "hang": hang}}


# ---------- Bộ nhớ và lưu trữ ----------
def cache_tap(dia_chi, so_tap, so_duong):
    """Cache kết hợp tập, thay khối lâu chưa dùng nhất (LRU). so_duong = 1 là ánh xạ trực tiếp."""
    tap = [[] for _ in range(so_tap)]
    trung = []
    for x in dia_chi:
        i = x % so_tap
        trung.append(x in tap[i])
        if x in tap[i]:
            tap[i].remove(x)
        elif len(tap[i]) == so_duong:
            tap[i].pop(0)              # đầu danh sách là khối lâu chưa dùng nhất
        tap[i].append(x)
    return trung, tap


def _chay_cache_tap(p):
    ds = day_so(p, "dia_chi", "22 26 22 26 16 3 16 18 16", 60, int, 1)
    if min(ds) < 0:
        raise ValueError("Địa chỉ khối không được âm.")
    so_tap, so_duong = so_nguyen(p, "so_tap", 8, 1, 64), so_nguyen(p, "so_duong", 1, 1, 16)
    trung, _ = cache_tap(ds, so_tap, so_duong)
    return {"so_luong": trung.count(False), "cong_thuc": f"Số lần trượt trong {len(ds)} lần truy cập, tỉ lệ trượt {100 * trung.count(False) / len(ds):.1f}%",
            "bang": {"cot": ["Khối", "Tập", "Thẻ", "Kết quả"], "hang": [[x, x % so_tap, x // so_tap, "trúng" if t else "trượt"] for x, t in zip(ds, trung)]}}


def dich_dia_chi(dia_chi, bang_trang, suc_chua_tlb, co_trang):
    """Đổi địa chỉ ảo ra địa chỉ thật: hỏi TLB trước, rồi bảng trang, cuối cùng mới lấy trang từ đĩa."""
    tlb, kq = {}, []
    for x in dia_chi:
        trang, lech = divmod(x, co_trang)
        if trang in tlb:
            loai = "TLB"
            khung = tlb.pop(trang)     # đưa xuống cuối: vừa dùng xong
        else:
            loai = "bảng trang" if trang in bang_trang else "lỗi trang"
            if trang not in bang_trang:          # hệ điều hành nạp trang vào khung trống kế tiếp
                bang_trang[trang] = max(bang_trang.values(), default=-1) + 1
            khung = bang_trang[trang]
            if len(tlb) == suc_chua_tlb:
                del tlb[next(iter(tlb))]
        tlb[trang] = khung
        kq.append((x, trang, lech, loai, khung * co_trang + lech))
    return kq


def _chay_bo_nho_ao(p):
    try:
        ds = [int(t, 16) for t in chuoi(p, "dia_chi", "1A2C 1FF0 2004 3ABC 1000 5010", 600).split()]
        bang = {int(a): int(b) for a, b in (t.split("=") for t in chuoi(p, "bang", "1=5 2=9 3=4", 400).split())}
    except ValueError:
        raise ValueError("Địa chỉ viết hệ 16; bảng trang viết trang=khung, ví dụ 1=5 2=9.")
    if not 1 <= len(ds) <= 60 or min(ds) < 0 or max(ds) >= 2 ** 32 or any(min(m) < 0 or max(m) >= 2 ** 20 for m in bang.items()):
        raise ValueError("Cần từ 1 đến 60 địa chỉ 32 bit; số trang và số khung dưới 2^20.")
    kq = dich_dia_chi(ds, bang, so_nguyen(p, "tlb", 2, 1, 16), 4096)
    dem = [k[3] for k in kq]
    return {"so_luong": dem.count("TLB"), "cong_thuc": f"Số lần trúng TLB trong {len(ds)} lần truy cập; {dem.count('lỗi trang')} lần lỗi trang",
            "bang": {"cot": ["Địa chỉ ảo", "Số trang", "Độ lệch", "Tìm thấy ở", "Địa chỉ thật"], "hang": [[f"0x{x:X}", t, f"0x{l:03X}", loai, f"0x{that:X}"] for x, t, l, loai, that in kq]}}


def xep_raid5(khoi, so_dia):
    """Rải các khối lên đĩa; mỗi hàng có một khối chẵn lẻ (XOR cả hàng), nằm xoay vòng qua các đĩa."""
    bang = []
    for dau in range(0, len(khoi), so_dia - 1):
        hang = khoi[dau:dau + so_dia - 1]
        chan_le = 0
        for x in hang:
            chan_le ^= x
        hang.insert(so_dia - 1 - len(bang) % so_dia, chan_le)
        bang.append(hang)
    return bang


def khoi_phuc(bang, hong):
    """Tính lại đĩa hỏng: XOR các khối còn lại trên cùng hàng."""
    kq = []
    for hang in bang:
        x = 0
        for d, v in enumerate(hang):
            if d != hong:
                x ^= v
        kq.append(x)
    return kq


def _chay_raid(p):
    khoi = day_so(p, "khoi", "65 66 67 68 69 70 71 72 73 74 75 76", 60, int, 1)
    so_dia = so_nguyen(p, "so_dia", 5, 3, 8)
    hong = so_nguyen(p, "hong", 2, 1, so_dia)
    if min(khoi) < 0 or max(khoi) > 255:
        raise ValueError("Mỗi khối là một byte, từ 0 tới 255.")
    khoi += [0] * (-len(khoi) % (so_dia - 1))
    bang = xep_raid5(khoi, so_dia)
    lai = khoi_phuc(bang, hong - 1)
    dau_p = lambda r, d: "P " if d == so_dia - 1 - r % so_dia else ""
    return {"so_luong": sum(a == h[hong - 1] for a, h in zip(lai, bang)), "cong_thuc": f"Số khối khôi phục đúng khi đĩa {hong} hỏng, trên {len(bang)} hàng",
            "ket_qua": [f"Phần dung lượng dùng cho chẵn lẻ: 1/{so_dia}"],
            "bang": {"cot": [f"Đĩa {i}" for i in range(1, so_dia + 1)] + ["Khôi phục"], "hang": [[f"{dau_p(r, d)}{v}" for d, v in enumerate(h)] + [lai[r]] for r, h in enumerate(bang)]}}


_BS, _MS, _BL, _HN, _DO, _BN = "Bit và số", "Mạch số", "Bộ lệnh", "Hiệu năng", "Đường ống lệnh", "Bộ nhớ và lưu trữ"

DANH_MUC = {
    "kt_bu_hai":     ("Số bù hai và tràn số", _BS, "PP Chương 2, PH Chương 2", [("x", "Số x", 9), ("y", "Số y", 11), ("n", "Số bit", 5)], _chay_bu_hai),
    "kt_float":      ("Số thực dấu phẩy động IEEE 754", _BS, "PP Chương 2, PH Chương 3", [("x", "Số thực cần mã hoá", "-6.625")], _chay_float),
    "kt_nhan":       ("Phép nhân bằng cộng và dịch bit", _BS, "PH Chương 3", [("a", "Số bị nhân", 2), ("b", "Số nhân", 3), ("n", "Số bit", 4)], _chay_nhan),
    "kt_bo_cong":    ("Bộ cộng và bộ trừ từ cổng logic", _MS, "PP Chương 3", [("a", "Số thứ nhất", 13), ("b", "Số thứ hai", 5), ("tru", "Phép tính (0 cộng, 1 trừ)", 1), ("n", "Số bit", 8)], _chay_bo_cong),
    "kt_den_bao":    ("Máy trạng thái: đèn báo nguy hiểm", _MS, "PP Chương 3", [("cong_tac", "Công tắc ở từng nhịp (1 bật, 0 tắt)", "1111101111")], _chay_den),
    "kt_lc3":        ("Vòng lệnh của máy LC-3", _BL, "PP Chương 4, Chương 5, Chương 7", [("goc", "Địa chỉ bắt đầu (hệ 16)", "3050"), ("ma", "Mã máy (hệ 16)", _MA_MAY)], _chay_lc3),
    "kt_hop_ngu":    ("Trình hợp dịch hai lượt", _BL, "PP Chương 7", [("goc", "Địa chỉ bắt đầu (hệ 16)", "3050"), ("ma", "Chương trình hợp ngữ LC-3", _HOP_NGU)], _chay_hop_ngu),
    "kt_mips":       ("Mã hoá lệnh MIPS", _BL, "PH Chương 2", [("ma", "Mỗi dòng một lệnh MIPS", _MIPS)], _chay_mips),
    "kt_hieu_nang":  ("Thời gian CPU và CPI", _HN, "PH Chương 1", [("cpi", "CPI của từng loại lệnh", "1 2 3"), ("so_lenh", "Mỗi dòng một đoạn mã: số lệnh từng loại", "2 1 2\n4 1 1"), ("ghz", "Tần số (GHz)", 1)], _chay_hieu_nang),
    "kt_amdahl":     ("Định luật Amdahl", _HN, "PH Chương 1, Chương 7", [("tong", "Tổng thời gian chạy (giây)", 100), ("phan", "Thời gian của phần được cải tiến", 80), ("lan", "Số lần tăng tốc phần đó", "2 4 8 16 100 1000")], _chay_amdahl),
    "kt_duong_ong":  ("Đường ống năm tầng và xung đột dữ liệu", _DO, "PH Chương 4", [("ma", "Mỗi dòng một lệnh MIPS", _DUONG_ONG), ("chuyen_tiep", "Có chuyển tiếp dữ liệu (1 có, 0 không)", 1)], _chay_duong_ong),
    "kt_du_doan":    ("Dự đoán rẽ nhánh 1 bit và 2 bit", _DO, "PH Chương 4", [("mau", "Kết quả rẽ nhánh một lượt (T rẽ, N không)", "TTTTTTTTTN"), ("lan", "Số lượt lặp lại", 5)], _chay_du_doan),
    "kt_cache":      ("Cache: ánh xạ trực tiếp và kết hợp tập", _BN, "PH Chương 5", [("dia_chi", "Các địa chỉ khối", "22 26 22 26 16 3 16 18 16"), ("so_tap", "Số tập", 8), ("so_duong", "Số khối mỗi tập", 1)], _chay_cache_tap),
    "kt_bo_nho_ao":  ("Bộ nhớ ảo: TLB và bảng trang", _BN, "PH Chương 5", [("dia_chi", "Các địa chỉ ảo (hệ 16)", "1A2C 1FF0 2004 3ABC 1000 5010"), ("bang", "Bảng trang: trang=khung", "1=5 2=9 3=4"), ("tlb", "Số ô TLB", 2)], _chay_bo_nho_ao),
    "kt_raid":       ("RAID 5: khôi phục đĩa hỏng", _BN, "PH Chương 6", [("khoi", "Các khối dữ liệu (0–255)", "65 66 67 68 69 70 71 72 73 74 75 76"), ("so_dia", "Số đĩa", 5), ("hong", "Đĩa bị hỏng", 2)], _chay_raid),
}
