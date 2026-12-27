"""Khung ghi từng bước mã Python của người học, cho trang Xem thuật toán chạy. Trang gửi NGUON cho trình duyệt; mã người học chỉ chạy ở đó,
không bao giờ chạy trên máy chủ. NGUON = thuat_toan/hinh.py (biến thành hình) + thân tệp này từ dòng KHUNG trở xuống."""
import inspect
import io
import json
import reprlib
import sys
import traceback

from thuat_toan import hinh
from thuat_toan.hinh import BoVe, chi_so

# ===== KHUNG =====
SO_BUOC = 1000
TEN = "ma_cua_ban.py"
# những tên hay dùng cho nút của cây và danh sách liên kết: (giá trị), (trái), (phải), (tiếp)
_GT, _TRAI, _PHAI, _TIEP = ("gt", "gia_tri", "val", "value", "key", "data", "khoa"), ("trai", "left"), ("phai", "right"), ("tiep", "next", "sau")
_KE = {"ke", "adj", "graph", "do_thi"}


def _lay(x, ten):
    return next((getattr(x, t) for t in ten if hasattr(x, t)), None)


def _co(x, ten):
    return any(hasattr(x, t) for t in ten)


def _cua_ban(x):
    return type(x).__module__ == "__main__" and not isinstance(x, (type, BaseException))


def _nut_cua_ban(x):
    return _cua_ban(x) and _co(x, _GT) and (_co(x, _TRAI) and _co(x, _PHAI) or _co(x, _TIEP))


class VeCuaBan(BoVe):
    """Như BoVe nhưng nhận nút do người học tự đặt tên thuộc tính."""

    def _nut(self, goc):
        q, thay, ds = [x for x in goc if _nut_cua_ban(x)], set(), []
        while q and len(ds) < 31:
            u = q.pop(0)
            if id(u) in thay:
                continue
            thay.add(id(u))
            ds.append(u)
            q += [v for v in (_lay(u, _TRAI), _lay(u, _PHAI), _lay(u, _TIEP)) if _nut_cua_ban(v)]
        so = lambda v: self._so_hieu(v) if id(v) in thay else None
        if any(_co(u, _TRAI) for u in ds):
            return ["c", [[so(u), _o(_lay(u, _GT)), so(_lay(u, _TRAI)), so(_lay(u, _PHAI))] for u in ds]]
        return ["m", [[so(u), _o(_lay(u, _GT)), so(_lay(u, _TIEP))] for u in ds]]


class _Viet(reprlib.Repr):
    def __init__(self):
        super().__init__()
        self.maxlist = self.maxtuple = self.maxdeque = self.maxset = self.maxdict = 16
        self.maxstring = self.maxother = self.maxlong = 60
        self.maxlevel = 4

    def repr_instance(self, x, level):
        if _cua_ban(x):
            return f"{type(x).__name__}({', '.join(f'{t}={v!r}' for t, v in getattr(x, '__dict__', {}).items() if isinstance(v, (int, float, str)))})"
        s = super().repr_instance(x, level)
        return f"<{type(x).__name__}>" if " at 0x" in s else s


class _DuBuoc(BaseException):
    pass


class _RaCuaBan(io.StringIO):
    def write(self, s):
        if self.tell() + len(s) > 20_000:
            raise RuntimeError("output > 20000")
        return super().write(s)


def ghi(ma):
    """{"steps", "truncated", "index", "out", "error"}: cùng dạng với thuat_toan/mo_phong.py, thêm out là số ký tự đã in tới bước đó."""
    buoc, khung, so_hieu, bien_cu, ve, viet = [], [], {}, {}, VeCuaBan(), _Viet()
    ra, that, loi, cat = _RaCuaBan(), sys.stdout, "", False

    def ngan(x):
        s = viet.repr(x)
        return s if len(s) <= 200 else s[:199] + "…"

    def bien(f):
        return {t: x for t, x in f.f_locals.items()
                if not t.startswith(("_", ".")) and not callable(x) and not inspect.ismodule(x) and t not in ("input", "TEP", "MA")}

    def vao_ham(frame, su_kien, _):
        ma_ham, ten = frame.f_code, frame.f_code.co_name
        if ma_ham.co_filename != TEN or ten.startswith("<") and ten != "<module>" or ten != "<module>" and not ma_ham.co_flags & inspect.CO_OPTIMIZED:
            return None
        so = so_hieu.setdefault(frame, len(so_hieu))
        khung.append(frame)
        nem = False

        def trong_ham(frame, su_kien, gia_tri):
            nonlocal nem
            if su_kien == "exception":
                nem = True
                return trong_ham
            if su_kien == "line" or not nem:
                if len(buoc) >= SO_BUOC:
                    raise _DuBuoc
                cu, gt = bien_cu.get(so, {}), bien(frame)
                moi = bien_cu[so] = {t: ngan(x) for t, x in gt.items()}
                b = {"line": frame.f_lineno - 1, "func": ten, "depth": len(khung), "frame": so, "out": ra.tell(),
                     "vars": {t: moi.get(t) for t in {**cu, **moi} if cu.get(t) != moi.get(t)}}
                h = ve.buoc(so, gt, [bien(f) for f in khung])
                if h:
                    b["draw"] = h
                if su_kien == "return" and ten != "<module>":
                    b["ret"] = ngan(gia_tri)
                buoc.append(b)
            if su_kien == "line":
                nem = False
            elif su_kien == "return":
                khung.pop()
            return trong_ham

        return trong_ham

    try:
        lenh = compile(ma, TEN, "exec")
        sys.stdout = ra
        sys.settrace(vao_ham)
        exec(lenh, {"__name__": "__main__", "input": input})
    except (_DuBuoc, SystemExit) as e:
        cat = isinstance(e, _DuBuoc)
    except BaseException as e:
        vet = [t for t in traceback.extract_tb(e.__traceback__) if t.filename == TEN]
        dong = e.lineno if isinstance(e, SyntaxError) else vet[-1].lineno if vet else None
        loi = {"line": dong, "text": f"{type(e).__name__}: {e.msg if isinstance(e, SyntaxError) else e}"}
    finally:
        sys.settrace(None)
        sys.stdout = that
    try:
        chi = chi_so(ma)
    except (SyntaxError, ValueError, RecursionError):
        chi = {}
    return {"steps": buoc, "truncated": cat, "index": chi, "out": ra.getvalue(), "error": loi}


def _hinh_do_thi(ten, x, goc):
    """Danh sách kề của người học hay tên là adj, graph; hinh.py chỉ nhận tên ke."""
    return goc("ke" if ten in _KE else "canh" if ten == "edges" else ten, x)
# ===== HẾT KHUNG =====


_o = hinh._o
_THAN = inspect.getsource(sys.modules[__name__]).split("# ===== KHUNG =====\n")[1].split("# ===== HẾT KHUNG =====")[0]
NGUON = f"""{inspect.getsource(hinh)}
import inspect, io, json, reprlib, sys, traceback
{_THAN}
_la_nut, _cua_bai, _do_thi_goc = _nut_cua_ban, _cua_ban, _do_thi
_do_thi = lambda ten, x: _hinh_do_thi(ten, x, _do_thi_goc)
print(json.dumps(ghi(MA), ensure_ascii=False))
"""
