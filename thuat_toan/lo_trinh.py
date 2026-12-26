"""LỘ TRÌNH HỌC: các đường đi qua bài học, bài tập và CTF của từng môn (môn nào có lộ trình nào: mon.py); và những bài nên học trước mỗi bài."""

# mã -> (tên, dành cho ai, [(tên chặng, khoá các mục theo thứ tự học)])
LO_TRINH = {
    "nguoi-moi": ("Người mới", "Chưa từng lập trình. Đi từ dòng Python đầu tiên tới các thuật toán tìm kiếm và sắp xếp.", [
        ("Những dòng lệnh đầu tiên", "py_bieu_thuc py_bien py_chuoi py_khuon py_nhap bt1 bt18"),
        ("Rẽ nhánh và lặp", "py_logic py_if py_lap fizzbuzz bt6 bt4 bt22 bt24"),
        ("Hàm và dữ liệu", "py_ham py_danh_sach py_tu_dien mang_co_ban bt66 bt74 bt127"),
        ("Tệp, lỗi và kiểm thử", "py_tep py_ngoai_le py_kiem_thu py_lop"),
        ("Thuật toán đầu tiên", "euclid tt_cat_vuong nguyen_to tim_kiem tt_dem_x lua_chon chen noi_bot tt_so_lan_doi"),
    ]),
    "int1306": ("Thi cuối kỳ INT1306", "Đã biết lập trình và cần ôn đủ các chương của giáo trình trước kỳ thi.", [
        ("Độ phức tạp và thuật toán cơ bản", "euclid nguyen_to doan_con fibonacci dem_cap tt_doan_max tt_cap_tong"),
        ("Sắp xếp và tìm kiếm", "lua_chon chen noi_bot nhanh sap_xep_tron co_so tim_kiem tt_ba_phan tt_dem_x tt_nghich_the"),
        ("Liệt kê, quay lui, nhánh cận", "nhi_phan to_hop hoan_vi chinh_hop hau ma_di_tuan tsp cai_tui tt_chon_k tt_hoan_vi_sau tt_hau_cam"),
        ("Tham lam, chia để trị, quy hoạch động", "luy_thua_mod doi_tien hoat_dong lis cai_tui_qhd lcs nhan_ma_tran tt_nhieu_viec tt_ba_lo tt_chung_dai"),
        ("Danh sách, ngăn xếp, hàng đợi", "dslk ngoac_ngan_xep bieu_thuc hang_doi_vong tt_bo_ngoac tt_may_tinh"),
        ("Đồ thị", "bieu_dien duyet dong dijkstra bellman cay_khung topo tt_dem_dao tt_duong_re tt_keo_dien"),
        ("Cây", "bst khoi_phuc_cay chieu_cao avl tt_la_bst tt_duyet_sau"),
    ]),
    "phong-van": ("Phỏng vấn", "Nắm cơ bản và muốn luyện các dạng bài hay gặp khi phỏng vấn lập trình.", [
        ("Mảng và bảng băm", "dem_cap bam doan_con tt_cap_tong tt_bo_ba tt_doan_vong dao_chu tt_nhom_dao_chu"),
        ("Tìm kiếm nhị phân và sắp xếp", "tim_kiem nhanh dong top_k tt_hay_gap tt_xoay tt_cho_hang tt_gop_doan tt_thu_k"),
        ("Ngăn xếp, danh sách, cửa sổ trượt", "ngoac_ngan_xep dslk cua_so tt_ngoac_dai tt_ngay_am_hon tt_max_cua_so tt_bang_quang_cao tt_dao_nhom"),
        ("Cây và đồ thị", "bst duyet topo dijkstra tt_dem_dao tt_me_cung tt_mon_truoc tt_hai_doi bt227 tt_trung_vi"),
        ("Quay lui", "tap_con ngoac tt_sinh_ngoac tt_hoan_vi_k tt_dem_tap_con"),
        ("Quy hoạch động", "fibonacci doi_tien lis edit tt_bac_hong tt_it_xu tt_dem_cach_doi tt_tang_dai tt_sua_chinh_ta tt_chia_deu"),
        ("Thiết kế và độ phức tạp thực tế", "cache da_luong kt_cache tt_ngan_xep_min tt_so_phong"),
    ]),
    "an-toan-thong-tin": ("An toàn thông tin", "Muốn hiểu cách hệ thống bị tấn công trong phòng thí nghiệm và cách bảo vệ nó.", [
        ("Nền tảng Linux và Python", "py_chuoi py_tu_dien py_tep hk_lenh hk_duong_dan hk_quyen hk_tien_trinh"),
        ("Mạng máy tính", "hk_mang_con hk_tcp hk_goi_ip hk_dns hk_arp hk_tuong_lua hk_quet_cong ctf_goi_tin"),
        ("Mật mã", "hk_bam hk_do_manh hk_rsa ce_dh ce_ecb ctf_nhieu_lop ctf_xor ctf_bam ctf_rsa"),
        ("Lỗ hổng web: tìm rồi vá", "hk_sql ctf_dang_nhap va_sql hk_phien ctf_cookie ctf_jwt hk_xss va_xss ce_ma_phien ctf_hoa_don va_hoa_don hk_cmd ctf_ping va_lenh ctf_doc_tep va_tep"),
        ("Tấn công nâng cao", "ce_chuoi ce_cvss ce_sql_mu ctf_tim_hang ce_ssrf ctf_ssrf va_ssrf ce_tran ce_giau ctf_anh"),
        ("Phát hiện và ứng phó", "hk_nhat_ky ctf_nhat_ky hk_beacon ctf_beacon hk_toan_ven hk_phap_y ce_yara ce_syn"),
        ("Rủi ro mới 2025–2026", "hm_loi ctf_hong_mo hm_goi ctf_goi_trao hm_mat_khau hm_passkey ctf_phien_trom hm_oauth ctf_oauth hm_tro_ly ctf_tro_ly hm_uy_quyen hm_luong_tu"),
    ]),
    "mach-so": ("Mạch số", "Bắt đầu từ cổng logic, kết thúc bằng một máy trạng thái tự thiết kế.", [
        ("Bit và cổng logic", "kt_bu_hai ic_cong ic_demorgan ib_rut_gon ib_dao_ham"),
        ("Mạch tổ hợp", "ic_karnaugh ib_karnaugh ic_cong_bit ib_cong ic_mux ib_mux ic_tre ib_xung_nhieu"),
        ("Mạch có nhớ", "ic_chot ib_chot ic_ff ib_chu_ky ic_dich ib_dich ic_dem ib_dem"),
        ("Máy trạng thái và transistor", "ic_trang_thai ib_101 ic_cmos_so ib_cmos kt_bo_cong"),
    ]),
    "mach-tuong-tu": ("Op-amp và mạch tương tự", "Đã biết định luật Ohm và Kirchhoff, muốn tự tính và thiết kế mạch dùng op-amp.", [
        ("Khuếch đại", "oa_vong_kin ib_khong_dao oa_dao ib_dao ib_cong_oa oa_hieu ib_hieu oa_do_luong ib_do_luong"),
        ("Mạch theo tần số", "oa_tich_phan ib_tich_phan oa_loc1 ib_loc1 oa_loc2 ib_krc"),
        ("Giới hạn của op-amp thật", "oa_gbw ib_gbw oa_slew ib_slew oa_lech ib_lech"),
        ("Mạch phi tuyến, định thời, nguồn", "oa_so_sanh ib_schmitt oa_chinh_luu oa_555 ib_555 oa_on_ap ib_on_ap oa_dac ib_dac"),
    ]),
    "vi-mach-cmos": ("Thiết kế vi mạch CMOS tương tự", "Muốn hiểu bên trong một con chip khuếch đại: từ một transistor tới mạch chuẩn điện áp.", [
        ("Transistor", "mos_iv ib_dong mos_bac2 ib_than mos_gm ib_gm"),
        ("Tầng khuếch đại đơn", "mos_cs ib_cs mos_rs ib_rs mos_sf ib_sf mos_cg mos_cascode ib_cascode"),
        ("Cặp vi sai và gương dòng", "mos_vi_sai ib_vi_sai mos_guong ib_guong mos_ota ib_ota"),
        ("Tần số, nhiễu, ổn định", "mos_miller ib_miller mos_nhieu ib_nhieu mos_on_dinh ib_bien_pha"),
        ("Điện áp chuẩn", "mos_bandgap ib_bandgap"),
    ]),
}
LO_TRINH = {ma: (ten, cho_ai, [(c, ds.split()) for c, ds in chang]) for ma, (ten, cho_ai, chang) in LO_TRINH.items()}

# bài học -> những bài nên học trước
CAN_HOC = {k: v.split() for k, v in {
    "py_bien": "py_bieu_thuc", "py_chuoi": "py_bien", "py_khuon": "py_chuoi", "py_nhap": "py_bien", "py_ham": "py_bien", "py_logic": "py_bien",
    "py_if": "py_logic", "py_lap": "py_if", "py_danh_sach": "py_lap", "py_tu_dien": "py_danh_sach", "py_lop": "py_ham py_tu_dien", "py_ke_thua": "py_lop",
    "py_comprehension": "py_danh_sach", "py_args": "py_ham py_tu_dien", "py_decorator": "py_args", "py_generator": "py_lap py_ham", "py_with": "py_tep py_lop",
    "py_mro": "py_ke_thua", "py_lru": "py_decorator", "py_asyncio": "py_generator", "py_json": "py_tu_dien",
    "c_kieu": "c_printf", "c_if": "c_toan_tu", "c_while": "c_if", "c_for": "c_while", "c_mang": "c_for", "c_chuoi": "c_mang", "c_con_tro": "c_mang c_ham",
    "c_con_tro_ham": "c_con_tro", "c_struct": "c_con_tro", "c_heap": "c_con_tro", "c_mang_dong": "c_heap c_struct",
    "cpp_raii": "cpp_khoi_tao c_heap", "cpp_move": "cpp_raii", "cpp_forward": "cpp_move cpp_suy_kieu", "cpp_unique": "cpp_move", "cpp_shared": "cpp_unique", "cpp_stl": "cpp_lambda",
    "fibonacci": "mang_co_ban", "doan_con": "mang_co_ban", "dem_cap": "mang_co_ban",
    "lua_chon": "doi_cho", "chen": "doi_cho", "noi_bot": "doi_cho", "nhanh": "doi_cho", "sap_xep_tron": "tron_day", "top_k": "dong", "bon_sap_xep": "doi_cho", "knn": "nhanh",
    "to_hop": "nhi_phan", "hoan_vi": "nhi_phan", "chinh_hop": "hoan_vi", "chinh_hop_lap": "nhi_phan", "hau": "hoan_vi", "ma_di_tuan": "hau", "tap_con": "nhi_phan",
    "ngoac": "nhi_phan", "tsp": "hoan_vi", "cai_tui": "nhi_phan", "sudoku": "hau", "sudoku_csp": "sudoku", "tao_sudoku": "sudoku", "hau_csp": "hau", "to_mau": "hau", "lich_thi": "to_mau",
    "luy_thua_mod": "luy_thua", "fib_ma_tran": "luy_thua fibonacci", "huffman": "dong", "lis": "fibonacci", "cai_tui_qhd": "fibonacci cai_tui", "chia_hai": "cai_tui_qhd", "luoi": "fibonacci",
    "lcs": "luoi", "edit": "lcs", "nhan_ma_tran": "luoi", "hmm": "viterbi", "doi_tien": "fibonacci",
    "bieu_thuc": "ngoac_ngan_xep", "cua_so": "hang_doi_vong", "josephus": "dslk",
    "duyet": "bieu_dien hang_doi_vong", "tinh_chat": "duyet", "dijkstra": "duyet dong", "bellman": "dijkstra", "cay_khung": "bieu_dien", "topo": "duyet", "luong": "duyet", "euler": "duyet",
    "a_sao": "dijkstra", "a_sao_ngau_nhien": "a_sao",
    "khoi_phuc_cay": "bst", "avl": "bst chieu_cao", "chieu_cao": "bst", "huffman_dong": "huffman dong", "qua_khop": "cay_quyet_dinh", "caro": "minimax_cay", "caro_4": "caro",
    "lap_lich_trong_so": "hoat_dong tim_kiem", "xau_con_chung": "lcs", "cache": "bam", "fft": "sap_xep_tron", "dtw": "edit", "tre_han": "hoat_dong", "dao_chu": "bam",
    "kt_float": "kt_bu_hai", "kt_nhan": "kt_bu_hai", "kt_bo_cong": "kt_bu_hai", "kt_hop_ngu": "kt_lc3", "kt_amdahl": "kt_hieu_nang", "kt_duong_ong": "kt_mips", "kt_du_doan": "kt_duong_ong", "kt_bo_nho_ao": "kt_cache",
    "hk_quyen": "hk_duong_dan", "hk_leo_thang": "hk_quyen", "hk_selinux": "hk_quyen", "hk_goi_ip": "hk_mang_con", "hk_quet_cong": "hk_tcp", "hk_tuong_lua": "hk_tcp hk_mang_con",
    "hk_do_manh": "hk_bam", "hk_wpa": "hk_bam", "hk_beacon": "hk_nhat_ky", "hk_xss": "hk_phien", "hk_cmd": "hk_lenh",
    "ce_kieu_quet": "hk_quet_cong", "ce_he": "hk_goi_ip", "ce_syn": "hk_tcp", "ce_manh": "hk_goi_ip", "ce_vung": "hk_dns", "ce_mac": "hk_arp", "ce_cau_vong": "hk_bam", "ce_ma_phien": "hk_phien",
    "ce_sql_mu": "hk_sql", "ce_dh": "luy_thua_mod", "ce_tran": "c_mang",
    "hm_goi": "hk_toan_ven edit", "hm_mat_khau": "hk_do_manh", "hm_passkey": "hm_mat_khau", "hm_oauth": "hk_phien hk_bam", "hm_uy_quyen": "hm_tro_ly", "hm_luong_tu": "hk_rsa ce_dh",
}.items()}
