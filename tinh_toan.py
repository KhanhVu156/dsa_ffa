"""Chạy phần tính toán trong các tiến trình con để một yêu cầu nặng không làm đứng cả web.

- Mỗi việc có trần CPU và bộ nhớ; vượt trần thì người dùng nhận thông báo lỗi, tiến trình con làm việc tiếp.
- Hàng đợi đầy thì từ chối ngay (503) thay vì để mọi người cùng chờ.
- Nhiều người mở cùng một dữ liệu một lúc thì chỉ tính một lần.
- Mỗi địa chỉ IP có một thùng "giây CPU" tự đầy lại theo thời gian (429 khi cạn).
"""
import gzip
import json
import multiprocessing
import os
import signal
import threading
import time
from concurrent.futures import ProcessPoolExecutor, TimeoutError as ChoQuaLau
from concurrent.futures.process import BrokenProcessPool

from logic import do_hieu_qua, liet_ke_cat_nhanh
from thuat_toan import DANH_MUC, chay_thuat_toan
from thuat_toan.dich import dich, dich_sau
from thuat_toan.kiem_tra import kiem_tra
from thuat_toan.mo_phong import mo_phong

BAT = True                                      # False: chạy thẳng, không giới hạn (bộ kiểm thử)
SO_TIEN_TRINH = int(os.environ.get("SO_TIEN_TRINH", 2))
HAN_CPU = float(os.environ.get("HAN_CPU", 3))   # giây CPU cho một việc
RAM_MB = int(os.environ.get("RAM_MB", 384))     # bộ nhớ ảo tối đa của một tiến trình con
HANG_DOI = 48                                   # số việc đang chạy + đang chờ, phải nhỏ hơn số luồng trong gunicorn.conf.py
CHO_TOI_DA = 20                                 # giây chờ kết quả, tính cả lúc xếp hàng
SO_DONG = 500                                   # số dòng kết quả gửi về trình duyệt

THUNG = 60                                      # giây CPU một IP được dùng dồn một lúc
DAY_LAI = 0.5                                   # giây CPU được trả lại sau mỗi giây
GIA_YEU_CAU = 0.02                              # giá của một yêu cầu bất kỳ, kể cả khi đã có trong bộ nhớ đệm


class QuaTai(Exception):
    """Máy chủ hết chỗ (503) hoặc IP này gửi quá nhiều (429)."""
    def __init__(self, ma):
        super().__init__(ma)
        self.ma = ma


class _HetGio(BaseException):
    """BaseException để `except Exception` trong thuật toán không nuốt mất."""


# ---------- Các việc chạy trong tiến trình con ----------
def chay_bai(khoa, tham_so, lang):
    """Kết quả của một bài; danh sách dài bị cắt còn SO_DONG dòng, số dòng thật nằm ở so_dong / so_hang."""
    kq = chay_thuat_toan(khoa, dict(tham_so))
    if kq.get("ket_qua"):
        kq["so_dong"], kq["ket_qua"] = len(kq["ket_qua"]), kq["ket_qua"][:SO_DONG]
    if kq.get("bang"):
        kq["bang"] = {**kq["bang"], "so_hang": len(kq["bang"]["hang"]), "hang": kq["bang"]["hang"][:SO_DONG]}
    return dich_sau(kq, lang)


def mo_phong_nen(khoa, tham_so, ham, lang):
    """Các bước mô phỏng dưới dạng JSON đã nén: nhỏ hơn khoảng 15 lần khi gửi và khi lưu đệm."""
    kq = mo_phong(khoa, dict(tham_so), ham)
    for b in kq["steps"]:                       # chỉ dịch lời dẫn; giá trị các biến giữ nguyên
        if "ret" in b:
            b["ret"] = dich(b["ret"], lang)
    return gzip.compress(json.dumps(kq, ensure_ascii=False, separators=(",", ":")).encode(), 6)


def kiem_tra_bai(khoa, seed, lang):
    dat, seed, kq = kiem_tra(khoa, seed)
    return {"all_passed": dat, "seed": seed, "results": dich_sau(kq, lang)}


def chinh_hop_rang_buoc(n, k):
    rang_buoc = {"not_first": 1, "not_adjacent": (2, 3)}
    return liet_ke_cat_nhanh(n, k, rang_buoc)[0], do_hieu_qua(n, k, rang_buoc)


# ---------- Tiến trình con ----------
def _khoi_tao():
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    if hasattr(signal, "SIGPROF"):              # Windows không có: chỉ mất hai trần dưới đây
        import resource
        signal.signal(signal.SIGPROF, _bao_het_gio)
        resource.setrlimit(resource.RLIMIT_AS, (RAM_MB * 2 ** 20,) * 2)


def _bao_het_gio(*_):
    raise _HetGio


def _lam(ham, doi_so):
    """Trả về (kết quả, thông báo lỗi, giây CPU đã dùng)."""
    bat_dau, hen = time.process_time(), getattr(signal, "ITIMER_PROF", None)
    kq = loi = None
    try:
        if hen is not None:
            signal.setitimer(hen, HAN_CPU)
        kq = ham(*doi_so)
    except _HetGio:
        loi = "Dữ liệu này cần quá nhiều thời gian tính toán. Hãy nhập dữ liệu nhỏ hơn."
    except (MemoryError, RecursionError):
        loi = "Dữ liệu này cần quá nhiều bộ nhớ. Hãy nhập dữ liệu nhỏ hơn."
    except ValueError as e:
        loi = str(e)
    finally:
        if hen is not None:
            signal.setitimer(hen, 0)
    return kq, loi, time.process_time() - bat_dau


_khoa = threading.Lock()
_nhom = None
_dang_lam = {}                                  # (hàm, đối số) -> Future


def _gui(viec):
    global _nhom
    with _khoa:
        if viec in _dang_lam:
            return _dang_lam[viec]
        if len(_dang_lam) >= HANG_DOI:
            raise QuaTai(503)
        for _ in range(2):
            if _nhom is None:
                # forkserver: tiến trình con không sao chép các luồng và khoá của máy chủ web
                cach = "forkserver" if "forkserver" in multiprocessing.get_all_start_methods() else "spawn"
                ngu_canh = multiprocessing.get_context(cach)
                if cach == "forkserver":
                    ngu_canh.set_forkserver_preload(["tinh_toan"])
                _nhom = ProcessPoolExecutor(SO_TIEN_TRINH, ngu_canh, _khoi_tao)
            try:
                tuong_lai = _nhom.submit(_lam, *viec)
                break
            except BrokenProcessPool:           # tiến trình con bị hệ điều hành dừng: dựng nhóm mới
                _nhom = None
        else:
            raise QuaTai(503)
        _dang_lam[viec] = tuong_lai
    tuong_lai.add_done_callback(lambda _: _dang_lam.pop(viec, None))
    return tuong_lai


def khoi_dong():
    """Dựng sẵn các tiến trình con để người đầu tiên không phải chờ."""
    for i in range(SO_TIEN_TRINH):
        _gui((_khoi_dong_xong, (i,)))


def _khoi_dong_xong(_):
    time.sleep(0.2)                             # giữ tiến trình này bận để việc sau dựng tiến trình khác


# ---------- Thùng giây CPU của từng IP ----------
_thung = {}                                     # ip -> [số giây còn lại, lần cập nhật cuối]


def tru(ip, gia):
    """Trừ `gia` giây CPU của ip (âm là trả lại). Ném QuaTai(429) nếu không còn đủ."""
    with _khoa:
        nay = time.monotonic()
        if len(_thung) > 10_000:                # quên các IP đã đầy thùng trở lại
            for k in [k for k, (con, luc) in _thung.items() if con + (nay - luc) * DAY_LAI >= THUNG]:
                del _thung[k]
        con, luc = _thung.get(ip, (THUNG, nay))
        con = min(THUNG, con + (nay - luc) * DAY_LAI)
        if gia > 0 and con < gia:
            _thung[ip] = [con, nay]
            raise QuaTai(429)
        _thung[ip] = [min(THUNG, con - gia), nay]


def tinh(ip, ham, *doi_so):
    """Chạy ham(*doi_so) trong tiến trình con. Lỗi do dữ liệu nhập là ValueError; máy chủ quá tải là QuaTai."""
    if not BAT:
        return ham(*doi_so)
    tru(ip, HAN_CPU)                            # tạm giữ mức cao nhất, tính xong trả lại phần thừa
    dung = HAN_CPU
    try:
        kq, loi, dung = _gui((ham, doi_so)).result(CHO_TOI_DA)
    except QuaTai:
        dung = 0
        raise
    except (ChoQuaLau, BrokenProcessPool):
        raise QuaTai(503) from None
    finally:
        tru(ip, min(dung, HAN_CPU) - HAN_CPU)
    if loi:
        raise ValueError(loi)
    return kq
