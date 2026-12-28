"""TÌM BÀI HỌC, BÀI TẬP VÀ TRANG: gõ có dấu hay không dấu, tiếng Việt hay tiếng Anh đều ra; gõ sai một hai chữ thì thử từ gần giống."""
import re
import unicodedata
from difflib import get_close_matches

from mach_ic import BAI_IC, BAI_TAP_IC
from mon import CHUONG_TAT, KHOA_TIENG_ANH, MUC
from thuat_toan.bai_giang import BAI_GIANG
from thuat_toan.bai_tap import BAI_TAP
from thuat_toan.ctf import CTF
from thuat_toan.dich import dich, them
from thuat_toan.lo_trinh import LO_TRINH

DAI_NHAT = 80
# (tên, loại, endpoint, tham số, từ khoá thêm): những trang không phải bài học
TRANG = [(them(vi, en), them("Trang", "Page"), trang, {}, khoa) for vi, en, trang, khoa in (
    ("Bài tập lập trình", "Programming exercises", "danh_sach_bai_tap", "luyen tap code practice embedded nhung security bao mat dsp sdr fpga rtos"),
    ("Thử thách CTF", "CTF challenges", "danh_sach_ctf", "hacking an ninh mang security"),
    ("Tiếng Anh cho kĩ sư", "English for engineers", "danh_sach_tieng_anh", "tu vung vocabulary"),
    ("Lộ trình học", "Learning paths", "danh_sach_lo_trinh", "roadmap"),
    ("Hướng dẫn cài đặt IDE và môi trường", "IDE and environment setup guide", "cai_dat", "vs code vscode python gcc msys2 stm32 esp-idf install windows ubuntu macos"),
    ("Trình biên dịch", "Compiler", "trinh_bien_dich", "online compiler run code chay ma python c c++ sql"),
    ("Xem thuật toán chạy", "Algorithm visualizer", "xem_thuat_toan", "visualizer mo phong tung buoc trace debug"),
    ("Bên trong máy tính", "Inside a computer", "mo_hinh_may_tinh", "mo hinh 2d cpu alu ram cache pipeline duong ong o dia ssd hdd ngat interrupt dma bo mach chu motherboard kien truc may tinh architecture"),
    ("Bản đồ kiến thức", "Knowledge map", "ban_do", "mind map mindmap so do tu duy tong quan obsidian"),
    ("Dựng mạch điện", "Circuit builder", "dung_mach", "circuit simulator mo phong ve mach linh kien noi day arduino uno stm32 blue pill esp32 vi dieu khien microcontroller micropython oscilloscope dao dong ky osilloscope virtual terminal uart fft logic lcd oled servo sensor cam bien sdr fpga"),
    ("Tài liệu tham khảo", "References", "tai_lieu", "sach book pdf nguon"))]
TRANG += [(ten, "Lộ trình", "trang_lo_trinh", {"ma": ma}, "") for ma, (ten, _, _) in LO_TRINH.items()]


def bo_dau(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).replace("đ", "d").replace("Đ", "d").lower()


def _tu(s):
    return re.findall(r"[^\W_]+[+#]*", bo_dau(s))


def _dung():
    chuong = {k: ten for ten, dm in CHUONG_TAT for k in dm}
    hoc = {k: b["bai"] for ds in (BAI_TAP, CTF, BAI_TAP_IC) for k, b in ds.items() if b.get("bai")}
    for khoa, (ten, loai, trang, tham) in MUC.items():
        cha = hoc.get(khoa)                              # bài học mà bài tập này gắn vào
        o = chuong.get(cha or khoa) or ("Tiếng Anh cho kĩ sư" if khoa in KHOA_TIENG_ANH else "")
        than = BAI_GIANG[khoa][0] if khoa in BAI_GIANG else " ".join(BAI_IC[khoa]["y"]) if khoa in BAI_IC else ""
        yield ten, loai, trang, tham, o, f"{o} {dich(o, 'en')} {MUC[cha][0]} {dich(MUC[cha][0], 'en')}" if cha else f"{o} {dich(o, 'en')}", f"{than} {dich(than, 'en')}"
    for ten, loai, trang, tham, them_tu in TRANG:
        yield ten, loai, trang, tham, "", them_tu, ""


def _muc_luc():
    """(phần để hiện, tên vi, tên en, các từ của tên, của chương và bài gốc, của lời giảng)"""
    return [((ten, loai, trang, tham, o), bo_dau(ten), bo_dau(dich(ten, "en")), set(_tu(f"{ten} {dich(ten, 'en')}")), set(_tu(phu)), set(_tu(than)))
            for ten, loai, trang, tham, o, phu, than in _dung()]


MUC_LUC = _muc_luc()
TU_VUNG = {t for m in MUC_LUC for t in m[3] | m[4] if len(t) > 3}


def _diem(q, tu, m):
    _, vi, en, ten, phu, than = m
    tong = 0
    for t in tu:
        dai = len(t) > 1                                 # một chữ cái (ngôn ngữ C) phải trùng cả từ
        d = 9 if t in ten else 6 if dai and any(x.startswith(t) for x in ten) else 3 if t in phu or dai and any(x.startswith(t) for x in phu) else 1 if t in than else 0
        if not d:
            return 0
        tong += d
    ca = max(30 if q == s else 15 if s.startswith(q) else 8 if q in s else 0 for s in (vi, en))
    return tong + ca + (m[0][1] != "Bài tập")           # cùng điểm thì bài học đứng trước bài tập


def tim(q):
    """Các mục hợp nhất đứng trước: [(tên, loại, endpoint, tham số, chương)]."""
    q = " ".join(bo_dau(q[:DAI_NHAT]).split())
    tu = _tu(q)
    if not tu:
        return []
    def lay(tu, q):
        kq = [(-d, i) for i, m in enumerate(MUC_LUC) if (d := _diem(q, tu, m))]
        return [MUC_LUC[i][0] for _, i in sorted(kq)]
    if kq := lay(tu, q):
        return kq
    gan = [t if len(t) < 4 or t in TU_VUNG else next(iter(get_close_matches(t, TU_VUNG, 1, 0.75)), t) for t in tu]
    return lay(gan, " ".join(gan)) if gan != tu else []
