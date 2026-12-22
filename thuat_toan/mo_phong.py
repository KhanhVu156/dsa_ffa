"""Mô phỏng từng dòng: chạy bài học dưới sys.settrace, ghi lại dòng mã đang chạy và giá trị các biến."""

import inspect
import reprlib
import sys
import time

from . import DANH_MUC, chay_thuat_toan
from .bai_giang import cac_ham, ma_nguon
from .hinh import BoVe, chi_so

SO_BUOC_TOI_DA = 1000
CHO_TOI_DA = 2                       # giây, khi hàm được chọn mãi chưa được gọi


class _DuBuoc(BaseException):
    """Dừng thuật toán khi đã ghi đủ bước (BaseException để `except Exception` trong bài không nuốt mất)."""


class _Viet(reprlib.Repr):
    def __init__(self):
        super().__init__()
        self.maxlist = self.maxtuple = self.maxdeque = self.maxset = self.maxdict = 16
        self.maxstring = self.maxother = self.maxlong = 60
        self.maxlevel = 4

    def repr_instance(self, x, level):
        if not type(x).__module__.startswith("thuat_toan."):
            s = super().repr_instance(x, level)
            return f"<{type(x).__name__}>" if " at 0x" in s else s
        ten = getattr(x, "__dict__", None) or getattr(x, "__slots__", ())
        gia_tri = ((t, getattr(x, t, None)) for t in ten)
        return f"{type(x).__name__}({', '.join(f'{t}={v!r}' for t, v in gia_tri if isinstance(v, (int, float, str)))})"


def _viet(x):
    s = _VIET.repr(x)
    return s if len(s) <= 200 else s[:199] + "…"


_VIET = _Viet()


def mo_phong(khoa, params, ham=None):
    """Trả về {"steps", "truncated", "index"}. Mỗi bước: line (dòng trong ma_nguon, từ 0; dòng này SẮP chạy),
    func, depth, frame (số hiệu lời gọi), vars (chỉ những biến mới hoặc vừa đổi so với bước trước
    của cùng frame; None là biến đã bị xoá), draw (hình của các biến vừa đổi, xem hinh.py), và ret khi hàm trả
    kết quả. index: biến nào làm chỉ số cho dãy nào.
    ham: chỉ ghi từ lúc hàm / lớp có tên này được gọi."""
    vung, dau = [], 0                    # (tệp, dòng đầu, dòng sau cuối, dòng hiển thị, tên)
    for o in cac_ham(DANH_MUC[khoa][4]):
        dong, so = inspect.getsourcelines(o)
        vung.append((inspect.getsourcefile(o), so, so + len(dong), dau, o.__name__))
        dau += len("".join(dong).rstrip().split("\n")) + 1
    buoc, ngan_xep, so_hieu, bien_cu, ve, khung = [], [], {}, {}, BoVe(), []
    han = time.monotonic() + CHO_TOI_DA

    def tim(code):
        # lambda, biểu thức sinh, thân lớp: chỉ là một phần của dòng đang chạy
        if code.co_name.startswith("<") or not code.co_flags & inspect.CO_OPTIMIZED:
            return None
        return next((v for v in vung if v[0] == code.co_filename and v[1] <= code.co_firstlineno < v[2]), None)

    def vao_ham(frame, su_kien, _):
        if not buoc and time.monotonic() > han:
            raise _DuBuoc
        v = tim(frame.f_code)
        if v is None or (ham and not ngan_xep and v[4] != ham):
            return None
        _, dau_tep, _, dau_hien, ten = v
        ten_ham = frame.f_code.co_name
        ten_ham = ten_ham if ten_ham == ten else f"{ten}.{ten_ham}"
        la_sinh = bool(frame.f_code.co_flags & inspect.CO_GENERATOR)
        so = so_hieu.setdefault(frame, len(so_hieu))
        ngan_xep.append(ten_ham)
        khung.append(frame)
        nem_loi = False

        def trong_ham(frame, su_kien, gia_tri):
            nonlocal nem_loi
            if su_kien == "exception":
                nem_loi = True
                return trong_ham
            if su_kien == "line" or not nem_loi:
                if len(buoc) >= SO_BUOC_TOI_DA:
                    raise _DuBuoc
                cu = bien_cu.get(so, {})
                gia_tri_bien = {t: x for t, x in frame.f_locals.items() if not callable(x) and not inspect.ismodule(x)}
                moi = bien_cu[so] = {t: _viet(x) for t, x in gia_tri_bien.items()}
                b = {"line": frame.f_lineno - dau_tep + dau_hien, "func": ten_ham, "depth": len(ngan_xep), "frame": so,
                     "vars": {t: moi.get(t) for t in {**cu, **moi} if cu.get(t) != moi.get(t)}}
                hinh = ve.buoc(so, gia_tri_bien, [f.f_locals for f in khung])
                if hinh:
                    b["draw"] = hinh
                if su_kien == "return":
                    b["ret"] = ("Kết thúc hàm" if gia_tri is None
                                else ("Sinh ra " if la_sinh else "Trả về ") + _viet(gia_tri))
                buoc.append(b)
            if su_kien == "line":
                nem_loi = False
            elif su_kien == "return":
                ngan_xep.pop()
                khung.pop()
            return trong_ham

        return trong_ham

    cu, cat = sys.gettrace(), False
    sys.settrace(vao_ham)                # chỉ tác động luồng hiện tại
    try:
        chay_thuat_toan(khoa, params)
    except _DuBuoc:
        cat = True
    finally:
        sys.settrace(cu)
    return {"steps": buoc, "truncated": cat, "index": chi_so(ma_nguon(DANH_MUC[khoa][4]))}
