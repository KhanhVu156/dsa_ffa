"""Hàm tiện ích dùng chung: đọc và kiểm tra tham số từ form / query string."""

import re


def so_nguyen(params, ten, mac_dinh, nho_nhat, lon_nhat):
    """Đọc tham số nguyên, kiểm tra nằm trong [nho_nhat, lon_nhat]."""
    try:
        v = int(str(params.get(ten, mac_dinh)).strip())
    except (TypeError, ValueError):
        raise ValueError(f"Tham số {ten} phải là số nguyên.")
    if v < nho_nhat or v > lon_nhat:
        raise ValueError(f"Tham số {ten} phải nằm trong khoảng [{nho_nhat}, {lon_nhat}].")
    return v


def day_so(params, ten, mac_dinh, toi_da=200, kieu=int, toi_thieu=0):
    """Đọc dãy số cách nhau bởi dấu cách hoặc dấu phẩy, ví dụ '6 1 7 5'."""
    raw = str(params.get(ten, mac_dinh)).strip()
    phan = [t for t in re.split(r"[\s,;]+", raw) if t]
    try:
        ds = [kieu(t) for t in phan]
    except ValueError:
        raise ValueError(f"Tham số {ten} phải là dãy số, ví dụ: {mac_dinh}")
    if len(ds) > toi_da:
        raise ValueError(f"Dãy {ten} có tối đa {toi_da} phần tử.")
    if len(ds) < toi_thieu:
        raise ValueError(f"Dãy {ten} cần ít nhất {toi_thieu} phần tử.")
    return ds


def chuoi(params, ten, mac_dinh, toi_da=500):
    """Đọc tham số dạng chuỗi, giới hạn độ dài."""
    s = str(params.get(ten, mac_dinh))
    if len(s) > toi_da:
        raise ValueError(f"Chuỗi {ten} dài tối đa {toi_da} ký tự.")
    return s


def canh(params, ten, mac_dinh, co_trong_so=False, toi_da=200):
    """Đọc danh sách cạnh 'u-v' hoặc 'u-v:w', cách nhau bởi dấu phẩy / xuống dòng.
    Trả về list (u, v) hoặc (u, v, w); u, v là số nguyên không âm."""
    raw = str(params.get(ten, mac_dinh))
    ket_qua = []
    for t in re.split(r"[,;\n]+", raw):
        t = t.strip()
        if not t:
            continue
        m = re.fullmatch(r"(\d+)\s*-\s*(\d+)(?:\s*:\s*(-?\d+))?", t)
        if not m or (co_trong_so and m.group(3) is None):
            mau = "0-1:4, 1-2:3" if co_trong_so else "0-1, 1-2"
            raise ValueError(f"Cạnh '{t}' sai định dạng. Ví dụ: {mau}")
        u, v = int(m.group(1)), int(m.group(2))
        ket_qua.append((u, v, int(m.group(3))) if co_trong_so else (u, v))
    if len(ket_qua) > toi_da:
        raise ValueError(f"Tối đa {toi_da} cạnh.")
    return ket_qua
