"""Rút gọn biến Python thành dữ liệu để trình duyệt vẽ mô hình 2D (static/js/mo_hinh.js).

["d", ô, độ dài]           dãy, hàng đợi, ngăn xếp, tập hợp
["s", xâu]                 xâu ký tự
["t", [[khoá, giá trị]]]   từ điển
["l", hàng]                bảng; ["l", 0, [[r, c, giá trị]]] là các ô vừa đổi so với bước trước
["g", n, [[u, v, trọng số]], có hướng]  đồ thị (có hướng = None: suy từ danh sách kề)
["p", [[r, c]]]            các ô trên lưới; ["p", 0, [[r, c]]] là các ô vừa thêm
["n", số hiệu]             con trỏ tới một nút của ["c", [[số hiệu, nhãn, trái, phải]]] hoặc ["m", [[số hiệu, nhãn, tiếp]]]
"""

import ast
import itertools
import math
from collections import deque

DAI, HANG, NUT, DINH = 40, 24, 31, 20
_DAY = (list, tuple, deque)
_TAP = (set, frozenset)


def _o(x):
    if x is None or isinstance(x, bool):
        return x
    if isinstance(x, int):
        return x if abs(x) < 10 ** 12 else f"{str(x)[:4]}…"
    if isinstance(x, float):
        return ("∞" if x > 0 else "−∞") if math.isinf(x) else None if math.isnan(x) else float(f"{x:.4g}")
    if isinstance(x, complex):
        return f"{x.real:.2g}{x.imag:+.2g}i"
    if isinstance(x, str):
        return x if len(x) <= 12 else x[:11] + "…"
    if isinstance(x, _DAY + _TAP):
        s = ", ".join("" if v is None else str(v) for v in map(_o, itertools.islice(x, 5)))
        return s if len(x) <= 5 and len(s) <= 18 else s[:17] + "…"
    return type(x).__name__


def _dinh_ke(v):
    v = v[0] if isinstance(v, tuple) and v else v
    return v if type(v) is int else -1


def _do_thi(ten, x):
    """Danh sách kề ("ke", "ke_ts") hoặc danh sách cạnh ("canh", "canh_co_huong")."""
    if ten in ("ke", "ke_ts") and isinstance(x, list) and 1 < len(x) <= DINH and all(isinstance(h, _DAY + _TAP) for h in x):
        canh = [[u, _dinh_ke(v), _o(v[1]) if isinstance(v, tuple) and len(v) == 2 else None] for u, h in enumerate(x) for v in h]
        if canh and all(0 <= v < len(x) for _, v, _ in canh):
            return ["g", len(x), canh, None]
    if ten in ("canh", "canh_co_huong") and isinstance(x, _DAY) and x and all(isinstance(c, _DAY) and len(c) in (2, 3) and _dinh_ke(tuple(c)) >= 0 and type(c[1]) is int and c[1] >= 0 for c in x):
        n = 1 + max(max(c[0], c[1]) for c in x)
        if n <= DINH:
            return ["g", n, [[c[0], c[1], _o(c[2]) if len(c) == 3 else None] for c in x], ten != "canh"]
    return None


def _hinh(ten, x):
    if isinstance(x, str):
        return ["s", x[:DAI]] if len(x) > 1 else None
    if isinstance(x, dict):
        return ["t", [[_o(k), _o(v)] for k, v in itertools.islice(x.items(), 20)]] if x else None
    if ten in ("da_xet", "diem") and isinstance(x, (*_DAY, *_TAP)) and x and all(isinstance(o, tuple) and len(o) == 2 for o in itertools.islice(x, 3)):
        return ["p", [list(o) for o in itertools.islice(x, 400)]]
    if isinstance(x, _TAP):
        x = sorted(x, key=lambda v: (str(type(v)), v) if isinstance(v, (int, float, str, tuple)) else (str(type(v)), 0))
    if not isinstance(x, _DAY):
        return None
    g = _do_thi(ten, x)
    if g:
        return g
    dau = list(itertools.islice(x, DAI))
    if dau and all(isinstance(h, dict) for h in dau):
        dau = [list(h.values()) for h in dau]
    if len(dau) >= 9 and math.isqrt(len(dau)) ** 2 == len(dau) and all(h in ("X", "O", " ") for h in dau):
        k = math.isqrt(len(dau))
        dau = [dau[i:i + k] for i in range(0, len(dau), k)]
    if ten in ("ban_do", "luoi") and all(isinstance(h, str) for h in dau):
        dau = [list(h) for h in dau]
    if dau and isinstance(x, (list, tuple)) and all(isinstance(h, (list, deque)) for h in dau):
        return ["l", [[_o(v) for v in itertools.islice(h, HANG)] for h in dau[:HANG]]]
    return ["d", [_o(v) for v in dau], len(x)]


def _la_nut(x):
    return hasattr(x, "trai") and hasattr(x, "gt") or hasattr(x, "tiep") and hasattr(x, "gia_tri")


def _cua_bai(x):
    return type(x).__module__.startswith("thuat_toan.") and not isinstance(x, (type, BaseException))


class BoVe:
    """Ghi hình của từng bước, chỉ trả về phần đổi so với bước trước của cùng lời gọi."""

    def __init__(self):
        self.cu, self.so, self.giu = {}, {}, []

    def _so_hieu(self, nut):
        if id(nut) not in self.so:
            self.so[id(nut)] = len(self.so)
            self.giu.append(nut)             # giữ tham chiếu để id() không bị dùng lại
        return self.so[id(nut)]

    def _nut(self, goc):
        """Các nút tới được từ goc, theo chiều rộng, tối đa NUT nút."""
        q, thay, ds, cay = deque(goc), set(), [], True
        while q and len(ds) < NUT:
            u = q.popleft()
            if u is None or id(u) in thay:
                continue
            thay.add(id(u))
            ds.append(u)
            cay = hasattr(u, "gt")
            q.extend((u.trai, u.phai) if cay else (u.tiep,))
        so = lambda v: self._so_hieu(v) if id(v) in thay else None
        if cay:
            return ["c", [[so(u), _o(u.gt), so(u.trai), so(u.phai)] for u in ds]]
        return ["m", [[so(u), _o(u.gia_tri), so(u.tiep)] for u in ds]]

    def buoc(self, so_goi, bien, cac_khung):
        """bien: biến của lời gọi hiện tại. cac_khung: biến của mọi lời gọi đang chờ, để vẽ trọn cây từ gốc."""
        moi, co_nut = {}, False
        for ten, x in bien.items():
            if _la_nut(x):
                moi[ten], co_nut = ["n", self._so_hieu(x)], True
            elif _cua_bai(x):
                for t in getattr(x, "__dict__", ()):
                    v = getattr(x, t)
                    if _la_nut(v):
                        moi[f"{ten}.{t}"], co_nut = ["n", self._so_hieu(v)], True
                    else:
                        moi[f"{ten}.{t}"] = _hinh(t, v)
            else:
                moi[ten] = _hinh(ten, x)
        if co_nut:
            moi["*"] = self._nut([v for k in cac_khung for x in k.values()
                                  for v in ([x] if _la_nut(x) else vars(x).values() if _cua_bai(x) and hasattr(x, "__dict__") else ()) if _la_nut(v)])
        moi = {t: h for t, h in moi.items() if h}
        cu = self.cu.get(so_goi, {})
        self.cu[so_goi] = moi
        return {t: _khac(cu.get(t), moi.get(t)) for t in {**cu, **moi} if cu.get(t) != moi.get(t)}


def _khac(cu, moi):
    if cu and moi and cu[0] == moi[0] == "l" and [*map(len, cu[1])] == [*map(len, moi[1])]:
        o = [[r, c, v] for r, h in enumerate(moi[1]) for c, v in enumerate(h) if v != cu[1][r][c]]
        if len(o) * 3 < sum(map(len, moi[1])):
            return ["l", 0, o]
    if cu and moi and cu[0] == moi[0] == "p" and moi[1][:len(cu[1])] == cu[1]:
        return ["p", 0, moi[1][len(cu[1]):]]
    return moi


def chi_so(ma):
    """Biến nào làm chỉ số cho dãy nào: a[i][j - 1] → {"a": [["i"], ["j"]]}."""
    kq = {}
    for n in ast.walk(ast.parse(ma)):
        if not isinstance(n, ast.Subscript):
            continue
        chieu, goc = [], n
        while isinstance(goc, ast.Subscript):
            chieu.insert(0, goc.slice)
            goc = goc.value
        ten = goc.id if isinstance(goc, ast.Name) else ast.unparse(goc) if isinstance(goc, ast.Attribute) else None
        if ten is None or len(chieu) > 2:
            continue
        o = kq.setdefault(ten, [[], []])
        for d, bt in enumerate(chieu):
            trong = {x for s in ast.walk(bt) if isinstance(s, (ast.Subscript, ast.Call)) for x in ast.walk(s)}
            for x in ast.walk(bt):
                if isinstance(x, ast.Name) and x not in trong and x.id not in o[d]:
                    o[d].append(x.id)
    return kq
