"""CÁC MÔN CỦA TRANG: xếp chương, lộ trình vào từng môn, và tra tên với địa chỉ của mọi mục học được."""
from bai_doc import BAI_DOC, NHOM_DOC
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
MUC |= {k: (b["ten"], "Bài học", "bai_doc_trang", {"khoa": k}) for k, b in BAI_DOC.items()}
KHOA_TIENG_ANH = {"ta_" + k.replace("-", "_"): k for k in TIENG_ANH}
MUC |= {m: (TIENG_ANH[k]["ten_viet"], "Tiếng Anh", "bai_tieng_anh", {"khoa": k}) for m, k in KHOA_TIENG_ANH.items()}

_CHUONG_IC = [(ten, {k: (b["ten"], "", b["nguon"]) for k, b in ds.items()}) for ten, ds in CHUONG_IC.items()]
_DOC = {ma: [[(ten, {k: (b["ten"], "", " ".join(b["nguon"])) for k, b in ds.items()}) for ten, ds in chuong] for _, _, chuong in nhom] for ma, nhom in NHOM_DOC.items()}
_doc = {ma: sum(ds, []) for ma, ds in _DOC.items()}
CHUONG_TAT = _doc["co-ban"] + _doc["rust"] + CHUONG + _doc["phong-van"] + _doc["devops"] + _doc["an-ninh"] + _CHUONG_IC + _doc["nhung"] + _doc["tinyml"] + _doc["ky-su-ai"]                     # mọi chương, để lịch học chọn được cả chương điện tử

# mã (cũng là địa chỉ) -> (tên, mô tả, các chương, mã lộ trình)
MON = {
    "it": ("IT", them("Lập trình Python, C, C++, Rust, thuật toán, kiến trúc máy tính, SQL, Git, Docker, hệ điều hành và DevOps. Mỗi bài có mô phỏng từng bước chạy với dữ liệu của bạn.",
                      "Python, C, C++ and Rust programming, algorithms, computer architecture, SQL, Git, Docker, operating systems and DevOps. Every lesson has a step-by-step simulation that runs on your data."),
           _doc["co-ban"] + _doc["rust"] + [c for c in CHUONG if not c[0].startswith("Hacking")] + _doc["phong-van"] + _doc["devops"], ["nguoi-moi", "rust", "int1306", "phong-van", "lap-trinh-vien", "devops", "prompt-engineering"]),
    "an-ninh-mang": ("An ninh mạng", them("Linux, mạng, mật mã, lỗ hổng web, SIEM, ứng phó sự cố, đám mây và cách phòng thủ. Mọi cuộc tấn công ở đây chạy trên dữ liệu giả lập trong bộ nhớ, không chạm tới máy thật.",
                                          "Linux, networks, cryptography, web vulnerabilities, SIEM, incident response, the cloud and how to defend them. Every attack here runs on simulated data in memory and never touches a real machine."),
                     [c for c in CHUONG if c[0].startswith("Hacking")] + _doc["an-ninh"], ["ky-su-an-ninh", "an-toan-thong-tin"]),
    "electrical-engineering": ("Electrical Engineering", them("Nhập môn mạch điện, mạch số và Verilog, op-amp, mạch CMOS tương tự, transistor lưỡng cực, đáp ứng tần số và nhiễu. Mỗi bài là một mạch chạy được: đổi giá trị linh kiện, nhìn dòng điện và so với công thức.",
                                                              "Introductory circuits, digital circuits and Verilog, op amps, analog CMOS, bipolar transistors, frequency response and noise. Every lesson is a working circuit: change the component values, watch the current and compare with the formula."),
                               _CHUONG_IC, ["mach-dien", "vi-dieu-khien", "mach-so", "mach-tuong-tu", "vi-mach-cmos", "prompt-engineering"]),
    "lap-trinh-nhung": (them("Lập trình nhúng", "Embedded programming"), them("Từ điện tử cơ bản, ngôn ngữ C, Rust và thanh ghi vi điều khiển tới RTOS, bootloader, AUTOSAR, IoT và Linux nhúng. Mã C, Rust và Python trong bài sửa và chạy được ngay trên trang.",
                                                                                "From basic electronics, C, Rust and microcontroller registers to RTOS, bootloaders, AUTOSAR, IoT and embedded Linux. The C, Rust and Python code in the lessons can be edited and run on the page."),
                        _doc["nhung"], ["vi-dieu-khien", "lap-trinh-nhung", "rust-nhung"]),
    "tinyml": (them("TinyML", "TinyML"), them("Chạy mạng nơ-ron trên vi điều khiển vài trăm KB RAM: thu dữ liệu, huấn luyện, lượng tử hoá, triển khai và đo độ trễ, năng lượng.",
                                              "Run neural networks on microcontrollers with a few hundred KB of RAM: collect data, train, quantize, deploy, and measure latency and energy."),
               _doc["tinyml"], ["tinyml"]),
    "ky-su-ai": (them("Kỹ sư AI", "AI engineering"), them("Xây ứng dụng trên mô hình ngôn ngữ lớn: Transformer, prompt, RAG, công cụ, MCP, tác tử, tinh chỉnh, suy diễn, đánh giá, an toàn và chi phí. Mã Python trong bài chạy ngay trên trang với mô hình giả lập, không cần khoá API.",
                                                        "Build applications on large language models: Transformers, prompts, RAG, tools, MCP, agents, fine-tuning, inference, evals, safety and cost. The Python code in the lessons runs on the page with simulated models, no API key needed."),
                 _doc["ky-su-ai"], ["ky-su-ai", "prompt-engineering", "harness-engineering"]),
}
MON_CUA_BAI = {k: ma for ma, (_, _, chuong, _) in MON.items() for _, ds in chuong for k in ds}

# mã môn -> [(tên nhóm, số chương)]: gom các chương liền nhau để trang chủ, trang môn và danh mục bên trái đọc được trong một lần nhìn
def _nhom_doc(ma):
    return [(vi, en, len(chuong)) for vi, en, chuong in NHOM_DOC[ma]]


_NHOM = {"it": _nhom_doc("co-ban") + _nhom_doc("rust") + [("Nhập môn lập trình", "Introduction to programming", 4), ("Thuật toán và cấu trúc dữ liệu", "Algorithms and data structures", 8), ("Hệ thống và công cụ", "Systems and tools", 5)] + _nhom_doc("phong-van") + _nhom_doc("devops"),
         "an-ninh-mang": [("Tấn công và phòng thủ", "Attack and defense", 3)] + _nhom_doc("an-ninh"),
         "electrical-engineering": [("Nền tảng", "Foundations", 1), ("Vi điều khiển", "Microcontrollers", 1), ("Mạch số", "Digital circuits", 3), ("Mạch tương tự và vi mạch", "Analog circuits and ICs", 7)],
         "lap-trinh-nhung": _nhom_doc("nhung"), "tinyml": _nhom_doc("tinyml"), "ky-su-ai": _nhom_doc("ky-su-ai")}
NHOM = {}
for _ma, _ds in _NHOM.items():
    _con = iter(MON[_ma][2])
    NHOM[_ma] = [(them(vi, en), [next(_con) for _ in range(n)]) for vi, en, n in _ds]
    assert not list(_con), f"chương chưa vào nhóm nào: {_ma}"

# mô hình 2D các bộ phận máy tính (static/js/may_tinh.js): mã -> (tên, bài học gần nhất đứng trước)
BO_PHAN = {
    "bo_mach": (them("Bo mạch chủ", "Motherboard"), ["cb_may_tinh", "kt_hieu_nang", "kt_amdahl"]),
    "cpu": (them("CPU", "CPU"), ["kt_lc3", "kt_hop_ngu", "kt_mips", "kt_den_bao"]),
    "alu": (them("ALU", "ALU"), ["kt_bo_cong", "kt_bu_hai", "kt_nhan", "kt_float"]),
    "ram": (them("RAM", "RAM"), ["kt_bo_nho_ao", "ic_dram", "hdh_bang_trang"]),
    "cache": (them("Cache", "Cache"), ["kt_cache", "pv_mang"]),
    "duong_ong": (them("Đường ống trong CPU", "The CPU pipeline"), ["kt_duong_ong", "kt_du_doan"]),
    "o_dia": (them("Ổ đĩa", "Disk"), ["kt_raid", "hdh_dia", "hdh_inode"]),
    "ngat": (them("Ngắt và DMA", "Interrupts and DMA"), ["nh_arm_ngat", "nh_stm_dma"]),
}
BO_PHAN_CUA_BAI = {k: ma for ma, (_, ds) in BO_PHAN.items() for k in ds}


def ten_ngan(chu, goc):
    """Tên chương khi đứng trong nhóm của nó: bỏ phần đầu đã có ở tên nhóm ("Nhập môn · ", "Hacking · ")."""
    return chu.split(" · ", 1)[1] if goc.startswith(("Nhập môn · ", "Hacking · ")) else chu
