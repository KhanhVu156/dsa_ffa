"""
Thư viện thuật toán bổ sung cho ứng dụng DT035.

Mỗi module ứng với một chương của Giáo trình CTDL&GT INT1306 (GT), bổ sung
thêm từ Algorithms Notes for Professionals (AN); phần nhập môn theo
Learn Python The Hard Way (LP), Python Crash Course (PC), Serious Python (SP), Learn C the Hard Way (LC),
A Tour of C++ (TC) và Effective Modern C++ (EM); kiến trúc máy tính theo Patterson & Hennessy (PH) và Patt & Patel (PP);
phần Hacking theo CEH v13 (EH) và các chuẩn 2025–2026 của OWASP, NIST, IETF (OW, OA, NI, NQ, RF). Mỗi module khai báo DANH_MUC:
    khoá -> (tên hiển thị, nhóm, nguồn, [(tham số, nhãn, mặc định)], hàm chạy)
Hàm chạy nhận dict tham số (chuỗi) và trả về dict kết quả với các khoá:
    so_luong, cong_thuc, ket_qua, và tuỳ chọn ghi_chu, bang, luoi.
"""

import importlib
import sys

sys.set_int_max_str_digits(40_000)      # 1000^10000 có 30 001 chữ số; mặc định của Python chỉ cho in 4 300

# (tên chương hiển thị, tên module) theo thứ tự trong giáo trình
_CAC_CHUONG = [
    ("Nhập môn · Lập trình với Python", "ch0_python"),
    ("Nhập môn · Python nâng cao", "ch0_python_nc"),
    ("Nhập môn · Lập trình cơ bản với C", "ch0_nhap_mon"),
    ("Nhập môn · C++ hiện đại", "ch0_cpp"),
    ("Chương 1 · Thuật toán cơ bản", "ch1_co_ban"),
    ("Chương 2 · Sắp xếp và tìm kiếm", "ch2_sap_xep"),
    ("Chương 3 · Liệt kê, quay lui, nhánh cận", "ch3_liet_ke"),
    ("Chương 4 · Các mô hình thuật toán", "ch4_mo_hinh"),
    ("Chương 5 · Danh sách, ngăn xếp, hàng đợi", "ch5_cau_truc"),
    ("Chương 6 · Đồ thị", "ch6_do_thi"),
    ("Chương 7 · Cây", "ch7_cay"),
    ("Bổ sung · Algorithms Notes", "an_bo_sung"),
    ("Kiến trúc máy tính", "kien_truc"),
    ("Cơ sở dữ liệu và SQL", "csdl"),
    ("Git", "git_co_ban"),
    ("Docker", "docker_co_ban"),
    ("Hệ điều hành", "he_dieu_hanh"),
    ("Hacking · Linux, mạng và bảo mật", "hacking"),
    ("Hacking · Tấn công và phòng thủ theo CEH", "hacking_ceh"),
    ("Hacking · Rủi ro và chuẩn mới 2025–2026", "hacking_moi"),
]

CHUONG = []        # [(tên chương, {khoá: mục})]
DANH_MUC = {}      # khoá -> mục (gộp mọi chương)

for _ten, _mod in _CAC_CHUONG:
    try:
        _m = importlib.import_module(f".{_mod}", __name__)
    except ModuleNotFoundError as _e:
        if _e.name != f"{__name__}.{_mod}":
            raise
        continue
    CHUONG.append((_ten, _m.DANH_MUC))
    for _k, _v in _m.DANH_MUC.items():
        if _k in DANH_MUC:
            raise RuntimeError(f"Trùng khoá thuật toán: {_k}")
        DANH_MUC[_k] = _v


def chay_thuat_toan(khoa, params):
    """Chạy thuật toán theo khoá. Ném ValueError nếu khoá hoặc tham số sai."""
    if khoa not in DANH_MUC:
        raise ValueError(f"Không có thuật toán '{khoa}'.")
    return DANH_MUC[khoa][4](params)
