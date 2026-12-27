"""Mã giả của từng bài. Quy ước: ← là phép gán, thụt lề là khối lệnh, a[1..n] đánh số từ 1.

Định dạng: dòng '## khoá' mở đầu một bài; khoá trùng với DANH_MUC."""

_VAN_BAN = """
## py_bieu_thuc
TÍNH(biểu thức)
    for nhóm in ({nhân, chia, chia dư}, {cộng, trừ})
        đi từ trái sang phải:
            gặp phép thuộc nhóm: thay "a phép b" bằng kết quả
    return số còn lại
## py_bien
CHẠY(các dòng)
    bảng tên ← rỗng
    for mỗi dòng "tên = vế phải"
        thay mỗi tên trong vế phải bằng giá trị trong bảng, thiếu thì báo NameError
        bảng tên[tên] ← TÍNH(vế phải)
## py_chuoi
ĐỌC-CHUỖI(mã)
    while còn ký tự
        if gặp dấu \\ và ký tự sau là n, t, \\, " hoặc '
            thêm ký tự đặc biệt tương ứng
            bỏ qua hai ký tự
        else
            thêm ký tự đang đọc
            bỏ qua một ký tự
## py_khuon
ĐIỀN-KHUÔN(khuôn, biến)
    for mỗi phần của khuôn
        if là chữ thường: chép nguyên
        else if là {tên}: in str(biến[tên])
        else if là {tên:.2f}: in biến[tên] với 2 chữ số sau dấu chấm
        else if là {tên!r}: in repr(biến[tên])
## py_nhap
MỞ-GÓI(các tên, argv)
    if số tên ≠ số giá trị: báo ValueError
    for i ← 0 to n − 1
        gắn tên thứ i vào argv[i]

ĐỔI-RA-SỐ(chữ)
    thử int(chữ); lỗi thì thử float(chữ); vẫn lỗi thì trả về None
## py_tep
READLINE(tệp)
    phần ← các ký tự từ đầu đọc tới hết dòng
    dời đầu đọc tới sau phần vừa đọc
    return phần

WRITE(tệp, s)
    if chế độ "a": đầu đọc ← cuối tệp
    ghi đè s từ vị trí đầu đọc
    dời đầu đọc thêm độ dài của s
## py_ham
CÂU-ĐỐ(tuổi, cao, nặng, iq)
    a ← CHIA(iq, 2)                   // lời gọi trong cùng chạy trước
    b ← NHÂN(nặng, a)
    c ← TRỪ(cao, b)
    return CỘNG(tuổi, c)
## py_logic
RÚT-GỌN(biểu thức)
    thay mỗi phép so sánh bằng True hoặc False
    while còn dấu ngoặc
        tính cặp ngoặc trong cùng, thay bằng kết quả
    tính các not, rồi các and, rồi các or
    return giá trị còn lại
## py_if
CHỌN-XE(người, xe con, xe buýt)
    if xe con > người: nên đi xe con
    else if xe con < người: không nên đi xe con
    else: chưa quyết được
    …                                 // hai cụm if nữa, xét độc lập

HAI-CÁNH-CỬA(cửa, chọn)
    if cửa = 1
        if chọn = 1: … else if chọn = 2: … else: …
    else if cửa = 2: …
    else: đụng tường
## py_lap
DÙNG-WHILE(giới hạn, bước)
    i ← 0
    while i < giới hạn
        thêm i vào dãy
        i ← i + bước

DÙNG-FOR(giới hạn, bước)
    for i in range(0, giới hạn, bước)
        thêm i vào dãy
## py_danh_sach
THÊM-CHO-ĐỦ(đồ, kho, cần)
    while số món < cần and kho còn hàng
        món ← lấy phần tử cuối của kho
        thêm món vào cuối đồ

LẤY(dãy, i)
    if i < 0: i ← i + độ dài dãy
    if i nằm ngoài dãy: báo IndexError
    return dãy[i]
## py_tu_dien
TRA-HAI-BƯỚC(tỉnh)
    mã ← mã tỉnh[tỉnh], không có thì trả về mặc định
    return món ăn[mã], không có thì trả về mặc định

ĐẾM-TỪ(các từ)
    for mỗi từ: đếm[từ] ← đếm[từ] + 1     // chưa có thì coi như 0
## py_lop
class NHÂN-VẬT
    __init__(self, tên, máu, sức đánh): cất vào self
    ĐÁNH(self, đối thủ): đối thủ.máu ← đối thủ.máu − self.sức đánh

ĐẤU(a, b)
    lặp mãi
        a.ĐÁNH(b)
        if b hết máu: return a
        đổi vai a và b
## py_ke_thua
TÌM-PHƯƠNG-THỨC(lớp, tên)
    while lớp ≠ rỗng
        if lớp có phương thức tên: return lớp
        lớp ← lớp cha của lớp
    báo AttributeError
## py_tro_choi
CHƠI(bản đồ, cảnh đầu)
    cảnh ← cảnh đầu
    while cảnh có trong bản đồ
        hành động ← người chơi nhập
        cảnh ← cảnh kế tiếp ứng với hành động
    return cảnh                       // thắng hoặc thua
## py_kiem_thu
CHẠY-KIỂM-THỬ(các test)
    for mỗi hàm test
        thử gọi hàm
        if có AssertionError: ghi "failed"
        else: ghi "passed"
## py_tu_vung
QUÉT(câu)
    for mỗi từ của câu
        if từ có trong bảng từ vựng: ghi (loại, từ)
        else if đổi được sang số: ghi (number, số)
        else: ghi (error, từ)
## py_cau
PHÂN-TÍCH(các cặp)
    bỏ các từ đệm
    if từ kế tiếp là động từ: chủ ngữ ← player
    else: chủ ngữ ← lấy một danh từ, không được thì báo lỗi
    động từ ← lấy một động từ, không được thì báo lỗi
    bổ ngữ ← lấy một danh từ hoặc hướng đi, không được thì báo lỗi
## py_web
PHỤC-VỤ(phương thức, địa chỉ, thân)
    tách địa chỉ thành đường dẫn và phần sau dấu ?
    if đường dẫn = "/": return 200, trang chủ
    if đường dẫn = "/hello"
        if chưa có tham số: return 200, biểu mẫu
        return 200, lời chào với tham số đã thoát HTML
    return 404
## py_comprehension
BÌNH-PHƯƠNG(a, b, k)
    ds ← danh sách rỗng
    for x ← a to b
        if x mod k = 0: thêm x² vào cuối ds
    return ds                         // [x**2 for x in range(a, b + 1) if x % k == 0]
## py_args
GÁN-ĐỐI-SỐ(tham số, theo vị trí, theo tên)
    for mỗi tham số t từ trái sang phải
        if t có một dấu *: t ← tuple các đối số vị trí còn lại
        else if t có hai dấu *: t ← từ điển các đối số tên còn lại
        else if còn đối số vị trí: t ← đối số vị trí kế tiếp
        else if có đối số tên là t: t ← đối số đó
        else: báo TypeError thiếu đối số
    if còn đối số chưa dùng: báo TypeError
## py_decorator
BỌC(f, các decorator từ trên xuống)
    for mỗi decorator d, từ dưới lên
        f ← d(f)
    return f
GỌI-HÀM-BỌC(tên)
    if tên bị lớp này cấm: báo PermissionError
    return hàm bên trong(tên)
## py_generator
RÚT-NGẮN(các từ)
    độ dài ← độ dài từ đầu tiên
    for mỗi từ
        trả ra độ dài chữ cái đầu của từ, rồi dừng
        độ dài ← giá trị nhận từ send
    báo StopIteration
## py_ngoai_le
CHIA(a, b)
    try: kết quả ← số(a) / số(b)
    except ZeroDivisionError: kết quả ← None
    except ValueError: kết quả ← None
    else: chạy phần cần kết quả
    finally: dọn dẹp, luôn chạy
    return kết quả
## py_with
WITH(tài nguyên, thân)
    gọi tài nguyên.__enter__()
    chạy thân
    gọi tài nguyên.__exit__()         // chạy cả khi thân có lỗi
    if có lỗi và __exit__ không trả về True: ném lại lỗi
## py_json
MÃ-HOÁ(x)
    if x là None, True hoặc False: return null, true hoặc false
    if x là số: return chữ số của x
    if x là chuỗi: return x trong nháy kép, đã thoát ký tự
    if x là danh sách: return [ MÃ-HOÁ của từng phần tử ]
    if x là từ điển: return { khoá dạng chuỗi : MÃ-HOÁ(giá trị) }
    báo TypeError
## py_mui_gio
VỀ-UTC(ngày, giờ, phút, độ lệch)
    tổng ← ngày · 1440 + giờ · 60 + phút − độ lệch
    ngày ← tổng div 1440
    dư ← tổng mod 1440
    return ngày, dư div 60, dư mod 60
## py_mro
MRO(lớp)
    các dãy ← MRO của từng lớp cha, và danh sách lớp cha
    kq ← [lớp]
    while còn dãy khác rỗng
        chọn dãy đầu tiên có phần tử đầu c không nằm ở phần sau của dãy nào
        if không có c: báo TypeError
        thêm c vào cuối kq, xoá c khỏi mọi dãy
    return kq
## py_lru
GỌI-CÓ-NHỚ(f, x)
    if x có trong bộ nhớ: chuyển x xuống cuối, return bộ nhớ[x]
    if bộ nhớ có maxsize kết quả: bỏ kết quả đứng đầu
    bộ nhớ[x] ← f(x)
    return bộ nhớ[x]
## py_asyncio
VÒNG-LẶP-SỰ-KIỆN(các việc)
    hẹn mọi việc ở giây 0
    while còn việc trong hàng đợi
        giờ, việc ← việc có giờ hẹn sớm nhất
        chạy việc tới lần await kế tiếp
        if việc cần chờ s giây: hẹn lại việc ở giây giờ + s
    return giờ
## py_xuc_xac
ĐẾM-TỔNG(n)
    đếm[t] ← 0 với mọi tổng t
    for lần ← 1 to n
        tổng ← gieo viên 1 + gieo viên 2
        đếm[tổng] ← đếm[tổng] + 1
    return đếm
## c_printf
PRINTF(khuôn, đối số)
    k ← 1
    for mỗi ký tự ch của khuôn, từ trái sang phải
        if ch ≠ '%': in ch
        else if ký tự kế tiếp là '%': in '%'
        else
            in đối số thứ k theo kiểu ghi sau dấu %
            k ← k + 1
## c_kieu
CẤT-VÀO-KIỂU(x, n, có dấu)
    x ← x mod 2ⁿ                      // chỉ giữ n bit cuối
    if có dấu and x ≥ 2ⁿ⁻¹
        x ← x − 2ⁿ
    return x
## c_toan_tu
CHIA-NGUYÊN(a, b)
    if b = 0: báo lỗi
    q ← |a| div |b|
    if a và b trái dấu: q ← −q
    return (q, a − q · b)

AND-BIT(a, b)
    for mỗi vị trí bit i
        kết quả[i] ← 1 nếu a[i] = 1 and b[i] = 1, ngược lại 0
## c_if
XẾP-LOẠI(điểm)
    if điểm < 0 or điểm > 10: return "Điểm sai"
    else if điểm ≥ 8: return "Loại giỏi"
    else if điểm ≥ 6.5: return "Loại khá"
    else if điểm ≥ 5: return "Loại trung bình"
    else: return "Loại yếu"
## c_switch
SWITCH(giá trị)
    i ← case có nhãn bằng giá trị, hoặc default nếu không có
    while còn lệnh ở i
        chạy các lệnh của case i
        if case i có break: dừng
        i ← i + 1                     // rơi xuống case sau
## c_while
TÁCH-CHỮ-SỐ(n)
    tổng ← 0;  ngược ← 0
    while n > 0
        c ← n mod 10
        tổng ← tổng + c
        ngược ← ngược · 10 + c
        n ← n div 10
    return (tổng, ngược)
## c_for
BẢNG-NHÂN(h, c)
    for i ← 1 to h
        for j ← 1 to c
            in i · j
        xuống dòng

TAM-GIÁC(n)
    for i ← 1 to n
        for j ← 1 to i: in '*'
        xuống dòng
## c_mang
CHÈN(a, n, vị trí, x)
    if mảng đã đầy or vị trí > n: báo lỗi
    i ← n
    while i > vị trí
        a[i] ← a[i − 1]
        i ← i − 1
    a[vị trí] ← x
    return n + 1
## c_chuoi
ĐỘ-DÀI(s)
    i ← 0
    while s[i] ≠ '\\0'
        i ← i + 1
    return i

CHÉP(đích, m, nguồn)
    i ← 0
    while i < m − 1 and nguồn[i] ≠ '\\0'
        đích[i] ← nguồn[i]
        i ← i + 1
    đích[i] ← '\\0'
## c_doi_so
TÁCH-ĐỐI-SỐ(dòng)
    từ ← rỗng
    for mỗi ký tự ch của dòng
        if ch = '"': đổi trạng thái trong ngoặc / ngoài ngoặc
        else if ch là dấu cách and đang ngoài ngoặc
            thêm từ vào argv nếu khác rỗng
            từ ← rỗng
        else: nối ch vào từ
    thêm từ cuối cùng vào argv
## c_ham
ĐỔI-CHỖ-SAI(x, y)                     // x, y là bản sao
    tạm ← x;  x ← y;  y ← tạm

ĐỔI-CHỖ(p, q)                         // p, q là địa chỉ
    tạm ← *p
    *p ← *q
    *q ← tạm
## c_pham_vi
GIAI-THỪA(n)
    static số_lần_gọi ← 0             // chỉ khởi tạo một lần
    số_lần_gọi ← số_lần_gọi + 1
    if n ≤ 1: return 1
    return n · GIAI-THỪA(n − 1)
## c_con_tro
TỔNG(a, n)
    p ← a;  cuối ← a + n
    tổng ← 0
    while p ≠ cuối
        tổng ← tổng + *p
        p ← p + 1
    return tổng
## c_con_tro_ham
SẮP-XẾP(a, n, SO-SÁNH)
    for i ← n − 1 downto 1
        for j ← 0 to i − 1
            if SO-SÁNH(a[j], a[j + 1]) > 0
                đổi chỗ a[j] và a[j + 1]
## c_struct
BỐ-CỤC(các trường)
    vị trí ← 0
    for mỗi trường f
        while vị trí mod cỡ(f) ≠ 0: vị trí ← vị trí + 1
        đặt f tại vị trí
        vị trí ← vị trí + cỡ(f)
    làm tròn vị trí lên bội của trường lớn nhất
    return vị trí                     // sizeof(struct)
## c_heap
MALLOC(k)
    trống ← 0
    for mỗi ô i của heap
        if ô i trống: trống ← trống + 1
        else: trống ← 0
        if trống = k: đánh dấu k ô vừa đếm và return ô đầu của chúng
    return NULL

FREE(p): đánh dấu các ô của khối p là trống
## c_mang_dong
THÊM(d, x)
    if d.số = d.sức_chứa
        d.sức_chứa ← d.sức_chứa · 2
        chép các phần tử sang vùng nhớ mới rộng hơn
    d.ô[d.số] ← x
    d.số ← d.số + 1
## c_nhap
ĐỌC-SỐ(dòng)
    bỏ qua dấu cách;  đọc dấu + hoặc −
    số ← 0
    while ký tự c kế tiếp là chữ số
        số ← số · 10 + c
    if chưa đọc chữ số nào: return lỗi
    if còn ký tự chưa đọc: return lỗi
    if số không vừa kiểu int: return lỗi
    return số
## c_phong_thu
CỘNG-AN-TOÀN(a, b)
    if b > 0 and a > INT_MAX − b: return lỗi
    if b < 0 and a < INT_MIN − b: return lỗi
    return a + b
## cpp_khoi_tao
KHỞI-TẠO-VECTOR(ngoặc, đối số)
    if ngoặc là { }
        if có đối số bị mất dữ liệu khi đổi kiểu: báo lỗi biên dịch
        return vector gồm đúng các đối số
    if không có đối số: đây là khai báo hàm
    return vector có đối số 1 phần tử, mỗi phần tử bằng đối số 2 hoặc 0
## cpp_raii
CHẠY(chương trình)
    gặp {: mở phạm vi mới
    gặp khai báo: tạo đối tượng trong phạm vi trong cùng
    gặp }: huỷ các đối tượng của phạm vi, tạo sau huỷ trước
    gặp throw: đóng mọi phạm vi từ trong ra ngoài cho tới catch
## cpp_vtable
LẬP-VTABLE(Base, Derived)
    for mỗi hàm ảo f của Base: bảng[f] ← Base::f
    for mỗi hàm g của Derived
        if chữ ký của g có trong bảng: bảng[g] ← Derived::g
        else if g có override: báo lỗi biên dịch
    return bảng
## cpp_variadic
IN(đầu, phần còn lại...)
    if chưa có phiên bản cho bộ kiểu này: sinh phiên bản mới
    in đầu
    if phần còn lại khác rỗng: IN(phần còn lại...)
## cpp_suy_kieu
SUY-KIỂU(dạng tham số, đối số)
    K ← kiểu của đối số, bỏ dấu &
    if dạng là T: T ← K bỏ const
    if dạng là T&: T ← K
    if dạng là const T&: T ← K bỏ const
    if dạng là T&& và đối số là lvalue: T ← K&
    if dạng là T&& và đối số là rvalue: T ← K
    thay T vào dạng tham số, gộp tham chiếu
## cpp_forward
GỘP(a, b)
    if a = && và b = &&: return &&
    return &
FORWARD<T>(x)
    return x ép về kiểu GỘP(T, &&)    // T có &: lvalue, T không có &: rvalue
## cpp_move
PUSH-BACK(v, x)
    if số phần tử = sức chứa
        xin vùng mới, sức chứa gấp đôi
        if move của phần tử là noexcept: move các phần tử cũ sang
        else: copy các phần tử cũ sang
    chép x vào ô trống đầu tiên
    số phần tử ← số phần tử + 1
## cpp_unique
GÁN-MOVE(p, q)                        // p = std::move(q)
    if p đang giữ đối tượng: xoá đối tượng đó
    p ← đối tượng của q
    q ← null
HẾT-PHẠM-VI(p)
    if p ≠ null: xoá đối tượng của p
## cpp_shared
CHÉP(p, q)                            // p = q
    bộ đếm của q ← bộ đếm của q + 1
    BUÔNG(p)
    p ← q
BUÔNG(p)
    bộ đếm của p ← bộ đếm của p − 1
    if bộ đếm của p = 0: huỷ đối tượng
LOCK(w)
    if bộ đếm = 0: return null
    return shared_ptr mới tới đối tượng
## cpp_lambda
LỌC(a, uoc)
    if bắt theo giá trị: f giữ bản sao của uoc
    else: f giữ địa chỉ của uoc
    uoc ← giá trị mới
    return các x trong a mà f(x) đúng
## cpp_stl
UNIQUE-COPY(đầu, cuối, ra)
    for i ← đầu tới trước cuối
        if i = đầu hoặc *i ≠ phần tử ngay trước: ghi *i vào ra
    return ra
## cpp_luong
TĂNG(dem)                             // mỗi luồng chạy một lần
    r ← đọc dem
    r ← r + 1
    ghi r vào dem                     // luồng kia có thể đã ghi trước đó
TĂNG-ATOMIC(dem)
    đọc, cộng, ghi trong một bước không thể chen
## euclid
UCLN(a, b)
    while b ≠ 0
        r ← a mod b
        a ← b
        b ← r
    return a
## mang_co_ban
TÌM-MAX(a, n)
    max ← a[1]
    for i ← 2 to n
        if a[i] > max: max ← a[i]
    return max

ĐẢO-NGƯỢC(a, n)
    i ← 1;  j ← n
    while i < j
        đổi chỗ a[i] và a[j]
        i ← i + 1;  j ← j − 1
## fizzbuzz
FIZZBUZZ(n)
    for i ← 1 to n
        if i chia hết cho 15: in "FizzBuzz"
        else if i chia hết cho 3: in "Fizz"
        else if i chia hết cho 5: in "Buzz"
        else: in i
## nguyen_to
LÀ-NGUYÊN-TỐ(n)
    if n < 2: return SAI
    if n chẵn: return (n = 2)
    d ← 3
    while d · d ≤ n
        if n mod d = 0: return SAI
        d ← d + 2
    return ĐÚNG
## doan_con
KADANE(a, n)
    cur ← a[1];  best ← a[1]
    for i ← 2 to n
        cur ← max(a[i], cur + a[i])     // bắt đầu lại hay nối tiếp?
        best ← max(best, cur)
    return best
## fibonacci
FIB-GHI-NHỚ(n)
    if n ≤ 2: return 1
    if nhớ[n] đã có: return nhớ[n]
    nhớ[n] ← FIB-GHI-NHỚ(n − 1) + FIB-GHI-NHỚ(n − 2)
    return nhớ[n]

FIB-LẶP(n)
    a ← 1;  b ← 1
    lặp n − 2 lần: (a, b) ← (b, a + b)
    return b
## tuan_tu_tb
TÌM-TUẦN-TỰ(a, n, x)
    for i ← 1 to n
        đếm ← đếm + 1
        if a[i] = x: return i
    return KHÔNG-THẤY

THỰC-NGHIỆM(n, số_lần)
    lặp số_lần lần: chọn ngẫu nhiên x trong a, gọi TÌM-TUẦN-TỰ
    return đếm / số_lần                 // lý thuyết: (n + 1) / 2
## dem_cap
ĐẾM-CẶP(a, n, X)
    gặp ← bảng băm rỗng;  dem ← 0
    for i ← 1 to n
        dem ← dem + gặp[X − a[i]]       // 0 nếu chưa có
        gặp[a[i]] ← gặp[a[i]] + 1
    return dem
## lang_gieng
LÁNG-GIỀNG-GẦN-NHẤT(mẫu_mới, D)
    kc_nhỏ ← +∞
    for mỗi mẫu (x, nhãn) trong D
        d ← khoảng cách từ mẫu_mới tới x
        if d < kc_nhỏ
            kc_nhỏ ← d;  kết_quả ← nhãn
    return kết_quả
## bon_sap_xep
for mỗi thuật toán trong {đổi chỗ, lựa chọn, chèn, nổi bọt}
    b ← bản sao của a
    chạy thuật toán trên b, đếm số phép so sánh và đổi chỗ
    ghi một hàng vào bảng
## doi_cho
SẮP-XẾP-ĐỔI-CHỖ(a, n)
    for i ← 1 to n − 1
        for j ← i + 1 to n
            if a[j] < a[i]: đổi chỗ a[i] và a[j]
## lua_chon
SẮP-XẾP-LỰA-CHỌN(a, n)
    for i ← 1 to n − 1
        m ← i
        for j ← i + 1 to n
            if a[j] < a[m]: m ← j
        if m ≠ i: đổi chỗ a[i] và a[m]
## chen
SẮP-XẾP-CHÈN(a, n)
    for i ← 2 to n
        x ← a[i];  j ← i − 1
        while j ≥ 1 and a[j] > x
            a[j + 1] ← a[j]             // đẩy lùi một ô
            j ← j − 1
        a[j + 1] ← x
## noi_bot
SẮP-XẾP-NỔI-BỌT(a, n)
    for i ← 1 to n − 1
        đổi ← SAI
        for j ← n downto i + 1
            if a[j] < a[j − 1]
                đổi chỗ a[j] và a[j − 1];  đổi ← ĐÚNG
        if đổi = SAI: dừng              // dãy đã có thứ tự
## nhanh
SẮP-XẾP-NHANH(a, l, r)
    if l ≥ r: return
    chốt ← a[(l + r) div 2];  i ← l;  j ← r
    while i ≤ j
        while a[i] < chốt: i ← i + 1
        while a[j] > chốt: j ← j − 1
        if i ≤ j
            đổi chỗ a[i] và a[j]
            i ← i + 1;  j ← j − 1
    SẮP-XẾP-NHANH(a, l, j)
    SẮP-XẾP-NHANH(a, i, r)
## co_so
SẮP-XẾP-CƠ-SỐ(a, n)
    exp ← 1
    while max(a) div exp > 0
        chuẩn bị 10 thùng rỗng
        for mỗi x trong a (theo thứ tự hiện tại)
            bỏ x vào thùng (x div exp) mod 10
        a ← nối các thùng 0, 1, …, 9
        exp ← exp · 10

Số âm: tách riêng, sắp theo trị tuyệt đối, đảo ngược rồi ghép vào trước.
## tim_kiem
TÌM-NHỊ-PHÂN(a, n, x)
    l ← 1;  r ← n
    while l ≤ r
        giữa ← l + (r − l) div 2
        if a[giữa] = x: return giữa
        if a[giữa] < x: l ← giữa + 1
        else: r ← giữa − 1
    return KHÔNG-THẤY

TÌM-NỘI-SUY: giống trên, thêm điều kiện a[l] ≤ x ≤ a[r] và lấy
    giữa ← l + (x − a[l]) · (r − l) div (a[r] − a[l])
## bai_tap_ch2
VỊ-TRÍ-ĐẦU(a, n, x)                     // phần tử đầu tiên ≥ x
    l ← 1;  r ← n + 1
    while l < r
        giữa ← (l + r) div 2
        if a[giữa] < x: l ← giữa + 1
        else: r ← giữa
    return l

QUICKSELECT(a, l, r, k)
    phân hoạch a[l..r] như sắp xếp nhanh, được i và j
    if k ≤ j: return QUICKSELECT(a, l, j, k)
    if k ≥ i: return QUICKSELECT(a, i, r, k)
    return a[k]                         // nhỏ thứ k; lớn thứ K thì lấy k = n − K + 1
## tron_day
TRỘN(a, n, b, m)
    i ← 1;  j ← 1;  kq ← rỗng
    while i ≤ n and j ≤ m
        if a[i] ≤ b[j]: thêm a[i] vào kq;  i ← i + 1
        else: thêm b[j] vào kq;  j ← j + 1
    thêm phần còn lại của a và b vào kq
    return kq
## sinh_vien
ĐỨNG-TRƯỚC(u, v)
    if u.điểm ≠ v.điểm: return u.điểm > v.điểm
    return u.tên < v.tên

SẮP-XẾP-SINH-VIÊN(ds)
    sắp xếp chèn ds, dùng ĐỨNG-TRƯỚC thay cho phép so sánh <
## knn
K-LÁNG-GIỀNG(D, x, k)
    chuẩn hoá mọi cột của D và x về [0, 1] theo min, max của D
    for mỗi mẫu i trong D
        d[i] ← khoảng cách từ x tới mẫu i
    sắp xếp các mẫu theo d tăng dần
    đếm phiếu nhãn của k mẫu đầu
    return nhãn nhiều phiếu nhất
## top_k
TOP-K(a, n, K)
    for i ← 1 to K
        m ← i
        for j ← i + 1 to n
            if a[j] > a[m]: m ← j
        đổi chỗ a[i] và a[m]
    return a[1..K]
## chinh_hop
THỬ(i)
    if i > k
        ghi nhận x[1..k];  return
    for j ← 1 to n
        if dùng[j] = SAI
            x[i] ← j;  dùng[j] ← ĐÚNG
            THỬ(i + 1)
            dùng[j] ← SAI               // quay lui

Gọi THỬ(1)
## nhi_phan
XÂU-KẾ-TIẾP(x, n)
    i ← n
    while i ≥ 1 and x[i] = 1
        x[i] ← 0;  i ← i − 1
    if i < 1: return HẾT
    x[i] ← 1
## to_hop
TỔ-HỢP-KẾ-TIẾP(x, n, k)
    i ← k
    while i ≥ 1 and x[i] = n − k + i: i ← i − 1
    if i < 1: return HẾT
    x[i] ← x[i] + 1
    for j ← i + 1 to k: x[j] ← x[j − 1] + 1
## hoan_vi
HOÁN-VỊ-KẾ-TIẾP(x, n)
    i ← n − 1
    while i ≥ 1 and x[i] > x[i + 1]: i ← i − 1
    if i < 1: return HẾT
    j ← n
    while x[j] < x[i]: j ← j − 1
    đổi chỗ x[i] và x[j]
    đảo ngược x[i + 1..n]
## chinh_hop_lap
CHỈNH-HỢP-LẶP-KẾ-TIẾP(x, n, k)
    i ← k
    while i ≥ 1 and x[i] = n
        x[i] ← 1;  i ← i − 1
    if i < 1: return HẾT
    x[i] ← x[i] + 1
## ha_noi
HÀ-NỘI(n, nguồn, trung_gian, đích)
    if n = 0: return
    HÀ-NỘI(n − 1, nguồn, đích, trung_gian)
    chuyển đĩa n từ nguồn sang đích
    HÀ-NỘI(n − 1, trung_gian, nguồn, đích)
## luy_thua
LUỸ-THỪA(a, n)
    if n = 0: return 1
    nửa ← LUỸ-THỪA(a, n div 2)
    if n chẵn: return nửa · nửa
    return nửa · nửa · a
## hau
ĐẶT-HẬU(i)
    if i > n: ghi nhận x;  return
    for j ← 1 to n
        if cột[j], chéo1[i + j], chéo2[i − j + n] đều chưa dùng
            x[i] ← j;  đánh dấu cả ba
            ĐẶT-HẬU(i + 1)
            bỏ đánh dấu cả ba
## ma_di_tuan
ĐI(ô, bước)
    bàn[ô] ← bước
    if bước = n · n: return ĐÚNG
    ds ← các ô chưa đi mà quân mã tới được từ ô
    sắp ds theo số nước đi tiếp tăng dần    // Warnsdorff
    for mỗi v trong ds
        if ĐI(v, bước + 1): return ĐÚNG
    bàn[ô] ← 0
    return SAI
## tap_con
THỬ(i, tổng)
    if tổng = S: ghi nhận tập đang chọn;  return
    for v ← i to n
        if tổng + v > S: dừng vòng lặp      // các số sau còn lớn hơn
        thêm v vào tập
        THỬ(v + 1, tổng + v)
        bỏ v khỏi tập
## phan_tich
THỬ(còn, lớn_nhất)
    if còn = 0: ghi nhận cách phân tích;  return
    for v ← min(còn, lớn_nhất) downto 1
        thêm v
        THỬ(còn − v, v)
        bỏ v

Gọi THỬ(n, n)
## ngoac
THỬ(s, mở, đóng)
    if mở = m and đóng = m: ghi nhận s;  return
    if mở < m: THỬ(s + "(", mở + 1, đóng)
    if đóng < mở: THỬ(s + ")", mở, đóng + 1)
## tsp
NGƯỜI-DU-LỊCH(k, f)                     // đã đi k thành phố, chi phí f
    if k = n
        kỷ_lục ← min(kỷ_lục, f + C[x[n]][x[1]]);  return
    for mỗi thành phố j chưa thăm
        g ← f + C[x[k]][j]
        if g + (n − k) · c_min < kỷ_lục     // cận dưới
            thăm j;  x[k + 1] ← j
            NGƯỜI-DU-LỊCH(k + 1, g)
            bỏ thăm j
## cai_tui
sắp đồ vật theo giá_trị / trọng_lượng giảm dần

THỬ(i, còn, giá_trị)
    kỷ_lục ← max(kỷ_lục, giá_trị)
    if i > n or CẬN(i, còn, giá_trị) ≤ kỷ_lục: return
    if w[i] ≤ còn: THỬ(i + 1, còn − w[i], giá_trị + v[i])
    THỬ(i + 1, còn, giá_trị)

CẬN: lấy tham lam từ đồ vật i, đồ vật cuối được lấy một phần
## sudoku
GIẢI()
    ô ← ô trống có ít ứng viên nhất         // MRV
    if không còn ô trống: return ĐÚNG
    for mỗi v trong ứng viên của ô
        điền v vào ô
        if GIẢI(): return ĐÚNG
        xoá ô
    return SAI
## sudoku_csp
GIẢI()
    ô ← ô trống có miền nhỏ nhất            // MRV
    if không còn ô trống: return ĐÚNG
    sắp miền[ô] theo số ứng viên bị loại ở các ô liên quan   // LCV
    for mỗi v trong miền[ô]
        điền v;  loại v khỏi miền các ô cùng hàng, cột, khối
        if không miền nào rỗng and GIẢI(): return ĐÚNG
        xoá ô;  khôi phục các miền
    return SAI
## tao_sudoku
TẠO-ĐỀ(số_ô_trống)
    lưới ← một lời giải đầy đủ ngẫu nhiên
    for mỗi ô theo thứ tự ngẫu nhiên
        nhớ giá trị rồi xoá ô
        if số lời giải (đếm tới 2) ≠ 1: trả giá trị lại ô
        if đã đủ số_ô_trống: dừng
    return lưới
## hau_csp
biến X[1..n], miền {1..n}               // X[i] là cột của quân hậu hàng i
ràng buộc với mọi i < j: X[i] ≠ X[j] and |X[i] − X[j]| ≠ j − i

GIẢI-CSP(phép_gán)
    if mọi biến đã gán: ghi nhận;  return
    chọn biến X chưa gán
    for mỗi v trong miền của X
        if v không vi phạm ràng buộc với các biến đã gán
            GIẢI-CSP(phép_gán + {X = v})
## to_mau
TÔ()
    u ← đỉnh chưa tô còn ít màu khả dụng nhất
    if không còn đỉnh: return ĐÚNG
    for màu c ← 1 to k
        if không đỉnh kề nào của u có màu c
            màu[u] ← c
            if TÔ(): return ĐÚNG
            màu[u] ← 0
    return SAI
## lich_thi
XẾP-LỊCH(đăng_ký)
    mỗi môn là một đỉnh
    nối hai môn nếu có sinh viên học cả hai
    k ← 1
    while không tô được đồ thị bằng k màu: k ← k + 1
    return k và màu của từng môn            // màu = ca thi
## pascal
PASCAL(n)
    for i ← 0 to n − 1
        C[i][0] ← 1;  C[i][i] ← 1
        for j ← 1 to i − 1
            C[i][j] ← C[i − 1][j − 1] + C[i − 1][j]
## catalan
CATALAN(n)
    C[0] ← 1
    for m ← 1 to n
        C[m] ← 0
        for i ← 0 to m − 1
            C[m] ← C[m] + C[i] · C[m − 1 − i]
    return C[n]
## sap_xep_tron
SẮP-XẾP-TRỘN(a, l, r)                   // trả về số nghịch thế
    if l ≥ r: return 0
    m ← (l + r) div 2
    d ← SẮP-XẾP-TRỘN(a, l, m) + SẮP-XẾP-TRỘN(a, m + 1, r)
    trộn hai nửa; mỗi khi lấy a[j] của nửa phải trước
        d ← d + số phần tử còn lại của nửa trái
    return d
## min_max
MIN-MAX(a, l, r)
    if l = r: return (a[l], a[l])
    if r = l + 1: return cặp (nhỏ, lớn) của a[l], a[r]
    m ← (l + r) div 2
    (n1, x1) ← MIN-MAX(a, l, m)
    (n2, x2) ← MIN-MAX(a, m + 1, r)
    return (min(n1, n2), max(x1, x2))
## luy_thua_mod
LUỸ-THỪA-MOD(a, n, M)
    if n = 0: return 1 mod M
    nửa ← LUỸ-THỪA-MOD(a, n div 2, M)
    kq ← nửa · nửa mod M
    if n lẻ: kq ← kq · a mod M
    return kq
## fib_ma_tran
FIB(n)
    A ← [[1, 1], [1, 0]];  K ← ma trận đơn vị
    while n > 0
        if n lẻ: K ← K × A
        A ← A × A;  n ← n div 2
    return K[1][2]
## doi_tien
THAM-LAM(mệnh_giá, S)
    for mỗi m theo thứ tự giảm dần
        lấy S div m tờ m;  S ← S mod m

QUY-HOẠCH-ĐỘNG(mệnh_giá, S)
    f[0] ← 0
    for s ← 1 to S
        f[s] ← 1 + min{ f[s − m] : m ≤ s }
    return f[S]
## hoat_dong
CHỌN-HOẠT-ĐỘNG(hd)
    sắp hd theo thời điểm kết thúc tăng dần
    hết ← −∞;  chọn ← rỗng
    for mỗi (s, f) trong hd
        if s ≥ hết: thêm (s, f) vào chọn;  hết ← f
    return chọn
## huffman
HUFFMAN(văn_bản)
    Q ← hàng đợi ưu tiên các ký tự theo tần suất
    while Q có hơn một phần tử
        x ← lấy nhỏ nhất của Q;  y ← lấy nhỏ nhất của Q
        thêm vào Q nút mới có con x, y và tần suất x + y
    gán 0 cho nhánh trái, 1 cho nhánh phải
    mã của ký tự ← dãy bit từ gốc tới lá
## lis
LIS(a, n)
    for i ← 1 to n
        f[i] ← 1;  trước[i] ← 0
        for j ← 1 to i − 1
            if a[j] < a[i] and f[j] + 1 > f[i]
                f[i] ← f[j] + 1;  trước[i] ← j
    k ← vị trí f lớn nhất
    truy vết từ k theo mảng trước
## cai_tui_qhd
CÁI-TÚI(w, v, n, W)
    f[0][j] ← 0 với mọi j
    for i ← 1 to n
        for j ← 0 to W
            f[i][j] ← f[i − 1][j]
            if w[i] ≤ j
                f[i][j] ← max(f[i][j], f[i − 1][j − w[i]] + v[i])
    return f[n][W]
## chia_hai
CHIA-HAI(a, n)
    S ← tổng của a
    được[0] ← ĐÚNG
    for mỗi x trong a
        for j ← S div 2 downto x
            được[j] ← được[j] or được[j − x]
    t ← j lớn nhất có được[j] = ĐÚNG
    return S − 2 · t
## lcs
LCS(X, m, Y, n)
    f[0][j] ← 0;  f[i][0] ← 0
    for i ← 1 to m
        for j ← 1 to n
            if X[i] = Y[j]: f[i][j] ← f[i − 1][j − 1] + 1
            else: f[i][j] ← max(f[i − 1][j], f[i][j − 1])
    return f[m][n]
## luoi
ĐƯỜNG-ĐI-LƯỚI(C, m, n)
    f[1][1] ← C[1][1]
    hàng đầu và cột đầu: cộng dồn
    for i ← 2 to m
        for j ← 2 to n
            f[i][j] ← min(f[i − 1][j], f[i][j − 1]) + C[i][j]
    return f[m][n]
## nhan_ma_tran
NHÂN-DÃY-MA-TRẬN(p, n)                  // ma trận i có cỡ p[i−1] × p[i]
    f[i][i] ← 0
    for dài ← 2 to n
        for i ← 1 to n − dài + 1
            j ← i + dài − 1
            f[i][j] ← min với k = i..j − 1 của
                f[i][k] + f[k + 1][j] + p[i − 1] · p[k] · p[j]
    return f[1][n]
## edit
KHOẢNG-CÁCH(X, m, Y, n)
    f[i][0] ← i;  f[0][j] ← j
    for i ← 1 to m
        for j ← 1 to n
            if X[i] = Y[j]: f[i][j] ← f[i − 1][j − 1]
            else: f[i][j] ← 1 + min(f[i − 1][j],        // xoá
                                    f[i][j − 1],        // chèn
                                    f[i − 1][j − 1])    // thay
    return f[m][n]
## giai_ma
GIẢI-MÃ-CHÙM(từ_đầu, L, k)
    chùm ← { (từ_đầu, điểm 1) }
    lặp L lần
        mở_rộng ← rỗng
        for mỗi (câu, đ) trong chùm
            for mỗi từ w nối tiếp được
                thêm (câu + w, đ · P(w | từ cuối)) vào mở_rộng
        chùm ← k câu điểm cao nhất của mở_rộng
    return câu tốt nhất trong chùm          // k = 1 là tham lam
## viterbi
VITERBI(w, L)
    f[1][t] ← π[t] · B[t][w[1]] với mọi nhãn t
    for i ← 2 to L
        for mỗi nhãn t
            s* ← nhãn s làm f[i − 1][s] · A[s][t] lớn nhất
            f[i][t] ← f[i − 1][s*] · A[s*][t] · B[t][w[i]]
            từ[i][t] ← s*
    truy vết từ nhãn t có f[L][t] lớn nhất
## hmm
HUẤN-LUYỆN(kho)
    for mỗi câu trong kho
        đếm nhãn đầu câu, cặp nhãn liên tiếp, cặp (nhãn, từ)
    cộng thêm một lượng nhỏ vào mỗi ô đếm   // làm trơn
    chia mỗi hàng cho tổng của nó
    return π, A, B

gán nhãn câu mới ← VITERBI(câu) với π, A, B
## dslk
CHÈN-SAU(p, x)
    m ← nút mới chứa x
    m.kế ← p.kế                         // phải làm trước
    p.kế ← m

ĐẢO(L)
    trước ← null;  p ← L.đầu
    while p ≠ null
        sau ← p.kế
        p.kế ← trước
        trước ← p;  p ← sau
    L.đầu ← trước
## josephus
JOSEPHUS(n, k)
    tạo vòng 1 → 2 → … → n → 1
    p ← nút n
    while p.kế ≠ p
        lặp k − 1 lần: p ← p.kế
        loại p.kế;  p.kế ← p.kế.kế
    return p
## ngoac_ngan_xep
KIỂM-TRA-NGOẶC(s)
    st ← ngăn xếp rỗng
    for mỗi ký tự c trong s
        if c là ngoặc mở: đẩy c vào st
        else if c là ngoặc đóng
            if st rỗng or đỉnh st không khớp c: return SAI
            lấy đỉnh st
    return st rỗng
## bieu_thuc
TRUNG-TỐ-SANG-HẬU-TỐ(bt)
    for mỗi ký hiệu c
        if c là số: đưa ra
        else if c = "(": đẩy vào st
        else if c = ")": lấy ra tới khi gặp "("
        else
            while đỉnh st ưu tiên hơn c (hoặc bằng, nếu c kết hợp trái)
                lấy đỉnh st đưa ra
            đẩy c vào st
    lấy hết st đưa ra

TÍNH-HẬU-TỐ: gặp số thì đẩy; gặp phép toán thì
    b ← lấy đỉnh;  a ← lấy đỉnh;  đẩy (a phép b)
## hoan_tac
SỬA(nội_dung_mới)
    đẩy văn_bản vào HOÀN-TÁC;  xoá hết LÀM-LẠI
    văn_bản ← nội_dung_mới

UNDO: đẩy văn_bản vào LÀM-LẠI;  văn_bản ← lấy đỉnh HOÀN-TÁC
REDO: đẩy văn_bản vào HOÀN-TÁC;  văn_bản ← lấy đỉnh LÀM-LẠI
## cau_truc_khac
MINSTACK-ĐẨY(x)
    đẩy x vào S
    đẩy min(x, đỉnh M) vào M            // M giữ giá trị nhỏ nhất; M rỗng thì đẩy x

HÀNG-ĐỢI-LẤY()
    if RA rỗng
        while VÀO khác rỗng: chuyển đỉnh VÀO sang RA
    return lấy đỉnh RA
## hang_doi_vong
THÊM(x)
    if số = n: return ĐẦY
    a[(đầu + số) mod n] ← x             // chỉ số từ 0
    số ← số + 1

LẤY()
    if số = 0: return RỖNG
    x ← a[đầu]
    đầu ← (đầu + 1) mod n;  số ← số − 1
    return x
## cua_so
MAX-CỬA-SỔ(a, n, k)
    Q ← hàng đợi hai đầu chứa chỉ số
    for i ← 1 to n
        if Q khác rỗng and đầu Q ≤ i − k: bỏ đầu Q      // ra khỏi cửa sổ
        while Q khác rỗng and a[cuối Q] ≤ a[i]: bỏ cuối Q
        thêm i vào cuối Q
        if i ≥ k: in a[đầu Q]
## mo_phong
MÔ-PHỎNG(m, số_yêu_cầu)
    rảnh ← đống gồm m số 0;  t ← 0;  chờ ← 0
    lặp số_yêu_cầu lần
        t ← t + khoảng cách đến ngẫu nhiên
        r ← lấy nhỏ nhất của rảnh
        bắt_đầu ← max(t, r)
        chờ ← chờ + bắt_đầu − t
        thêm bắt_đầu + thời gian xử lý ngẫu nhiên vào rảnh
    return chờ / số_yêu_cầu
## phat_lai
THÊM(x)
    a[vt] ← x                           // ghi đè cái cũ nhất khi đầy
    vt ← (vt + 1) mod n
    số ← min(số + 1, n)

LẤY-MẪU(k)
    return k phần tử ngẫu nhiên trong số phần tử hiện có
## bieu_dien
DANH-SÁCH-KỀ(n, cạnh)
    kề[u] ← rỗng với mọi u
    for mỗi (u, v) trong cạnh
        thêm v vào kề[u];  thêm u vào kề[v]

MA-TRẬN-KỀ(n, cạnh)
    A ← ma trận n × n toàn 0
    for mỗi (u, v) trong cạnh
        A[u][v] ← 1;  A[v][u] ← 1
## duyet
DFS(u)
    thăm[u] ← ĐÚNG;  xử lý u
    for mỗi v kề u
        if chưa thăm v: DFS(v)

BFS(s)
    thăm[s] ← ĐÚNG;  d[s] ← 0;  đưa s vào Q
    while Q khác rỗng
        u ← lấy đầu Q
        for mỗi v kề u chưa thăm
            thăm[v] ← ĐÚNG;  d[v] ← d[u] + 1;  đưa v vào Q
## tinh_chat
SỐ-THÀNH-PHẦN: với mỗi đỉnh chưa thăm, đếm thêm 1 rồi duyệt từ nó

CÓ-CHU-TRÌNH(cạnh)
    mỗi đỉnh là một tập riêng
    for mỗi (u, v)
        if TÌM(u) = TÌM(v): return ĐÚNG
        gộp hai tập
    return SAI

HAI-PHÍA: tô màu đỉnh đầu, BFS tô đỉnh kề màu ngược lại;
    gặp hai đỉnh kề cùng màu thì return SAI
## dijkstra
DIJKSTRA(s)
    d[v] ← ∞ với mọi v;  d[s] ← 0
    Q ← hàng đợi ưu tiên chứa (0, s)
    while Q khác rỗng
        (_, u) ← lấy nhỏ nhất của Q
        if u đã xong: bỏ qua
        đánh dấu u xong
        for mỗi (v, w) kề u
            if d[u] + w < d[v]
                d[v] ← d[u] + w;  cha[v] ← u
                đưa (d[v], v) vào Q
## bellman
BELLMAN-FORD(s)
    d[v] ← ∞ với mọi v;  d[s] ← 0
    lặp n − 1 lần
        for mỗi cung (u, v, w): d[v] ← min(d[v], d[u] + w)
    if còn cung nới lỏng được: báo CHU TRÌNH ÂM

FLOYD-WARSHALL
    for k, for i, for j
        D[i][j] ← min(D[i][j], D[i][k] + D[k][j])
## cay_khung
PRIM(s)
    Q ← các cạnh đi ra từ s
    while cây chưa đủ n đỉnh
        lấy cạnh nhẹ nhất (u, v) của Q
        if v chưa trong cây: thêm v, đưa các cạnh của v vào Q

KRUSKAL
    sắp cạnh theo trọng số tăng dần
    for mỗi (u, v, w)
        if TÌM(u) ≠ TÌM(v): nhận cạnh, gộp hai tập
## topo
KAHN(n, cung)
    Q ← các đỉnh có bậc vào 0
    while Q khác rỗng
        u ← lấy từ Q;  thêm u vào thứ tự
        for mỗi cung (u, v)
            bậc_vào[v] ← bậc_vào[v] − 1
            if bậc_vào[v] = 0: đưa v vào Q
    if thứ tự thiếu đỉnh: báo CÓ CHU TRÌNH

KOSARAJU: DFS ghi thứ tự kết thúc; rồi DFS trên đồ thị đảo cung
    theo thứ tự ngược lại, mỗi lần duyệt được một thành phần
## luong
LUỒNG-CỰC-ĐẠI(s, t)
    luồng ← 0
    while BFS tìm được đường s → t còn dư khả năng
        δ ← khả năng dư nhỏ nhất trên đường
        for mỗi cung (u, v) trên đường
            dư[u][v] ← dư[u][v] − δ
            dư[v][u] ← dư[v][u] + δ
        luồng ← luồng + δ
    return luồng
## euler
HIERHOLZER(s)
    kiểm tra liên thông và mọi bậc chẵn
    st ← [s];  chu_trình ← rỗng
    while st khác rỗng
        u ← đỉnh st
        if u còn cạnh chưa dùng (u, v)
            đánh dấu cạnh đã dùng;  đẩy v vào st
        else: lấy u khỏi st, thêm vào chu_trình
    return chu_trình
## a_sao
A-SAO(S, G)
    g[S] ← 0;  Q ← { (h(S), S) }
    while Q khác rỗng
        u ← lấy phần tử có f nhỏ nhất
        if u đã xét: bỏ qua
        if u = G: return g[G]
        for mỗi ô v kề u đi được
            if g[u] + chi_phí(v) < g[v]
                g[v] ← g[u] + chi_phí(v);  cha[v] ← u
                đưa (g[v] + h(v), v) vào Q
    return KHÔNG-CÓ-ĐƯỜNG
## a_sao_ngau_nhien
SO-SÁNH(cỡ, tỉ_lệ_tường)
    bản_đồ ← mỗi ô là tường với xác suất tỉ_lệ_tường
    for mỗi cách trong {h = 0 (Dijkstra), A sao, A sao có trọng số, …}
        chạy tìm đường, ghi độ dài và số ô đã xét
## bst
CHÈN(g, x)
    if g = null: return nút mới chứa x
    if x < g.gt: g.trái ← CHÈN(g.trái, x)
    else if x > g.gt: g.phải ← CHÈN(g.phải, x)
    return g

XOÁ(g, x)
    đi xuống như khi tìm; tại nút chứa x:
        if thiếu con trái: return g.phải
        if thiếu con phải: return g.trái
        kv ← nút nhỏ nhất của g.phải
        g.gt ← kv.gt;  g.phải ← XOÁ(g.phải, kv.gt)
    return g
## khoi_phuc_cay
KHÔI-PHỤC(trước, giữa)
    if trước rỗng: return null
    gốc ← trước[1]
    k ← vị trí của gốc trong giữa
    trái ← KHÔI-PHỤC(trước[2..k], giữa[1..k − 1])
    phải ← KHÔI-PHỤC(trước[k + 1..n], giữa[k + 1..n])
    return nút(gốc, trái, phải)

LÀ-BST(g, lo, hi)
    if g = null: return ĐÚNG
    return lo < g.gt < hi and LÀ-BST(g.trái, lo, g.gt)
                          and LÀ-BST(g.phải, g.gt, hi)
## avl
CHÈN-AVL(g, x)
    chèn x như cây tìm kiếm;  cập nhật chiều cao g
    c ← cao(g.trái) − cao(g.phải)
    if c > 1                            // lệch trái
        if con trái lệch phải: g.trái ← QUAY-TRÁI(g.trái)
        return QUAY-PHẢI(g)
    if c < −1                           // lệch phải
        if con phải lệch trái: g.phải ← QUAY-PHẢI(g.phải)
        return QUAY-TRÁI(g)
    return g

QUAY-PHẢI(y)
    x ← y.trái;  y.trái ← x.phải;  x.phải ← y
    cập nhật chiều cao y, rồi x;  return x
## chieu_cao
CHIỀU-CAO(g)
    if g = null: return 0
    return 1 + max(CHIỀU-CAO(g.trái), CHIỀU-CAO(g.phải))

chèn 1, 2, …, n vào cây thường và cây AVL rồi so sánh chiều cao
## dong
THÊM(x)
    đặt x vào cuối mảng, i ← vị trí đó
    while i > 1 and a[i div 2] < a[i]
        đổi chỗ a[i] với cha;  i ← i div 2

VUN-ĐỐNG(a, n)
    for i ← n div 2 downto 1: ĐẨY-XUỐNG(i, n)
    for m ← n downto 2
        đổi chỗ a[1] và a[m]
        ĐẨY-XUỐNG(1, m − 1)

ĐẨY-XUỐNG(i, n): khi còn nhỏ hơn con lớn hơn thì đổi chỗ với con đó
## fenwick
CỘNG(i, δ)
    while i ≤ n
        T[i] ← T[i] + δ
        i ← i + (i & −i)                // bit 1 thấp nhất

TỔNG(i)                                 // a[1] + … + a[i]
    s ← 0
    while i > 0
        s ← s + T[i];  i ← i − (i & −i)
    return s

TỔNG-ĐOẠN(l, r) = TỔNG(r) − TỔNG(l − 1)
## huffman_dong
HUFFMAN(văn_bản)
    Đ ← đống cực tiểu gồm (tần suất, ký tự)
    while Đ có hơn một phần tử
        x ← lấy gốc Đ;  y ← lấy gốc Đ
        thêm (x.tần_suất + y.tần_suất, nút (x, y)) vào Đ
    đi từ gốc cây: sang trái thêm 0, sang phải thêm 1
## cay_quyet_dinh
XÂY-CÂY(D, thuộc_tính)
    if D thuần nhất or hết thuộc_tính: return lá(nhãn đa số)
    t ← thuộc tính có độ hỗn tạp sau khi chia nhỏ nhất
    for mỗi giá trị v của t
        con[v] ← XÂY-CÂY(các mẫu có t = v, thuộc_tính − {t})
    return nút hỏi t với các nhánh con

GINI(D) = 1 − Σ pᵢ²
## qua_khop
RỪNG-NGẪU-NHIÊN(D, số_cây)
    lặp số_cây lần
        D' ← chọn ngẫu nhiên có hoàn lại |D| mẫu từ D
        xây cây trên D', mỗi nút chỉ xét vài thuộc tính ngẫu nhiên
            và chọn ngưỡng chia có Gini nhỏ nhất

DỰ-ĐOÁN(x): cho mọi cây bỏ phiếu, lấy nhãn nhiều phiếu nhất
## minimax_cay
ALPHA-BETA(nút, α, β, lượt_max)
    if nút là lá: return giá trị của lá
    tốt ← −∞ nếu lượt_max, ngược lại +∞
    for mỗi con c
        v ← ALPHA-BETA(c, α, β, not lượt_max)
        if lượt_max: tốt ← max(tốt, v);  α ← max(α, tốt)
        else: tốt ← min(tốt, v);  β ← min(β, tốt)
        if β ≤ α: dừng                  // cắt nhánh
    return tốt
## caro
MINIMAX(bàn, lượt_X)
    if X thắng: return 1
    if O thắng: return −1
    if bàn đầy: return 0
    for mỗi ô trống
        đi vào ô đó
        v ← MINIMAX(bàn, not lượt_X)
        rút nước đi lại
        giữ v lớn nhất nếu lượt_X, nhỏ nhất nếu lượt O
    return giá trị giữ được
## caro_4
TÌM(bàn, lượt_X, α, β, sâu)
    if ván kết thúc: return kết quả
    if sâu = 0: return LƯỢNG-GIÁ(bàn)
    làm như ALPHA-BETA, gọi đệ quy với sâu − 1

LƯỢNG-GIÁ(bàn)
    return (số hàng còn mở cho X − số hàng còn mở cho O) / (số hàng + 1)
## lap_lich_trong_so
LẬP-LỊCH(việc, n)
    sắp việc theo thời điểm kết thúc
    f[0] ← 0
    for i ← 1 to n
        p ← số việc kết thúc không muộn hơn lúc việc i bắt đầu  // nhị phân
        f[i] ← max(f[i − 1], lợi_nhuận[i] + f[p])
    return f[n]
## xau_con_chung
XÂU-CON-CHUNG(X, m, Y, n)
    dài ← 0
    for i ← 1 to m
        for j ← 1 to n
            if X[i] = Y[j]
                f[i][j] ← f[i − 1][j − 1] + 1
                if f[i][j] > dài: dài ← f[i][j];  cuối ← i
            else: f[i][j] ← 0
    return X[cuối − dài + 1..cuối]
## cache
BỘ-NHỚ-ĐỆM(yêu_cầu, k, chiến_lược)
    for mỗi trang x trong yêu_cầu
        if x có trong đệm: cập nhật thông tin sử dụng
        else
            trượt ← trượt + 1
            if đệm đầy: loại trang do chiến_lược chọn
                FIFO: vào sớm nhất      LRU: lâu chưa dùng nhất
                LFU: ít dùng nhất       LFD: lần dùng tới xa nhất
            đưa x vào đệm
## may_ban_ve
TIỀN-THỪA(giá, trả)
    D ← trả − giá
    for mỗi mệnh giá c giảm dần
        while D ≥ c: trả lại đồng c;  D ← D − c
## tre_han
GIẢM-TRỄ(việc)
    sắp việc theo hạn tăng dần
    t ← 0;  L ← 0
    for mỗi việc j
        t ← t + thời_gian[j]
        L ← max(L, t − hạn[j])
    return L
## tim_xau
BẢNG-TIỀN-TỐ(p, m)
    lps[1] ← 0;  k ← 0
    for i ← 2 to m
        while k > 0 and p[k + 1] ≠ p[i]: k ← lps[k]
        if p[k + 1] = p[i]: k ← k + 1
        lps[i] ← k

KMP(t, n, p, m)
    q ← 0
    for i ← 1 to n
        while q > 0 and p[q + 1] ≠ t[i]: q ← lps[q]
        if p[q + 1] = t[i]: q ← q + 1
        if q = m: báo khớp tại i − m + 1;  q ← lps[q]
## dao_chu
LÀ-ĐẢO-CHỮ(a, b)
    đưa về chữ thường, bỏ khoảng trắng
    for mỗi ký tự c trong a: đếm[c] ← đếm[c] + 1
    for mỗi ký tự c trong b: đếm[c] ← đếm[c] − 1
    return mọi đếm[c] = 0
## bam
THÊM(k)                                 // nối chuỗi
    i ← h(k)                            // ví dụ k mod m
    if ô[i] khác rỗng: va_chạm ← va_chạm + 1
    thêm k vào danh sách ô[i]

THÊM(k)                                 // dò tuyến tính
    i ← h(k)
    while ô[i] đã có khoá: i ← (i + 1) mod m     // bảng phải còn ô trống
    ô[i] ← k
## sap_xep_an
SẮP-XẾP-ĐẾM(a)
    for mỗi x: đếm[x] ← đếm[x] + 1
    cộng dồn mảng đếm
    for x theo thứ tự từ cuối về đầu
        kq[đếm[x]] ← x;  đếm[x] ← đếm[x] − 1

PHÂN-HOẠCH-LOMUTO(a, l, r)
    chốt ← a[r];  i ← l
    for j ← l to r − 1
        if a[j] < chốt: đổi chỗ a[i], a[j];  i ← i + 1
    đổi chỗ a[i] và a[r];  return i
## phuong_trinh
CHIA-ĐÔI(f, a, b)                       // f(a), f(b) trái dấu
    lặp
        c ← (a + b) / 2
        if |f(c)| < ε: return c
        if f(a) · f(c) < 0: b ← c
        else: a ← c

NEWTON(f, x)
    while |f(x)| ≥ ε: x ← x − f(x) / f'(x)
    return x
## he_tuyen_tinh
JACOBI(A, b)
    x ← 0
    lặp tới khi x thay đổi ít hơn ε
        for i ← 1 to n
            mới[i] ← (b[i] − Σ_{j ≠ i} A[i][j] · x[j]) / A[i][i]
        x ← mới

GAUSS-SEIDEL: ghi thẳng vào x[i] để dùng ngay ở các dòng sau
## truy_hoi
TRUY-HỒI(c, đầu, n)                     // f(n) = c₁f(n−1) + … + c_k f(n−k)
    if n < k: return đầu[n]
    T ← ma trận k × k: hàng đầu là c, đường chéo dưới là 1
    P ← T^(n − k + 1) bằng bình phương liên tiếp
    return hàng đầu của P × (f(k−1), …, f(0))
## fft
FFT(a, n)                               // n là luỹ thừa của 2
    if n = 1: return a
    C ← FFT(các phần tử chỉ số chẵn)
    L ← FFT(các phần tử chỉ số lẻ)
    for k ← 0 to n/2 − 1
        t ← e^(−2πik/n) · L[k]
        X[k] ← C[k] + t
        X[k + n/2] ← C[k] − t
    return X

nhân đa thức: FFT hai dãy, nhân từng điểm, biến đổi ngược
## dtw
DTW(a, m, b, n)
    T[0][0] ← 0;  phần biên còn lại ← ∞
    for i ← 1 to m
        for j ← 1 to n
            T[i][j] ← |a[i] − b[j]| + min(T[i − 1][j], T[i][j − 1], T[i − 1][j − 1])
    return T[m][n]
## bresenham
BRESENHAM(x0, y0, x1, y1)
    dx ← |x1 − x0|;  dy ← |y1 − y0|;  sai ← dx − dy
    lặp
        vẽ (x0, y0)
        if (x0, y0) = (x1, y1): dừng
        e ← 2 · sai
        if e > −dy: sai ← sai − dy;  x0 ← x0 + bước_x
        if e < dx: sai ← sai + dx;  y0 ← y0 + bước_y
## xoan_oc
XOẮN-ỐC(M, m, n)
    trên ← 1;  dưới ← m;  trái ← 1;  phải ← n
    while trên ≤ dưới and trái ≤ phải
        in hàng trên từ trái sang phải;  trên ← trên + 1
        in cột phải từ trên xuống;  phải ← phải − 1
        if trên ≤ dưới: in hàng dưới từ phải sang;  dưới ← dưới − 1
        if trái ≤ phải: in cột trái từ dưới lên;  trái ← trái + 1
## phu_dinh
XẤP-XỈ-2(cạnh)
    C ← rỗng
    for mỗi cạnh (u, v)
        if u ∉ C and v ∉ C: thêm cả u và v vào C
    return C

THAM-LAM: lặp lại chọn đỉnh phủ nhiều cạnh chưa phủ nhất
## da_luong
NHÂN-MA-TRẬN-SONG-SONG(A, B, p)
    chia các hàng của A thành p khối
    for mỗi khối, chạy trên một luồng riêng
        for mỗi hàng i trong khối, mỗi cột j
            C[i][j] ← Σ_k A[i][k] · B[k][j]
    chờ mọi luồng xong;  return C

SẮP-XẾP-TRỘN-SONG-SONG: hai nửa chạy trên hai luồng, chờ xong rồi trộn

## kt_bu_hai
CỘNG-BÙ-HAI(a, b, n)
    nhớ ← 0
    for i ← cột cuối về cột đầu
        s ← a[i] + b[i] + nhớ
        tổng[i] ← s mod 2
        nhớ ← s div 2
    tràn ← a, b cùng dấu mà tổng khác dấu
    return tổng, tràn
## kt_float
MÃ-FLOAT(x)
    dấu ← 1 nếu x < 0, ngược lại 0
    while |x| ≥ 2: x ← x / 2, mũ ← mũ + 1
    while |x| < 1: x ← 2 · x, mũ ← mũ − 1
    lẻ ← 23 bit sau dấu phẩy của |x|
    làm tròn tới số gần nhất
    return dấu, mũ + 127, lẻ
## kt_nhan
NHÂN(số bị nhân, số nhân, n)
    tích ← 0
    for lần ← 1 to n
        if bit cuối của số nhân = 1: tích ← tích + số bị nhân
        dịch số bị nhân sang trái 1 bit
        dịch số nhân sang phải 1 bit
    return tích
## kt_bo_cong
CỘNG-TRỪ(a, b, trừ)
    nhớ ← trừ
    for i ← cột cuối về cột đầu
        y ← b[i] xor trừ
        tổng[i] ← a[i] xor y xor nhớ
        nhớ ← ít nhất hai trong ba bit a[i], y, nhớ bằng 1
    return tổng, nhớ
## kt_den_bao
ĐÈN-BÁO(công tắc)
    q1, q0 ← 0, 0
    for mỗi nhịp đồng hồ
        đèn 1–2 ← bật and (q1 or q0)
        đèn 3–4 ← bật and q1
        đèn 5 ← bật and q1 and q0
        q1, q0 ← bật and (q1 xor q0), bật and not q0
## kt_lc3
CHẠY-LC3(bộ nhớ, PC)
    while chưa gặp HALT
        lệnh ← bộ nhớ[PC]
        PC ← PC + 1
        giải mã: 4 bit đầu là mã lệnh
        lấy toán hạng từ thanh ghi, hằng số hoặc bộ nhớ
        thực hiện, ghi kết quả và cập nhật n, z, p
        if lệnh là rẽ nhánh và điều kiện đúng: PC ← PC + khoảng cách
## kt_hop_ngu
HỢP-DỊCH(chương trình, gốc)
    địa chỉ ← gốc
    for mỗi dòng                        // lượt 1
        if dòng có nhãn: bảng[nhãn] ← địa chỉ
        địa chỉ ← địa chỉ + 1
    for mỗi dòng                        // lượt 2
        khoảng cách ← bảng[nhãn] − (địa chỉ của lệnh + 1)
        ghép mã lệnh, thanh ghi và khoảng cách thành 16 bit
## kt_mips
MÃ-HOÁ-MIPS(lệnh)
    if lệnh thuộc dạng R
        trường ← op 6, rs 5, rt 5, rd 5, shamt 5, funct 6 bit
    else
        trường ← op 6, rs 5, rt 5, hằng số 16 bit
    từ ← 0
    for mỗi trường: từ ← từ dịch trái theo độ rộng, rồi ghép giá trị
    return từ
## kt_hieu_nang
THỜI-GIAN-CPU(số lệnh, CPI, tần số)
    chu kỳ ← 0
    for mỗi loại lệnh i: chu kỳ ← chu kỳ + số lệnh[i] · CPI[i]
    CPI trung bình ← chu kỳ / tổng số lệnh
    return chu kỳ / tần số
## kt_amdahl
AMDAHL(tổng, phần, n)
    mới ← phần / n + (tổng − phần)
    return tổng / mới
## kt_duong_ong
XẾP-ĐƯỜNG-ỐNG(chương trình)
    for mỗi lệnh i theo thứ tự
        lúc ← EX của lệnh trước + 1
        for mỗi thanh ghi nguồn do lệnh j ghi
            chờ ← 3 nếu không chuyển tiếp, 2 nếu j là lw, còn lại 1
            lúc ← max(lúc, EX[j] + chờ)
        EX[i] ← lúc
    return EX của lệnh cuối + 2
## kt_du_doan
DỰ-ĐOÁN-RẼ(kết quả thật, số bit)
    đếm ← 0
    for mỗi lần rẽ nhánh
        đoán rẽ nếu đếm nằm ở nửa trên
        if đoán ≠ kết quả thật: sai ← sai + 1
        if thật sự rẽ: tăng đếm, tối đa 2^số bit − 1
        else: giảm đếm, tối thiểu 0
    return sai
## kt_cache
CACHE(địa chỉ khối, số tập, số đường)
    for mỗi khối x
        tập ← x mod số tập
        if x nằm trong tập: trúng, đánh dấu x vừa dùng
        else
            if tập đã đầy: bỏ khối lâu chưa dùng nhất
            nạp x vào tập
## kt_bo_nho_ao
DỊCH-ĐỊA-CHỈ(địa chỉ ảo)
    trang ← địa chỉ div cỡ trang
    độ lệch ← địa chỉ mod cỡ trang
    if trang có trong TLB: khung ← TLB[trang]
    else
        if trang chưa ở bộ nhớ: lỗi trang, nạp từ đĩa
        khung ← bảng trang[trang]
        ghi trang vào TLB
    return khung · cỡ trang + độ lệch
## kt_raid
GHI-RAID5(các khối, n đĩa)
    for mỗi hàng h gồm n − 1 khối
        P ← xor của mọi khối trong hàng
        đặt P ở đĩa n − (h mod n)
KHÔI-PHỤC(đĩa hỏng)
    for mỗi hàng: khối mất ← xor của n − 1 khối còn lại
## hk_ke_hoach
LẬP-KẾ-HOẠCH(hệ thống, phạm vi, giờ)
    bỏ các hệ thống không nằm trong phạm vi được phép
    xếp phần còn lại theo rủi ro = thiệt hại × khả năng, giảm dần
    for mỗi hệ thống theo thứ tự đó
        if số giờ cần ≤ giờ còn lại
            chọn nó;  giờ ← giờ − số giờ cần
    return các hệ thống đã chọn
## hk_lenh
CHẠY-ỐNG(dòng, dãy lệnh)
    for mỗi lệnh ngăn bởi dấu |
        dòng ← kết quả chạy lệnh trên dòng
    return dòng
## hk_duong_dan
CHUẨN-HOÁ(gốc, xin)
    if xin không bắt đầu bằng /: xin ← gốc + "/" + xin
    for mỗi phần của đường dẫn
        if phần = "..": bỏ phần cuối của ngăn xếp
        else if phần ∉ {"", "."}: thêm phần vào ngăn xếp
    thật ← ghép ngăn xếp lại
    return thật, thật nằm trong gốc
## hk_quyen
ĐƯỢC-PHÉP(quyền, chủ, nhóm, ai, cần)
    if ai = chủ: bit ← ba bit đầu
    else if nhóm của ai khớp: bit ← ba bit giữa
    else: bit ← ba bit cuối
    return (bit and cần) ≠ 0
## hk_tien_trinh
GỬI-TÍN-HIỆU(tiến trình, pid, tín hiệu)
    if tín hiệu = STOP: trạng thái ← dừng;  return
    if tín hiệu = TERM and tiến trình chặn: return bỏ qua
    xoá pid;  for mỗi con của pid: cha ← 1
    return kết thúc
## hk_bien_shell
MỞ-RỘNG(chữ, biến)
    for mỗi $X hoặc ${X…} trong chữ
        giá trị ← biến[X]
        if dạng :- và giá trị rỗng: giá trị ← mặc định
        if dạng # hoặc %: giá trị ← cắt bớt theo mẫu
    return chữ sau khi thay
## hk_tai_khoan
SOÁT-TÀI-KHOẢN(passwd, shadow, hôm nay)
    for mỗi dòng passwd
        if UID = 0 and tên ≠ root: báo có quyền root
        if không có dòng shadow: báo thiếu shadow
        if băm rỗng: báo không có mật khẩu
        if ngày đổi + hạn < hôm nay: báo mật khẩu quá hạn
    return các vấn đề
## hk_mang_con
MẠNG-CON(ip, k)
    phần máy ← 2^(32 − k) − 1
    mặt nạ ← toàn bộ 32 bit 1 trừ đi phần máy
    mạng ← ip and mặt nạ
    quảng bá ← mạng or phần máy
    return mặt nạ, mạng, quảng bá
## hk_tcp
PHIÊN-TCP(cổng nghe, cổng, dữ liệu)
    gửi SYN
    if cổng không nghe: nhận RST;  return
    nhận SYN+ACK;  gửi ACK
    for mỗi khúc dữ liệu: gửi PSH+ACK;  nhận ACK
    gửi FIN;  nhận FIN;  gửi ACK
    return các gói
## hk_goi_ip
GIẢI-MÃ-IP(gói)
    phiên bản ← nửa cao của byte đầu
    độ dài header ← nửa thấp của byte đầu × 4
    tổng độ dài ← ghép byte 2 và 3, byte lớn trước
    giao thức ← byte thứ 9
    nguồn, đích ← bốn byte mỗi bên
    return các trường
## hk_quet_cong
QUÉT-CỔNG(máy, các cổng)
    for mỗi cổng
        if trả lời SYN+ACK: trạng thái ← open
        else if trả lời RST hoặc ICMP: trạng thái ← closed
        else: trạng thái ← filtered
    return trạng thái từng cổng
## hk_arp
THEO-DÕI-ARP(bản tin, mục tĩnh)
    for mỗi bản tin "ip ở mac"
        if ip đã gắn mac khác: ghi nhận một lần đổi
        if ip không phải mục tĩnh: cập nhật bảng
    if một mac nhận nhiều ip: nghi giả mạo
    return bảng, các lần đổi
## hk_tuong_lua
LỌC-GÓI(luật, gói)
    for mỗi luật từ trên xuống
        if khớp giao thức, cổng and dải mạng: return quyết định của luật
    return từ chối
## hk_bam
SOÁT-MẬT-KHẨU(kho, từ điển)
    for mỗi từ trong từ điển and biến thể của nó
        bảng[băm(từ, muối)] ← từ
    for mỗi tài khoản
        if giá trị băm có trong bảng: báo mật khẩu yếu
    return các tài khoản yếu
## hk_do_manh
ĐỘ-MẠNH(mật khẩu, tốc độ)
    bảng chữ ← cộng cỡ mỗi loại ký tự có dùng (thường, hoa, số, dấu)
    số cách ← bảng chữ ^ độ dài
    giây ← số cách / (2 × tốc độ)
    if có trong từ điển: return yếu
    return số cách, giây
## hk_wep
DÙNG-LẠI-IV(gói, k, bản rõ của gói k)
    dòng khoá ← bản mã của gói k xor bản rõ của gói k
    for mỗi gói cùng IV với gói k
        bản rõ ← bản mã xor dòng khoá
    return các gói đọc được mà không cần khoá
## hk_rsa
TẠO-KHOÁ(p, q, e)
    n ← p × q
    φ ← (p − 1) × (q − 1)
    d ← nghịch đảo của e theo φ
    return khoá công khai (n, e), khoá riêng (n, d)
## hk_phien
NHẬN(bây giờ, nội dung, số, lúc gửi, chữ ký)
    if chữ ký không khớp: return sai chữ ký
    if bây giờ − lúc gửi > hạn: return hết hạn
    if số đã dùng rồi: return phát lại
    ghi nhận số;  return nhận
## hk_sql
LỌC(bảng, điều kiện)
    for mỗi phép "cột = giá trị" nối bởi AND hoặc OR
        AND: nhân dồn kết quả;  OR: cộng dồn kết quả
    return các dòng thoả điều kiện
AN-TOÀN: tách câu lệnh trước, rồi mới đặt dữ liệu vào chỗ dấu ?
## hk_lua_dao
SOÁT-URL(url, tên tin cậy)
    máy ← phần tên miền thật, sau dấu @ cuối và trước dấu : hoặc /
    if url không dùng https: báo
    if máy không thuộc tên tin cậy: báo tên miền lạ
    if có @ or là địa chỉ IP or gần giống tên tin cậy: báo thêm
    return các dấu hiệu
## hk_nhat_ky
SOI-ĐĂNG-NHẬP(sự kiện, ngưỡng, cửa sổ)
    for mỗi lần đăng nhập
        bỏ các lần sai quá cũ, ngoài cửa sổ thời gian
        if đăng nhập sai and số lần sai ≥ ngưỡng: báo dò mật khẩu
    return các cảnh báo
## hk_toan_ven
SO-BẢN-CHỤP(gốc, nay)
    for mỗi tệp trong gốc hoặc nay
        if mất hoặc mới: ghi nhận
        else: so kích thước, quyền and giá trị băm
    return các tệp khác với bản gốc
## hk_selinux
SELINUX(yêu cầu, luật, chế độ)
    if quyền tệp thường chặn: return không được
    if có luật cho phép: return được
    if chế độ permissive: return ghi nhật ký rồi cho qua
    return bị chặn
## hk_leo_thang
SOÁT-LEO-THANG(dịch vụ, quyền)
    for mỗi dịch vụ chạy bằng root
        if có đường dẫn mà ai cũng ghi được: báo
    for mỗi tệp SUID lạ: báo
    return các chỗ yếu
## hk_beacon
TÌM-LIÊN-LẠC-ĐỀU(kết nối, ngưỡng)
    for mỗi cặp máy và đích
        khoảng ← hiệu giữa các thời điểm liên tiếp
        if độ lệch của khoảng ≤ ngưỡng: nghi máy tự gọi về
    return các liên lạc đáng ngờ
## hk_phap_y
PHÁP-Y(danh sách, quét được, cha đúng)
    for mỗi pid quét được mà danh sách không có: báo bị giấu
    for mỗi tiến trình có cha sai: báo giả mạo
    return các dấu hiệu
## hk_deauth
SOÁT-DEAUTH(khung, ngưỡng, cửa sổ)
    for mỗi khung deauth theo thứ tự thời gian
        bỏ các khung quá cũ, ngoài cửa sổ của đích này
        thêm khung vào cửa sổ của đích
        if số khung của đích ≥ ngưỡng và chưa báo: báo đích bị dội
    return các đích bị dội
## hk_wps
DÒ-PIN-WPS(pin)
    for x từ 0000 tới 9999: thử nửa đầu, dừng khi khớp bốn số đầu
    for y từ 000 tới 999: thử nửa sau, dừng khi khớp ba số giữa
    số thứ tám là chữ số kiểm, suy ra được nên không phải dò
    return tổng số lần thử (tối đa 11000)
## hk_wpa
DÒ-WPA(bắt tay, từ điển)
    bắt tay = (ssid, anonce, snonce, mac ap, mac client, MIC bắt được)
    for mỗi mật khẩu trong từ điển
        PMK ← PBKDF2(mật khẩu, ssid)
        PTK ← HMAC(PMK, các nonce và mac)
        if HMAC(PTK, khung) = MIC bắt được: return mật khẩu
    return không tìm ra
## hk_dns
DUA-DNS(hỏi, giả mạo, thật)
    hợp lệ ← các câu khớp id, tên và cổng của câu hỏi
    if không có câu nào hợp lệ: return không nhận
    return ip của câu tới sớm nhất
## hk_xss
CÓ-XSS(nhập, lọc)
    giá trị ← thoát ký tự của nhập nếu lọc, ngược lại giữ nguyên
    html ← chèn giá trị vào trang
    chạy ← giá trị có thẻ script, hoặc thẻ chứa onXXX= hay javascript:
    return html, chạy
## hk_cmd
LỆNH-TIÊM(host)
    nếu ghép thẳng host vào lệnh shell
    cắt host theo các dấu ; | & $( ) và dấu huyền
    return các lệnh đứng sau dấu đầu tiên (lệnh bị tiêm thêm)
## ce_chuoi
CHUỖI-TẤN-CÔNG(sự kiện)
    sắp sự kiện theo thời gian
    for mỗi sự kiện (máy, giai đoạn g)
        dài[máy][g] ← max(dài[máy][g], 1 + max của dài[máy][1..g−1])
    return với mỗi máy: max của dài[máy]
## ce_thu
LẦN-VẾT(các dòng Received, mới nhất ở trên)
    tin ← 1
    while còn dòng thứ tin+1
        if máy ghi dòng đó khác máy gửi ở dòng trên: dừng
        if giờ của nó muộn hơn dòng trên: dừng
        tin ← tin + 1
    return tin, máy gửi ở dòng thứ tin
## ce_he
ĐOÁN-HỆ(ttl, cửa sổ)
    gốc ← số nhỏ nhất trong 64, 128, 255 mà ≥ ttl
    nhóm ← các hệ có TTL ban đầu bằng gốc
    khớp ← các hệ trong nhóm có đúng cỡ cửa sổ
    return khớp nếu không rỗng, ngược lại nhóm; số chặng = gốc − ttl
## ce_kieu_quet
SOÁT-QUÉT(gói, ngưỡng)
    for mỗi gói (nguồn, cổng, cờ)
        kiểu ← tra tổ hợp cờ: không cờ là NULL, FIN+PSH+URG là Xmas, …
        thêm cổng vào tập[nguồn, kiểu]
    return các (nguồn, kiểu) có tập đủ ngưỡng cổng khác nhau
## ce_vung
CHUYỂN-VÙNG(vùng, khách, cho phép)
    if danh sách cho phép không rỗng và khách không nằm trong đó
        return từ chối
    return toàn bộ bản ghi của vùng
## ce_cvss
CVSS(vectơ)
    iss ← 1 − (1 − bí mật)(1 − toàn vẹn)(1 − sẵn sàng)
    if hại lan sang thành phần khác
        tác động ← 7.52(iss − 0.029) − 3.25(iss − 0.02)^15
    else: tác động ← 6.42 · iss
    dễ đánh ← 8.22 · AV · AC · PR · UI
    if tác động ≤ 0: return 0
    return làm tròn lên của min(10, hệ số lan · (tác động + dễ đánh))
## ce_cau_vong
TRA-BẢNG(bảng, h, dài)
    for cột from dài − 1 downto 0
        x ← đi từ h ở cột này tới cuối chuỗi
        if x là đầu cuối đã lưu
            đi lại chuỗi đó từ đầu, gặp mật khẩu có băm bằng h thì return
    return không có trong bảng
## ce_tran
GỌI-HÀM(nhập, n)
    ngăn xếp ← bộ đệm n byte, canary, EBP cũ, địa chỉ trở về
    if có kiểm độ dài: cắt nhập còn n byte
    chép từng byte của nhập vào ngăn xếp, từ đầu bộ đệm
    if canary bị đổi: dừng chương trình
    nhảy tới địa chỉ trở về
## ce_giau
GIẤU-TIN(ảnh, tin)
    for mỗi bit của tin, bit cao trước
        bit thấp nhất của byte ảnh kế tiếp ← bit đó
    return ảnh
## ce_yara
QUÉT-YARA(tệp, các mẫu, cần)
    for mỗi mẫu
        for i ← 0 to độ dài tệp − độ dài mẫu
            if mọi byte của mẫu khớp tệp từ vị trí i, coi ?? là khớp: ghi nhận mẫu
    return số mẫu ghi nhận ≥ cần
## ce_mac
CHUYỂN-MẠCH(khung, sức chứa, tối đa)
    for mỗi khung (cổng, nguồn, đích)
        if cổng đã khoá, hoặc nguồn là MAC mới làm cổng vượt tối đa
            khoá cổng, bỏ khung
        else
            if bảng CAM còn chỗ: ghi nguồn ở cổng này
            if đích có trong CAM: gửi ra đúng cổng đó
            else: gửi ra mọi cổng
## ce_syn
HÀNG-CHỜ(gói, sức chứa, hạn)
    for mỗi gói theo thời gian
        bỏ các chỗ đã chờ quá hạn
        if gói là ACK của một chỗ đang chờ: lập kết nối, trả chỗ
        if gói là SYN và còn chỗ: giữ một chỗ
        if gói là SYN và hết chỗ: từ chối
## ce_manh
RÁP-MẢNH(mảnh, hạn)
    for mỗi mảnh (giây, vị trí, nội dung)
        if quá hạn kể từ mảnh đầu tiên: xoá hết, coi mảnh này là đầu tiên
        chép nội dung vào đúng vị trí
    return phần liền nhau từ vị trí 0
## ce_ma_phien
SOÁT-MÃ-PHIÊN(các mã)
    bỏ phần đầu giống nhau ở mọi mã
    đổi phần còn lại của từng mã thành số
    return khoảng cách giữa mỗi cặp mã liên tiếp
## ce_ssrf
XÉT-URL(url, cho phép, dns)
    tách giao thức và tên máy, bỏ phần trước dấu @
    if giao thức khác https: return từ chối
    if tên máy không có trong danh sách cho phép: return từ chối
    ip ← phân giải tên máy
    if ip thuộc mạng nội bộ: return từ chối
    return cho tải
## ce_sql_mu
DÒ-KÝ-TỰ(hỏi)
    lo ← 32, hi ← 126
    while lo < hi
        g ← ⌊(lo + hi) / 2⌋
        if hỏi "mã ký tự > g" được trả lời đúng: lo ← g + 1
        else: hi ← g
    return ký tự có mã lo
## ce_quyen_app
SOÁT-QUYỀN(loại, quyền)
    thừa ← quyền \ quyền hợp lý của loại
    for mỗi bộ quyền nguy hiểm
        if ứng dụng có đủ bộ và trong bộ có quyền thừa: báo bộ này
    return thừa, các bộ bị báo
## ce_modbus
SOÁT-MODBUS(gói, được ghi)
    for mỗi gói (ip, khung)
        if giao thức khác 0 hoặc độ dài sai: báo khung hỏng
        else if mã hàm không có trong bảng: báo mã hàm lạ
        else if mã hàm là lệnh ghi và ip không được ghi: báo ghi trái phép
## ce_iam
XÉT-QUYỀN(chính sách, hành động, tài nguyên)
    cho ← sai
    for mỗi câu có hành động và tài nguyên khớp yêu cầu
        if là câu Deny: return từ chối
        cho ← đúng
    return cho
## ce_ecb
MÃ-CBC(tin, khoá, IV)
    trước ← IV
    for mỗi khối rõ của tin đã đệm
        trước ← MÃ-KHỐI(khối rõ xor trước, khoá)
        ghi trước vào bản mã
    return bản mã
## ce_dh
TRAO-KHOÁ(p, g)
    An chọn a, gửi A ← g^a mod p
    Bình chọn b, gửi B ← g^b mod p
    An tính k ← B^a mod p
    Bình tính k ← A^b mod p
    return k
## hm_loi
CHUYỂN-TIỀN(số dư, các bước)
    trước ← bản sao của số dư
    for mỗi bước (tài khoản, số tiền)
        if gặp lỗi: return trước
        số dư[tài khoản] ← số dư[tài khoản] + số tiền
    return số dư
## hm_goi
SOÁT-GÓI(gói, đã duyệt)
    if tên không có trong danh sách đã duyệt
        if có tên đã duyệt cách đúng một lần sửa: báo tên nhái
        else: báo chưa duyệt
    else if phiên bản không phải một số cụ thể: báo chưa ghim
    else if phiên bản này chưa duyệt: báo chưa duyệt
    else if mã băm khác lúc duyệt: báo tệp bị đổi
## hm_tro_ly
TRỢ-LÝ(các việc, đã duyệt)
    nhiễm ← sai
    for mỗi việc theo thứ tự
        if là đọc nguồn không phải người dùng: nhiễm ← đúng
        else if nhiễm và công cụ làm thay đổi bên ngoài
            if (công cụ, đối số) chưa được duyệt: dừng chờ người duyệt
            else: chạy
        else: chạy
## hm_uy_quyen
QUYỀN-HIỆU-LỰC(các tầng)
    còn ← quyền của người dùng
    for mỗi tầng bên dưới
        ghi lại các quyền có trong còn mà tầng này không có
        còn ← còn ∩ quyền của tầng
    return còn
## hm_passkey
ĐĂNG-NHẬP-PASSKEY(trang đang mở, trang thật, thử thách)
    khoá ← khoá trong máy có tên miền khớp trang đang mở
    if không có khoá: return thất bại
    chữ ký ← KÝ(khoá, thử thách và trang đang mở)
    return chữ ký đúng với thử thách và trang thật
## hm_mat_khau
XÉT-MẬT-KHẨU(mật khẩu, danh sách cấm, một lớp)
    chuẩn hoá Unicode mật khẩu
    cần ← 15 nếu chỉ có một lớp, ngược lại 8
    if độ dài < cần: return quá ngắn
    if cả mật khẩu nằm trong danh sách cấm: return bị cấm
    return nhận
## hm_oauth
CẤP-MÃ(nơi nhận, nơi đã đăng ký, thách)
    if nơi nhận ≠ nơi đã đăng ký: return từ chối
    lưu thách cùng với mã, gửi mã tới nơi nhận

ĐỔI-MÃ(mã, bí mật)
    if BASE64URL(SHA-256(bí mật)) ≠ thách đã lưu cùng mã: return từ chối
    return token
## hm_luong_tu
XẾP-CHUYỂN-ĐỔI(các hệ thống, z)
    for mỗi hệ thống dùng thuật toán khoá công khai cũ
        if dùng để trao khoá: trễ ← x + y − z
        else: trễ ← y − z
    return các hệ thống xếp theo trễ giảm dần
"""

MA_GIA = {}
for _khoi in _VAN_BAN.split("\n## ")[1:]:
    _khoa, _, _than = _khoi.partition("\n")
    MA_GIA[_khoa.strip()] = _than.strip("\n")

from .noi_dung_it import MA_GIA_IT  # noqa: E402
MA_GIA |= MA_GIA_IT
