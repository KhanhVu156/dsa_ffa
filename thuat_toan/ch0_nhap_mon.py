"""
NHẬP MÔN — LẬP TRÌNH CƠ BẢN VỚI C  [LC: Learn C the Hard Way, Zed A. Shaw]

Mã Python ở đây diễn lại việc máy làm khi chạy chương trình C (bit, ô nhớ, địa chỉ, vùng heap)
để mô phỏng được từng bước. Bản C thật của mỗi bài nằm ở ma_khac/<khoá>.c.
"""

from ._chung import so_nguyen, day_so, chuoi


# ==============================================================================
# BẮT ĐẦU
# ==============================================================================

def in_dinh_dang(khuon, doi_so):
    """Như printf: chép khuôn ra màn hình, gặp % thì thay bằng đối số kế tiếp."""
    ra, i, k = "", 0, 0
    while i < len(khuon):
        if khuon[i] != "%":
            ra += khuon[i]
            i += 1
            continue
        ma = khuon[i + 1:i + 2]
        if ma == "%":
            ra += "%"
        elif ma not in ("d", "f", "c", "s"):
            raise ValueError(f"Mã định dạng '%{ma}' không được hỗ trợ.")
        elif k == len(doi_so):
            raise ValueError("Khuôn có nhiều mã định dạng hơn số đối số.")
        else:
            ra += doi_ra_chu(ma, doi_so[k])
            k += 1
        i += 2
    return ra


def doi_ra_chu(ma, x):
    """Đổi một đối số thành chữ theo mã định dạng."""
    if ma == "d":
        return str(int(x))
    if ma == "f":
        return f"{float(x):.6f}"        # C in 6 chữ số sau dấu chấm
    if ma == "c":
        return x[0]
    return x


def luu_vao_kieu(x, so_bit, co_dau):
    """Giá trị đọc lại được sau khi cất số nguyên x vào một kiểu có so_bit bit."""
    bit = [0] * so_bit
    con = x % 2 ** so_bit               # máy chỉ giữ so_bit bit cuối
    for i in range(so_bit - 1, -1, -1):
        bit[i] = con % 2
        con //= 2
    gia_tri = 0
    for b in bit:
        gia_tri = gia_tri * 2 + b
    if co_dau and bit[0] == 1:          # bit đầu là bit dấu
        gia_tri -= 2 ** so_bit
    return gia_tri, bit


def chia_kieu_c(a, b):
    """Phép / và % của C trên số nguyên: thương bị cắt phần lẻ."""
    if b == 0:
        raise ValueError("Không chia được cho 0.")
    thuong = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        thuong = -thuong
    return thuong, a - thuong * b


def toan_tu_bit(a, b):
    """Tính a & b, a | b, a ^ b trên từng bit của số 8 bit."""
    va, hoac, khac = [0] * 8, [0] * 8, [0] * 8
    a, b = a % 256, b % 256
    for i in range(7, -1, -1):
        x, y = a % 2, b % 2
        va[i] = 1 if x == 1 and y == 1 else 0
        hoac[i] = 1 if x == 1 or y == 1 else 0
        khac[i] = 1 if x != y else 0
        a //= 2
        b //= 2
    return va, hoac, khac


# ==============================================================================
# RẼ NHÁNH VÀ LẶP
# ==============================================================================

def xep_loai(diem):
    """Xét điều kiện từ trên xuống, dừng ở nhánh đúng đầu tiên."""
    if diem < 0 or diem > 10:
        return "Điểm sai"
    elif diem >= 8:
        return "Loại giỏi"
    elif diem >= 6.5:
        return "Loại khá"
    elif diem >= 5:
        return "Loại trung bình"
    else:
        return "Loại yếu"


def tach_chu_so(n):
    """Lấy dần chữ số cuối của n. Trả về (tổng chữ số, số viết ngược, số vòng lặp)."""
    tong, nguoc, vong = 0, 0, 0
    while n > 0:
        chu_so = n % 10
        tong += chu_so
        nguoc = nguoc * 10 + chu_so
        n //= 10
        vong += 1
    return tong, nguoc, vong


def bang_nhan(so_hang, so_cot):
    """Hai vòng for lồng nhau: vòng trong chạy trọn một lượt cho mỗi bước của vòng ngoài."""
    bang = [[0] * so_cot for _ in range(so_hang)]
    for i in range(so_hang):
        for j in range(so_cot):
            bang[i][j] = (i + 1) * (j + 1)
    return bang


def tam_giac_sao(n):
    """Hàng thứ i có i dấu sao: giới hạn của vòng trong phụ thuộc vòng ngoài."""
    hang = []
    for i in range(1, n + 1):
        dong = ""
        for _ in range(i):
            dong += "*"
        hang.append(dong)
    return hang


def chay_switch(chon, nhan, lenh, co_break):
    """Nhảy tới nhãn case khớp (hoặc default ở cuối) rồi chạy tới khi gặp break."""
    da_chay = []
    i = 0
    while i < len(nhan) and nhan[i] != chon:
        i += 1
    while i < len(lenh):
        da_chay.append(lenh[i])
        if co_break[i]:
            break
        i += 1                          # không có break: rơi xuống case sau
    return da_chay


# ==============================================================================
# MẢNG VÀ CHUỖI
# ==============================================================================

def chen_vao_mang(o, n, vi_tri, x):
    """Chèn x vào mảng o có n phần tử đang dùng. Trả về số phần tử mới."""
    if n == len(o):
        raise ValueError("Mảng đã đầy, không chèn thêm được.")
    if vi_tri < 0 or vi_tri > n:
        raise ValueError("Vị trí chèn nằm ngoài mảng.")
    i = n
    while i > vi_tri:
        o[i] = o[i - 1]                 # dời sang phải, bắt đầu từ cuối
        i -= 1
    o[vi_tri] = x
    return n + 1


def do_dai_chuoi(o):
    """Như strlen: đếm tới khi gặp ký tự kết thúc."""
    i = 0
    while o[i] != "\\0":
        i += 1
    return i


def chep_chuoi(nguon, kich_thuoc):
    """Chép vào vùng đích có kich_thuoc ô, luôn chừa một ô cho ký tự kết thúc."""
    dich = ["?"] * kich_thuoc
    i = 0
    while i < kich_thuoc - 1 and nguon[i] != "\\0":
        dich[i] = nguon[i]
        i += 1
    dich[i] = "\\0"
    return dich


def tach_doi_so(lenh):
    """Tách dòng lệnh thành argv; phần trong ngoặc kép được giữ nguyên thành một đối số."""
    argv, tu, dang_doc, trong_ngoac = [], "", False, False
    for ch in lenh:
        if ch == '"':
            trong_ngoac = not trong_ngoac
            dang_doc = True
        elif ch == " " and not trong_ngoac:
            if dang_doc:
                argv.append(tu)
            tu, dang_doc = "", False
        else:
            tu += ch
            dang_doc = True
    if trong_ngoac:
        raise ValueError("Dòng lệnh thiếu dấu ngoặc kép đóng.")
    if dang_doc:
        argv.append(tu)
    return argv


# ==============================================================================
# HÀM VÀ CON TRỎ
# ==============================================================================

def doi_cho_ban_sao(x, y):
    """void f(int x, int y): x, y là bản sao nên bên gọi không đổi."""
    tam = x
    x = y
    y = tam


def doi_cho_qua_con_tro(bo_nho, p, q):
    """void f(int *p, int *q): sửa thẳng vào ô nhớ mà p và q trỏ tới."""
    tam = bo_nho[p]
    bo_nho[p] = bo_nho[q]
    bo_nho[q] = tam


def thu_hai_cach_doi_cho(a, b):
    """Trả về nội dung hai ô nhớ sau từng cách gọi."""
    bo_nho = [a, b]
    doi_cho_ban_sao(bo_nho[0], bo_nho[1])
    sau_ban_sao = list(bo_nho)
    doi_cho_qua_con_tro(bo_nho, 0, 1)
    return sau_ban_sao, bo_nho


def giai_thua(n, tinh):
    """tinh giữ biến static: cả chương trình chỉ có một bản."""
    tinh["so_lan_goi"] += 1
    ket_qua = 1                         # biến cục bộ: mỗi lời gọi có một bản riêng
    if n > 1:
        ket_qua = n * giai_thua(n - 1, tinh)
    return ket_qua


def tong_bang_con_tro(bo_nho, dau, n):
    """Cộng n ô liên tiếp bằng cách cho con trỏ p chạy từ đầu tới cuối."""
    p = dau
    cuoi = dau + n                      # ngay sau ô cuối cùng
    tong = 0
    while p != cuoi:
        tong += bo_nho[p]               # *p
        p += 1                          # p++
    return tong


def dao_bang_con_tro(bo_nho, p, q):
    """Đảo ngược đoạn từ ô p tới ô q bằng hai con trỏ tiến lại gần nhau."""
    while p < q:
        bo_nho[p], bo_nho[q] = bo_nho[q], bo_nho[p]
        p += 1
        q -= 1


def tang(a, b):
    """Dương nghĩa là a phải đứng sau b."""
    return a - b


def giam(a, b):
    return b - a


def theo_hang_don_vi(a, b):
    return a % 10 - b % 10


def sap_xep_theo(a, so_sanh):
    """Sắp xếp nổi bọt; hàm so_sanh do bên gọi truyền vào quyết định thứ tự."""
    a = list(a)
    for i in range(len(a) - 1, 0, -1):
        for j in range(i):
            if so_sanh(a[j], a[j + 1]) > 0:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


# ==============================================================================
# STRUCT VÀ BỘ NHỚ
# ==============================================================================

def bo_cuc_struct(kich_thuoc):
    """Xếp các trường vào bộ nhớ. Trả về (vị trí từng trường, từng byte thuộc trường nào)."""
    byte, vi_tri = [], []
    for i, co in enumerate(kich_thuoc):
        while len(byte) % co != 0:
            byte.append("-")            # byte đệm
        vi_tri.append(len(byte))
        for _ in range(co):
            byte.append(i)
    while len(byte) % max(kich_thuoc) != 0:
        byte.append("-")
    return vi_tri, byte


def cap_phat(heap, ten, so_o):
    """malloc đơn giản: lấy đoạn trống đầu tiên đủ dài. Trả về vị trí đầu, hoặc None (NULL)."""
    trong = 0
    for i in range(len(heap)):
        trong = trong + 1 if heap[i] == "." else 0
        if trong == so_o:
            dau = i - so_o + 1
            for j in range(dau, i + 1):
                heap[j] = ten
            return dau
    return None


def giai_phong(heap, dau, so_o):
    """free: trả các ô về trạng thái trống. Dữ liệu cũ không còn được dùng nữa."""
    for i in range(dau, dau + so_o):
        heap[i] = "."


def chay_lenh_bo_nho(lenh, kich_thuoc):
    """Chạy các lệnh (tên, số ô); số ô bằng 0 là free. Trả về (heap, khối còn giữ, nhật ký)."""
    heap, dang_giu, nhat_ky = ["."] * kich_thuoc, {}, []
    for ten, so_o in lenh:
        if so_o == 0:
            if ten not in dang_giu:
                raise ValueError(f"free({ten}) khi khối này không được giữ: lỗi giải phóng hai lần.")
            giai_phong(heap, *dang_giu.pop(ten))
            nhat_ky.append(f"free({ten})")
            continue
        if ten in dang_giu:
            raise ValueError(f"Gán đè lên {ten} khi chưa free: khối cũ bị rò rỉ.")
        dau = cap_phat(heap, ten, so_o)
        nhat_ky.append(f"{ten} = malloc({so_o}) → {'NULL' if dau is None else dau}")
        if dau is not None:
            dang_giu[ten] = (dau, so_o)
    return heap, dang_giu, nhat_ky


def gap_doi(suc_chua):
    return suc_chua * 2


def them_bon_o(suc_chua):
    return suc_chua + 4


def them_lien_tiep(n, mo_rong):
    """Thêm 1..n vào mảng động. Trả về (các ô, số phần tử, số lần chép khi mở rộng)."""
    o, so, chep = [None], 0, 0
    for x in range(1, n + 1):
        if so == len(o):
            moi = [None] * mo_rong(len(o))
            for i in range(so):
                moi[i] = o[i]
                chep += 1
            o = moi
        o[so] = x
        so += 1
    return o, so, chep


# ==============================================================================
# NHẬP LIỆU VÀ LẬP TRÌNH PHÒNG THỦ
# ==============================================================================

def doc_so_nguyen(dong):
    """Đọc một số int từ dòng chữ. Trả về (lỗi, số); lỗi rỗng nghĩa là đọc được."""
    i, dau, so = 0, 1, 0
    while i < len(dong) and dong[i] == " ":
        i += 1
    if i < len(dong) and dong[i] in "+-":
        dau = -1 if dong[i] == "-" else 1
        i += 1
    bat_dau = i
    while i < len(dong) and "0" <= dong[i] <= "9":
        so = so * 10 + int(dong[i])
        i += 1
    so *= dau
    if i == bat_dau:
        return "Không có chữ số nào", 0
    if i < len(dong):
        return "Còn ký tự thừa sau số", so
    if so < -2 ** 31 or so > 2 ** 31 - 1:
        return "Vượt giới hạn của int", 0
    return "", so


def cong_an_toan(a, b):
    """Kiểm tra trước khi cộng hai số int. Trả về (mã lỗi, tổng); mã lỗi 0 là thành công."""
    if b > 0 and a > 2 ** 31 - 1 - b:
        return -1, 0
    if b < 0 and a < -2 ** 31 - b:
        return -1, 0
    return 0, a + b


def trung_binh(a):
    """Mã lỗi: 0 thành công, -1 tràn số, -2 mảng rỗng."""
    if len(a) == 0:
        return -2, 0
    tong = 0
    for x in a:
        loi, tong = cong_an_toan(tong, x)
        if loi != 0:
            return loi, 0
    return 0, tong / len(a)


# ==============================================================================
# HÀM CHẠY CHO WEB
# ==============================================================================

def _chay_in(p):
    khuon, ds = chuoi(p, "khuon", "Toi la %s, %d tuoi, cao %f m", 200), chuoi(p, "doi_so", "An 20 1.65", 200).split()
    try:
        ra = in_dinh_dang(khuon, ds)
    except ValueError as e:
        if str(e).startswith(("Mã", "Khuôn")):
            raise
        raise ValueError("Đối số không khớp kiểu với mã định dạng (%d cần số nguyên, %f cần số thực).") from None
    return {"so_luong": len(ra), "cong_thuc": "Số ký tự in ra (printf cũng trả về số này)", "ket_qua": [ra]}


def _chay_kieu(p):
    x = so_nguyen(p, "x", 300, -10 ** 12, 10 ** 12)
    hang = []
    for ten, so_bit, co_dau in (("signed char", 8, True), ("unsigned char", 8, False), ("short", 16, True), ("int", 32, True)):
        gia_tri, bit = luu_vao_kieu(x, so_bit, co_dau)
        nho = -2 ** (so_bit - 1) if co_dau else 0
        hang.append([ten, so_bit // 8, f"{nho} … {nho + 2 ** so_bit - 1}", gia_tri, "".join(map(str, bit))])
    return {"so_luong": hang[0][3], "cong_thuc": f"Giá trị của {x} khi cất vào signed char",
            "bang": {"cot": ["Kiểu", "Số byte", "Giới hạn", "Giá trị đọc lại", "Các bit"], "hang": hang}}


def _chay_toan_tu(p):
    a, b = so_nguyen(p, "a", -29, -128, 127), so_nguyen(p, "b", 5, -128, 127)
    thuong, du = chia_kieu_c(a, b)
    va, hoac, khac = toan_tu_bit(a, b)
    viet = lambda bit: "".join(map(str, bit))
    return {"so_luong": thuong, "cong_thuc": f"{a} / {b} trong C",
            "ghi_chu": f"Chia lấy phần thực phải đổi kiểu trước: (double)a / b = {a / b:.4f}",
            "bang": {"cot": ["Biểu thức", "Giá trị", "8 bit"],
                     "hang": [["a / b", thuong, ""], ["a % b", du, ""], ["a & b", a & b, viet(va)], ["a | b", a | b, viet(hoac)],
                              ["a ^ b", a ^ b, viet(khac)], ["a && b", int(bool(a and b)), ""], ["a > b", int(a > b), ""]]}}


def _chay_if(p):
    ds = day_so(p, "diem", "9 6.5 4.9 11 5", toi_da=100, kieu=float, toi_thieu=1)
    hang = [[f"{d:g}", xep_loai(d)] for d in ds]
    return {"so_luong": sum(5 <= d <= 10 for d in ds), "cong_thuc": f"Số điểm đạt trên {len(ds)} điểm",
            "bang": {"cot": ["Điểm", "Nhánh được chọn"], "hang": hang}}


def _chay_while(p):
    n = so_nguyen(p, "n", 2024, 0, 10 ** 18)
    tong, nguoc, vong = tach_chu_so(n)
    return {"so_luong": tong, "cong_thuc": f"Tổng các chữ số của {n}",
            "ket_qua": [f"Số viết ngược: {nguoc}", f"Số vòng lặp: {vong}"]}


def _chay_for(p):
    h, c = so_nguyen(p, "h", 4, 1, 20), so_nguyen(p, "c", 5, 1, 20)
    return {"so_luong": h * c, "cong_thuc": f"Số lần chạy của vòng trong: {h} × {c}",
            "luoi": {"tieu_de": "Bảng nhân", "o": bang_nhan(h, c)}, "ket_qua": tam_giac_sao(h)}


def _chay_switch(p):
    chon = so_nguyen(p, "chon", 2, 0, 9)
    br = day_so(p, "co_break", "1 0 1", toi_da=3, toi_thieu=3)
    da_chay = chay_switch(chon, [1, 2, 3], ["Pha trà", "Pha cà phê", "Rót nước cam", "Báo không có món này"], [*map(bool, br), True])
    return {"so_luong": len(da_chay), "cong_thuc": f"Số lệnh được chạy khi chọn {chon}", "ket_qua": da_chay}


def _chay_mang(p):
    a = day_so(p, "a", "10 12 13 14 20", toi_da=20)
    x, vi_tri, cho = so_nguyen(p, "x", 11, -10 ** 9, 10 ** 9), so_nguyen(p, "vi_tri", 1, 0, 100), so_nguyen(p, "suc_chua", 8, 1, 24)
    if len(a) > cho:
        raise ValueError("Dãy ban đầu dài hơn sức chứa của mảng.")
    o = a + [0] * (cho - len(a))
    n = chen_vao_mang(o, len(a), vi_tri, x)
    return {"so_luong": n, "cong_thuc": "Số phần tử đang dùng sau khi chèn",
            "ghi_chu": f"sizeof(o) = {cho} × 4 = {4 * cho} byte, dù chỉ dùng {n} ô.",
            "bang": {"cot": ["Chỉ số", "Giá trị", "Cách đầu mảng (byte)"], "hang": [[i, v, 4 * i] for i, v in enumerate(o)]}}


def _chay_chuoi(p):
    s, k = chuoi(p, "s", "Xin chao", 40), so_nguyen(p, "kich_thuoc", 6, 1, 50)
    if not s.isascii():
        raise ValueError("Hãy nhập chữ không dấu: mỗi chữ có dấu chiếm nhiều hơn một ô char.")
    o = [*s, "\\0"]
    dich = chep_chuoi(o, k)
    n = do_dai_chuoi(dich)
    return {"so_luong": n, "cong_thuc": "Độ dài chuỗi trong vùng đích", "luoi": {"tieu_de": "Từng ô của vùng đích", "o": [list(range(k)), dich]},
            "ket_qua": [f"Chuỗi nguồn: strlen = {do_dai_chuoi(o)}, cần {len(o)} ô", f"Bị cắt mất {len(s) - n} ký tự"]}


def _chay_doi_so(p):
    argv = tach_doi_so(chuoi(p, "lenh", './chao An "Tran Binh" 20', 200))
    return {"so_luong": len(argv), "cong_thuc": "argc", "ket_qua": [f"argv[{i}] = {t}" for i, t in enumerate(argv)] + [f"argv[{len(argv)}] = NULL"]}


def _chay_ham(p):
    a, b = so_nguyen(p, "a", 3, -10 ** 6, 10 ** 6), so_nguyen(p, "b", 7, -10 ** 6, 10 ** 6)
    sao, tro = thu_hai_cach_doi_cho(a, b)
    return {"so_luong": f"{tro[0]}, {tro[1]}", "cong_thuc": "a và b sau khi đổi chỗ qua con trỏ",
            "bang": {"cot": ["Lời gọi", "a", "b"], "hang": [["Ban đầu", a, b], ["f(a, b)", *sao], ["g(&a, &b)", *tro]]}}


def _chay_pham_vi(p):
    n = so_nguyen(p, "n", 5, 0, 20)
    tinh = {"so_lan_goi": 0}
    gt = giai_thua(n, tinh)
    lan_1 = tinh["so_lan_goi"]
    giai_thua(n, tinh)
    return {"so_luong": gt, "cong_thuc": f"{n}!",
            "ket_qua": [f"so_lan_goi sau lần gọi thứ nhất: {lan_1}", f"so_lan_goi sau lần gọi thứ hai: {tinh['so_lan_goi']} (biến static không bị đặt lại)"]}


def _chay_con_tro(p):
    a = day_so(p, "a", "23 43 12 89 2", toi_da=30, toi_thieu=1)
    bo_nho = [0, 0] + a + [0]
    tong = tong_bang_con_tro(bo_nho, 2, len(a))
    dao_bang_con_tro(bo_nho, 2, len(a) + 1)
    return {"so_luong": tong, "cong_thuc": "Tổng tính bằng con trỏ",
            "bang": {"cot": ["Con trỏ", "Ô nhớ", "Giá trị trước", "Giá trị sau khi đảo"],
                     "hang": [[f"p + {i}", i + 2, v, bo_nho[i + 2]] for i, v in enumerate(a)]}}


def _chay_con_tro_ham(p):
    a = day_so(p, "a", "41 17 30 25 8 72", toi_da=60, toi_thieu=1)
    hang = [["tang", sap_xep_theo(a, tang)], ["giam", sap_xep_theo(a, giam)], ["theo_hang_don_vi", sap_xep_theo(a, theo_hang_don_vi)]]
    return {"so_luong": 3, "cong_thuc": "Số thứ tự khác nhau từ cùng một hàm sắp xếp",
            "bang": {"cot": ["Hàm so sánh", "Kết quả"], "hang": [[t, " ".join(map(str, k))] for t, k in hang]}}


_CO_KIEU = {"char": 1, "short": 2, "int": 4, "float": 4, "long": 8, "double": 8}


def _chay_struct(p):
    ten = chuoi(p, "truong", "char int char double", 200).split()
    if not 1 <= len(ten) <= 12 or any(t not in _CO_KIEU for t in ten):
        raise ValueError(f"Nhập từ 1 đến 12 kiểu trong số: {', '.join(_CO_KIEU)}.")
    co = [_CO_KIEU[t] for t in ten]
    vi_tri, byte = bo_cuc_struct(co)
    tam = byte + [""] * (-len(byte) % 8)
    return {"so_luong": len(byte), "cong_thuc": "sizeof(struct), tính bằng byte",
            "ghi_chu": f"Dữ liệu chiếm {sum(co)} byte, byte đệm chiếm {len(byte) - sum(co)}.",
            "luoi": {"tieu_de": "Mỗi hàng 8 byte; số là thứ tự trường, dấu - là byte đệm", "o": [tam[i:i + 8] for i in range(0, len(tam), 8)]},
            "bang": {"cot": ["Trường", "Kiểu", "Số byte", "Vị trí"], "hang": [[i, t, c, v] for i, (t, c, v) in enumerate(zip(ten, co, vi_tri))]}}


def _doc_lenh_bo_nho(p):
    lenh = []
    for t in chuoi(p, "lenh", "a=4 b=3 -a c=2 d=6", 200).split():
        ten, _, so = t.partition("=")
        if t[0] == "-" and t[1:].isalpha():
            lenh.append((t[1:], 0))
        elif ten.isalpha() and so.isdecimal() and 1 <= int(so) <= 40:
            lenh.append((ten, int(so)))
        else:
            raise ValueError(f"Lệnh '{t}' sai định dạng. Ví dụ: a=4 là a = malloc(4), -a là free(a).")
    return lenh


def _chay_heap(p):
    heap, giu, nhat_ky = chay_lenh_bo_nho(_doc_lenh_bo_nho(p), so_nguyen(p, "kich_thuoc", 12, 1, 40))
    return {"so_luong": sum(n for _, n in giu.values()), "cong_thuc": "Số ô chưa được free khi chương trình kết thúc",
            "ghi_chu": f"Khối bị rò rỉ: {', '.join(giu)}" if giu else "Không rò rỉ bộ nhớ.",
            "ket_qua": nhat_ky, "luoi": {"tieu_de": "Vùng heap lúc cuối", "o": [heap]}}


def _chay_mang_dong(p):
    n = so_nguyen(p, "n", 20, 1, 5000)
    hang = [[ten, len(o), chep, f"{chep / n:.2f}"] for ten, (o, _, chep) in
            (("Gấp đôi", them_lien_tiep(n, gap_doi)), ("Thêm 4 ô", them_lien_tiep(n, them_bon_o)))]
    return {"so_luong": hang[0][2], "cong_thuc": f"Số lần chép khi thêm {n} phần tử và mở rộng gấp đôi",
            "bang": {"cot": ["Cách mở rộng", "Sức chứa cuối", "Số lần chép", "Số lần chép / phần tử"], "hang": hang}}


def _chay_nhap(p):
    ds = chuoi(p, "dong", "42\n -7\n12abc\nhello\n99999999999", 500).replace("\r", "").split("\n")
    kq = [(d, *doc_so_nguyen(d)) for d in ds]
    return {"so_luong": sum(not loi for _, loi, _ in kq), "cong_thuc": f"Số dòng hợp lệ trên {len(ds)} dòng",
            "bang": {"cot": ["Dòng nhập", "Số đọc được", "Lỗi"], "hang": [[d, "" if loi else so, loi or "—"] for d, loi, so in kq]}}


def _chay_phong_thu(p):
    a = day_so(p, "a", "2000000000 100000000 50000000", toi_da=100)
    if any(not -2 ** 31 <= x < 2 ** 31 for x in a):
        raise ValueError("Mỗi số phải vừa một biến int, tức từ -2147483648 đến 2147483647.")
    ma, tb = trung_binh(a)
    return {"so_luong": f"{tb:.2f}" if ma == 0 else "—", "cong_thuc": "Trung bình cộng",
            "ket_qua": [f"Mã lỗi trả về: {ma}", {0: "Thành công", -1: "Tràn số khi cộng, dừng trước khi tổng bị sai", -2: "Mảng rỗng, không thể chia cho 0"}[ma]]}


DANH_MUC = {
    "c_printf":      ("Chương trình đầu tiên và printf", "Bắt đầu với C", "LC Bài 1–3", [("khuon", "Khuôn định dạng", "Toi la %s, %d tuoi, cao %f m"), ("doi_so", "Các đối số, cách nhau bởi dấu cách", "An 20 1.65")], _chay_in),
    "c_kieu":        ("Biến và kiểu dữ liệu", "Bắt đầu với C", "LC Bài 7, Bài 21", [("x", "Số cần cất", 300)], _chay_kieu),
    "c_toan_tu":     ("Toán tử số học, logic và bit", "Bắt đầu với C", "LC Bài 5, Bài 21", [("a", "a (-128 đến 127)", -29), ("b", "b (-128 đến 127)", 5)], _chay_toan_tu),
    "c_if":          ("Rẽ nhánh với if, else if, else", "Rẽ nhánh và lặp", "LC Bài 8", [("diem", "Các điểm cần xếp loại", "9 6.5 4.9 11 5")], _chay_if),
    "c_switch":      ("switch, case và break", "Rẽ nhánh và lặp", "LC Bài 10", [("chon", "Giá trị chọn (0–9)", 2), ("co_break", "case 1, 2, 3 có break không (1 / 0)", "1 0 1")], _chay_switch),
    "c_while":       ("Vòng lặp while: tách chữ số", "Rẽ nhánh và lặp", "LC Bài 9", [("n", "Số nguyên không âm", 2024)], _chay_while),
    "c_for":         ("Vòng lặp for lồng nhau", "Rẽ nhánh và lặp", "LC Bài 13", [("h", "Số hàng (≤ 20)", 4), ("c", "Số cột (≤ 20)", 5)], _chay_for),
    "c_mang":        ("Mảng, sizeof và chèn phần tử", "Mảng và chuỗi ký tự", "LC Bài 11–12", [("a", "Các phần tử ban đầu", "10 12 13 14 20"), ("x", "Số cần chèn", 11), ("vi_tri", "Chèn vào chỉ số", 1), ("suc_chua", "Sức chứa của mảng", 8)], _chay_mang),
    "c_chuoi":       ("Chuỗi ký tự và ký tự kết thúc", "Mảng và chuỗi ký tự", "LC Bài 11, Bài 27, Bài 36", [("s", "Chuỗi nguồn (không dấu)", "Xin chao"), ("kich_thuoc", "Số ô của vùng đích", 6)], _chay_chuoi),
    "c_doi_so":      ("Đối số dòng lệnh: argc, argv", "Mảng và chuỗi ký tự", "LC Bài 13–14", [("lenh", "Dòng lệnh", './chao An "Tran Binh" 20')], _chay_doi_so),
    "c_ham":         ("Hàm: truyền giá trị và truyền con trỏ", "Hàm và con trỏ", "LC Bài 14–15", [("a", "a", 3), ("b", "b", 7)], _chay_ham),
    "c_pham_vi":     ("Phạm vi biến, stack và static", "Hàm và con trỏ", "LC Bài 22", [("n", "n (≤ 20)", 5)], _chay_pham_vi),
    "c_con_tro":     ("Con trỏ và số học con trỏ", "Hàm và con trỏ", "LC Bài 15", [("a", "Mảng", "23 43 12 89 2")], _chay_con_tro),
    "c_con_tro_ham": ("Con trỏ hàm: sắp xếp theo hàm so sánh", "Hàm và con trỏ", "LC Bài 18", [("a", "Dãy số", "41 17 30 25 8 72")], _chay_con_tro_ham),
    "c_struct":      ("struct và cách xếp trong bộ nhớ", "Struct và bộ nhớ động", "LC Bài 16", [("truong", "Kiểu của các trường, theo thứ tự", "char int char double")], _chay_struct),
    "c_heap":        ("Cấp phát động: malloc và free", "Struct và bộ nhớ động", "LC Bài 17", [("lenh", "Lệnh (a=4 là malloc, -a là free)", "a=4 b=3 -a c=2 d=6"), ("kich_thuoc", "Số ô của heap (≤ 40)", 12)], _chay_heap),
    "c_mang_dong":   ("Mảng động tự mở rộng", "Struct và bộ nhớ động", "LC Bài 34", [("n", "Số phần tử cần thêm (≤ 5000)", 20)], _chay_mang_dong),
    "c_nhap":        ("Đọc dữ liệu nhập và báo lỗi", "Lập trình phòng thủ", "LC Bài 24", [("dong", "Các dòng người dùng gõ", "42\n -7\n12abc\nhello\n99999999999")], _chay_nhap),
    "c_phong_thu":   ("Mã lỗi, tràn số và hành vi không xác định", "Lập trình phòng thủ", "LC Bài 19, Bài 27, Bài 31", [("a", "Các số int", "2000000000 100000000 50000000")], _chay_phong_thu),
}
