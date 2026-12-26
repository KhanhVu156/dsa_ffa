"""VI MẠCH (IC): bài học đọc từ các tệp .txt (mỗi tệp một chương); bài tập tính toán ở bai_tap.py; cảnh mô phỏng ở static/js/mach_bai.js.
Cú pháp tệp bài: `# khoá | tên | tên tiếng Anh | nguồn`, rồi mỗi dòng mở đầu bằng . (ý chính) = (công thức | chú thích | chú thích Anh)
* (ví dụ số) > (thử trong mô phỏng) ! (sai lầm hay gặp); bản Anh đứng sau |||. Chỉ số dưới viết V_GS hoặc f_{x}, số mũ ^{x}."""
import re
from pathlib import Path

from markupsafe import Markup, escape

from thuat_toan.dich import them

_LOAI = {".": "y", "=": "cong_thuc", "*": "vi_du", ">": "thu", "!": "sai"}


def _doc(tep):
    bai = {}
    for dong in Path(__file__).with_name(tep).read_text(encoding="utf-8").splitlines():
        if not dong.strip():
            continue
        dau, chu = dong[0], dong[1:].strip()
        if dau == "#":
            khoa, ten, en, nguon = (o.strip() for o in chu.split("|"))
            b = bai[khoa] = {"ten": them(ten, en), "nguon": nguon, **{v: [] for v in _LOAI.values()}}
        elif dau == "=":
            ct, vi, en = (o.strip() for o in chu.rsplit(" | ", 2))
            b["cong_thuc"].append((ct, them(vi, en)))
        else:
            b[_LOAI[dau]].append(them(*(o.strip() for o in chu.split("|||"))))
    return bai


# tên chương -> {khoá: bài}
CHUONG_IC = {them("Mạch số", "Digital circuits"): _doc("so.txt"),
             them("Mạch số thực tế: định thời, bộ nhớ, ADC", "Digital circuits in practice: timing, memory, ADCs"): _doc("so_thuc.txt"),
             them("Op-amp và mạch tương tự", "Op amps and analog circuits"): _doc("tuong_tu.txt"),
             them("Mạch CMOS tương tự", "Analog CMOS circuits"): _doc("cmos.txt"),
             them("Transistor lưỡng cực", "Bipolar transistors"): _doc("luong_cuc.txt"),
             them("Dao động, PLL và tụ chuyển mạch", "Oscillators, PLLs and switched capacitors"): _doc("dao_dong.txt")}
BAI_IC = {k: b for ds in CHUONG_IC.values() for k, b in ds.items()}
# công thức có chữ Việt trong chính nó
for _vi, _en in (("số chữ của một nhóm = 4 − log₂(số ô)", "literals in a group = 4 − log₂(cells)"), ("t ≈ n · t_nhớ", "t ≈ n · t_carry"), ("số trạng thái = 2n", "number of states = 2n"),
                 ("vo = vi khi vi > 0; vo = 0 khi vi < 0", "vo = vi for vi > 0; vo = 0 for vi < 0"), ("sụt áp hiệu dụng = V_D/a", "effective drop = V_D/a")):
    them(_vi, _en)

_DUOI = re.compile(r"(?<=[A-Za-zβγΔλμωθΦ′)\]|])_(?:\{([^{}]+)\}|(\d+|[^\W\d_]+\d*))")
_TREN = re.compile(r"\^\{([^{}]+)\}")


def chi_so(s):
    """V_GS -> V<sub>GS</sub>, 2^{k} -> 2<sup>k</sup>"""
    s = _DUOI.sub(lambda m: f"<sub>{m[1] or m[2]}</sub>", str(escape(s)))
    return Markup(_TREN.sub(r"<sup>\1</sup>", s))


from .bai_tap import BAI_TAP_IC, BAI_TAP_THEO_BAI, cham, de_bai  # noqa: E402,F401
