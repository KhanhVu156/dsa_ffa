"""
NHẬP MÔN — LẬP TRÌNH VỚI PYTHON  [LP: Learn Python The Hard Way, bản 3, Zed A. Shaw]

Sách dùng Python 2; mọi ví dụ ở đây viết bằng Python 3. Các hàm dưới đây diễn lại việc Python làm
(tính biểu thức, tra tên biến, đọc tệp, tìm phương thức…) để mô phỏng được từng bước.
Chương trình Python hoàn chỉnh của mỗi bài nằm ở ma_khac/<khoá>.py.
"""

import ast
import re

from ._chung import so_nguyen, chuoi


# ==============================================================================
# BẮT ĐẦU VỚI PYTHON
# ==============================================================================

def tinh(bieu_thuc):
    """Tính biểu thức không ngoặc: nhân chia trước, cộng trừ sau, trái sang phải."""
    tu = list(bieu_thuc)
    for nhom in (("*", "/", "//", "%"), ("+", "-")):
        i = 1
        while i < len(tu):
            if tu[i] in nhom:
                tu[i - 1:i + 2] = [lam_phep(tu[i - 1], tu[i], tu[i + 1])]
            else:
                i += 2
    return tu[0]


def lam_phep(a, dau, b):
    if dau in ("/", "//", "%") and b == 0:
        raise ValueError("Không chia được cho 0.")
    if dau == "+":
        return a + b
    if dau == "-":
        return a - b
    if dau == "*":
        return a * b
    if dau == "/":
        return a / b                    # luôn ra số thực
    if dau == "//":
        return a // b                   # làm tròn xuống
    return a % b


def chay_phep_gan(cac_dong):
    """Mỗi dòng: tính vế phải trước, rồi gắn tên ở vế trái vào kết quả."""
    bien = {}
    for ten, ve_phai in cac_dong:
        gia_tri = []
        for t in ve_phai:
            if isinstance(t, str) and t.isidentifier():
                if t not in bien:
                    raise ValueError(f"NameError: tên '{t}' chưa được gán giá trị.")
                t = bien[t]             # thay tên bằng giá trị đang có
            gia_tri.append(t)
        bien[ten] = tinh(gia_tri)
        if abs(bien[ten]) > 10 ** 12:
            raise ValueError("Bài này chỉ nhận giá trị tới 10^12.")
    return bien


def doc_chuoi(ma):
    """Đổi phần chữ viết giữa hai dấu nháy thành các ký tự thật trong bộ nhớ."""
    thoat = {"n": "\n", "t": "\t", "\\": "\\", '"': '"', "'": "'"}
    ra, i = [], 0
    while i < len(ma):
        if ma[i] == "\\" and i + 1 == len(ma):
            raise ValueError("Dấu \\ ở cuối sẽ vô hiệu dấu nháy đóng chuỗi.")
        if ma[i] == "\\" and ma[i + 1] in thoat:
            ra.append(thoat[ma[i + 1]])
            i += 2                      # hai ký tự trong mã, một ký tự trong chuỗi
        else:
            ra.append(ma[i])
            i += 1
    return ra


def dien_khuon(khuon, bien):
    """Như f-string: thay mỗi cặp ngoặc nhọn bằng giá trị của biến ghi bên trong."""
    ra, i = "", 0
    while i < len(khuon):
        if khuon[i] != "{":
            ra += khuon[i]
            i += 1
            continue
        dong = khuon.find("}", i)
        if dong < 0:
            raise ValueError("Thiếu dấu ngoặc nhọn đóng trong khuôn.")
        ten, _, cach = khuon[i + 1:dong].partition(":")
        tho = ten.endswith("!r")
        if tho:
            ten = ten[:-2]
        if ten not in bien:
            raise ValueError(f"NameError: tên '{ten}' chưa được gán giá trị.")
        ra += repr(bien[ten]) if tho else doi_ra_chu(bien[ten], cach)
        i = dong + 1
    return ra


def doi_ra_chu(x, cach):
    """Không ghi cách in thì dùng str; .2f là hai chữ số sau dấu chấm."""
    if cach == "":
        return str(x)
    if isinstance(x, str) or not (len(cach) == 3 and cach[0] == "." and cach[1] in "0123456789" and cach[2] == "f"):
        raise ValueError(f"Không in được {x!r} theo cách '{cach}'.")
    return format(x, cach)


def mo_goi(cac_ten, argv):
    """a, b, c = argv: phát lần lượt từng giá trị cho từng tên."""
    if len(argv) != len(cac_ten):
        raise ValueError(f"ValueError: có {len(cac_ten)} tên nhưng argv có {len(argv)} giá trị.")
    bien = {}
    for i in range(len(cac_ten)):
        bien[cac_ten[i]] = argv[i]
    return bien


def doi_ra_so(chu):
    """Thử int, không được thì thử float, vẫn không được thì trả về None."""
    try:
        return int(chu)
    except ValueError:
        pass
    try:
        return float(chu)
    except ValueError:
        return None


class Tep:
    """Tệp văn bản thu nhỏ: một dãy ký tự và vị trí của đầu đọc."""

    def __init__(self, noi_dung, che_do):
        self.chu = "" if che_do == "w" else noi_dung        # "w" xoá sạch nội dung cũ
        self.che_do = che_do
        self.vi_tri = 0

    def read(self):
        if self.che_do != "r":
            raise ValueError("Tệp mở để ghi thì không đọc được.")
        phan = self.chu[self.vi_tri:]
        self.vi_tri = len(self.chu)
        return phan

    def readline(self):
        if self.che_do != "r":
            raise ValueError("Tệp mở để ghi thì không đọc được.")
        cuoi = self.chu.find("\n", self.vi_tri) + 1 or len(self.chu)
        phan = self.chu[self.vi_tri:cuoi]
        self.vi_tri = cuoi
        return phan

    def write(self, s):
        if self.che_do == "r":
            raise ValueError("Tệp mở để đọc thì không ghi được.")
        if self.che_do == "a":
            self.vi_tri = len(self.chu)                     # "a" luôn ghi tiếp vào cuối
        self.chu = self.chu[:self.vi_tri] + s + self.chu[self.vi_tri + len(s):]
        self.vi_tri += len(s)

    def seek(self, vi_tri):
        self.vi_tri = vi_tri


def chay_lenh_tep(tep, cac_lenh):
    """Gọi lần lượt các phương thức của tệp. Trả về [(lệnh, kết quả, vị trí đầu đọc)]."""
    nhat_ky = []
    for ten, x in cac_lenh:
        if ten == "write":
            kq = tep.write(x)
        elif ten == "seek":
            kq = tep.seek(x)
        elif ten == "readline":
            kq = tep.readline()
        else:
            kq = tep.read()
        nhat_ky.append((ten, kq, tep.vi_tri))
    return nhat_ky


def cong(a, b):
    return a + b


def tru(a, b):
    return a - b


def nhan(a, b):
    return a * b


def chia(a, b):
    return a / b


def cau_do(tuoi, cao, nang, iq):
    """Lời gọi trong cùng chạy trước; kết quả của nó thành đối số của lời gọi bên ngoài."""
    return cong(tuoi, tru(cao, nhan(nang, chia(iq, 2))))


# ==============================================================================
# QUYẾT ĐỊNH VÀ LẶP
# ==============================================================================

def rut_gon(tu):
    """Bốn bước: phép so sánh, phần trong ngoặc, not, rồi and và or. Trả về mọi bước trung gian."""
    tu = tinh_so_sanh(tu)
    cac_buoc = [tu]
    while "(" in tu:
        dong = tu.index(")")
        mo = dong
        while tu[mo] != "(":            # ngoặc mở gần nhất bên trái: cặp trong cùng
            mo -= 1
        tu = tu[:mo] + [tinh_logic(tu[mo + 1:dong])] + tu[dong + 1:]
        cac_buoc.append(tu)
    cac_buoc.append([tinh_logic(tu)])
    return cac_buoc


def tinh_so_sanh(tu):
    ra, i = [], 0
    while i < len(tu):
        if i + 1 < len(tu) and tu[i + 1] in ("==", "!=", "<", ">", "<=", ">="):
            ra.append(so_sanh(tu[i], tu[i + 1], tu[i + 2]))
            i += 3
        else:
            ra.append(tu[i])
            i += 1
    return ra


def so_sanh(a, dau, b):
    if dau == "==":
        return a == b
    if dau == "!=":
        return a != b
    if isinstance(a, str) != isinstance(b, str):
        raise ValueError("TypeError: không so lớn bé giữa chuỗi và số được.")
    if dau == "<":
        return a < b
    if dau == ">":
        return a > b
    if dau == "<=":
        return a <= b
    return a >= b


def tinh_logic(tu):
    """Đoạn không có ngoặc: not trước, rồi and, cuối cùng là or."""
    tu = list(tu)
    for i in range(len(tu) - 1, -1, -1):
        if tu[i] == "not":
            tu[i:i + 2] = [not tu[i + 1]]
    for phep in ("and", "or"):
        while phep in tu:
            i = tu.index(phep)
            tu[i - 1:i + 2] = [tu[i - 1] and tu[i + 1] if phep == "and" else tu[i - 1] or tu[i + 1]]
    return tu[0]


def chon_xe(nguoi, xe_con, xe_buyt):
    """Ba cụm if độc lập: mỗi cụm chạy đúng một nhánh."""
    loi = []
    if xe_con > nguoi:
        loi.append("Nên đi xe con.")
    elif xe_con < nguoi:
        loi.append("Không nên đi xe con.")
    else:
        loi.append("Chưa quyết được.")

    if xe_buyt > xe_con:
        loi.append("Nhiều xe buýt quá.")
    elif xe_buyt < xe_con:
        loi.append("Có lẽ đi xe buýt được.")
    else:
        loi.append("Vẫn chưa quyết được.")

    if nguoi > xe_buyt:
        loi.append("Vậy thì đi xe buýt.")
    else:
        loi.append("Thôi, ở nhà.")
    return loi


def hai_canh_cua(cua, chon):
    """if lồng trong if: chọn cửa xong mới tới lựa chọn thứ hai."""
    if cua == "1":
        if chon == "1":
            return "Rồng tỉnh giấc khi bạn lấy trứng."
        elif chon == "2":
            return "Bạn rón rén đi qua và thoát ra ngoài."
        else:
            return "Bạn đứng yên. Rồng vẫn ngủ."
    elif cua == "2":
        if chon == "1" or chon == "2":
            return "Bạn tìm thấy cây đèn và quay lại."
        else:
            return "Bạn lạc trong mê cung."
    else:
        return "Bạn đụng đầu vào tường."


def day_bang_while(gioi_han, buoc):
    """Tự quản lý biến đếm: gán trước vòng lặp, tăng trong vòng lặp."""
    i, so = 0, []
    while i < gioi_han:
        so.append(i)
        i = i + buoc                    # quên dòng này là lặp mãi
    return so


def day_bang_for(gioi_han, buoc):
    """range lo việc đếm và dừng trước gioi_han."""
    so = []
    for i in range(0, gioi_han, buoc):
        so.append(i)
    return so


def cong_don(day):
    """for đi qua từng phần tử, không cần chỉ số."""
    tong = 0
    for x in day:
        tong += x
    return tong


# ==============================================================================
# DANH SÁCH VÀ TỪ ĐIỂN
# ==============================================================================

def them_cho_du(do, kho, can):
    """Lấy món cuối của kho bỏ vào cuối danh sách cho tới khi đủ số món."""
    while len(do) < can and kho:
        mon = kho.pop()
        do.append(mon)
    return do


def lay_mot(day, i):
    """day[i]: chỉ số bắt đầu từ 0, chỉ số âm đếm từ cuối."""
    if i < 0:
        i = i + len(day)
    if i < 0 or i >= len(day):
        raise ValueError("IndexError: chỉ số nằm ngoài danh sách.")
    return day[i]


def cat_lat(day, dau, cuoi):
    """day[dau:cuoi]: lấy từ dau tới trước cuoi."""
    lat = []
    for i in range(dau, min(cuoi, len(day))):
        lat.append(day[i])
    return lat


def noi_chuoi(giua, day):
    """giua.join(day): đặt chuỗi giua vào giữa các phần tử."""
    ra = ""
    for i in range(len(day)):
        if i > 0:
            ra += giua
        ra += day[i]
    return ra


def tra_hai_buoc(ma_tinh, mon_an, tinh, mac_dinh):
    """Tên tỉnh → mã tỉnh → món ăn; thiếu ở bước nào cũng trả về giá trị mặc định."""
    ma = ma_tinh.get(tinh)
    if ma is None:
        return mac_dinh
    return mon_an.get(ma, mac_dinh)


def dem_tu(cac_tu):
    """Khoá là từ, giá trị là số lần đã gặp."""
    dem = {}
    for tu in cac_tu:
        dem[tu] = dem.get(tu, 0) + 1
    return dem


# ==============================================================================
# LỚP VÀ ĐỐI TƯỢNG
# ==============================================================================

class NhanVat:
    """Lớp là bản thiết kế; mỗi đối tượng có dữ liệu riêng trong self."""

    def __init__(self, ten, mau, suc_danh):
        self.ten = ten
        self.mau = mau
        self.suc_danh = suc_danh

    def con_song(self):
        return self.mau > 0

    def danh(self, doi_thu):
        doi_thu.mau -= self.suc_danh


def dau(a, b):
    """Hai nhân vật thay nhau đánh, a đánh trước. Trả về (người thắng, số lượt)."""
    luot = 0
    while True:
        a.danh(b)
        luot += 1
        if not b.con_song():
            return a, luot
        a, b = b, a


class Cha:
    def ngam_dinh(self):
        return ["Cha.ngam_dinh"]

    def ghi_de(self):
        return ["Cha.ghi_de"]

    def sua_doi(self):
        return ["Cha.sua_doi"]


class Con(Cha):
    """Là một Cha: thừa kế ngam_dinh, viết lại ghi_de, thêm việc quanh sua_doi."""

    def ghi_de(self):
        return ["Con.ghi_de"]

    def sua_doi(self):
        return ["Con: trước"] + super().sua_doi() + ["Con: sau"]


class HopThanh:
    """Có một Cha bên trong: tự quyết định khi nào nhờ nó làm."""

    def __init__(self):
        self.giup = Cha()

    def ngam_dinh(self):
        return self.giup.ngam_dinh()

    def ghi_de(self):
        return ["HopThanh.ghi_de"]

    def sua_doi(self):
        return ["HopThanh: trước"] + self.giup.sua_doi() + ["HopThanh: sau"]


def tim_phuong_thuc(lop, cha, cac_ham_cua, ten):
    """Đi từ lớp của đối tượng ngược lên lớp cha cho tới khi gặp phương thức."""
    duong = []
    while lop is not None:
        duong.append(lop)
        if ten in cac_ham_cua[lop]:
            return lop, duong
        lop = cha[lop]
    return None, duong


class Canh:
    """Một cảnh: hành động nào dẫn tới cảnh nào. Khoá "*" là mọi hành động khác."""

    def __init__(self, loi_ra):
        self.loi_ra = loi_ra

    def canh_ke(self, hanh_dong):
        return self.loi_ra.get(hanh_dong, self.loi_ra.get("*"))


class DongCo:
    """Giữ bản đồ các cảnh và cho trò chơi chạy từ cảnh này sang cảnh khác."""

    def __init__(self, ban_do, canh_dau):
        self.ban_do = ban_do
        self.canh_dau = canh_dau

    def choi(self, cac_hanh_dong):
        ten = self.canh_dau
        duong = [ten]
        for hd in cac_hanh_dong:
            if ten not in self.ban_do:              # thang hoặc thua: hết trò chơi
                break
            ten = self.ban_do[ten].canh_ke(hd) or ten
            duong.append(ten)
        return duong


def tao_ban_do():
    """Trốn khỏi bảo tàng lúc nửa đêm."""
    return {
        "sanh": Canh({"noi_dua": "kho", "chay": "thua", "danh": "thua"}),
        "kho": Canh({"417": "hanh_lang"}),          # sai mã thì ở lại kho
        "hanh_lang": Canh({"dat_nhe": "cua_thoat", "nem": "thua"}),
        "cua_thoat": Canh({"3": "thang", "*": "thua"}),
    }


# ==============================================================================
# CHƯƠNG TRÌNH LỚN HƠN
# ==============================================================================

class Phong:
    """Phần cần kiểm thử: một phòng và các lối đi của nó."""

    def __init__(self, ten):
        self.ten = ten
        self.loi_di = {}

    def di(self, huong):
        return self.loi_di.get(huong)

    def them_loi_di(self, loi_di):
        self.loi_di.update(loi_di)


def test_phong_moi():
    kho = Phong("Kho")
    assert kho.ten == "Kho"
    assert kho.loi_di == {}


def test_loi_di():
    giua, bac = Phong("Giua"), Phong("Bac")
    giua.them_loi_di({"bac": bac})
    assert giua.di("bac") is bac
    assert giua.di("nam") is None


def test_di_roi_ve():
    dau, tay = Phong("Dau"), Phong("Tay")
    dau.them_loi_di({"tay": tay})
    tay.them_loi_di({"dong": dau})
    assert dau.di("tay").di("dong") is dau


def test_co_y_sai():
    kho = Phong("Kho")
    assert kho.di("nam") is not None


def chay_kiem_thu(cac_test):
    """Gọi từng hàm test; assert sai sẽ ném AssertionError."""
    kq = []
    for ham in cac_test:
        try:
            ham()
            kq.append((ham.__name__, "passed"))
        except AssertionError:
            kq.append((ham.__name__, "failed"))
    return kq


def bang_tu():
    """Từ vựng của trò chơi: từ → loại từ."""
    loai = {
        "direction": "north south east west down up left right back",
        "verb": "go stop kill eat",
        "stop": "the in of from at it",
        "noun": "door bear princess cabinet",
    }
    return {tu: ten for ten, cac_tu in loai.items() for tu in cac_tu.split()}


def quet(cau):
    """Cắt câu thành các cặp (loại từ, từ)."""
    tu_vung, ket_qua = bang_tu(), []
    for tu in cau.split():
        if tu.lower() in tu_vung:
            cap = (tu_vung[tu.lower()], tu.lower())
        else:
            so = doi_so(tu)
            cap = ("error", tu) if so is None else ("number", so)
        ket_qua.append(cap)
    return ket_qua


def doi_so(s):
    try:
        return int(s)
    except ValueError:
        return None


class LoiCuPhap(Exception):
    pass


class Cau:
    def __init__(self, chu_ngu, dong_tu, bo_ngu):
        self.chu_ngu = chu_ngu[1]
        self.dong_tu = dong_tu[1]
        self.bo_ngu = bo_ngu[1]


def nhin(cac_cap):
    """Loại của từ kế tiếp, không lấy ra."""
    return cac_cap[0][0] if cac_cap else None


def bo_qua(cac_cap, loai):
    while nhin(cac_cap) == loai:
        cac_cap.pop(0)


def lay_loai(cac_cap, cac_loai, loi):
    """Bỏ các từ đệm, rồi lấy từ kế tiếp nếu đúng loại cần."""
    bo_qua(cac_cap, "stop")
    if nhin(cac_cap) not in cac_loai:
        raise LoiCuPhap(loi)
    return cac_cap.pop(0)


def phan_tich(cac_cap):
    """Câu = [chủ ngữ] động từ bổ ngữ. Câu mệnh lệnh có chủ ngữ là player."""
    bo_qua(cac_cap, "stop")
    if nhin(cac_cap) == "verb":
        chu_ngu = ("noun", "player")
    else:
        chu_ngu = lay_loai(cac_cap, ("noun",), "Câu phải bắt đầu bằng danh từ hoặc động từ.")
    dong_tu = lay_loai(cac_cap, ("verb",), "Cần một động từ ở đây.")
    bo_ngu = lay_loai(cac_cap, ("noun", "direction"), "Cần một danh từ hoặc hướng đi ở đây.")
    return Cau(chu_ngu, dong_tu, bo_ngu)


def giai_ma_url(s):
    """Trong địa chỉ web, + là dấu cách và %41 là byte 0x41."""
    byte, i = bytearray(), 0
    while i < len(s):
        if s[i] == "%" and len(s[i + 1:i + 3]) == 2 and all(c in "0123456789abcdefABCDEF" for c in s[i + 1:i + 3]):
            byte.append(int(s[i + 1:i + 3], 16))
            i += 3
        else:
            byte += b" " if s[i] == "+" else s[i].encode()
            i += 1
    return byte.decode("utf-8", "replace")


def tach_tham_so(s):
    """name=An&greet=Hi → từ điển."""
    tham_so = {}
    for cap in s.split("&"):
        ten, co, gia_tri = cap.partition("=")
        if co:
            tham_so[giai_ma_url(ten)] = giai_ma_url(gia_tri)
    return tham_so


def thoat_html(s):
    """Chữ của người dùng không được phép trở thành thẻ HTML."""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def phuc_vu(phuong_thuc, dia_chi, than):
    """Nhận một yêu cầu, chọn hàm xử lý theo đường dẫn, trả về (mã trạng thái, trang)."""
    duong_dan, _, truy_van = dia_chi.partition("?")
    if duong_dan == "/":
        return 200, "<h1>Hello world</h1>"
    if duong_dan == "/hello" and phuong_thuc == "GET" and not truy_van:
        return 200, "<form method=POST>...</form>"
    if duong_dan == "/hello":
        tham_so = tach_tham_so(than if phuong_thuc == "POST" else truy_van)
        loi_chao, ten = tham_so.get("greet", "Hello"), tham_so.get("name", "Nobody")
        return 200, f"<h1>{thoat_html(loi_chao)}, {thoat_html(ten)}</h1>"
    return 404, "Not Found"


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

_TU_BIEU_THUC = re.compile(r"\s*(?:(\d{1,12}(?:\.\d{1,12})?)|([A-Za-z_]\w{0,30})|(//|[-+*/%]))")


def _doc_bieu_thuc(s, cho_ten=False):
    tu, i = [], 0
    s = s.strip()
    while i < len(s):
        m = _TU_BIEU_THUC.match(s, i)
        la_phep = bool(m and m[3])
        if not m or (m[2] and not cho_ten) or la_phep != bool(len(tu) % 2):
            tu = []
            break
        tu.append(m[3] or m[2] or (float(m[1]) if "." in m[1] else int(m[1])))
        i = m.end()
    if len(tu) % 2 == 0 or len(tu) > 41:
        raise ValueError(f"Biểu thức '{s}' sai định dạng. Hãy viết số, phép tính, số… không có ngoặc, tối đa 20 phép tính.")
    return tu


def _chay_bieu_thuc(p):
    s = chuoi(p, "bieu_thuc", "100 - 25 * 3 % 4", 300)
    kq = tinh(_doc_bieu_thuc(s))
    return {"so_luong": f"{kq}", "cong_thuc": s.strip(),
            "bang": {"cot": ["Hàm có sẵn", "Kết quả"], "hang": [["type(kq)", type(kq).__name__], ["int(kq)", int(kq)], ["round(kq, 2)", round(kq, 2)], ["float(kq)", str(float(kq))]]}}


_GAN_MAU = """so_xe = 100
cho_moi_xe = 4
tai_xe = 30
khach = 90
xe_trong = so_xe - tai_xe
suc_cho = tai_xe * cho_moi_xe
khach_moi_xe = khach / tai_xe"""


def _chay_bien(p):
    dong = []
    for d in chuoi(p, "ma", _GAN_MAU, 1000).splitlines():
        if not d.strip():
            continue
        ten, co, ve_phai = d.partition("=")
        ten = ten.strip()
        if not co or not (ten.isascii() and ten.isidentifier() and len(ten) <= 30):
            raise ValueError(f"Dòng '{d.strip()}' phải có dạng: tên = biểu thức.")
        dong.append((ten, _doc_bieu_thuc(ve_phai, True)))
    if not 1 <= len(dong) <= 30:
        raise ValueError("Nhập từ 1 đến 30 dòng.")
    bien = chay_phep_gan(dong)
    return {"so_luong": len(bien), "cong_thuc": "Số tên biến sau khi chạy hết các dòng",
            "bang": {"cot": ["Tên", "Giá trị", "Kiểu"], "hang": [[t, f"{v}", type(v).__name__] for t, v in bien.items()]}}


def _chay_chuoi(p):
    ma = chuoi(p, "ma", r"Meo an:\n\t* Ca\n\t* Hat \"ngon\"", 200)
    o = doc_chuoi(ma)
    s = "".join(o)
    return {"so_luong": len(s), "cong_thuc": "len(s)", "ghi_chu": f"repr(s) = {s!r}",
            "ket_qua": s.replace("\t", "    ").split("\n"),
            "bang": {"cot": ["Cách viết", "Kết quả"],
                     "hang": [["s[0]", repr(s[:1])], ["s.upper()", repr(s.upper())], ['s + "!"', repr(s + "!")], ['"-" * 10', "-" * 10]]}}


def _chay_khuon(p):
    bien = {}
    for t in chuoi(p, "bien", "ten=An tuoi=20 cao=1.654", 200).split():
        ten, co, x = t.partition("=")
        if not co or not ten.isidentifier():
            raise ValueError(f"Biến '{t}' sai định dạng. Ví dụ: ten=An tuoi=20")
        so = doi_ra_so(x)
        bien[ten] = x if so is None else so
    khuon = chuoi(p, "khuon", "Toi la {ten}, {tuoi} tuoi, cao {cao:.2f} m. Dang tho: {ten!r}", 300)
    kq = dien_khuon(khuon, bien)
    return {"so_luong": len(kq), "cong_thuc": "Số ký tự của chuỗi kết quả", "ket_qua": [kq],
            "bang": {"cot": ["Biến", "str", "repr"], "hang": [[t, str(v), repr(v)] for t, v in bien.items()]}}


def _chay_nhap(p):
    ten = chuoi(p, "ten", "script a b", 100).split()
    argv = chuoi(p, "lenh", "ex13.py 5 3", 200).split()
    if not 1 <= len(ten) <= 10 or not all(t.isidentifier() for t in ten):
        raise ValueError("Nhập từ 1 đến 10 tên biến, cách nhau bởi dấu cách.")
    bien = mo_goi(ten, argv)
    so = [doi_ra_so(x) for x in argv[1:]]
    return {"so_luong": "".join(argv[1:]) or "—", "cong_thuc": "Cộng các đối số khi chúng còn là chuỗi",
            "ghi_chu": f"Đổi sang số rồi cộng: {sum(so)}" if None not in so else "Có đối số không đổi được sang số.",
            "bang": {"cot": ["Tên", "Giá trị", "Đổi sang số"], "hang": [[t, repr(x), "—" if (v := doi_ra_so(x)) is None else str(v)] for t, x in bien.items()]}}


def _chay_tep(p):
    che_do = chuoi(p, "che_do", "r", 5).strip()
    if che_do not in ("r", "w", "a"):
        raise ValueError("Chế độ mở tệp phải là r, w hoặc a.")
    tep = Tep(chuoi(p, "noi_dung", "dong mot\ndong hai\ndong ba\n", 500).replace("\r", ""), che_do)
    lenh = []
    for d in chuoi(p, "lenh", "readline\nreadline\nseek 0\nread\nread", 500).replace("\r", "").split("\n"):
        ten, _, x = d.partition(" ")
        if not d.strip():
            continue
        if ten == "seek" and x.strip().isdecimal() and int(x) <= len(tep.chu):
            lenh.append((ten, int(x)))
        elif ten == "write" or (ten in ("read", "readline") and not x.strip()):
            lenh.append((ten, x.replace("\\n", "\n")))
        else:
            raise ValueError(f"Lệnh '{d}' không hợp lệ. Dùng read, readline, seek số, write chữ.")
    if len(lenh) > 40:
        raise ValueError("Tối đa 40 lệnh.")
    nhat_ky = chay_lenh_tep(tep, lenh)
    return {"so_luong": len(tep.chu), "cong_thuc": "Số ký tự của tệp lúc cuối", "ghi_chu": f"Nội dung tệp: {tep.chu!r}",
            "bang": {"cot": ["Lệnh", "Kết quả", "Vị trí đầu đọc"],
                     "hang": [[ten, "—" if kq is None else repr(kq), vt] for ten, kq, vt in nhat_ky]}}


def _chay_ham(p):
    t, c, n, q = (so_nguyen(p, ten, md, -10 ** 6, 10 ** 6) for ten, md in (("tuoi", 35), ("cao", 74), ("nang", 180), ("iq", 50)))
    kq = cau_do(t, c, n, q)
    return {"so_luong": f"{kq:g}", "cong_thuc": f"cong({t}, tru({c}, nhan({n}, chia({q}, 2))))",
            "ket_qua": [f"chia({q}, 2) = {q / 2:g}", f"nhan({n}, {q / 2:g}) = {n * q / 2:g}",
                        f"tru({c}, {n * q / 2:g}) = {c - n * q / 2:g}", f"cong({t}, {c - n * q / 2:g}) = {kq:g}"]}


_TU_LOGIC = re.compile(r"""\s*("[^"]*"|'[^']*'|\d{1,12}(?:\.\d{1,12})?|==|!=|<=|>=|[<>()]|\w+)""")


def _doc_logic(s):
    """Dùng bộ phân tích của Python để chắc chắn cú pháp đúng, rồi cắt thành từng từ."""
    loi = ValueError("Biểu thức chỉ gồm True, False, and, or, not, ngoặc và phép so sánh hai số hoặc hai chuỗi.")
    try:
        cay = ast.parse(s.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise loi from None

    def dung(n, so_sanh=False):
        if isinstance(n, ast.Constant):
            return type(n.value) is bool or so_sanh and type(n.value) in (int, float, str)
        if isinstance(n, ast.Compare):
            return not so_sanh and len(n.ops) == 1 and not isinstance(n.ops[0], (ast.In, ast.NotIn, ast.Is, ast.IsNot)) and dung(n.left, True) and dung(n.comparators[0], True)
        if isinstance(n, ast.BoolOp):
            return not so_sanh and all(map(dung, n.values))
        return isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not) and not so_sanh and dung(n.operand)

    tu = _TU_LOGIC.findall(s)
    if not dung(cay) or "".join(tu) != re.sub(r"""("[^"]*"|'[^']*')|\s+""", lambda m: m[1] or "", s):
        raise loi
    ra = []
    for t in tu:
        if t in ("True", "False"):
            ra.append(t == "True")
        elif t[0] in "\"'":
            ra.append(f'"{t[1:-1]}"')               # giữ dấu nháy để không lẫn với and, or, not
        elif t[0].isdecimal():
            ra.append(float(t) if "." in t else int(t))
        else:
            ra.append(t)
    phep = ("==", "!=", "<", ">", "<=", ">=")
    if any(t in phep and (ra[i - 1] == ")" or ra[i + 1] == "(") for i, t in enumerate(ra) if isinstance(t, str)):
        raise loi
    return ra


def _chay_logic(p):
    s = chuoi(p, "bieu_thuc", '3 != 4 and not ("a" != "b" or 5 == 5)', 200)
    buoc = rut_gon(_doc_logic(s))
    viet = lambda tu: " ".join(map(str, tu)).replace("( ", "(").replace(" )", ")")
    return {"so_luong": str(buoc[-1][0]), "cong_thuc": s.strip(),
            "bang": {"cot": ["Bước", "Biểu thức còn lại"],
                     "hang": [["Tính các phép so sánh" if i == 0 else "Tính not, and, or còn lại" if i == len(buoc) - 1 else "Tính cặp ngoặc trong cùng", viet(b)]
                              for i, b in enumerate(buoc)]}}


def _chay_if(p):
    n, x, b = so_nguyen(p, "nguoi", 30, 0, 10 ** 6), so_nguyen(p, "xe_con", 40, 0, 10 ** 6), so_nguyen(p, "xe_buyt", 15, 0, 10 ** 6)
    cua, chon = chuoi(p, "cua", "1", 5).strip(), chuoi(p, "chon", "2", 5).strip()
    return {"so_luong": 3, "cong_thuc": "Ba cụm if nên có ba câu trả lời", "ket_qua": chon_xe(n, x, b),
            "ghi_chu": hai_canh_cua(cua, chon)}


def _chay_lap(p):
    g, b = so_nguyen(p, "gioi_han", 6, 0, 200), so_nguyen(p, "buoc", 1, 1, 50)
    a = day_bang_while(g, b)
    c = day_bang_for(g, b)
    return {"so_luong": len(a), "cong_thuc": "Số vòng lặp", "ghi_chu": f"Tổng các số: {cong_don(a)}",
            "bang": {"cot": ["Cách viết", "Kết quả"], "hang": [["while", " ".join(map(str, a)) or "—"], ["for", " ".join(map(str, c)) or "—"]]}}


def _chay_danh_sach(p):
    do = chuoi(p, "do", "tao cam qua dien_thoai den duong", 300).split()
    kho = chuoi(p, "kho", "ngay dem nhac dia ngo chuoi be_gai be_trai", 300).split()
    can, i = so_nguyen(p, "can", 10, 0, 100), so_nguyen(p, "i", -1, -100, 100)
    dau_lat, cuoi = so_nguyen(p, "dau", 3, 0, 100), so_nguyen(p, "cuoi", 5, 0, 100)
    ds = them_cho_du(do, kho, can)
    return {"so_luong": len(ds), "cong_thuc": "len(do) sau khi thêm", "ghi_chu": f"Kho còn lại: {' '.join(kho) or '—'}",
            "ket_qua": [f"do[{i}] = {lay_mot(ds, i)}", f"' '.join(do) = {noi_chuoi(' ', ds)}", f"'#'.join(do[{dau_lat}:{cuoi}]) = {noi_chuoi('#', cat_lat(ds, dau_lat, cuoi))}"],
            "bang": {"cot": ["Chỉ số", "Chỉ số âm", "Giá trị"], "hang": [[k, k - len(ds), v] for k, v in enumerate(ds)]}}


def _doc_tu_dien(p, ten, mac_dinh):
    kq = {}
    for t in chuoi(p, ten, mac_dinh, 500).split():
        k, co, v = t.partition("=")
        if not (k and co and v):
            raise ValueError(f"Cặp '{t}' sai định dạng. Ví dụ: Hue=HUE")
        kq[k] = v
    return kq


def _chay_tu_dien(p):
    ma, mon = _doc_tu_dien(p, "ma", "HaNoi=HN Hue=HUE DaNang=DN SaiGon=SG"), _doc_tu_dien(p, "mon", "HN=pho HUE=bun_bo DN=mi_quang")
    hoi = chuoi(p, "hoi", "Hue SaiGon CaMau Hue", 300).split()
    kq = {t: tra_hai_buoc(ma, mon, t, None) for t in hoi}
    dem = dem_tu(hoi)
    return {"so_luong": sum(v is not None for v in kq.values()), "cong_thuc": f"Số tỉnh tra được trên {len(kq)} tỉnh",
            "bang": {"cot": ["Tỉnh", "Mã", "Món ăn", "Số lần hỏi"], "hang": [[t, ma.get(t, "—"), v or "—", dem[t]] for t, v in kq.items()]}}


def _chay_lop(p):
    a = NhanVat(chuoi(p, "ten_a", "An", 20), so_nguyen(p, "mau_a", 30, 1, 1000), so_nguyen(p, "suc_a", 7, 1, 1000))
    b = NhanVat(chuoi(p, "ten_b", "Rong", 20), so_nguyen(p, "mau_b", 40, 1, 1000), so_nguyen(p, "suc_b", 5, 1, 1000))
    dau_tien = [[x.ten, x.mau, x.suc_danh] for x in (a, b)]
    thang, luot = dau(a, b)
    return {"so_luong": thang.ten, "cong_thuc": f"Người thắng sau {luot} lượt đánh",
            "bang": {"cot": ["Đối tượng", "Máu lúc đầu", "Sức đánh", "Máu lúc cuối"], "hang": [d + [x.mau] for d, x in zip(dau_tien, (a, b))]}}


_LOP_MAU = "DongVat = an ngu\nCho(DongVat) = sua\nMeo(DongVat) = keu ngu\nNguoi = noi\nNhanVien(Nguoi) = lam_viec"


def _chay_ke_thua(p):
    cha, co = {}, {}
    for d in chuoi(p, "cac_lop", _LOP_MAU, 600).splitlines():
        if not d.strip():
            continue
        m = re.fullmatch(r"\s*(\w{1,30})\s*(?:\(\s*(\w{1,30})\s*\))?\s*=([\w\s]*)", d)
        if not m or m[1] in cha or (m[2] and m[2] not in cha):
            raise ValueError(f"Dòng '{d.strip()}' sai: viết Lớp(LớpCha) = các phương thức, lớp cha phải khai báo trước.")
        cha[m[1]], co[m[1]] = m[2], m[3].split()
    lop, ten = chuoi(p, "lop", "Meo", 30).strip(), chuoi(p, "ten", "an", 30).strip()
    if lop not in cha:
        raise ValueError(f"Chưa khai báo lớp '{lop}'.")
    noi, duong = tim_phuong_thuc(lop, cha, co, ten)
    ba = (("Cha()", Cha()), ("Con()", Con()), ("HopThanh()", HopThanh()))
    return {"so_luong": noi or "AttributeError", "cong_thuc": f"Lớp chứa phương thức {ten} mà đối tượng {lop} dùng", "ghi_chu": f"Đường tìm: {' → '.join(duong)}",
            "bang": {"cot": ["Đối tượng", "ngam_dinh()", "ghi_de()", "sua_doi()"],
                     "hang": [[t, *(" · ".join(kq) for kq in (o.ngam_dinh(), o.ghi_de(), o.sua_doi()))] for t, o in ba]}}


def _chay_tro_choi(p):
    hd = chuoi(p, "hanh_dong", "noi_dua 123 417 dat_nhe 3", 300).split()
    ban_do = tao_ban_do()
    duong = DongCo(ban_do, "sanh").choi(hd)
    return {"so_luong": duong[-1], "cong_thuc": "Trạng thái lúc dừng",
            "bang": {"cot": ["Đang ở", "Hành động", "Chuyển tới"], "hang": [[duong[i], hd[i], duong[i + 1]] for i in range(len(duong) - 1)]},
            "ket_qua": [f"{ten}: " + ", ".join(f"{h} → {k}" for h, k in c.loi_ra.items()) for ten, c in ban_do.items()]}


def _chay_kiem_thu(p):
    cac_test = [test_phong_moi, test_loi_di, test_di_roi_ve]
    if so_nguyen(p, "them_test_sai", 1, 0, 1):
        cac_test.append(test_co_y_sai)
    kq = chay_kiem_thu(cac_test)
    return {"so_luong": sum(k == "passed" for _, k in kq), "cong_thuc": f"Số test đạt trên {len(kq)} test",
            "bang": {"cot": ["Test", "Kết quả"], "hang": [[t, k] for t, k in kq]}}


def _chay_tu_vung(p):
    kq = quet(chuoi(p, "cau", "go THROUGH the door and kill 3 bear", 300))
    return {"so_luong": sum(loai != "error" for loai, _ in kq), "cong_thuc": f"Số từ nhận ra được trên {len(kq)} từ",
            "bang": {"cot": ["Loại từ", "Từ trong câu"], "hang": [[loai, repr(tu)] for loai, tu in kq]}}


def _chay_cau(p):
    hang = []
    for d in chuoi(p, "cau", "eat the bear\ngo north\nthe princess kill the bear\nbear door\nthe 5 bear", 500).splitlines()[:30]:
        try:
            c = phan_tich(quet(d))
            hang.append([d, c.chu_ngu, c.dong_tu, c.bo_ngu, "—"])
        except LoiCuPhap as e:
            hang.append([d, "", "", "", str(e)])
    return {"so_luong": sum(h[4] == "—" for h in hang), "cong_thuc": f"Số câu hiểu được trên {len(hang)} câu",
            "bang": {"cot": ["Câu", "Chủ ngữ", "Động từ", "Bổ ngữ", "Lỗi"], "hang": hang}}


def _chay_web(p):
    hang = []
    for d in chuoi(p, "yeu_cau", "GET /\nGET /hello\nGET /hello?name=An\nPOST /hello greet=Xin+chao&name=%3Cb%3EAn\nGET /abc", 600).splitlines()[:20]:
        phan = d.split()
        if not phan:
            continue
        if phan[0] not in ("GET", "POST") or not 2 <= len(phan) <= 3 or phan[1][0] != "/":
            raise ValueError(f"Yêu cầu '{d}' sai định dạng. Ví dụ: GET /hello?name=An")
        ma, trang = phuc_vu(phan[0], phan[1], phan[2] if len(phan) == 3 else "")
        hang.append([d, ma, trang])
    return {"so_luong": sum(h[1] == 200 for h in hang), "cong_thuc": f"Số yêu cầu thành công trên {len(hang)} yêu cầu",
            "bang": {"cot": ["Yêu cầu gửi tới", "Mã trạng thái", "Trang trả về"], "hang": hang}}


_BD, _QD, _DS, _LO, _LH = "Bắt đầu với Python", "Quyết định và lặp", "Danh sách và từ điển", "Lớp và đối tượng", "Chương trình lớn hơn"

DANH_MUC = {
    "py_bieu_thuc": ("Số và phép tính", _BD, "LP Bài 1–3", [("bieu_thuc", "Biểu thức không có ngoặc", "100 - 25 * 3 % 4")], _chay_bieu_thuc),
    "py_bien":      ("Biến và phép gán", _BD, "LP Bài 4", [("ma", "Các dòng gán", _GAN_MAU)], _chay_bien),
    "py_chuoi":     ("Chuỗi và ký tự thoát", _BD, "LP Bài 6–7, Bài 9–10", [("ma", "Phần chữ giữa hai dấu nháy", r"Meo an:\n\t* Ca\n\t* Hat \"ngon\"")], _chay_chuoi),
    "py_khuon":     ("Định dạng chuỗi với f-string", _BD, "LP Bài 5–8", [("khuon", "Khuôn (phần chữ của f-string)", "Toi la {ten}, {tuoi} tuoi, cao {cao:.2f} m. Dang tho: {ten!r}"), ("bien", "Các biến", "ten=An tuoi=20 cao=1.654")], _chay_khuon),
    "py_nhap":      ("Nhập liệu với input và argv", _BD, "LP Bài 11–14", [("ten", "Các tên bên trái dấu =", "script a b"), ("lenh", "Dòng lệnh sau chữ python", "ex13.py 5 3")], _chay_nhap),
    "py_tep":       ("Đọc và ghi tệp", _BD, "LP Bài 15–17, Bài 20", [("che_do", "Chế độ mở: r, w hoặc a", "r"), ("noi_dung", "Nội dung tệp ban đầu", "dong mot\ndong hai\ndong ba\n"), ("lenh", "Các lệnh: read, readline, seek số, write chữ", "readline\nreadline\nseek 0\nread\nread")], _chay_tep),
    "py_ham":       ("Hàm, tham số và return", _BD, "LP Bài 18–21, Bài 24–25", [("tuoi", "tuoi", 35), ("cao", "cao", 74), ("nang", "nang", 180), ("iq", "iq", 50)], _chay_ham),
    "py_logic":     ("Biểu thức logic: and, or, not", _QD, "LP Bài 27–28", [("bieu_thuc", "Biểu thức logic", '3 != 4 and not ("a" != "b" or 5 == 5)')], _chay_logic),
    "py_if":        ("if, elif, else và if lồng nhau", _QD, "LP Bài 29–31", [("nguoi", "Số người", 30), ("xe_con", "Số xe con", 40), ("xe_buyt", "Số xe buýt", 15), ("cua", "Chọn cửa", "1"), ("chon", "Lựa chọn sau cửa", "2")], _chay_if),
    "py_lap":       ("Vòng lặp for và while", _QD, "LP Bài 32–33", [("gioi_han", "Dừng trước số này (≤ 200)", 6), ("buoc", "Bước tăng", 1)], _chay_lap),
    "py_danh_sach": ("Danh sách: chỉ số, cắt lát, thêm, bớt", _DS, "LP Bài 34, Bài 38", [("do", "Các món đang có", "tao cam qua dien_thoai den duong"), ("kho", "Kho để lấy thêm", "ngay dem nhac dia ngo chuoi be_gai be_trai"), ("can", "Số món cần có", 10), ("i", "Lấy phần tử ở chỉ số", -1), ("dau", "Cắt lát từ", 3), ("cuoi", "Cắt lát tới trước", 5)], _chay_danh_sach),
    "py_tu_dien":   ("Từ điển: tra theo khoá", _DS, "LP Bài 39", [("ma", "Tỉnh → mã tỉnh", "HaNoi=HN Hue=HUE DaNang=DN SaiGon=SG"), ("mon", "Mã tỉnh → món ăn", "HN=pho HUE=bun_bo DN=mi_quang"), ("hoi", "Các tỉnh cần tra", "Hue SaiGon CaMau Hue")], _chay_tu_dien),
    "py_lop":       ("Mô-đun, lớp và đối tượng", _LO, "LP Bài 40–41", [("ten_a", "Tên nhân vật A", "An"), ("mau_a", "Máu của A", 30), ("suc_a", "Sức đánh của A", 7), ("ten_b", "Tên nhân vật B", "Rong"), ("mau_b", "Máu của B", 40), ("suc_b", "Sức đánh của B", 5)], _chay_lop),
    "py_ke_thua":   ("Kế thừa và hợp thành", _LO, "LP Bài 42, Bài 44", [("cac_lop", "Các lớp: Lớp(LớpCha) = phương thức", _LOP_MAU), ("lop", "Lớp của đối tượng", "Meo"), ("ten", "Phương thức cần gọi", "an")], _chay_ke_thua),
    "py_tro_choi":  ("Trò chơi và máy trạng thái", _LO, "LP Bài 35–36, Bài 43, Bài 45", [("hanh_dong", "Các hành động", "noi_dua 123 417 dat_nhe 3")], _chay_tro_choi),
    "py_kiem_thu":  ("Bộ khung dự án và kiểm thử tự động", _LH, "LP Bài 46–47", [("them_test_sai", "Thêm một test cố ý sai (1 / 0)", 1)], _chay_kiem_thu),
    "py_tu_vung":   ("Tách câu lệnh thành từ loại", _LH, "LP Bài 48", [("cau", "Câu tiếng Anh", "go THROUGH the door and kill 3 bear")], _chay_tu_vung),
    "py_cau":       ("Phân tích câu: chủ ngữ, động từ, bổ ngữ", _LH, "LP Bài 49", [("cau", "Mỗi dòng một câu tiếng Anh", "eat the bear\ngo north\nthe princess kill the bear\nbear door\nthe 5 bear")], _chay_cau),
    "py_web":       ("Trang web đầu tiên: đường dẫn và biểu mẫu", _LH, "LP Bài 50–52", [("yeu_cau", "Mỗi dòng một yêu cầu", "GET /\nGET /hello\nGET /hello?name=An\nPOST /hello greet=Xin+chao&name=%3Cb%3EAn\nGET /abc")], _chay_web),
}
