"""
HACKING — LINUX, MẠNG VÀ BẢO MẬT
[BH: Black Hat Python, bản 2 · LB: Linux Bible, bản 11 · HK: Hacking – Beginner to Expert Guide]

Mọi thứ ở đây chạy trên dữ liệu trong bộ nhớ: không hàm nào mở kết nối, đọc tệp hay chạy lệnh của máy chủ.
Phần tấn công trong sách được dạy qua cách nó để lại dấu vết và cách chặn; công cụ tấn công thật không đưa vào.
Chương trình hoàn chỉnh của mỗi bài nằm ở ma_khac/<khoá>.sh hoặc .py.
"""

import hashlib
import hmac
import re
import shlex
from fnmatch import fnmatchcase

from ._chung import so_nguyen, chuoi


# ==============================================================================
# BẮT ĐẦU
# ==============================================================================

def lap_ke_hoach(he_thong, pham_vi, gio):
    """Chỉ thử hệ thống đã được cho phép, rủi ro cao trước, cho tới khi hết giờ."""
    duoc_phep, ngoai = [], []
    for ten, thiet_hai, kha_nang, can in he_thong:
        if ten not in pham_vi:
            ngoai.append(ten)           # không có giấy phép thì không đụng tới
            continue
        duoc_phep.append((thiet_hai * kha_nang, can, ten))
    duoc_phep.sort(key=lambda h: (-h[0], h[1]))
    lich = []
    for rui_ro, can, ten in duoc_phep:
        if can <= gio:
            gio -= can
            lich.append((ten, rui_ro, can))
    return lich, ngoai, gio


# ==============================================================================
# DÒNG LỆNH LINUX
# ==============================================================================

def chay_ong(dong, day_lenh):
    """lệnh 1 | lệnh 2 | …: đầu ra của lệnh trước là đầu vào của lệnh sau."""
    for lenh in day_lenh.split("|"):
        dong = chay_lenh(shlex.split(lenh), dong)
    return dong


def chay_lenh(tu, dong):
    ten, co = tu[0], tu[1:]
    if ten == "grep" and len(co) == 1:
        return [d for d in dong if co[0] in d]
    if ten == "grep" and len(co) == 2 and co[0] == "-v":
        return [d for d in dong if co[1] not in d]
    if ten == "cut" and len(co) == 2 and co[0][:2] == "-d" and len(co[0]) == 3 and co[1][:2] == "-f":
        return [cot(d, co[0][2], int(co[1][2:])) for d in dong]
    if ten == "sort" and co in ([], ["-n"], ["-r"], ["-rn"]):
        khoa = (lambda d: (so_dau(d), d)) if "n" in "".join(co) else None
        return sorted(dong, key=khoa, reverse="r" in "".join(co))
    if ten == "uniq" and co in ([], ["-c"]):
        nhom = gom_ke_nhau(dong)
        return [f"{so:7} {d}" if co else d for so, d in nhom]
    if ten == "head" and len(co) == 1 and co[0][1:].isdigit():
        return dong[:int(co[0][1:])]
    if ten == "wc" and co == ["-l"]:
        return [str(len(dong))]
    raise ValueError(f"Bài này không có lệnh '{' '.join(tu)}'.")


def cot(d, ngan, k):
    phan = d.split(ngan)
    if len(phan) == 1:
        return d                        # không có dấu ngăn thì cut in cả dòng
    return phan[k - 1] if k <= len(phan) else ""


def so_dau(d):
    """Số đứng đầu dòng; không có số thì sort -n coi là 0."""
    m = re.match(r"\s*(-?\d+)", d)
    return int(m[1]) if m else 0


def gom_ke_nhau(dong):
    """uniq chỉ gộp các dòng giống nhau nằm liền nhau."""
    nhom = []
    for d in dong:
        if nhom and nhom[-1][1] == d:
            nhom[-1][0] += 1
        else:
            nhom.append([1, d])
    return nhom


def chuan_hoa(hien_tai, duong_dan):
    """Đổi thành đường dẫn tuyệt đối, không còn . và .."""
    if not duong_dan.startswith("/"):
        duong_dan = hien_tai + "/" + duong_dan
    ngan_xep = []
    for phan in duong_dan.split("/"):
        if phan == "..":
            if ngan_xep:
                ngan_xep.pop()          # ở / rồi thì .. vẫn là /
        elif phan not in ("", "."):
            ngan_xep.append(phan)
    return "/" + "/".join(ngan_xep)


def trong_thu_muc(goc, xin):
    """Tệp khách xin có nằm trong thư mục web không? So sau khi đã chuẩn hoá."""
    that = chuan_hoa(goc, xin.lstrip("/"))
    return that, that == goc or that.startswith(goc + "/")


def ra_chu(quyen):
    """Quyền dạng số thành chữ: 0o754 là rwxr-xr--."""
    chu = ""
    for dich in (6, 3, 0):
        ba_bit = quyen >> dich & 7
        chu += "r" if ba_bit & 4 else "-"
        chu += "w" if ba_bit & 2 else "-"
        chu += "x" if ba_bit & 1 else "-"
    return chu


def duoc_phep(quyen, chu, nhom, ai, cac_nhom, can):
    """can: 4 đọc, 2 ghi, 1 chạy. Chỉ một bộ ba bit được xét."""
    if ai == "root":
        return can != 1 or quyen & 0o111 != 0
    if ai == chu:
        bit = quyen >> 6                # là chủ thì không xét tới nhóm nữa
    elif nhom in cac_nhom:
        bit = quyen >> 3
    else:
        bit = quyen
    return bit & can != 0


def quyen_moi(umask):
    """Tệp mới bắt đầu từ 666, thư mục mới từ 777; umask tắt bớt bit."""
    return 0o666 & ~umask, 0o777 & ~umask


def gui_tin_hieu(tt, pid, tin_hieu):
    """tt: pid -> tiến trình. SIGTERM có thể bị chặn, SIGKILL và SIGSTOP thì không."""
    if pid not in tt:
        return "không có tiến trình này"
    t = tt[pid]
    if pid == 1:
        return "nhân hệ điều hành bảo vệ PID 1"
    if tin_hieu == 19:
        t["trang_thai"] = "T"
        return "tạm dừng"
    if tin_hieu == 18:
        t["trang_thai"] = "S"
        return ket_thuc(tt, pid) if t["cho_tat"] else "chạy tiếp"
    if tin_hieu == 15 and t["chan"]:
        return "chương trình bỏ qua SIGTERM"
    if tin_hieu == 15 and t["trang_thai"] == "T":
        t["cho_tat"] = True
        return "đang dừng nên SIGTERM phải chờ"
    return ket_thuc(tt, pid)


def ket_thuc(tt, pid):
    del tt[pid]
    for con in tt.values():
        if con["cha"] == pid:
            con["cha"] = 1              # con mồ côi được PID 1 nhận
    return "kết thúc"


def cay_tien_trinh(tt, goc, bac=0):
    """Như pstree: in tiến trình rồi tới các con của nó, thụt vào một bậc."""
    dong = ["  " * bac + f"{goc} {tt[goc]['ten']}"]
    for pid in sorted(tt):
        if tt[pid]["cha"] == goc:
            dong += cay_tien_trinh(tt, pid, bac + 1)
    return dong


def mo_rong(chu, bien):
    """Thay $X, ${X:-mặc định}, ${X#mẫu}, ${X##mẫu}, ${X%mẫu}, ${X%%mẫu}."""
    ra, i = "", 0
    for m in re.finditer(r"\$(?:(\w+)|\{(\w+)(?:(:-|##?|%%?)([^}]*))?\})", chu):
        gia_tri = bien.get(m[1] or m[2], "")
        if m[3] == ":-":
            gia_tri = gia_tri or m[4]   # chưa đặt hoặc rỗng thì dùng giá trị mặc định
        elif m[3]:
            gia_tri = cat_bot(gia_tri, m[4], m[3])
        ra += chu[i:m.start()] + gia_tri
        i = m.end()
    return ra + chu[i:]


def cat_bot(chu, mau, dau):
    """# cắt ở đầu, % cắt ở cuối; viết một dấu thì cắt ngắn nhất, hai dấu thì dài nhất."""
    n = len(chu)
    for k in range(n + 1) if len(dau) == 1 else range(n, -1, -1):
        if dau[0] == "#" and fnmatchcase(chu[:k], mau):
            return chu[k:]
        if dau[0] == "%" and fnmatchcase(chu[n - k:], mau):
            return chu[:n - k]
    return chu


def soat_tai_khoan(passwd, shadow, hom_nay):
    """Đọc /etc/passwd (7 cột) và /etc/shadow (9 cột), trả về [(tài khoản, vấn đề)]."""
    bi_mat, loi = {}, []
    for dong in shadow:
        o = dong.split(":")
        bi_mat[o[0]] = o
    for dong in passwd:
        ten, _, uid, _, _, _, vo = dong.split(":")
        if uid == "0" and ten != "root":
            loi.append((ten, "có UID 0, tức là có quyền root"))
        if ten not in bi_mat:
            loi.append((ten, "không có dòng trong shadow"))
            continue
        _, bam, doi_ngay, _, toi_da, _, _, het_han, _ = bi_mat[ten]
        if vo.endswith("nologin") or bam[:1] in ("!", "*"):
            continue                    # tài khoản không đăng nhập bằng mật khẩu được
        if bam == "":
            loi.append((ten, "không có mật khẩu"))
        elif bam.startswith("$1$"):
            loi.append((ten, "băm bằng MD5 đã lỗi thời"))
        if doi_ngay and toi_da and int(doi_ngay) + int(toi_da) < hom_nay:
            loi.append((ten, "mật khẩu quá hạn đổi"))
        if het_han and int(het_han) <= hom_nay:
            loi.append((ten, "tài khoản đã hết hạn"))
    return loi


# ==============================================================================
# MẠNG
# ==============================================================================

def ip_ra_so(ip):
    so = 0
    for phan in ip.split("."):
        so = so * 256 + int(phan)
    return so


def so_ra_ip(so):
    phan = []
    for _ in range(4):
        phan.insert(0, str(so % 256))
        so //= 256
    return ".".join(phan)


def mang_con(ip, k):
    """k bit đầu là phần mạng. Trả về mặt nạ, địa chỉ mạng, địa chỉ quảng bá (dạng số)."""
    phan_may = 2 ** (32 - k) - 1        # các bit phần máy đều bằng 1
    mat_na = 2 ** 32 - 1 - phan_may
    mang = ip_ra_so(ip) & mat_na
    return mat_na, mang, mang | phan_may


def cung_mang(ip, mang, mat_na):
    return ip_ra_so(ip) & mat_na == mang


def phien_tcp(dang_nghe, cong, du_lieu, x, y, co):
    """Các gói của một phiên: bắt tay ba bước, gửi dữ liệu, đóng. x, y: số thứ tự ban đầu của hai bên."""
    goi = [("máy khách", "SYN", x, 0, b"")]
    if cong not in dang_nghe:
        goi.append(("máy chủ", "RST, ACK", 0, x + 1, b""))
        return goi
    goi.append(("máy chủ", "SYN, ACK", y, x + 1, b""))
    x, y = x + 1, y + 1                 # cờ SYN chiếm một số thứ tự
    goi.append(("máy khách", "ACK", x, y, b""))
    for i in range(0, len(du_lieu), co):
        phan = du_lieu[i:i + co]
        goi.append(("máy khách", "PSH, ACK", x, y, phan))
        x += len(phan)
        goi.append(("máy chủ", "ACK", y, x, b""))
    goi.append(("máy khách", "FIN, ACK", x, y, b""))
    goi.append(("máy chủ", "FIN, ACK", y, x + 1, b""))
    goi.append(("máy khách", "ACK", x + 1, y + 1, b""))
    return goi


def giai_ma_ip(goi):
    """20 byte đầu của gói IPv4. Số nhiều byte trên mạng viết byte lớn trước."""
    dai = (goi[0] & 0x0F) * 4           # nửa thấp: độ dài header, đơn vị 4 byte
    return {
        "phiên bản": goi[0] >> 4,       # nửa cao của byte đầu
        "độ dài header": dai,
        "tổng độ dài": goi[2] * 256 + goi[3],
        "định danh": goi[4] * 256 + goi[5],
        "TTL": goi[8],
        "giao thức": {1: "ICMP", 6: "TCP", 17: "UDP"}.get(goi[9], str(goi[9])),
        "nguồn": ".".join(str(b) for b in goi[12:16]),
        "đích": ".".join(str(b) for b in goi[16:20]),
        "checksum đúng": tong_bu(goi[:dai]) == 0,
    }


def tong_bu(b):
    """Cộng từng cặp byte, phần tràn cộng vòng lại, rồi đảo bit. Header nguyên vẹn cho 0."""
    tong = 0
    for i in range(0, len(b), 2):
        tong += b[i] * 256 + b[i + 1]
        tong = (tong & 0xFFFF) + (tong >> 16)
    return 0xFFFF - tong


def quet_cong(may, cac_cong, cho_phep):
    """may: (giao thức, cổng) -> 'nghe' hoặc 'chan'. Trả về [(cổng, trả lời, trạng thái, cần đóng?)]."""
    kq = []
    for giao_thuc, cong in cac_cong:
        tra_loi = hoi_cong(may, giao_thuc, cong)
        if tra_loi == "SYN, ACK":
            trang_thai = "open"
        elif tra_loi in ("RST, ACK", "ICMP 3/3"):
            trang_thai = "closed"       # có trả lời: máy đang bật nhưng không ai nghe ở cổng này
        else:
            trang_thai = "filtered" if giao_thuc == "tcp" else "open|filtered"
        kq.append((f"{cong}/{giao_thuc}", tra_loi, trang_thai, trang_thai == "open" and (giao_thuc, cong) not in cho_phep))
    return kq


def hoi_cong(may, giao_thuc, cong):
    """Máy được hỏi trả lời thế nào; tường lửa chặn thì im lặng."""
    tinh_trang = may.get((giao_thuc, cong))
    if tinh_trang == "chan":
        return "—"
    if giao_thuc == "tcp":
        return "SYN, ACK" if tinh_trang == "nghe" else "RST, ACK"
    return "—" if tinh_trang == "nghe" else "ICMP 3/3"      # UDP không bắt tay nên dịch vụ có thể im lặng


def theo_doi_arp(ban_tin, tinh):
    """Mỗi bản tin nói 'IP này ở MAC này'. ARP không kiểm tra ai nói, nên phải tự soi thay đổi."""
    bang, doi = dict(tinh), []
    for ip, mac in ban_tin:
        cu = bang.get(ip)
        if cu is not None and cu != mac:
            doi.append((ip, cu, mac))
            if ip in tinh:
                continue                # mục tĩnh không bị ghi đè
        bang[ip] = mac
    chu = {}
    for ip, mac in bang.items():
        chu.setdefault(mac, []).append(ip)
    trung = {mac: ds for mac, ds in chu.items() if len(ds) > 1}
    return bang, doi, trung


def loc_goi(luat, goi):
    """Luật nào khớp trước thì dùng luật đó; không luật nào khớp thì chặn."""
    giao_thuc, cong, ip = goi
    for i, (viec, gt, c, mang, mat_na) in enumerate(luat, 1):
        if gt == giao_thuc and c == cong and cung_mang(ip, mang, mat_na):
            return viec, i
    return "deny", 0


# ==============================================================================
# MẬT KHẨU VÀ MÃ HOÁ
# ==============================================================================

def bam(mat_khau, muoi):
    return hashlib.sha256((muoi + mat_khau).encode()).hexdigest()[:16]


def bien_the(tu):
    """Các cách viết lại hay gặp: pa$$word thay cho password."""
    kq = [tu]
    for thuong, la in (("s", "$"), ("a", "@"), ("o", "0")):
        moi = tu.replace(thuong, la)
        if moi not in kq:
            kq.append(moi)
    return kq


def soat_mat_khau(kho, tu_dien):
    """kho: [(tên, muối, giá trị băm)]. Tìm mật khẩu yếu bằng từ điển, đếm số lần phải băm."""
    yeu, bang, so_lan = [], {}, 0
    for ten, muoi, gia_tri in kho:
        if muoi not in bang:            # cùng muối thì dùng lại được bảng đã tính
            bang[muoi] = {}
            for tu in tu_dien:
                for t in bien_the(tu):
                    bang[muoi][bam(t, muoi)] = t
                    so_lan += 1
        if gia_tri in bang[muoi]:
            yeu.append((ten, bang[muoi][gia_tri]))
    return yeu, so_lan


def do_manh(mat_khau, pho_bien, toc_do):
    """Số cách thử khi vét cạn và số giây trung bình để tìm ra."""
    bang_chu = 0
    if any(c.islower() for c in mat_khau):
        bang_chu += 26
    if any(c.isupper() for c in mat_khau):
        bang_chu += 26
    if any(c.isdigit() for c in mat_khau):
        bang_chu += 10
    if any(not c.isalnum() for c in mat_khau):
        bang_chu += 33                  # 32 dấu câu trên bàn phím và dấu cách
    so_cach = bang_chu ** len(mat_khau)
    giay = so_cach // (2 * toc_do)
    if mat_khau.lower() in pho_bien:
        return so_cach, 0, "có trong từ điển"
    if len(mat_khau) < 15:
        return so_cach, giay, "ngắn hơn 15 ký tự"
    return so_cach, giay, "đạt"


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def dung_lai_iv(goi, k, ro_k):
    """goi: [(iv, bản mã)]. Biết bản rõ của gói k là đọc được mọi gói cùng iv, không cần khoá."""
    iv_k, ma_k = goi[k]
    dong_khoa = xor(ma_k, ro_k)         # bản mã ⊕ bản rõ = dòng khoá
    doc_duoc = []
    for i, (iv, ma) in enumerate(goi):
        if i != k and iv == iv_k:
            doc_duoc.append((i, xor(ma, dong_khoa)))
    return doc_duoc


def tao_khoa(p, q, e):
    """Khoá công khai (n, e), khoá riêng (n, d)."""
    n, phi = p * q, (p - 1) * (q - 1)
    return n, nghich_dao(e, phi)


def nghich_dao(e, m):
    """d sao cho e·d chia m dư 1 (Euclid mở rộng)."""
    a, b, u, v = e, m, 1, 0
    while b:
        thuong = a // b
        a, b = b, a - thuong * b
        u, v = v, u - thuong * v
    if a != 1:
        raise ValueError("e phải nguyên tố cùng nhau với (p − 1)(q − 1).")
    return u % m


def luy_thua_du(a, k, n):
    """a^k mod n bằng cách bình phương liên tiếp."""
    kq = 1
    while k:
        if k % 2:
            kq = kq * a % n
        a = a * a % n
        k //= 2
    return kq


def gui_lai(tin, khoa_phien, n, e):
    """Mã hoá lai: tin dài mã bằng khoá phiên, chỉ khoá phiên mới mã bằng RSA."""
    ma = [b ^ khoa_phien for b in tin]  # mã đối xứng đồ chơi, thực tế là AES
    return luy_thua_du(khoa_phien, e, n), ma


def nhan_lai(khoa_ma, ma, n, d):
    khoa_phien = luy_thua_du(khoa_ma, d, n)
    return bytes(b ^ khoa_phien for b in ma)


def ky(khoa, noi_dung):
    return hmac.new(khoa, noi_dung.encode(), "sha256").hexdigest()[:16]


class MayChu:
    """Nhận yêu cầu đã ký; mỗi số dùng một lần chỉ được nhận một lần trong thời hạn."""

    def __init__(self, khoa, han):
        self.khoa = khoa
        self.han = han
        self.da_dung = {}

    def nhan(self, bay_gio, noi_dung, so, luc_gui, chu_ky):
        dung = ky(self.khoa, f"{noi_dung}|{so}|{luc_gui}")
        if not hmac.compare_digest(dung, chu_ky):
            return "sai chữ ký"
        if not 0 <= bay_gio - luc_gui <= self.han:
            return "hết hạn"
        self.da_dung = {s: t for s, t in self.da_dung.items() if bay_gio - t <= self.han}
        if so in self.da_dung:
            return "phát lại"
        self.da_dung[so] = luc_gui
        return "nhận"


# ==============================================================================
# WEB VÀ NGƯỜI DÙNG
# ==============================================================================

def tach_tu(sql):
    """Cắt câu điều kiện thành từ: chuỗi trong nháy đơn, tên, số, dấu. Sau -- là chú thích."""
    tu, i = [], 0
    while i < len(sql):
        c = sql[i]
        if c.isspace():
            i += 1
        elif sql.startswith("--", i):
            break
        elif c == "'":
            i, chu = i + 1, ""
            while i < len(sql) and (sql[i] != "'" or sql[i + 1:i + 2] == "'"):
                chu += sql[i]
                i += 2 if sql[i] == "'" else 1      # '' trong chuỗi là một dấu nháy
            if i == len(sql):
                raise ValueError("Lỗi cú pháp: thiếu dấu nháy đóng.")
            tu.append(("chuỗi", chu))
            i += 1
        elif c.isalnum() or c == "_":
            dau = i
            while i < len(sql) and (sql[i].isalnum() or sql[i] == "_"):
                i += 1
            tu.append(("tên", sql[dau:i]))
        else:
            tu.append(("dấu", c))
            i += 1
    return tu


def thoa(tu, dong):
    """Điều kiện có đúng với dòng này không? AND tính trước OR."""
    hoac, va = False, True
    for i in range(0, len(tu), 4):
        phep = tu[i:i + 4]
        if len(phep) < 3 or phep[1] != ("dấu", "="):
            raise ValueError("Lỗi cú pháp trong câu điều kiện.")
        va = va and gia_tri(phep[0], dong) == gia_tri(phep[2], dong)
        noi = phep[3][1].upper() if len(phep) == 4 and phep[3][0] == "tên" else ""
        if len(phep) == 4 and (noi not in ("AND", "OR") or i + 4 == len(tu)):
            raise ValueError("Lỗi cú pháp trong câu điều kiện.")
        if noi != "AND":
            hoac, va = hoac or va, True
    return hoac


def gia_tri(tu, dong):
    loai, chu = tu
    return dong.get(chu, chu) if loai == "tên" else chu


def tim_noi_chuoi(bang, ten, mat_khau):
    """Cách sai: ghép thẳng chữ người dùng gõ vào câu lệnh."""
    sql = "ten = '" + ten + "' AND mat_khau = '" + mat_khau + "'"
    tu = tach_tu(sql)
    return tu, [d["ten"] for d in bang if thoa(tu, d)]


def tim_tham_so(bang, ten, mat_khau):
    """Cách đúng: tách câu lệnh trước, rồi mới đặt dữ liệu vào chỗ dấu ?."""
    tu, du_lieu = tach_tu("ten = ? AND mat_khau = ?"), [ten, mat_khau]
    for i in range(len(tu)):
        if tu[i] == ("dấu", "?"):
            tu[i] = ("chuỗi", du_lieu.pop(0))
    return tu, [d["ten"] for d in bang if thoa(tu, d)]


def may_chu_cua(url):
    """Phần tên máy thật sự được nối tới: sau @ cuối cùng, trước dấu : hoặc /."""
    con_lai = url.split("://", 1)[-1]
    for dau in "/?#":
        con_lai = con_lai.split(dau, 1)[0]
    return con_lai.rsplit("@", 1)[-1].split(":", 1)[0].lower()


def khac_biet(a, b):
    """Số lần thêm, bớt, đổi một ký tự ít nhất để biến a thành b."""
    truoc = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        nay = [i]
        for j in range(1, len(b) + 1):
            nay.append(min(truoc[j] + 1, nay[j - 1] + 1, truoc[j - 1] + (a[i - 1] != b[j - 1])))
        truoc = nay
    return truoc[-1]


def soat_url(url, tin_cay):
    """Các dấu hiệu lừa đảo của một địa chỉ web; rỗng nghĩa là đúng tên miền tin cậy."""
    may, dau_hieu = may_chu_cua(url), []
    if not url.startswith("https://"):
        dau_hieu.append("không dùng https")
    for t in tin_cay:
        if may == t or may.endswith("." + t):
            return dau_hieu
    dau_hieu.append("tên miền lạ")
    if "@" in url.split("://", 1)[-1].split("/", 1)[0]:
        dau_hieu.append("có @ để che tên miền thật")
    if may.replace(".", "").isdigit():
        dau_hieu.append("dùng địa chỉ IP thay cho tên")
    if "xn--" in may:
        dau_hieu.append("có ký tự nhìn giống chữ Latin")
    for t in tin_cay:
        if t in may:
            dau_hieu.append("tên tin cậy chỉ là phần đầu")
        elif khac_biet(may, t) <= 2:
            dau_hieu.append("gần giống tên tin cậy")
    return dau_hieu


# ==============================================================================
# PHÁT HIỆN VÀ BẢO VỆ
# ==============================================================================

def soi_dang_nhap(su_kien, nguong, cua_so):
    """Mỗi IP giữ các lần sai trong cua_so giây gần nhất; đủ nguong lần thì báo."""
    gan_day, da_bao, canh_bao = {}, set(), []
    for luc, ip, dung in su_kien:
        sai = gan_day.setdefault(ip, [])
        while sai and sai[0] <= luc - cua_so:
            sai.pop(0)                  # quá cũ, không tính nữa
        if not dung:
            sai.append(luc)
            if len(sai) >= nguong and ip not in da_bao:
                da_bao.add(ip)
                canh_bao.append((luc, ip, "dò mật khẩu"))
        elif len(sai) >= nguong:
            canh_bao.append((luc, ip, "vào được sau nhiều lần sai"))
    return canh_bao


def chup(tep):
    """tep: tên -> (quyền, nội dung). Giữ lại dấu vân tay của từng tệp."""
    return {ten: (len(nd.encode()), quyen, hashlib.sha256(nd.encode()).hexdigest()) for ten, (quyen, nd) in tep.items()}


def so_ban_chup(goc, nay):
    """Mã như rpm -V: S khác kích thước, M khác quyền, 5 khác giá trị băm, dấu chấm là không đổi."""
    khac = []
    for ten in sorted(goc.keys() | nay.keys()):
        if ten not in nay:
            khac.append((ten, "mất"))
        elif ten not in goc:
            khac.append((ten, "mới"))
        elif goc[ten] != nay[ten]:
            ma = ""
            for chu, cu, moi in zip("SM5", goc[ten], nay[ten]):
                ma += "." if cu == moi else chu
            khac.append((ten, ma))
    return khac


def selinux(yeu_cau, luat, che_do):
    """Quyền tệp thường (DAC) xét trước; qua được mới xét luật SELinux."""
    nguon, dich, viec, dac = yeu_cau
    if not dac:
        return False, "quyền tệp chặn"
    if che_do == "disabled":
        return True, "SELinux tắt"
    if viec in luat.get((nguon, dich), ()):
        return True, "có luật cho phép"
    if che_do == "permissive":
        return True, "chỉ ghi nhật ký"
    return False, "SELinux chặn"


def ai_cung_sua(tep, quyen):
    """Đường dẫn đầu tiên mà mọi người ghi được, tính từ / tới tệp; None nếu an toàn."""
    phan = tep.strip("/").split("/")
    for k in range(1, len(phan) + 1):
        d = "/" + "/".join(phan[:k])
        q = quyen.get(d, 0o755)
        dinh = q & 0o1000 and k < len(phan)     # sticky: không xoá hay đổi tên được tệp của người khác
        if q & 0o002 and not dinh:
            return d
    return None


def soat_leo_thang(dich_vu, quyen, suid_quen):
    """Dịch vụ quyền cao chạy tệp mà người thường sửa được, và tệp SUID lạ."""
    loi = []
    for ten, chu, tep in dich_vu:
        if chu != "root":
            continue
        cho = ai_cung_sua(tep, quyen)
        if cho:
            loi.append((ten, f"ai cũng ghi được {cho}"))
    for tep, q in quyen.items():
        if q & 0o4000 and tep not in suid_quen:
            loi.append((tep, "SUID lạ"))
    return loi


def tim_lien_lac_deu(ket_noi, it_nhat, nguong):
    """ket_noi: (máy, đích) -> các thời điểm. Khoảng cách gần như bằng nhau là dấu hiệu của máy, không phải người."""
    nghi = []
    for cap, luc in ket_noi.items():
        if len(luc) < it_nhat:
            continue
        khoang = [luc[i + 1] - luc[i] for i in range(len(luc) - 1)]
        tb = sum(khoang) / len(khoang)
        lech = sum(abs(k - tb) for k in khoang) / len(khoang)
        if 100 * lech <= nguong * tb:   # độ lệch trung bình không quá nguong %
            nghi.append((*cap, round(tb, 1), round(100 * lech / tb, 1)))
    return nghi


def tien_trinh_an(danh_sach, quet_duoc):
    """Hỏi hệ điều hành và tự quét bộ nhớ phải cho cùng kết quả; chỗ khác nhau là tiến trình bị giấu."""
    an = []
    for pid in quet_duoc:
        if pid not in danh_sach:
            an.append(pid)
    return an


def dong_ho(tt, pid):
    """Lần theo tiến trình cha: ai đã mở chương trình này?"""
    chuoi_cha = []
    while pid in tt and pid not in chuoi_cha:
        chuoi_cha.append(pid)
        pid = tt[pid][0]
    return [tt[p][1] for p in chuoi_cha]


def sai_cha(tt, cha_dung):
    """Chương trình hệ thống luôn do một cha cố định mở; cha khác là giả mạo."""
    return [pid for pid, (cha, ten) in tt.items() if ten in cha_dung and (cha not in tt or tt[cha][1] != cha_dung[ten])]


# ==============================================================================
# ĐỌC THAM SỐ VÀ CHẠY
# ==============================================================================

def _cac_dong(p, ten, mac_dinh, toi_da=1200, so_dong=40):
    ds = [d.strip() for d in chuoi(p, ten, mac_dinh, toi_da).splitlines() if d.strip()]
    if len(ds) > so_dong:
        raise ValueError(f"Tối đa {so_dong} dòng.")
    return ds


def _so(chu, lo=0, hi=10 ** 9):
    if not re.fullmatch(r"[0-9]{1,10}", chu) or not lo <= int(chu) <= hi:
        raise ValueError(f"'{chu}' phải là số nguyên từ {lo} tới {hi}.")
    return int(chu)


def _cot(dong, n, mau):
    o = dong.split()
    if len(o) != n:
        raise ValueError(f"Dòng '{dong}' sai định dạng. Ví dụ: {mau}")
    return o


def _ip(chu):
    if not re.fullmatch(r"[0-9]{1,3}(\.[0-9]{1,3}){3}", chu) or any(int(x) > 255 for x in chu.split(".")):
        raise ValueError(f"'{chu}' không phải địa chỉ IPv4.")
    return chu


def _bat_phan(chu):
    if not re.fullmatch(r"[0-7]{3,4}", chu):
        raise ValueError(f"'{chu}' không phải quyền dạng số, ví dụ 640.")
    return int(chu, 8)


def _cong(chu):
    m = re.fullmatch(r"(\d{1,5})/(tcp|udp)", chu)
    if not m:
        raise ValueError(f"Cổng '{chu}' sai định dạng. Ví dụ: 22/tcp")
    return m[2], _so(m[1], 1, 65535)


_KE_HOACH = "web 5 4 6\nemail 4 3 4\ntuong_lua 5 2 3\nmay_in 1 3 2\ndoi_tac 5 5 5"


def _chay_ke_hoach(p):
    he_thong = []
    for d in _cac_dong(p, "he_thong", _KE_HOACH):
        ten, a, b, c = _cot(d, 4, "web 5 4 6")
        he_thong.append((ten, _so(a, 1, 5), _so(b, 1, 5), _so(c, 1, 1000)))
    lich, ngoai, du = lap_ke_hoach(he_thong, chuoi(p, "pham_vi", "web email tuong_lua may_in").split(), so_nguyen(p, "gio", 12, 0, 10000))
    return {"so_luong": len(lich), "cong_thuc": f"Số hệ thống thử được, còn dư {du} giờ",
            "bang": {"cot": ["Thứ tự", "Hệ thống", "Rủi ro", "Số giờ"], "hang": [[i, *h] for i, h in enumerate(lich, 1)]},
            "ghi_chu": f"Ngoài phạm vi được phép: {', '.join(ngoai) or '—'}"}


_LOG = ("Failed password for root from 10.0.0.9\nFailed password for an from 10.0.0.7\nAccepted password for an from 10.0.0.7\n"
        "Failed password for admin from 10.0.0.9\nFailed password for root from 10.0.0.9\nFailed password for test from 10.0.0.8\nAccepted password for binh from 10.0.0.5")
_ONG = "grep Failed | cut -d' ' -f6 | sort | uniq -c | sort -rn | head -2"


def _chay_ong(p):
    dong = _cac_dong(p, "van_ban", _LOG, 2000)
    lenh = chuoi(p, "lenh", _ONG)
    try:
        cac = [shlex.split(x) for x in lenh.split("|")]
    except ValueError:
        raise ValueError("Thiếu dấu nháy đóng trong lệnh.")
    if not all(cac) or len(cac) > 10 or any(x[0] == "cut" and not re.fullmatch(r"-f[1-9]\d?", x[-1]) for x in cac):
        raise ValueError("Dây lệnh sai định dạng. Ví dụ: grep Failed | cut -d' ' -f6")
    ra = chay_ong(dong, lenh)
    return {"so_luong": len(ra), "cong_thuc": "Số dòng in ra", "ket_qua": ra or ["—"]}


def _chay_duong_dan(p):
    goc = chuoi(p, "goc", "/var/www/html", 100)
    if not goc.startswith("/") or chuan_hoa("/", goc) != goc or goc == "/":
        raise ValueError("Thư mục gốc phải là đường dẫn tuyệt đối, ví dụ /var/www/html")
    hang = []
    for xin in _cac_dong(p, "xin", "anh/meo.png\n../../../etc/passwd\nanh/../index.html\n/../html2/bi_mat.txt\n./"):
        that, duoc = trong_thu_muc(goc, xin)
        hang.append([xin, that, "cho đọc" if duoc else "chặn"])
    return {"so_luong": sum(h[2] == "chặn" for h in hang), "cong_thuc": f"Số yêu cầu bị chặn trên {len(hang)} yêu cầu",
            "bang": {"cot": ["Khách xin", "Đường dẫn thật", "Quyết định"], "hang": hang}}


def _chay_quyen(p):
    quyen, umask = _bat_phan(chuoi(p, "quyen", "640").strip()), _bat_phan(chuoi(p, "umask", "022").strip())
    chu, nhom, ai = (chuoi(p, k, m, 40).strip() for k, m in (("chu", "joe"), ("nhom", "sales"), ("ai", "an")))
    cac_nhom = chuoi(p, "cac_nhom", "sales dev", 200).split()
    kq = [(ten, duoc_phep(quyen, chu, nhom, ai, cac_nhom, bit)) for ten, bit in (("đọc", 4), ("ghi", 2), ("chạy", 1))]
    tep, tm = quyen_moi(umask)
    return {"so_luong": sum(d for _, d in kq), "cong_thuc": f"Số quyền mà {ai} có trên tệp {ra_chu(quyen)} {chu} {nhom}",
            "bang": {"cot": ["Việc", "Được không"], "hang": [[t, "được" if d else "không được"] for t, d in kq]},
            "ghi_chu": f"Với umask {umask:03o}: tệp mới {tep:03o} ({ra_chu(tep)}), thư mục mới {tm:03o} ({ra_chu(tm)})"}


_TT = "1 0 systemd\n812 1 sshd\n1833 1 gnome-shell\n4732 1833 bash\n10432 4732 bigcommand\n10440 10432 con_1\n10441 4732 !cung_dau"
_TEN_TIN = {"1": 1, "HUP": 1, "9": 9, "KILL": 9, "15": 15, "TERM": 15, "18": 18, "CONT": 18, "19": 19, "STOP": 19}


def _chay_tien_trinh(p):
    tt = {}
    for d in _cac_dong(p, "tien_trinh", _TT):
        a, b, ten = _cot(d, 3, "812 1 sshd")
        pid, cha = _so(a, 1), _so(b)
        if pid in tt or (cha not in tt if tt else (pid, cha) != (1, 0)):
            raise ValueError("Dòng đầu phải là 1 0 tên; mỗi PID ghi một lần, cha ghi trước con.")
        tt[pid] = {"cha": cha, "ten": ten.lstrip("!"), "trang_thai": "S", "chan": ten[0] == "!", "cho_tat": False}
    hang = []
    for d in _cac_dong(p, "lenh", "kill 10432\nkill 10441\nkill -9 10441\nkill -STOP 4732\nkill 4732\nkill -CONT 4732"):
        m = re.fullmatch(r"kill(?: -(?:SIG)?(\w+))? (\d{1,9})", d)
        if not m or (m[1] or "15") not in _TEN_TIN or _TEN_TIN[m[1] or "15"] == 1:
            raise ValueError(f"Lệnh '{d}' không dùng được. Ví dụ: kill 812, kill -9 812, kill -STOP 812")
        hang.append([d, gui_tin_hieu(tt, int(m[2]), _TEN_TIN[m[1] or "15"])])
    return {"so_luong": len(tt), "cong_thuc": "Số tiến trình còn lại", "ket_qua": cay_tien_trinh(tt, 1),
            "bang": {"cot": ["Lệnh gõ vào", "Điều xảy ra"], "hang": hang}}


_BIEN_MAU = ("MYFILENAME=/home/digby/myfile.txt\nFILE=${MYFILENAME##*/}\nDIR=${MYFILENAME%/*}\nNAME=${FILE%.*}\nEXTENSION=${FILE##*.}\n"
             "THIS=Example\nTHIS=${THIS:-Not Set}\nTHAT=${THAT:-Not Set}")


def _chay_bien_shell(p):
    bien, hang = {}, []
    for d in _cac_dong(p, "ma", _BIEN_MAU):
        ten, dau, phai = d.partition("=")
        if not dau or not re.fullmatch(r"[A-Za-z_]\w*", ten):
            raise ValueError(f"Dòng '{d}' phải có dạng TÊN=giá trị.")
        bien[ten] = mo_rong(phai, bien)[:1000]
        hang.append([d, bien[ten]])
    return {"so_luong": len(bien), "cong_thuc": "Số biến đã đặt", "bang": {"cot": ["Dòng lệnh", "Giá trị sau khi mở rộng"], "hang": hang}}


_PASSWD = ("root:x:0:0:root:/root:/bin/bash\ndaemon:x:2:2:daemon:/sbin:/usr/sbin/nologin\nan:x:1000:1000:An:/home/an:/bin/bash\n"
           "binh:x:1001:1001:Binh:/home/binh:/bin/bash\nhotro:x:0:1002:Ho tro:/home/hotro:/bin/bash\nthuctap:x:1003:1003:Thuc tap:/home/thuctap:/bin/bash")
_SHADOW = ("root:$y$j9T$abc:20400:0:99999:7:::\ndaemon:*:20000:0:99999:7:::\nan:$y$j9T$def:20430:5:30:7:::\nbinh:$1$xyz$123:20300:5:30:7:::\n"
           "hotro::20440:0:99999:7:::\nthuctap:$6$k$456:20440:0:90:7::20441:")


def _chay_tai_khoan(p):
    passwd, shadow = _cac_dong(p, "passwd", _PASSWD, 3000), _cac_dong(p, "shadow", _SHADOW, 3000)
    for ds, n, ten in ((passwd, 7, "passwd"), (shadow, 9, "shadow")):
        for d in ds:
            if d.count(":") != n - 1:
                raise ValueError(f"Mỗi dòng {ten} phải có {n} cột ngăn bởi dấu hai chấm: '{d}'")
    for d in shadow:
        for c in d.split(":")[2:8]:
            if c:
                _so(c)
    loi = soat_tai_khoan(passwd, shadow, so_nguyen(p, "hom_nay", 20446, 0, 10 ** 6))
    return {"so_luong": len(loi), "cong_thuc": f"Số vấn đề trên {len(passwd)} tài khoản",
            "bang": {"cot": ["Tài khoản", "Vấn đề"], "hang": [list(x) for x in loi]}, "ket_qua": [] if loi else ["Không thấy vấn đề."]}


def _chay_mang_con(p):
    ip, k = _ip(chuoi(p, "ip", "192.168.1.231").strip()), so_nguyen(p, "k", 24, 0, 32)
    mat_na, mang, quang_ba = mang_con(ip, k)
    so_may = 2 ** (32 - k) - (2 if k <= 30 else 0)
    hang = [[x, "có" if cung_mang(_ip(x), mang, mat_na) else "không"] for x in chuoi(p, "xet", "192.168.1.254 192.168.2.7 10.0.0.5").split()[:30]]
    return {"so_luong": so_may, "cong_thuc": f"Số địa chỉ dùng được cho máy trong mạng /{k}",
            "ket_qua": [f"Mặt nạ: {so_ra_ip(mat_na)}", f"Địa chỉ mạng: {so_ra_ip(mang)}", f"Địa chỉ quảng bá: {so_ra_ip(quang_ba)}"],
            "bang": {"cot": ["Địa chỉ", "Cùng mạng"], "hang": hang}}


def _chay_tcp(p):
    nghe = {_so(x, 1, 65535) for x in chuoi(p, "nghe", "22 80").split()}
    dl = chuoi(p, "du_lieu", "GET / HTTP/1.1", 200).encode()
    goi = phien_tcp(nghe, so_nguyen(p, "cong", 80, 1, 65535), dl, so_nguyen(p, "x", 1000, 0, 10 ** 9), so_nguyen(p, "y", 5000, 0, 10 ** 9), so_nguyen(p, "co", 8, 1, 1460))
    return {"so_luong": len(goi), "cong_thuc": "Số gói của phiên",
            "bang": {"cot": ["Bên gửi", "Cờ", "SEQ", "ACK", "Số byte"], "hang": [[a, b, s, k, len(d)] for a, b, s, k, d in goi]}}


_GOI = "45 00 00 54 ad cc 00 00 80 01 0a 17 68 14 d1 03 ac 10 9d 9d"


def _chay_goi_ip(p):
    try:
        goi = bytes.fromhex(chuoi(p, "goi", _GOI))
    except ValueError:
        raise ValueError("Gói phải viết bằng hệ 16, ví dụ 45 00 00 54")
    if len(goi) < 20 or not 5 <= goi[0] & 15 <= len(goi) // 4 or goi[0] >> 4 != 4:
        raise ValueError("Cần đủ header của một gói IPv4 (ít nhất 20 byte, byte đầu là 45).")
    kq = giai_ma_ip(goi)
    return {"so_luong": kq["tổng độ dài"], "cong_thuc": "Tổng độ dài gói, tính bằng byte",
            "bang": {"cot": ["Trường", "Giá trị"], "hang": [[k, {True: "có", False: "không"}[v] if isinstance(v, bool) else v] for k, v in kq.items()]}}


def _chay_quet_cong(p):
    may = {_cong(x): viec for viec, mac in (("nghe", "22/tcp 80/tcp 3306/tcp 53/udp"), ("chan", "23/tcp 161/udp")) for x in chuoi(p, viec, mac).split()[:60]}
    cac = [_cong(x) for x in chuoi(p, "hoi", "22/tcp 23/tcp 80/tcp 443/tcp 3306/tcp 53/udp 65212/udp").split()[:60]]
    kq = quet_cong(may, cac, {_cong(x) for x in chuoi(p, "cho_phep", "22/tcp 80/tcp").split()[:60]})
    return {"so_luong": sum(x[3] for x in kq), "cong_thuc": "Số cổng mở ngoài dự định, cần đóng",
            "bang": {"cot": ["Cổng", "Trả lời", "Trạng thái", "Việc cần làm"], "hang": [[a, b, c, "đóng dịch vụ này" if d else "—"] for a, b, c, d in kq]}}


_ARP = ("192.168.1.254 20:e5:64:c0:76:d0\n192.168.1.193 38:f9:d3:63:5c:48\n192.168.1.203 a4:5e:60:ee:17:5d\n"
        "192.168.1.254 a4:5e:60:ee:17:5d\n192.168.1.193 a4:5e:60:ee:17:5d")


def _doc_arp(d):
    ip, mac = _cot(d, 2, "192.168.1.254 20:e5:64:c0:76:d0")
    if not re.fullmatch(r"[0-9a-f]{2}(:[0-9a-f]{2}){5}", mac.lower()):
        raise ValueError(f"'{mac}' không phải địa chỉ MAC.")
    return _ip(ip), mac.lower()


def _chay_arp(p):
    tin = [_doc_arp(d) for d in _cac_dong(p, "ban_tin", _ARP)]
    bang, doi, trung = theo_doi_arp(tin, dict(_doc_arp(d) for d in _cac_dong(p, "tinh", "")))
    return {"so_luong": len(doi), "cong_thuc": "Số lần một IP đổi sang MAC khác",
            "bang": {"cot": ["Địa chỉ IP", "MAC cũ", "MAC mới"], "hang": [list(x) for x in doi]},
            "ket_qua": [f"{ip} → {mac}" for ip, mac in bang.items()],
            "ghi_chu": "; ".join(f"{mac} nhận nhiều IP: {', '.join(ds)}" for mac, ds in trung.items()) or "Mỗi MAC chỉ nhận một IP."}


def _chay_tuong_lua(p):
    luat, hang = [], []
    ds = _cac_dong(p, "luat", "deny 22/tcp from 192.168.1.66/32\nallow 22/tcp from 192.168.1.0/24\nallow 80/tcp from 0.0.0.0/0")
    for d in ds:
        m = re.fullmatch(r"(allow|deny|reject) (\S+) from ([\d.]+)/(\d{1,2})", d)
        if not m or int(m[4]) > 32:
            raise ValueError(f"Luật '{d}' sai định dạng. Ví dụ: allow 22/tcp from 192.168.1.0/24")
        mat_na, mang, _ = mang_con(_ip(m[3]), int(m[4]))
        luat.append((m[1], *_cong(m[2]), mang, mat_na))
    for d in _cac_dong(p, "goi", "22/tcp 192.168.1.10\n22/tcp 192.168.1.66\n22/tcp 203.0.113.9\n80/tcp 203.0.113.9\n3306/tcp 192.168.1.10"):
        c, ip = _cot(d, 2, "22/tcp 192.168.1.10")
        viec, i = loc_goi(luat, (*_cong(c), _ip(ip)))
        hang.append([d, viec, i or "mặc định"])
    return {"so_luong": sum(h[1] == "allow" for h in hang), "cong_thuc": f"Số gói được qua trên {len(hang)} gói",
            "bang": {"cot": ["Gói tới", "Quyết định", "Luật số"], "hang": hang}}


def _chay_bam(p):
    nguoi = [x.partition("=")[::2] for x in chuoi(p, "nguoi", "an=password binh=pa$$word chi=password dung=Mrci7yo!").split()[:20]]
    if not all(a and b for a, b in nguoi):
        raise ValueError("Viết mỗi người dạng tên=mật_khẩu, cách nhau bởi dấu cách.")
    co_muoi, tu_dien = so_nguyen(p, "muoi", 1, 0, 1), chuoi(p, "tu_dien", "123456 password qwerty hoalan").split()[:60]
    kho = [(ten, f"muoi{i}" if co_muoi else "", bam(mk, f"muoi{i}" if co_muoi else "")) for i, (ten, mk) in enumerate(nguoi)]
    yeu, so_lan = soat_mat_khau(kho, tu_dien)
    yeu = dict(yeu)
    return {"so_luong": so_lan, "cong_thuc": f"Số lần phải băm để soát {len(kho)} tài khoản",
            "bang": {"cot": ["Người dùng", "Giá trị băm được lưu", "Mật khẩu"], "hang": [[t, b, "yếu, cần đổi" if t in yeu else "không có trong từ điển"] for t, _, b in kho]}}


def _thoi_gian(giay):
    for dv, ten in ((31_536_000, "năm"), (86_400, "ngày"), (3600, "giờ")):
        if giay >= dv:
            so = giay // dv
            return f"{so} {ten}" if so < 10 ** 6 else f"hơn 10^{len(str(so)) - 1} {ten}"
    return f"{giay} giây"


def _chay_do_manh(p):
    toc_do = 10 ** so_nguyen(p, "toc_do", 9, 1, 15)
    pho_bien = chuoi(p, "pho_bien", "123456 password matkhau qwerty").split()
    hang = []
    for mk in chuoi(p, "mat_khau", "matkhau Mrci7yo! con-voi-xanh-nhay-mua-12").split()[:20]:
        if len(mk) > 60:
            raise ValueError("Mỗi mật khẩu dài tối đa 60 ký tự.")
        so, giay, nx = do_manh(mk, pho_bien, toc_do)
        hang.append([mk, len(mk), so.bit_length() - 1, _thoi_gian(giay), nx])
    return {"so_luong": sum(h[4] == "đạt" for h in hang), "cong_thuc": f"Số mật khẩu đạt trên {len(hang)} mật khẩu",
            "bang": {"cot": ["Mật khẩu", "Độ dài", "Số bit", "Thời gian vét cạn trung bình", "Nhận xét"], "hang": hang}}


def _rc4(khoa, n):
    s, j = list(range(256)), 0
    for i in range(256):
        j = (j + s[i] + khoa[i % len(khoa)]) % 256
        s[i], s[j] = s[j], s[i]
    i = j = 0
    ra = []
    for _ in range(n):
        i = (i + 1) % 256
        j = (j + s[i]) % 256
        s[i], s[j] = s[j], s[i]
        ra.append(s[(s[i] + s[j]) % 256])
    return bytes(ra)


def _chay_wep(p):
    khoa, ro = chuoi(p, "khoa", "bimat", 13).encode(), []
    for d in _cac_dong(p, "goi", "7 GET /index.html HTTP/1.1\n9 xin chao\n7 user=an&pass=1234\n8 tam biet\n7 hop luc 9h", 600, 20):
        iv, _, nd = d.partition(" ")
        ro.append((_so(iv, 0, 2 ** 24 - 1), nd.encode()))
    if not khoa or not ro:
        raise ValueError("Cần có khoá và ít nhất một gói.")
    k = so_nguyen(p, "k", 1, 1, len(ro)) - 1
    goi = [(iv, bytes(a ^ b for a, b in zip(nd, _rc4(iv.to_bytes(3, "big") + khoa, len(nd))))) for iv, nd in ro]
    doc = dict(dung_lai_iv(goi, k, ro[k][1]))
    return {"so_luong": len(doc), "cong_thuc": "Số gói đọc được mà không cần khoá",
            "bang": {"cot": ["Gói", "IV", "Bản mã", "Kẻ nghe lén đọc được"], "hang": [[i + 1, iv, ma.hex(), "bản rõ đã biết" if i == k else doc[i].decode("utf-8", "replace") if i in doc else "—"] for i, (iv, ma) in enumerate(goi)]},
            "ghi_chu": "IV chỉ có 24 bit: chọn ngẫu nhiên thì sau khoảng 4823 gói đã có một nửa khả năng trùng."}


def _chay_rsa(p):
    a, b = so_nguyen(p, "p", 61, 2, 9973), so_nguyen(p, "q", 53, 2, 9973)
    if a == b or any(x % i == 0 for x in (a, b) for i in range(2, int(x ** 0.5) + 1)):
        raise ValueError("p và q phải là hai số nguyên tố khác nhau.")
    e = so_nguyen(p, "e", 17, 3, 65537)
    n, d = tao_khoa(a, b, e)
    phien = so_nguyen(p, "phien", 65, 1, 255)
    if phien >= n:
        raise ValueError("Khoá phiên phải nhỏ hơn n = p·q.")
    tin = chuoi(p, "tin", "Gap luc 9h", 200).encode()
    khoa_ma, ma = gui_lai(tin, phien, n, e)
    return {"so_luong": khoa_ma, "cong_thuc": f"Khoá phiên {phien} sau khi mã bằng khoá công khai (n = {n}, e = {e})",
            "ket_qua": [f"Khoá riêng: d = {d}", f"Tin đã mã: {bytes(ma).hex()}", f"Bên nhận đọc được: {nhan_lai(khoa_ma, ma, n, d).decode()}"]}


def _chay_phien(p):
    khoa = b"khoa-bi-mat"
    may, hang = MayChu(khoa, so_nguyen(p, "han", 60, 0, 10 ** 6)), []
    truoc = 0
    for d in _cac_dong(p, "yeu_cau", "100 chuyen_5 a1 100\n105 xem_so_du b7 104\n130 chuyen_5 a1 100\n140 chuyen_5 c3 139 chuyen_500\n900 chuyen_5 a1 100"):
        o = d.split()
        if len(o) not in (4, 5):
            raise ValueError(f"Dòng '{d}' sai định dạng. Ví dụ: 100 chuyen_5 a1 100")
        luc, gui = _so(o[0], truoc), _so(o[3])
        truoc = luc
        kq = may.nhan(luc, o[-1] if len(o) == 5 else o[1], o[2], gui, ky(khoa, f"{o[1]}|{o[2]}|{gui}"))
        hang.append([luc, o[-1] if len(o) == 5 else o[1], o[2], gui, kq])
    return {"so_luong": sum(h[4] == "nhận" for h in hang), "cong_thuc": f"Số yêu cầu được nhận trên {len(hang)} yêu cầu",
            "bang": {"cot": ["Lúc nhận", "Nội dung tới nơi", "Số dùng một lần", "Lúc gửi", "Máy chủ quyết định"], "hang": hang}}


_NGUOI = [{"ten": "admin", "mat_khau": "x9!Kq"}, {"ten": "an", "mat_khau": "hoa123"}]


def _chay_sql(p):
    ten, mk, hang = chuoi(p, "ten", "an", 60), chuoi(p, "mk", "' OR '1'='1", 60), []
    for cach, ham in (("ghép chuỗi", tim_noi_chuoi), ("tham số ?", tim_tham_so)):
        try:
            tu, thay = ham(_NGUOI, ten, mk)
            hang.append([cach, len(tu), " ".join(repr(c) if l == "chuỗi" else c for l, c in tu), ", ".join(thay) or "—"])
        except ValueError as e:
            hang.append([cach, "—", str(e), "—"])
    return {"so_luong": 0 if hang[0][3] == "—" else hang[0][3].count(",") + 1, "cong_thuc": "Số tài khoản lọt qua ở cách ghép chuỗi",
            "bang": {"cot": ["Cách viết", "Số từ", "Câu điều kiện máy hiểu", "Tài khoản khớp"], "hang": hang}}


def _chay_lua_dao(p):
    tin_cay = [x.lower() for x in chuoi(p, "tin_cay", "nganhang.example truong.example").split()[:10]]
    hang = []
    for url in _cac_dong(p, "url", "https://nganhang.example/dang-nhap\nhttps://www.nganhang.example/\nhttps://nganhanq.example/dang-nhap\nhttps://nganhang.example.xac-minh.test/\n"
                         "https://nganhang.example@203.0.113.7/\nhttp://truong.example/", 2000, 20):
        if len(may_chu_cua(url)) > 80:
            raise ValueError("Tên miền dài tối đa 80 ký tự.")
        hang.append([url, may_chu_cua(url), "; ".join(soat_url(url, tin_cay)) or "không có"])
    return {"so_luong": sum(h[2] != "không có" for h in hang), "cong_thuc": f"Số địa chỉ có dấu hiệu lạ trên {len(hang)} địa chỉ",
            "bang": {"cot": ["Địa chỉ web", "Máy thật sự nối tới", "Dấu hiệu"], "hang": hang}}


_DANG_NHAP = "0 10.0.0.9 sai\n4 10.0.0.9 sai\n5 10.0.0.7 sai\n9 10.0.0.9 sai\n12 10.0.0.7 dung\n15 10.0.0.9 sai\n21 10.0.0.9 dung\n200 10.0.0.7 sai"


def _chay_nhat_ky(p):
    sk, truoc = [], 0
    for d in _cac_dong(p, "su_kien", _DANG_NHAP, 3000, 200):
        luc, ip, kq = _cot(d, 3, "4 10.0.0.9 sai")
        truoc = _so(luc, truoc)
        if kq not in ("dung", "sai"):
            raise ValueError("Cột cuối phải là dung hoặc sai.")
        sk.append((truoc, _ip(ip), kq == "dung"))
    cb = soi_dang_nhap(sk, so_nguyen(p, "nguong", 4, 1, 100), so_nguyen(p, "cua_so", 60, 1, 10 ** 6))
    return {"so_luong": len(cb), "cong_thuc": f"Số cảnh báo trên {len(sk)} lần đăng nhập",
            "bang": {"cot": ["Giây thứ", "Địa chỉ IP", "Cảnh báo"], "hang": [list(x) for x in cb]}, "ket_qua": [] if cb else ["Không có cảnh báo."]}


def _doc_tep(p, khoa, mac):
    tep = {}
    for d in _cac_dong(p, khoa, mac):
        o = d.split(None, 2)
        if len(o) < 2:
            raise ValueError(f"Dòng '{d}' sai định dạng. Ví dụ: /etc/hosts 644 nội dung")
        tep[o[0]] = (_bat_phan(o[1]), o[2] if len(o) == 3 else "")
    return tep


def _chay_toan_ven(p):
    goc = _doc_tep(p, "goc", "/etc/passwd 644 root an\n/usr/bin/ls 755 ma may cua ls\n/etc/hosts 644 127.0.0.1\n/etc/motd 644 Xin chao")
    nay = _doc_tep(p, "nay", "/etc/passwd 644 root an hotro\n/usr/bin/ls 755 ma may cua lx\n/etc/hosts 666 127.0.0.1\n/tmp/.an 755 la gi day")
    khac = so_ban_chup(chup(goc), chup(nay))
    return {"so_luong": len(khac), "cong_thuc": "Số tệp khác với bản chụp gốc",
            "bang": {"cot": ["Tệp", "Khác biệt"], "hang": [list(x) for x in khac]}, "ket_qua": [] if khac else ["Mọi tệp còn nguyên."]}


def _chay_selinux(p):
    luat, hang = {}, []
    for d in _cac_dong(p, "luat", "allow httpd_t httpd_sys_content_t read getattr\nallow httpd_t http_port_t name_bind\nallow passwd_t shadow_t read write"):
        o = d.split()
        if len(o) < 4 or o[0] != "allow":
            raise ValueError(f"Luật '{d}' sai định dạng. Ví dụ: allow httpd_t httpd_sys_content_t read")
        luat.setdefault((o[1], o[2]), set()).update(o[3:])
    che_do = chuoi(p, "che_do", "enforcing").strip()
    if che_do not in ("enforcing", "permissive", "disabled"):
        raise ValueError("Chế độ phải là enforcing, permissive hoặc disabled.")
    for d in _cac_dong(p, "yeu_cau", "httpd_t httpd_sys_content_t read 1\nhttpd_t user_home_t read 1\nhttpd_t shadow_t read 0\npasswd_t shadow_t write 1"):
        a, b, c, dac = _cot(d, 4, "httpd_t user_home_t read 1")
        duoc, vi_sao = selinux((a, b, c, _so(dac, 0, 1) == 1), luat, che_do)
        hang.append([f"{a} {c} {b}", "được" if duoc else "không được", vi_sao])
    return {"so_luong": sum(h[1] == "được" for h in hang), "cong_thuc": f"Số yêu cầu được phép trên {len(hang)} yêu cầu",
            "bang": {"cot": ["Yêu cầu truy cập", "Được không", "Vì sao"], "hang": hang}}


def _chay_leo_thang(p):
    quyen = {}
    for d in _cac_dong(p, "quyen", "/opt 755\n/opt/sao_luu 777\n/tmp 1777\n/usr/bin/passwd 4755\n/home/an/.x 4755\n/srv/web/chay.sh 755"):
        tep, q = _cot(d, 2, "/opt/sao_luu 777")
        if chuan_hoa("/", tep) != tep:
            raise ValueError(f"'{tep}' phải là đường dẫn tuyệt đối.")
        quyen[tep] = _bat_phan(q)
    dv = [tuple(_cot(d, 3, "sao_luu root /opt/sao_luu/chay.sh")) for d in _cac_dong(p, "dich_vu", "sao_luu root /opt/sao_luu/chay.sh\nweb root /srv/web/chay.sh\nthong_ke an /opt/sao_luu/dem.sh")]
    loi = soat_leo_thang(dv, quyen, chuoi(p, "suid", "/usr/bin/passwd /usr/bin/sudo").split())
    return {"so_luong": len(loi), "cong_thuc": "Số chỗ người thường có thể mượn quyền root",
            "bang": {"cot": ["Chỗ yếu", "Lý do"], "hang": [list(x) for x in loi]}, "ket_qua": [] if loi else ["Không thấy vấn đề."]}


_KET_NOI = "may-3 c2.test 0 300 601 899 1200 1502\nmay-3 tin.test 10 15 400 1900 1960\nmay-7 thoi_tiet.test 0 3600 7200 10800\nmay-7 tin.test 5 900"


def _chay_beacon(p):
    kn = {}
    for d in _cac_dong(p, "ket_noi", _KET_NOI):
        may, dich, *luc = d.split() if len(d.split()) > 1 else (d, "")
        luc = [_so(x) for x in luc]
        if not dich or any(a >= b for a, b in zip(luc, luc[1:])):
            raise ValueError(f"Dòng '{d}' phải có máy, đích, rồi các thời điểm tăng dần.")
        kn[may, dich] = luc
    quen = chuoi(p, "quen", "thoi_tiet.test").split()
    nghi = tim_lien_lac_deu(kn, so_nguyen(p, "it_nhat", 4, 3, 1000), so_nguyen(p, "nguong", 10, 0, 100))
    return {"so_luong": sum(x[1] not in quen for x in nghi), "cong_thuc": "Số liên lạc đều đặn tới đích lạ",
            "bang": {"cot": ["Máy", "Đích", "Khoảng cách trung bình (giây)", "Độ lệch (%)", "Kết luận"], "hang": [[*x, "đích quen" if x[1] in quen else "cần điều tra"] for x in nghi]}, "ket_qua": [] if nghi else ["Không có liên lạc đều đặn."]}


_QUET = "700 600 services.exe\n912 700 svchost.exe\n4704 4600 userinit.exe\n4732 4704 explorer.exe\n7092 4732 cmd.exe\n3312 7092 notepad.exe\n7124 7092 nc64.exe\n8800 4732 svchost.exe"


def _doc_tt(p, khoa, mac):
    tt = {}
    for d in _cac_dong(p, khoa, mac):
        a, b, ten = _cot(d, 3, "4732 4704 explorer.exe")
        tt[_so(a)] = (_so(b), ten)
    return tt


def _chay_phap_y(p):
    ds, quet = _doc_tt(p, "danh_sach", _QUET.replace("7124 7092 nc64.exe\n", "")), _doc_tt(p, "quet", _QUET)
    cha = dict(x.partition("=")[::2] for x in chuoi(p, "cha_dung", "svchost.exe=services.exe").split())
    hang = [[pid, " ← ".join(dong_ho(quet, pid)), "bị giấu khỏi danh sách"] for pid in tien_trinh_an(ds, quet)]
    hang += [[pid, " ← ".join(dong_ho(quet, pid)), "sai tiến trình cha"] for pid in sai_cha(quet, cha)]
    return {"so_luong": len(hang), "cong_thuc": f"Số dấu hiệu lạ trên {len(quet)} tiến trình",
            "bang": {"cot": ["PID", "Ai đã mở nó", "Dấu hiệu"], "hang": hang}, "ket_qua": [] if hang else ["Không thấy vấn đề."]}


# ==============================================================================
# CÂU 2 · MẠNG KHÔNG DÂY, DNS VÀ WEB (mô phỏng trong bộ nhớ)
# ==============================================================================

def soat_deauth(khung, nguong, cua_so):
    """khung: [(giây, loại, nguồn, đích)]. Đếm khung deauth theo từng đích trong cửa sổ trượt; quá ngưỡng là đang bị dội."""
    gan, da_bao, bao = {}, set(), []
    for luc, loai, _ngn, dch in khung:
        if loai != "deauth":
            continue
        q = gan.setdefault(dch, [])
        while q and q[0] <= luc - cua_so:
            q.pop(0)                    # bỏ khung quá cũ, ngoài cửa sổ
        q.append(luc)
        if len(q) >= nguong and dch not in da_bao:
            da_bao.add(dch)
            bao.append((dch, luc, len(q)))
    return bao


def wps_checksum(bay):
    """Chữ số kiểm (số thứ 8) của PIN WPS, tính từ 7 chữ số đầu theo thuật toán chuẩn."""
    so = "%07d" % bay
    tong = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(so))
    return (10 - tong % 10) % 10


def wps_pin_hop_le(pin):
    return len(pin) == 8 and pin.isdigit() and int(pin[7]) == wps_checksum(int(pin[:7]))


def wps_do_pin(pin):
    """Lỗ hổng WPS: AP xác nhận riêng nửa đầu 4 số, nên dò tách hai pha thay vì 10^8. Trả về số lần thử."""
    so_lan = 0
    for x in range(10000):              # pha 1: bốn số đầu
        so_lan += 1
        if x == int(pin[:4]):
            break
    for y in range(1000):               # pha 2: ba số giữa (số thứ 8 là chữ số kiểm, suy ra được)
        so_lan += 1
        if y == int(pin[4:7]):
            break
    return so_lan


def wpa_pmk(mat_khau, ssid):
    """PMK: thực tế là PBKDF2-HMAC-SHA1 4096 vòng; ở đây rút gọn 64 vòng cho nhanh."""
    return hashlib.pbkdf2_hmac("sha1", mat_khau.encode(), ssid.encode(), 64)


def wpa_mic(mat_khau, ssid, anonce, snonce, mac_ap, mac_cl):
    """Mã toàn vẹn MIC của khung bắt tay, suy từ mật khẩu và các giá trị bắt được."""
    pmk = wpa_pmk(mat_khau, ssid)
    ptk = hmac.new(pmk, anonce + snonce + mac_ap + mac_cl, "sha1").digest()
    return hmac.new(ptk, b"eapol", "sha1").hexdigest()[:16]


def wpa_do(bat_tay, tu_dien):
    """bat_tay = (ssid, anonce, snonce, mac_ap, mac_cl, mic). Thử từng mật khẩu, tính lại MIC rồi so."""
    ssid, anonce, snonce, mac_ap, mac_cl, mic = bat_tay
    for mk in tu_dien:
        if wpa_mic(mk, ssid, anonce, snonce, mac_ap, mac_cl) == mic:
            return mk
    return None


def dns_dua(hoi, gia_mao, that):
    """Resolver nhận câu trả lời DNS đầu tiên khớp id, tên và cổng nguồn. Câu: (giây, id, tên, cổng, ip)."""
    hop_le = []
    for r in (gia_mao, that):
        if r[1] == hoi["id"] and r[2] == hoi["ten"] and r[3] == hoi["cong"]:
            hop_le.append(r)                       # câu khớp đủ id, tên, cổng
    if not hop_le:
        return None
    som_nhat = min(hop_le, key=lambda r: r[0])
    return som_nhat[4]                             # câu tới trước thắng


def thoat_html(chu):
    """Thoát các ký tự đặc biệt để chữ người dùng không bị hiểu thành thẻ HTML."""
    for a, b in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;"), ("'", "&#39;")):
        chu = chu.replace(a, b)
    return chu


def co_xss(nhap, loc):
    """Chèn chữ người dùng vào trang. loc=True thì thoát trước. Trả về (html sinh ra, có chạy mã không)."""
    gia = thoat_html(nhap) if loc else nhap
    html_ra = "<p>Xin chào " + gia + "</p>"
    chay = bool(re.search(r"<\s*script|<[^>]*(\bon\w+\s*=|javascript:)", gia, re.I))
    return html_ra, chay


def cmd_ghep(host):
    """Cách sai: ghép thẳng chữ người dùng vào một dòng lệnh shell."""
    return "ping -c 1 " + host


def lenh_tiem(host):
    """Các lệnh bị tiêm thêm nếu ghép chuỗi: cắt theo ; | & và $( ) hay dấu huyền."""
    phan = re.split(r"[;&|]+|\$\(|\)|`", host)
    return [p.strip() for p in phan[1:] if p.strip()]


def cmd_an_toan(host):
    """Cách đúng: truyền host như một đối số riêng, không qua shell nên không tiêm được."""
    return ["ping", "-c", "1", host]


_KHUNG = "0 deauth AP MayA\n1 deauth AP MayA\n2 data MayA AP\n3 deauth AP MayA\n5 deauth AP MayA\n6 deauth AP MayB\n40 deauth AP MayA"


def _chay_deauth(p):
    kh = []
    for d in _cac_dong(p, "khung", _KHUNG):
        luc, loai, ngn, dch = _cot(d, 4, "0 deauth AP MayA")
        kh.append((_so(luc), loai, ngn, dch))
    bao = soat_deauth(kh, so_nguyen(p, "nguong", 4, 1, 1000), so_nguyen(p, "cua_so", 10, 1, 10 ** 6))
    return {"so_luong": len(bao), "cong_thuc": f"Số máy bị dội deauth trên {len(kh)} khung",
            "bang": {"cot": ["Nạn nhân", "Giây", "Số deauth trong cửa sổ"], "hang": [list(x) for x in bao]},
            "ket_qua": [] if bao else ["Không thấy dội deauth."]}


def _chay_wps(p):
    pin = chuoi(p, "pin", "12345670", 8).strip()
    if len(pin) != 8 or not pin.isdigit():
        raise ValueError("PIN phải gồm đúng 8 chữ số.")
    so_lan = wps_do_pin(pin)
    return {"so_luong": so_lan, "cong_thuc": "Số lần thử để dò ra PIN (tối đa 11000)",
            "ket_qua": [f"PIN có chữ số kiểm đúng: {'có' if wps_pin_hop_le(pin) else 'không'}",
                        f"Dò ngây thơ cả 8 số cần tới 10^8 lần; lỗ hổng WPS chỉ cần {so_lan} lần."]}


def _chay_wpa(p):
    ssid = chuoi(p, "ssid", "HomeWiFi", 32).strip()
    that = chuoi(p, "mat_khau", "thang5nam", 63).strip()
    if len(that) < 8:
        raise ValueError("Mật khẩu WPA2 phải dài ít nhất 8 ký tự.")
    tu_dien = chuoi(p, "tu_dien", "123456 password thang5nam matkhau", 2000).split()[:200]
    anonce, snonce, mac_ap, mac_cl = b"anonce12", b"snonce34", b"\xaa" * 6, b"\xcc" * 6
    mic = wpa_mic(that, ssid, anonce, snonce, mac_ap, mac_cl)
    tim = wpa_do((ssid, anonce, snonce, mac_ap, mac_cl, mic), tu_dien)
    return {"so_luong": tu_dien.index(tim) + 1 if tim else 0, "cong_thuc": "Thử tới mật khẩu thứ mấy thì khớp (0 nếu không có)",
            "ket_qua": [f"MIC bắt được từ bắt tay: {mic}", f"Mật khẩu dò ra: {tim or '—'}",
                        "Bắt tay không chứa mật khẩu; chỉ có thể đoán rồi tính lại MIC để so."]}


def _doc_dns(p, khoa, mac):
    luc, idd, ten, cong, ip = _cot(chuoi(p, khoa, mac).strip(), 5, "2 4660 bank.example 33333 203.0.113.9")
    return _so(luc), _so(idd, 0, 65535), ten, _so(cong, 0, 65535), _ip(ip)


def _chay_dns(p):
    hoi = {"id": so_nguyen(p, "id", 4660, 0, 65535), "ten": chuoi(p, "ten", "bank.example", 80).strip(), "cong": so_nguyen(p, "cong", 33333, 0, 65535)}
    gia = _doc_dns(p, "gia_mao", "2 4660 bank.example 33333 203.0.113.9")
    that = _doc_dns(p, "that", "5 4660 bank.example 33333 10.0.0.5")
    ip = dns_dua(hoi, gia, that)
    return {"so_luong": 1 if ip == gia[4] else 0, "cong_thuc": "1 nếu kẻ tấn công thắng cuộc đua, 0 nếu không",
            "ket_qua": [f"Resolver nhận IP: {ip or 'không câu nào khớp'}",
                        "Giả mạo thắng khi khớp id, tên, cổng và tới trước câu thật."]}


def _chay_xss(p):
    loc = so_nguyen(p, "loc", 0, 0, 1) == 1
    hang = []
    for nhap in _cac_dong(p, "nhap", "Nam\n<script>doc.cookie</script>\n<img src=x onerror=alert(1)>\n<b>in dam</b>", 2000, 20):
        ra, chay = co_xss(nhap[:200], loc)
        hang.append([nhap, ra, "chạy mã!" if chay else "an toàn"])
    return {"so_luong": sum(h[2] == "chạy mã!" for h in hang), "cong_thuc": f"Số ô nhập chạy được mã trên {len(hang)} ô",
            "bang": {"cot": ["Ô nhập", "HTML sinh ra", "Kết quả"], "hang": hang}}


def _chay_cmd(p):
    hang = []
    for host in _cac_dong(p, "host", "8.8.8.8\n8.8.8.8; rm -rf /\nlocalhost && cat /etc/passwd\n$(whoami)", 600, 20):
        tiem = lenh_tiem(host)
        hang.append([host, cmd_ghep(host), ", ".join(tiem) or "—", str(cmd_an_toan(host))])
    return {"so_luong": sum(h[2] != "—" for h in hang), "cong_thuc": f"Số ô nhập tiêm được lệnh trên {len(hang)} ô",
            "bang": {"cot": ["Ô nhập", "Lệnh ghép (sai)", "Lệnh bị tiêm thêm", "Lệnh an toàn (đối số)"], "hang": hang}}


_BD, _LI, _MA, _MK, _WE, _PH = "Bắt đầu đúng cách", "Dòng lệnh Linux", "Mạng", "Mật khẩu và mã hoá", "Web và người dùng", "Phát hiện và bảo vệ"
_KD = "Mạng không dây"

DANH_MUC = {
    "hk_ke_hoach":   ("Lập kế hoạch kiểm thử có phép", _BD, "HK Chương 1–3", [("he_thong", "Hệ thống: tên, thiệt hại 1–5, khả năng bị 1–5, số giờ", _KE_HOACH), ("pham_vi", "Hệ thống được phép thử", "web email tuong_lua may_in"), ("gio", "Tổng số giờ", 12)], _chay_ke_hoach),
    "hk_lenh":       ("Nối lệnh bằng dấu | để đọc nhật ký", _LI, "LB Chương 3, Chương 5, Chương 7", [("van_ban", "Văn bản đầu vào", _LOG), ("lenh", "Dây lệnh: grep, cut, sort, uniq, head, wc", _ONG)], _chay_ong),
    "hk_duong_dan":  ("Đường dẫn và lỗi thoát thư mục", _LI, "LB Chương 4, BH Chương 5", [("goc", "Thư mục gốc của trang web", "/var/www/html"), ("xin", "Mỗi dòng một đường dẫn khách xin", "anh/meo.png\n../../../etc/passwd\nanh/../index.html\n/../html2/bi_mat.txt\n./")], _chay_duong_dan),
    "hk_quyen":      ("Quyền tệp rwx, chmod và umask", _LI, "LB Chương 4", [("quyen", "Quyền của tệp (dạng số)", "640"), ("chu", "Chủ của tệp", "joe"), ("nhom", "Nhóm của tệp", "sales"), ("ai", "Người muốn truy cập", "an"), ("cac_nhom", "Các nhóm của người đó", "sales dev"), ("umask", "umask", "022")], _chay_quyen),
    "hk_tien_trinh": ("Tiến trình và tín hiệu kill", _LI, "LB Chương 6", [("tien_trinh", "Tiến trình: PID, PID cha, tên (dấu ! là chặn SIGTERM)", _TT), ("lenh", "Các lệnh kill", "kill 10432\nkill 10441\nkill -9 10441\nkill -STOP 4732\nkill 4732\nkill -CONT 4732")], _chay_tien_trinh),
    "hk_bien_shell": ("Biến trong Bash và cách cắt chuỗi", _LI, "LB Chương 7", [("ma", "Các dòng gán biến", _BIEN_MAU)], _chay_bien_shell),
    "hk_tai_khoan":  ("Soát tài khoản: passwd và shadow", _LI, "LB Chương 11, Chương 23", [("passwd", "Nội dung /etc/passwd", _PASSWD), ("shadow", "Nội dung /etc/shadow", _SHADOW), ("hom_nay", "Hôm nay (số ngày từ 1/1/1970)", 20446)], _chay_tai_khoan),
    "hk_mang_con":   ("Địa chỉ IP và mạng con", _MA, "LB Chương 14, BH Chương 3", [("ip", "Địa chỉ IP", "192.168.1.231"), ("k", "Số bit phần mạng (/k)", 24), ("xet", "Các địa chỉ cần xét", "192.168.1.254 192.168.2.7 10.0.0.5")], _chay_mang_con),
    "hk_tcp":        ("Bắt tay ba bước của TCP", _MA, "BH Chương 2", [("nghe", "Các cổng máy chủ đang nghe", "22 80"), ("cong", "Cổng khách gọi tới", 80), ("du_lieu", "Dữ liệu cần gửi", "GET / HTTP/1.1"), ("x", "Số thứ tự đầu của khách", 1000), ("y", "Số thứ tự đầu của máy chủ", 5000), ("co", "Số byte tối đa mỗi gói", 8)], _chay_tcp),
    "hk_goi_ip":     ("Giải mã header của gói IP", _MA, "BH Chương 3", [("goi", "Các byte của gói, viết hệ 16", _GOI)], _chay_goi_ip),
    "hk_quet_cong":  ("Soát cổng đang mở trên máy mình", _MA, "LB Chương 26, BH Chương 3, HK Chương 3–4", [("nghe", "Cổng có dịch vụ đang nghe", "22/tcp 80/tcp 3306/tcp 53/udp"), ("chan", "Cổng bị tường lửa chặn", "23/tcp 161/udp"), ("hoi", "Các cổng cần hỏi", "22/tcp 23/tcp 80/tcp 443/tcp 3306/tcp 53/udp 65212/udp"), ("cho_phep", "Cổng được phép mở", "22/tcp 80/tcp")], _chay_quet_cong),
    "hk_arp":        ("Bảng ARP và phát hiện giả mạo", _MA, "BH Chương 4, HK Chương 6", [("ban_tin", "Các bản tin ARP: IP, MAC", _ARP), ("tinh", "Mục tĩnh đặt sẵn (có thể để trống)", "")], _chay_arp),
    "hk_tuong_lua":  ("Tường lửa: luật khớp đầu tiên", _MA, "LB Chương 26", [("luat", "Các luật, xét từ trên xuống", "deny 22/tcp from 192.168.1.66/32\nallow 22/tcp from 192.168.1.0/24\nallow 80/tcp from 0.0.0.0/0"), ("goi", "Các gói tới: cổng, IP nguồn", "22/tcp 192.168.1.10\n22/tcp 192.168.1.66\n22/tcp 203.0.113.9\n80/tcp 203.0.113.9\n3306/tcp 192.168.1.10")], _chay_tuong_lua),
    "hk_bam":        ("Băm mật khẩu, muối và từ điển", _MK, "HK Chương 7, LB Chương 23", [("nguoi", "Người dùng: tên=mật khẩu", "an=password binh=pa$$word chi=password dung=Mrci7yo!"), ("tu_dien", "Từ điển mật khẩu yếu", "123456 password qwerty hoalan"), ("muoi", "Dùng muối (1 có, 0 không)", 1)], _chay_bam),
    "hk_do_manh":    ("Mật khẩu mạnh tới đâu", _MK, "LB Chương 23, HK Chương 7", [("mat_khau", "Các mật khẩu cần đo", "matkhau Mrci7yo! con-voi-xanh-nhay-mua-12"), ("pho_bien", "Mật khẩu phổ biến", "123456 password matkhau qwerty"), ("toc_do", "Tốc độ thử: 10^t lần mỗi giây, t =", 9)], _chay_do_manh),
    "hk_wep":        ("Vì sao WEP hỏng: dùng lại IV", _MK, "HK Chương 8", [("khoa", "Khoá Wi-Fi", "bimat"), ("goi", "Các gói: IV rồi nội dung", "7 GET /index.html HTTP/1.1\n9 xin chao\n7 user=an&pass=1234\n8 tam biet\n7 hop luc 9h"), ("k", "Gói mà kẻ nghe lén đã biết bản rõ", 1)], _chay_wep),
    "hk_rsa":        ("Mã hoá lai: RSA và khoá phiên", _MK, "BH Chương 9, LB Chương 24", [("p", "Số nguyên tố p", 61), ("q", "Số nguyên tố q", 53), ("e", "Số mũ công khai e", 17), ("phien", "Khoá phiên (1–255)", 65), ("tin", "Tin cần gửi", "Gap luc 9h")], _chay_rsa),
    "hk_phien":      ("Chống phát lại và sửa yêu cầu", _MK, "HK Chương 4, Chương 6", [("yeu_cau", "Lúc nhận, nội dung, số dùng một lần, lúc gửi, nội dung bị sửa (nếu có)", "100 chuyen_5 a1 100\n105 xem_so_du b7 104\n130 chuyen_5 a1 100\n140 chuyen_5 c3 139 chuyen_500\n900 chuyen_5 a1 100"), ("han", "Thời hạn (giây)", 60)], _chay_phien),
    "hk_sql":        ("SQL injection và câu lệnh có tham số", _WE, "HK Chương 3, BH Chương 6", [("ten", "Ô tên đăng nhập", "an"), ("mk", "Ô mật khẩu", "' OR '1'='1")], _chay_sql),
    "hk_lua_dao":    ("Nhận ra địa chỉ web lừa đảo", _WE, "HK Chương 10", [("url", "Mỗi dòng một địa chỉ web", "https://nganhang.example/dang-nhap\nhttps://www.nganhang.example/\nhttps://nganhanq.example/dang-nhap\nhttps://nganhang.example.xac-minh.test/\nhttps://nganhang.example@203.0.113.7/\nhttp://truong.example/"), ("tin_cay", "Tên miền tin cậy", "nganhang.example truong.example")], _chay_lua_dao),
    "hk_nhat_ky":    ("Phát hiện dò mật khẩu từ nhật ký", _PH, "BH Chương 5, LB Chương 23", [("su_kien", "Mỗi dòng: giây, IP, dung hoặc sai", _DANG_NHAP), ("nguong", "Ngưỡng số lần sai", 4), ("cua_so", "Trong bao nhiêu giây", 60)], _chay_nhat_ky),
    "hk_toan_ven":   ("Phát hiện tệp bị sửa bằng giá trị băm", _PH, "LB Chương 10, Chương 23", [("goc", "Bản chụp gốc: tệp, quyền, nội dung", "/etc/passwd 644 root an\n/usr/bin/ls 755 ma may cua ls\n/etc/hosts 644 127.0.0.1\n/etc/motd 644 Xin chao"), ("nay", "Hiện nay", "/etc/passwd 644 root an hotro\n/usr/bin/ls 755 ma may cua lx\n/etc/hosts 666 127.0.0.1\n/tmp/.an 755 la gi day")], _chay_toan_ven),
    "hk_selinux":    ("SELinux: luật theo loại", _PH, "LB Chương 25", [("luat", "Các luật allow", "allow httpd_t httpd_sys_content_t read getattr\nallow httpd_t http_port_t name_bind\nallow passwd_t shadow_t read write"), ("yeu_cau", "Yêu cầu: loại nguồn, loại đích, việc, quyền tệp cho phép (1/0)", "httpd_t httpd_sys_content_t read 1\nhttpd_t user_home_t read 1\nhttpd_t shadow_t read 0\npasswd_t shadow_t write 1"), ("che_do", "Chế độ: enforcing, permissive, disabled", "enforcing")], _chay_selinux),
    "hk_leo_thang":  ("Soát chỗ có thể leo thang đặc quyền", _PH, "BH Chương 10, LB Chương 5, Chương 23", [("dich_vu", "Dịch vụ: tên, người chạy, tệp", "sao_luu root /opt/sao_luu/chay.sh\nweb root /srv/web/chay.sh\nthong_ke an /opt/sao_luu/dem.sh"), ("quyen", "Quyền các đường dẫn (không ghi là 755)", "/opt 755\n/opt/sao_luu 777\n/tmp 1777\n/usr/bin/passwd 4755\n/home/an/.x 4755\n/srv/web/chay.sh 755"), ("suid", "Tệp SUID quen thuộc", "/usr/bin/passwd /usr/bin/sudo")], _chay_leo_thang),
    "hk_beacon":     ("Phát hiện mã độc gọi về đều đặn", _PH, "BH Chương 7–9", [("ket_noi", "Máy, đích, các thời điểm (giây)", _KET_NOI), ("it_nhat", "Ít nhất bao nhiêu lần", 4), ("nguong", "Độ lệch tối đa (%)", 10), ("quen", "Các đích quen thuộc", "thoi_tiet.test")], _chay_beacon),
    "hk_phap_y":     ("Điều tra bộ nhớ: tiến trình bị giấu", _PH, "BH Chương 11", [("danh_sach", "Hệ điều hành liệt kê: PID, PID cha, tên", _QUET.replace("7124 7092 nc64.exe\n", "")), ("quet", "Quét được trong bộ nhớ", _QUET), ("cha_dung", "Cha đúng: chương trình=cha", "svchost.exe=services.exe")], _chay_phap_y),
    "hk_deauth":     ("Tấn công deauth và cách phát hiện", _KD, "HK Chương 8, BH Chương 4", [("khung", "Khung 802.11: giây, loại, nguồn, đích", _KHUNG), ("nguong", "Ngưỡng số khung deauth", 4), ("cua_so", "Trong bao nhiêu giây", 10)], _chay_deauth),
    "hk_wps":        ("Lỗ hổng PIN của WPS", _KD, "HK Chương 8", [("pin", "PIN WPS 8 chữ số", "12345670")], _chay_wps),
    "hk_wpa":        ("Bắt tay WPA2 và dò từ điển", _KD, "HK Chương 8", [("ssid", "Tên mạng (SSID)", "HomeWiFi"), ("mat_khau", "Mật khẩu thật của AP (để dựng MIC bắt được)", "thang5nam"), ("tu_dien", "Từ điển mật khẩu để thử", "123456 password thang5nam matkhau")], _chay_wpa),
    "hk_dns":        ("Giả mạo DNS khi đứng giữa", _MA, "BH Chương 4, HK Chương 6", [("id", "ID câu hỏi DNS", 4660), ("ten", "Tên miền được hỏi", "bank.example"), ("cong", "Cổng nguồn của resolver", 33333), ("gia_mao", "Câu giả mạo: giây, id, tên, cổng, ip", "2 4660 bank.example 33333 203.0.113.9"), ("that", "Câu thật: giây, id, tên, cổng, ip", "5 4660 bank.example 33333 10.0.0.5")], _chay_dns),
    "hk_xss":        ("XSS: chèn mã vào trang web", _WE, "HK Chương 3, BH Chương 6", [("nhap", "Mỗi dòng một ô người dùng nhập", "Nam\n<script>doc.cookie</script>\n<img src=x onerror=alert(1)>\n<b>in dam</b>"), ("loc", "Có thoát ký tự trước khi hiện (1 có, 0 không)", 0)], _chay_xss),
    "hk_cmd":        ("Tiêm lệnh hệ thống qua ô nhập", _WE, "HK Chương 3, BH Chương 6", [("host", "Mỗi dòng một host người dùng nhập", "8.8.8.8\n8.8.8.8; rm -rf /\nlocalhost && cat /etc/passwd\n$(whoami)")], _chay_cmd),
}
