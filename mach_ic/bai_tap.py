"""Bài tập tính toán mạch IC. Mỗi bài là một hàm nhận tham số và trả về đề, câu hỏi, gợi ý, lời giải; tham số rút ngẫu nhiên từ các danh sách
khai báo ở @bai, nên một hạt (seed) luôn cho đúng một đề và máy chủ chấm lại được mà không phải nhớ gì.
Chữ viết theo cặp (Việt, Anh), số thập phân dùng dấu chấm; bản Việt tự đổi sang dấu phẩy."""
import math
import random
import re

from thuat_toan.dich import them

BAI_TAP_IC = {}
K_B, V_T = 1.38e-23, 8.617333e-5 * 300


def bai(khoa, ten, en, muc, hoc, canh=None, **chon):
    def gan(f):
        BAI_TAP_IC[khoa] = {"ten": them(ten, en), "muc": muc, "bai": hoc, "canh": canh, "chon": chon, "f": f}
        return f
    return gan


def g(v, dv="", chu=3):
    """4700, 'Ω' -> '4.7 kΩ'"""
    if not v:
        return f"0 {dv}".strip()
    v = float(f"{v:.{chu}g}")
    bac = max(-5, min(3, math.floor(math.log10(abs(v)) / 3 + 1e-12))) if dv and dv not in ("%", "dB", "°", "°C", "°C/W", "V/V", "K") else 0
    return f"{v / 1000 ** bac:.{chu + 2}g} {('f', 'p', 'n', 'µ', 'm', '', 'k', 'M', 'G')[bac + 5]}{dv}".strip()


def so(nhan, gia, dv="", ss=0.02):
    """Câu hỏi có đáp số. dv là đơn vị in cạnh ô nhập, gia tính bằng đúng đơn vị đó."""
    return {"loai": "so", "nhan": nhan, "gia": gia, "dv": dv, "ss": ss}


def ham(nhan, mot, tuy_y=(), bien="ABCD", chu=None):
    """Câu hỏi có đáp án là biểu thức Boole; chu là số chữ nhiều nhất được dùng (None: không giới hạn)."""
    return {"loai": "ham", "nhan": nhan, "gia": set(mot), "tuy_y": set(tuy_y), "bien": bien, "chu": chu}


def bit(nhan, gia):
    return {"loai": "bit", "nhan": nhan, "gia": gia}


def chon(nhan, gia, *lua):
    return {"loai": "chon", "nhan": nhan, "gia": gia, "lua": lua}


# ==================== Rút gọn hàm Boole ====================
def rut_gon(mot, tuy_y=(), n=4):
    """Tổng các tích ít tích nhất rồi ít chữ nhất: [(giá trị, mặt nạ)]."""
    du = set(mot) | set(tuy_y)
    tich = [(v, m) for m in range(1 << n) for v in range(1 << n) if v & ~m == 0 and all(x in du for x in range(1 << n) if x & m == v)]
    dai = [(v, m) for v, m in tich if not any(m2 != m and m & m2 == m2 and v & m2 == v2 for v2, m2 in tich)]
    tot = [None, (99, 99)]

    def thu(con, lay):
        gia = len(lay), sum(m.bit_count() for _, m in lay)
        if gia >= tot[1]:
            return
        if not con:
            tot[:] = lay, gia
            return
        x = min(con, key=lambda x: sum(x & m == v for v, m in dai))
        for v, m in dai:
            if x & m == v:
                thu([y for y in con if y & m != v], [*lay, (v, m)])
    thu(sorted(mot), [])
    return tot[0]


def viet(nhom, bien="ABCD"):
    return " + ".join("".join(c + ("" if v >> (len(bien) - 1 - i) & 1 else "′") for i, c in enumerate(bien) if m >> (len(bien) - 1 - i) & 1) or "1" for v, m in nhom) or "0"


class SaiCuPhap(ValueError):
    pass


def doc_ham(chu, bien):
    """Đọc biểu thức Boole: AB', A′B + C(D + 1), A ^ B. Trả về (tập các tổ hợp cho 1, số chữ)."""
    s = re.sub(r"[\s·*.]", "", chu.replace("’", "'").replace("′", "'").replace("⊕", "^").upper())
    if not s or len(s) > 200:
        raise SaiCuPhap
    vt, dem = 0, 0

    def nhin():
        return s[vt] if vt < len(s) else ""

    def tong():
        nonlocal vt
        a = hieu()
        while nhin() == "+":
            vt += 1
            a = a | hieu()
        return a

    def hieu():
        nonlocal vt
        a = tich()
        while nhin() == "^":
            vt += 1
            a = a ^ tich()
        return a

    def tich():
        a = thua()
        while nhin() and nhin() in bien + "(01":
            a = a & thua()
        return a

    def thua():
        nonlocal vt, dem
        c = nhin()
        vt += 1
        if c == "(":
            a = tong()
            if nhin() != ")":
                raise SaiCuPhap
            vt += 1
        elif c and c in "01":
            a = tat if c == "1" else frozenset()
        elif c and c in bien:
            dem += 1
            i = len(bien) - 1 - bien.index(c)
            a = frozenset(m for m in tat if m >> i & 1)
        else:
            raise SaiCuPhap
        while nhin() == "'":
            vt += 1
            a = tat - a
        return a

    tat = frozenset(range(1 << len(bien)))
    try:
        ra = tong()
    except RecursionError:
        raise SaiCuPhap from None
    if vt != len(s):
        raise SaiCuPhap
    return ra, dem


# ==================== Ra đề và chấm ====================
def _ngu(cap, lang):
    """Lấy bản của ngôn ngữ đang dùng; bản Việt viết số thập phân bằng dấu phẩy."""
    if isinstance(cap, str):
        cap = cap, cap
    chu = re.sub(r"(?<![\w)])-(?=\d)", "−", cap[lang == "en"])
    return chu if lang == "en" else re.sub(r"(?<=\d)\.(?=\d)", ",", chu)


def _lam(khoa, hat):
    b, r = BAI_TAP_IC[khoa], random.Random(f"{khoa}:{hat}")
    return b["f"](**{k: r.choice(ds) for k, ds in b["chon"].items()})


def de_bai(khoa, hat, lang="vi"):
    kq = _lam(khoa, hat)
    return {"de": _ngu(kq["de"], lang), "goi_y": [_ngu(x, lang) for x in kq["goi"]], "canh": BAI_TAP_IC[khoa]["canh"], "ts": kq.get("ts", {}),
            "hoi": [{"loai": h["loai"], "nhan": _ngu(h["nhan"], lang), "dv": h.get("dv", ""), "lua": [_ngu(x, lang) for x in h.get("lua", ())]} for h in kq["hoi"]]}


def _doc_so(s):
    s = re.sub(r"\s", "", s).replace("−", "-")
    if "," in s and "." in s:                       # dấu đứng sau cùng là dấu thập phân
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "")
    s = s.replace(",", ".")
    return float(s) if re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?", s, re.I) else None


def _cham1(h, dap):
    """(đúng?, lời nhắc)"""
    dap = dap.strip()[:200]
    if not dap:
        return False, ("Chưa trả lời.", "No answer yet.")
    if h["loai"] == "chon":
        return dap == str(h["gia"]), None
    if h["loai"] == "bit":
        s = re.sub(r"[\s,]", "", dap)
        if re.fullmatch("[01]+", s) is None:
            return False, ("Chỉ dùng các chữ số 0 và 1.", "Use the digits 0 and 1 only.")
        if len(s) != len(h["gia"]):
            return False, (f"Đáp án có {len(h['gia'])} bit, bạn nhập {len(s)} bit.", f"The answer has {len(h['gia'])} bits, you entered {len(s)}.")
        return s == h["gia"], None
    if h["loai"] == "ham":
        try:
            ra, chu = doc_ham(dap, h["bien"])
        except SaiCuPhap:
            return False, (f"Không đọc được biểu thức. Dùng các biến {', '.join(h['bien'])}, dấu ' để đảo, + cho OR và ngoặc tròn.",
                           f"The expression cannot be read. Use the variables {', '.join(h['bien'])}, ' for NOT, + for OR, and round brackets.")
        lech = (ra ^ h["gia"]) - h["tuy_y"]
        if lech:
            m = min(lech)
            return False, (f"Sai tại {h['bien']} = {m:0{len(h['bien'])}b}: biểu thức của bạn cho {int(m in ra)}, đúng ra là {int(m in h['gia'])}.",
                           f"Wrong at {h['bien']} = {m:0{len(h['bien'])}b}: your expression gives {int(m in ra)}, it should be {int(m in h['gia'])}.")
        if h["chu"] is not None and chu > h["chu"]:
            return False, (f"Đúng về logic nhưng chưa gọn nhất: bạn dùng {chu} chữ, có cách chỉ dùng {h['chu']}.", f"Correct logic, but not minimal: you used {chu} literals, {h['chu']} is possible.")
        return True, None
    v, dung = _doc_so(dap), h["gia"]
    if v is None or not math.isfinite(v):
        return False, ("Hãy nhập một số, không kèm đơn vị.", "Enter a number without its unit.")

    def gan(a):
        return abs(a - dung) <= h["ss"] * abs(dung) + 1e-12
    if gan(v):
        return True, None
    if gan(-v):
        return False, ("Độ lớn đúng, sai dấu.", "Right size, wrong sign.")
    if v and dung:
        bac = round(math.log10(abs(v / dung)))
        if bac and gan(v / 10 ** bac):
            return False, (f"Lệch đúng 10^{bac} lần: kiểm tra lại k, m, µ, n, p và đơn vị ghi cạnh ô.", f"Off by exactly 10^{bac}: check k, m, µ, n, p and the unit beside the box.")
        if gan(v * 2) or gan(v / 2):
            return False, ("Lệch đúng 2 lần.", "Off by a factor of exactly 2.")
    return False, None


def _dap_an(h, lang):
    if h["loai"] == "so":
        return _ngu(f"{h['gia']:.4g} {h['dv']}".strip(), lang)
    if h["loai"] == "ham":
        return viet(rut_gon(h["gia"], h["tuy_y"], len(h["bien"])), h["bien"])
    return h["gia"] if h["loai"] == "bit" else _ngu(h["lua"][h["gia"]], lang)


def cham(khoa, hat, dap, lang="vi"):
    """dap: danh sách chuỗi theo thứ tự câu hỏi, hoặc None để xem lời giải."""
    kq = _lam(khoa, hat)
    ra = {}
    if dap is not None:
        tung = [_cham1(h, d) for h, d in zip(kq["hoi"], [*dap, *[""] * len(kq["hoi"])])]
        ra = {"cau": [{"dung": d, "loi": _ngu(loi, lang) if loi else None} for d, loi in tung], "dung": all(d for d, _ in tung)}
    if dap is None or ra["dung"]:
        ra |= {"giai": [_ngu(x, lang) for x in kq["giai"]], "dap_an": [_dap_an(h, lang) for h in kq["hoi"]]}
    return ra


# ==================== MẠCH SỐ ====================
KHO, VUA, DE = 3, 2, 1


@bai("ib_cong", "Cộng hai số bốn bit", "Add two 4-bit numbers", DE, "ic_cong_bit", "ic_cong_bit", a=range(3, 16), b=range(3, 16))
def _(a, b):
    tong, nho, c = a + b, [], 0
    for i in range(4):
        c = ((a >> i & 1) + (b >> i & 1) + c) >> 1
        nho.append(c)
    return {"de": (f"Bộ cộng nối tiếp bốn bit nhận A = {a:04b} và B = {b:04b}, nhớ vào C_0 = 0.", f"A 4-bit ripple-carry adder receives A = {a:04b} and B = {b:04b} with carry in C_0 = 0."),
            "hoi": [bit(("Bốn bit tổng S_3S_2S_1S_0", "Four sum bits S_3S_2S_1S_0"), f"{tong & 15:04b}"), bit(("Các bit nhớ C_4C_3C_2C_1", "Carries C_4C_3C_2C_1"), "".join(map(str, reversed(nho))))],
            "goi": [("Cộng từng cột từ phải sang trái. Mỗi cột cộng ba bit: hai bit của A, B và bit nhớ từ cột trước.", "Add column by column from the right. Each column adds three bits: those of A and B and the carry from the previous column.")],
            "giai": [(f"{a} + {b} = {tong}. Viết dưới dạng năm bit: {tong:05b}, bit đầu là C_4.", f"{a} + {b} = {tong}. As five bits this is {tong:05b}; the first bit is C_4."),
                     ("Cột nào có từ hai bit 1 trở lên thì sinh nhớ cho cột kế tiếp.", "Any column with two or more 1s produces a carry into the next column.")],
            "ts": {"n": 4, "_vao": {**{f"A{i}": a >> i & 1 for i in range(4)}, **{f"B{i}": b >> i & 1 for i in range(4)}, "C0": 0}}}


@bai("ib_rut_gon", "Rút gọn bằng đại số Boole", "Simplify with Boolean algebra", DE, "ic_demorgan", None,
     d=[("A'B + AB + AB'", "AB", ("Nhóm A'B + AB = B.", "Group A'B + AB = B.")), ("AB + AB'C", "ABC", ("Đặt A ra ngoài: A(B + B'C), rồi dùng B + B'C = B + C.", "Factor out A: A(B + B'C), then use B + B'C = B + C.")),
        ("(A + B)(A + C)", "ABC", ("Nhân ra: A + AC + AB + BC, rồi hấp thụ.", "Multiply out: A + AC + AB + BC, then absorb.")), ("AB + A'C + BC", "ABC", ("BC là tích đồng thuận của AB và A'C nên bỏ được.", "BC is the consensus of AB and A'C, so it can be dropped.")),
        ("A'B'C + A'BC + AC", "ABC", ("Hai số hạng đầu gộp thành A'C.", "The first two terms merge into A'C.")), ("(A' + B)' + AB", "AB", ("Theo De Morgan, (A' + B)' = AB'.", "By De Morgan, (A' + B)' = AB'.")),
        ("(AB)' + AC'", "ABC", ("(AB)' = A' + B', rồi A' + AC' = A' + C'.", "(AB)' = A' + B', then A' + AC' = A' + C'.")), ("ABC + ABC' + A'B", "ABC", ("ABC + ABC' = AB.", "ABC + ABC' = AB."))])
def _(d):
    bt, bien, y = d
    y = tuple(c.replace("'", "′") for c in y)
    f = doc_ham(bt, bien)[0]
    kq = rut_gon(f, n=len(bien))
    dep = bt.replace("'", "′")
    return {"de": (f"Rút gọn F = {dep} thành tổng các tích có ít chữ nhất. Mỗi lần một biến xuất hiện tính là một chữ.", f"Simplify F = {dep} to a sum of products with the fewest literals. Each appearance of a variable counts as one literal."),
            "hoi": [ham("F", f, bien=bien, chu=sum(m.bit_count() for _, m in kq))], "goi": [y], "giai": [y, (f"F = {viet(kq, bien)}.",) * 2]}


def _day_mt(ds):
    return ", ".join(map(str, sorted(ds)))


@bai("ib_karnaugh", "Rút gọn bằng bìa Karnaugh", "Simplify with a Karnaugh map", VUA, "ic_karnaugh", None,
     m=[((0, 2, 8, 10, 5), (7,)), ((1, 3, 5, 7, 9), (11, 13)), ((0, 1, 2, 5, 8, 9, 10), ()), ((4, 5, 6, 7, 12, 14), (0,)), ((1, 5, 6, 7, 11, 12, 13, 15), ()), ((2, 3, 10, 11, 14), (15, 6)), ((0, 4, 8, 12, 3, 7), (15,)), ((1, 3, 4, 6, 9, 11, 12, 14), ())])
def _(m):
    mot, ty = m
    kq = rut_gon(mot, ty)
    x = f" + Σd({_day_mt(ty)})" if ty else ""
    return {"de": (f"Tìm tổng các tích tối thiểu của F(A, B, C, D) = Σm({_day_mt(mot)}){x}. A là bit cao nhất." + (" Các ô d là tuỳ ý." if ty else ""), f"Find a minimum sum of products for F(A, B, C, D) = Σm({_day_mt(mot)}){x}. A is the highest bit." + (" The d cells are don't-cares." if ty else "")),
            "hoi": [ham("F", mot, ty, chu=sum(q.bit_count() for _, q in kq))],
            "goi": [("Xếp hàng và cột theo 00, 01, 11, 10. Nhớ rằng các mép dính vào nhau.", "Order the rows and columns 00, 01, 11, 10. Remember that opposite edges touch."), ("Bắt đầu từ ô 1 chỉ nằm trong đúng một nhóm lớn nhất.", "Start from a 1 cell that lies in only one largest group.")],
            "giai": [(f"Phủ ít nhóm nhất: F = {viet(kq)}.", f"The fewest groups give F = {viet(kq)}."), ("Có thể có vài đáp án cùng độ dài; máy chấm chấp nhận mọi cách viết đúng và gọn như nhau.", "Several answers of equal length may exist; any correct one of that length is accepted.")]}


@bai("ib_dao_ham", "Tìm hàm đảo", "Find the complement", DE, "ic_demorgan", None, d=["AB + C'", "A(B' + C)", "A'B + CD", "(A + B)(C + D')", "AB'C + D", "A + BC'D"])
def _(d):
    f = doc_ham(d, "ABCD")[0]
    dep = d.replace("'", "′")
    kq = set(range(16)) - f
    return {"de": (f"Cho F = {dep}. Viết F′ ở dạng bất kì, không cần gọn nhất.", f"Given F = {dep}. Write F′ in any form; it need not be minimal."), "hoi": [ham("F′", kq)],
            "goi": [("Đổi mọi AND thành OR, mọi OR thành AND, và đảo từng biến. Giữ nguyên thứ tự ngoặc.", "Swap every AND with OR and every OR with AND, and invert each variable. Keep the grouping.")],
            "giai": [(f"Một cách viết: F′ = {viet(rut_gon(kq))}.", f"One way to write it: F′ = {viet(rut_gon(kq))}."), ("Kiểm tra nhanh: F và F′ không bao giờ cùng bằng 1.", "Quick check: F and F′ are never 1 together.")]}


@bai("ib_xung_nhieu", "Bề rộng xung nhiễu", "Width of a glitch", VUA, "ic_tre", "ic_tre", tn=[1, 2, 3, 4], ta=[2, 3, 4, 5], to=[2, 3, 4, 5])
def _(tn, ta, to):
    return {"de": (f"Mạch F = AB′ + BC có cổng đảo trễ {tn} ns, mỗi cổng AND trễ {ta} ns, cổng OR trễ {to} ns. Giữ A = C = 1. B đổi từ 1 về 0 lúc t = 0.", f"The circuit F = AB′ + BC has an inverter delay of {tn} ns, AND gates of {ta} ns and an OR gate of {to} ns. A = C = 1. B changes from 1 to 0 at t = 0."),
            "hoi": [so(("F tụt xuống 0 lúc t =", "F drops to 0 at t ="), ta + to, "ns"), so(("Bề rộng xung nhiễu", "Width of the glitch"), tn, "ns")],
            "goi": [("Theo dõi riêng hai đường: B qua BC, và B qua cổng đảo rồi AB′.", "Follow the two paths separately: B through BC, and B through the inverter and AB′.")],
            "giai": [(f"BC về 0 lúc {ta} ns, nên F về 0 lúc {ta} + {to} = {ta + to} ns.", f"BC falls at {ta} ns, so F falls at {ta} + {to} = {ta + to} ns."),
                     (f"AB′ lên 1 lúc {tn} + {ta} = {tn + ta} ns, nên F trở lại 1 lúc {tn + ta + to} ns. Khe hở dài {tn} ns, bằng trễ của cổng đảo.", f"AB′ rises at {tn} + {ta} = {tn + ta} ns, so F returns to 1 at {tn + ta + to} ns. The gap lasts {tn} ns, the inverter delay.")], "ts": {}}


@bai("ib_mux", "Làm hàm logic bằng bộ chọn kênh", "Build a function with a multiplexer", VUA, "ic_mux", "ic_mux", f=[0b11001010, 0b01101001, 0b11100010, 0b10010110, 0b00111010, 0b10110100, 0b01011100])
def _(f):
    mot = [m for m in range(8) if f >> m & 1]
    lua = ("0", "1", "C", "C′")
    dap = [{(0, 0): 0, (1, 1): 1, (0, 1): 2, (1, 0): 3}[(f >> 2 * i & 1, f >> 2 * i + 1 & 1)] for i in range(4)]
    return {"de": (f"Dùng bộ chọn kênh 4 sang 1 có địa chỉ A (bit cao) và B để làm F(A, B, C) = Σm({_day_mt(mot)}). Mỗi đầu vào dữ liệu phải nối vào đâu?", f"Use a 4-to-1 multiplexer addressed by A (high bit) and B to build F(A, B, C) = Σm({_day_mt(mot)}). What does each data input connect to?"),
            "hoi": [chon(f"I_{i}", dap[i], *lua) for i in range(4)],
            "goi": [("Với mỗi giá trị của AB, xem F bằng bao nhiêu khi C = 0 và khi C = 1.", "For each value of AB, look at F when C = 0 and when C = 1.")],
            "giai": [(f"AB = {i:02b}: F({i:02b}0) = {f >> 2 * i & 1}, F({i:02b}1) = {f >> 2 * i + 1 & 1}, nên I_{i} = {lua[dap[i]]}.", f"AB = {i:02b}: F({i:02b}0) = {f >> 2 * i & 1}, F({i:02b}1) = {f >> 2 * i + 1 & 1}, so I_{i} = {lua[dap[i]]}.") for i in range(4)], "ts": {}}


@bai("ib_chot", "Lần theo chốt SR", "Trace an SR latch", DE, "ic_chot", "ic_chot", d=["SGRGGS", "RGSGSR", "GSGRGG", "SSGRGS", "RSGGRG"])
def _(d):
    q, ra = 0, ""
    for c in d:
        q = {"S": 1, "R": 0, "G": q}[c]
        ra += str(q)
    bang = "; ".join({"S": "10", "R": "01", "G": "00"}[c] for c in d)
    return {"de": (f"Chốt SR dùng cổng NOR đang có Q = 0. Các đầu vào SR lần lượt là: {bang}. Viết Q sau mỗi lần đổi.", f"A NOR-gate SR latch starts with Q = 0. The inputs SR take these values in turn: {bang}. Write Q after each change."),
            "hoi": [bit(("Dãy Q (6 bit)", "Sequence of Q (6 bits)"), ra)], "goi": [("SR = 00 là giữ nguyên trạng thái vừa có.", "SR = 00 keeps the present state.")],
            "giai": [("Q⁺ = S + R′Q: 10 cho 1, 01 cho 0, 00 giữ nguyên.", "Q⁺ = S + R′Q: 10 gives 1, 01 gives 0, 00 holds."), (f"Q = {ra}.",) * 2], "ts": {"l": "sr"}}


@bai("ib_chu_ky", "Tần số xung nhịp lớn nhất", "Highest clock frequency", VUA, "ic_ff", None, tp=[4, 5, 6, 8], tl=[2, 5, 9, 12, 14], ts=[1, 2, 3, 4], th=[1, 2])
def _(tp, tl, ts, th):
    t = tp + tl + ts
    return {"de": (f"Các flip-flop có t_p = {tp} ns, t_su = {ts} ns, t_h = {th} ns. Đường logic dài nhất giữa hai flip-flop trễ {tl} ns.", f"The flip-flops have t_p = {tp} ns, t_su = {ts} ns, t_h = {th} ns. The longest logic path between two flip-flops takes {tl} ns."),
            "hoi": [so(("Chu kì ngắn nhất", "Shortest period"), t, "ns"), so(("Tần số lớn nhất", "Highest frequency"), 1e3 / t, "MHz")],
            "goi": [("Trong một chu kì, tín hiệu phải ra khỏi flip-flop, đi qua logic, rồi đứng yên đủ thời gian thiết lập.", "In one period the signal must leave a flip-flop, cross the logic, and then be stable for the setup time.")],
            "giai": [(f"T_min = {tp} + {tl} + {ts} = {t} ns, f_max = 1/{t} ns = {g(1e3 / t)} MHz.",) * 2, ("Thời gian giữ không nằm trong công thức này. Nó đặt điều kiện cho đường ngắn nhất.", "The hold time is not part of this formula. It constrains the shortest path instead.")]}


@bai("ib_dich", "Nội dung thanh ghi dịch", "Contents of a shift register", DE, "ic_dich", "ic_dich", q=range(16), v=range(16), kieu=[0, 1])
def _(q, v, kieu):
    s, buoc = f"{q:04b}", []
    for i in range(4):
        s = (("1" if s[3] == "0" else "0") if kieu else f"{v:04b}"[i]) + s[:3]
        buoc.append(s)
    cuoi = buoc[2 if kieu else 3]
    return {"de": (f"Thanh ghi Q_3Q_2Q_1Q_0 dịch về phía Q_0 ở mỗi sườn xung nhịp, đang chứa {q:04b}. " + ("Đầu vào nối tiếp là Q_0′ (bộ đếm Johnson). Sau ba sườn, nó chứa gì?" if kieu else f"Đầu vào nối tiếp lần lượt là {', '.join(f'{v:04b}')}. Sau bốn sườn, nó chứa gì?"),
                   f"The register Q_3Q_2Q_1Q_0 shifts towards Q_0 on each clock edge and holds {q:04b}. " + ("Its serial input is Q_0′ (a Johnson counter). What does it hold after three edges?" if kieu else f"The serial input is {', '.join(f'{v:04b}')} in turn. What does it hold after four edges?")),
            "hoi": [bit("Q_3Q_2Q_1Q_0", cuoi)], "goi": [("Ở mỗi sườn, bit mới vào Q_3 và ba bit còn lại nhích một chỗ về phía Q_0.", "At each edge the new bit enters Q_3 and the other three move one place towards Q_0.")],
            "giai": [(" → ".join([f"{q:04b}", *buoc[:3 if kieu else 4]]),) * 2], "ts": {"l": kieu}}


@bai("ib_dem", "Bộ đếm nhị phân", "Binary counter", DE, "ic_dem", "ic_dem", n=[3, 4, 5], f=[1, 8, 12, 16], x=[13, 21, 38, 53, 77])
def _(n, f, x):
    return {"de": (f"Bộ đếm nhị phân đồng bộ {n} bit chạy ở xung nhịp {f} MHz, bắt đầu từ 0.", f"A {n}-bit synchronous binary counter runs from a {f} MHz clock and starts at 0."),
            "hoi": [bit((f"Giá trị sau {x} xung ({n} bit)", f"Value after {x} pulses ({n} bits)"), f"{x % 2 ** n:0{n}b}"), so(("Tần số ở bit cao nhất", "Frequency of the highest bit"), f * 1e3 / 2 ** n, "kHz")],
            "goi": [(f"Bộ đếm có 2^{{{n}}} = {2 ** n} trạng thái rồi quay về 0.", f"The counter has 2^{{{n}}} = {2 ** n} states and then returns to 0.")],
            "giai": [(f"{x} chia {2 ** n} dư {x % 2 ** n} = {x % 2 ** n:0{n}b}.", f"{x} mod {2 ** n} = {x % 2 ** n} = {x % 2 ** n:0{n}b}."), (f"Mỗi bit chia đôi tần số: {f} MHz / {2 ** n} = {g(f * 1e6 / 2 ** n, 'Hz', 4)}.", f"Each bit halves the frequency: {f} MHz / {2 ** n} = {g(f * 1e6 / 2 ** n, 'Hz', 4)}.")], "ts": {}}


@bai("ib_101", "Đầu ra của bộ dò chuỗi 101", "Output of the 101 detector", VUA, "ic_trang_thai", "ic_trang_thai", x=["1010110101", "0110101001", "1101011101", "1011010010", "0010101101"])
def _(x):
    z = "".join(str(int(x[max(0, i - 2):i + 1] == "101")) for i in range(len(x)))
    return {"de": (f"Máy Mealy báo Z = 1 mỗi khi ba bit gần nhất là 101, các chuỗi được phép chồng lên nhau. Chuỗi vào: {x}. Viết chuỗi Z.", f"A Mealy machine gives Z = 1 whenever the last three bits are 101; overlaps count. The input is {x}. Write the sequence Z."),
            "hoi": [bit(("Chuỗi Z (10 bit)", "Sequence Z (10 bits)"), z)], "goi": [("Bit 1 cuối của một chuỗi có thể là bit 1 đầu của chuỗi sau.", "The final 1 of one sequence can be the first 1 of the next.")],
            "giai": [(f"X = {x}",) * 2, (f"Z = {z}",) * 2], "ts": {}}


@bai("ib_cmos", "Ngưỡng chuyển và công suất của cổng CMOS", "Switching threshold and power of a CMOS gate", KHO, "ic_cmos_so", "ic_cmos_so", v=[3, 3.3, 5], tl=[0.25, 0.5, 1, 2], c=[20, 50, 100], f=[10, 50, 100])
def _(v, tl, c, f):
    r = math.sqrt(tl)
    vm, p = (0.8 + r * (v - 0.8)) / (1 + r), c * 1e-15 * v * v * f * 1e6
    return {"de": (f"Bộ đảo CMOS chạy ở V_DD = {v} V, hai ngưỡng đều có độ lớn 0.8 V, k_P/k_N = {tl}. Đầu ra nối vào tải {c} fF và đổi trạng thái với tần số {f} MHz.", f"A CMOS inverter runs from V_DD = {v} V. Both thresholds are 0.8 V in magnitude and k_P/k_N = {tl}. Its output drives {c} fF and switches at {f} MHz."),
            "hoi": [so(("Điện áp vào làm Vin = Vout", "Input voltage at which Vin = Vout"), vm, "V"), so(("Công suất nạp xả tải", "Power charging the load"), p * 1e6, "µW")],
            "goi": [("Tại điểm Vin = Vout, cả hai transistor bão hoà và dòng bằng nhau.", "At Vin = Vout both transistors are saturated and carry the same current."), ("k_N(V_M − 0.8)² = k_P(V_DD − V_M − 0.8)². Lấy căn hai vế.", "k_N(V_M − 0.8)² = k_P(V_DD − V_M − 0.8)². Take the square root of both sides.")],
            "giai": [(f"√(k_P/k_N) = {g(r)}. V_M = (0.8 + {g(r)}·{g(v - 0.8)})/(1 + {g(r)}) = {g(vm)} V.",) * 2, (f"P = C·V_DD²·f = {c} fF · {g(v * v)} V² · {f} MHz = {g(p, 'W')}.",) * 2], "ts": {"vdd": v, "tl": tl, "vin": vm}}


# ==================== OP-AMP ====================
@bai("ib_khong_dao", "Sai số do độ lợi hữu hạn", "Error from finite gain", DE, "oa_vong_kin", "oa_vong_kin", R1=[1e3, 2e3], n=[9, 19, 49, 99], vi=[0.02, 0.05, 0.1], a=[1e3, 5e3, 2e4])
def _(R1, n, vi, a):
    l, R2 = 1 + n, n * R1
    A = l / (1 + l / a)
    return {"de": (f"Mạch không đảo có R_1 = {g(R1, 'Ω')}, R_2 = {g(R2, 'Ω')}, op-amp có độ lợi vòng hở a = {a:g}. Đầu vào vi = {g(vi, 'V')}.", f"A noninverting amplifier has R_1 = {g(R1, 'Ω')}, R_2 = {g(R2, 'Ω')} and an op amp with open-loop gain a = {a:g}. The input is vi = {g(vi, 'V')}."),
            "hoi": [so(("Độ lợi lý tưởng", "Ideal gain"), l, "V/V"), so(("Điện áp ra thật", "Actual output voltage"), A * vi, "V", 0.004), so(("Độ lợi hụt so với lý tưởng", "Gain shortfall relative to ideal"), 100 * (1 - A / l), "%", 0.05)],
            "goi": [("A = A_lt/(1 + A_lt/a) với A_lt = 1 + R_2/R_1.", "A = A_id/(1 + A_id/a) with A_id = 1 + R_2/R_1.")],
            "giai": [(f"1 + R_2/R_1 = {l}. A = {l}/(1 + {l}/{a:g}) = {g(A, '', 5)}.",) * 2, (f"vo = {g(A, '', 5)} · {g(vi, 'V')} = {g(A * vi, 'V', 4)}. Hụt {g(100 * (1 - A / l))} %.", f"vo = {g(A, '', 5)} · {g(vi, 'V')} = {g(A * vi, 'V', 4)}. The shortfall is {g(100 * (1 - A / l))} %.")],
            "ts": {"vi": vi, "R1": R1, "R2": R2, "a": a}}


@bai("ib_dao", "Dòng và áp trong mạch đảo", "Currents and voltages in an inverting amplifier", DE, "oa_dao", "oa_dao", R1=[1e3, 2e3, 5e3, 1e4], n=[4, 5, 8, 10], A=[0.2, 0.5, 1])
def _(R1, n, A):
    R2 = n * R1
    return {"de": (f"Mạch đảo có R_1 = {g(R1, 'Ω')}, R_2 = {g(R2, 'Ω')}, đầu ra dao động được trong khoảng ±13 V. Đang có vi = +{g(A, 'V')}.", f"An inverting amplifier has R_1 = {g(R1, 'Ω')}, R_2 = {g(R2, 'Ω')} and an output range of ±13 V. At this moment vi = +{g(A, 'V')}."),
            "hoi": [so(("Dòng qua R_1", "Current in R_1"), A / R1 * 1e6, "µA"), so("vo", -n * A, "V"), so(("vi lớn nhất trước khi bão hoà", "Largest vi before saturation"), 13 / n, "V")],
            "goi": [("Chân đảo là đất ảo: điện áp ở đó bằng 0.", "The inverting input is a virtual ground: its voltage is 0."), ("Toàn bộ dòng qua R_1 đi tiếp qua R_2.", "All the current in R_1 continues through R_2.")],
            "giai": [(f"i = {g(A, 'V')}/{g(R1, 'Ω')} = {g(A / R1, 'A')}. vo = −i·R_2 = {g(-n * A, 'V')}.",) * 2, (f"|vo| = 13 V khi vi = 13/{n} = {g(13 / n)} V.", f"|vo| = 13 V when vi = 13/{n} = {g(13 / n)} V.")], "ts": {"A": A, "R1": R1, "R2": R2}}


@bai("ib_cong_oa", "Mạch cộng điện áp", "The summing amplifier", DE, "oa_dao", None, RF=[2e4, 4e4, 6e4], R1=[1e4, 2e4], R2=[2e4, 4e4], v1=[0.5, 1, -1], v2=[-0.5, 1, 2])
def _(RF, R1, R2, v1, v2):
    vo = -RF * (v1 / R1 + v2 / R2)
    return {"de": (f"Mạch cộng đảo: v_1 = {v1} V qua R_1 = {g(R1, 'Ω')}, v_2 = {v2} V qua R_2 = {g(R2, 'Ω')}, điện trở hồi tiếp R_F = {g(RF, 'Ω')}.", f"An inverting summer: v_1 = {v1} V through R_1 = {g(R1, 'Ω')}, v_2 = {v2} V through R_2 = {g(R2, 'Ω')}, feedback resistor R_F = {g(RF, 'Ω')}."),
            "hoi": [so(("Tổng dòng tới đất ảo", "Total current into the virtual ground"), (v1 / R1 + v2 / R2) * 1e6, "µA"), so("vo", vo, "V")],
            "goi": [("Mỗi nguồn đẩy dòng của mình vào đất ảo, không ảnh hưởng tới nguồn kia.", "Each source pushes its own current into the virtual ground without affecting the other.")],
            "giai": [(f"i = {g(v1 / R1, 'A')} + ({g(v2 / R2, 'A')}) = {g(v1 / R1 + v2 / R2, 'A')}. vo = −R_F·i = {g(vo, 'V')}.",) * 2]}


@bai("ib_hieu", "CMRR do lệch điện trở", "CMRR from resistor mismatch", VUA, "oa_hieu", "oa_hieu", R1=[1e4, 2e4], n=[5, 10], e=[0.2, 0.4, 1, 2], vc=[2, 5])
def _(R1, n, e, vc):
    acm = n / (1 + n) * e / 100
    cm = 20 * math.log10((1 + n) / (e / 100))
    return {"de": (f"Mạch khuếch đại hiệu có R_1 = {g(R1, 'Ω')}, R_2 = {g(n * R1, 'Ω')}. Một điện trở lệch làm tỉ số sai ε = {e} %. Mức đồng pha là {vc} V.", f"A difference amplifier has R_1 = {g(R1, 'Ω')}, R_2 = {g(n * R1, 'Ω')}. One resistor is off, which gives a mismatch ε = {e} %. The common-mode level is {vc} V."),
            "hoi": [so(("Độ lợi đồng pha |A_cm|", "Common-mode gain |A_cm|"), acm * 1e3, "mV/V"), so(("Sai số đầu ra do đồng pha", "Output error from the common mode"), acm * vc * 1e3, "mV"), so("CMRR", cm, "dB", 0.01)],
            "goi": [("A_cm ≈ R_2/(R_1 + R_2)·ε.",) * 2, ("CMRR = 20 log₁₀|A_dm/A_cm| ≈ 20 log₁₀((1 + R_2/R_1)/ε).",) * 2],
            "giai": [(f"A_cm = {n}/{n + 1} · {e / 100:g} = {g(acm)}. Nhân với {vc} V được {g(acm * vc, 'V')}.", f"A_cm = {n}/{n + 1} · {e / 100:g} = {g(acm)}. Times {vc} V this is {g(acm * vc, 'V')}."), (f"CMRR = 20 log₁₀({n + 1}/{e / 100:g}) = {g(cm)} dB.",) * 2],
            "ts": {"R1": R1, "R2": n * R1, "e": e, "vc": vc, "vd": 0}}


@bai("ib_do_luong", "Chọn RG cho mạch đo lường", "Choose RG for an instrumentation amplifier", VUA, "oa_do_luong", "oa_do_luong", R3=[2.5e4, 5e4], n=[1, 2], A=[50, 101, 201, 401], vd=[0.005, 0.01, 0.02])
def _(R3, n, A, vd):
    A1 = A / n
    RG = 2 * R3 / (A1 - 1)
    return {"de": (f"Mạch đo lường ba op-amp có R_3 = {g(R3, 'Ω')}, tầng hai có R_2/R_1 = {n}. Cần độ lợi toàn mạch {A}.", f"A three-op-amp instrumentation amplifier has R_3 = {g(R3, 'Ω')} and R_2/R_1 = {n} in the second stage. The overall gain must be {A}."),
            "hoi": [so("R_G", RG, "Ω"), so((f"vo khi v_2 − v_1 = {g(vd, 'V')}", f"vo when v_2 − v_1 = {g(vd, 'V')}"), A * vd, "V")],
            "goi": [("Độ lợi tầng một bằng độ lợi toàn mạch chia cho R_2/R_1.", "The gain of stage one is the overall gain divided by R_2/R_1."), ("1 + 2R_3/R_G = A_1.",) * 2],
            "giai": [(f"A_1 = {A}/{n} = {g(A1, '', 4)}. R_G = 2R_3/(A_1 − 1) = {g(2 * R3, 'Ω')}/{g(A1 - 1, '', 4)} = {g(RG, 'Ω', 4)}.",) * 2, (f"vo = {A} · {g(vd, 'V')} = {g(A * vd, 'V')}.",) * 2], "ts": {"R3": R3, "R2": n * 1e4, "RG": RG, "vd": vd}}


@bai("ib_tich_phan", "Sóng vuông thành sóng tam giác", "Square wave to triangle wave", VUA, "oa_tich_phan", "oa_tich_phan", A=[1, 2], f=[500, 1000, 2000], R=[1e4, 2e4, 5e4], C=[1e-8, 2.2e-8])
def _(A, f, R, C):
    d = A / (R * C)
    pp = d / (2 * f)
    return {"de": (f"Mạch tích phân có R = {g(R, 'Ω')}, C = {g(C, 'F')}. Đầu vào là sóng vuông ±{A} V, tần số {g(f, 'Hz')}.", f"An integrator has R = {g(R, 'Ω')} and C = {g(C, 'F')}. The input is a ±{A} V square wave at {g(f, 'Hz')}."),
            "hoi": [so(("Độ dốc đầu ra |dvo/dt|", "Output slope |dvo/dt|"), d / 1e3, "V/ms"), so(("Biên độ đỉnh-đỉnh của sóng tam giác", "Peak-to-peak triangle voltage"), pp, "V")],
            "goi": [("Dòng nạp tụ là vi/R, không đổi trong nửa chu kì.", "The charging current is vi/R, constant for half a period.")],
            "giai": [(f"|dvo/dt| = {A}/({g(R, 'Ω')}·{g(C, 'F')}) = {g(d, 'V/s')}.",) * 2, (f"Nửa chu kì dài {g(0.5 / f, 's')}, nên đầu ra đi được {g(pp, 'V')}.", f"Half a period lasts {g(0.5 / f, 's')}, so the output travels {g(pp, 'V')}.")], "ts": {"A": A, "f": f, "R": R, "C": C}}


@bai("ib_loc1", "Thiết kế bộ lọc thông thấp", "Design a low-pass filter", VUA, "oa_loc1", "oa_loc1", f0=[500, 1000, 2000, 5000], R1=[1e4, 2e4], n=[1, 2, 5], k=[1, 2, 3])
def _(f0, R1, n, k):
    R2 = n * R1
    C, H = 1 / (2 * math.pi * f0 * R2), n / math.sqrt(1 + k * k)
    return {"de": (f"Bộ lọc thông thấp đảo có R_1 = {g(R1, 'Ω')}. Cần độ lợi {n} ở tần số thấp và tần số cắt {g(f0, 'Hz')}.", f"An inverting low-pass filter has R_1 = {g(R1, 'Ω')}. It needs a low-frequency gain of {n} and a cutoff at {g(f0, 'Hz')}."),
            "hoi": [so("R_2", R2 / 1e3, "kΩ"), so("C", C * 1e9, "nF"), so((f"|H| ở {g(k * f0, 'Hz')}", f"|H| at {g(k * f0, 'Hz')}"), H, "V/V")],
            "goi": [("Độ lợi ở tần số thấp là R_2/R_1. Tần số cắt do R_2 và C quyết định.", "The low-frequency gain is R_2/R_1. R_2 and C set the cutoff.")],
            "giai": [(f"R_2 = {n}·{g(R1, 'Ω')} = {g(R2, 'Ω')}. C = 1/(2πf_0·R_2) = {g(C, 'F')}.",) * 2, (f"|H| = {n}/√(1 + {k}²) = {g(H)}.",) * 2], "ts": {"R1": R1, "R2": R2, "C": C, "f": k * f0}}


@bai("ib_krc", "Bộ lọc KRC bậc hai", "Second-order KRC filter", VUA, "oa_loc2", "oa_loc2", f0=[500, 1000, 2000, 5000], Q=[0.707, 1, 2, 5], C=[1e-8, 4.7e-9])
def _(f0, Q, C):
    R, K = 1 / (2 * math.pi * f0 * C), 3 - 1 / Q
    return {"de": (f"Thiết kế bộ lọc thông thấp KRC có hai điện trở bằng nhau và hai tụ {g(C, 'F')}. Cần f_0 = {g(f0, 'Hz')}, Q = {Q}. Độ lợi K do R_A = 10 kΩ (xuống đất) và R_B (hồi tiếp) tạo ra.", f"Design a KRC low-pass filter with equal resistors and two {g(C, 'F')} capacitors. It needs f_0 = {g(f0, 'Hz')} and Q = {Q}. The gain K is set by R_A = 10 kΩ (to ground) and R_B (feedback)."),
            "hoi": [so("R", R / 1e3, "kΩ"), so("K", K, "V/V", 0.01), so("R_B", (K - 1) * 10, "kΩ")],
            "goi": [("Q = 1/(3 − K).",) * 2, ("K = 1 + R_B/R_A.",) * 2],
            "giai": [(f"R = 1/(2πf_0·C) = {g(R, 'Ω')}. K = 3 − 1/{Q} = {g(K)}. R_B = (K − 1)·10 kΩ = {g((K - 1) * 1e4, 'Ω')}.",) * 2], "ts": {"R": R, "C": C, "Q": Q}}


@bai("ib_gbw", "Một tầng hay hai tầng?", "One stage or two?", KHO, "oa_gbw", "oa_gbw", ft=[1e6, 3e6, 1e7], A=[100, 400, 900, 1600])
def _(ft, A):
    a = math.sqrt(A)
    f1, f2 = ft / A, ft / a
    f = f2 * math.sqrt(math.sqrt(2) - 1)
    return {"de": (f"Cần độ lợi {A} từ các op-amp có f_t = {g(ft, 'Hz')}. So sánh một tầng với hai tầng không đảo giống nhau, mỗi tầng {a:g}.", f"A gain of {A} is needed from op amps with f_t = {g(ft, 'Hz')}. Compare one stage with two identical noninverting stages of {a:g} each."),
            "hoi": [so(("Băng thông của một tầng", "Bandwidth of a single stage"), f1 / 1e3, "kHz"), so(("Băng thông của hai tầng ghép", "Bandwidth of the two-stage cascade"), f / 1e3, "kHz")],
            "goi": [("Mỗi tầng có f_B = f_t/A.", "Each stage has f_B = f_t/A."), ("Hai tầng cùng giảm: |H|² = 1/(1 + x²)², đặt bằng 1/2 rồi tìm x.", "Both stages roll off: |H|² = 1/(1 + x²)²; set it to 1/2 and solve for x.")],
            "giai": [(f"Một tầng: {g(ft, 'Hz')}/{A} = {g(f1, 'Hz')}.", f"One stage: {g(ft, 'Hz')}/{A} = {g(f1, 'Hz')}."), (f"Mỗi tầng trong hai tầng: {g(ft, 'Hz')}/{a:g} = {g(f2, 'Hz')}. Ghép lại: x = √(√2 − 1) = 0.644, được {g(f, 'Hz')}.", f"Each of the two: {g(ft, 'Hz')}/{a:g} = {g(f2, 'Hz')}. Together: x = √(√2 − 1) = 0.644, giving {g(f, 'Hz')}.")], "ts": {"ft": ft, "A": A if A <= 1000 else a}}


@bai("ib_slew", "Tín hiệu có bị giới hạn tốc độ?", "Is the signal slew limited?", DE, "oa_slew", "oa_slew", V=[2, 5, 10], f=[10e3, 20e3, 50e3], SR=[0.5, 1, 5])
def _(V, f, SR):
    can, fm = 2 * math.pi * f * V / 1e6, SR * 1e6 / (2 * math.pi * V)
    return {"de": (f"Op-amp có SR = {SR} V/µs phải đưa ra sóng sin biên độ {V} V, tần số {g(f, 'Hz')}.", f"An op amp with SR = {SR} V/µs must deliver a sine wave of {V} V amplitude at {g(f, 'Hz')}."),
            "hoi": [so(("Độ dốc lớn nhất tín hiệu cần", "Steepest slope the signal needs"), can, "V/µs"), so(("Tần số lớn nhất không méo ở biên độ này", "Highest undistorted frequency at this amplitude"), fm / 1e3, "kHz"), chon(("Đầu ra có bị méo không?", "Is the output distorted?"), int(can > SR), ("Không", "No"), ("Có", "Yes"))],
            "goi": [("Đạo hàm của V sin(2πft) lớn nhất khi đi qua 0.", "The derivative of V sin(2πft) is largest at the zero crossing.")],
            "giai": [(f"2πfV = {g(can)} V/µs so với SR = {SR} V/µs.", f"2πfV = {g(can)} V/µs compared with SR = {SR} V/µs."), (f"f_max = SR/(2πV) = {g(fm, 'Hz')}.",) * 2], "ts": {"A": V, "f": f, "sr": SR * 1e6}}


@bai("ib_lech", "Sai số do dòng phân cực", "Error from bias current", VUA, "oa_lech", "oa_lech", R1=[1e4, 2.2e4], n=[50, 100], IB=[50e-9, 80e-9, 100e-9], IOS=[10e-9, 20e-9], VOS=[1e-3, 2e-3])
def _(R1, n, IB, IOS, VOS):
    R2 = n * R1
    R, l = R1 * R2 / (R1 + R2), 1 + n
    return {"de": (f"Mạch có R_1 = {g(R1, 'Ω')}, R_2 = {g(R2, 'Ω')}, đầu vào nối đất. Op-amp có I_B = {g(IB, 'A')}, I_OS = {g(IOS, 'A')}, V_OS = {g(VOS, 'V')}.", f"A circuit has R_1 = {g(R1, 'Ω')}, R_2 = {g(R2, 'Ω')} and a grounded input. The op amp has I_B = {g(IB, 'A')}, I_OS = {g(IOS, 'A')}, V_OS = {g(VOS, 'V')}."),
            "hoi": [so(("Sai số do I_B khi không có R_p (lấy I_N = I_B)", "Error from I_B without R_p (take I_N = I_B)"), l * R * IB * 1e3, "mV"), so(("R_p nên chọn", "Best value of R_p"), R / 1e3, "kΩ"), so(("Độ lớn sai số do dòng khi đã có R_p", "Size of the current error with R_p"), l * R * IOS * 1e3, "mV"), so(("Độ lớn sai số do V_OS", "Size of the error from V_OS"), l * VOS * 1e3, "mV")],
            "goi": [("(1 + R_2/R_1)(R_1∥R_2) = R_2. Dùng nó để tính nhanh.", "(1 + R_2/R_1)(R_1∥R_2) = R_2. Use it as a shortcut.")],
            "giai": [(f"R_2·I_B = {g(R2, 'Ω')}·{g(IB, 'A')} = {g(R2 * IB, 'V')}.",) * 2, (f"R_p = R_1∥R_2 = {g(R, 'Ω')}. Khi đó chỉ còn R_2·I_OS = {g(R2 * IOS, 'V')}.", f"R_p = R_1∥R_2 = {g(R, 'Ω')}. Only R_2·I_OS = {g(R2 * IOS, 'V')} is left."), (f"{l}·V_OS = {g(l * VOS, 'V')}.",) * 2],
            "ts": {"R1": R1, "R2": R2, "ib": IB, "ios": 0, "vos": 0, "rp": 0}}


@bai("ib_schmitt", "Đặt ngưỡng cho mạch Schmitt", "Set the thresholds of a Schmitt trigger", VUA, "oa_so_sanh", "oa_so_sanh", R1=[5e3, 1e4], V=[2, 4, 5, 6.5])
def _(R1, V):
    R2 = R1 * (13 / V - 1)
    return {"de": (f"Mạch Schmitt đảo có đầu ra ±13 V, R_1 = {g(R1, 'Ω')} nối từ chân không đảo xuống đất, R_2 nối từ đầu ra về chân đó. Cần hai ngưỡng ±{V} V.", f"An inverting Schmitt trigger has a ±13 V output, R_1 = {g(R1, 'Ω')} from the noninverting input to ground and R_2 from the output to that input. The thresholds must be ±{V} V."),
            "hoi": [so("R_2", R2 / 1e3, "kΩ"), so(("Độ rộng trễ", "Hysteresis width"), 2 * V, "V"), so(("Biên độ nhiễu lớn nhất mà đầu ra không giật", "Largest noise amplitude without chatter"), V, "V")],
            "goi": [("V_TH = 13·R_1/(R_1 + R_2).",) * 2, ("Nhiễu dao động từ −N tới +N, tức 2N, phải nhỏ hơn độ rộng trễ.", "Noise swings from −N to +N, that is 2N, and must stay below the hysteresis width.")],
            "giai": [(f"R_2 = R_1(13/{V} − 1) = {g(R2, 'Ω')}.",) * 2, (f"Độ rộng trễ {2 * V:g} V chịu được nhiễu biên độ tới {V} V.", f"A hysteresis of {2 * V:g} V tolerates noise up to {V} V in amplitude.")], "ts": {"R1": R1, "R2": R2}}


@bai("ib_555", "Thiết kế mạch dao động 555", "Design a 555 oscillator", VUA, "oa_555", "oa_555", f=[1e3, 5e3, 2e4, 5e4], D=[60, 70, 75, 80], C=[1e-9, 1e-8])
def _(f, D, C):
    tong = 1.44 / (f * C)
    RB, RA = tong * (1 - D / 100), tong * (2 * D / 100 - 1)
    return {"de": (f"Dùng 555 tạo xung {g(f, 'Hz')} với D = {D} %, tụ C = {g(C, 'F')}.", f"Use a 555 to make a {g(f, 'Hz')} pulse train with D = {D} % and C = {g(C, 'F')}."),
            "hoi": [so("R_A + 2R_B", tong / 1e3, "kΩ"), so("R_B", RB / 1e3, "kΩ"), so("R_A", RA / 1e3, "kΩ")],
            "goi": [("f_0 = 1.44/((R_A + 2R_B)·C).",) * 2, ("1 − D = R_B/(R_A + 2R_B).",) * 2],
            "giai": [(f"R_A + 2R_B = 1.44/(f_0·C) = {g(tong, 'Ω')}.",) * 2, (f"R_B = (1 − {D / 100:g})·{g(tong, 'Ω')} = {g(RB, 'Ω')}, R_A = {g(RA, 'Ω')}.",) * 2], "ts": {"RA": RA, "RB": RB, "C": C}}


@bai("ib_on_ap", "Nhiệt trên ổn áp tuyến tính", "Heat in a linear regulator", VUA, "oa_on_ap", "oa_on_ap", VI=[9, 12, 15], VO=[3.3, 5], IO=[0.1, 0.2, 0.5], th=[15, 25, 40], TA=[25, 40])
def _(VI, VO, IO, th, TA):
    R2, P = 1e4 * (VO / 1.25 - 1), (VI - VO) * IO
    return {"de": (f"Ổn áp tuyến tính có V_REF = 1.25 V, R_1 = 10 kΩ, V_I = {VI} V, V_O = {VO} V, I_O = {IO} A. Vỏ và tản nhiệt cho θ_JA = {th} °C/W, nhiệt độ phòng {TA} °C.", f"A linear regulator has V_REF = 1.25 V, R_1 = 10 kΩ, V_I = {VI} V, V_O = {VO} V and I_O = {IO} A. The package and heat sink give θ_JA = {th} °C/W in a {TA} °C room."),
            "hoi": [so("R_2", R2 / 1e3, "kΩ"), so(("Công suất trên transistor", "Power in the transistor"), P, "W"), so(("Nhiệt độ mối nối", "Junction temperature"), TA + th * P, "°C"), so(("Tỉ lệ D nếu dùng nguồn xung hạ áp lý tưởng", "Duty cycle D of an ideal step-down converter"), 100 * VO / VI, "%")],
            "goi": [("V_O = (1 + R_2/R_1)·V_REF.",) * 2, ("Mỗi watt làm mối nối nóng thêm θ_JA độ.", "Every watt raises the junction by θ_JA degrees.")],
            "giai": [(f"R_2 = 10 kΩ·({VO}/1.25 − 1) = {g(R2, 'Ω')}.",) * 2, (f"P = ({VI} − {VO})·{IO} = {g(P)} W. T_J = {TA} + {th}·{g(P)} = {g(TA + th * P)} °C.",) * 2 , (f"D = {VO}/{VI} = {g(100 * VO / VI)} %.",) * 2] + [("Quá 125 °C là vượt mức cho phép của phần lớn chip silic: cần tản nhiệt tốt hơn hoặc dùng nguồn xung.", "Above 125 °C most silicon chips are out of specification: use a better heat sink or a switching supply.")] * (TA + th * P > 125), "ts": {"vi": VI, "R1": 1e4, "R2": R2, "il": IO}}


@bai("ib_dac", "Bộ biến đổi số sang tương tự", "Digital-to-analog converter", DE, "oa_dac", "oa_dac", ma=range(1, 16), n=[8, 10, 12, 16])
def _(ma, n):
    return {"de": (f"DAC R-2R bốn bit có V_REF = 5 V, R_f = R, đầu ra đảo. Mã vào là {ma:04b}.", f"A 4-bit R-2R DAC has V_REF = 5 V, R_f = R and an inverting output. The input code is {ma:04b}."),
            "hoi": [so("vo", -5 * ma / 16, "V", 0.005), so(("1 LSB", "1 LSB"), 5000 / 16, "mV"), so((f"SNR lý tưởng của bộ biến đổi {n} bit", f"Ideal SNR of a {n}-bit converter"), 6.02 * n + 1.76, "dB", 0.005)],
            "goi": [("D = mã/16.", "D = code/16."), ("SNR = 6.02n + 1.76 dB.",) * 2],
            "giai": [(f"{ma:04b} = {ma}, D = {ma}/16, vo = −5·{ma}/16 = {g(-5 * ma / 16, '', 4)} V.",) * 2, (f"SNR = 6.02·{n} + 1.76 = {6.02 * n + 1.76:.1f} dB.",) * 2], "ts": {f"b{i + 1}": ma >> (3 - i) & 1 for i in range(4)}}


# ==================== CMOS ====================
_CHO = ("μ_n·C_ox = 50 µA/V², V_TH = 0.7 V",) * 2


@bai("ib_dong", "Vùng làm việc và dòng máng", "Operating region and drain current", DE, "mos_iv", "mos_iv", WL=[5, 10, 20, 40], VGS=[0.5, 1.2, 1.5, 1.7, 2], VDS=[0.2, 0.4, 1.5, 2])
def _(WL, VGS, VDS):
    k, o = 50e-6 * WL, VGS - 0.7
    vung = 0 if o <= 0 else 1 if VDS < o else 2
    i = [0, k * (o * VDS - VDS ** 2 / 2), k / 2 * o * o][vung]
    return {"de": (f"NMOS có {_CHO[0]}, W/L = {WL}, bỏ qua λ. Đặt V_GS = {VGS} V, V_DS = {VDS} V.", f"An NMOS has {_CHO[1]}, W/L = {WL}, with λ ignored. V_GS = {VGS} V, V_DS = {VDS} V."),
            "hoi": [chon(("Vùng làm việc", "Region"), vung, ("Tắt", "Off"), ("Tuyến tính (triode)", "Triode"), ("Bão hoà", "Saturation")), so("I_D", i * 1e6, "µA")],
            "goi": [("So V_GS với V_TH trước, rồi so V_DS với V_GS − V_TH.", "Compare V_GS with V_TH first, then V_DS with V_GS − V_TH.")],
            "giai": [(f"V_GS − V_TH = {g(o)} V, V_DS = {VDS} V.",) * 2, [("V_GS nhỏ hơn ngưỡng nên transistor tắt, dòng bằng 0.", "V_GS is below the threshold, so the transistor is off and the current is 0."), (f"V_DS nhỏ hơn: triode. I_D = {g(k * 1e6)} µA/V²·({g(o)}·{VDS} − {VDS}²/2) = {g(i, 'A')}.", f"V_DS is smaller: triode. I_D = {g(k * 1e6)} µA/V²·({g(o)}·{VDS} − {VDS}²/2) = {g(i, 'A')}."), (f"V_DS lớn hơn: bão hoà. I_D = ½·{g(k * 1e6)} µA/V²·{g(o)}² = {g(i, 'A')}.", f"V_DS is larger: saturation. I_D = ½·{g(k * 1e6)} µA/V²·{g(o)}² = {g(i, 'A')}.")][vung]],
            "ts": {"wl": WL, "vgs": VGS, "vds": VDS}}


@bai("ib_than", "Hiệu ứng thân và điện trở ra", "Body effect and output resistance", VUA, "mos_bac2", "mos_bac2", ga=[0.3, 0.4, 0.5], vsb=[0.5, 1, 2], la=[0.05, 0.1, 0.2])
def _(ga, vsb, la):
    vt = 0.6 + ga * (math.sqrt(0.7 + vsb) - math.sqrt(0.7))
    i = 5e-4 * (1.6 - vt) ** 2
    return {"de": (f"NMOS có V_TH0 = 0.6 V, γ = {ga} V^{{½}}, 2Φ_F = 0.7 V, λ = {la} V⁻¹, μ_n·C_ox·W/L = 1 mA/V². Cực nguồn cao hơn đế V_SB = {vsb} V, V_GS = 1.6 V, transistor bão hoà.", f"An NMOS has V_TH0 = 0.6 V, γ = {ga} V^{{½}}, 2Φ_F = 0.7 V, λ = {la} V⁻¹ and μ_n·C_ox·W/L = 1 mA/V². The source is V_SB = {vsb} V above the substrate, V_GS = 1.6 V, and the device is saturated."),
            "hoi": [so("V_TH", vt * 1e3, "mV", 0.01), so(("I_D khi bỏ qua λ", "I_D ignoring λ"), i * 1e6, "µA"), so("r_o ≈ 1/(λI_D)", 1 / (la * i) / 1e3, "kΩ", 0.03)],
            "goi": [("V_TH = V_TH0 + γ(√(2Φ_F + V_SB) − √(2Φ_F)).",) * 2],
            "giai": [(f"V_TH = 0.6 + {ga}·({g(math.sqrt(0.7 + vsb), '', 4)} − 0.8367) = {g(vt, 'V', 4)}.",) * 2, (f"I_D = ½·1 mA/V²·(1.6 − {g(vt, '', 4)})² = {g(i, 'A')}. r_o = {g(1 / (la * i), 'Ω')}.",) * 2], "ts": {"ga": ga, "vsb": vsb, "la": la, "vds": 2}}


@bai("ib_gm", "Tính hỗ dẫn", "Compute the transconductance", DE, "mos_gm", "mos_gm", WL=[10, 20, 40, 80], ID=[50, 100, 200, 400])
def _(WL, ID):
    k, i = 50e-6 * WL, ID * 1e-6
    gm, o = math.sqrt(2 * k * i), math.sqrt(2 * i / k)
    return {"de": (f"NMOS bão hoà có μ_n·C_ox = 50 µA/V², W/L = {WL}, I_D = {ID} µA.", f"A saturated NMOS has μ_n·C_ox = 50 µA/V², W/L = {WL} and I_D = {ID} µA."),
            "hoi": [so("V_GS − V_TH", o * 1e3, "mV"), so("g_m", gm * 1e6, "µS"), so(("g_m khi I_D tăng gấp bốn, W/L giữ nguyên", "g_m when I_D is four times larger with the same W/L"), 2 * gm * 1e6, "µS")],
            "goi": [("Từ I_D = ½k(V_GS − V_TH)² suy ra V_GS − V_TH.", "Solve I_D = ½k(V_GS − V_TH)² for V_GS − V_TH."), ("g_m = √(2k·I_D) = 2I_D/(V_GS − V_TH).",) * 2],
            "giai": [(f"k = {g(k * 1e6)} µA/V². V_GS − V_TH = √(2·{ID}/{g(k * 1e6)}) = {g(o, 'V')}.",) * 2, (f"g_m = 2·{ID} µA/{g(o, 'V')} = {g(gm, 'S')}. Dòng gấp bốn thì g_m gấp √4 = 2 lần.", f"g_m = 2·{ID} µA/{g(o, 'V')} = {g(gm, 'S')}. Four times the current gives √4 = 2 times g_m.")], "ts": {"wl": WL, "vb": 0.7 + o}}


@bai("ib_cs", "Điểm tĩnh và độ lợi nguồn chung", "Bias point and gain of a common-source stage", VUA, "mos_cs", "mos_cs", WL=[20, 40], o=[0.2, 0.3, 0.4], RD=[4e3, 5e3, 8e3])
def _(WL, o, RD):
    k = 50e-6 * WL
    i, gm = k / 2 * o * o, k * o
    return {"de": (f"Tầng nguồn chung có V_DD = 3 V, {_CHO[0]}, W/L = {WL}, R_D = {g(RD, 'Ω')}, V_in tĩnh = {0.7 + o:g} V. Bỏ qua λ.", f"A common-source stage has V_DD = 3 V, {_CHO[1]}, W/L = {WL}, R_D = {g(RD, 'Ω')} and a bias V_in = {0.7 + o:g} V. Ignore λ."),
            "hoi": [so(("Dòng tĩnh I_D", "Bias current I_D"), i * 1e6, "µA"), so(("V_out tĩnh", "Bias V_out"), 3 - i * RD, "V"), so("A_v", -gm * RD, "V/V"), so(("V_out thấp nhất để còn bão hoà (tại điểm tĩnh)", "Lowest V_out for saturation (at the bias point)"), o, "V")],
            "goi": [("Tính I_D trước, rồi V_out = V_DD − I_D·R_D.", "Find I_D first, then V_out = V_DD − I_D·R_D."), ("A_v = −g_m·R_D với g_m = k(V_GS − V_TH).", "A_v = −g_m·R_D with g_m = k(V_GS − V_TH).")],
            "giai": [(f"I_D = ½·{g(k * 1e3)} mA/V²·{o}² = {g(i, 'A')}. V_out = 3 − {g(i * RD)} = {g(3 - i * RD)} V.",) * 2, (f"g_m = {g(gm, 'S')}, A_v = −{g(gm * RD)}.",) * 2], "ts": {"wl": WL, "vb": 0.7 + o, "RD": RD, "la": 0}}


@bai("ib_rs", "Suy biến cực nguồn", "Source degeneration", VUA, "mos_rs", None, gm=[0.5, 1, 2, 4], RS=[500, 1000, 2000], RD=[5e3, 1e4, 2e4])
def _(gm, RS, RD):
    G = gm * 1e-3
    A = -G * RD / (1 + G * RS)
    return {"de": (f"Tầng nguồn chung có g_m = {gm} mS, R_D = {g(RD, 'Ω')}, R_S = {g(RS, 'Ω')}. Bỏ qua r_o và hiệu ứng thân.", f"A common-source stage has g_m = {gm} mS, R_D = {g(RD, 'Ω')} and R_S = {g(RS, 'Ω')}. Ignore r_o and the body effect."),
            "hoi": [so(("A_v khi có R_S", "A_v with R_S"), A, "V/V"), so(("Hỗ dẫn tương đương G_m", "Equivalent transconductance G_m"), G / (1 + G * RS) * 1e6, "µS"), so(("A_v đổi bao nhiêu phần trăm khi g_m tăng 20 %", "Percentage change of A_v when g_m rises 20 %"), 100 * (1.2 * (1 + G * RS) / (1 + 1.2 * G * RS) - 1), "%", 0.04)],
            "goi": [("A_v = −g_m·R_D/(1 + g_m·R_S).",) * 2, ("Tính lại A_v với 1.2·g_m rồi so với giá trị cũ.", "Recompute A_v with 1.2·g_m and compare.")],
            "giai": [(f"g_m·R_S = {g(G * RS)}, A_v = −{g(G * RD)}/(1 + {g(G * RS)}) = {g(A)}.",) * 2, (f"Với 1.2·g_m: A_v = {g(1.2 * -G * RD / (1 + 1.2 * G * RS))}. Không có R_S thì A_v đổi đủ 20 %.", f"With 1.2·g_m: A_v = {g(1.2 * -G * RD / (1 + 1.2 * G * RS))}. Without R_S it would change by the full 20 %.")]}


@bai("ib_sf", "Mạch lặp nguồn kéo tải", "A source follower driving a load", VUA, "mos_sf", None, gm=[1, 2, 4], mb=[0.1, 0.2], RS=[1e3, 5e3, 1e4])
def _(gm, mb, RS):
    G, t = gm * 1e-3, gm * 1e-3 * (1 + mb)
    return {"de": (f"Mạch lặp nguồn có g_m = {gm} mS, g_mb = {g(gm * mb)} mS, R_S = {g(RS, 'Ω')}. Bỏ qua r_o.", f"A source follower has g_m = {gm} mS, g_mb = {g(gm * mb)} mS and R_S = {g(RS, 'Ω')}. Ignore r_o."),
            "hoi": [so(("Độ lợi A_v", "Gain A_v"), G * RS / (1 + t * RS), "V/V"), so(("Điện trở nhìn vào cực nguồn", "Resistance looking into the source"), 1 / t, "Ω"), so(("Độ lợi khi R_S rất lớn", "Gain for a very large R_S"), G / t, "V/V")],
            "goi": [("A_v = g_m·R_S/(1 + (g_m + g_mb)·R_S).",) * 2],
            "giai": [(f"A_v = {g(G * RS)}/(1 + {g(t * RS)}) = {g(G * RS / (1 + t * RS))}.",) * 2, (f"1/(g_m + g_mb) = {g(1 / t, 'Ω')}. Giới hạn: g_m/(g_m + g_mb) = {g(G / t)}.", f"1/(g_m + g_mb) = {g(1 / t, 'Ω')}. The limit is g_m/(g_m + g_mb) = {g(G / t)}.")]}


@bai("ib_cascode", "Điện trở ra của cascode", "Output resistance of a cascode", VUA, "mos_cascode", None, gm=[0.5, 1, 2], ro=[20, 50, 100], o=[0.2, 0.3])
def _(gm, ro, o):
    R = (1 + gm * ro) * ro + ro
    return {"de": (f"Cascode NMOS có g_m2 = {gm} mS, r_o1 = r_o2 = {ro} kΩ, mỗi transistor có V_GS − V_TH = {o} V. Bỏ qua hiệu ứng thân.", f"An NMOS cascode has g_m2 = {gm} mS, r_o1 = r_o2 = {ro} kΩ and V_GS − V_TH = {o} V in each device. Ignore the body effect."),
            "hoi": [so("R_out", R / 1e3, "MΩ"), so(("Lớn gấp mấy lần r_o", "How many times r_o"), R / ro, ""), so(("V_out nhỏ nhất với V_b tốt nhất", "Minimum V_out with the best V_b"), 2 * o, "V")],
            "goi": [("R_out = (1 + g_m2·r_o2)·r_o1 + r_o2.",) * 2], "giai": [(f"g_m·r_o = {g(gm * ro)}. R_out = (1 + {g(gm * ro)})·{ro} + {ro} = {g(R, '', 4)} kΩ.",) * 2, (f"Mỗi transistor cần {o} V để bão hoà, cộng lại {g(2 * o)} V.", f"Each device needs {o} V to stay saturated, {g(2 * o)} V in total.")]}


@bai("ib_vi_sai", "Cặp vi sai", "The differential pair", VUA, "mos_vi_sai", "mos_vi_sai", I=[1e-4, 2e-4, 4e-4], WL=[20, 40, 80], RD=[2e3, 5e3])
def _(I, WL, RD):
    k = 50e-6 * WL
    gm, v = math.sqrt(k * I), math.sqrt(2 * I / k)
    return {"de": (f"Cặp vi sai NMOS có I_SS = {g(I, 'A')}, μ_n·C_ox = 50 µA/V², W/L = {WL}, R_D = {g(RD, 'Ω')}.", f"An NMOS differential pair has I_SS = {g(I, 'A')}, μ_n·C_ox = 50 µA/V², W/L = {WL} and R_D = {g(RD, 'Ω')}."),
            "hoi": [so(("g_m của mỗi transistor khi cân bằng", "g_m of each device at balance"), gm * 1e6, "µS"), so(("Độ lợi vi sai |A_v|", "Differential gain |A_v|"), gm * RD, "V/V"), so(("ΔV_in làm một nhánh tắt", "ΔV_in that turns one side off"), v * 1e3, "mV")],
            "goi": [("Khi cân bằng, mỗi transistor chỉ mang I_SS/2.", "At balance each transistor carries only I_SS/2.")],
            "giai": [(f"g_m = √(2k·I_SS/2) = √({g(k * 1e3)} mA/V²·{g(I, 'A')}) = {g(gm, 'S')}. |A_v| = g_m·R_D = {g(gm * RD)}.",) * 2, (f"ΔV = √(2I_SS/k) = {g(v, 'V')}.",) * 2], "ts": {"I": I, "wl": WL, "RD": RD, "vd": v}}


@bai("ib_guong", "Sai số của gương dòng", "Error of a current mirror", VUA, "mos_guong", "mos_guong", I=[5e-5, 1e-4, 2e-4], n=[1, 2, 4], v1=[0.9, 1, 1.2], v2=[1.5, 2, 2.5], la=[0.05, 0.1, 0.2])
def _(I, n, v1, v2, la):
    r = (1 + la * v2) / (1 + la * v1)
    return {"de": (f"Gương dòng có I_REF = {g(I, 'A')}, (W/L)_2 = {n}·(W/L)_1, λ = {la} V⁻¹, V_DS1 = {v1} V, V_DS2 = {v2} V.", f"A current mirror has I_REF = {g(I, 'A')}, (W/L)_2 = {n}·(W/L)_1, λ = {la} V⁻¹, V_DS1 = {v1} V and V_DS2 = {v2} V."),
            "hoi": [so(("I_out lý tưởng", "Ideal I_out"), n * I * 1e6, "µA", 0.001), so(("I_out tính cả λ", "I_out including λ"), n * I * r * 1e6, "µA", 0.005), so(("Sai số", "Error"), 100 * (r - 1), "%", 0.05)],
            "goi": [("I_out/I_REF = n·(1 + λV_DS2)/(1 + λV_DS1).",) * 2], "giai": [(f"{n}·{g(I, 'A')}·{1 + la * v2:g}/{1 + la * v1:g} = {g(n * I * r, 'A', 4)}, lệch {g(100 * (r - 1))} %.", f"{n}·{g(I, 'A')}·{1 + la * v2:g}/{1 + la * v1:g} = {g(n * I * r, 'A', 4)}, an error of {g(100 * (r - 1))} %.")],
            "ts": {"I": I, "n": n, "vo": v2, "la": la}}


@bai("ib_miller", "Cực vào theo Miller", "The Miller input pole", KHO, "mos_miller", "mos_miller", RS=[1e4, 2e4, 5e4], RD=[5e3, 1e4], cgs=[50, 100, 200], cgd=[10, 20, 40])
def _(RS, RD, cgs, cgd):
    A = 6e-4 * RD
    c = cgs + (1 + A) * cgd
    f = 1 / (2 * math.pi * RS * c * 1e-15)
    return {"de": (f"Tầng nguồn chung có g_m = 0.6 mS, R_D = {g(RD, 'Ω')}, R_S = {g(RS, 'Ω')} (điện trở nguồn tín hiệu), C_GS = {cgs} fF, C_GD = {cgd} fF. Bỏ qua r_o.", f"A common-source stage has g_m = 0.6 mS, R_D = {g(RD, 'Ω')}, R_S = {g(RS, 'Ω')} (signal source resistance), C_GS = {cgs} fF and C_GD = {cgd} fF. Ignore r_o."),
            "hoi": [so(("Điện dung vào", "Input capacitance"), c, "fF"), so(("Cực vào", "Input pole"), f / 1e6, "MHz"), so(("Điểm không g_m/(2πC_GD)", "Zero at g_m/(2πC_GD)"), 6e-4 / (2 * math.pi * cgd * 1e-15) / 1e9, "GHz")],
            "goi": [("C_GD được nhân với 1 + g_m·R_D.", "C_GD is multiplied by 1 + g_m·R_D.")],
            "giai": [(f"g_m·R_D = {g(A)}. C_in = {cgs} + {g(1 + A)}·{cgd} = {g(c)} fF.",) * 2, (f"f_in = 1/(2πR_S·C_in) = {g(f, 'Hz')}.",) * 2], "ts": {"RS": RS, "RD": RD, "cgs": cgs * 1e-15, "cgd": cgd * 1e-15}}


@bai("ib_nhieu", "Nhiễu của điện trở và của tụ lấy mẫu", "Noise of a resistor and of a sampling capacitor", VUA, "mos_nhieu", "mos_nhieu", R=[50, 1e3, 1e4], C=[0.1, 1, 5], dich=[20, 30, 50])
def _(R, C, dich):
    vn, vc = math.sqrt(4 * K_B * 300 * R), math.sqrt(K_B * 300 / (C * 1e-12))
    return {"de": (f"Mạch lấy mẫu có R = {g(R, 'Ω')}, C = {C} pF, T = 300 K, k = 1.38·10⁻²³ J/K.", f"A sampling circuit has R = {g(R, 'Ω')} and C = {C} pF at T = 300 K, with k = 1.38·10⁻²³ J/K."),
            "hoi": [so(("Mật độ nhiễu của R", "Noise density of R"), vn * 1e9, "nV/√Hz"), so(("Nhiễu hiệu dụng trên tụ", "Rms noise on the capacitor"), vc * 1e6, "µV"), so((f"C cần có để nhiễu còn {dich} µV", f"C needed to bring the noise down to {dich} µV"), K_B * 300 / (dich * 1e-6) ** 2 * 1e12, "pF")],
            "goi": [("√(4kTR) và √(kT/C). Cái thứ hai không chứa R.", "√(4kTR) and √(kT/C). The second does not contain R.")],
            "giai": [(f"√(4kTR) = {g(vn * 1e9)} nV/√Hz. √(kT/C) = {g(vc, 'V')}.",) * 2, (f"C = kT/V_n² = {g(K_B * 300 / (dich * 1e-6) ** 2, 'F')}.",) * 2], "ts": {"R": R, "C": C * 1e-12, "T": 300}}


@bai("ib_ota", "Tốc độ quét và độ lợi của OTA", "Slew rate and gain of an OTA", VUA, "mos_ota", "mos_ota", CL=[2, 5, 10], SR=[10, 20, 50])
def _(CL, SR):
    I = SR * 1e6 * CL * 1e-12
    gm, ro = math.sqrt(2e-3 * I), 1 / (0.1 * I / 2)
    return {"de": (f"OTA năm transistor phải kéo C_L = {CL} pF với SR = {SR} V/µs. Cặp vào có μ_n·C_ox·W/L = 2 mA/V², mọi λ = 0.1 V⁻¹.", f"A five-transistor OTA must drive C_L = {CL} pF with SR = {SR} V/µs. The input pair has μ_n·C_ox·W/L = 2 mA/V² and every λ = 0.1 V⁻¹."),
            "hoi": [so("I_SS", I * 1e6, "µA"), so(("g_m của cặp vào", "g_m of the input pair"), gm * 1e6, "µS"), so(("Độ lợi vòng hở g_m(r_o2 ∥ r_o4)", "Open-loop gain g_m(r_o2 ∥ r_o4)"), gm * ro / 2, "V/V")],
            "goi": [("SR = I_SS/C_L.",) * 2, ("Mỗi transistor mang I_SS/2, nên r_o = 1/(λ·I_SS/2).", "Each device carries I_SS/2, so r_o = 1/(λ·I_SS/2).")],
            "giai": [(f"I_SS = {SR} V/µs · {CL} pF = {g(I, 'A')}. g_m = √(2 mA/V²·I_SS) = {g(gm, 'S')}.",) * 2, (f"r_o = {g(ro, 'Ω')}, r_o∥r_o = {g(ro / 2, 'Ω')}, A_v = {g(gm * ro / 2)}.",) * 2], "ts": {"I": I, "cl": CL * 1e-12, "b": 1}}


@bai("ib_bien_pha", "Biên pha của hệ hai cực", "Phase margin of a two-pole system", KHO, "mos_on_dinh", None, f1=[1e3, 1e4], A=[1e3, 1e4], x=[0.5, 1, 2, 3])
def _(f1, A, x):
    # đặt cực hai theo tần số có độ lợi 1 thật: |βH(fu)| = 1
    u = f1 * A / math.sqrt(1 + 1 / x ** 2)
    f2 = x * u
    pm = 180 - math.degrees(math.atan(u / f1)) - math.degrees(math.atan(1 / x))
    return {"de": (f"Độ lợi vòng một chiều là {A:g}, hai cực ở f_p1 = {g(f1, 'Hz')} và f_p2 = {g(f2, 'Hz', 4)}. Tần số có độ lợi vòng bằng 1 là f_u = {g(u, 'Hz', 4)}.", f"The dc loop gain is {A:g} with poles at f_p1 = {g(f1, 'Hz')} and f_p2 = {g(f2, 'Hz', 4)}. The loop gain is 1 at f_u = {g(u, 'Hz', 4)}."),
            "hoi": [so(("Pha của độ lợi vòng tại f_u", "Phase of the loop gain at f_u"), pm - 180, "°", 0.01), so(("Biên pha", "Phase margin"), pm, "°", 0.02), chon(("Đáp ứng bước vòng kín", "Closed-loop step response"), int(pm < 60), ("Gần như không vọt lố", "Almost no overshoot"), ("Có vọt lố rõ", "Clear overshoot"))],
            "goi": [("Mỗi cực góp −arctan(f_u/f_p).", "Each pole contributes −arctan(f_u/f_p)."), ("Biên pha bằng 180° cộng pha tại f_u.", "The phase margin is 180° plus the phase at f_u.")],
            "giai": [(f"−arctan({g(u / f1)}) − arctan({g(1 / x)}) = −{math.degrees(math.atan(u / f1)):.1f}° − {math.degrees(math.atan(1 / x)):.1f}° = {pm - 180:.1f}°.",) * 2, (f"Biên pha {pm:.1f}°. Mốc thường dùng là 60°.", f"The phase margin is {pm:.1f}°. The usual target is 60°.")]}


@bai("ib_bandgap", "Tỉ số điện trở của mạch bandgap", "Resistor ratio of a bandgap reference", KHO, "mos_bandgap", "mos_bandgap", n=[8, 16, 24, 31], V=[0.7, 0.72, 0.75], I=[1e-5, 5e-5])
def _(n, V, I):
    dv, r = V_T * math.log(n), 17.2 / math.log(n) - 1
    return {"de": (f"Mạch bandgap dùng op-amp có tỉ lệ diện tích n = {n}, V_BE2 = {V} V ở 300 K (V_T = 25.85 mV). Dòng mỗi nhánh cần là {g(I, 'A')}.", f"An op-amp bandgap reference has an area ratio n = {n} and V_BE2 = {V} V at 300 K (V_T = 25.85 mV). Each branch should carry {g(I, 'A')}."),
            "hoi": [so("ΔV_BE", dv * 1e3, "mV"), so("R_3", dv / I / 1e3, "kΩ"), so(("R_2/R_3 để triệt trôi nhiệt", "R_2/R_3 for zero drift"), r, ""), so("V_out", V + V_T * 17.2, "V", 0.01)],
            "goi": [("ΔV_BE nằm trọn trên R_3.", "All of ΔV_BE appears across R_3."), ("(1 + R_2/R_3)·ln n = 17.2.",) * 2],
            "giai": [(f"ΔV_BE = 25.85 mV·ln {n} = {g(dv, 'V')}. R_3 = ΔV_BE/I = {g(dv / I, 'Ω')}.",) * 2, (f"R_2/R_3 = 17.2/{g(math.log(n))} − 1 = {g(r)}. V_out = {V} + 17.2·25.85 mV = {g(V + V_T * 17.2)} V.",) * 2], "ts": {"n": n, "tl": r, "T": 300}}


# ==================== MẠCH SỐ THỰC TẾ ====================
@bai("ib_bien_nhieu", "Biên nhiễu và fan-out", "Noise margins and fan-out", DE, "ic_muc", None,
     h=[(4.4, 3.15, 1.35, 0.1), (2.4, 2.0, 0.8, 0.4), (2.7, 2.0, 0.8, 0.5), (2.9, 2.1, 0.9, 0.1)], io=[(20, 20), (400, 8000), (4000, 4000)], ii=[(1, 1), (20, 400), (40, 200)])
def _(h, io, ii):
    voh, vih, vil, vol = h
    nh, nl = io[0] // ii[0], io[1] // ii[1]
    return {"de": (f"Một họ cổng logic có V_OHmin = {voh} V, V_IHmin = {vih} V, V_ILmax = {vil} V, V_OLmax = {vol} V. Một đầu ra cấp được {io[0]} µA ở mức cao và hút được {io[1]} µA ở mức thấp. Mỗi đầu vào cần {ii[0]} µA ở mức cao và {ii[1]} µA ở mức thấp.",
                   f"A logic family has V_OHmin = {voh} V, V_IHmin = {vih} V, V_ILmax = {vil} V and V_OLmax = {vol} V. An output can source {io[0]} µA when HIGH and sink {io[1]} µA when LOW. Each input needs {ii[0]} µA when HIGH and {ii[1]} µA when LOW."),
            "hoi": [so(("Biên nhiễu mức cao", "HIGH-state noise margin"), voh - vih, "V"), so(("Biên nhiễu mức thấp", "LOW-state noise margin"), vil - vol, "V"), so(("Fan-out", "Fan-out"), min(nh, nl), "", 0.001)],
            "goi": [("Biên nhiễu là khoảng cách giữa mức đầu ra bảo đảm và mức đầu vào đòi hỏi.", "A noise margin is the gap between what the output guarantees and what the input requires."), ("Tính fan-out riêng cho hai mức, làm tròn xuống, rồi lấy số nhỏ hơn.", "Work out the fan-out for each state, round down, then take the smaller.")],
            "giai": [(f"NM_H = {voh} − {vih} = {voh - vih:.3g} V. NM_L = {vil} − {vol} = {vil - vol:.3g} V.",) * 2, (f"Mức cao: {io[0]}/{ii[0]} → {nh}. Mức thấp: {io[1]}/{ii[1]} → {nl}. Fan-out = {min(nh, nl)}.", f"HIGH: {io[0]}/{ii[0]} → {nh}. LOW: {io[1]}/{ii[1]} → {nl}. Fan-out = {min(nh, nl)}.")]}


@bai("ib_tai_tu", "Thời gian chuyển mức và công suất", "Transition time and power", VUA, "ic_tai_tu", "ic_tai_tu", Rn=[50, 100, 150], C=[50, 100, 200], V=[1.8, 3.3, 5], f=[1, 1.5, 2])
def _(Rn, C, V, f):
    t, P = Rn * C * 1e-3, C * 1e-12 * V * V * f * 1e6
    return {"de": (f"Cổng CMOS có R_n = {Rn} Ω, V_CC = {V} V, kéo tải C_L = {C} pF. Đầu ra đổi ở tần số {f} MHz.", f"A CMOS gate with R_n = {Rn} Ω and V_CC = {V} V drives C_L = {C} pF. The output switches at {f} MHz."),
            "hoi": [so(("Thời gian xuống từ 70 % tới 30 % V_CC", "Fall time from 70 % to 30 % of V_CC"), t * math.log(7 / 3), "ns"), so(("Công suất động", "Dynamic power"), P * 1e3, "mW"), so(("Công suất nếu V_CC giảm một nửa", "Power if V_CC is halved"), P * 250, "mW")],
            "goi": [("V_out = V_CC·e^{−t/RC}, nên thời gian giữa hai mức là RC·ln(0.7/0.3).", "V_out = V_CC·e^{−t/RC}, so the time between the two levels is RC·ln(0.7/0.3)."), ("P = C_L·V_CC²·f.",) * 2],
            "giai": [(f"R_n·C_L = {g(t)} ns. t_f = 0.847·{g(t)} = {g(t * math.log(7 / 3))} ns.",) * 2, (f"P = {C} pF·{V}²·{f} MHz = {g(P, 'W')}. V_CC giảm một nửa thì P còn một phần tư: {g(P / 4, 'W')}.", f"P = {C} pF·{V}²·{f} MHz = {g(P, 'W')}. Halving V_CC leaves a quarter: {g(P / 4, 'W')}.")],
            "ts": {"C": C * 1e-12, "Rn": Rn, "Rp": Rn, "V": V, "f": f * 1e6}}


@bai("ib_tranh_bus", "Hai cổng tranh nhau một bus", "Two drivers fighting over a bus", DE, "ic_ba_tt", None, V=[3.3, 5], Rn=[50, 100, 150], Rp=[100, 200, 300])
def _(V, Rn, Rp):
    i, v = V / (Rn + Rp), V * Rn / (Rn + Rp)
    return {"de": (f"Do lỗi điều khiển, hai cổng ba trạng thái cùng lái một bus: một cổng kéo lên V_CC = {V} V qua R_p = {Rp} Ω, một cổng kéo xuống đất qua R_n = {Rn} Ω.", f"A control error lets two three-state gates drive one bus: one pulls up to V_CC = {V} V through R_p = {Rp} Ω, the other pulls down to ground through R_n = {Rn} Ω."),
            "hoi": [so(("Dòng chạy qua hai cổng", "Current through both gates"), i * 1e3, "mA"), so(("Điện áp trên bus", "Bus voltage"), v, "V"), so(("Công suất toả ra", "Power dissipated"), V * i * 1e3, "mW"), chon(("Khi cả hai cổng bị tắt, bus ở trạng thái", "With both gates disabled, the bus is"), 2, ("Mức 0", "LOW"), ("Mức 1", "HIGH"), ("Thả nổi (Z)", "Floating (Z)"))],
            "goi": [("Hai điện trở mắc nối tiếp giữa V_CC và đất.", "The two resistances are in series between V_CC and ground.")],
            "giai": [(f"I = {V}/({Rp} + {Rn}) = {g(i, 'A')}. V_bus = I·R_n = {g(v)} V.",) * 2, (f"P = V_CC·I = {g(V * i, 'W')}. Tắt cả hai thì không cổng nào lái dây: trạng thái Z.", f"P = V_CC·I = {g(V * i, 'W')}. With both off nothing drives the wire: state Z.")]}


@bai("ib_nho_truoc", "Tính bit nhớ bằng g và p", "Carries from g and p", VUA, "ic_nho_truoc", None, a=range(3, 16), b=range(3, 16), c0=[0, 1])
def _(a, b, c0):
    c = [c0]
    for i in range(4):
        c.append(a >> i & b >> i & 1 | (a | b) >> i & 1 & c[-1])
    return {"de": (f"Bộ cộng nhớ trước bốn bit nhận a = {a:04b}, b = {b:04b}, c_0 = {c0}. Dùng g_i = a_i·b_i và p_i = a_i + b_i.", f"A 4-bit carry-lookahead adder receives a = {a:04b}, b = {b:04b} and c_0 = {c0}. Use g_i = a_i·b_i and p_i = a_i + b_i."),
            "hoi": [bit("g_3g_2g_1g_0", f"{a & b:04b}"), bit("p_3p_2p_1p_0", f"{a | b:04b}"), bit("c_4c_3c_2c_1", "".join(map(str, c[:0:-1])))],
            "goi": [("g là AND từng bit, p là OR từng bit.", "g is the bitwise AND, p the bitwise OR."), ("c_{i+1} = g_i + p_i·c_i.",) * 2],
            "giai": [(f"g = {a & b:04b}, p = {a | b:04b}.",) * 2, (f"Lần lượt c_1 = {c[1]}, c_2 = {c[2]}, c_3 = {c[3]}, c_4 = {c[4]}. Kiểm lại: {a} + {b} + {c0} = {a + b + c0}.", f"In turn c_1 = {c[1]}, c_2 = {c[2]}, c_3 = {c[3]}, c_4 = {c[4]}. Check: {a} + {b} + {c0} = {a + b + c0}.")]}


@bai("ib_hamming", "Tìm và sửa bit sai", "Locate and correct the wrong bit", VUA, "ic_hamming", "ic_hamming", dl=range(16), sai=range(1, 8))
def _(dl, sai):
    b = [0] * 8
    b[3], b[5], b[6], b[7] = (dl >> i & 1 for i in (3, 2, 1, 0))
    for p in (1, 2, 4):
        b[p] = sum(b[i] for i in range(1, 8) if i & p and i != p) % 2
    dung = "".join(map(str, b[1:]))
    b[sai] ^= 1
    nhan = "".join(map(str, b[1:]))
    return {"de": (f"Nhận được từ mã Hamming b_1b_2…b_7 = {nhan}. Bit kiểm tra ở vị trí 1, 2, 4, kiểm tra chẵn. Có nhiều nhất một bit sai.", f"The Hamming word b_1b_2…b_7 = {nhan} is received. Check bits are at positions 1, 2 and 4 with even parity. At most one bit is wrong."),
            "hoi": [bit("S_4S_2S_1", f"{sai:03b}"), so(("Vị trí bit sai", "Position of the wrong bit"), sai, "", 0.001), bit(("Bốn bit dữ liệu đúng b_3b_5b_6b_7", "The four correct data bits b_3b_5b_6b_7"), f"{dl:04b}")],
            "goi": [("S_1 xét các vị trí 1, 3, 5, 7. S_2 xét 2, 3, 6, 7. S_4 xét 4, 5, 6, 7.", "S_1 covers positions 1, 3, 5, 7. S_2 covers 2, 3, 6, 7. S_4 covers 4, 5, 6, 7."), ("Đọc S_4S_2S_1 như một số nhị phân.", "Read S_4S_2S_1 as a binary number.")],
            "giai": [(f"S_4S_2S_1 = {sai:03b} = {sai}, nên bit {sai} sai.", f"S_4S_2S_1 = {sai:03b} = {sai}, so bit {sai} is wrong."), (f"Lật lại bit {sai}: {dung}. Dữ liệu là {dl:04b}.", f"Flip bit {sai} back: {dung}. The data is {dl:04b}.")],
            "ts": {"_vao": {f"b{i}": b[i] for i in range(1, 8)}}}


@bai("ib_bien_dinh_thoi", "Biên thiết lập và biên giữ", "Setup and hold margins", KHO, "ic_dinh_thoi", None, tp=[(3, 9), (4, 11), (2, 7)], tc=[(2, 21), (4, 30), (6, 16)], su=[2, 3, 5], th=[1, 3, 5], T=[50, 60, 80])
def _(tp, tc, su, th, T):
    Tm, hold = tp[1] + tc[1] + su, tp[0] + tc[0] - th
    return {"de": (f"Flip-flop có t_pd từ {tp[0]} tới {tp[1]} ns, t_su = {su} ns, t_h = {th} ns. Mạch tổ hợp giữa hai flip-flop trễ từ {tc[0]} tới {tc[1]} ns. Chu kỳ xung nhịp là {T} ns.", f"A flip-flop has t_pd from {tp[0]} to {tp[1]} ns, t_su = {su} ns and t_h = {th} ns. The logic between two flip-flops takes {tc[0]} to {tc[1]} ns. The clock period is {T} ns."),
            "hoi": [so(("Biên thiết lập", "Setup margin"), T - Tm, "ns"), so(("Biên giữ", "Hold margin"), hold, "ns"), so(("Tần số tối đa", "Maximum frequency"), 1e3 / Tm, "MHz")],
            "goi": [("Thiết lập dùng các trễ lớn nhất, giữ dùng các trễ nhỏ nhất.", "Setup uses the largest delays, hold the smallest.")],
            "giai": [(f"{T} − {tp[1]} − {tc[1]} − {su} = {T - Tm} ns.",) * 2, (f"{tp[0]} + {tc[0]} − {th} = {hold} ns.",) * 2, (f"T_min = {Tm} ns, f_max = {g(1e9 / Tm, 'Hz')}.",) * 2]}


@bai("ib_mtbf", "Bao lâu mạch đồng bộ hỏng một lần", "How often a synchronizer fails", KHO, "ic_ban_on", None, f=[14, 15, 16], a=[1e4, 1e5, 1e6], them_ns=[3, 6, 9])
def _(f, a, them_ns):
    tr = round(1e3 / f - 20, 1)
    m = math.exp(tr / 1.5) / (0.4 * f * 1e6 * a)
    return {"de": (f"Flip-flop 74LS74 có T_0 = 0.4 s, τ = 1.5 ns, t_su = 20 ns. Nó đồng bộ một tín hiệu đổi {a:.0f} lần mỗi giây ở xung nhịp {f} MHz. Lấy t_r = T_CK − t_su = {tr} ns.", f"A 74LS74 flip-flop has T_0 = 0.4 s, τ = 1.5 ns and t_su = 20 ns. It synchronizes a signal that changes {a:.0f} times per second with a {f} MHz clock. Take t_r = T_CK − t_su = {tr} ns."),
            "hoi": [so("MTBF", m, "s", 0.05), so((f"MTBF tăng bao nhiêu lần nếu t_r dài thêm {them_ns} ns", f"Factor by which MTBF grows if t_r is {them_ns} ns longer"), math.exp(them_ns / 1.5), "", 0.03)],
            "goi": [("MTBF = e^{t_r/τ}/(T_0·f·a). Giữ đủ chữ số ở số mũ.", "MTBF = e^{t_r/τ}/(T_0·f·a). Keep enough digits in the exponent.")],
            "giai": [(f"e^{{{tr}/1.5}} = {math.exp(tr / 1.5):.3g}. T_0·f·a = {0.4 * f * 1e6 * a:.3g} s⁻¹. MTBF = {m:.3g} s.",) * 2, (f"Thêm {them_ns} ns nhân MTBF với e^{{{them_ns}/1.5}} = {math.exp(them_ns / 1.5):.3g}.", f"Another {them_ns} ns multiplies MTBF by e^{{{them_ns}/1.5}} = {math.exp(them_ns / 1.5):.3g}.")]}


@bai("ib_bo_nho", "Dung lượng và đường địa chỉ", "Capacity and address lines", DE, "ic_sram", None, k=[13, 15, 17, 20], w=[8, 16, 32], m=[4, 8, 16])
def _(k, w, m):
    ten = f"{2 ** k // 1024}K" if k < 20 else "1M"
    return {"de": (f"Một chip SRAM tổ chức {ten} × {w}, mỗi bit là một ô sáu transistor. Cần ghép các chip này thành bộ nhớ {ten} × {w * m}.", f"An SRAM chip is organised as {ten} × {w} with six-transistor cells. Several chips are combined into a {ten} × {w * m} memory."),
            "hoi": [so(("Số đường địa chỉ của một chip", "Address lines of one chip"), k, "", 0.001), so(("Số bit trong một chip", "Bits in one chip"), 2 ** k * w, "bit", 0.005), so(("Số transistor của mảng nhớ, tính bằng triệu", "Transistors in the array, in millions"), 6 * 2 ** k * w / 1e6, ""), so(("Số chip cần ghép", "Chips needed"), m, "", 0.001)],
            "goi": [("n đường địa chỉ chọn được 2ⁿ từ. 1K = 1024.", "n address lines select 2ⁿ words. 1K = 1024."), ("Ghép song song để tăng bề rộng từ, địa chỉ dùng chung.", "Put chips in parallel to widen the word; they share the address.")],
            "giai": [(f"{ten} = 2^{{{k}}} nên cần {k} đường địa chỉ.", f"{ten} = 2^{{{k}}}, so {k} address lines are needed."), (f"2^{{{k}}}·{w} = {2 ** k * w} bit, nhân 6 được {g(6 * 2 ** k * w / 1e6)} triệu transistor.", f"2^{{{k}}}·{w} = {2 ** k * w} bits; times 6 gives {g(6 * 2 ** k * w / 1e6)} million transistors."), (f"{w * m}/{w} = {m} chip.", f"{w * m}/{w} = {m} chips.")]}


@bai("ib_dram", "Tín hiệu đọc và làm tươi DRAM", "DRAM read signal and refresh", VUA, "ic_dram", "ic_dram", cs=[20, 30, 40], cb=[200, 300, 400], h=[4096, 8192, 16384])
def _(cs, cb, h):
    dv = 1.25 * cs / (cs + cb)
    return {"de": (f"DRAM có C_S = {cs} fF, C_BL = {cb} fF, V_DD = 2.5 V. Đường bit nạp trước tới V_DD/2, ô nhớ đang giữ V_DD. Chip có {h} hàng, mỗi hàng phải làm tươi trong 64 ms.", f"A DRAM has C_S = {cs} fF, C_BL = {cb} fF and V_DD = 2.5 V. The bit line is precharged to V_DD/2 and the cell holds V_DD. The chip has {h} rows, each refreshed every 64 ms."),
            "hoi": [so(("Đường bit nhích lên", "Bit-line swing"), dv * 1e3, "mV"), so(("Điện áp còn trong ô sau khi đọc", "Cell voltage after the read"), 1.25 + dv, "V"), so(("Khoảng cách giữa hai lần làm tươi", "Time between two refreshes"), 64e3 / h, "µs")],
            "goi": [("Điện tích bảo toàn: C_S·V_DD + C_BL·V_DD/2 = (C_S + C_BL)·V.", "Charge is conserved: C_S·V_DD + C_BL·V_DD/2 = (C_S + C_BL)·V.")],
            "giai": [(f"ΔV = 1.25·{cs}/{cs + cb} = {g(dv, 'V')}. Ô và đường bit cùng ở {g(1.25 + dv, '', 4)} V, nên phải ghi lại.", f"ΔV = 1.25·{cs}/{cs + cb} = {g(dv, 'V')}. Cell and bit line both end at {g(1.25 + dv, '', 4)} V, so the cell must be rewritten."), (f"64 ms/{h} = {g(.064 / h, 's')}.",) * 2],
            "ts": {"D": 1, "cs": cs * 1e-15, "cb": cb * 1e-15}}


@bai("ib_lut", "Nạp nội dung cho LUT", "Fill in a LUT", VUA, "ic_fpga", None,
     d=[("(A ^ B) + C", "ABC"), ("AB + BC + AC", "ABC"), ("A ^ B ^ C", "ABC"), ("A'B + AC", "ABC"), ("(A + B)C'", "ABC"), ("A(B + C)'", "ABC"), ("A'B' + BC", "ABC")])
def _(d):
    f, dep = doc_ham(*d)[0], d[0].replace("'", "′").replace("^", "⊕")
    tra = "".join(str(int(i in f)) for i in range(7, -1, -1))
    return {"de": (f"Cài F = {dep} bằng một LUT ba đầu vào. Ô M_i được chọn khi ABC, đọc như số nhị phân, bằng i.", f"Implement F = {dep} in a 3-input LUT. Cell M_i is selected when ABC, read as a binary number, equals i."),
            "hoi": [bit(("Nội dung M_7M_6…M_1M_0", "Contents M_7M_6…M_1M_0"), tra), so(("LUT này làm được bao nhiêu hàm khác nhau", "Number of different functions this LUT can perform"), 256, "", 0.001)],
            "goi": [("Lập bảng chân trị tám dòng, dòng i là giá trị của M_i.", "Write the eight-row truth table; row i is the value of M_i."), ("Mỗi ô có hai lựa chọn.", "Each cell has two choices.")],
            "giai": [(f"F = 1 ở các dòng {', '.join(map(str, sorted(f)))}, nên M_7…M_0 = {tra}.", f"F = 1 in rows {', '.join(map(str, sorted(f)))}, so M_7…M_0 = {tra}."), ("2⁸ = 256.",) * 2]}


@bai("ib_chong_pho", "Tần số giả sau khi lấy mẫu", "The alias frequency", DE, "ic_lay_mau", "ic_lay_mau", f=[1000, 3000, 5000, 5500, 6500, 7000], fs=[8000, 9000, 10000])
def _(f, fs):
    fa = abs(f - round(f / fs) * fs)
    return {"de": (f"Tín hiệu sin {g(f, 'Hz')} được lấy mẫu ở {g(fs, 'Hz')}, không có bộ lọc trước.", f"A {g(f, 'Hz')} sine is sampled at {g(fs, 'Hz')} with no filter in front."),
            "hoi": [so(("Tần số Nyquist", "Nyquist frequency"), fs / 2e3, "kHz"), so(("Tần số dựng lại được từ các mẫu", "Frequency recovered from the samples"), fa / 1e3, "kHz"), chon(("Có chồng phổ không?", "Is there aliasing?"), int(f > fs / 2), ("Không", "No"), ("Có", "Yes"))],
            "goi": [("So tần số tín hiệu với f_s/2.", "Compare the signal frequency with f_s/2."), ("f_a = |f − n·f_s| với n nguyên sao cho f_a không vượt f_s/2.", "f_a = |f − n·f_s| with the integer n that keeps f_a within f_s/2.")],
            "giai": [(f"f_s/2 = {g(fs / 2, 'Hz')}. n = {round(f / fs)}, f_a = {g(fa, 'Hz')}.",) * 2], "ts": {"f": f, "fs": fs}}


@bai("ib_adc", "Mã của ADC song song", "Flash ADC code", DE, "ic_adc", None, n=[3, 4, 6, 8], vr=[2.56, 5, 10], x=[0.13, 0.37, 0.52, 0.68, 0.91])
def _(n, vr, x):
    v, l = round(vr * x, 2), vr / 2 ** n
    ma = math.floor(v / l + 1e-9)
    return {"de": (f"ADC song song {n} bit có V_REF = {vr} V, điện áp vào {v} V. Mã là phần nguyên của V_in/LSB.", f"A {n}-bit flash ADC has V_REF = {vr} V and input {v} V. The code is the integer part of V_in/LSB."),
            "hoi": [so("1 LSB", l * 1e3, "mV"), so(("Số bộ so sánh", "Number of comparators"), 2 ** n - 1, "", 0.001), bit(("Mã ra", "Output code"), f"{ma:0{n}b}")],
            "goi": [("LSB = V_REF/2ⁿ.",) * 2, ("Mỗi ngưỡng cần một bộ so sánh, và có 2ⁿ − 1 ngưỡng.", "Each threshold needs a comparator, and there are 2ⁿ − 1 thresholds.")],
            "giai": [(f"LSB = {vr}/{2 ** n} = {g(l, 'V', 4)}. Cần {2 ** n - 1} bộ so sánh.", f"LSB = {vr}/{2 ** n} = {g(l, 'V', 4)}. {2 ** n - 1} comparators are needed."), (f"{v}/LSB = {v / l:.2f} → {ma} = {ma:0{n}b}.",) * 2]}


@bai("ib_sar", "Bốn lần thử của ADC xấp xỉ liên tiếp", "Four trials of a SAR ADC", VUA, "ic_sar", "ic_sar", vi=[1.3, 2.6, 3.4, 5.1, 6.7, 9.2, 10.8, 11.5, 13.3, 14.6])
def _(vi):
    ma, thu, buoc = 0, [], []
    for b in (8, 4, 2, 1):
        v = ma + b
        thu.append(v)
        if v <= vi:
            ma = v
        buoc.append((f"Thử {v} V: {'giữ' if v <= vi else 'quá, bỏ'}.", f"Try {v} V: {'keep' if v <= vi else 'too much, drop'}."))
    return {"de": (f"ADC xấp xỉ liên tiếp bốn bit có các bit nặng 8, 4, 2, 1 V. Điện áp vào là {vi} V, xung nhịp 1 MHz, mỗi bit một nhịp.", f"A 4-bit successive-approximation ADC has bit weights of 8, 4, 2 and 1 V. The input is {vi} V and the clock is 1 MHz, one bit per clock."),
            "hoi": [so(("Điện áp DAC ở lần thử thứ hai", "DAC voltage in the second trial"), thu[1], "V", 0.001), so(("Điện áp DAC ở lần thử thứ tư", "DAC voltage in the fourth trial"), thu[3], "V", 0.001), bit(("Mã ra", "Output code"), f"{ma:04b}"), so(("Thời gian chuyển đổi", "Conversion time"), 4, "µs", 0.001)],
            "goi": [("Thử bit nặng nhất trước. Tổng vượt điện áp vào thì bỏ bit đó.", "Try the heaviest bit first. Drop it if the total exceeds the input.")], "giai": [*buoc, (f"{ma} V = {ma:04b}.",) * 2], "ts": {"vi": vi}}


# ==================== TRANSISTOR LƯỠNG CỰC ====================
@bai("ib_vbe", "Dòng góp theo VBE", "Collector current from VBE", DE, "bjt_iv", "bjt_iv", vbe=[0.6, 0.62, 0.64, 0.66, 0.68], bf=[50, 100, 200], lan=[2, 5, 10, 20])
def _(vbe, bf, lan):
    i = 1e-15 * math.exp(vbe / V_T)
    return {"de": (f"Transistor npn có I_S = 10⁻¹⁵ A, β = {bf}, V_BE = {vbe} V, V_T = 25.85 mV. Bỏ qua hiệu ứng Early.", f"An npn transistor has I_S = 10⁻¹⁵ A, β = {bf} and V_BE = {vbe} V, with V_T = 25.85 mV. Ignore the Early effect."),
            "hoi": [so("I_C", i * 1e6, "µA", 0.03), so("I_B", i / bf * 1e6, "µA", 0.03), so((f"V_BE phải tăng bao nhiêu để I_C gấp {lan}", f"Increase in V_BE for {lan} times the I_C"), V_T * math.log(lan) * 1e3, "mV")],
            "goi": [("I_C = I_S·e^{V_BE/V_T}.",) * 2, ("Tỉ số hai dòng chỉ phụ thuộc hiệu hai V_BE.", "The ratio of two currents depends only on the difference in V_BE.")],
            "giai": [(f"I_C = 10⁻¹⁵·e^{{{g(vbe / V_T, '', 4)}}} = {g(i, 'A')}. I_B = {g(i / bf, 'A')}.",) * 2, (f"ΔV_BE = V_T·ln {lan} = {g(V_T * math.log(lan), 'V')}.",) * 2], "ts": {"vbe": vbe, "bf": bf, "va": 1000}}


@bai("ib_ce", "Độ lợi của tầng cực phát chung", "Common-emitter gain", VUA, "bjt_ce", "bjt_ce", ic=[5e-5, 1e-4, 2e-4], bf=[100, 200], RC=[5e3, 1e4], RS=[5e3, 1e4, 2e4], RL=[1e4, 2e4])
def _(ic, bf, RC, RS, RL):
    gm = ic / V_T
    rpi, rt = bf / gm, RC * RL / (RC + RL)
    a = rpi / (rpi + RS) * gm * rt
    return {"de": (f"Tầng cực phát chung có I_C = {g(ic, 'A')}, β = {bf}, R_C = {g(RC, 'Ω')}, tải R_L = {g(RL, 'Ω')}, nguồn tín hiệu có R_S = {g(RS, 'Ω')}. V_T = 25.85 mV, bỏ qua r_o.", f"A common-emitter stage has I_C = {g(ic, 'A')}, β = {bf}, R_C = {g(RC, 'Ω')}, load R_L = {g(RL, 'Ω')} and source resistance R_S = {g(RS, 'Ω')}. V_T = 25.85 mV; ignore r_o."),
            "hoi": [so("g_m", gm * 1e3, "mS"), so("r_π", rpi / 1e3, "kΩ"), so(("Độ lợi v_out/v_s (có dấu)", "Gain v_out/v_s (with sign)"), -a, "V/V", 0.03)],
            "goi": [("g_m = I_C/V_T, r_π = β/g_m.",) * 2, ("R_S và r_π tạo thành bộ chia áp ở đầu vào.", "R_S and r_π form a voltage divider at the input.")],
            "giai": [(f"g_m = {g(gm, 'S')}, r_π = {g(rpi, 'Ω')}, R_C∥R_L = {g(rt, 'Ω')}.",) * 2, (f"A_v = −{g(rpi / (rpi + RS))}·{g(gm * rt)} = −{g(a)}.",) * 2], "ts": {"ic": ic, "bf": bf, "RC": RC, "RS": RS, "RL": RL, "va": 1000, "a": 0.002}}


@bai("ib_re", "Điện trở cực phát đổi độ lợi lấy tuyến tính", "Emitter resistance trades gain for linearity", VUA, "bjt_re", "bjt_re", ic=[1e-4, 2e-4], RE=[200, 500, 1000], RC=[5e3, 8e3], bf=[100, 200])
def _(ic, RE, RC, bf):
    gm = ic / V_T
    x = 1 + gm * RE
    return {"de": (f"Tầng cực phát chung có I_C = {g(ic, 'A')}, R_C = {g(RC, 'Ω')}, R_E = {g(RE, 'Ω')}, β = {bf}, V_T = 25.85 mV. Dùng G_m = g_m/(1 + g_m·R_E), bỏ qua r_o.", f"A common-emitter stage has I_C = {g(ic, 'A')}, R_C = {g(RC, 'Ω')}, R_E = {g(RE, 'Ω')}, β = {bf} and V_T = 25.85 mV. Use G_m = g_m/(1 + g_m·R_E) and ignore r_o."),
            "hoi": [so(("Độ lớn độ lợi khi không có R_E", "Gain magnitude without R_E"), gm * RC, "V/V"), so(("Độ lớn độ lợi khi có R_E", "Gain magnitude with R_E"), gm * RC / x, "V/V", 0.03), so(("Điện trở vào khi có R_E", "Input resistance with R_E"), (bf / gm + (bf + 1) * RE) / 1e3, "kΩ")],
            "goi": [("Độ lợi giảm 1 + g_m·R_E lần.", "The gain falls by a factor 1 + g_m·R_E."), ("R_i = r_π + (β + 1)·R_E.",) * 2],
            "giai": [(f"g_m = {g(gm, 'S')}, g_m·R_C = {g(gm * RC)}, 1 + g_m·R_E = {g(x)}.",) * 2, (f"|A_v| = {g(gm * RC / x)}, R_i = {g(bf / gm + (bf + 1) * RE, 'Ω')}.",) * 2], "ts": {"ic": ic, "RE": RE, "RC": RC, "bf": bf, "a": 0.01}}


@bai("ib_cc", "Mạch lặp cực phát kéo tải nặng", "Emitter follower with a heavy load", VUA, "bjt_cc", None, RS=[5e3, 1e4, 2e4], RL=[500, 1000, 2000], bf=[50, 100, 200], ic=[1e-3, 2e-3])
def _(RS, RL, bf, ic):
    r = bf * V_T / ic
    ri = r + (bf + 1) * RL
    return {"de": (f"Nguồn có nội trở {g(RS, 'Ω')} kéo tải {g(RL, 'Ω')} qua mạch lặp cực phát, I_C = {g(ic, 'A')}, β = {bf}, V_T = 25.85 mV.", f"A source with resistance {g(RS, 'Ω')} drives a {g(RL, 'Ω')} load through an emitter follower with I_C = {g(ic, 'A')}, β = {bf} and V_T = 25.85 mV."),
            "hoi": [so(("Độ lợi khi nối thẳng, không có transistor", "Gain when connected directly, no transistor"), RL / (RL + RS), "V/V"), so(("Điện trở vào của mạch lặp", "Input resistance of the follower"), ri / 1e3, "kΩ"), so(("Độ lợi khi có mạch lặp", "Gain with the follower"), (bf + 1) * RL / (ri + RS), "V/V"), so(("Điện trở ra nhìn vào cực phát", "Output resistance looking into the emitter"), (r + RS) / (bf + 1), "Ω")],
            "goi": [("Nhìn từ cực gốc, tải lớn lên β + 1 lần.", "Seen from the base, the load is β + 1 times larger."), ("Nhìn từ cực phát, r_π + R_S nhỏ đi β + 1 lần.", "Seen from the emitter, r_π + R_S is β + 1 times smaller.")],
            "giai": [(f"r_π = {g(r, 'Ω')}, R_i = r_π + {bf + 1}·{g(RL, 'Ω')} = {g(ri, 'Ω')}.",) * 2, (f"A_v = {bf + 1}·R_L/(R_i + R_S) = {g((bf + 1) * RL / (ri + RS))}. R_o = {g((r + RS) / (bf + 1), 'Ω')}.",) * 2]}


@bai("ib_vi_sai_bjt", "Cặp vi sai lưỡng cực lệch bao nhiêu thì cạn", "Steering a bipolar pair", VUA, "bjt_vi_sai", "bjt_vi_sai", I=[1e-4, 2e-4, 4e-4], RC=[2e3, 5e3], vd=[10, 20, 40, 60])
def _(I, RC, vd):
    t = math.tanh(vd / 2e3 / V_T)
    return {"de": (f"Cặp vi sai npn có I_TAIL = {g(I, 'A')}, R_C = {g(RC, 'Ω')}, đầu vào lệch V_id = {vd} mV. Coi β rất lớn, V_T = 25.85 mV, không có R_E.", f"An npn differential pair has I_TAIL = {g(I, 'A')}, R_C = {g(RC, 'Ω')} and input difference V_id = {vd} mV. Take β as very large, V_T = 25.85 mV and no R_E."),
            "hoi": [so("I_C1", I * (1 + t) / 2 * 1e6, "µA"), so(("Độ lớn của V_od", "Magnitude of V_od"), I * RC * t, "V"), so(("Độ lớn độ lợi quanh V_id = 0", "Gain magnitude around V_id = 0"), I * RC / 2 / V_T, "V/V")],
            "goi": [("I_C1/I_C2 = e^{V_id/V_T}, và I_C1 + I_C2 = I_TAIL.", "I_C1/I_C2 = e^{V_id/V_T}, and I_C1 + I_C2 = I_TAIL."), ("|V_od| = I_TAIL·R_C·tanh(V_id/2V_T).",) * 2],
            "giai": [(f"I_C1 = {g(I, 'A')}/(1 + e^{{−{g(vd / 1e3 / V_T)}}}) = {g(I * (1 + t) / 2, 'A')}.",) * 2, (f"|V_od| = {g(I * RC)}·{g(t)} = {g(I * RC * t, 'V')}. |A_dm| = {g(I * RC / 2 / V_T)}.",) * 2], "ts": {"I": I, "RC": RC, "vd": vd / 1e3, "RE": 1e-3, "bf": 500}}


@bai("ib_guong_bjt", "Sai số của gương dòng lưỡng cực", "Error of a bipolar mirror", VUA, "bjt_guong", "bjt_guong", I=[5e-5, 1e-4, 2e-4], n=[1, 2, 4], vo=[5, 10, 20], bf=[100, 200], va=[80, 130])
def _(I, n, vo, bf, va):
    r = (1 + (vo - 0.65) / va) / (1 + (1 + n) / bf)
    return {"de": (f"Gương dòng npn có I_IN = {g(I, 'A')}, Q2 lớn gấp {n} lần Q1, β = {bf}, V_A = {va} V, V_CE1 = 0.65 V, V_CE2 = {vo} V.", f"An npn mirror has I_IN = {g(I, 'A')}, Q2 is {n} times the size of Q1, β = {bf}, V_A = {va} V, V_CE1 = 0.65 V and V_CE2 = {vo} V."),
            "hoi": [so(("Số hạng sai số do β, (1 + n)/β", "β error term (1 + n)/β"), 100 * (1 + n) / bf, "%"), so(("Sai số do Early", "Early error"), 100 * (vo - 0.65) / va, "%"), so("I_OUT", n * I * r * 1e6, "µA", 0.01)],
            "goi": [("I_OUT = n·I_IN·(1 + (V_CE2 − V_CE1)/V_A)/(1 + (1 + n)/β).",) * 2],
            "giai": [(f"Do β: {1 + n}/{bf}. Do Early: {vo - 0.65:.2f}/{va}.", f"From β: {1 + n}/{bf}. From Early: {vo - 0.65:.2f}/{va}."), (f"I_OUT = {g(n * I, 'A')}·{1 + (vo - 0.65) / va:.4f}/{1 + (1 + n) / bf:.4f} = {g(n * I * r, 'A', 4)}.",) * 2], "ts": {"I": I, "n": n, "vo": vo, "bf": bf, "va": va}}


@bai("ib_widlar", "Chọn điện trở cho nguồn Widlar", "Size the Widlar resistor", KHO, "bjt_widlar", "bjt_widlar", Ii=[2e-4, 5e-4, 1e-3], Io=[5e-6, 1e-5, 2e-5])
def _(Ii, Io):
    dv = V_T * math.log(Ii / Io)
    return {"de": (f"Cần nguồn dòng I_OUT = {g(Io, 'A')} từ V_CC = 5 V với I_IN = {g(Ii, 'A')}. Lấy V_BE1 = 0.7 V, V_T = 25.85 mV, β rất lớn, hai transistor giống nhau.", f"A current source of I_OUT = {g(Io, 'A')} is needed from V_CC = 5 V with I_IN = {g(Ii, 'A')}. Take V_BE1 = 0.7 V, V_T = 25.85 mV, very large β and identical transistors."),
            "hoi": [so("R_1", 4.3 / Ii / 1e3, "kΩ"), so(("Điện áp trên R_2", "Voltage across R_2"), dv * 1e3, "mV"), so("R_2", dv / Io / 1e3, "kΩ"), so(("R_1 của gương thường cho cùng dòng ra (V_BE = 0.7 V)", "R_1 of a plain mirror for the same output (V_BE = 0.7 V)"), 4.3 / Io / 1e3, "kΩ")],
            "goi": [("R_1 = (V_CC − V_BE1)/I_IN.",) * 2, ("Điện áp trên R_2 là hiệu hai V_BE: V_T·ln(I_IN/I_OUT).", "The voltage across R_2 is the difference of the two V_BE: V_T·ln(I_IN/I_OUT).")],
            "giai": [(f"R_1 = 4.3/{g(Ii, 'A')} = {g(4.3 / Ii, 'Ω')}.",) * 2, (f"V_T·ln {g(Ii / Io)} = {g(dv, 'V')}. R_2 = {g(dv / Io, 'Ω')}.",) * 2, (f"Gương thường cần {g(4.3 / Io, 'Ω')}.", f"A plain mirror needs {g(4.3 / Io, 'Ω')}.")], "ts": {"R1": 4.3 / Ii, "R2": dv / Io}}


@bai("ib_day_keo", "Hiệu suất tầng ra lớp B", "Class-B efficiency", VUA, "bjt_day_keo", None, V=[10, 12, 15], RL=[8, 16, 50], x=[0.4, 0.6, 0.8])
def _(V, RL, x):
    v = round(V * x, 1)
    pl, ps = v * v / 2 / RL, 2 * V * v / math.pi / RL
    return {"de": (f"Tầng đẩy kéo lớp B dùng hai nguồn ±{V} V, tải {RL} Ω, sóng sin ra có biên độ đỉnh {v} V. Bỏ qua méo điểm không.", f"A class-B push–pull stage runs from ±{V} V into {RL} Ω with a sine output of {v} V peak. Ignore crossover distortion."),
            "hoi": [so(("Công suất trên tải", "Load power"), pl, "W"), so(("Công suất lấy từ hai nguồn", "Power from the supplies"), ps, "W"), so(("Hiệu suất", "Efficiency"), 100 * pl / ps, "%"), so(("Công suất nóng trên mỗi transistor", "Heat in each transistor"), (ps - pl) / 2, "W", 0.04)],
            "goi": [("P_L = V̂²/(2R_L), P_supply = 2V_CC·V̂/(πR_L).",) * 2, ("Phần chênh lệch chia đều cho hai transistor.", "The difference is shared equally by the two transistors.")],
            "giai": [(f"P_L = {v}²/{2 * RL} = {g(pl, 'W')}. P_supply = 2·{V}·{v}/(π·{RL}) = {g(ps, 'W')}.",) * 2, (f"η = {g(100 * pl / ps)} %. Mỗi transistor toả {g((ps - pl) / 2, 'W')}.", f"η = {g(100 * pl / ps)} %. Each transistor dissipates {g((ps - pl) / 2, 'W')}.")]}


# ==================== DAO ĐỘNG, PLL, TỤ CHUYỂN MẠCH ====================
@bai("ib_lech_mos", "Độ lệch chuẩn của điện áp lệch", "Standard deviation of the offset", KHO, "mos_lech", None, vov=[0.1, 0.2, 0.3, 0.4], sr=[0.5, 1, 2], sw=[1, 2, 3], sv=[1, 2, 3, 5])
def _(vov, sr, sw, sv):
    a = vov / 2 * math.hypot(sr, sw) * 10
    return {"de": (f"Cặp vi sai có V_GS − V_TH = {vov} V. Độ lệch chuẩn của ΔR_D/R_D là {sr} %, của Δ(W/L)/(W/L) là {sw} %, của ΔV_TH là {sv} mV. Ba sai số độc lập với nhau.", f"A differential pair has V_GS − V_TH = {vov} V. The standard deviations are {sr} % for ΔR_D/R_D, {sw} % for Δ(W/L)/(W/L) and {sv} mV for ΔV_TH. The three errors are independent."),
            "hoi": [so(("Phần do điện trở và W/L", "Part from resistors and W/L"), a, "mV"), so(("Độ lệch chuẩn của V_OS", "Standard deviation of V_OS"), math.hypot(a, sv), "mV")],
            "goi": [("Sai số độc lập thì cộng bình phương rồi lấy căn.", "Independent errors add as squares, then take the root."), ("Phần thứ nhất nhân với (V_GS − V_TH)/2.", "The first part is multiplied by (V_GS − V_TH)/2.")],
            "giai": [(f"{g(vov / 2)} V·√({sr}² + {sw}²) % = {g(a)} mV.",) * 2, (f"√({g(a)}² + {sv}²) = {g(math.hypot(a, sv))} mV.",) * 2]}


@bai("ib_vong", "Tần số của mạch dao động vòng", "Ring oscillator frequency", DE, "mos_vong", None, n=[3, 5, 7, 9], td=[10, 20, 25, 50], f2=[1, 2, 4])
def _(n, td, f2):
    f = 1e3 / (2 * n * td)
    return {"de": (f"Mạch dao động vòng có {n} cổng đảo, mỗi cổng trễ {td} ps.", f"A ring oscillator has {n} inverters with a delay of {td} ps each."),
            "hoi": [so(("Chu kỳ", "Period"), 2 * n * td, "ps"), so(("Tần số", "Frequency"), f, "GHz"), so((f"Trễ mỗi cổng để cùng số cổng chạy ở {f2} GHz", f"Delay per gate for the same ring to run at {f2} GHz"), 1e3 / (2 * n * f2), "ps")],
            "goi": [("Một sườn phải đi hai vòng mới đủ một chu kỳ.", "An edge must go round twice to make a full period.")],
            "giai": [(f"T = 2·{n}·{td} = {2 * n * td} ps, f = {g(f)} GHz.",) * 2, (f"T_D = 1/(2·{n}·{f2} GHz) = {g(1e3 / (2 * n * f2))} ps.",) * 2]}


@bai("ib_lc", "Điều kiện khởi động của mạch dao động LC", "LC oscillator start-up", VUA, "mos_lc", "mos_lc", L=[2e-9, 5e-9, 1e-8], C=[2e-13, 5e-13, 1e-12], Q=[5, 8, 12], I=[5e-4, 1e-3, 2e-3])
def _(L, C, Q, I):
    w = 1 / math.sqrt(L * C)
    Rp, gm = Q * w * L, math.sqrt(1e-2 * I)
    return {"de": (f"Mạch dao động LC bắt chéo có mỗi bên L = {g(L, 'H')}, C = {g(C, 'F')}, hệ số phẩm chất Q = {Q}. Hai transistor có μ_n·C_ox·W/L = 10 mA/V², chia nhau I_SS = {g(I, 'A')}.", f"A cross-coupled LC oscillator has L = {g(L, 'H')}, C = {g(C, 'F')} and Q = {Q} per side. The two transistors have μ_n·C_ox·W/L = 10 mA/V² and share I_SS = {g(I, 'A')}."),
            "hoi": [so("f_0", w / 2 / math.pi / 1e9, "GHz"), so("R_P", Rp, "Ω"), so("g_m·R_P", gm * Rp, "", 0.03), chon(("Mạch có tự dao động không?", "Does it start?"), int(gm * Rp >= 1), ("Không", "No"), ("Có", "Yes"))],
            "goi": [("f_0 = 1/(2π√(LC)), R_P = Q·ω_0·L.",) * 2, ("Lúc cân bằng mỗi transistor mang I_SS/2, nên g_m = √(μ_nC_ox(W/L)·I_SS).", "At balance each device carries I_SS/2, so g_m = √(μ_nC_ox(W/L)·I_SS).")],
            "giai": [(f"ω_0 = {w:.3g} rad/s, f_0 = {g(w / 2 / math.pi, 'Hz')}, R_P = {g(Rp, 'Ω')}.",) * 2, (f"g_m = {g(gm, 'S')}, g_m·R_P = {g(gm * Rp)}. Cần từ 1 trở lên.", f"g_m = {g(gm, 'S')}, g_m·R_P = {g(gm * Rp)}. It must be at least 1.")], "ts": {"L": L, "C": C, "RP": Rp, "I": I, "wl": 100}}


@bai("ib_pll", "Chọn điện trở cho vòng khoá pha", "Size the PLL loop resistor", KHO, "mos_pll", "mos_pll", Ip=[5e-5, 1e-4, 2e-4], Cp=[5e-11, 1e-10, 2e-10], Kv=[5e7, 1e8, 2e8], z=[0.7, 1])
def _(Ip, Cp, Kv, z):
    w = math.sqrt(Ip * Kv / Cp)
    R = 2 * z / (w * Cp)
    return {"de": (f"Vòng khoá pha bơm điện tích có I_P = {g(Ip, 'A')}, C_P = {g(Cp, 'F')}, K_VCO = 2π·{g(Kv, 'Hz')}/V. Cần hệ số tắt dần ζ = {z}.", f"A charge-pump PLL has I_P = {g(Ip, 'A')}, C_P = {g(Cp, 'F')} and K_VCO = 2π·{g(Kv, 'Hz')}/V. A damping factor ζ = {z} is wanted."),
            "hoi": [so(("Tần số tự nhiên ω_n", "Natural frequency ω_n"), w / 1e6, "Mrad/s"), so("R_P", R / 1e3, "kΩ"), so(("Điểm không 1/(R_P·C_P)", "Zero 1/(R_P·C_P)"), 1 / (R * Cp) / 1e6, "Mrad/s", 0.03)],
            "goi": [("ω_n = √(I_P·K_VCO/(2πC_P)). Thừa số 2π trong K_VCO triệt với mẫu.", "ω_n = √(I_P·K_VCO/(2πC_P)). The 2π in K_VCO cancels the one below."), ("ζ = R_P·C_P·ω_n/2.",) * 2],
            "giai": [(f"ω_n = {g(w / 1e6)} Mrad/s.",) * 2, (f"R_P = 2ζ/(ω_n·C_P) = {g(R, 'Ω')}. Điểm không bằng ω_n/(2ζ) = {g(w / 2 / z / 1e6)} Mrad/s.", f"R_P = 2ζ/(ω_n·C_P) = {g(R, 'Ω')}. The zero is at ω_n/(2ζ) = {g(w / 2 / z / 1e6)} Mrad/s.")], "ts": {"Ip": Ip, "Cp": Cp, "Kv": Kv, "Rp": R}}


@bai("ib_tu_ck", "Mạch tích phân tụ chuyển mạch", "Switched-capacitor integrator", VUA, "mos_tu_ck", "mos_tu_ck", C1=[0.5, 1, 2], C2=[5, 10, 20], f=[0.5, 1, 2], vi=[-0.5, 0.2, 0.4])
def _(C1, C2, f, vi):
    b = -vi * C1 / C2
    return {"de": (f"Mạch tích phân tụ chuyển mạch đảo có C_1 = {C1} pF, C_2 = {C2} pF, f_CK = {f} MHz, V_in = {vi} V không đổi, V_out ban đầu bằng 0.", f"An inverting switched-capacitor integrator has C_1 = {C1} pF, C_2 = {C2} pF, f_CK = {f} MHz, constant V_in = {vi} V and V_out initially 0."),
            "hoi": [so(("Điện trở tương đương", "Equivalent resistance"), 1 / (C1 * f), "MΩ"), so(("Thay đổi của V_out mỗi chu kỳ (có dấu)", "Change in V_out per cycle (with sign)"), b * 1e3, "mV"), so(("V_out sau 10 chu kỳ", "V_out after 10 cycles"), 10 * b, "V")],
            "goi": [("Mỗi chu kỳ chuyển điện tích C_1·V_in vào C_2.", "Each cycle moves a charge C_1·V_in into C_2.")],
            "giai": [(f"R_eq = 1/(C_1·f_CK) = {g(1 / (C1 * f))} MΩ.",) * 2, (f"ΔV_out = −V_in·C_1/C_2 = {g(b * 1e3)} mV. Sau 10 chu kỳ: {g(10 * b)} V.", f"ΔV_out = −V_in·C_1/C_2 = {g(b * 1e3)} mV. After 10 cycles: {g(10 * b)} V.")], "ts": {"C1": C1 * 1e-12, "C2": C2 * 1e-12, "f": f * 1e6, "vi": vi}}


# ==================== VERILOG VÀ KHỐI SỐ THÔNG DỤNG ====================
@bai("ib_vl_gan", "Từ Verilog ra biểu thức", "From Verilog to an expression", DE, "vl_gan", None, k=range(5))
def _(k):
    ma, f, e = [("F = (A & B) | (~A & C)", lambda a, b, c: a & b | (1 - a) & c, "AB + A′C"), ("F = A ? C : B", lambda a, b, c: c if a else b, "AC + A′B"), ("F = ~(A | B) | (B & C)", lambda a, b, c: (1 - (a | b)) | b & c, "A′B′ + BC"),
                ("F = (A ^ B) & C", lambda a, b, c: (a ^ b) & c, "AB′C + A′BC"), ("F = ~(A & B) & C", lambda a, b, c: (1 - (a & b)) & c, "A′C + B′C")][k]
    m = [x for x in range(8) if f(x >> 2, x >> 1 & 1, x & 1)]
    return {"de": (f"Cho câu lệnh: assign {ma};", f"Given the statement: assign {ma};"),
            "hoi": [ham(("Viết F bằng biểu thức Boole", "Write F as a Boolean expression"), m, bien="ABC"), so(("Số tổ hợp ABC làm F = 1", "Number of ABC combinations with F = 1"), len(m), "", 0.001)],
            "goi": [("& là AND, | là OR, ~ là NOT, ^ là XOR.", "& is AND, | is OR, ~ is NOT, ^ is XOR."), ("S ? X : Y bằng S·X + S′·Y.", "S ? X : Y equals S·X + S′·Y.")],
            "giai": [(f"F = {e}.",) * 2, (f"F = 1 ở các tổ hợp số {', '.join(map(str, m))}.", f"F = 1 for combinations {', '.join(map(str, m))}.")]}


@bai("ib_vl_chot", "Đoạn mã nào sinh ra chốt?", "Which code infers a latch?", DE, "vl_chot", None, k=range(4))
def _(k):
    ma, chot, vi, en = [("if (G) Q = D;", 1, "Khi G = 0 không có phép gán nào, Q phải nhớ.", "Nothing is assigned when G = 0, so Q must remember."),
                        ("Q = 0; if (G) Q = D;", 0, "Dòng đầu gán giá trị mặc định nên Q luôn được gán.", "The first line assigns a default, so Q is always assigned."),
                        ("case (S) 2'b00: Q = A; 2'b01: Q = B; endcase", 1, "Hai mã 10 và 11 không gán gì và không có default.", "Codes 10 and 11 assign nothing and there is no default."),
                        ("case (S) 2'b00: Q = A; 2'b01: Q = B; default: Q = 0; endcase", 0, "Dòng default lo mọi mã còn lại.", "The default line covers every other code.")][k]
    return {"de": (f"Trong khối always @* có đoạn: {ma}", f"An always @* block contains: {ma}"),
            "hoi": [chon(("Công cụ tổng hợp tạo ra", "The synthesiser builds"), chot, ("Mạch tổ hợp", "Combinational logic"), ("Một chốt", "A latch"))],
            "goi": [("Tìm trường hợp mà Q không được gán.", "Look for a case in which Q is not assigned.")], "giai": [(vi, en)]}


@bai("ib_vl_ff", "Dấu = và dấu <= sau một xung nhịp", "= and <= after a clock edge", VUA, "vl_ff", None, d=[0, 1], q=["00", "01", "10", "11"], kc=[0, 1])
def _(d, q, kc):
    sau = f"{d}{q[0]}" if kc else f"{d}{d}"
    op = "<=" if kc else "="
    return {"de": (f"Trong always @(posedge CK) có hai dòng theo thứ tự: Q1 {op} D; Q2 {op} Q1; Trước sườn lên D = {d}, Q1Q2 = {q}.", f"An always @(posedge CK) block has two lines in order: Q1 {op} D; Q2 {op} Q1; Before the edge D = {d} and Q1Q2 = {q}."),
            "hoi": [bit(("Q1Q2 sau sườn lên", "Q1Q2 after the edge"), sau), chon(("Mạch thu được", "The resulting circuit"), 1 - kc, ("Thanh ghi dịch hai tầng", "A two-stage shift register"), ("Hai flip-flop cùng nhận D", "Two flip-flops both fed by D"))],
            "goi": [("Dấu <= dùng giá trị cũ của Q1. Dấu = dùng giá trị vừa gán.", "<= uses the old Q1. = uses the value just assigned.")],
            "giai": [(f"Q1 = D = {d}. Q2 nhận {'giá trị cũ của Q1' if kc else 'giá trị mới của Q1'}: {sau[1]}.", f"Q1 = D = {d}. Q2 takes the {'old' if kc else 'new'} value of Q1: {sau[1]}.")]}


@bai("ib_vl_fsm", "Đầu ra của máy nhận hai số 1", "Output of a two-ones detector", VUA, "vl_fsm", None, x=[f"{v:06b}" for v in range(64) if "11" in f"{v:06b}"])
def _(x):
    z = "".join("1" if i and x[i - 1:i + 1] == "11" else "0" for i in range(6))
    tt = "A" + "".join("C" if z[i] == "1" else "B" if x[i] == "1" else "A" for i in range(6))
    return {"de": (f"Máy Moore có ba trạng thái A, B, C, bắt đầu ở A. Gặp X = 1 thì A → B, B → C, C → C; gặp X = 0 thì về A. Z = 1 chỉ ở C. Sáu xung nhịp lần lượt đọc X = {x}.", f"A Moore machine has states A, B, C and starts in A. With X = 1: A → B, B → C, C → C; with X = 0 it returns to A. Z = 1 only in C. Six clock edges read X = {x} in order."),
            "hoi": [bit(("Z sau mỗi xung (6 bit)", "Z after each edge (6 bits)"), z), so(("Số flip-flop ít nhất", "Fewest flip-flops"), 2, "", 0.001)],
            "goi": [("Ghi lại trạng thái sau từng xung.", "Write down the state after each edge.")],
            "giai": [(f"{' → '.join(tt)}. Z = {z}.",) * 2, ("Ba trạng thái cần 2 flip-flop vì 2¹ < 3 ≤ 2².", "Three states need 2 flip-flops because 2¹ < 3 ≤ 2².")]}


@bai("ib_vl_kiem", "Thời gian thử hết mọi tổ hợp", "Time for an exhaustive test", DE, "vl_kiem", None, n=[8, 12, 16, 20, 24], m=[32, 40], t=[1, 10, 100])
def _(n, m, t):
    s, nam = 2 ** n * t * 1e-9, 2 ** m * t * 1e-9 / 3600
    return {"de": (f"Mạch kiểm thử thử mọi tổ hợp đầu vào, mỗi tổ hợp mất {t} ns.", f"A test bench tries every input combination, taking {t} ns each."),
            "hoi": [so((f"Số tổ hợp khi có {n} đầu vào", f"Combinations for {n} inputs"), 2 ** n, "", 0.001), so(("Thời gian chạy", "Running time"), s * 1e6, "µs"), so((f"Thời gian khi có {m} đầu vào", f"Time for {m} inputs"), nam, "h")],
            "goi": [("Số tổ hợp là 2ⁿ. Mỗi đầu vào thêm vào nhân đôi thời gian.", "There are 2ⁿ combinations. Each extra input doubles the time.")],
            "giai": [(f"2^{{{n}}} = {2 ** n}, thời gian {g(s, 's')}.", f"2^{{{n}}} = {2 ** n}, time {g(s, 's')}."), (f"2^{{{m}}}·{t} ns = {g(nam)} giờ.", f"2^{{{m}}}·{t} ns = {g(nam)} hours.")]}


@bai("ib_so_sanh", "Đầu ra của mạch so sánh", "Comparator outputs", DE, "ic_so_sanh", None, a=range(16), b=range(16))
def _(a, b):
    def dau(x):
        return x - 16 if x > 7 else x
    khau = [("A < B",) * 2, ("A = B",) * 2, ("A > B",) * 2]
    i = next((i for i in (3, 2, 1, 0) if (a ^ b) >> i & 1), None)
    return {"de": (f"Hai số 4 bit A = {a:04b} và B = {b:04b}.", f"Two 4-bit numbers A = {a:04b} and B = {b:04b}."),
            "hoi": [chon(("Coi là số không dấu", "Read as unsigned numbers"), (a > b) - (a < b) + 1, *khau), chon(("Coi là số bù hai", "Read as two's complement"), (dau(a) > dau(b)) - (dau(a) < dau(b)) + 1, *khau), so(("Số bit giống nhau ở cùng vị trí", "Bit positions that agree"), 4 - (a ^ b).bit_count(), "", 0.001)],
            "goi": [("Không dấu: tìm bit cao nhất mà hai số khác nhau.", "Unsigned: find the highest bit where they differ."), ("Bù hai: bit dấu 1 nghĩa là số âm.", "Two's complement: sign bit 1 means negative.")],
            "giai": [((f"Bit cao nhất khác nhau là bit {i}." if i is not None else "Mọi bit bằng nhau.") + f" Không dấu: {a} và {b}. Bù hai: {dau(a)} và {dau(b)}.", (f"The highest differing bit is bit {i}." if i is not None else "All bits agree.") + f" Unsigned: {a} and {b}. Two's complement: {dau(a)} and {dau(b)}.")]}


@bai("ib_uu_tien", "Mã của yêu cầu cao nhất", "Code of the highest request", DE, "ic_uu_tien", None, v=range(1, 256))
def _(v):
    k = v.bit_length() - 1
    return {"de": (f"Bộ mã hoá ưu tiên 8 vào có I7…I0 = {v:08b}. I7 được ưu tiên cao nhất.", f"An 8-input priority encoder has I7…I0 = {v:08b}. I7 has the highest priority."),
            "hoi": [bit(("Mã ra A2A1A0", "Output code A2A1A0"), f"{k:03b}"), so(("Số yêu cầu bị bỏ qua lần này", "Requests ignored this time"), v.bit_count() - 1, "", 0.001)],
            "goi": [("Tìm số 1 nằm bên trái nhất.", "Find the leftmost 1.")],
            "giai": [(f"Số 1 bên trái nhất ở I{k}, mã {k:03b}. Còn {v.bit_count() - 1} yêu cầu phải chờ.", f"The leftmost 1 is at I{k}, code {k:03b}. {v.bit_count() - 1} request(s) must wait.")]}


@bai("ib_nhan", "Nhân nhị phân và cỡ mạch mảng", "Binary multiplication and array size", VUA, "ic_nhan", None, a=range(5, 16), b=range(5, 16), n=[8, 16, 32])
def _(a, b, n):
    hang = [f"{a << i:b}" for i in range(4) if b >> i & 1]
    return {"de": (f"Nhân A = {a:04b} với B = {b:04b} (không dấu).", f"Multiply A = {a:04b} by B = {b:04b} (unsigned)."),
            "hoi": [bit(("Tích, 8 bit", "Product, 8 bits"), f"{a * b:08b}"), so((f"Số cổng AND của mạch mảng {n} × {n}", f"AND gates in an {n} × {n} array"), n * n, "", 0.001), so((f"Số bit của tích {n} × {n}", f"Product bits for {n} × {n}"), 2 * n, "", 0.001)],
            "goi": [("Mỗi bit 1 của B cho một bản sao của A dịch trái. Cộng các bản sao.", "Each 1 in B gives a left-shifted copy of A. Add the copies.")],
            "giai": [(f"{' + '.join(hang)} = {a * b:08b} ({a}·{b} = {a * b}).",) * 2, (f"{n}·{n} = {n * n} cổng AND, tích có {2 * n} bit.", f"{n}·{n} = {n * n} AND gates; the product has {2 * n} bits.")]}


@bai("ib_dem_nt", "Tần số tối đa của bộ đếm nối tiếp", "Top speed of a ripple counter", DE, "ic_dem_nt", None, n=[3, 4, 8, 12], t=[5, 8, 10], d=[5, 10, 20])
def _(n, t, d):
    return {"de": (f"Bộ đếm nối tiếp {n} bit, mỗi flip-flop trễ {t} ns. Mạch sau cần thêm {d} ns để đọc số đếm trong mỗi chu kỳ.", f"An {n}-bit ripple counter has flip-flops with a {t} ns delay. The next circuit needs another {d} ns to read the count in every cycle."),
            "hoi": [so(("Trễ tệ nhất", "Worst delay"), n * t, "ns"), so(("Tần số xung nhịp lớn nhất", "Highest clock frequency"), 1e3 / (n * t + d), "MHz"), so(("Bộ đếm này chia tần số cho", "The last stage divides the clock by"), 2 ** n, "", 0.001)],
            "goi": [("Trễ cộng dồn qua mọi flip-flop.", "Delays add up through every flip-flop.")],
            "giai": [(f"{n}·{t} = {n * t} ns. f_max = 1/({n * t} + {d}) ns = {g(1e3 / (n * t + d))} MHz.",) * 2, (f"Tầng cuối đổi mức một chu kỳ sau 2^{{{n}}} = {2 ** n} xung.", f"The last stage completes one cycle every 2^{{{n}}} = {2 ** n} clocks.")]}


@bai("ib_lfsr", "Dãy của thanh ghi LFSR", "An LFSR sequence", VUA, "ic_lfsr", None, x=range(1, 16), n=[5, 6, 8, 10])
def _(x, n):
    day = [x]
    for _i in range(3):
        v = day[-1]
        day.append(v >> 1 | ((v >> 1 ^ v) & 1) << 3)
    return {"de": (f"LFSR 4 bit dịch phải, bit mới X3 = X1 ⊕ X0. Trạng thái đầu X3X2X1X0 = {x:04b}.", f"A 4-bit LFSR shifts right with new bit X3 = X1 ⊕ X0. It starts at X3X2X1X0 = {x:04b}."),
            "hoi": [bit(("Trạng thái sau 1 xung", "State after 1 clock"), f"{day[1]:04b}"), bit(("Trạng thái sau 3 xung", "State after 3 clocks"), f"{day[3]:04b}"), so((f"Chu kỳ dài nhất của LFSR {n} bit", f"Longest period of an {n}-bit LFSR"), 2 ** n - 1, "", 0.0005)],
            "goi": [("Tính X1 ⊕ X0 trước, rồi dịch phải một bit.", "Work out X1 ⊕ X0 first, then shift right by one.")],
            "giai": [(" → ".join(f"{v:04b}" for v in day) + ".",) * 2, (f"2^{{{n}}} − 1 = {2 ** n - 1}, vì trạng thái toàn 0 không nằm trong chu kỳ.", f"2^{{{n}}} − 1 = {2 ** n - 1}, because the all-zero state is not in the cycle.")]}


@bai("ib_doi", "Chọn tụ chống nảy phím", "Choose a debouncing capacitor", VUA, "ic_doi", "ic_doi", R=[1e4, 2.2e4, 4.7e4], t=[5, 10, 15, 20])
def _(R, t):
    C = t * 1e-3 / R / math.log(3)
    return {"de": (f"Tụ C mắc qua R = {g(R, 'Ω')} và xả từ 5 V xuống 0 khi nhấn phím. Mạch Schmitt lật ở 5/3 V. Cần đầu ra lật sau khi phím chạm ổn định {t} ms.", f"Capacitor C discharges from 5 V to 0 through R = {g(R, 'Ω')} when a key is pressed. The Schmitt trigger flips at 5/3 V. The output should flip {t} ms after the contact settles."),
            "hoi": [so(("Hằng số thời gian cần có", "Time constant needed"), t / math.log(3), "ms"), so("C", C * 1e6, "µF"), so(("Điện áp trên tụ sau một hằng số thời gian", "Capacitor voltage after one time constant"), 5 / math.e, "V")],
            "goi": [("V_C = 5·e^{−t/RC}. Giải cho V_C = 5/3.", "V_C = 5·e^{−t/RC}. Solve for V_C = 5/3.")],
            "giai": [(f"t = RC·ln 3 nên RC = {t}/1.0986 = {g(t / math.log(3))} ms, C = {g(C, 'F')}.", f"t = RC·ln 3, so RC = {t}/1.0986 = {g(t / math.log(3))} ms and C = {g(C, 'F')}."), ("5/e = 1.84 V.",) * 2], "ts": {"R": R, "C": C}}


@bai("ib_ho_mang", "Điện trở kéo lên nhỏ nhất", "Smallest pull-up resistor", VUA, "ic_ho_mang", "ic_ho_mang", I=[2, 4, 8], vol=[0.3, 0.4], C=[50, 100, 200, 400])
def _(I, vol, C):
    R = (5 - vol) / I * 1e3
    return {"de": (f"Đầu ra hở máng hút được tối đa {I} mA với V_OL = {vol} V, nguồn 5 V. Đường dây có tụ {C} pF.", f"An open-drain output sinks at most {I} mA at V_OL = {vol} V from a 5 V supply. The line capacitance is {C} pF."),
            "hoi": [so(("R kéo lên nhỏ nhất", "Smallest pull-up R"), R, "Ω"), so(("Hằng số thời gian lúc lên", "Rise time constant"), R * C * 1e-3, "ns"), so(("Thời gian lên từ 10 % tới 90 %", "10 % to 90 % rise time"), R * C * 1e-3 * math.log(9), "ns")],
            "goi": [("Khi đầu ra thấp, R chịu V_CC − V_OL.", "With the output low, R drops V_CC − V_OL."), ("Từ 10 % tới 90 % mất RC·ln 9 = 2.2·RC.", "10 % to 90 % takes RC·ln 9 = 2.2·RC.")],
            "giai": [(f"R = (5 − {vol})/{I} mA = {g(R, 'Ω')}.",) * 2, (f"RC = {g(R * C * 1e-3)} ns, 2.2·RC = {g(R * C * 1e-3 * math.log(9))} ns.",) * 2], "ts": {"R": R, "C": C * 1e-12}}


@bai("ib_ttl", "Dòng vào và fan-out của TTL", "TTL input current and fan-out", VUA, "ic_ttl", None, R=[2.8, 4, 8, 20], vin=[0.2, 0.4], iol=[8, 16, 20])
def _(R, vin, iol):
    i = (5 - 0.7 - vin) / R
    return {"de": (f"Đầu vào TTL có điện trở R_1 = {R} kΩ nối lên 5 V, V_BE = 0.7 V. Cổng trước giữ đầu vào ở {vin} V và hút được tối đa {iol} mA.", f"A TTL input has R_1 = {R} kΩ to 5 V and V_BE = 0.7 V. The driving gate holds the input at {vin} V and can sink at most {iol} mA."),
            "hoi": [so(("Dòng chảy ra khỏi một đầu vào", "Current out of one input"), i, "mA"), so(("Số đầu vào nhiều nhất kéo được", "Most inputs it can drive"), int(iol / i), "", 0.001)],
            "goi": [("R_1 chịu 5 − 0.7 − V_in.", "R_1 drops 5 − 0.7 − V_in."), ("Làm tròn xuống.", "Round down.")],
            "giai": [(f"I_IL = (5 − 0.7 − {vin})/{R} kΩ = {g(i)} mA.",) * 2, (f"{iol}/{g(i)} = {g(iol / i)}, lấy {int(iol / i)}.", f"{iol}/{g(i)} = {g(iol / i)}, so {int(iol / i)}.")]}


# ==================== ĐÁP ỨNG TẦN SỐ, HỒI TIẾP, NHIỄU ====================
@bai("ib_ft", "Tính fT của một NMOS", "fT of an NMOS device", VUA, "ts_ft", "ts_ft", L=[0.25, 0.35, 0.5, 1, 2], v=[0.2, 0.3, 0.4], W=[20, 50, 100])
def _(L, v, W):
    gm = 0.045 * 2.3e-3 * W / L * v
    cgs, cgd = 2 / 3 * W * L * 2.3e-15, 0.3e-15 * W
    return {"de": (f"NMOS có W = {W} µm, L = {L} µm, V_ov = {v} V, μ_n = 450 cm²/Vs, C_ox = 2.3 fF/µm², C_gd = 0.3 fF cho mỗi µm chiều rộng.", f"An NMOS has W = {W} µm, L = {L} µm, V_ov = {v} V, μ_n = 450 cm²/Vs, C_ox = 2.3 fF/µm² and C_gd = 0.3 fF per µm of width."),
            "hoi": [so("g_m", gm * 1e3, "mS"), so("C_gs", cgs * 1e15, "fF"), so("f_T", gm / 2 / math.pi / (cgs + cgd) / 1e9, "GHz", 0.03)],
            "goi": [("g_m = μ_n·C_ox·(W/L)·V_ov, với μ_n·C_ox = 103.5 µA/V².", "g_m = μ_n·C_ox·(W/L)·V_ov, with μ_n·C_ox = 103.5 µA/V²."), ("C_gs = (2/3)·W·L·C_ox.",) * 2],
            "giai": [(f"g_m = {g(gm, 'S')}, C_gs = {g(cgs, 'F')}, C_gd = {g(cgd, 'F')}.",) * 2, (f"f_T = g_m/[2π(C_gs + C_gd)] = {g(gm / 2 / math.pi / (cgs + cgd), 'Hz')}.",) * 2], "ts": {"L": L * 1e-6, "v": v, "W": W * 1e-6}}


@bai("ib_zvtc", "Ước lượng băng thông bằng tổng các τ", "Bandwidth from the sum of time constants", VUA, "ts_zvtc", "ts_zvtc", RS=[500, 1000, 5000], RL=[5e3, 1e4, 2e4], gm=[1e-3, 2e-3], cgd=[1e-14, 2e-14], cl=[1e-13, 5e-13])
def _(RS, RL, gm, cgd, cl):
    a, b, c = RS * 1e-13, (RS + RL + gm * RS * RL) * cgd, RL * cl
    return {"de": (f"Tầng nguồn chung có R_S = {g(RS, 'Ω')}, R_L = {g(RL, 'Ω')}, g_m = {g(gm, 'S')}, C_gs = 100 fF, C_gd = {g(cgd, 'F')}, C_L = {g(cl, 'F')}.", f"A common-source stage has R_S = {g(RS, 'Ω')}, R_L = {g(RL, 'Ω')}, g_m = {g(gm, 'S')}, C_gs = 100 fF, C_gd = {g(cgd, 'F')} and C_L = {g(cl, 'F')}."),
            "hoi": [so(("τ của C_gd", "τ of C_gd"), b * 1e12, "ps"), so(("Tổng các τ", "Sum of the τ values"), (a + b + c) * 1e12, "ps"), so(("f_{−3dB} ước lượng", "Estimated f_{−3dB}"), 1e-6 / (2 * math.pi * (a + b + c)), "MHz")],
            "goi": [("C_gd nhìn thấy R_S + R_L + g_m·R_S·R_L.", "C_gd sees R_S + R_L + g_m·R_S·R_L.")],
            "giai": [(f"τ_1 = {g(a, 's')}, τ_2 = {g(b, 's')}, τ_3 = {g(c, 's')}.",) * 2, (f"f = 1/(2π·{g(a + b + c, 's')}) = {g(1 / (2 * math.pi * (a + b + c)), 'Hz')}.",) * 2], "ts": {"RS": RS, "RL": RL, "gm": gm, "cgs": 1e-13, "cgd": cgd, "cl": cl}}


@bai("ib_cascode_ts", "Tụ vào có và không có cascode", "Input capacitance with and without a cascode", VUA, "ts_cascode", "ts_cascode", RS=[5e3, 1e4, 2e4], RL=[5e3, 1e4, 2e4], gm1=[1e-3, 2e-3, 4e-3], gm2=[1e-3, 2e-3], cgd=[1e-14, 2e-14])
def _(RS, RL, gm1, gm2, cgd):
    a, b = 1e-13 + cgd * (1 + gm1 * RL), 1e-13 + cgd * (1 + gm1 / gm2)
    return {"de": (f"g_m1 = {g(gm1, 'S')}, C_gs = 100 fF, C_gd = {g(cgd, 'F')}, R_L = {g(RL, 'Ω')}, R_S = {g(RS, 'Ω')}. Transistor cascode có g_m2 = {g(gm2, 'S')}.", f"g_m1 = {g(gm1, 'S')}, C_gs = 100 fF, C_gd = {g(cgd, 'F')}, R_L = {g(RL, 'Ω')}, R_S = {g(RS, 'Ω')}. The cascode device has g_m2 = {g(gm2, 'S')}."),
            "hoi": [so(("Tụ vào của tầng nguồn chung", "Input capacitance, common source"), a * 1e15, "fF"), so(("Tụ vào khi có cascode", "Input capacitance with the cascode"), b * 1e15, "fF"), so(("Cực đầu vào khi có cascode", "Input pole with the cascode"), 1e-6 / (2 * math.pi * RS * b), "MHz")],
            "goi": [("Tụ Miller là C_gd·(1 + |A|), A là độ lợi từ cổng tới cực máng của M1.", "The Miller capacitance is C_gd·(1 + |A|), with A the gain from gate to drain of M1."), ("Với cascode, |A| ≈ g_m1/g_m2.", "With the cascode, |A| ≈ g_m1/g_m2.")],
            "giai": [(f"100 fF + {g(cgd, 'F')}·(1 + {g(gm1 * RL)}) = {g(a, 'F')}. 100 fF + {g(cgd, 'F')}·(1 + {g(gm1 / gm2)}) = {g(b, 'F')}.",) * 2, (f"f = 1/(2π·R_S·C) = {g(1 / (2 * math.pi * RS * b), 'Hz')}.",) * 2], "ts": {"l": 1, "RS": RS, "RL": RL, "gm1": gm1, "gm2": gm2, "cgd": cgd}}


@bai("ib_lap_q", "Mạch lặp nguồn có rung không?", "Does this source follower ring?", KHO, "ts_lap", "ts_lap", RS=[500, 2e3, 1e4, 5e4], gm=[1e-3, 2e-3, 5e-3], cl=[5e-13, 1e-12, 2e-12])
def _(RS, gm, cl):
    a, b = RS * (2e-13 * cl + 2e-13 * 2e-14 + 2e-14 * cl), gm * RS * 2e-14 + cl + 2e-13
    w, q = math.sqrt(gm / a), math.sqrt(gm * a) / b
    return {"de": (f"Mạch lặp nguồn có R_S = {g(RS, 'Ω')}, g_m = {g(gm, 'S')}, C_L = {g(cl, 'F')}, C_gs = 0.2 pF, C_gd = 20 fF.", f"A source follower has R_S = {g(RS, 'Ω')}, g_m = {g(gm, 'S')}, C_L = {g(cl, 'F')}, C_gs = 0.2 pF and C_gd = 20 fF."),
            "hoi": [so("f_0", w / 2 / math.pi / 1e6, "MHz", 0.03), so("Q", q, "", 0.03), chon(("Đáp ứng bước có vọt lố rõ (Q > 0.707)?", "Does the step clearly overshoot (Q > 0.707)?"), int(q > 0.707), ("Không", "No"), ("Có", "Yes"))],
            "goi": [("a = R_S·(C_gs·C_L + C_gs·C_gd + C_gd·C_L), ω_0 = √(g_m/a).",) * 2, ("Q = √(g_m·a)/(g_m·R_S·C_gd + C_L + C_gs).",) * 2],
            "giai": [(f"a = {a:.3g} F²·Ω, f_0 = {g(w / 2 / math.pi, 'Hz')}.",) * 2, (f"Q = {math.sqrt(gm * a):.3g}/{b:.3g} = {g(q)}.",) * 2], "ts": {"RS": RS, "gm": gm, "cl": cl, "cgs": 2e-13, "cgd": 2e-14}}


@bai("ib_guong_ts", "Pha bị mất vì cực gương", "Phase lost to the mirror pole", KHO, "ts_doi", "ts_doi", gmP=[2e-4, 5e-4, 1e-3], ce=[1e-13, 2e-13, 5e-13], x=[0.1, 0.2, 0.5, 1])
def _(gmP, ce, x):
    f = gmP / ce / 2 / math.pi
    mat = math.degrees(math.atan(x) - math.atan(x / 2))
    return {"de": (f"Nút gương của cặp vi sai có g_mP = {g(gmP, 'S')} và C_E = {g(ce, 'F')}. Mạch dùng ở tần số bằng {x} lần cực gương.", f"The mirror node of a differential pair has g_mP = {g(gmP, 'S')} and C_E = {g(ce, 'F')}. The circuit is used at {x} times the mirror pole."),
            "hoi": [so(("Cực gương", "Mirror pole"), f / 1e6, "MHz"), so(("Điểm không", "Zero"), f / 5e5, "MHz"), so(("Pha mất thêm vì cặp cực và điểm không", "Extra phase lost to the pole–zero pair"), mat, "°", 0.03)],
            "goi": [("f_E = g_mP/(2πC_E), điểm không ở 2f_E.", "f_E = g_mP/(2πC_E) and the zero is at 2f_E."), ("Pha mất = arctan(f/f_E) − arctan(f/2f_E).", "Phase lost = arctan(f/f_E) − arctan(f/2f_E).")],
            "giai": [(f"f_E = {g(f, 'Hz')}, f_z = {g(2 * f, 'Hz')}.",) * 2, (f"arctan({x}) − arctan({x / 2}) = {mat:.2f}°.",) * 2], "ts": {"gmP": gmP, "ce": ce}}


@bai("ib_hoi_tiep", "Hồi tiếp đổi các thông số", "What feedback changes", DE, "ht_kieu", "ht_kieu", A=[500, 1000, 5000], b=[0.02, 0.05, 0.1, 0.2], Ri=[1e4, 2e4], Ro=[500, 1000], f0=[5e3, 1e4])
def _(A, b, Ri, Ro, f0):
    k = 1 + A * b
    return {"de": (f"Mạch khuếch đại có A_0 = {A}, R_i = {g(Ri, 'Ω')}, R_o = {g(Ro, 'Ω')}, một cực ở {g(f0, 'Hz')}. Hồi tiếp lấy mẫu điện áp, trộn nối tiếp, β = {b}.", f"An amplifier has A_0 = {A}, R_i = {g(Ri, 'Ω')}, R_o = {g(Ro, 'Ω')} and one pole at {g(f0, 'Hz')}. Feedback senses voltage, mixes in series, β = {b}."),
            "hoi": [so(("Độ lợi vòng kín", "Closed-loop gain"), A / k, "V/V", 0.01), so(("Điện trở vào", "Input resistance"), Ri * k / 1e6, "MΩ"), so(("Điện trở ra", "Output resistance"), Ro / k, "Ω"), so(("Băng thông", "Bandwidth"), f0 * k / 1e6, "MHz")],
            "goi": [("Tính 1 + β·A_0 trước. Mọi đại lượng chỉ nhân hoặc chia cho nó.", "Find 1 + β·A_0 first. Everything is multiplied or divided by it.")],
            "giai": [(f"1 + βA_0 = {g(k)}. A = {A}/{g(k)} = {g(A / k)}.",) * 2, (f"R_i: {g(Ri * k, 'Ω')}. R_o: {g(Ro / k, 'Ω')}. f: {g(f0 * k, 'Hz')}.",) * 2], "ts": {"A": A, "b": b, "Ri": Ri, "Ro": Ro, "f0": f0}}


@bai("ib_nyquist", "Điểm cắt trục thực và ổn định", "Real-axis crossing and stability", VUA, "ht_nyquist", "ht_nyquist", K=[2, 3, 4, 5, 6, 10, 12, 16], R=[500, 1e3, 2e3, 5e3])
def _(K, R):
    f = math.sqrt(3) / (2 * math.pi * R * 1e-10)
    return {"de": (f"Độ lợi vòng T(s) = {K}/(1 + sRC)³ với R = {g(R, 'Ω')}, C = 100 pF.", f"The loop gain is T(s) = {K}/(1 + sRC)³ with R = {g(R, 'Ω')} and C = 100 pF."),
            "hoi": [so(("Tần số có pha −180°", "Frequency with −180° phase"), f / 1e6, "MHz"), so(("Giá trị của T tại đó (có dấu)", "Value of T there (with sign)"), -K / 8, ""), chon(("Vòng kín", "The closed loop is"), int(K < 8), ("Mất ổn định", "Unstable"), ("Ổn định", "Stable"))],
            "goi": [("Mỗi cực góp 60° nên ωRC = tan 60° = √3.", "Each pole gives 60°, so ωRC = tan 60° = √3."), ("|1 + j√3|³ = 8.",) * 2],
            "giai": [(f"f = √3/(2πRC) = {g(f, 'Hz')}.",) * 2, (f"T = −{K}/8 = {g(-K / 8)}. Biên độ {'nhỏ' if K < 8 else 'lớn'} hơn 1 nên vòng {'ổn định' if K < 8 else 'mất ổn định'}.", f"T = −{K}/8 = {g(-K / 8)}. The magnitude is {'below' if K < 8 else 'above'} 1, so the loop is {'stable' if K < 8 else 'unstable'}.")], "ts": {"n": 3, "K": K, "R": R}}


@bai("ib_1f", "Tần số góc của nhiễu 1/f", "The 1/f noise corner", KHO, "nh_1f", "nh_1f", W=[1e-5, 2e-5, 5e-5], L=[5e-7, 1e-6], I=[5e-5, 1e-4, 2e-4], K=[5e-26, 1e-25])
def _(W, L, I, K):
    s, gm, kt = 3.84e-3 * W * L, math.sqrt(1e-4 * W / L * I), 4 * K_B * 300 * 2 / 3
    return {"de": (f"NMOS có W/L = {g(W * 1e6)}/{g(L * 1e6)} µm, C_ox = 3.84 fF/µm², k′ = 50 µA/V², I_D = {g(I, 'A')}, K = {K * 1e25:g}·10⁻²⁵ V²F, γ = 2/3, T = 300 K.", f"An NMOS has W/L = {g(W * 1e6)}/{g(L * 1e6)} µm, C_ox = 3.84 fF/µm², k′ = 50 µA/V², I_D = {g(I, 'A')}, K = {K * 1e25:g}·10⁻²⁵ V²F, γ = 2/3, T = 300 K."),
            "hoi": [so(("Nhiễu 1/f quy về cổng ở 1 kHz", "Gate-referred 1/f noise at 1 kHz"), math.sqrt(K / s / 1e3) * 1e9, "nV/√Hz", 0.03), so(("Nhiễu nhiệt quy về cổng", "Gate-referred thermal noise"), math.sqrt(kt / gm) * 1e9, "nV/√Hz", 0.03), so("f_C", K * gm / kt / s / 1e3, "kHz", 0.04)],
            "goi": [("Phần 1/f: √(K/(C_ox·W·L·f)). Phần nhiệt: √(4kTγ/g_m).", "1/f part: √(K/(C_ox·W·L·f)). Thermal part: √(4kTγ/g_m)."), ("g_m = √(2k′(W/L)I_D). f_C là chỗ hai phần bằng nhau.", "g_m = √(2k′(W/L)I_D). f_C is where the two parts are equal.")],
            "giai": [(f"g_m = {g(gm, 'S')}. Phần 1/f {g(math.sqrt(K / s / 1e3), 'V/√Hz')}, phần nhiệt {g(math.sqrt(kt / gm), 'V/√Hz')}.", f"g_m = {g(gm, 'S')}. 1/f part {g(math.sqrt(K / s / 1e3), 'V/√Hz')}, thermal part {g(math.sqrt(kt / gm), 'V/√Hz')}."), (f"f_C = {g(K * gm / kt / s, 'Hz')}.",) * 2], "ts": {"W": W, "L": L, "I": I, "K": K}}


@bai("ib_nh_vao", "Nhiễu quy về đầu vào của tầng nguồn chung", "Input-referred noise of a common-source stage", KHO, "nh_vao", "nh_vao", I=[5e-5, 1e-4], wl=[50, 100, 200], RD=[4e3, 6e3, 8e3])
def _(I, wl, RD):
    gm, kt = math.sqrt(1e-4 * wl * I), 4 * K_B * 300
    a, b = 2 / 3 / gm, 1 / (gm * gm * RD)
    return {"de": (f"Tầng nguồn chung có I_D = {g(I, 'A')}, W/L = {wl}, k′ = 50 µA/V², R_D = {g(RD, 'Ω')}, γ = 2/3, T = 300 K.", f"A common-source stage has I_D = {g(I, 'A')}, W/L = {wl}, k′ = 50 µA/V², R_D = {g(RD, 'Ω')}, γ = 2/3 and T = 300 K."),
            "hoi": [so(("Độ lợi g_m·R_D", "Gain g_m·R_D"), gm * RD, "V/V"), so(("Nhiễu quy về đầu vào", "Input-referred noise"), math.sqrt(kt * (a + b)) * 1e9, "nV/√Hz", 0.03), so(("Phần nhiễu do transistor", "Share due to the transistor"), 100 * a / (a + b), "%")],
            "goi": [("V_n² = 4kT·[γ/g_m + 1/(g_m²·R_D)].",) * 2, ("4kT = 1.656·10⁻²⁰ V²/(Ω·Hz) ở 300 K.", "4kT = 1.656·10⁻²⁰ V²/(Ω·Hz) at 300 K.")],
            "giai": [(f"g_m = {g(gm, 'S')}. γ/g_m = {g(a)} Ω, 1/(g_m²R_D) = {g(b)} Ω.",) * 2, (f"√(4kT·{g(a + b)}) = {g(math.sqrt(kt * (a + b)), 'V/√Hz')}.",) * 2], "ts": {"I": I, "wl": wl, "RD": RD}}


@bai("ib_nf", "Hệ số nhiễu của tầng phát chung", "Noise figure of a common-emitter stage", KHO, "nh_ban", "nh_ban", RS=[200, 500, 1000, 2000], ic=[2e-4, 5e-4, 1e-3], bf=[100, 200], rb=[50, 100], snr=[40, 50, 60])
def _(RS, ic, bf, rb, snr):
    gm = ic / V_T
    F = 1 + rb / RS + 1 / (2 * gm * RS) + gm * (RS + rb) ** 2 / (2 * bf * RS)
    nf = 10 * math.log10(F)
    return {"de": (f"Tầng phát chung có I_C = {g(ic, 'A')}, β = {bf}, r_b = {rb} Ω, nguồn tín hiệu R_S = {RS} Ω, tỉ số tín hiệu trên nhiễu ở đầu vào {snr} dB, V_T = 25.85 mV.", f"A common-emitter stage has I_C = {g(ic, 'A')}, β = {bf}, r_b = {rb} Ω, source resistance R_S = {RS} Ω, input signal-to-noise ratio {snr} dB and V_T = 25.85 mV."),
            "hoi": [so("F", F, "", 0.03), so("NF", nf, "dB", 0.05), so(("Tỉ số tín hiệu trên nhiễu ở đầu ra", "Output signal-to-noise ratio"), snr - nf, "dB", 0.01)],
            "goi": [("F ≈ 1 + r_b/R_S + 1/(2g_mR_S) + g_m(R_S + r_b)²/(2βR_S).",) * 2, ("NF = 10·log₁₀F là số dB bị mất.", "NF = 10·log₁₀F is the number of dB lost.")],
            "giai": [(f"g_m = {g(gm, 'S')}. F = 1 + {g(rb / RS)} + {g(1 / (2 * gm * RS))} + {g(gm * (RS + rb) ** 2 / (2 * bf * RS))} = {g(F)}.",) * 2, (f"NF = {nf:.2f} dB, đầu ra còn {snr - nf:.1f} dB.", f"NF = {nf:.2f} dB, leaving {snr - nf:.1f} dB at the output.")], "ts": {"RS": RS, "ic": ic, "bf": bf, "rb": rb}}


@bai("ib_bang_nhieu", "Nhiễu tổng qua bộ lọc RC", "Total noise through an RC filter", VUA, "nh_bang", "nh_bang", R=[1e4, 2e4, 5e4], C=[1e-10, 1e-9, 1e-8], e=[5, 10, 20])
def _(R, C, e):
    f = 1 / (2 * math.pi * R * C)
    B = math.pi / 2 * f
    return {"de": (f"Nhiễu trắng {e} nV/√Hz đi qua bộ lọc thông thấp một cực R = {g(R, 'Ω')}, C = {g(C, 'F')} (bỏ qua nhiễu của R).", f"White noise of {e} nV/√Hz passes a one-pole low-pass filter with R = {g(R, 'Ω')} and C = {g(C, 'F')} (ignore the noise of R)."),
            "hoi": [so("f_{−3dB}", f / 1e3, "kHz"), so(("Băng thông nhiễu", "Noise bandwidth"), B / 1e3, "kHz"), so(("Nhiễu tổng hiệu dụng", "Total rms noise"), e * 1e-3 * math.sqrt(B), "µV")],
            "goi": [("B = (π/2)·f_{−3dB}, rồi nhân mật độ nhiễu với √B.", "B = (π/2)·f_{−3dB}, then multiply the noise density by √B.")],
            "giai": [(f"f = {g(f, 'Hz')}, B = 1.57·f = {g(B, 'Hz')}.",) * 2, (f"{e} nV·√{g(B)} = {g(e * 1e-9 * math.sqrt(B), 'V')}.",) * 2], "ts": {"n": 1, "R": R, "C": C}}


@bai("ib_nh_vs", "Cặp vào và tải: ai ồn hơn?", "Input pair or load: which is noisier?", VUA, "nh_vs", None, a=[1, 2, 4], b=[0.2, 0.4, 0.5, 0.8])
def _(a, b):
    v = math.sqrt(8 * K_B * 300 * 2 / 3 * (1 / a + b / a / a) * 1e3)
    return {"de": (f"Op-amp một tầng có g_mN = {a} mS ở cặp vào và g_mP = {b} mS ở tải, γ = 2/3, T = 300 K.", f"A one-stage op amp has g_mN = {a} mS in the input pair and g_mP = {b} mS in the loads, γ = 2/3 and T = 300 K."),
            "hoi": [so(("Nhiễu nhiệt quy về đầu vào", "Input-referred thermal noise"), v * 1e9, "nV/√Hz", 0.03), so(("Phần do cặp vào", "Share of the input pair"), 100 * a / (a + b), "%")],
            "goi": [("V_n² = 8kTγ·(1/g_mN + g_mP/g_mN²).",) * 2],
            "giai": [(f"1/g_mN + g_mP/g_mN² = {g(1e3 * (1 / a + b / a / a))} Ω, nhiễu = {g(v, 'V/√Hz')}.", f"1/g_mN + g_mP/g_mN² = {g(1e3 * (1 / a + b / a / a))} Ω, noise = {g(v, 'V/√Hz')}."), (f"g_mN/(g_mN + g_mP) = {g(100 * a / (a + b))} %.",) * 2]}


# ==================== OP-AMP NHIỀU TẦNG ====================
@bai("ib_ong", "Độ lợi của op-amp ống lồng", "Gain of a telescopic op amp", VUA, "op_ong", "op_ong", vov=[0.15, 0.2, 0.25], I=[5e-5, 1e-4, 2e-4], la=[0.1, 0.15, 0.2])
def _(vov, I, la):
    gm, ro = 2 * I / vov, 1 / (la * I)
    R = gm * ro * ro / 2
    return {"de": (f"Op-amp ống lồng, mỗi nhánh mang {g(I, 'A')}, mọi transistor có V_ov = {vov} V, λ = {la} V⁻¹, V_DD = 1.8 V, nguồn dòng đuôi coi như lý tưởng.", f"In a telescopic op amp each branch carries {g(I, 'A')}, every device has V_ov = {vov} V and λ = {la} V⁻¹, V_DD = 1.8 V and the tail source is ideal."),
            "hoi": [so("g_m", gm * 1e3, "mS"), so("r_o", ro / 1e3, "kΩ"), so(("Độ lợi ≈ (g_m·r_o)²/2", "Gain ≈ (g_m·r_o)²/2"), 20 * math.log10(gm * R), "dB", 0.01), so(("Bề rộng khoảng ra một nhánh", "Width of the single-ended output range"), 1.8 - 4 * vov, "V")],
            "goi": [("g_m = 2I/V_ov, r_o = 1/(λI).",) * 2, ("Hai cascode giống nhau mắc song song: R = g_m·r_o²/2.", "Two equal cascodes in parallel: R = g_m·r_o²/2.")],
            "giai": [(f"g_m = {g(gm, 'S')}, r_o = {g(ro, 'Ω')}, R = {g(R, 'Ω')}, A = {g(gm * R)} = {20 * math.log10(gm * R):.1f} dB.",) * 2, (f"1.8 − 4·{vov} = {g(1.8 - 4 * vov)} V. Mô phỏng cho độ lợi cao hơn một chút vì r_o tăng theo V_DS.", f"1.8 − 4·{vov} = {g(1.8 - 4 * vov)} V. The simulated gain is slightly higher because r_o grows with V_DS.")], "ts": {"vov": vov, "I": I, "la": la}}


@bai("ib_gap", "Ống lồng hay cascode gập?", "Telescopic or folded?", VUA, "op_gap", "op_gap", vov=[0.15, 0.2, 0.25], I=[5e-5, 1e-4, 2e-4], vdd=[1.8, 2.5])
def _(vov, I, vdd):
    gm, ro = 2 * I / vov, 10 / I
    a, b = gm * ro * ro / 3, gm * ro * ro
    R = a * b / (a + b)
    return {"de": (f"Op-amp cascode gập, mỗi nhánh mang {g(I, 'A')}, V_ov = {vov} V, λ = 0.1 V⁻¹, V_DD = {vdd} V. Nguồn dòng M5 mang dòng của hai nhánh.", f"A folded-cascode op amp has {g(I, 'A')} per branch, V_ov = {vov} V, λ = 0.1 V⁻¹ and V_DD = {vdd} V. Current source M5 carries both branches."),
            "hoi": [so(("r_o1 ∥ r_o5", "r_o1 ∥ r_o5"), ro / 3e3, "kΩ"), so(("Điện trở ra", "Output resistance"), R / 1e6, "MΩ", 0.03), so(("Độ lợi", "Gain"), 20 * math.log10(gm * R), "dB", 0.01), so(("Công suất của op-amp vi sai (hai nửa)", "Power of the differential op amp (both halves)"), vdd * 4 * I * 1e3, "mW")],
            "goi": [("M5 mang 2I nên r_o5 = r_o1/2.", "M5 carries 2I, so r_o5 = r_o1/2."), ("Lấy (g_m·r_o)·(r_o1 ∥ r_o5) song song với g_m·r_o².", "Take (g_m·r_o)·(r_o1 ∥ r_o5) in parallel with g_m·r_o².")],
            "giai": [(f"r_o = {g(ro, 'Ω')}, r_o1 ∥ r_o5 = r_o/3. R = {g(a, 'Ω')} ∥ {g(b, 'Ω')} = {g(R, 'Ω')}.",) * 2, (f"A = g_m·R = {20 * math.log10(gm * R):.1f} dB. P = {vdd}·4·{g(I, 'A')} = {g(vdd * 4 * I, 'W')}, gấp đôi ống lồng cùng dòng.", f"A = g_m·R = {20 * math.log10(gm * R):.1f} dB. P = {vdd}·4·{g(I, 'A')} = {g(vdd * 4 * I, 'W')}, twice a telescopic amplifier at the same branch current.")], "ts": {"vov": vov, "I": I, "la": 0.1}}


@bai("ib_tang", "Khuếch đại phụ cần độ lợi bao nhiêu?", "How much boosting is needed?", VUA, "op_tang", "op_tang", vov=[0.15, 0.2, 0.25], la=[0.1, 0.15, 0.2], dich=[100, 110, 120])
def _(vov, la, dich):
    a = 2 / (vov * la)
    A1 = 10 ** (dich / 20) / a ** 2 - 1
    return {"de": (f"Tầng cascode có V_ov = {vov} V, λ = {la} V⁻¹, tải là nguồn dòng lý tưởng. Cần độ lợi {dich} dB.", f"A cascode stage has V_ov = {vov} V, λ = {la} V⁻¹ and an ideal current-source load. A gain of {dich} dB is wanted."),
            "hoi": [so(("Độ lợi riêng g_m·r_o của mỗi transistor", "Intrinsic gain g_m·r_o of each device"), a, "V/V"), so(("Độ lợi cascode thường", "Plain cascode gain"), 40 * math.log10(a), "dB", 0.01), so(("Độ lợi A_1 cần có", "Required A_1"), A1, "V/V", 0.04)],
            "goi": [("g_m·r_o = 2/(λ·V_ov), không phụ thuộc dòng.", "g_m·r_o = 2/(λ·V_ov), independent of current."), ("Độ lợi có khuếch đại phụ ≈ (A_1 + 1)·(g_m·r_o)².", "Boosted gain ≈ (A_1 + 1)·(g_m·r_o)².")],
            "giai": [(f"g_m·r_o = {g(a)}, bình phương là {g(a * a)} = {40 * math.log10(a):.1f} dB.", f"g_m·r_o = {g(a)}, squared {g(a * a)} = {40 * math.log10(a):.1f} dB."), (f"A_1 = 10^{{{dich}/20}}/{g(a * a)} − 1 = {g(A1)}.",) * 2], "ts": {"vov": vov, "la": la, "I": 1e-4, "A1": A1}}


@bai("ib_hai_tang", "Độ lợi của op-amp hai tầng", "Gain of a two-stage op amp", VUA, "op_hai", None, v1=[0.1, 0.15, 0.2], v6=[0.2, 0.25, 0.3], la=[0.1, 0.15, 0.2], I=[50, 100, 200])
def _(v1, v6, la, I):
    a, b = 1 / (la * v1), 1 / (la * v6)
    return {"de": (f"Op-amp hai tầng: cặp vào có V_ov = {v1} V, M6 có V_ov = {v6} V, mọi λ = {la} V⁻¹. I_SS = {I} µA, tầng hai chạy {4 * I} µA, V_DD = 1.8 V.", f"A two-stage op amp has V_ov = {v1} V in the input pair, {v6} V in M6 and λ = {la} V⁻¹ everywhere. I_SS = {I} µA, the second stage runs at {4 * I} µA and V_DD = 1.8 V."),
            "hoi": [so("A_v1", a, "V/V"), so("A_v2", b, "V/V"), so(("Độ lợi tổng", "Total gain"), 20 * math.log10(a * b), "dB", 0.01), so(("Công suất", "Power"), 1.8 * 5 * I * 1e-3, "mW")],
            "goi": [("Mỗi tầng: g_m = 2I_D/V_ov và r_o ∥ r_o = 1/(2λI_D).", "In each stage g_m = 2I_D/V_ov and r_o ∥ r_o = 1/(2λI_D)."), ("Tích của chúng là 1/(λ·V_ov): dòng tự triệt.", "Their product is 1/(λ·V_ov): the current cancels.")],
            "giai": [(f"A_v1 = 1/({la}·{v1}) = {g(a)}, A_v2 = 1/({la}·{v6}) = {g(b)}.",) * 2, (f"{g(a)}·{g(b)} = {g(a * b)} = {20 * math.log10(a * b):.1f} dB. P = 1.8·{5 * I} µA = {g(9e-6 * I, 'W')}.",) * 2]}


@bai("ib_bu", "Bù tần số và điện trở Rz", "Compensation and the resistor Rz", KHO, "op_bu", "op_bu", cc=[5e-13, 1e-12, 2e-12], cl=[1e-12, 2e-12, 4e-12])
def _(cc, cl):
    g1, g6 = 0.67e-3, 3.2e-3
    return {"de": (f"Op-amp hai tầng có g_m1 = 0.67 mS, g_m6 = 3.2 mS, I_SS = 100 µA, C_C = {g(cc, 'F')}, C_L = {g(cl, 'F')}.", f"A two-stage op amp has g_m1 = 0.67 mS, g_m6 = 3.2 mS, I_SS = 100 µA, C_C = {g(cc, 'F')} and C_L = {g(cl, 'F')}."),
            "hoi": [so("GBW", g1 / 2 / math.pi / cc / 1e6, "MHz"), so(("Cực thứ hai", "Second pole"), g6 / 2 / math.pi / cl / 1e6, "MHz"), so(("R_z đẩy điểm không ra vô cực", "R_z that moves the zero to infinity"), 1 / g6, "Ω"), so(("R_z để điểm không triệt cực thứ hai", "R_z whose zero cancels the second pole"), (cl + cc) / (g6 * cc), "Ω"), so(("Tốc độ trượt", "Slew rate"), 1e-4 / cc / 1e6, "V/µs")],
            "goi": [("GBW = g_m1/(2πC_C), f_p2 = g_m6/(2πC_L).",) * 2, ("Triệt cực: R_z = (C_L + C_C)/(g_m6·C_C).", "To cancel the pole: R_z = (C_L + C_C)/(g_m6·C_C).")],
            "giai": [(f"GBW = {g(g1 / 2 / math.pi / cc, 'Hz')}, f_p2 = {g(g6 / 2 / math.pi / cl, 'Hz')}, SR = {g(1e-4 / cc / 1e6)} V/µs.",) * 2, (f"1/g_m6 = {g(1 / g6, 'Ω')}. Triệt cực: {g((cl + cc) / (g6 * cc), 'Ω')}.", f"1/g_m6 = {g(1 / g6, 'Ω')}. Pole cancelling: {g((cl + cc) / (g6 * cc), 'Ω')}.")], "ts": {"cc": cc, "cl": cl, "rz": round(1 / g6)}}


@bai("ib_psrr", "Gợn nguồn lọt vào tín hiệu", "Supply ripple reaching the signal", DE, "op_psrr", None, A=[60, 70, 80], d=[0.25, 0.5, 1], r=[10, 50, 100], G=[2, 10, 20])
def _(A, d, r, G):
    ps = A - 20 * math.log10(d)
    v = r * 1e3 / 10 ** (ps / 20)
    return {"de": (f"Op-amp có độ lợi vòng hở {A} dB và độ lợi từ V_DD ra là {d}. V_DD gợn {r} mV. Op-amp nối thành mạch không đảo độ lợi {G}.", f"An op amp has {A} dB of open-loop gain and a gain of {d} from V_DD to the output. V_DD has {r} mV of ripple. The op amp is wired as a non-inverting amplifier with gain {G}."),
            "hoi": [so("PSRR", ps, "dB", 0.01), so(("Gợn quy về đầu vào", "Input-referred ripple"), v, "µV", 0.03), so(("Gợn ở đầu ra (coi độ lợi vòng rất lớn)", "Ripple at the output (assume a very large loop gain)"), v * G, "µV", 0.03)],
            "goi": [("PSRR = A_v/A_DD; đổi A_DD ra dB rồi trừ.", "PSRR = A_v/A_DD; convert A_DD to dB and subtract.")],
            "giai": [(f"PSRR = {A} − ({20 * math.log10(d):.1f}) = {ps:.1f} dB.",) * 2, (f"{r} mV/10^{{{ps:.1f}/20}} = {g(v)} µV, nhân {G} được {g(v * G)} µV.", f"{r} mV/10^{{{ps:.1f}/20}} = {g(v)} µV; times {G} gives {g(v * G)} µV.")]}


@bai("ib_cmfb", "Đầu ra trôi bao xa khi không có hồi tiếp đồng pha", "How far outputs drift without common-mode feedback", VUA, "op_cmfb", None, I=[100, 200, 400], e=[0.5, 1, 2], R=[100, 200, 500], A=[20, 50, 100], vg=[1, 1.1, 1.2])
def _(I, e, R, A, vg):
    d = I * e / 100 * 1e-6 * R * 1e3
    return {"de": (f"Mỗi nhánh mang {I} µA, dòng tải lệch {e} %, điện trở ra mỗi nhánh {R} kΩ. Sau đó thêm hồi tiếp đồng pha với độ lợi mạch so A = {A}; cực cổng của tải cần {vg} V.", f"Each branch carries {I} µA with a load current error of {e} % and {R} kΩ of output resistance. Common-mode feedback with comparator gain A = {A} is then added; the load gates need {vg} V."),
            "hoi": [so(("Độ trôi tính theo I·R khi không có hồi tiếp", "Drift from I·R without feedback"), d, "V"), so(("Sai lệch so với V_ref khi có hồi tiếp", "Error against V_ref with feedback"), vg / A * 1e3, "mV")],
            "goi": [("Phần dòng lệch chảy hết vào điện trở ra.", "The whole current error flows into the output resistance."), ("Cực cổng = A·(V_CM − V_ref).", "Gate voltage = A·(V_CM − V_ref).")],
            "giai": [(f"ΔI = {g(I * e / 100)} µA, ΔV = {g(d)} V. Nếu số này lớn hơn khoảng ra, transistor đã rơi vào vùng tuyến tính.", f"ΔI = {g(I * e / 100)} µA, ΔV = {g(d)} V. If this exceeds the output range, a device has already entered triode."), (f"V_CM − V_ref = {vg}/{A} = {g(vg / A * 1e3)} mV.",) * 2]}


# ==================== LINH KIỆN THẬT ====================
@bai("ib_duoi", "Dòng rò dưới ngưỡng", "Subthreshold leakage", VUA, "mos_duoi", None, n=[1.2, 1.4, 1.5, 1.6], v=[0.2, 0.3, 0.4, 0.5], i0=[0.1, 0.5, 1])
def _(n, v, i0):
    S = n * V_T * math.log(10)
    i = i0 * 1e-6 * 10 ** (-v / S)
    return {"de": (f"NMOS có n = {n}, dòng {i0} µA khi V_GS = V_TH = {v} V, ở 27 °C (V_T = 25.85 mV). Coi dòng theo hàm mũ khi V_GS dưới V_TH.", f"An NMOS has n = {n} and carries {i0} µA at V_GS = V_TH = {v} V, at 27 °C (V_T = 25.85 mV). Assume an exponential law below V_TH."),
            "hoi": [so(("Độ dốc dưới ngưỡng", "Subthreshold slope"), S * 1e3, "mV"), so(("Dòng rò khi V_GS = 0", "Leakage at V_GS = 0"), i * 1e9, "nA", 0.05), so(("Hạ V_TH đi 0.1 V, dòng rò tăng", "Lower V_TH by 0.1 V and leakage grows by a factor of"), 10 ** (0.1 / S), "", 0.04)],
            "goi": [("S = n·V_T·ln 10. Mỗi S vôn thì dòng đổi 10 lần.", "S = n·V_T·ln 10. The current changes tenfold per S volts.")],
            "giai": [(f"S = {g(S, 'V')}. I = {i0} µA·10^{{−{v}/{g(S)}}} = {g(i, 'A')}.",) * 2, (f"10^{{0.1/{g(S)}}} = {g(10 ** (0.1 / S))} lần.", f"10^{{0.1/{g(S)}}} = {g(10 ** (0.1 / S))} times.")]}


@bai("ib_van_toc", "Dòng thật của transistor kênh ngắn", "Real current of a short-channel device", KHO, "mos_van_toc", "mos_van_toc", L=[0.1, 0.2, 0.5, 1], v=[0.3, 0.5, 0.7, 0.9])
def _(L, v):
    E = 1.5 * L
    a = E * (math.sqrt(1 + 2 * v / E) - 1)
    return {"de": (f"NMOS có L = {L} µm, E_c = 1.5 V/µm, V_GS − V_TH = {v} V, V_DS = 1.5 V.", f"An NMOS has L = {L} µm, E_c = 1.5 V/µm, V_GS − V_TH = {v} V and V_DS = 1.5 V."),
            "hoi": [so("E_c·L", E, "V"), so("V_{DS(act)}", a, "V"), so(("Dòng thật so với quy luật bậc hai", "Actual current relative to the square law"), 100 * (a / v) ** 2, "%", 0.03)],
            "goi": [("V_{DS(act)} = E_cL·[√(1 + 2(V_GS − V_TH)/(E_cL)) − 1].",) * 2, ("Dòng tỉ lệ với bình phương của V_{DS(act)}.", "Current is proportional to the square of V_{DS(act)}.")],
            "giai": [(f"V_{{DS(act)}} = {g(E)}·(√{g(1 + 2 * v / E)} − 1) = {g(a)} V.",) * 2, (f"({g(a)}/{v})² = {g(100 * (a / v) ** 2)} %.",) * 2], "ts": {"L": L * 1e-6, "vgs": 0.5 + v, "vds": 1.5}}


@bai("ib_tiem", "Sai lệch do điện tích tiêm", "Error from charge injection", VUA, "mos_tiem", "mos_tiem", W=[2, 5, 10, 20], vi=[0.4, 0.8, 1.2], ch=[0.5, 1, 2])
def _(W, vi, ch):
    q = W * 0.5 * 6.9 * (2.3 - vi)
    return {"de": (f"Khoá NMOS W/L = {W}/0.5 µm, C_ox = 6.9 fF/µm², V_TH = 0.7 V, cổng ở 3 V khi đóng. V_in = {vi} V, C_H = {ch} pF. Một nửa điện tích kênh đi vào C_H.", f"An NMOS switch has W/L = {W}/0.5 µm, C_ox = 6.9 fF/µm², V_TH = 0.7 V and a 3 V gate when on. V_in = {vi} V, C_H = {ch} pF. Half the channel charge enters C_H."),
            "hoi": [so(("Điện tích trong kênh", "Channel charge"), q, "fC"), so(("Sụt áp trên C_H", "Voltage drop on C_H"), q / 2 / ch, "mV"), so(("C_H để sụt áp còn 5 mV", "C_H for a 5 mV drop"), q / 10, "pF")],
            "goi": [("Q = W·L·C_ox·(V_DD − V_in − V_TH).",) * 2, ("1 fC trên 1 pF là 1 mV.", "1 fC on 1 pF is 1 mV.")],
            "giai": [(f"Q = {W}·0.5·6.9·{g(2.3 - vi)} = {g(q)} fC.",) * 2, (f"ΔV = {g(q / 2)} fC/{ch} pF = {g(q / 2 / ch)} mV. C_H = {g(q / 2)}/5 = {g(q / 10)} pF.",) * 2], "ts": {"W": W * 1e-6, "vi": vi, "ch": ch * 1e-12, "f": 0.5}}


@bai("ib_gilbert", "Đầu ra của mạch nhân Gilbert", "Gilbert multiplier output", VUA, "bjt_gilbert", "bjt_gilbert", a=[10, 20, 30, 50], b=[10, 20, 30, 50], f1=[90, 100, 455], f2=[2, 5, 10])
def _(a, b, f1, f2):
    x, y = a / 51.7, b / 51.7
    dung, gan = math.tanh(x) * math.tanh(y) * 1e3, x * y * 1e3
    return {"de": (f"Mạch nhân Gilbert có I_EE·R_C = 1 V, V_T = 25.85 mV. V_1 = {a} mV, V_2 = {b} mV. Khi dùng làm bộ trộn, hai tần số vào là {f1} kHz và {f2} kHz.", f"A Gilbert multiplier has I_EE·R_C = 1 V and V_T = 25.85 mV, with V_1 = {a} mV and V_2 = {b} mV. Used as a mixer, its input frequencies are {f1} kHz and {f2} kHz."),
            "hoi": [so(("Đầu ra theo công thức tanh", "Output from the tanh formula"), dung, "mV"), so(("Đầu ra theo công thức gần đúng", "Output from the small-signal formula"), gan, "mV"), so(("Tần số tổng ở đầu ra", "Sum frequency at the output"), f1 + f2, "kHz", 0.001)],
            "goi": [("V_out = I_EE·R_C·tanh(V_1/2V_T)·tanh(V_2/2V_T).",) * 2, ("Tích hai sóng chứa tần số tổng và tần số hiệu.", "The product of two waves contains the sum and difference frequencies.")],
            "giai": [(f"tanh({g(x)})·tanh({g(y)}) = {g(dung / 1e3)} V. Gần đúng: {g(x)}·{g(y)} = {g(gan / 1e3)} V.", f"tanh({g(x)})·tanh({g(y)}) = {g(dung / 1e3)} V. Approximation: {g(x)}·{g(y)} = {g(gan / 1e3)} V."), (f"Đầu ra có {f1 - f2} kHz và {f1 + f2} kHz.", f"The output contains {f1 - f2} kHz and {f1 + f2} kHz.")], "ts": {"a": a / 1e3, "b": b / 1e3, "I": 1e-3}}


@bai("ib_meo", "Méo hài của hai loại mạch", "Distortion of two circuits", VUA, "mos_phi_tuyen", "mos_phi_tuyen", v=[0.25, 0.3, 0.4, 0.5], a=[20, 30, 50, 80])
def _(v, a):
    h2, h3 = a / 1e3 / 4 / v * 100, (a / 1e3) ** 2 / 32 / v ** 2 * 100
    return {"de": (f"Hai mạch có cùng V_ov = {v} V và biên độ vào {a} mV: một tầng nguồn chung, một cặp vi sai.", f"Two circuits share V_ov = {v} V and an input amplitude of {a} mV: a common-source stage and a differential pair."),
            "hoi": [so(("Hài bậc 2 của tầng nguồn chung", "2nd harmonic of the common-source stage"), h2, "%"), so(("Hài bậc 3 của cặp vi sai", "3rd harmonic of the differential pair"), h3, "%", 0.03), so(("Biên độ lớn nhất để nguồn chung méo dưới 1 %", "Largest amplitude for under 1 % in the common-source stage"), 40 * v, "mV")],
            "goi": [("HD_2 = A/(4V_ov), HD_3 = A²/(32V_ov²).",) * 2],
            "giai": [(f"HD_2 = {a}/{4000 * v:g} = {g(h2)} %. HD_3 = {g(h3)} %.",) * 2, (f"A = 0.01·4·{v} V = {g(40 * v)} mV.",) * 2], "ts": {"l": 0, "a": a / 1e3, "v": v}}


@bai("ib_wilson", "Gương Wilson so với gương đơn giản", "Wilson mirror versus simple mirror", VUA, "bjt_wilson", "bjt_wilson", b=[20, 50, 100, 200], I=[5e-5, 1e-4, 2e-4, 5e-4])
def _(b, I):
    e1, e2, ro = 200 / (b + 2), 200 / (b * b + 2 * b + 2), 100 / I
    return {"de": (f"Transistor có β = {b}, V_A = 100 V. Dòng chuẩn {g(I, 'A')}. Khi tính sai số do β, coi V_A = ∞.", f"The transistors have β = {b} and V_A = 100 V. The reference current is {g(I, 'A')}. When finding the error due to β, take V_A = ∞."),
            "hoi": [so(("Dòng thiếu của gương đơn giản", "Shortfall of the simple mirror"), e1, "%"), so(("Dòng thiếu của gương Wilson", "Shortfall of the Wilson mirror"), e2, "%", 0.03), so(("Điện trở ra của gương Wilson ≈ β·V_A/(2I)", "Wilson output resistance ≈ β·V_A/(2I)"), b * ro / 2e6, "MΩ")],
            "goi": [("Gương đơn giản: 2/(β + 2). Gương Wilson: 2/(β² + 2β + 2).", "Simple mirror: 2/(β + 2). Wilson: 2/(β² + 2β + 2).")],
            "giai": [(f"2/{b + 2} = {g(e1)} %. 2/{b * b + 2 * b + 2} = {g(e2)} %.",) * 2, (f"r_o = 100 V/{g(I, 'A')} = {g(ro, 'Ω')}, R = {b}·r_o/2 = {g(b * ro / 2, 'Ω')}.",) * 2], "ts": {"I": I, "bf": b, "va": 100}}


@bai("ib_chot_len", "Điện trở đế để không chốt", "Substrate resistance that prevents latch-up", DE, "mos_chot_len", "mos_chot_len", rs=[100, 200, 500, 1000, 2000], it=[1, 2, 5, 10])
def _(rs, it):
    v = rs * it / 1e3
    return {"de": (f"Điện trở đế R_sub = {rs} Ω. Một xung nhiễu bơm {it} mA vào đế. NPN ký sinh mở khi có 0.7 V trên R_sub, và β_n·β_p lớn hơn 1 nhiều.", f"The substrate resistance is R_sub = {rs} Ω. A noise pulse injects {it} mA into the substrate. The parasitic NPN turns on at 0.7 V across R_sub, and β_n·β_p is well above 1."),
            "hoi": [so(("Sụt áp trên R_sub nếu NPN chưa mở", "Drop on R_sub if the NPN stays off"), v, "V"), chon(("Chip có bị chốt không?", "Does the chip latch up?"), int(v >= 0.7), ("Không", "No"), ("Có", "Yes")), so(("R_sub lớn nhất để chịu được xung này", "Largest R_sub that survives this pulse"), 700 / it, "Ω")],
            "goi": [("V = I·R_sub, so với 0.7 V.", "V = I·R_sub, compared with 0.7 V.")],
            "giai": [(f"{it} mA·{rs} Ω = {g(v)} V, {'vượt' if v >= 0.7 else 'chưa tới'} 0.7 V. R_sub tối đa = 0.7 V/{it} mA = {g(700 / it)} Ω.", f"{it} mA·{rs} Ω = {g(v)} V, {'above' if v >= 0.7 else 'below'} 0.7 V. Largest R_sub = 0.7 V/{it} mA = {g(700 / it)} Ω.")], "ts": {"rs": rs, "rw": 1000, "it": it / 1e3}}


# ==================== Nhập môn mạch điện ====================
def ss(*r):
    return 1 / sum(1 / x for x in r)


@bai("ib_ohm", "Chọn điện trở theo dòng và công suất", "Pick a resistor for current and power", DE, "md_ohm", "md_ohm", V=[3.3, 5, 9, 12, 24], I=[0.005, 0.01, 0.02, 0.05])
def _(V, I):
    R, P = V / I, V * I
    return {"de": (f"Nguồn {V} V cần đẩy {g(I, 'A')} qua một điện trở.", f"A {V} V source must push {g(I, 'A')} through a resistor."),
            "hoi": [so(("Điện trở cần dùng", "Resistance needed"), R, "Ω"), so(("Công suất toả ra", "Power dissipated"), P * 1e3, "mW"), chon(("Điện trở loại 1/4 W có chịu được không?", "Can a 1/4 W resistor take it?"), int(P <= 0.25), ("Không", "No"), ("Có", "Yes"))],
            "goi": [("R = V/I, P = V·I.", "R = V/I, P = V·I.")],
            "giai": [(f"R = {V} V/{g(I, 'A')} = {g(R, 'Ω')}.",) * 2, (f"P = {V} V·{g(I, 'A')} = {g(P, 'W')}, so với 0.25 W.", f"P = {V} V·{g(I, 'A')} = {g(P, 'W')}, compared with 0.25 W.")], "ts": {"V": V, "R": R}}


@bai("ib_chia_ap", "Đọc cảm biến 12 V bằng vi điều khiển", "Read a 12 V signal with a microcontroller", DE, "md_noi_tiep", "md_noi_tiep", E=[9, 12, 15, 24], vra=[2.5, 3, 3.3, 5], R2=[1e3, 2.2e3, 4.7e3, 1e4])
def _(E, vra, R2):
    R1 = R2 * (E / vra - 1)
    return {"de": (f"Tín hiệu {E} V phải hạ xuống {vra} V bằng cầu chia áp. Điện trở phía đất là R2 = {g(R2, 'Ω')}.", f"A {E} V signal must be divided down to {vra} V. The resistor on the ground side is R2 = {g(R2, 'Ω')}."),
            "hoi": [so("R1", R1 / 1e3, "kΩ"), so(("Dòng qua cầu", "Current through the divider"), E / (R1 + R2) * 1e3, "mA"), so(("Công suất toả trên R1", "Power in R1"), (E - vra) ** 2 / R1 * 1e3, "mW")],
            "goi": [("V2 = E·R2/(R1 + R2). Hãy rút R1 ra.", "V2 = E·R2/(R1 + R2). Solve it for R1."), ("Hai điện trở chung một dòng.", "Both resistors carry the same current.")],
            "giai": [(f"R1 = R2·(E/V2 − 1) = {g(R2, 'Ω')}·({E}/{vra} − 1) = {g(R1, 'Ω')}.",) * 2, (f"I = {vra} V/{g(R2, 'Ω')} = {g(vra / R2, 'A')}. P = ({E} − {vra})·I = {g((E - vra) * vra / R2, 'W')}.",) * 2], "ts": {"E": E, "R1": R1, "R2": R2}}


@bai("ib_chia_dong", "Chia dòng vào ba nhánh", "Split a current among three branches", DE, "md_song_song", None, I=[0.01, 0.02, 0.05, 0.1], R1=[1e3, 2e3, 3e3], R2=[1.5e3, 4e3, 6e3], R3=[1.2e3, 5e3, 1e4])
def _(I, R1, R2, R3):
    R = ss(R1, R2, R3)
    return {"de": (f"Nguồn dòng {g(I, 'A')} nuôi ba điện trở song song: {g(R1, 'Ω')}, {g(R2, 'Ω')}, {g(R3, 'Ω')}.", f"A {g(I, 'A')} current source feeds three parallel resistors: {g(R1, 'Ω')}, {g(R2, 'Ω')} and {g(R3, 'Ω')}."),
            "hoi": [so(("Điện trở tương đương", "Equivalent resistance"), R, "Ω"), so(("Điện áp chung", "Common voltage"), I * R, "V"), so((f"Dòng qua {g(R1, 'Ω')}", f"Current through {g(R1, 'Ω')}"), I * R / R1 * 1e3, "mA")],
            "goi": [("Ba nhánh thì cộng độ dẫn: 1/R = 1/R1 + 1/R2 + 1/R3.", "For three branches add conductances: 1/R = 1/R1 + 1/R2 + 1/R3."), ("Có điện áp chung rồi thì dùng định luật Ohm cho từng nhánh.", "With the common voltage known, use Ohm's law on each branch.")],
            "giai": [(f"R = {g(R, 'Ω')}, V = {g(I, 'A')}·{g(R, 'Ω')} = {g(I * R, 'V')}.",) * 2, (f"I1 = {g(I * R, 'V')}/{g(R1, 'Ω')} = {g(I * R / R1, 'A')}.",) * 2]}


@bai("ib_hon_hop", "Rút gọn mạch thang", "Reduce a ladder network", VUA, "md_hon_hop", "md_hon_hop", E=[9, 12, 24], R1=[1e3, 2e3, 3e3], R2=[1.5e3, 3e3, 6e3], R3=[1.2e3, 2e3], R4=[4e3, 8e3], R5=[4e3, 12e3])
def _(E, R1, R2, R3, R4, R5):
    a = ss(R4, R5); b = ss(R2, R3 + a); I = E / (R1 + b); va = E - I * R1
    return {"de": (f"Mạch thang: R1 = {g(R1, 'Ω')} nối từ nguồn {E} V tới nút a; R2 = {g(R2, 'Ω')} từ a xuống đất; R3 = {g(R3, 'Ω')} từ a tới b; R4 = {g(R4, 'Ω')} và R5 = {g(R5, 'Ω')} đều từ b xuống đất.", f"A ladder: R1 = {g(R1, 'Ω')} runs from the {E} V source to node a; R2 = {g(R2, 'Ω')} from a to ground; R3 = {g(R3, 'Ω')} from a to b; R4 = {g(R4, 'Ω')} and R5 = {g(R5, 'Ω')} both from b to ground."),
            "hoi": [so(("Điện trở nguồn nhìn thấy", "Resistance seen by the source"), (R1 + b) / 1e3, "kΩ"), so(("Dòng từ nguồn", "Source current"), I * 1e3, "mA"), so("V_a", va, "V"), so("V_b", va * a / (R3 + a), "V")],
            "goi": [("Bắt đầu từ đầu xa: R4 ∥ R5, cộng R3, rồi song song với R2.", "Start at the far end: R4 ∥ R5, plus R3, then in parallel with R2."), ("V_b là cầu chia áp của V_a qua R3 và R4 ∥ R5.", "V_b divides V_a across R3 and R4 ∥ R5.")],
            "giai": [(f"R4 ∥ R5 = {g(a, 'Ω')}; + R3 = {g(R3 + a, 'Ω')}; ∥ R2 = {g(b, 'Ω')}; + R1 = {g(R1 + b, 'Ω')}.",) * 2, (f"I = {g(I, 'A')}, V_a = {g(va, 'V')}, V_b = {g(va * a / (R3 + a), 'V')}.",) * 2], "ts": {"E": E, "R1": R1, "R2": R2, "R3": R3, "R4": R4, "R5": R5}}


@bai("ib_kirchhoff", "Tìm nhánh chưa biết bằng KCL và KVL", "Find the unknown branch with KCL and KVL", DE, "md_kirchhoff", None, E=[9, 12, 15], R1=[500, 1e3], I1=[4, 5, 6], I2=[1, 2, 3])
def _(E, R1, I1, I2):
    va = E - R1 * I1 / 1e3
    return {"de": (f"Nguồn {E} V qua R1 = {g(R1, 'Ω')} tới nút a; từ a có R2 và R3 xuống đất. Đo được I1 = {I1} mA qua R1 và I2 = {I2} mA qua R2.", f"A {E} V source feeds node a through R1 = {g(R1, 'Ω')}; R2 and R3 go from a to ground. Measurements give I1 = {I1} mA in R1 and I2 = {I2} mA in R2."),
            "hoi": [so(("Dòng qua R3", "Current in R3"), I1 - I2, "mA"), so("V_a", va, "V"), so("R2", va / I2, "kΩ"), so("R3", va / (I1 - I2), "kΩ")],
            "goi": [("KCL tại a: I1 = I2 + I3.", "KCL at a: I1 = I2 + I3."), ("KVL: E − I1·R1 − V_a = 0.", "KVL: E − I1·R1 − V_a = 0.")],
            "giai": [(f"I3 = {I1} − {I2} = {I1 - I2} mA. V_a = {E} − {g(R1 * I1 / 1e3, 'V')} = {g(va, 'V')}.",) * 2, (f"R2 = {g(va, 'V')}/{I2} mA = {g(va / I2 * 1e3, 'Ω')}, R3 = {g(va, 'V')}/{I1 - I2} mA = {g(va / (I1 - I2) * 1e3, 'Ω')}.",) * 2]}


@bai("ib_nut", "Điện áp nút với hai nguồn", "Node voltage with two sources", VUA, "md_nut", "md_nut", E1=[9, 12, 15, 20], E2=[3, 5, 6], R1=[1e3, 2e3], R2=[2e3, 4e3], R3=[3e3, 5e3, 6e3])
def _(E1, E2, R1, R2, R3):
    v = (E1 / R1 + E2 / R2) * ss(R1, R2, R3)
    return {"de": (f"Nguồn E1 = {E1} V qua R1 = {g(R1, 'Ω')} và nguồn E2 = {E2} V qua R2 = {g(R2, 'Ω')} cùng nối vào nút b. R3 = {g(R3, 'Ω')} nối b xuống đất.", f"Source E1 = {E1} V through R1 = {g(R1, 'Ω')} and source E2 = {E2} V through R2 = {g(R2, 'Ω')} both feed node b. R3 = {g(R3, 'Ω')} connects b to ground."),
            "hoi": [so("V_b", v, "V"), so(("Dòng qua R3", "Current in R3"), v / R3 * 1e3, "mA"), chon(("Nguồn E2 đang làm gì?", "What is source E2 doing?"), int(v > E2), ("Cấp dòng cho mạch", "Delivering current"), ("Nhận dòng (đang được nạp)", "Absorbing current (being charged)"))],
            "goi": [("KCL tại b: (E1 − V_b)/R1 + (E2 − V_b)/R2 = V_b/R3.", "KCL at b: (E1 − V_b)/R1 + (E2 − V_b)/R2 = V_b/R3."), ("So V_b với E2 để biết chiều dòng qua R2.", "Compare V_b with E2 to see the direction in R2.")],
            "giai": [(f"V_b = ({g(E1 / R1, 'A')} + {g(E2 / R2, 'A')})·(R1 ∥ R2 ∥ R3) = {g(E1 / R1 + E2 / R2, 'A')}·{g(ss(R1, R2, R3), 'Ω')} = {g(v, 'V')}.",) * 2, (f"V_b {'lớn' if v > E2 else 'nhỏ'} hơn E2 = {E2} V.", f"V_b is {'above' if v > E2 else 'below'} E2 = {E2} V.")], "ts": {"E1": E1, "E2": E2, "R1": R1, "R2": R2, "R3": R3}}


@bai("ib_vong", "Hai dòng vòng", "Two mesh currents", VUA, "md_vong", "md_vong", E1=[20, 24, 28, 36], E2=[5, 7, 10], R1=[4, 5, 8], R2=[2, 3], R3=[1, 2, 4])
def _(E1, E2, R1, R2, R3):
    D = (R1 + R2) * (R2 + R3) - R2 * R2
    a, b = (E1 * (R2 + R3) - R2 * E2) / D, (R2 * E1 - (R1 + R2) * E2) / D
    return {"de": (f"Vòng trái: E1 = {E1} V, R1 = {R1} Ω và R2 = {R2} Ω. Vòng phải: R2 (chung), R3 = {R3} Ω và E2 = {E2} V. Hai nguồn có cực dương ở trên. Hai dòng vòng cùng chiều kim đồng hồ.", f"Left loop: E1 = {E1} V, R1 = {R1} Ω and R2 = {R2} Ω. Right loop: R2 (shared), R3 = {R3} Ω and E2 = {E2} V. Both sources have + at the top. Both mesh currents are clockwise."),
            "hoi": [so("I_a", a, "A"), so(("I_b (có dấu)", "I_b (with sign)"), b, "A", 0.03), so(("Dòng qua R2 từ trên xuống", "Current in R2, top to bottom"), a - b, "A"), so(("Công suất toả trên R2", "Power in R2"), (a - b) ** 2 * R2, "W", 0.03)],
            "goi": [("(R1 + R2)·I_a − R2·I_b = E1.", "(R1 + R2)·I_a − R2·I_b = E1."), ("−R2·I_a + (R2 + R3)·I_b = −E2.", "−R2·I_a + (R2 + R3)·I_b = −E2.")],
            "giai": [(f"{R1 + R2}·I_a − {R2}·I_b = {E1}; −{R2}·I_a + {R2 + R3}·I_b = −{E2}.",) * 2, (f"I_a = {g(a, 'A')}, I_b = {g(b, 'A')}, I_a − I_b = {g(a - b, 'A')}, P = {g((a - b) ** 2 * R2, 'W')}.",) * 2], "ts": {"E1": E1, "E2": E2, "R1": R1, "R2": R2, "R3": R3}}


@bai("ib_chong_chat", "Đóng góp của từng nguồn", "The share of each source", VUA, "md_chong_chat", "md_chong_chat", E1=[9, 12, 18], E2=[-6, -5, 5, 6], R1=[1e3, 2e3], R2=[2e3, 3e3], R3=[3e3, 6e3])
def _(E1, E2, R1, R2, R3):
    a, b = E1 * ss(R2, R3) / (R1 + ss(R2, R3)), E2 * ss(R1, R3) / (R2 + ss(R1, R3))
    return {"de": (f"Hai nguồn E1 = {E1} V (qua R1 = {g(R1, 'Ω')}) và E2 = {E2} V (qua R2 = {g(R2, 'Ω')}) cùng nuôi nút b, R3 = {g(R3, 'Ω')} xuống đất.", f"Sources E1 = {E1} V (through R1 = {g(R1, 'Ω')}) and E2 = {E2} V (through R2 = {g(R2, 'Ω')}) feed node b, with R3 = {g(R3, 'Ω')} to ground."),
            "hoi": [so(("Phần của E1", "Share of E1"), a, "V"), so(("Phần của E2 (có dấu)", "Share of E2 (with sign)"), b, "V"), so("V_b", a + b, "V", 0.03), so(("Công suất toả trên R3", "Power in R3"), (a + b) ** 2 / R3 * 1e3, "mW", 0.05)],
            "goi": [("Tắt nguồn áp là thay bằng dây dẫn. Khi E2 tắt, R2 song song với R3.", "A voltage source switched off is a wire. With E2 off, R2 is in parallel with R3."), ("Cộng điện áp trước, tính công suất sau.", "Add the voltages first, find the power afterward.")],
            "giai": [(f"{E1}·{g(ss(R2, R3), 'Ω')}/({g(R1, 'Ω')} + {g(ss(R2, R3), 'Ω')}) = {g(a, 'V')}; {E2}·{g(ss(R1, R3), 'Ω')}/({g(R2, 'Ω')} + {g(ss(R1, R3), 'Ω')}) = {g(b, 'V')}.",) * 2, (f"V_b = {g(a + b, 'V')}, P = V_b²/R3 = {g((a + b) ** 2 / R3, 'W')}.",) * 2], "ts": {"E1": E1, "E2": E2, "R1": R1, "R2": R2, "R3": R3}}


@bai("ib_thevenin", "Thay mạch bằng một nguồn và một điện trở", "Replace a circuit with one source and one resistor", VUA, "md_thevenin", "md_thevenin", E=[5, 9, 10, 12], R1=[100, 200, 300], R2=[600, 800, 900], R3=[100, 200], RL=[500, 1000, 2000])
def _(E, R1, R2, R3, RL):
    e, r = E * R2 / (R1 + R2), R3 + ss(R1, R2)
    return {"de": (f"Nguồn {E} V qua R1 = {R1} Ω tới nút b, R2 = {R2} Ω từ b xuống đất, R3 = {R3} Ω từ b tới đầu ra. Tải R_L = {g(RL, 'Ω')}.", f"A {E} V source feeds node b through R1 = {R1} Ω, R2 = {R2} Ω goes from b to ground and R3 = {R3} Ω from b to the output. The load is R_L = {g(RL, 'Ω')}."),
            "hoi": [so("E_th", e, "V"), so("R_th", r, "Ω"), so(("Dòng Norton I_N", "Norton current I_N"), e / r * 1e3, "mA"), so(("Điện áp trên tải", "Load voltage"), e * RL / (r + RL), "V")],
            "goi": [("Để hở đầu ra thì R3 không có dòng.", "With the output open, R3 carries no current."), ("Tắt nguồn: nhìn từ đầu ra thấy R3 nối tiếp với R1 ∥ R2.", "With the source off, the output sees R3 in series with R1 ∥ R2.")],
            "giai": [(f"E_th = {E}·{R2}/{R1 + R2} = {g(e, 'V')}. R_th = {R3} + {g(ss(R1, R2))} = {g(r, 'Ω')}.",) * 2, (f"I_N = {g(e / r, 'A')}. V_L = {g(e, 'V')}·{RL}/({RL} + {g(r)}) = {g(e * RL / (r + RL), 'V')}.",) * 2], "ts": {"E": E, "R1": R1, "R2": R2, "R3": R3, "RL": RL}}


@bai("ib_cong_suat", "Loa nhận được bao nhiêu công suất", "How much power reaches the speaker", DE, "md_cong_suat", "md_cong_suat", E=[6, 9, 12, 20], Ri=[2, 4, 8], RL=[4, 8, 16])
def _(E, Ri, RL):
    P = E * E * RL / (Ri + RL) ** 2
    return {"de": (f"Bộ khuếch đại có điện áp hở mạch {E} V hiệu dụng và nội trở {Ri} Ω, nối vào loa {RL} Ω (coi loa là điện trở).", f"An amplifier with {E} V RMS open-circuit output and {Ri} Ω internal resistance drives a {RL} Ω speaker (treated as a resistor)."),
            "hoi": [so(("Công suất trên loa", "Speaker power"), P, "W"), so(("Hiệu suất", "Efficiency"), 100 * RL / (Ri + RL), "%"), so(("Công suất lớn nhất có thể lấy ra, với loa tuỳ chọn", "Largest power available with any speaker"), E * E / 4 / Ri, "W")],
            "goi": [("I = E/(R_i + R_L), P = I²·R_L.", "I = E/(R_i + R_L), P = I²·R_L."), ("Cực đại khi R_L = R_i.", "The maximum is at R_L = R_i.")],
            "giai": [(f"I = {E}/{Ri + RL} = {g(E / (Ri + RL), 'A')}, P = {g(P, 'W')}, η = {RL}/{Ri + RL} = {g(100 * RL / (Ri + RL))} %.",) * 2, (f"P_{{max}} = {E}²/(4·{Ri}) = {g(E * E / 4 / Ri, 'W')}.",) * 2], "ts": {"E": E, "Ri": Ri, "RL": RL}}


@bai("ib_cau", "Đọc cảm biến điện trở bằng cầu", "Read a resistive sensor with a bridge", VUA, "md_cau", "md_cau", E=[3.3, 5, 10], R=[350, 1000], pt=[0.5, 1, 2, 5])
def _(E, R, pt):
    x = R * (1 + pt / 100); v = E * (x / (R + x) - 0.5)
    return {"de": (f"Cầu Wheatstone nuôi bằng {E} V, ba điện trở {R} Ω và một cảm biến bình thường cũng {R} Ω. Khi có lực, cảm biến tăng {pt} %. Đồng hồ đo có điện trở rất lớn.", f"A Wheatstone bridge on {E} V has three {R} Ω resistors and a sensor that is also {R} Ω at rest. Under load the sensor rises by {pt} %. The meter resistance is very large."),
            "hoi": [so(("Điện trở của cảm biến", "Sensor resistance"), x, "Ω", 0.001), so(("Độ lớn điện áp giữa hai điểm giữa", "Magnitude of the voltage between the midpoints"), v * 1e3, "mV"), so(("Độ lợi cần để ra 1 V", "Gain needed to reach 1 V"), 1 / v, "V/V")],
            "goi": [("Mỗi nhánh là một cầu chia áp. Nhánh không có cảm biến luôn ở E/2.", "Each leg is a divider. The leg without the sensor stays at E/2.")],
            "giai": [(f"R_x = {g(x, 'Ω', 5)}. V = {E}·({g(x, '', 5)}/{g(R + x, '', 5)} − 0.5) = {g(v, 'V')}.",) * 2, (f"1 V/{g(v, 'V')} = {g(1 / v)}.",) * 2], "ts": {"E": E, "R1": R, "R2": R, "R3": R, "Rx": x}}


@bai("ib_do", "Vôn kế chỉ sai bao nhiêu", "How wrong is the voltmeter", DE, "md_do", "md_do", E=[5, 9, 12, 24], R=[1e5, 4.7e5, 1e6, 2.2e6], Rm=[1e6, 1e7])
def _(E, R, Rm):
    v = E * Rm / (2 * Rm + R)
    return {"de": (f"Hai điện trở {g(R, 'Ω')} chia đôi nguồn {E} V. Bạn đo điểm giữa bằng vôn kế có điện trở {g(Rm, 'Ω')}.", f"Two {g(R, 'Ω')} resistors halve a {E} V source. You measure the midpoint with a voltmeter of {g(Rm, 'Ω')} resistance."),
            "hoi": [so(("Điện áp thật khi chưa đo", "True voltage before measuring"), E / 2, "V"), so(("Số vôn kế chỉ", "Meter reading"), v, "V"), so(("Độ lớn của sai số", "Size of the error"), 100 * (1 - 2 * v / E), "%", 0.05)],
            "goi": [("Vôn kế song song với điện trở dưới.", "The meter is in parallel with the lower resistor.")],
            "giai": [(f"R ∥ R_m = {g(ss(R, Rm), 'Ω')}. V = {E}·{g(ss(R, Rm), 'Ω')}/{g(R + ss(R, Rm), 'Ω')} = {g(v, 'V')}.",) * 2, (f"1 − {g(v)}/{g(E / 2)} = {g(100 * (1 - 2 * v / E))} %.",) * 2], "ts": {"E": E, "R": R, "Rm": Rm}}


@bai("ib_rc", "Mạch trễ khởi động", "A power-on delay", VUA, "md_rc", "md_rc", E=[3.3, 5, 12], R=[1e4, 4.7e4, 1e5], C=[1e-6, 1e-5, 4.7e-5], pt=[50, 60, 70, 80])
def _(E, R, C, pt):
    tau = R * C; t = -tau * math.log(1 - pt / 100)
    return {"de": (f"Tụ {g(C, 'F')} rỗng được nạp từ {E} V qua {g(R, 'Ω')}. Vi điều khiển khởi động khi tụ đạt {pt} % của nguồn.", f"An empty {g(C, 'F')} capacitor charges from {E} V through {g(R, 'Ω')}. A microcontroller starts when the capacitor reaches {pt} % of the supply."),
            "hoi": [so(("Hằng số thời gian", "Time constant"), tau * 1e3, "ms"), so(("Thời gian trễ", "Delay"), t * 1e3, "ms"), so(("Dòng nạp lúc đầu", "Initial charging current"), E / R * 1e6, "µA")],
            "goi": [("V_C = E·(1 − e^{−t/τ}), rút t ra bằng ln.", "V_C = E·(1 − e^{−t/τ}); solve for t with ln.")],
            "giai": [(f"τ = {g(R, 'Ω')}·{g(C, 'F')} = {g(tau, 's')}.",) * 2, (f"t = −τ·ln(1 − {pt / 100:g}) = {g(t, 's')}. I_0 = {E} V/{g(R, 'Ω')} = {g(E / R, 'A')}.",) * 2], "ts": {"E": E, "R": R, "C": C}}


@bai("ib_rl", "Đóng và ngắt cuộn dây rơle", "Switch a relay coil on and off", VUA, "md_rl", "md_rl", E=[5, 12, 24], R=[50, 100, 200], L=[0.05, 0.1, 0.2], tat=[1e-5, 5e-5, 1e-4])
def _(E, R, L, tat):
    I, tau = E / R, L / R
    return {"de": (f"Cuộn dây rơle có R = {R} Ω, L = {g(L, 'H')}, nguồn {E} V. Rơle hút khi dòng đạt 70 % giá trị cuối.", f"A relay coil has R = {R} Ω and L = {g(L, 'H')} on a {E} V supply. It pulls in when the current reaches 70 % of its final value."),
            "hoi": [so(("Dòng cuối", "Final current"), I * 1e3, "mA"), so("τ", tau * 1e3, "ms"), so(("Thời gian tới khi hút", "Time until pull-in"), -tau * math.log(0.3) * 1e3, "ms"), so((f"Độ lớn điện áp trên cuộn dây nếu dòng về 0 trong {g(tat, 's')}", f"Coil voltage magnitude if the current falls to 0 in {g(tat, 's')}"), L * I / tat, "V")],
            "goi": [("i = I·(1 − e^{−t/τ}) với τ = L/R.", "i = I·(1 − e^{−t/τ}) with τ = L/R."), ("Khi ngắt: v = L·ΔI/Δt.", "At switch-off: v = L·ΔI/Δt.")],
            "giai": [(f"I = {g(I, 'A')}, τ = {g(tau, 's')}, t = −τ·ln 0.3 = {g(-tau * math.log(0.3), 's')}.",) * 2, (f"v = {g(L, 'H')}·{g(I, 'A')}/{g(tat, 's')} = {g(L * I / tat, 'V')}. Vì thế cần diode dập xung.", f"v = {g(L, 'H')}·{g(I, 'A')}/{g(tat, 's')} = {g(L * I / tat, 'V')}. That is why the flyback diode is needed.")], "ts": {"E": E, "R": R, "L": L}}


@bai("ib_rlc", "Mạch này có rung không", "Does this circuit ring", KHO, "md_rlc", "md_rlc", R=[10, 20, 50, 100], L=[1e-3, 1e-2], C=[1e-7, 1e-6])
def _(R, L, C):
    z = R / 2 * math.sqrt(C / L); w = 1 / math.sqrt(L * C); m = 100 * math.exp(-math.pi * z / math.sqrt(1 - z * z)) if z < 1 else 0
    return {"de": (f"Mạch nối tiếp R = {R} Ω, L = {g(L, 'H')}, C = {g(C, 'F')}, đóng vào nguồn 5 V. Điện áp ra lấy trên tụ.", f"A series circuit with R = {R} Ω, L = {g(L, 'H')} and C = {g(C, 'F')} is switched onto 5 V. The output is the capacitor voltage."),
            "hoi": [so(("Tần số tự nhiên ω_0/2π", "Natural frequency ω_0/2π"), w / 2 / math.pi / 1e3, "kHz"), so("ζ", z, "", 0.03), so(("Độ vọt lố (0 nếu không có)", "Overshoot (0 if none)"), m, "%", 0.04), so(("R để vừa hết vọt lố", "R that just removes the overshoot"), 2 * math.sqrt(L / C), "Ω")],
            "goi": [("ω_0 = 1/√(LC), ζ = (R/2)·√(C/L).", "ω_0 = 1/√(LC), ζ = (R/2)·√(C/L)."), ("Vọt lố = e^{−πζ/√(1 − ζ²)} khi ζ < 1.", "Overshoot = e^{−πζ/√(1 − ζ²)} for ζ < 1.")],
            "giai": [(f"ω_0 = {g(w)} rad/s, f = {g(w / 2 / math.pi, 'Hz')}, ζ = {g(z)}.",) * 2, (f"Vọt lố {g(m)} %, đỉnh {g(5 * (1 + m / 100), 'V')}. R = 2·√(L/C) = {g(2 * math.sqrt(L / C), 'Ω')}.", f"Overshoot {g(m)} %, peak {g(5 * (1 + m / 100), 'V')}. R = 2·√(L/C) = {g(2 * math.sqrt(L / C), 'Ω')}.")], "ts": {"R": R, "L": L, "C": C}}


@bai("ib_tro_khang", "Trở kháng và góc pha", "Impedance and phase angle", VUA, "md_xoay_chieu", "md_xoay_chieu", A=[1, 5, 10], f=[500, 1000, 2000], R=[1e3, 2.2e3, 4.7e3], C=[3.3e-8, 6.8e-8, 1e-7])
def _(A, f, R, C):
    X = 1 / (2 * math.pi * f * C); Z = math.hypot(R, X)
    return {"de": (f"Nguồn sin đỉnh {A} V, {g(f, 'Hz')} nối vào R = {g(R, 'Ω')} nối tiếp C = {g(C, 'F')}.", f"A {A} V peak, {g(f, 'Hz')} sine source drives R = {g(R, 'Ω')} in series with C = {g(C, 'F')}."),
            "hoi": [so("X_C", X / 1e3, "kΩ"), so("|Z|", Z / 1e3, "kΩ"), so(("Dòng hiệu dụng", "RMS current"), A / math.sqrt(2) / Z * 1e6, "µA"), so(("Góc dòng sớm pha", "Angle by which the current leads"), math.degrees(math.atan2(X, R)), "°")],
            "goi": [("X_C = 1/(2πfC), |Z| = √(R² + X_C²).", "X_C = 1/(2πfC), |Z| = √(R² + X_C²)."), ("Hiệu dụng của sóng sin là đỉnh chia √2.", "The RMS of a sine is its peak over √2.")],
            "giai": [(f"X_C = {g(X, 'Ω')}, |Z| = {g(Z, 'Ω')}.",) * 2, (f"I = {g(A / math.sqrt(2), 'V')}/{g(Z, 'Ω')} = {g(A / math.sqrt(2) / Z, 'A')}, θ = arctan(X_C/R) = {g(math.degrees(math.atan2(X, R)))}°.",) * 2], "ts": {"A": A, "f": f, "R": R, "C": C}}


@bai("ib_cong_huong", "Thiết kế mạch bắt sóng", "Design a tuned circuit", VUA, "md_cong_huong", "md_cong_huong", f=[1e5, 1.5e5, 2e5, 4.55e5], L=[1e-4, 2.2e-4, 1e-3], Q=[10, 20, 50])
def _(f, L, Q):
    C = 1 / ((2 * math.pi * f) ** 2 * L); X = 2 * math.pi * f * L
    return {"de": (f"Cần mạch nối tiếp cộng hưởng ở {g(f, 'Hz')} với Q = {Q}. Cuộn cảm có sẵn là {g(L, 'H')}. Nguồn có đỉnh 1 V.", f"You need a series circuit resonant at {g(f, 'Hz')} with Q = {Q}. The inductor on hand is {g(L, 'H')}. The source peak is 1 V."),
            "hoi": [so("C", C * 1e12, "pF"), so(("R tổng", "Total R"), X / Q, "Ω"), so(("Độ rộng dải", "Bandwidth"), f / Q / 1e3, "kHz"), so(("Đỉnh điện áp trên tụ lúc cộng hưởng", "Peak capacitor voltage at resonance"), Q, "V")],
            "goi": [("f_0 = 1/(2π√(LC)), rút C ra.", "f_0 = 1/(2π√(LC)); solve for C."), ("Q = 2πf_0L/R, BW = f_0/Q.", "Q = 2πf_0L/R, BW = f_0/Q.")],
            "giai": [(f"C = 1/((2πf_0)²·L) = {g(C, 'F')}. X_L = {g(X, 'Ω')}, R = X_L/Q = {g(X / Q, 'Ω')}.",) * 2, (f"BW = {g(f / Q, 'Hz')}. V_C = Q·1 V = {Q} V.",) * 2], "ts": {"L": L, "C": C, "R": X / Q}}


@bai("ib_cos_phi", "Bù hệ số công suất cho động cơ", "Correct the power factor of a motor", KHO, "md_cos_phi", None, P=[500, 1000, 1500, 2000], pf=[0.6, 0.7, 0.75, 0.8], V=[220, 230])
def _(P, pf, V):
    S = P / pf; Q = math.sqrt(S * S - P * P); C = Q / (2 * math.pi * 50 * V * V)
    return {"de": (f"Động cơ một pha {V} V, 50 Hz tiêu thụ {g(P, 'W')} với cosφ = {pf}, dòng trễ pha.", f"A single-phase {V} V, 50 Hz motor draws {g(P, 'W')} at cosφ = {pf}, lagging."),
            "hoi": [so(("Dòng trước khi bù", "Current before correction"), S / V, "A"), so(("Công suất phản kháng", "Reactive power"), Q, "VAR"), so(("Tụ song song để cosφ = 1", "Parallel capacitor for cosφ = 1"), C * 1e6, "µF"), so(("Dòng sau khi bù", "Current after correction"), P / V, "A")],
            "goi": [("S = P/cosφ, Q = √(S² − P²).", "S = P/cosφ, Q = √(S² − P²)."), ("Tụ phải cấp đúng Q: Q = 2πf·C·V².", "The capacitor must supply exactly Q: Q = 2πf·C·V².")],
            "giai": [(f"S = {g(S)} VA, I = {g(S / V, 'A')}, Q = {g(Q)} VAR.",) * 2, (f"C = {g(Q)}/(2π·50·{V}²) = {g(C, 'F')}. I = {P}/{V} = {g(P / V, 'A')}.",) * 2]}


@bai("ib_led", "Điện trở cho dãy LED", "Resistor for a string of LEDs", DE, "md_diode", None, E=[12, 15, 24], n=[2, 3, 4], vd=[2, 2.2, 2.8], I=[10, 15, 20])
def _(E, n, vd, I):
    R = (E - n * vd) / I * 1e3; P = (E - n * vd) * I / 1e3
    return {"de": (f"{n} LED mắc nối tiếp, mỗi chiếc {vd} V, chạy ở {I} mA từ nguồn {E} V.", f"{n} LEDs in series, {vd} V each, run at {I} mA from a {E} V supply."),
            "hoi": [so(("Điện trở hạn dòng", "Limiting resistor"), R, "Ω", 0.03), so(("Công suất trên điện trở", "Power in the resistor"), P * 1e3, "mW", 0.03), so(("Phần công suất nguồn tới được LED", "Share of the supply power that reaches the LEDs"), 100 * n * vd / E, "%")],
            "goi": [("Điện trở nhận phần còn lại: E − n·V_D.", "The resistor takes what is left: E − n·V_D."), ("Mọi linh kiện chung một dòng nên tỉ lệ công suất bằng tỉ lệ điện áp.", "All parts share one current, so power divides as voltage does.")],
            "giai": [(f"R = ({E} − {n}·{vd})/{I} mA = {g(R, 'Ω')}, P = {g(P, 'W')}.",) * 2, (f"{n}·{vd}/{E} = {g(100 * n * vd / E)} %.",) * 2]}


@bai("ib_chinh_luu", "Chọn tụ lọc cho bộ nguồn", "Size the smoothing capacitor", VUA, "md_chinh_luu", "md_chinh_luu", Vh=[6, 9, 12, 15], I=[0.05, 0.1, 0.2, 0.5], dv=[0.5, 1, 2])
def _(Vh, I, dv):
    V = Vh * math.sqrt(2) - 1.4; C = I / (100 * dv)
    return {"de": (f"Biến áp {Vh} V hiệu dụng, 50 Hz, qua cầu bốn diode (mỗi diode 0.7 V). Tải kéo {g(I, 'A')}, độ gợn cho phép {dv} V.", f"A {Vh} V RMS, 50 Hz transformer feeds a four-diode bridge (0.7 V per diode). The load draws {g(I, 'A')} and {dv} V of ripple is allowed."),
            "hoi": [so(("Đỉnh điện áp ra", "Peak output voltage"), V, "V"), so(("Tụ cần dùng", "Capacitor needed"), C * 1e6, "µF"), so(("Tụ cần dùng nếu chỉ có một diode", "Capacitor needed with a single diode"), 2e6 * C, "µF")],
            "goi": [("Đỉnh của biến áp là V_{rms}·√2, trừ hai diode.", "The transformer peak is V_{rms}·√2, less two diodes."), ("Cầu nạp tụ 100 lần mỗi giây: C = I/(100·ΔV).", "The bridge recharges 100 times a second: C = I/(100·ΔV).")],
            "giai": [(f"{Vh}·√2 − 1.4 = {g(V, 'V')}.",) * 2, (f"C = {g(I, 'A')}/(100·{dv}) = {g(C, 'F')}. Một diode chỉ nạp 50 lần mỗi giây nên cần gấp đôi.", f"C = {g(I, 'A')}/(100·{dv}) = {g(C, 'F')}. One diode recharges only 50 times a second, so it needs twice as much.")], "ts": {"l": 1, "A": Vh * math.sqrt(2), "C": C, "RL": V / I}}


@bai("ib_bjt_ck", "Điện trở cực gốc cho công tắc", "Base resistor for a switch", VUA, "md_bjt", "md_bjt", RL=[100, 150, 220, 470], bf=[50, 80, 100], Vin=[3.3, 5], k=[2, 3, 5])
def _(RL, bf, Vin, k):
    ic = 12 / RL; ib = k * ic / bf; RB = (Vin - 0.7) / ib
    return {"de": (f"Transistor npn (β nhỏ nhất {bf}) đóng tải {RL} Ω ở 12 V. Chân điều khiển {Vin} V, V_BE = 0.7 V. Cấp dòng gốc dư {k} lần để chắc chắn bão hoà. Coi V_CE khi bão hoà bằng 0.", f"An npn transistor (minimum β of {bf}) switches a {RL} Ω load at 12 V. The control pin is {Vin} V and V_BE = 0.7 V. Supply {k} times the minimum base current to be sure of saturation. Take the saturated V_CE as 0."),
            "hoi": [so(("Dòng tải", "Load current"), ic * 1e3, "mA"), so(("Dòng gốc cần cấp", "Base current to supply"), ib * 1e3, "mA"), so("R_B", RB, "Ω", 0.03)],
            "goi": [("Dòng gốc tối thiểu là I_C/β, rồi nhân với hệ số dư.", "The minimum base current is I_C/β; multiply it by the margin."), ("R_B = (V_{in} − 0.7)/I_B.", "R_B = (V_{in} − 0.7)/I_B.")],
            "giai": [(f"I_C = 12/{RL} = {g(ic, 'A')}. I_B = {k}·{g(ic, 'A')}/{bf} = {g(ib, 'A')}.",) * 2, (f"R_B = {g(Vin - 0.7, 'V')}/{g(ib, 'A')} = {g(RB, 'Ω')}.",) * 2], "ts": {"Vin": Vin, "RB": RB, "RL": RL, "bf": bf}}


# ==================== Vi điều khiển ====================
# (tên, V_DD, điện trở chân khi ra 1, điện trở kéo lên, V_IH, số bit ADC, thang đo): cùng số liệu với static/js/bo_mach.js
_BO = {"uno": ("Arduino Uno", 5, 45, 35e3, 3, 10, 5), "bluepill": ("Blue Pill (STM32F103)", 3.3, 50, 40e3, 2.145, 12, 3.3), "s3": ("ESP32-S3", 3.3, 33, 45e3, 2.475, 12, 2.9),
       "c3": ("ESP32-C3", 3.3, 33, 45e3, 2.475, 12, 2.5), "c5": ("ESP32-C5", 3.3, 33, 45e3, 2.475, 12, 3.3)}
_BO3 = ["bluepill", "s3", "c3", "c5"]


@bai("vb_led", "Điện trở cho LED trên chân bo", "A resistor for an LED on a board pin", DE, "vk_ra", "vk_ra", bo=list(_BO), I=[3, 5, 8, 10])
def _(bo, I):
    ten, vdd, ro, *_x = _BO[bo]; r = (vdd - 2) / (I / 1e3) - ro
    return {"de": (f"{ten} chạy {vdd} V. Một chân ở mức 1 (điện trở chân {ro} Ω) cấp dòng cho LED đỏ có V_F = 2 V. Bạn muốn LED chạy {I} mA.", f"The {ten} runs at {vdd} V. A pin at 1 (pin resistance {ro} Ω) feeds a red LED with V_F = 2 V. You want {I} mA in the LED."),
            "hoi": [so(("Điện trở cần mắc nối tiếp", "Series resistor needed"), r, "Ω"), so(("Điện áp thật ở chân", "Actual pin voltage"), vdd - I / 1e3 * ro, "V"), so(("Công suất trên điện trở", "Power in the resistor"), I * I * r / 1e3, "mW")],
            "goi": [("Tổng điện trở là (V_DD − V_F)/I, gồm cả điện trở của chân.", "The total resistance is (V_DD − V_F)/I and includes the pin."), ("V_{pin} = V_DD − I·R_o.",) * 2],
            "giai": [(f"({vdd} − 2)/{I} mA = {g((vdd - 2) / I * 1e3, 'Ω')}. R = {g((vdd - 2) / I * 1e3, '', 4)} − {ro} = {g(r, 'Ω')}.",) * 2, (f"V_{{pin}} = {vdd} − {I} mA·{ro} Ω = {g(vdd - I / 1e3 * ro, 'V')}. P = I²·R = {g(I * I * r / 1e6, 'W')}.",) * 2], "ts": {"bo": bo, "R": r, "l": 1}}


@bai("vb_keo", "Nút nhấn tốn bao nhiêu dòng", "How much current a button costs", DE, "vk_vao", "vk_vao", bo=list(_BO), ngoai=[0, 1])
def _(bo, ngoai):
    ten, vdd, _r, keo, vih, *_x = _BO[bo]; r = 1e4 if ngoai else keo
    cach = ("điện trở ngoài 10 kΩ", "an external 10 kΩ resistor") if ngoai else (f"điện trở trong chip {g(keo, 'Ω')}", f"the internal {g(keo, 'Ω')} resistor")
    return {"de": (f"Nút nhấn trên {ten} ({vdd} V) nối chân xuống đất. Chân được kéo lên bằng {cach[0]}.", f"A button on the {ten} ({vdd} V) connects the pin to ground. The pin is pulled up by {cach[1]}."),
            "hoi": [so(("Dòng khi đang bấm", "Current while pressed"), vdd / r * 1e6, "µA"), chon(("Chip đọc được gì khi đang bấm?", "What does the chip read while pressed?"), 0, ("0", "0"), ("1", "1"), ("không chắc", "undefined")), so(("Điện trở rò từ chân xuống đất nhỏ nhất mà chân vẫn đọc 1 khi nhả nút", "Smallest leakage resistance to ground that still reads 1 when released"), r * vih / (vdd - vih) / 1e3, "kΩ")],
            "goi": [("Khi bấm nút, cả V_DD nằm trên điện trở kéo.", "While pressed, all of V_DD is across the pull-up."), (f"Khi nhả, điện trở kéo và điện trở rò thành cầu chia áp. Chân cần ít nhất V_IH = {vih} V.", f"When released, the pull-up and the leakage form a divider. The pin needs at least V_IH = {vih} V.")],
            "giai": [(f"I = {vdd}/{g(r, 'Ω')} = {g(vdd / r, 'A')}. Chân nối đất nên đọc 0.", f"I = {vdd}/{g(r, 'Ω')} = {g(vdd / r, 'A')}. The pin is at ground, so it reads 0."), (f"R ≥ {g(r, 'Ω')}·{vih}/({vdd} − {vih}) = {g(r * vih / (vdd - vih), 'Ω')}.",) * 2], "ts": {"bo": bo, "l": 2 if ngoai else 1, "n": 1}}


@bai("vb_doi", "Chọn tụ chống dội phím", "Choose a debounce capacitor", VUA, "vk_doi", "vk_doi", bo=list(_BO), Rs=[470, 1000, 2200], nay=[2, 5, 10])
def _(bo, Rs, nay):
    ten, vdd, _r, _k, vih, *_x = _BO[bo]; ln = math.log(vdd / (vdd - vih)); C = 2 * nay / 1e3 / ((1e4 + Rs) * ln)
    return {"de": (f"Nút nhấn trên {ten} (V_DD = {vdd} V, V_IH = {vih} V) nảy trong {nay} ms. Mạch có R_p = 10 kΩ kéo lên, R_s = {Rs} Ω nối tiếp vào chân và tụ C từ chân xuống đất. Bạn muốn sau khi nhả nút, chân mất gấp đôi thời gian nảy mới lên tới V_IH.", f"A button on the {ten} (V_DD = {vdd} V, V_IH = {vih} V) bounces for {nay} ms. The circuit has a 10 kΩ pull-up R_p, R_s = {Rs} Ω in series with the pin and a capacitor C from the pin to ground. After release, the pin should take twice the bounce time to reach V_IH."),
            "hoi": [so(("Hằng số thời gian cần có", "Time constant needed"), 2 * nay / ln, "ms"), so(("Tụ C", "Capacitor C"), C * 1e6, "µF", 0.03)],
            "goi": [("v(t) = V_DD·(1 − e^{−t/τ}), tính từ 0 V.", "v(t) = V_DD·(1 − e^{−t/τ}), starting from 0 V."), ("Tụ nạp qua R_p + R_s.", "The capacitor charges through R_p + R_s.")],
            "giai": [(f"ln({vdd}/({vdd} − {vih})) = {g(ln)}. τ = {2 * nay} ms/{g(ln)} = {g(2 * nay / ln / 1e3, 's')}.",) * 2, (f"C = {g(2 * nay / ln / 1e3, 's')}/{g(1e4 + Rs, 'Ω', 4)} = {g(C, 'F')}.",) * 2], "ts": {"bo": bo, "Rs": Rs, "C": C, "nay": nay / 1e3}}


@bai("vb_ap", "Hạ tín hiệu xuống mức chân chịu được", "Bring a signal down to a safe level", DE, "vk_ap", "vk_ap", bo=_BO3, V=[5, 9, 12], R2=[4700, 1e4, 2.2e4], v=[3, 3.3])
def _(bo, V, R2, v):
    ten = _BO[bo][0]; r = R2 * (V / v - 1)
    return {"de": (f"Cảm biến ra {V} V, nhưng chân đo của {ten} chỉ chịu tới 3.6 V. Dùng cầu chia áp với R2 = {g(R2, 'Ω')} từ chân xuống đất để chân còn {v} V.", f"A sensor outputs {V} V, but the sensing pin of the {ten} accepts at most 3.6 V. Use a divider with R2 = {g(R2, 'Ω')} from the pin to ground so the pin gets {v} V."),
            "hoi": [so("R1", r / 1e3, "kΩ"), so(("Dòng lấy từ cảm biến", "Current drawn from the sensor"), V / (r + R2) * 1e6, "µA"), so(("Điện áp cảm biến lớn nhất mà chân còn an toàn", "Highest sensor voltage that keeps the pin safe"), 3.6 * V / v, "V")],
            "goi": [("V_{pin} = V·R2/(R1 + R2).",) * 2, ("Tỉ số chia không đổi khi điện áp vào đổi.", "The division ratio does not depend on the input voltage.")],
            "giai": [(f"R1 = {g(R2, 'Ω')}·({V}/{v} − 1) = {g(r, 'Ω')}. I = {V}/{g(r + R2, 'Ω')} = {g(V / (r + R2), 'A')}.",) * 2, (f"3.6·{V}/{v} = {g(3.6 * V / v, 'V')}.",) * 2], "ts": {"bo": bo, "V": V, "R1": r, "R2": R2}}


@bai("vb_adc", "Từ số ADC ra điện trở cảm biến", "From an ADC count to a sensor resistance", VUA, "vk_adc", "vk_adc", bo=list(_BO), R=[5600, 8200, 1.5e4, 2.2e4, 4.7e4])
def _(bo, R):
    ten, vdd, _r, _k, _v, bit_, thang = _BO[bo]; v = vdd * 1e4 / (R + 1e4); n = math.floor(v / thang * 2 ** bit_); v2 = (n + 0.5) / 2 ** bit_ * thang
    return {"de": (f"Trên {ten}, cảm biến nối từ {vdd} V tới chân ADC, R2 = 10 kΩ từ chân xuống đất. ADC {bit_} bit, thang đo {thang} V, và trả về {n}.", f"On the {ten}, a sensor goes from {vdd} V to the ADC pin and R2 = 10 kΩ from the pin to ground. The {bit_}-bit ADC has a {thang} V range and returns {n}."),
            "hoi": [so(("Điện áp ở chân", "Pin voltage"), v2, "V"), so(("Điện trở cảm biến", "Sensor resistance"), 1e4 * (vdd / v2 - 1) / 1e3, "kΩ", 0.03), so(("Một nấc ADC ứng với", "One ADC step equals"), thang / 2 ** bit_ * 1e3, "mV")],
            "goi": [("V = n/2^{N}·V_{max}.",) * 2, ("Từ công thức cầu chia áp: R = R2·(V_DD/V − 1).", "From the divider formula: R = R2·(V_DD/V − 1).")],
            "giai": [(f"V = {n}/{2 ** bit_}·{thang} = {g(v2, 'V')}.",) * 2, (f"R = 10 kΩ·({vdd}/{g(v2)} − 1) = {g(1e4 * (vdd / v2 - 1), 'Ω')}. {thang} V/{2 ** bit_} = {g(thang / 2 ** bit_, 'V')}.",) * 2], "ts": {"bo": bo, "Rcb": R, "R2": 1e4}}


@bai("vb_pwm", "Tạo điện áp bằng PWM", "Make a voltage with PWM", VUA, "vk_pwm", "vk_pwm", bo=list(_BO), V=[0.8, 1, 1.5, 2, 2.5], f=[1000, 2000, 5000], R=[4700, 10000])
def _(bo, V, f, R):
    ten, vdd, *_x = _BO[bo]; D = V / vdd; C = vdd * D * (1 - D) / (f * R * 0.05)
    return {"de": (f"Một chân PWM của {ten} ({vdd} V) đi qua mạch lọc RC với R = {g(R, 'Ω')}. Bạn cần {V} V, tần số PWM {g(f, 'Hz')}, độ gợn không quá 50 mV. Bỏ qua điện trở của chân.", f"A PWM pin of the {ten} ({vdd} V) drives an RC filter with R = {g(R, 'Ω')}. You need {V} V at a PWM frequency of {g(f, 'Hz')} with at most 50 mV of ripple. Ignore the pin resistance."),
            "hoi": [so(("Phần thời gian ở mức 1", "Duty cycle"), 100 * D, "%"), so(("Giá trị cho analogWrite 8 bit (0–255)", "Value for an 8-bit analogWrite (0–255)"), 255 * D, "", 0.02), so(("Tụ C nhỏ nhất", "Smallest capacitor C"), C * 1e6, "µF")],
            "goi": [("V_{avg} = D·V_DD.",) * 2, ("ΔV ≈ V_DD·D·(1 − D)/(f·R·C).",) * 2],
            "giai": [(f"D = {V}/{vdd} = {g(100 * D)} %. 255·D = {g(255 * D)}.",) * 2, (f"C = {vdd}·{g(D)}·{g(1 - D)}/({f}·{R}·0.05) = {g(C, 'F')}.",) * 2], "ts": {"bo": bo, "D": D, "f": f, "R": R, "C": C}}


@bai("vb_role", "Chọn điện trở gốc để hút rơ-le", "Base resistor for a relay driver", VUA, "vk_role", "vk_role", bo=list(_BO), Rc=[70, 100, 125], bf=[80, 100, 200], k=[3, 4])
def _(bo, Rc, bf, k):
    ten, vdd, ro, *_x = _BO[bo]; ic = 5 / Rc; ib = k * ic / bf; r = (vdd - 0.7) / ib - ro
    return {"de": (f"{ten} ({vdd} V, điện trở chân {ro} Ω) bật rơ-le 5 V có cuộn dây {Rc} Ω qua transistor npn β = {bf}. Lấy V_BE = 0.7 V, V_CE khi bão hoà bằng 0, và cấp dòng gốc dư {k} lần.", f"The {ten} ({vdd} V, pin resistance {ro} Ω) switches a 5 V relay with a {Rc} Ω coil through an npn transistor with β = {bf}. Take V_BE = 0.7 V, a saturated V_CE of 0, and {k} times the minimum base current."),
            "hoi": [so(("Dòng cuộn dây", "Coil current"), ic * 1e3, "mA"), so(("Dòng gốc lấy từ chân", "Base current from the pin"), ib * 1e3, "mA"), so("R_B", r, "Ω", 0.03)],
            "goi": [("I_B = k·I_C/β.",) * 2, ("Điện trở của chân nằm nối tiếp với R_B.", "The pin resistance is in series with R_B.")],
            "giai": [(f"I_C = 5/{Rc} = {g(ic, 'A')}. I_B = {k}·{g(ic, 'A')}/{bf} = {g(ib, 'A')}.",) * 2, (f"R_B = {g(vdd - 0.7, 'V')}/{g(ib, 'A')} − {ro} = {g(r, 'Ω')}.",) * 2], "ts": {"bo": bo, "l": 1, "RB": r, "bf": bf, "Rc": Rc}}


@bai("vb_khoi", "Vì sao bo không chạy chương trình", "Why the board does not run the program", VUA, "vk_khoi", "vk_khoi", bo=["s3", "c3", "c5"], R=[4700, 1e4, 4.7e4, 1e5, 2.2e5, 4.7e5])
def _(bo, R):
    ten, chan = _BO[bo][0], {"s3": "GPIO0", "c3": "GPIO9", "c5": "GPIO28"}[bo]; v = 3.3 * R / (R + 45e3)
    return {"de": (f"Trên {ten}, bạn nối điện trở {g(R, 'Ω')} từ {chan} xuống đất. Trong chip có điện trở kéo lên 45 kΩ về 3.3 V. Chip đọc 1 khi trên 2.475 V và đọc 0 khi dưới 0.825 V. {chan} phải ở mức 1 lúc bật nguồn thì chương trình mới chạy.", f"On the {ten} you connect a {g(R, 'Ω')} resistor from {chan} to ground. The chip has a 45 kΩ pull-up to 3.3 V. It reads 1 above 2.475 V and 0 below 0.825 V. {chan} must be 1 at power-up for the program to run."),
            "hoi": [so((f"Điện áp ở {chan} lúc bật nguồn", f"Voltage at {chan} at power-up"), v, "V"), chon(("Bo sẽ thế nào?", "What does the board do?"), 0 if v >= 2.475 else 1 if v <= 0.825 else 2, ("Chạy chương trình", "Runs the program"), ("Vào chế độ nạp", "Enters download mode"), ("Lúc được lúc không", "Works only sometimes")), so(("Điện trở nhỏ nhất để chắc chắn chạy chương trình", "Smallest resistor that surely runs the program"), 135, "kΩ")],
            "goi": [("Hai điện trở tạo thành cầu chia áp từ 3.3 V.", "The two resistors form a divider from 3.3 V.")],
            "giai": [(f"V = 3.3·{g(R, 'Ω')}/({g(R, 'Ω')} + 45 kΩ) = {g(v, 'V')}.",) * 2, ("R ≥ 45 kΩ·2.475/0.825 = 135 kΩ.",) * 2], "ts": {"bo": bo, "R": R}}


BAI_TAP_THEO_BAI = {}
for _k, _b in BAI_TAP_IC.items():
    BAI_TAP_THEO_BAI.setdefault(_b["bai"], []).append(_k)
