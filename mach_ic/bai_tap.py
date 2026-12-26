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


BAI_TAP_THEO_BAI = {}
for _k, _b in BAI_TAP_IC.items():
    BAI_TAP_THEO_BAI.setdefault(_b["bai"], []).append(_k)
