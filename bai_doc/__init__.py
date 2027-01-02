"""BÀI ĐỌC: lập trình cơ bản, lập trình nhúng, TinyML, kỹ sư AI, khoa học máy tính cho phỏng vấn. Mỗi chương một tệp .txt trong thư mục này.
Cú pháp (bản Anh đứng sau |||; không có ||| thì hai thứ tiếng dùng chung):
  # khoá | tên | tên tiếng Anh | mã nguồn ở nguon.py, cách nhau dấu cách | mục nguồn đã phủ (xem phu.py)
  ## tiêu đề      . đoạn văn      - gạch đầu dòng      ! hay nhầm      | ô | ô (dòng đầu là đầu bảng)      > khoá các bài liên quan
  ```c chay … ```  mã chạy được trong trang (c, cpp, py, rs); không có chữ chay thì chỉ để đọc; ```ra … ``` là kết quả của khối ngay trước
  ? câu hỏi, rồi + đáp án đúng, ~ đáp án sai, = lời giải thích
Trong câu: `mã`, **đậm**, x_{dưới}, x^{trên}."""
import re
from pathlib import Path

from markupsafe import Markup, escape

from thuat_toan.dich import them

from . import mach
from .nguon import NGUON

_DUOI, _TREN = re.compile(r"_\{([^{}]+)\}"), re.compile(r"\^\{([^{}]+)\}")
_DAM = re.compile(r"\*\*(.+?)\*\*")


def _doi(s):
    vi, _, en = (o.strip() for o in s.partition("|||"))
    return vi, en or vi


def _o(s):
    return [c.strip().replace("¦", "|") for c in s.split("|")]


def _doc(tep):
    bai, ma, cau = {}, None, None
    for so, dong in enumerate(Path(__file__).with_name(tep).read_text(encoding="utf-8").splitlines(), 1):
        if ma is not None:                               # đang trong khối mã
            if dong == "```":
                if ma["nn"] == "ra":
                    khoi[-1][1]["ra"] = "\n".join(ma["dong"])
                else:
                    khoi.append(("ma", {"nn": ma["nn"], "chay": ma["chay"], "ma": "\n".join(ma["dong"]) + "\n", "ra": None}))
                ma = None
            else:
                ma["dong"].append(dong)
            continue
        if not dong.strip():
            continue
        if dong.startswith("```"):
            nn, _, chay = dong[3:].partition(" ")
            ma = {"nn": nn, "chay": chay == "chay", "dong": []}
        elif dong.startswith("# "):
            khoa, ten, en, nguon, phu = (o.strip() for o in dong[2:].split("|"))
            assert khoa not in bai and all(n in NGUON for n in nguon.split()), f"{tep}:{so} {khoa} {nguon}"
            khoi, cau = [], None
            b = bai[khoa] = {"ten": them(ten, en), "nguon": nguon.split(), "phu": phu.split(), "khoi": khoi, "hoi": [], "lien_quan": []}
        elif dong.startswith("## "):
            khoi.append(("h", _doi(dong[3:])))
        else:
            dau, chu = dong[0], dong[1:].strip()
            if dau in ".!":
                khoi.append(({".": "p", "!": "sai"}[dau], _doi(chu)))
            elif dau == "-":
                if not khoi or khoi[-1][0] != "ds":
                    khoi.append(("ds", []))
                khoi[-1][1].append(_doi(chu))
            elif dau == "|":
                vi, _, en = chu.partition("|||")
                hang = (_o(vi), _o(en or vi))
                if not khoi or khoi[-1][0] != "bang" or len(hang[0]) != len(khoi[-1][1][0][0]):      # số cột đổi: bảng khác
                    khoi.append(("bang", []))
                khoi[-1][1].append(hang)
            elif dau == ">":
                b["lien_quan"] += chu.split()
            elif dau == "?":
                cau = {"hoi": _doi(chu), "dap": [], "giai": None}
                b["hoi"].append(cau)
            elif dau in "+~":
                cau["dap"].append((dau == "+", _doi(chu)))
            elif dau == "=":
                cau["giai"] = _doi(chu)
            else:
                raise ValueError(f"{tep}:{so} không hiểu dòng: {dong[:60]}")
    return bai


def van(s):
    """`mã`, **đậm**, chỉ số dưới và số mũ -> HTML; phần trong `mã` giữ nguyên."""
    ra = []
    for i, doan in enumerate(str(s).split("`")):
        doan = str(escape(doan))
        ra.append(f'<code class="ma-chu">{doan}</code>' if i % 2 else _TREN.sub(r"<sup>\1</sup>", _DUOI.sub(r"<sub>\1</sub>", _DAM.sub(r"<strong>\1</strong>", doan))))
    return Markup("".join(ra))


def _chuong(*ds):
    return [(them(vi, en), _doc(tep)) for vi, en, tep in ds if Path(__file__).with_name(tep).exists()]


# mã -> [(tên nhóm, tên nhóm tiếng Anh, [(tên chương, {khoá: bài})])]; mon.py đặt từng mã vào môn của nó
NHOM_DOC = {
    "co-ban": [("Bắt đầu từ con số 0", "Start from zero", _chuong(
        ("Máy tính và chương trình đầu tiên", "The computer and your first program", "cb_dau_tien.txt"),
        ("Biến, phép tính và rẽ nhánh", "Variables, operations and branching", "cb_bien.txt"),
        ("Vòng lặp, hàm và dữ liệu", "Loops, functions and data", "cb_ham.txt"),
        ("Làm việc như một lập trình viên", "Working like a programmer", "cb_nghe.txt")))],
    "rust": [("Lập trình Rust", "Rust programming", _chuong(
        ("Rust từ đầu", "Rust from the start", "rs_co_ban.txt"),
        ("Rust thực dụng", "Practical Rust", "rs_nang_cao.txt")))],
    "phong-van": [("Khoa học máy tính và phỏng vấn", "Computer science and interviews", _chuong(
        ("Phân tích thuật toán và cấu trúc dữ liệu", "Algorithm analysis and data structures", "pv_ctdl.txt"),
        ("Cây, đồ thị và chủ đề nâng cao", "Trees, graphs and advanced topics", "pv_nang_cao.txt"),
        ("Hệ thống, mạng và thiết kế lớn", "Systems, networks and large-scale design", "pv_he_thong.txt"),
        ("Đi phỏng vấn và đi làm", "Interviewing and working", "pv_phong_van.txt")))],
    "devops": [("DevOps từ nền móng tới vận hành", "DevOps from foundations to operations", _chuong(
        ("DevOps: nền móng Linux, Bash, mạng, SSH", "DevOps: Linux, Bash, networking and SSH foundations", "do_nen.txt"),
        ("DevOps: từ Git tới triển khai", "DevOps: from Git to deployment", "do_giao_hang.txt"),
        ("DevOps: container và Kubernetes", "DevOps: containers and Kubernetes", "do_k8s.txt"),
        ("DevOps: vận hành, giám sát, bảo mật", "DevOps: operations, monitoring, security", "do_van_hanh.txt")))],
    "nhung": [
        ("Nền tảng cho người làm nhúng", "Embedded foundations", _chuong(
            ("Bắt đầu với hệ thống nhúng", "Getting started with embedded systems", "nh_bat_dau.txt"),
            ("Điện tử cho người làm nhúng", "Electronics for embedded work", "nh_dien_tu.txt"),
            ("Cảm biến và cơ cấu chấp hành", "Sensors and actuators", "nh_cam_bien.txt"))),
        ("Ngôn ngữ C cho nhúng", "C for embedded", _chuong(
            ("C cho nhúng: kiểu, bit và bộ nhớ", "Embedded C: types, bits and memory", "nh_c1.txt"),
            ("C cho nhúng: kỹ thuật nâng cao", "Embedded C: advanced techniques", "nh_c2.txt"),
            ("C++ cho người làm nhúng", "C++ for embedded developers", "nh_cpp.txt"),
            ("Cấu trúc dữ liệu trong phần mềm nhúng", "Data structures in embedded software", "nh_ctdl.txt"))),
        ("Rust cho nhúng", "Embedded Rust", _chuong(
            ("Rust trên vi điều khiển", "Rust on microcontrollers", "nh_rust.txt"))),
        ("Vi điều khiển", "Microcontrollers", _chuong(
            ("8051 và AVR", "8051 and AVR", "nh_8051.txt"),
            ("Lõi ARM Cortex-M", "The ARM Cortex-M core", "nh_arm.txt"),
            ("Ngoại vi STM32 bằng thanh ghi", "STM32 peripherals through registers", "nh_stm32.txt"),
            ("Giao thức truyền thông", "Communication protocols", "nh_giao_thuc.txt"),
            ("MicroPython trên Pico và ESP", "MicroPython on Pico and ESP", "nh_mpy.txt"))),
        ("Công cụ và khởi động", "Tools and boot", _chuong(
            ("Biên dịch, liên kết và công cụ dựng", "Compiling, linking and build tools", "nh_build.txt"),
            ("Bootloader và cập nhật firmware", "Bootloaders and firmware updates", "nh_boot.txt"),
            ("Bash, Python và Git cho nhúng", "Bash, Python and Git for embedded", "nh_bash.txt"),
            ("Gỡ lỗi, kiểm thử và mô phỏng", "Debugging, testing and simulation", "nh_debug.txt"))),
        ("RTOS và hệ thống an toàn", "RTOS and safe systems", _chuong(
            ("Hệ điều hành thời gian thực", "Real-time operating systems", "nh_rtos.txt"),
            ("An toàn chức năng và AUTOSAR", "Functional safety and AUTOSAR", "nh_autosar.txt"),
            ("Internet vạn vật", "Internet of Things", "nh_iot.txt"))),
        ("Linux nhúng", "Embedded Linux", _chuong(
            ("Nhân Linux", "The Linux kernel", "nh_kernel.txt"),
            ("Viết driver", "Writing drivers", "nh_driver.txt"),
            ("Đồ hoạ, âm thanh và video", "Graphics, audio and video", "nh_media.txt"),
            ("Yocto và phỏng vấn nhúng", "Yocto and embedded interviews", "nh_yocto.txt"))),
    ],
    "tinyml": [
        ("Nền tảng TinyML", "TinyML foundations", _chuong(
            ("Học máy trên thiết bị nhỏ", "Machine learning on tiny devices", "ml_co_ban.txt"),
            ("Dự án TinyML từ đầu tới cuối", "TinyML projects end to end", "ml_du_an.txt"))),
        ("Tối ưu và lý thuyết", "Optimization and theory", _chuong(
            ("Lượng tử hoá mạng nơ-ron", "Quantizing neural networks", "ml_luong_tu.txt"),
            ("Tối ưu độ trễ, năng lượng và kích thước", "Optimizing latency, energy and size", "ml_toi_uu.txt"),
            ("Học máy trên thiết bị phổ thông", "Machine learning on commodity devices", "ml_ly_thuyet.txt"))),
    ],
    "an-ninh": [
        ("Kỹ sư an ninh mạng: 12 chặng", "Cybersecurity engineer: 12 stages", _chuong(
            ("Nền tảng: Linux, mạng, Python, GitHub, hệ điều hành", "Foundations: Linux, networks, Python, GitHub, operating systems", "sc_nen.txt"),
            ("Bảo mật web và kiểm thử xâm nhập", "Web security and penetration testing", "sc_web.txt"),
            ("SIEM, ứng phó sự cố và tự động hoá", "SIEM, incident response and automation", "sc_giam_sat.txt"),
            ("Đám mây và bảo mật production", "Cloud and production security", "sc_san_xuat.txt"))),
    ],
    "ky-su-ai": [
        ("Hiểu mô hình ngôn ngữ lớn", "Understanding large language models", _chuong(
            ("Transformer, token và cửa sổ ngữ cảnh", "Transformers, tokens and context windows", "ai_nen_tang.txt"),
            ("Ngữ cảnh, prompt và đầu ra có cấu trúc", "Context, prompts and structured outputs", "ai_ngu_canh.txt"))),
        ("Xây ứng dụng", "Building applications", _chuong(
            ("RAG và tìm kiếm", "RAG and search", "ai_rag.txt"),
            ("Công cụ, MCP và tác tử", "Tools, MCP and agents", "ai_tac_tu.txt"))),
        ("Prompt engineering chuyên sâu", "Prompt engineering in depth", _chuong(
            ("Nền tảng prompt engineering", "Prompt engineering foundations", "pe_nen.txt"),
            ("Prompt cho lập trình viên", "Prompting for programmers", "pe_coder.txt"),
            ("Prompt cho người thiết kế vi mạch", "Prompting for chip designers", "pe_vi_mach.txt"))),
        ("Harness engineering", "Harness engineering", _chuong(
            ("Vòng lặp, công cụ, bản đồ và cảm biến", "The loop, tools, the map and sensors", "ha_nen.txt"),
            ("Quyền hạn, việc dài, đánh giá và đo đạc", "Permissions, long work, judging and measuring", "ha_nang_cao.txt"))),
        ("Huấn luyện và nén mô hình", "Training and compressing models", _chuong(
            ("Tinh chỉnh, căn chỉnh và lượng tử hoá", "Fine-tuning, alignment and quantization", "ai_huan_luyen.txt"))),
        ("Đưa vào vận hành", "Going to production", _chuong(
            ("Suy diễn và phục vụ", "Inference and serving", "ai_phuc_vu.txt"),
            ("Đánh giá, an toàn, giám sát và chi phí", "Evals, safety, monitoring and cost", "ai_van_hanh.txt"))),
    ],
}
BAI_DOC = {k: b for nhom in NHOM_DOC.values() for _, _, chuong in nhom for _, ds in chuong for k, b in ds.items()}
MACH = mach.doc()                                           # mạch và mã Arduino mô phỏng kèm mỗi bài nhúng
