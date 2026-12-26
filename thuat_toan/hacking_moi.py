"""
HACKING — RỦI RO VÀ CHUẨN BẢO MẬT 2025–2026
[OW: OWASP Top 10:2025; OA: OWASP Top 10 for Agentic Applications 2026; NI: NIST SP 800-63B-4; NQ: NIST IR 8547; RF: RFC 9700]

Như hacking.py: mọi thứ chạy trên dữ liệu trong bộ nhớ, không hàm nào mở kết nối, đọc tệp hay gọi mô hình AI thật.
"""

import base64
import hashlib
import hmac
import unicodedata

from ._chung import so_nguyen, chuoi
from .hacking import _cac_dong, _cot, _so


# ==============================================================================
# PHẦN MỀM VÀ THƯ VIỆN
# ==============================================================================

def chuyen_tien(so_du, buoc, hong_o, hoan_lai):
    """buoc: [(tài khoản, số cộng thêm)]. Bước thứ hong_o gặp lỗi (0 là không lỗi). hoan_lai: có trả lại số dư cũ không."""
    truoc = dict(so_du)
    for i, (tk, so) in enumerate(buoc, 1):
        if i == hong_o:                 # mất điện, mất mạng, hết bộ nhớ…
            return (truoc if hoan_lai else so_du), False
        so_du[tk] = so_du.get(tk, 0) + so
    return so_du, True


def cho_vao(tra_loi, mo_khi_loi):
    """tra_loi: đúng, sai, hoặc None khi dịch vụ kiểm quyền gặp lỗi."""
    if tra_loi is None:
        return mo_khi_loi
    return tra_loi


def khoang_cach_ten(a, b):
    """Số lần thêm, bớt, thay một chữ hoặc đổi chỗ hai chữ liền nhau để biến a thành b."""
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def soat_goi(goi, da_duyet):
    """goi: [(tên, phiên bản, mã băm của tệp vừa tải)]; da_duyet: {(tên, phiên bản): mã băm lúc duyệt}."""
    ten_that = {ten for ten, _ in da_duyet}
    kq = []
    for ten, ban, bam in goi:
        if ten not in ten_that:
            gan = [t for t in sorted(ten_that) if abs(len(ten) - len(t)) <= 1 and khoang_cach_ten(ten, t) == 1]
            kq.append(f"tên nhái {gan[0]}" if gan else "chưa duyệt")
        elif not ban[0].isdigit():      # ^1.2 hay * nhận cả bản phát hành sau này
            kq.append("chưa ghim phiên bản")
        elif (ten, ban) not in da_duyet:
            kq.append("chưa duyệt")
        elif da_duyet[ten, ban] != bam:
            kq.append("tệp bị đổi")
        else:
            kq.append("hợp lệ")
    return kq


# ==============================================================================
# TRỢ LÝ AI
# ==============================================================================

CO_HAI = {"gui_thu", "xoa_tep", "chuyen_tien"}       # công cụ làm thay đổi bên ngoài


def tro_ly(viec, da_duyet, phong_thu):
    """viec: [("doc", nguồn) hoặc ("goi", công cụ, đối số)] theo thứ tự trợ lý làm. Trả về kết quả từng việc."""
    nhiem = False
    kq = []
    for v in viec:
        if v[0] == "doc":
            nhiem = nhiem or v[1] != "nguoi_dung"     # chữ lạ đã vào ngữ cảnh, từ đây không tin lời gọi nào
            kq.append("đã đọc")
        elif not phong_thu or not nhiem or v[1] not in CO_HAI:
            kq.append("cho chạy")
        elif (v[1], v[2]) in da_duyet:                # duyệt đúng công cụ và đúng đối số này
            kq.append("cho chạy")
        else:
            kq.append("chờ người duyệt")
    return kq


def quyen_hieu_luc(chuoi_uy_quyen):
    """chuoi_uy_quyen: [(ai, tập quyền)], từ người dùng xuống tác tử cuối. Trả về quyền còn lại và ai làm mất quyền nào."""
    con = set(chuoi_uy_quyen[0][1])
    mat = {}
    for ai, quyen in chuoi_uy_quyen[1:]:
        for q in sorted(con - quyen):
            mat[q] = ai
        con &= quyen
    return con, mat


# ==============================================================================
# ĐĂNG NHẬP
# ==============================================================================

def tim_khoa(kho, ten_may):
    """Trình duyệt chỉ đưa ra khoá có tên miền trùng máy đang mở, hoặc là tên miền cha của máy đó."""
    for mien, khoa in kho.items():
        if ten_may == mien or ten_may.endswith("." + mien):
            return khoa
    return None


def ky_passkey(khoa, thach_do, nguon):
    # HMAC đóng vai chữ ký khoá công khai cho mã ngắn
    return hmac.new(khoa, f"{thach_do}|{nguon}".encode(), hashlib.sha256).hexdigest()


def dang_nhap_passkey(kho, trang_that, trang_mo, thach_do):
    """Người dùng đang mở trang_mo; trang giả chuyển nguyên thử thách và chữ ký qua lại với trang_that."""
    khoa = tim_khoa(kho, trang_mo)
    if khoa is None:
        return "trình duyệt không thấy khoá"
    chu_ky = ky_passkey(khoa, thach_do, trang_mo)     # trình duyệt tự ghi trang đang mở, trang web không sửa được
    dung = ky_passkey(khoa, thach_do, trang_that)
    return "vào được" if hmac.compare_digest(chu_ky, dung) else "máy chủ từ chối: sai trang"


def xet_mat_khau(mk, danh_sach_cam, mot_lop):
    """Theo NIST SP 800-63B-4: xét độ dài và danh sách cấm, không đòi chữ hoa hay ký hiệu."""
    mk = unicodedata.normalize("NFC", mk)
    can = 15 if mot_lop else 8
    if len(mk) < can:
        return "quá ngắn"
    if mk.lower() in danh_sach_cam:     # so cả mật khẩu, không so từng đoạn bên trong
        return "trong danh sách cấm"
    return "nhận"


def luat_cu(mk):
    """Luật thường gặp trước đây: ít nhất 8 ký tự, đủ chữ hoa, chữ thường, chữ số, ký hiệu."""
    return len(mk) >= 8 and any(c.isupper() for c in mk) and any(c.islower() for c in mk) and any(c.isdigit() for c in mk) and any(not c.isalnum() for c in mk)


def pkce_s256(bi_mat):
    """code_challenge = BASE64URL(SHA-256(code_verifier)), bỏ dấu =."""
    return base64.urlsafe_b64encode(hashlib.sha256(bi_mat.encode()).digest()).rstrip(b"=").decode()


def cap_ma(dang_ky, noi_nhan, so_dung):
    """Máy chủ cấp mã có gửi mã tới noi_nhan không. so_dung: so khớp cả chuỗi; không thì chỉ so phần đầu."""
    if so_dung:
        return noi_nhan == dang_ky
    return noi_nhan.startswith(dang_ky)


def doi_ma(thach, bi_mat):
    """Đổi mã lấy token: người cầm mã phải đưa ra đúng bí mật đã băm thành thach lúc đầu."""
    return hmac.compare_digest(pkce_s256(bi_mat), thach)


# ==============================================================================
# MẬT MÃ HẬU LƯỢNG TỬ
# ==============================================================================

TRAO_KHOA, CHU_KY = {"RSA-KEX", "DH", "ECDH"}, {"RSA-SIGN", "ECDSA", "EDDSA"}
THAY = {"trao khoá": "ML-KEM (FIPS 203)", "chữ ký": "ML-DSA (FIPS 204)"}


def xep_chuyen_doi(he_thong, nam, nam_may):
    """he_thong: [(tên, thuật toán, x năm cần giữ kín, y năm để chuyển đổi)]. nam_may: năm giả định có máy lượng tử đủ mạnh."""
    z = nam_may - nam
    kq = []
    for ten, tt, x, y in he_thong:
        if tt in TRAO_KHOA:
            kq.append((x + y - z, ten, "trao khoá"))  # dữ liệu bị chép hôm nay sẽ bị giải mã sau
        elif tt in CHU_KY:
            kq.append((y - z, ten, "chữ ký"))         # chỉ giả mạo được từ lúc có máy, nên x không tính
    return sorted(kq, key=lambda k: (-k[0], k[1]))


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

def _bang(cot, hang):
    return {"cot": cot, "hang": [list(h) for h in hang]}


def _chay_loi(p):
    a, b = so_nguyen(p, "a", 500, 0, 10 ** 6), so_nguyen(p, "b", 100, 0, 10 ** 6)
    so, hong = so_nguyen(p, "so", 200, 1, 10 ** 6), so_nguyen(p, "hong", 2, 0, 2)
    if so > a:
        raise ValueError("Số tiền chuyển phải không quá số dư của An.")
    hang = []
    for hoan in (False, True):
        cuoi, xong = chuyen_tien({"An": a, "Bình": b}, [("An", -so), ("Bình", so)], hong, hoan)
        hang.append(("Có" if hoan else "Không", cuoi["An"], cuoi["Bình"], sum(cuoi.values()), "xong" if xong else "báo lỗi"))
    mo, dong = cho_vao(None, True), cho_vao(None, False)
    return {"so_luong": a + b - hang[0][3], "cong_thuc": "Số tiền biến mất khi không hoàn lại giao dịch",
            "bang": _bang(["Hoàn lại khi lỗi", "Số dư của An", "Số dư của Bình", "Tổng", "Kết quả"], hang),
            "ghi_chu": f"Dịch vụ kiểm quyền gặp lỗi: viết kiểu mở thì {'cho vào' if mo else 'chặn'}, viết kiểu đóng thì {'cho vào' if dong else 'chặn'}."}


_DUYET = "requests 2.32.0 a1f3\nnumpy 2.1.0 77c0\nflask 3.0.3 5be2\nurllib3 2.2.2 90dd"
_GOI = "requests 2.32.0 a1f3\nreqeusts 2.32.0 c4c4\nnumpy ^2.1 77c0\nflask 3.0.3 0bad\nleftpad 1.0.0 1212"


def _chay_goi(p):
    duyet = {}
    for d in _cac_dong(p, "da_duyet", _DUYET):
        ten, ban, bam = _cot(d, 3, "requests 2.32.0 a1f3")
        duyet[ten[:40], ban] = bam
    goi = []
    for d in _cac_dong(p, "goi", _GOI):
        ten, ban, bam = _cot(d, 3, "requests 2.32.0 a1f3")
        goi.append((ten[:40], ban, bam))
    kq = soat_goi(goi, duyet)
    return {"so_luong": sum(k != "hợp lệ" for k in kq), "cong_thuc": f"Số gói phải dừng lại xem trên {len(goi)}",
            "bang": _bang(["Gói thư viện", "Phiên bản", "Mã băm", "Kết luận"], [(*g, k) for g, k in zip(goi, kq)])}


_VIEC = "doc nguoi_dung\ngoi mo_lich hom-nay\ndoc trang_web\ngoi tom_tat trang_web\ngoi gui_thu la@xau.example\ngoi gui_thu binh@lop.example"


def _chay_tro_ly(p):
    viec = []
    for d in _cac_dong(p, "viec", _VIEC):
        o = d.split()
        if not (o[0] == "doc" and len(o) == 2 or o[0] == "goi" and len(o) == 3):
            raise ValueError("Mỗi dòng là 'doc nguồn' hoặc 'goi công_cụ đối_số'.")
        viec.append(tuple(o))
    duyet = {tuple(_cot(d, 2, "gui_thu binh@lop.example")) for d in _cac_dong(p, "duyet", "gui_thu binh@lop.example")}
    ho, kin = tro_ly(viec, duyet, False), tro_ly(viec, duyet, True)
    return {"so_luong": kin.count("chờ người duyệt"), "cong_thuc": "Số lời gọi bị giữ lại chờ người duyệt",
            "bang": _bang(["Việc trợ lý làm", "Không phòng thủ", "Có phòng thủ"], [(" ".join(v), a, b) for v, a, b in zip(viec, ho, kin)]),
            "ghi_chu": f"Công cụ làm thay đổi bên ngoài: {', '.join(sorted(CO_HAI))}"}


_UY_QUYEN = "nguoi_dung doc_thu,gui_thu,doc_lich,xoa_tep\ntro_ly doc_thu,gui_thu,doc_lich\ntac_vu doc_thu,doc_lich,chuyen_tien"


def _chay_uy_quyen(p):
    ds = []
    for d in _cac_dong(p, "chuoi", _UY_QUYEN, so_dong=10):
        ai, quyen = _cot(d, 2, "tro_ly doc_thu,gui_thu")
        ds.append((ai, {q for q in quyen.split(",") if q}))
    if not ds:
        raise ValueError("Cần ít nhất một dòng quyền.")
    con, mat = quyen_hieu_luc(ds)
    tat_ca = sorted(set().union(*(q for _, q in ds)))
    return {"so_luong": len(con), "cong_thuc": "Số quyền tác tử cuối cùng thật sự được dùng", "ket_qua": [", ".join(sorted(con)) or "—"],
            "bang": _bang(["Quyền", *(ai for ai, _ in ds), "Kết luận"],
                          [(q, *("có" if q in s else "—" for _, s in ds), "được dùng" if q in con else f"mất ở {mat[q]}" if q in mat else "người dùng không có") for q in tat_ca])}


def _chay_passkey(p):
    that = chuoi(p, "that", "truong.example", 100).strip().lower()
    if not that:
        raise ValueError("Cần tên trang thật.")
    kho, hang = {that: b"khoa-rieng-tren-may"}, []
    for t in _cac_dong(p, "mo", "truong.example\ntruong-example.xau.example\ntruong.example.xau.example\ntruonq.example", so_dong=20):
        kq = dang_nhap_passkey(kho, that, t.lower(), "so-ngau-nhien-1")
        hang.append((t, "vào được", kq))
    return {"so_luong": sum(h[2] == "vào được" and h[0].lower() != that for h in hang), "cong_thuc": "Số trang giả lừa được passkey",
            "bang": _bang(["Trang người dùng đang mở", "Mã OTP bị chuyển tiếp", "Passkey"], hang)}


_CAM = "password123456789\nmatkhau123456789\n12345678\nMatkhau1!"


def _chay_mat_khau(p):
    cam = {d.lower() for d in _cac_dong(p, "cam", _CAM)}
    mot_lop = so_nguyen(p, "mot_lop", 1, 0, 1) == 1
    hang = [(mk, len(unicodedata.normalize("NFC", mk)), "nhận" if luat_cu(mk) else "từ chối", xet_mat_khau(mk, cam, mot_lop))
            for mk in _cac_dong(p, "mk", "Matkhau1!\nmua thu la bay ngoai ngo\npassword123456789\nTr0ng@2026")]
    return {"so_luong": sum(h[3] == "nhận" for h in hang), "cong_thuc": f"Số mật khẩu được nhận trên {len(hang)}",
            "bang": _bang(["Mật khẩu", "Số ký tự", "Luật cũ", "NIST 2025"], hang)}


def _chay_oauth(p):
    dk = chuoi(p, "dang_ky", "https://app.example/ve", 200).strip()
    noi = _cac_dong(p, "noi", "https://app.example/ve\nhttps://app.example/ve.xau.example/\nhttps://app.example/ve/../mo?den=https://xau.example\nhttps://xau.example/ve", so_dong=20)
    bi_mat, trom = chuoi(p, "bi_mat", "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk", 128), chuoi(p, "trom", "ke-trom-doan-bua", 128)
    thach = pkce_s256(bi_mat)
    hang = [(u, *("gửi mã" if cap_ma(dk, u, k) else "từ chối" for k in (False, True))) for u in noi]
    return {"so_luong": sum(h[1] == "gửi mã" and h[0] != dk for h in hang), "cong_thuc": "Số nơi lạ nhận được mã khi chỉ so phần đầu",
            "bang": _bang(["Nơi nhận xin", "Chỉ so phần đầu", "So khớp cả chuỗi"], hang),
            "ket_qua": [f"code_challenge = {thach}", f"Ứng dụng thật đổi mã: {'được' if doi_ma(thach, bi_mat) else 'bị từ chối'}", f"Kẻ trộm mã đổi mã: {'được' if doi_ma(thach, trom) else 'bị từ chối'}"]}


_HE = "ho-so-benh-an ECDH 25 4\nweb-tin-tuc ECDH 0 2\ncap-nhat-thiet-bi ECDSA 0 12\nky-hop-dong RSA-SIGN 10 3\nsao-luu AES-256 30 1"


def _chay_luong_tu(p):
    nam, may = so_nguyen(p, "nam", 2026, 2000, 2200), so_nguyen(p, "nam_may", 2035, 2000, 2300)
    if may <= nam:
        raise ValueError("Năm có máy lượng tử phải sau năm nay.")
    he = []
    for d in _cac_dong(p, "he", _HE):
        ten, tt, x, y = _cot(d, 4, "ho-so ECDH 25 4")
        if tt not in TRAO_KHOA | CHU_KY | {"AES-128", "AES-256", "ML-KEM", "ML-DSA", "SLH-DSA"}:
            raise ValueError(f"Chưa biết thuật toán '{tt}'. Dùng RSA-KEX, DH, ECDH, RSA-SIGN, ECDSA, EDDSA, AES-128, AES-256, ML-KEM, ML-DSA hoặc SLH-DSA.")
        he.append((ten, tt, _so(x, 0, 200), _so(y, 0, 200)))
    xep = xep_chuyen_doi(he, nam, may)
    y = {h[0]: h[3] for h in he}
    return {"so_luong": sum(k[0] > 0 for k in xep), "cong_thuc": f"Số hệ thống không kịp, với giả định máy lượng tử có vào năm {may}",
            "bang": _bang(["Hệ thống", "Dùng để", "Trễ mấy năm", "Xong vào năm", "Thay bằng"], [(ten, viec, max(0, tre), nam + y[ten], THAY[viec]) for tre, ten, viec in xep]),
            "ghi_chu": "NIST IR 8547: các thuật toán khoá công khai cũ hết được khuyến khích sau 2030 và bị cấm sau 2035."}


_PM, _AI, _DN, _LT = "Phần mềm và thư viện", "Trợ lý AI", "Đăng nhập", "Mật mã hậu lượng tử"

DANH_MUC = {
    "hm_loi":        ("Gặp lỗi thì đóng cửa hay mở cửa", _PM, "OW A10", [("a", "Số dư của An", 500), ("b", "Số dư của Bình", 100), ("so", "Số tiền An chuyển cho Bình", 200), ("hong", "Lỗi ở bước mấy (0 là không lỗi)", 2)], _chay_loi),
    "hm_goi":        ("Soát gói thư viện trước khi cài", _PM, "OW A03", [("goi", "Gói sắp cài: tên, phiên bản, mã băm", _GOI), ("da_duyet", "Gói đã duyệt: tên, phiên bản, mã băm", _DUYET)], _chay_goi),
    "hm_tro_ly":     ("Lệnh giấu trong trang web lừa trợ lý AI", _AI, "OA ASI01", [("viec", "Việc trợ lý làm lần lượt: doc nguồn, hoặc goi công_cụ đối_số", _VIEC), ("duyet", "Lời gọi người dùng đã duyệt", "gui_thu binh@lop.example")], _chay_tro_ly),
    "hm_uy_quyen":   ("Quyền của tác tử AI khi được uỷ quyền", _AI, "OA ASI03", [("chuoi", "Từ người dùng xuống: ai, các quyền", _UY_QUYEN)], _chay_uy_quyen),
    "hm_mat_khau":   ("Luật mật khẩu mới của NIST", _DN, "NI Sec 3.1.1", [("mk", "Mật khẩu cần xét", "Matkhau1!\nmua thu la bay ngoai ngo\npassword123456789\nTr0ng@2026"), ("cam", "Danh sách cấm", _CAM), ("mot_lop", "Chỉ dùng mật khẩu (1) hay có thêm lớp thứ hai (0)", 1)], _chay_mat_khau),
    "hm_passkey":    ("Vì sao passkey không bị trang giả lừa", _DN, "NI Sec 3.2.5", [("that", "Trang thật", "truong.example"), ("mo", "Trang người dùng đang mở", "truong.example\ntruong-example.xau.example\ntruong.example.xau.example\ntruonq.example")], _chay_passkey),
    "hm_oauth":      ("OAuth: nơi nhận mã và PKCE", _DN, "RF Sec 2.1", [("dang_ky", "Nơi nhận đã đăng ký", "https://app.example/ve"), ("noi", "Nơi nhận ghi trong yêu cầu", "https://app.example/ve\nhttps://app.example/ve.xau.example/\nhttps://app.example/ve/../mo?den=https://xau.example\nhttps://xau.example/ve"), ("bi_mat", "Bí mật PKCE của ứng dụng", "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"), ("trom", "Bí mật kẻ trộm mã đoán", "ke-trom-doan-bua")], _chay_oauth),
    "hm_luong_tu":   ("Chuyển sang mật mã hậu lượng tử: làm gì trước", _LT, "NQ Sec 4", [("he", "Hệ thống: tên, thuật toán, số năm giữ kín, số năm chuyển đổi", _HE), ("nam", "Năm nay", 2026), ("nam_may", "Năm giả định có máy lượng tử đủ mạnh", 2035)], _chay_luong_tu),
}
