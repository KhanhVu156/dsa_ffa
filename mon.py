"""CÁC MÔN CỦA TRANG: xếp chương, lộ trình vào từng môn, và tra tên với địa chỉ của mọi mục học được."""
from mach_ic import BAI_IC, BAI_TAP_IC, CHUONG_IC
from thuat_toan import CHUONG, DANH_MUC
from thuat_toan.bai_tap import BAI_TAP
from thuat_toan.ctf import CTF
from thuat_toan.dich import them
from thuat_toan.lo_trinh import LO_TRINH  # noqa: F401
from tieng_anh_ky_su import BAI as TIENG_ANH

TEN_TRANG = "IT - Electrical Engineering FFA"

# khoá -> (tên, loại, endpoint, tham số của url_for)
MUC = {k: (v[0], "Bài học", "thuat_toan_khac", {"algo": k}) for k, v in DANH_MUC.items()}
MUC |= {k: (b["ten"], "Bài tập", "trang_bai_tap", {"khoa": k}) for k, b in BAI_TAP.items()}
MUC |= {k: (b["ten"], "CTF", "trang_ctf", {"khoa": k}) for k, b in CTF.items()}
MUC |= {k: (b["ten"], "Bài học", "bai_ic", {"khoa": k}) for k, b in BAI_IC.items()}
MUC |= {k: (b["ten"], "Bài tập", "bai_tap_ic", {"khoa": k}) for k, b in BAI_TAP_IC.items()}
KHOA_TIENG_ANH = {"ta_" + k.replace("-", "_"): k for k in TIENG_ANH}
MUC |= {m: (TIENG_ANH[k]["ten_viet"], "Tiếng Anh", "bai_tieng_anh", {"khoa": k}) for m, k in KHOA_TIENG_ANH.items()}

_CHUONG_IC = [(ten, {k: (b["ten"], "", b["nguon"]) for k, b in ds.items()}) for ten, ds in CHUONG_IC.items()]
CHUONG_TAT = CHUONG + _CHUONG_IC                     # mọi chương, để lịch học chọn được cả chương điện tử

# mã (cũng là địa chỉ) -> (tên, mô tả, các chương, mã lộ trình)
MON = {
    "it": ("IT", them("Lập trình Python, C, C++, thuật toán, kiến trúc máy tính, SQL, Git, Docker và hệ điều hành. Mỗi bài có mô phỏng từng bước chạy với dữ liệu của bạn.",
                      "Python, C and C++ programming, algorithms, computer architecture, SQL, Git, Docker and operating systems. Every lesson has a step-by-step simulation that runs on your data."),
           [c for c in CHUONG if not c[0].startswith("Hacking")], ["nguoi-moi", "int1306", "phong-van", "lap-trinh-vien"]),
    "an-ninh-mang": ("An ninh mạng", them("Linux, mạng, mật mã, lỗ hổng web và cách phòng thủ. Mọi cuộc tấn công ở đây chạy trên dữ liệu giả lập trong bộ nhớ, không chạm tới máy thật.",
                                          "Linux, networks, cryptography, web vulnerabilities and how to defend against them. Every attack here runs on simulated data in memory and never touches a real machine."),
                     [c for c in CHUONG if c[0].startswith("Hacking")], ["an-toan-thong-tin"]),
    "electrical-engineering": ("Electrical Engineering", them("Nhập môn mạch điện, mạch số và Verilog, op-amp, mạch CMOS tương tự, transistor lưỡng cực, đáp ứng tần số và nhiễu. Mỗi bài là một mạch chạy được: đổi giá trị linh kiện, nhìn dòng điện và so với công thức.",
                                                              "Introductory circuits, digital circuits and Verilog, op amps, analog CMOS, bipolar transistors, frequency response and noise. Every lesson is a working circuit: change the component values, watch the current and compare with the formula."),
                               _CHUONG_IC, ["mach-dien", "mach-so", "mach-tuong-tu", "vi-mach-cmos"]),
}
MON_CUA_BAI = {k: ma for ma, (_, _, chuong, _) in MON.items() for _, ds in chuong for k in ds}

# mã môn -> [(tên nhóm, số chương)]: gom các chương liền nhau để trang chủ, trang môn và danh mục bên trái đọc được trong một lần nhìn
_NHOM = {"it": [("Nhập môn lập trình", "Introduction to programming", 4), ("Thuật toán và cấu trúc dữ liệu", "Algorithms and data structures", 8), ("Hệ thống và công cụ", "Systems and tools", 5)],
         "an-ninh-mang": [("Tấn công và phòng thủ", "Attack and defense", 3)],
         "electrical-engineering": [("Nền tảng", "Foundations", 1), ("Vi điều khiển", "Microcontrollers", 1), ("Mạch số", "Digital circuits", 3), ("Mạch tương tự và vi mạch", "Analog circuits and ICs", 7)]}
NHOM = {}
for _ma, _ds in _NHOM.items():
    _con = iter(MON[_ma][2])
    NHOM[_ma] = [(them(vi, en), [next(_con) for _ in range(n)]) for vi, en, n in _ds]
    assert not list(_con), f"chương chưa vào nhóm nào: {_ma}"


def ten_ngan(chu, goc):
    """Tên chương khi đứng trong nhóm của nó: bỏ phần đầu đã có ở tên nhóm ("Nhập môn · ", "Hacking · ")."""
    return chu.split(" · ", 1)[1] if goc.startswith(("Nhập môn · ", "Hacking · ")) else chu
