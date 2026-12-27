"""VI MẠCH (IC): bài học đọc từ các tệp .txt (mỗi tệp một chương); bài tập tính toán ở bai_tap.py; cảnh mô phỏng ở static/js/mach_bai.js.
Cú pháp tệp bài: `# khoá | tên | tên tiếng Anh | nguồn`, rồi mỗi dòng mở đầu bằng . (ý chính) = (công thức | chú thích | chú thích Anh)
* (ví dụ số) > (thử trong mô phỏng) ! (sai lầm hay gặp); bản Anh đứng sau |||. Chỉ số dưới viết V_GS hoặc f_{x}, số mũ ^{x}."""
import re
from pathlib import Path

from markupsafe import Markup, escape

from thuat_toan.dich import them

_LOAI = {".": "y", "=": "cong_thuc", "*": "vi_du", ">": "thu", "!": "sai"}
# chỉ số dưới bằng tiếng Việt trong công thức
_NHAN = {"ra": "out", "vào": "in", "ra1": "out1", "ra2": "out2", "kín": "closed", "kích": "trig", "tệ nhất": "worst", "đọc": "read", "đo": "meas", "đỉnh": "peak", "lên": "rise", "xuống": "fall", "tốt nhất": "opt"}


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
            ct_en = re.sub(r"(?<=\d),(?=\d)", ".", re.sub(r"(?<=_\{)[^{}]+", lambda m: "".join(_NHAN.get(c, c) for c in re.split("(,)", m[0])), ct))
            if ct_en != ct:
                them(ct, ct_en)
            b["cong_thuc"].append((ct, them(vi, en)))
        else:
            b[_LOAI[dau]].append(them(*(o.strip() for o in chu.split("|||"))))
    return bai


# tên chương -> {khoá: bài}
CHUONG_IC = {them("Nhập môn mạch điện", "Introduction to electric circuits"): _doc("nhap_mon.txt"),
             them("Vi điều khiển", "Microcontrollers"): _doc("vi_dieu_khien.txt"),
             them("Mạch số", "Digital circuits"): _doc("so.txt"),
             them("Mạch số thực tế: định thời, bộ nhớ, ADC", "Digital circuits in practice: timing, memory, ADCs"): _doc("so_thuc.txt"),
             them("Verilog và khối số thông dụng", "Verilog and common digital blocks"): _doc("verilog.txt"),
             them("Op-amp và mạch tương tự", "Op amps and analog circuits"): _doc("tuong_tu.txt"),
             them("Mạch CMOS tương tự", "Analog CMOS circuits"): _doc("cmos.txt"),
             them("Đáp ứng tần số, hồi tiếp và nhiễu", "Frequency response, feedback and noise"): _doc("tan_so.txt"),
             them("Op-amp nhiều tầng và mạch vi sai đầy đủ", "Multistage and fully differential op amps"): _doc("op_amp.txt"),
             them("Transistor lưỡng cực", "Bipolar transistors"): _doc("luong_cuc.txt"),
             them("Dao động, PLL và tụ chuyển mạch", "Oscillators, PLLs and switched capacitors"): _doc("dao_dong.txt"),
             them("Linh kiện thật và chủ đề nâng cao", "Real devices and advanced topics"): _doc("nang_cao.txt")}
BAI_IC = {k: b for ds in CHUONG_IC.values() for k, b in ds.items()}
# công thức có chữ Việt trong chính nó
for _vi, _en in (("số chữ của một nhóm = 4 − log₂(số ô)", "literals in a group = 4 − log₂(cells)"), ("t ≈ n · t_nhớ", "t ≈ n · t_carry"), ("số trạng thái = 2n", "number of states = 2n"), ("số tổ hợp = 2^{n}", "combinations = 2^{n}"),
                 ("vo = vi khi vi > 0; vo = 0 khi vi < 0", "vo = vi for vi > 0; vo = 0 for vi < 0"), ("sụt áp hiệu dụng = V_D/a", "effective drop = V_D/a"),
                 ("sai số = −R_th/(R_th + R_m)", "error = −R_th/(R_th + R_m)"), ("vọt lố = e^{−πζ/√(1 − ζ²)}", "overshoot = e^{−πζ/√(1 − ζ²)}"),
                 ("R_{tđ} = R1 + R_b", "R_{eq} = R1 + R_b"),
                 ("V_{chân} = V_DD − I·R_o", "V_{pin} = V_DD − I·R_o"), ("I = V_DD/R_{kéo}", "I = V_DD/R_{pull}"), ("V_{chân} = V·R2/(R1 + R2)", "V_{pin} = V·R2/(R1 + R2)"), ("R_{nguồn} = R1 ∥ R2", "R_{source} = R1 ∥ R2"),
                 ("V = V_DD·R2/(R_{cb} + R2)", "V = V_DD·R2/(R_{sensor} + R2)"), ("n = V/V_{thang}·2^{N}", "n = V/V_{range}·2^{N}"), ("R_{cb} = R2·(V_DD/V − 1)", "R_{sensor} = R2·(V_DD/V − 1)"), ("V_{tb} = D·V_DD", "V_{avg} = D·V_DD"),
                 ("I_{cuộn} = V_{cuộn}/R_{cuộn}", "I_{coil} = V_{coil}/R_{coil}"), ("β·I_B > I_{cuộn}", "β·I_B > I_{coil}"), ("V = V_DD·R/(R + R_{kéo})", "V = V_DD·R/(R + R_{pull})"), ("R_{min} = R_{kéo}·V_IH/(V_DD − V_IH)", "R_{min} = R_{pull}·V_IH/(V_DD − V_IH)")):
    them(_vi, _en)

_DUOI = re.compile(r"(?<=[A-Za-zβγΔτλμωθΦ′)\]|])_(?:\{([^{}]+)\}|(\d+|[^\W\d_²³]+\d*))")
_TREN = re.compile(r"\^\{([^{}]+)\}")


def chi_so(s):
    """V_GS -> V<sub>GS</sub>, 2^{k} -> 2<sup>k</sup>"""
    s = _DUOI.sub(lambda m: f"<sub>{m[1] or m[2]}</sub>", str(escape(s)))
    return Markup(_TREN.sub(r"<sup>\1</sup>", s))


from .bai_tap import BAI_TAP_IC, BAI_TAP_THEO_BAI, cham, de_bai  # noqa: E402,F401
