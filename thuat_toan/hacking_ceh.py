"""
HACKING — TẤN CÔNG VÀ PHÒNG THỦ THEO CEH
[EH: Certified Ethical Hacker v13, các Module 1–20]

Như hacking.py: mọi thứ chạy trên dữ liệu trong bộ nhớ, không hàm nào mở kết nối, đọc tệp hay chạy lệnh của máy chủ.
Mỗi bài dạy một kỹ thuật qua dấu vết nó để lại và cách chặn. Module 9, 13, 16 đã có bài trong hacking.py.
"""

import hashlib
import hmac
import re

from ._chung import so_nguyen, chuoi
from .hacking import _cac_dong, _cot, _ip, _so, luy_thua_du


# ==============================================================================
# DÒ XÉT
# ==============================================================================

def chuoi_tan_cong(su_kien):
    """su_kien: [(giây, máy, giai đoạn 1–7)]. Mỗi máy: số giai đoạn tăng dần dài nhất theo thời gian."""
    tot = {}                            # tot[máy][g]: dãy dài nhất kết thúc ở giai đoạn g
    for _luc, may, g in sorted(su_kien):
        d = tot.setdefault(may, [0] * 8)
        d[g] = max(d[g], max(d[:g]) + 1)
    return {may: max(d) for may, d in tot.items()}


def lan_vet_thu(nhan):
    """nhan: [(giây, từ, bởi)], dòng mới nhất ở trên. Trả về (số dòng tin được, máy gửi cuối cùng tin được)."""
    tin = 1                             # dòng trên cùng do máy chủ của ta ghi
    while tin < len(nhan):
        luc, _tu, boi = nhan[tin]
        if boi != nhan[tin - 1][1] or luc > nhan[tin - 1][0]:
            break                       # không nối tiếp hoặc giờ chạy ngược: từ đây trở xuống có thể bịa
        tin += 1
    return tin, nhan[tin - 1][1]


HE = [("Linux", 64, 5840), ("FreeBSD", 64, 65535), ("Windows", 128, 65535), ("OpenBSD", 255, 16384),
      ("Cisco", 255, 4128), ("Solaris", 255, 8760), ("AIX", 255, 16384)]


def doan_he(ttl, cua_so):
    """TTL giảm 1 qua mỗi bộ định tuyến, nên TTL gốc là mốc gần nhất phía trên. Trả về (các hệ, số chặng)."""
    goc = min(m for m in (64, 128, 255) if m >= ttl)
    cung_ttl = [ten for ten, t, _ in HE if t == goc]
    khop = [ten for ten, t, w in HE if t == goc and w == cua_so]
    return khop or cung_ttl, goc - ttl


def kieu_goi(co):
    """Kiểu quét ứng với các cờ TCP của một gói dò."""
    return {"": "NULL", "F": "FIN", "FPU": "Xmas", "AF": "Maimon", "S": "SYN", "A": "ACK"}.get("".join(sorted(co)), "kiểu khác")


def soat_quet(goi, nguong):
    """goi: [(IP nguồn, cổng, cờ)]. Một nguồn chạm nhiều cổng khác nhau bằng cùng một kiểu gói là đang quét."""
    cong = {}
    for nguon, c, co in goi:
        cong.setdefault((nguon, kieu_goi(co)), set()).add(c)
    return [(nguon, kieu, len(ds)) for (nguon, kieu), ds in cong.items() if len(ds) >= nguong]


def so_ip(ip):
    a, b, c, d = map(int, ip.split("."))
    return a << 24 | b << 16 | c << 8 | d


NOI_BO = [("0.0.0.0", 8), ("10.0.0.0", 8), ("127.0.0.0", 8), ("169.254.0.0", 16), ("172.16.0.0", 12), ("192.168.0.0", 16)]


def la_noi_bo(ip):
    """IP riêng, loopback hoặc link-local: người ngoài không được chạm tới."""
    return any(so_ip(ip) >> (32 - k) == so_ip(mang) >> (32 - k) for mang, k in NOI_BO)


def chuyen_vung(vung, khach, cho_phep):
    """Yêu cầu AXFR: chép cả vùng DNS. Chỉ máy chủ phụ trong danh sách mới được, người khác nhận None."""
    if cho_phep and khach not in cho_phep:
        return None
    return vung                         # danh sách rỗng nghĩa là ai xin cũng cho: lỗi cấu hình


def ban_ghi_lo(vung):
    """Các tên lộ địa chỉ trong mạng nội bộ."""
    return [ten for ten, ip in vung if la_noi_bo(ip)]


# ==============================================================================
# LỖ HỔNG VÀ HỆ THỐNG
# ==============================================================================

DIEM = {"AV": {"N": .85, "A": .62, "L": .55, "P": .2}, "AC": {"L": .77, "H": .44}, "UI": {"N": .85, "R": .62},
        "PR": {"N": .85, "L": .62, "H": .27}, "PR_C": {"N": .85, "L": .68, "H": .5}, "CIA": {"H": .56, "L": .22, "N": 0}}


def lam_tron_len(x):
    """Lên một chữ số thập phân, tính bằng số nguyên để 4.02 không bị thành 4.1 vì sai số."""
    n = round(x * 100000)
    return n / 100000 if n % 10000 == 0 else (n // 10000 + 1) / 10


def cvss(v):
    """Điểm cơ bản CVSS 3.1. v: {"AV": "N", "AC": "L", "PR": ..., "UI": ..., "S": "U" hoặc "C", "C": ..., "I": ..., "A": ...}."""
    lan = v["S"] == "C"                 # hại lan sang thành phần khác
    mat = 1
    for x in "CIA":
        mat *= 1 - DIEM["CIA"][v[x]]
    iss = 1 - mat
    tac_dong = 7.52 * (iss - .029) - 3.25 * (iss - .02) ** 15 if lan else 6.42 * iss
    de_danh = 8.22 * DIEM["AV"][v["AV"]] * DIEM["AC"][v["AC"]] * DIEM["PR_C" if lan else "PR"][v["PR"]] * DIEM["UI"][v["UI"]]
    if tac_dong <= 0:
        return 0.0
    return lam_tron_len(min((1.08 if lan else 1) * (tac_dong + de_danh), 10))


def muc_do(diem):
    return next(ten for moc, ten in ((9, "Nghiêm trọng"), (7, "Cao"), (4, "Trung bình"), (.1, "Thấp"), (0, "Không")) if diem >= moc)


def bam_md5(pin):
    return hashlib.md5(pin.encode()).hexdigest()


def rut(h, i, n):
    """Hàm rút: biến giá trị băm thành một PIN n số khác. Mỗi cột i rút một kiểu để các chuỗi ít dính nhau."""
    return str((int(h, 16) + i) % 10 ** n).zfill(n)


def lap_bang(dau, dai, n):
    """Mỗi chuỗi: PIN → băm → rút → PIN … lặp dai lần. Chỉ lưu PIN cuối và PIN đầu."""
    bang = {}
    for pin in dau:
        x = pin
        for i in range(dai):
            x = rut(bam_md5(x), i, n)
        bang.setdefault(x, []).append(pin)
    return bang


def tra_bang(bang, h, dai, n):
    """Giả sử h nằm ở cột i: đi tiếp tới cuối chuỗi, trúng PIN cuối nào thì dựng lại chuỗi đó từ đầu."""
    for cot in reversed(range(dai)):
        x = rut(h, cot, n)
        for i in range(cot + 1, dai):
            x = rut(bam_md5(x), i, n)
        for pin in bang.get(x, []):
            for i in range(dai):
                if bam_md5(pin) == h:
                    return pin
                pin = rut(bam_md5(pin), i, n)
    return None


TRO_VE = 0x08049212                     # địa chỉ đúng để quay về sau khi hàm chạy xong


def goi_ham(nhap, n, kiem_do_dai, canary):
    """Khung ngăn xếp: bộ đệm n byte, canary (nếu có), EBP cũ 4 byte, địa chỉ trở về 4 byte. Chép nhap vào bộ đệm."""
    ngan_xep = bytearray(n) + canary + b"EBP0" + TRO_VE.to_bytes(4, "little")
    if kiem_do_dai:
        nhap = nhap[:n]                 # cách đúng: không chép quá cỡ bộ đệm
    for i, b in enumerate(nhap[:len(ngan_xep)]):
        ngan_xep[i] = b                 # strcpy không biết bộ đệm dài bao nhiêu
    ve = int.from_bytes(ngan_xep[-4:], "little")
    if ngan_xep[n:n + len(canary)] != canary:
        return "canary đổi, dừng chương trình", ve
    return ("trở về đúng chỗ" if ve == TRO_VE else "nhảy tới địa chỉ lạ"), ve


def giau_tin(anh, tin):
    """Thay bit thấp nhất của mỗi byte ảnh bằng một bit của tin, bit cao trước."""
    ra = list(anh)
    for i in range(8 * len(tin)):
        bit = tin[i // 8] >> (7 - i % 8) & 1
        ra[i] = ra[i] & 0xFE | bit      # mỗi byte màu lệch nhiều nhất 1
    return ra


def lay_tin(anh, so_byte):
    tin = []
    for i in range(so_byte):
        b = 0
        for x in anh[8 * i:8 * i + 8]:
            b = b * 2 + x % 2
        tin.append(b)
    return bytes(tin)


# ==============================================================================
# MÃ ĐỘC VÀ MẠNG
# ==============================================================================

def tim_mau(tep, mau):
    """Vị trí đầu tiên của mẫu trong tệp, -1 nếu không có. None trong mẫu (viết ??) khớp mọi byte."""
    for i in range(len(tep) - len(mau) + 1):
        if all(m is None or tep[i + j] == m for j, m in enumerate(mau)):
            return i
    return -1


def quet_yara(tep, cac_mau, can):
    """Luật khớp khi tệp chứa ít nhất can mẫu trong cac_mau: {tên: mẫu}."""
    thay = {ten: tim_mau(tep, mau) for ten, mau in cac_mau.items()}
    return sum(v >= 0 for v in thay.values()) >= can, thay


def chuyen_mach(khung, suc_chua, toi_da):
    """khung: [(cổng vào, MAC nguồn, MAC đích)]. toi_da: số MAC mỗi cổng được có, 0 là không giới hạn."""
    cam, hoc, khoa, ra = {}, {}, set(), []
    for cong, nguon, dich in khung:
        cua_cong = hoc.setdefault(cong, set())
        if toi_da and nguon not in cua_cong and len(cua_cong) >= toi_da:
            khoa.add(cong)              # port security: thừa một MAC là khoá cổng
        if cong in khoa:
            ra.append("chặn")
            continue
        cua_cong.add(nguon)
        if nguon in cam or len(cam) < suc_chua:
            cam[nguon] = cong
        ra.append(f"cổng {cam[dich]}" if dich in cam else "mọi cổng")
    return ra, len(cam)


def hang_cho(goi, suc_chua, han):
    """goi: [(giây, SYN hoặc ACK, nguồn)]. Mỗi SYN chiếm một chỗ tới khi có ACK hoặc hết hạn."""
    cho, noi, tu_choi = {}, [], []
    for luc, loai, nguon in goi:
        cho = {k: v for k, v in cho.items() if luc - v < han}
        if loai == "ACK":
            if cho.pop(nguon, None) is not None:
                noi.append(nguon)
        elif len(cho) < suc_chua:
            cho[nguon] = luc
        else:
            tu_choi.append(nguon)       # hàng chờ đầy: khách thật cũng bị từ chối
    return noi, tu_choi


def cookie(nguon, khoa, luc):
    """Số thứ tự đầu của máy chủ, tính lại được từ địa chỉ khách nên không phải nhớ."""
    return int(hmac.new(khoa, f"{nguon}|{luc // 64}".encode(), "sha256").hexdigest()[:8], 16)


def hang_cho_cookie(goi, khoa):
    """Có SYN cookie: máy chủ không giữ chỗ nào, chỉ tin ACK mang đúng số nó đã gửi."""
    khach, noi = {}, []
    for luc, loai, nguon in goi:
        if loai == "SYN":
            khach[nguon] = cookie(nguon, khoa, luc)         # gửi về cho khách, máy chủ quên luôn
        elif khach.get(nguon) in (cookie(nguon, khoa, luc), cookie(nguon, khoa, luc - 64)):
            noi.append(nguon)
    return noi


def rap_manh(manh, han):
    """manh: [(giây, vị trí, chữ)]. Quá han giây kể từ mảnh đầu thì bỏ hết và chờ lại. Trả về phần liền từ vị trí 0."""
    dau, o = None, {}
    for luc, vi_tri, chu in manh:
        if dau is None or luc - dau > han:
            dau, o = luc, {}
        for i, c in enumerate(chu):
            o[vi_tri + i] = c
    ra = ""
    while len(ra) in o:
        ra += o[len(ra)]
    return ra


# ==============================================================================
# WEB VÀ PHIÊN LÀM VIỆC
# ==============================================================================

def soat_ma_phien(ma):
    """Bỏ phần đầu giống nhau, đọc phần còn lại thành số. Trả về (phần đầu, các bước nhảy)."""
    n = 0
    while n < len(ma[0]) - 1 and len({x[n] for x in ma}) == 1:
        n += 1
    he = 10 if all(x[n:].isdigit() for x in ma) else 36
    so = [int(x[n:], he) for x in ma]
    return ma[0][:n], [abs(b - a) for a, b in zip(so, so[1:])]


def tach_url(url):
    """(giao thức, tên máy); phần trước @ là tên đăng nhập, không phải tên máy."""
    m = re.fullmatch(r"([a-z]+)://(?:[^/?#\\]*@)?([^/?#:@\\]*)(?::\d+)?(?:[/?#].*)?", url.lower())
    return m.groups() if m else ("", "")


def xet_url(url, cho_phep, dns):
    """Máy chủ có nên tải url hộ người dùng không? Trả về lý do từ chối, hoặc None nếu được."""
    giao_thuc, may = tach_url(url)
    if giao_thuc != "https":
        return "giao thức không được phép"
    if may not in cho_phep:
        return "tên máy ngoài danh sách"
    if may not in dns:
        return "không phân giải được tên"
    if la_noi_bo(dns[may]):
        return "trỏ vào mạng nội bộ"    # tên hợp lệ nhưng DNS bị đổi
    return None


def do_ky_tu(lon_hon):
    """Tìm một ký tự chỉ bằng câu hỏi đúng/sai 'mã ký tự có lớn hơn g không?'. Trả về (ký tự, số câu)."""
    lo, hi, cau = 32, 126, 0
    while lo < hi:
        g = (lo + hi) // 2
        cau += 1
        if lon_hon(g):
            lo = g + 1
        else:
            hi = g
    return chr(lo), cau


def do_mu(bi_mat, nguong):
    """Trang chỉ trả lời có hoặc không vẫn lộ dữ liệu. Đủ nguong câu hỏi thì hệ thống khoá nguồn hỏi."""
    lo_ra, tong = "", 0
    for c in bi_mat:
        k, cau = do_ky_tu(lambda g: ord(c) > g)
        if tong + cau > nguong:
            return lo_ra, nguong
        lo_ra += k
        tong += cau
    return lo_ra, tong


# ==============================================================================
# DI ĐỘNG, THIẾT BỊ VÀ ĐÁM MÂY
# ==============================================================================

NEN = {"den_pin": {"CAMERA"}, "ban_do": {"LOCATION", "INTERNET"}, "nhan_tin": {"CONTACTS", "SMS", "INTERNET", "MICROPHONE"},
       "may_anh": {"CAMERA", "STORAGE", "LOCATION"}, "tro_choi": {"INTERNET"}}
BO_NGUY = [({"SMS", "INTERNET"}, "đọc mã OTP rồi gửi đi"), ({"MICROPHONE", "INTERNET"}, "nghe lén"),
           ({"CONTACTS", "INTERNET"}, "lấy danh bạ"), ({"ACCESSIBILITY"}, "điều khiển cả màn hình")]


def soat_quyen(loai, quyen):
    """Quyền thừa so với việc ứng dụng làm, và các bộ quyền nguy hiểm có dính quyền thừa."""
    thua = quyen - NEN[loai]
    return sorted(thua), [ten for bo, ten in BO_NGUY if bo <= quyen and bo & thua]


HAM_MODBUS = {1: "đọc cuộn", 2: "đọc đầu vào", 3: "đọc thanh ghi", 4: "đọc thanh ghi vào",
              5: "ghi một cuộn", 6: "ghi một thanh ghi", 15: "ghi nhiều cuộn", 16: "ghi nhiều thanh ghi"}


def doc_modbus(goi):
    """Khung Modbus TCP: số giao dịch (2), giao thức (2), độ dài (2), thiết bị (1), mã hàm (1), dữ liệu."""
    if len(goi) < 8 or goi[2] or goi[3] or goi[4] * 256 + goi[5] != len(goi) - 6:
        return None                     # giao thức phải là 0, độ dài đếm từ byte thiết bị
    return goi[6], goi[7]


def soat_modbus(cac_goi, duoc_ghi):
    """Modbus không có mật khẩu: ai gửi lệnh ghi thiết bị cũng làm theo, nên phải lọc theo nguồn."""
    ra = []
    for ip, goi in cac_goi:
        doc = doc_modbus(goi)
        if doc is None:
            ra.append("khung hỏng")
        elif doc[1] not in HAM_MODBUS:
            ra.append("mã hàm lạ")
        elif doc[1] in (5, 6, 15, 16) and ip not in duoc_ghi:
            ra.append("ghi trái phép")
        else:
            ra.append("hợp lệ")
    return ra


def khop_sao(mau, chu):
    """Dấu * khớp một đoạn bất kỳ. Sai thì quay lại dấu * gần nhất và cho nó nuốt thêm một ký tự."""
    i = j = 0
    sao, nho = -1, 0
    while j < len(chu):
        if i < len(mau) and mau[i] == "*":
            sao, nho = i, j
            i += 1
        elif i < len(mau) and mau[i] == chu[j]:
            i, j = i + 1, j + 1
        elif sao >= 0:
            nho += 1
            i, j = sao + 1, nho
        else:
            return False
    return mau[i:].strip("*") == ""


def xet_quyen(chinh_sach, hanh_dong, tai_nguyen):
    """chinh_sach: [(Allow hoặc Deny, hành động, tài nguyên)]. Một câu Deny khớp là thắng mọi câu Allow."""
    cho = False
    for hieu_luc, hd, tn in chinh_sach:
        if khop_sao(hd, hanh_dong) and khop_sao(tn, tai_nguyen):
            if hieu_luc == "Deny":
                return "cấm rõ ràng"
            cho = True
    return "cho phép" if cho else "không ai cho phép"


# ==============================================================================
# MẬT MÃ
# ==============================================================================

def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def ma_khoi(khoi, khoa, vong=range(4)):
    """Mã khối đồ chơi 8 byte kiểu Feistel (thực tế dùng AES). Giải mã là chạy các vòng theo thứ tự ngược."""
    trai, phai = khoi[:4], khoi[4:]
    for i in vong:
        trai, phai = phai, xor(trai, hashlib.sha256(khoa + bytes([i]) + phai).digest()[:4])
    return phai + trai


def cat_khoi(tin):
    """Đệm cho tròn khối 8 byte: thiếu k byte thì thêm k byte có giá trị k."""
    k = 8 - len(tin) % 8
    tin += bytes([k]) * k
    return [tin[i:i + 8] for i in range(0, len(tin), 8)]


def ma_ecb(tin, khoa):
    return [ma_khoi(b, khoa) for b in cat_khoi(tin)]


def ma_cbc(tin, khoa, iv):
    ra = [iv]
    for b in cat_khoi(tin):
        ra.append(ma_khoi(xor(b, ra[-1]), khoa))            # trộn với khối mã trước đó
    return ra[1:]


def giai_cbc(ma, khoa, iv):
    ro = b"".join(xor(ma_khoi(b, khoa, range(3, -1, -1)), truoc) for b, truoc in zip(ma, [iv] + ma))
    return ro[:-ro[-1]]


def trao_khoa(p, g, a, b):
    """Diffie–Hellman: hai bên chỉ gửi g^a và g^b, mỗi bên tự tính ra cùng một khoá."""
    gui_a, gui_b = luy_thua_du(g, a, p), luy_thua_du(g, b, p)
    return gui_a, gui_b, luy_thua_du(gui_b, a, p), luy_thua_du(gui_a, b, p)


def dung_giua(p, g, a, b, m):
    """Kẻ đứng giữa tráo cả hai số công khai bằng g^m. Trả về (khoá của An, khoá của Bình, số An thấy, số Bình thấy)."""
    gia = luy_thua_du(g, m, p)
    return luy_thua_du(gia, a, p), luy_thua_du(gia, b, p), gia, gia


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

_GD = "1 trinh sát, 2 vũ khí hoá, 3 phát tán, 4 khai thác, 5 cài đặt, 6 điều khiển, 7 mục tiêu"
_SU_KIEN = "10 web 1\n25 web 3\n31 kho 3\n40 web 4\n44 web 5\n52 kho 1\n70 web 6\n90 in 1"


def _bang(cot, hang):
    return {"cot": cot, "hang": [list(h) for h in hang]}


def _chay_chuoi(p):
    sk = []
    for d in _cac_dong(p, "su_kien", _SU_KIEN):
        luc, may, g = _cot(d, 3, "10 web 1")
        sk.append((_so(luc), may, _so(g, 1, 7)))
    nguong = so_nguyen(p, "nguong", 3, 1, 7)
    xep = sorted(chuoi_tan_cong(sk).items(), key=lambda x: (-x[1], x[0]))
    return {"so_luong": sum(n >= nguong for _, n in xep), "cong_thuc": f"Số máy đã đi qua ít nhất {nguong} giai đoạn nối tiếp",
            "bang": _bang(["Máy", "Số giai đoạn nối tiếp", "Cảnh báo"], [(m, n, "điều tra ngay" if n >= nguong else "theo dõi") for m, n in xep]),
            "ghi_chu": f"Bảy giai đoạn: {_GD}"}


_NHAN = "160 mx.doitac.example mail.truong.example\n155 relay.doitac.example mx.doitac.example\n400 may-an.nganhang.example smtp.nganhang.example"


def _chay_thu(p):
    nhan = []
    for d in _cac_dong(p, "nhan", _NHAN, so_dong=20):
        luc, tu, boi = _cot(d, 3, "160 mx.a.example mail.b.example")
        nhan.append((_so(luc), tu, boi))
    if not nhan:
        raise ValueError("Cần ít nhất một dòng Received.")
    tin, may = lan_vet_thu(nhan)
    return {"so_luong": tin, "cong_thuc": f"Số dòng Received tin được trên {len(nhan)} dòng", "ket_qua": [f"Máy gửi xa nhất còn tin được: {may}"],
            "bang": _bang(["Giây", "Từ máy", "Máy ghi dòng này", "Tin được?"], [(*x, "có" if i < tin else "không") for i, x in enumerate(nhan)])}


def _chay_he(p):
    hang = []
    for d in _cac_dong(p, "goi", "57 5840\n118 65535\n250 4128\n64 65535\n49 29200"):
        ttl, w = _cot(d, 2, "57 5840")
        he, chang = doan_he(_so(ttl, 1, 255), _so(w))
        hang.append((ttl, w, ", ".join(he), chang))
    return {"so_luong": sum("," not in h[2] for h in hang), "cong_thuc": "Số gói đoán ra đúng một hệ điều hành",
            "bang": _bang(["TTL nhận được", "Cỡ cửa sổ TCP", "Hệ điều hành có thể", "Số chặng"], hang)}


def _chay_kieu_quet(p):
    goi = []
    for d in _cac_dong(p, "goi", "10.0.0.9 22 FPU\n10.0.0.9 23 FPU\n10.0.0.9 80 FPU\n10.0.0.5 80 S\n10.0.0.5 80 A\n10.0.0.7 21 -\n10.0.0.7 22 -\n10.0.0.7 25 -\n10.0.0.5 443 S"):
        ip, cong, co = _cot(d, 3, "10.0.0.9 22 FPU")
        if co != "-" and not re.fullmatch(r"[FSRPAU]{1,6}", co):
            raise ValueError(f"Cờ '{co}' sai. Dùng các chữ F S R P A U, hoặc dấu - khi không có cờ.")
        goi.append((_ip(ip), _so(cong, 1, 65535), set(co.replace("-", ""))))
    bao = soat_quet(goi, so_nguyen(p, "nguong", 3, 1, 1000))
    return {"so_luong": len(bao), "cong_thuc": f"Số lượt quét phát hiện trong {len(goi)} gói", "bang": _bang(["IP nguồn", "Kiểu quét", "Số cổng"], bao),
            "ket_qua": [] if bao else ["Không thấy ai quét cổng."]}


def _chay_vung(p):
    vung = []
    for d in _cac_dong(p, "vung", "www 203.0.113.10\nmail 203.0.113.20\nvpn 203.0.113.30\nkho-du-lieu 10.0.5.12\nke-toan 192.168.3.4"):
        ten, ip = _cot(d, 2, "www 203.0.113.10")
        vung.append((ten, _ip(ip)))
    khach, cho_phep = _ip(chuoi(p, "khach", "198.51.100.7", 15).strip()), chuoi(p, "cho_phep", "").split()
    nhan = chuyen_vung(vung, khach, [_ip(x) for x in cho_phep])
    lo = ban_ghi_lo(nhan or [])
    return {"so_luong": len(lo), "cong_thuc": "Số máy nội bộ bị lộ", "ket_qua": ["Máy chủ từ chối chuyển vùng." if nhan is None else f"Khách nhận cả {len(nhan)} bản ghi."],
            "bang": _bang(["Tên lộ ra", "Địa chỉ"], [x for x in vung if x[0] in lo])}


_VEC = "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H\nAV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N\nAV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H\nAV:P/AC:H/PR:H/UI:R/S:U/C:L/I:N/A:N"


def _doc_vec(d):
    m = re.fullmatch(r"(?:CVSS:3\.1/)?AV:([NALP])/AC:([LH])/PR:([NLH])/UI:([NR])/S:([UC])/C:([HLN])/I:([HLN])/A:([HLN])", d)
    if not m:
        raise ValueError(f"Vectơ '{d}' sai định dạng. Ví dụ: AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H")
    return dict(zip(("AV", "AC", "PR", "UI", "S", "C", "I", "A"), m.groups()))


def _chay_cvss(p):
    xep = sorted(((cvss(_doc_vec(d)), d) for d in _cac_dong(p, "vec", _VEC)), reverse=True)
    return {"so_luong": sum(s >= 9 for s, _ in xep), "cong_thuc": "Số lỗ hổng mức nghiêm trọng (từ 9.0)",
            "bang": _bang(["Thứ tự vá", "Điểm", "Mức", "Vectơ"], [(i, s, muc_do(s), d) for i, (s, d) in enumerate(xep, 1)])}


def _chay_cau_vong(p):
    n, dai, so = so_nguyen(p, "n", 3, 2, 4), so_nguyen(p, "dai", 5, 1, 30), so_nguyen(p, "so_chuoi", 60, 1, 400)
    pin = chuoi(p, "pin", "424", 4).strip()
    if not re.fullmatch(rf"[0-9]{{{n}}}", pin):
        raise ValueError(f"PIN phải gồm đúng {n} chữ số.")
    bang = lap_bang([str(i * 10 ** n // so % 10 ** n).zfill(n) for i in range(so)], dai, n)
    khong_muoi, co_muoi = (tra_bang(bang, h, dai, n) for h in (bam_md5(pin), bam_md5("x7#" + pin)))
    return {"so_luong": so, "cong_thuc": f"Số cặp phải lưu, thay cho {10 ** n} dòng của bảng đầy đủ",
            "ket_qua": [f"Băm không muối: {'tìm ra ' + khong_muoi if khong_muoi else 'không có trong bảng'}", f"Băm có muối: {'tìm ra ' + co_muoi if co_muoi else 'không có trong bảng'}"]}


def _chay_tran(p):
    nhap = chuoi(p, "nhap", "AAAAAAAAAAAAAAAABBBB", 64).encode()
    n = so_nguyen(p, "n", 8, 1, 32)
    hang = []
    for ten, kiem, can in (("Không bảo vệ", False, b""), ("Có canary", False, b"\x00\x9a\x3c\xf1"), ("Kiểm độ dài", True, b"")):
        kq, ve = goi_ham(nhap, n, kiem, can)
        hang.append((ten, kq, f"0x{ve:08x}"))
    return {"so_luong": len(nhap) - n if len(nhap) > n else 0, "cong_thuc": f"Số byte tràn khỏi bộ đệm {n} byte", "bang": _bang(["Cách viết", "Kết quả", "Địa chỉ trở về"], hang)}


def _chay_giau(p):
    tin = chuoi(p, "tin", "H", 40).encode()
    anh = [_so(x, 0, 255) for x in chuoi(p, "anh", "39 233 200 39 200 233 200 39 233", 2000).split()]
    if len(anh) < 8 * len(tin):
        raise ValueError(f"Cần ít nhất {8 * len(tin)} byte ảnh để giấu {len(tin)} byte.")
    ra = giau_tin(anh, tin)
    return {"so_luong": sum(a != b for a, b in zip(anh, ra)), "cong_thuc": "Số byte ảnh bị đổi, mỗi byte lệch 1",
            "ket_qua": [f"Đọc lại được: {lay_tin(ra, len(tin)).decode(errors='replace')}"],
            "bang": _bang(["Byte gốc", "Sau khi giấu"], [(f"{a:08b}", f"{b:08b}") for a, b in list(zip(anh, ra))[:64]])}


def _hex(d, sao=False):
    ds = d.split()
    if not ds or not all(re.fullmatch(r"[0-9A-Fa-f]{2}", x) or sao and x == "??" for x in ds):
        raise ValueError(f"'{d}' phải là các byte viết hệ 16, ví dụ: 6A 40 68")
    return [None if x == "??" else int(x, 16) for x in ds]


def _chay_yara(p):
    tep, mau = bytes(_hex(chuoi(p, "tep", "4D 5A 90 00 6A 40 68 00 30 00 00 6A 14 8D 91 55 56 4F", 1500))), {}
    for d in _cac_dong(p, "mau", "$a 6A 40 68 00 30 00 00 6A 14 8D 91\n$b 8D 4D B0 2B C1\n$c 55 ?? 4F", so_dong=10):
        ten, _, than = d.partition(" ")
        mau[ten] = _hex(than, True)
    khop, thay = quet_yara(tep, mau, so_nguyen(p, "can", 1, 1, 10))
    return {"so_luong": sum(v >= 0 for v in thay.values()), "cong_thuc": f"Số mẫu tìm thấy trên {len(mau)} mẫu", "ket_qua": ["Luật khớp: tệp đáng ngờ." if khop else "Luật không khớp."],
            "bang": _bang(["Mẫu", "Vị trí"], [(k, v if v >= 0 else "—") for k, v in thay.items()])}


def _chay_mac(p):
    khung = [(_so(a, 1, 48), b, c) for a, b, c in (_cot(d, 3, "1 A B") for d in _cac_dong(p, "khung", "1 A B\n2 B A\n3 x1 z\n3 x2 z\n3 x3 z\n4 D A\n1 A D"))]
    ra, day = chuyen_mach(khung, so_nguyen(p, "suc_chua", 4, 1, 100), so_nguyen(p, "toi_da", 0, 0, 100))
    return {"so_luong": ra.count("mọi cổng"), "cong_thuc": "Số khung bị phát ra mọi cổng, ai cũng nghe được", "ghi_chu": f"Bảng CAM đang giữ {day} địa chỉ",
            "bang": _bang(["Cổng vào", "MAC nguồn", "MAC đích", "Gửi ra"], [(*k, r) for k, r in zip(khung, ra)])}


def _chay_syn(p):
    goi = []
    for d in _cac_dong(p, "goi", "0 SYN gia1\n1 SYN gia2\n2 SYN gia3\n3 SYN an\n4 ACK an\n80 SYN binh\n81 ACK binh"):
        luc, loai, nguon = _cot(d, 3, "0 SYN an")
        if loai not in ("SYN", "ACK"):
            raise ValueError("Loại gói phải là SYN hoặc ACK.")
        goi.append((_so(luc), loai, nguon))
    goi.sort(key=lambda g: g[0])
    noi, tu_choi = hang_cho(goi, so_nguyen(p, "suc_chua", 3, 1, 1000), so_nguyen(p, "han", 75, 1, 1000))
    co = hang_cho_cookie(goi, b"khoa-may-chu")
    return {"so_luong": len(tu_choi), "cong_thuc": "Số yêu cầu bị từ chối vì hàng chờ đầy",
            "ket_qua": [f"Nối được khi dùng hàng chờ: {', '.join(noi) or '—'}", f"Nối được khi dùng SYN cookie: {', '.join(co) or '—'}"]}


def _chay_manh(p):
    manh = []
    for d in _cac_dong(p, "manh", "0 0 GET /etc/pa\n15 11 sswd"):
        luc, vt, chu = (d.split(" ", 2) + ["", ""])[:3]
        manh.append((_so(luc), _so(vt, 0, 5000), chu))
    dau_hieu = chuoi(p, "dau_hieu", "/etc/passwd", 100) or "/"
    hang = [("Soát từng mảnh", any(dau_hieu in m[2] for m in manh))]
    for ten, khoa, mac in (("IDS ráp mảnh", "han_ids", 10), ("Máy đích ráp mảnh", "han_may", 30)):
        hang.append((ten, dau_hieu in rap_manh(manh, so_nguyen(p, khoa, mac, 1, 1000))))
    lot = hang[2][1] and not hang[1][1]
    return {"so_luong": int(lot), "cong_thuc": "Số lần tấn công lọt qua IDS", "bang": _bang(["Nơi xem", "Thấy dấu hiệu?"], [(a, "có" if b else "không") for a, b in hang]),
            "ket_qua": ["IDS bỏ mảnh sớm hơn máy đích nên bỏ sót: hãy đặt thời hạn của IDS không ngắn hơn máy đích." if lot else "IDS thấy đủ những gì máy đích thấy."]}


def _chay_phien_ma(p):
    ma = chuoi(p, "ma", "VW30422101518909 VW30422101520803 VW30422101522507", 1500).split()
    if len(ma) < 2 or len({len(x) for x in ma}) > 1 or not all(re.fullmatch(r"[0-9A-Za-z]+", x) for x in ma):
        raise ValueError("Cần ít nhất hai mã cùng độ dài, chỉ gồm chữ và số.")
    dau, buoc = soat_ma_phien(ma)
    lon = max(buoc)
    return {"so_luong": lon, "cong_thuc": "Bước nhảy lớn nhất: số mã phải thử để trúng phiên kế tiếp", "bang": _bang(["Mã phiên", "Cách mã trước"], zip(ma, ["—", *buoc])),
            "ket_qua": [f"Phần đầu không đổi: {dau or '—'}", f"Thử 1000 mã mỗi giây thì mất khoảng {lon // 1000 + 1} giây." if lon < 2 ** 64 else "Bước nhảy vượt 2^64: không dò nổi."]}


def _chay_ssrf(p):
    dns = {ten: _ip(ip) for ten, ip in (_cot(d, 2, "tin.example 203.0.113.5") for d in _cac_dong(p, "dns", "tin.example 203.0.113.5\nanh.example 169.254.169.254"))}
    cho_phep = chuoi(p, "cho_phep", "tin.example anh.example").split()
    hang = [(u, xet_url(u, cho_phep, dns) or "được tải") for u in _cac_dong(p, "url", "https://tin.example/rss\nhttp://127.0.0.1/admin\nfile:///etc/passwd\nhttps://tin.example@10.0.0.5/\nhttps://anh.example/meo.png")]
    return {"so_luong": sum(h[1] != "được tải" for h in hang), "cong_thuc": f"Số địa chỉ bị chặn trên {len(hang)}", "bang": _bang(["Địa chỉ người dùng gửi", "Kết quả"], hang)}


def _chay_sql_mu(p):
    bi_mat = chuoi(p, "bi_mat", "an2024", 40)
    if not bi_mat or not all(32 <= ord(c) <= 126 for c in bi_mat):
        raise ValueError("Dữ liệu bí mật gồm 1 tới 40 ký tự không dấu.")
    lo, cau = do_mu(bi_mat, so_nguyen(p, "nguong", 1000, 1, 100000))
    return {"so_luong": cau, "cong_thuc": f"Số câu hỏi đúng/sai để lấy {len(lo)} trên {len(bi_mat)} ký tự",
            "ket_qua": [f"Phần bị lộ: {lo or '—'}", f"Thử lần lượt từng ký tự thì cần tới {95 * len(bi_mat)} câu."]}


def _chay_quyen_app(p):
    hang = []
    for d in _cac_dong(p, "ung_dung", "DenPinXin den_pin CAMERA,CONTACTS,INTERNET\nBanDo ban_do LOCATION,INTERNET\nXepHinh tro_choi INTERNET,SMS\nChat nhan_tin CONTACTS,SMS,INTERNET"):
        ten, loai, q = _cot(d, 3, "DenPinXin den_pin CAMERA,INTERNET")
        if loai not in NEN:
            raise ValueError(f"Loại '{loai}' không có. Dùng: {', '.join(NEN)}")
        thua, nguy = soat_quyen(loai, set(q.split(",")))
        hang.append((ten, ", ".join(thua) or "—", ", ".join(nguy) or "—"))
    return {"so_luong": sum(h[2] != "—" for h in hang), "cong_thuc": f"Số ứng dụng nguy hiểm trên {len(hang)}", "bang": _bang(["Ứng dụng", "Quyền thừa", "Có thể bị dùng để"], hang)}


def _chay_modbus(p):
    goi = []
    for d in _cac_dong(p, "goi", "10.1.0.5 00 01 00 00 00 06 01 03 00 10 00 02\n10.1.0.5 00 02 00 00 00 06 01 06 00 10 00 FF\n10.1.0.99 00 03 00 00 00 06 01 06 00 10 03 E7\n10.1.0.99 00 04 00 00 00 09 01 03 00 00 00 01"):
        ip, _, than = d.partition(" ")
        goi.append((_ip(ip), bytes(_hex(than))))
    kq = soat_modbus(goi, [_ip(x) for x in chuoi(p, "duoc_ghi", "10.1.0.5").split()])
    ten = [HAM_MODBUS.get(b[7], "—") if len(b) > 7 else "—" for _, b in goi]
    return {"so_luong": sum(k != "hợp lệ" for k in kq), "cong_thuc": f"Số khung đáng ngờ trên {len(goi)}", "bang": _bang(["IP nguồn", "Lệnh", "Kết luận"], [(g[0], t, k) for g, t, k in zip(goi, ten, kq)])}


def _chay_iam(p):
    cs = []
    for d in _cac_dong(p, "chinh_sach", "Allow s3:Get* anh/*\nAllow s3:* nhap/*\nDeny s3:Delete* *"):
        hl, hd, tn = _cot(d, 3, "Allow s3:Get* anh/*")
        if hl not in ("Allow", "Deny"):
            raise ValueError("Mỗi dòng phải bắt đầu bằng Allow hoặc Deny.")
        cs.append((hl, hd, tn))
    hang = []
    for d in _cac_dong(p, "yeu_cau", "s3:GetObject anh/meo.png\ns3:PutObject nhap/a.txt\ns3:DeleteObject nhap/a.txt\ns3:PutObject anh/meo.png"):
        hd, tn = _cot(d, 2, "s3:GetObject anh/meo.png")
        hang.append((hd, tn, xet_quyen(cs, hd, tn)))
    rong = [f"{hd} {tn}" for hl, hd, tn in cs if hl == "Allow" and hd.endswith("*") and tn == "*"]
    return {"so_luong": sum(h[2] == "cho phép" for h in hang), "cong_thuc": f"Số yêu cầu được phép trên {len(hang)}", "bang": _bang(["Hành động", "Tài nguyên", "Kết quả"], hang),
            "ghi_chu": f"Câu cho phép quá rộng: {', '.join(rong) or '—'}"}


def _chay_ecb(p):
    tin, khoa = chuoi(p, "tin", "TRA 100 TRA 100 TRA 100 TRA 999 ", 400).encode(), chuoi(p, "khoa", "bimat", 50).encode()
    iv = hashlib.sha256(chuoi(p, "iv", "ngau-nhien-1", 50).encode()).digest()[:8]
    ecb, cbc = ma_ecb(tin, khoa), ma_cbc(tin, khoa, iv)
    return {"so_luong": len(ecb) - len(set(ecb)), "cong_thuc": f"Số khối mã ECB lặp lại trên {len(ecb)} khối", "ket_qua": [f"Giải mã CBC: {giai_cbc(cbc, khoa, iv).decode()}"],
            "ghi_chu": f"CBC có {len(cbc) - len(set(cbc))} khối lặp lại",
            "bang": _bang(["Khối rõ", "Mã ECB", "Mã CBC"], [(b.decode(errors="replace").replace("\0", " ") if i < len(ecb) - 1 else "(phần đệm)", x.hex(), y.hex()) for i, (b, x, y) in enumerate(zip(cat_khoi(tin), ecb, cbc))])}


def _chay_dh(p):
    P, g = so_nguyen(p, "p", 23, 5, 10 ** 6), so_nguyen(p, "g", 5, 2, 10 ** 6)
    if any(P % d == 0 for d in range(2, int(P ** .5) + 1)) or g >= P:
        raise ValueError("p phải là số nguyên tố và g nhỏ hơn p.")
    a, b, m = (so_nguyen(p, t, v, 1, 10 ** 6) for t, v in (("a", 6), ("b", 15), ("m", 13)))
    gui_a, gui_b, k1, k2 = trao_khoa(P, g, a, b)
    ka, kb, _, thay = dung_giua(P, g, a, b, m)
    return {"so_luong": k1, "cong_thuc": "Khoá chung hai bên cùng tính ra",
            "bang": _bang(["Tình huống", "Khoá của An", "Khoá của Bình", "An nhận được số", "Bình nhận được số"], [("Không ai xen vào", k1, k2, gui_b, gui_a), ("Có kẻ đứng giữa", ka, kb, thay, thay)]),
            "ket_qua": [f"An so số nhận được với số Bình đọc qua điện thoại: {thay} khác {gui_b} thì có kẻ đứng giữa." if thay != gui_b else "Số giả tình cờ trùng số thật, hãy đổi m."]}


_DO, _HT, _MM, _WE, _TB, _MA = "Dò xét và cách nhận ra", "Lỗ hổng và hệ thống", "Mã độc và mạng", "Web và phiên làm việc", "Di động, thiết bị, đám mây", "Mật mã"

DANH_MUC = {
    "ce_chuoi":      ("Chuỗi tấn công bảy giai đoạn", _DO, "EH Module 1", [("su_kien", "Sự kiện: giây, máy, giai đoạn 1–7", _SU_KIEN), ("nguong", "Báo động từ mấy giai đoạn", 3)], _chay_chuoi),
    "ce_thu":        ("Lần vết email qua dòng Received", _DO, "EH Module 2", [("nhan", "Các dòng Received, mới nhất ở trên: giây, từ máy, máy ghi", _NHAN)], _chay_thu),
    "ce_he":         ("Đoán hệ điều hành qua TTL", _DO, "EH Module 3", [("goi", "Mỗi dòng: TTL, cỡ cửa sổ TCP", "57 5840\n118 65535\n250 4128\n64 65535\n49 29200")], _chay_he),
    "ce_kieu_quet":  ("Nhận ra kiểu quét cổng qua cờ TCP", _DO, "EH Module 3", [("goi", "Mỗi dòng: IP nguồn, cổng, cờ (dấu - là không cờ)", "10.0.0.9 22 FPU\n10.0.0.9 23 FPU\n10.0.0.9 80 FPU\n10.0.0.5 80 S\n10.0.0.5 80 A\n10.0.0.7 21 -\n10.0.0.7 22 -\n10.0.0.7 25 -\n10.0.0.5 443 S"), ("nguong", "Số cổng để báo", 3)], _chay_kieu_quet),
    "ce_vung":       ("Chuyển vùng DNS làm lộ mạng nội bộ", _DO, "EH Module 4", [("vung", "Bản ghi: tên, địa chỉ", "www 203.0.113.10\nmail 203.0.113.20\nvpn 203.0.113.30\nkho-du-lieu 10.0.5.12\nke-toan 192.168.3.4"), ("khach", "IP xin chuyển vùng", "198.51.100.7"), ("cho_phep", "IP được phép (để trống là ai cũng được)", "")], _chay_vung),
    "ce_cvss":       ("Chấm điểm lỗ hổng bằng CVSS", _HT, "EH Module 5", [("vec", "Mỗi dòng một vectơ CVSS 3.1", _VEC)], _chay_cvss),
    "ce_cau_vong":   ("Bảng cầu vồng: đổi bộ nhớ lấy thời gian", _HT, "EH Module 6", [("pin", "PIN cần giấu", "424"), ("n", "Số chữ số của PIN", 3), ("so_chuoi", "Số chuỗi", 60), ("dai", "Độ dài mỗi chuỗi", 5)], _chay_cau_vong),
    "ce_tran":       ("Tràn bộ đệm và canary", _HT, "EH Module 6", [("nhap", "Dữ liệu nhập", "AAAAAAAAAAAAAAAABBBB"), ("n", "Cỡ bộ đệm (byte)", 8)], _chay_tran),
    "ce_giau":       ("Giấu tin trong bit thấp nhất của ảnh", _HT, "EH Module 6", [("tin", "Tin cần giấu", "H"), ("anh", "Các byte màu của ảnh (0–255)", "39 233 200 39 200 233 200 39 233")], _chay_giau),
    "ce_yara":       ("Luật YARA nhận dạng mã độc", _MM, "EH Module 7", [("tep", "Các byte của tệp, viết hệ 16", "4D 5A 90 00 6A 40 68 00 30 00 00 6A 14 8D 91 55 56 4F"), ("mau", "Mẫu: tên rồi các byte, ?? là byte bất kỳ", "$a 6A 40 68 00 30 00 00 6A 14 8D 91\n$b 8D 4D B0 2B C1\n$c 55 ?? 4F"), ("can", "Cần ít nhất mấy mẫu", 1)], _chay_yara),
    "ce_mac":        ("Làm tràn bảng CAM và port security", _MM, "EH Module 8", [("khung", "Khung: cổng vào, MAC nguồn, MAC đích", "1 A B\n2 B A\n3 x1 z\n3 x2 z\n3 x3 z\n4 D A\n1 A D"), ("suc_chua", "Sức chứa bảng CAM", 4), ("toi_da", "Số MAC tối đa mỗi cổng (0 là không giới hạn)", 0)], _chay_mac),
    "ce_syn":        ("SYN flood và SYN cookie", _MM, "EH Module 10", [("goi", "Gói: giây, SYN hoặc ACK, nguồn", "0 SYN gia1\n1 SYN gia2\n2 SYN gia3\n3 SYN an\n4 ACK an\n80 SYN binh\n81 ACK binh"), ("suc_chua", "Sức chứa hàng chờ", 3), ("han", "Thời hạn chờ (giây)", 75)], _chay_syn),
    "ce_manh":       ("Phân mảnh gói tin và IDS bỏ sót", _MM, "EH Module 12", [("manh", "Mảnh: giây, vị trí, nội dung", "0 0 GET /etc/pa\n15 11 sswd"), ("dau_hieu", "Dấu hiệu cần tìm", "/etc/passwd"), ("han_ids", "Thời hạn ráp mảnh của IDS (giây)", 10), ("han_may", "Thời hạn ráp mảnh của máy đích (giây)", 30)], _chay_manh),
    "ce_ma_phien":   ("Mã phiên đoán được", _WE, "EH Module 11", [("ma", "Các mã phiên cấp liên tiếp", "VW30422101518909 VW30422101520803 VW30422101522507")], _chay_phien_ma),
    "ce_ssrf":       ("SSRF: mượn tay máy chủ", _WE, "EH Module 14", [("url", "Địa chỉ người dùng nhờ tải", "https://tin.example/rss\nhttp://127.0.0.1/admin\nfile:///etc/passwd\nhttps://tin.example@10.0.0.5/\nhttps://anh.example/meo.png"), ("cho_phep", "Tên máy được phép", "tin.example anh.example"), ("dns", "Bảng DNS: tên, IP", "tin.example 203.0.113.5\nanh.example 169.254.169.254")], _chay_ssrf),
    "ce_sql_mu":     ("SQL injection mù: hỏi đúng hay sai", _WE, "EH Module 15", [("bi_mat", "Dữ liệu trong bảng", "an2024"), ("nguong", "Số câu hỏi trước khi bị khoá", 1000)], _chay_sql_mu),
    "ce_quyen_app":  ("Soát quyền của ứng dụng điện thoại", _TB, "EH Module 17", [("ung_dung", "Ứng dụng: tên, loại, các quyền", "DenPinXin den_pin CAMERA,CONTACTS,INTERNET\nBanDo ban_do LOCATION,INTERNET\nXepHinh tro_choi INTERNET,SMS\nChat nhan_tin CONTACTS,SMS,INTERNET")], _chay_quyen_app),
    "ce_modbus":     ("Modbus: lệnh ghi không cần mật khẩu", _TB, "EH Module 18", [("goi", "Khung: IP nguồn rồi các byte hệ 16", "10.1.0.5 00 01 00 00 00 06 01 03 00 10 00 02\n10.1.0.5 00 02 00 00 00 06 01 06 00 10 00 FF\n10.1.0.99 00 03 00 00 00 06 01 06 00 10 03 E7\n10.1.0.99 00 04 00 00 00 09 01 03 00 00 00 01"), ("duoc_ghi", "IP được phép ghi", "10.1.0.5")], _chay_modbus),
    "ce_iam":        ("Chính sách IAM trên đám mây", _TB, "EH Module 19", [("chinh_sach", "Chính sách: Allow hoặc Deny, hành động, tài nguyên", "Allow s3:Get* anh/*\nAllow s3:* nhap/*\nDeny s3:Delete* *"), ("yeu_cau", "Yêu cầu: hành động, tài nguyên", "s3:GetObject anh/meo.png\ns3:PutObject nhap/a.txt\ns3:DeleteObject nhap/a.txt\ns3:PutObject anh/meo.png")], _chay_iam),
    "ce_ecb":        ("Chế độ mã khối: ECB và CBC", _MA, "EH Module 20", [("tin", "Bản rõ", "TRA 100 TRA 100 TRA 100 TRA 999 "), ("khoa", "Khoá", "bimat"), ("iv", "Vectơ khởi tạo", "ngau-nhien-1")], _chay_ecb),
    "ce_dh":         ("Diffie–Hellman và kẻ đứng giữa", _MA, "EH Module 20", [("p", "Số nguyên tố p", 23), ("g", "Phần tử sinh g", 5), ("a", "Số bí mật của An", 6), ("b", "Số bí mật của Bình", 15), ("m", "Số bí mật của kẻ đứng giữa", 13)], _chay_dh),
}
