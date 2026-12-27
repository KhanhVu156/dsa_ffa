"""Bản C, C++, Rust và chương trình Python đầy đủ của mỗi bài phải chạy không lỗi (biên dịch không cảnh báo) và in ra đúng kết quả của mã Python."""
import heapq
import os
import random
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

import logic
from thuat_toan import DANH_MUC, an_bo_sung as an, csdl, docker_co_ban, git_co_ban, he_dieu_hanh, ch0_nhap_mon as ch0, ch0_python as p0, ch0_python_nc as pn, ch0_cpp as pp, ch1_co_ban as ch1, ch2_sap_xep as ch2, ch3_liet_ke as ch3, hacking as hk, hacking_ceh as ce, hacking_moi as hm, kien_truc as kien
from thuat_toan import ch4_mo_hinh as ch4, ch5_cau_truc as ch5, ch6_do_thi as ch6, ch7_cay as ch7

THU_MUC = Path(__file__).parents[1] / "thuat_toan" / "ma_khac"
LENH = {"c": ["gcc", "-std=c11", "-O1", "-Wall", "-Wextra"],
        "cpp": ["g++", "-std=c++17", "-O1", "-Wall", "-Wextra", "-pthread"], "rs": ["rustc", "--edition", "2021", "-O"]}
DUOI = {k: () if k in {**hk.DANH_MUC, **ce.DANH_MUC, **hm.DANH_MUC, **kien.DANH_MUC, **csdl.DANH_MUC, **git_co_ban.DANH_MUC, **docker_co_ban.DANH_MUC, **he_dieu_hanh.DANH_MUC} else ("py",) if k in {**p0.DANH_MUC, **pn.DANH_MUC} else ("cpp",) if k in pp.DANH_MUC else ("c",) if k in ch0.DANH_MUC else ("cpp", "rs") for k in DANH_MUC}
VAO = {"py_nhap": "An\nhai\n", "py_if": "1\n2\n", "py_tro_choi": "noi_dua\n1\n417\n3\n"}      # chương trình có hỏi người dùng
DOI_SO = {"py_nhap": ["5", "3"]}


def hang_doi_chuan(so_may):
    """Bài mo_phong dùng số ngẫu nhiên riêng của Python, nên bản C++ / Rust chạy trên dữ liệu cố định này."""
    ranh, tong = [0.0] * so_may, 0.0
    for i in range(20):
        may = heapq.heappop(ranh)
        bat_dau = max(i, may)
        tong += bat_dau - i
        heapq.heappush(ranh, bat_dau + [2.0, 3.0, 1.0, 4.0, 2.5][i % 5])
    return "%.2f" % (tong / 20)


# khoá -> biểu thức Python cho kết quả mà bản C++ và Rust phải in ra (so theo từng số / từ, bỏ dấu ngoặc và dấu phẩy)
KY_VONG = {
    'py_bieu_thuc': '["Bai toan dem ga: Ga mai:", p0.tinh([25, "+", 30, "/", 6]), "Ga trong:", p0.tinh([100, "-", 25, "*", 3, "%", 4]), 7 / 2, 7 // 2, 7 % 2, -7 // 2, 1024, 20, False, True]',
    'py_bien': '["Co 100 xe va 30 tai xe.", "Hom nay 70 xe nam bai.", "Cho duoc 120 nguoi.", "Moi xe cho 3.0 khach.", 12, "7 3"]',
    'py_chuoi': '["Nhay kep boc duoc nhay don: It\'s me", "Nhay don can them dau thoat: It\'s me", "Dong 1 Dong 2 Ten Tuoi An 20 Mot dau gach cheo nguoc: \\\\", "Ba dau nhay kep viet duoc nhieu dong * ke ca dau tab", "Python", "-" * 10, len(p0.doc_chuoi("a\\\\nb")), "\'a\\\\nb\'"]',
    'py_khuon': '[p0.dien_khuon("Toi la {ten}, {tuoi} tuoi, cao {cao:.2f} m.", {"ten": "An", "tuoi": 20, "cao": 1.654}), "Nam sau toi 21 tuoi.", p0.dien_khuon("Dang tho: {ten!r}", {"ten": "An"}), "1 2 3 mot hai ba", "Toi la An, 20 tuoi.", "Pho mai con bo cuoi"]',
    'py_nhap': '["Noi hai chuoi: 53 Cong hai so: 8 Ten ban la gi? Chao An!", "Tuoi? \'hai\' khong phai la so."]',
    'py_tep': '(lambda t: [t.readline(), t.readline(), t.seek(0) or len(t.read()), "ky tu 1 dong mot 2 dong hai 3 dong ba", False])(p0.Tep("dong mot\\ndong hai\\ndong ba\\n", "r"))',
    'py_ham': '[35, 74, 180, 50.0, p0.cau_do(35, 74, 180, 50), "Chao, An! Hello, Binh!", 5000000, 5000, 50]',
    'py_logic': '["False True False", "True False", True, p0.rut_gon([3, "!=", 4, "and", "not", "(", "a", "!=", "b", "or", 5, "==", 5, ")"])[-1], 2, 5, False]',
    'py_if': '["Nen di xe con. Phong toi co hai canh cua. Chon 1 hay 2? > Mot con rong dang ngu. 1: lay trung, 2: di vong qua > Ban thoat ra ngoai."]',
    'py_lap': '["Qua: tao Qua: cam Qua: le", p0.day_bang_for(6, 1), "i cuoi cung: 6 0 tao 1 cam 2 le", [1, 2, 3, 4, 5, 6]]',
    'py_danh_sach': '(lambda d: ["Them: be_trai Them: be_gai Them: chuoi Them: ngo", d[0], d[1], p0.lay_mot(d, -1), d.pop(), p0.noi_chuoi(" ", d), p0.noi_chuoi("#", p0.cat_lat(d, 3, 5)), [repr(x) for x in sorted(d)[:3]], True, 9])(p0.them_cho_du("tao cam qua dien_thoai den duong".split(), "ngay dem nhac dia ngo chuoi be_gai be_trai".split(), 10))',
    'py_tu_dien': '["pho", p0.tra_hai_buoc({"Hue": "HUE"}, {"HUE": "bun bo"}, "Hue", None), "Ha Noi -> HN -> pho Hue -> HUE -> bun bo Da Nang -> DN -> mi quang", None, "khong co 2 False", [p0.dem_tu("banana")[c] for c in "ban"]]',
    'py_lop': '["4.0 30 33", (lambda t: f"{t.ten} thang, con {t.mau} mau")(p0.dau(p0.NhanVat("An", 30, 7), p0.NhanVat("Rong", 40, 5))[0])]',
    'py_ke_thua': '["Vang dang an Gau Gau nho 3 Gau nho True False"]',
    'py_tro_choi': '["Bao tang luc nua dem. Bao ve chan duong ban. (noi_dua / chay) > Bao ve cuoi nga nghieng, ban lach vao kho. Cua kho can ma 3 chu so, duoc thu 10 lan. ma> Bip! Sai. ma> Cua mo. Co 5 canh cua. Chon cua nao? cua> Ket qua:", p0.DongCo(p0.tao_ban_do(), "sanh").choi(["noi_dua", "1", "417", "dat_nhe", "3"])[-1]]',
    'py_kiem_thu': '["3 test, 0 hong"]',
    'py_tu_vung': 'p0.quet("go THROUGH the door and kill 3 bear")',
    'py_cau': '(lambda f: [str(f("eat the bear")), str(f("princess go north")), "Loi cu phap: can verb"])(lambda s: (lambda c: (c.chu_ngu, c.dong_tu, c.bo_ngu))(p0.phan_tich(p0.quet(s))))',
    'py_web': '[p0.phuc_vu(*y) for y in (("GET", "/", ""), ("GET", "/hello?name=An", ""), ("POST", "/hello", "greet=Xin+chao&name=%3Cb%3EAn"), ("GET", "/abc", ""))]',
    'py_comprehension': '[pn.binh_phuong_gon(1, 10, 1), pn.binh_phuong_vong_lap(1, 10, 1), list(range(1, 20, 2)), ["\'An\' \'Binh\' \'Chi\'"], "{\'an\': 2 \'binh\': 4 \'chi\': 3}", 500000500000]',
    'py_args': '(lambda b: ["Pizza 16 inch: pepperoni Pizza 12 inch: nam ot xanh pho mai", str({**b["thong_tin"], "ho": b["ho"], "ten": b["ten"]}), "Pizza 9 inch: ca chua hanh TypeError: tao_ho_so() missing 1 required positional argument: \'ten\'"])(pn.gan_doi_so(["ho", "ten", "**thong_tin"], ["einstein", "albert"], {"noi_o": "princeton", "nganh": "physics"}))',
    'py_decorator': '["kiem tra admin kiem tra user123 an lay pizza kiem tra admin kiem tra user123 PermissionError: user123 khong duoc lay do an kiem tra admin PermissionError: admin khong duoc lay do an lay_do_an - Lay do an trong kho."]',
    'py_generator': '["1 2 3 het Tim thay 45", str(pn.chay_rut_ngan(["loremipsum", "dolorsit", "ametfoobar"]))]',
    'py_ngoai_le': '["Khong chia duoc cho 0! ---", pn.chia("5", "2", []), "--- Hay nhap hai so nguyen. --- Khong thay tep."]',
    'py_with': '["mo file1 mo file2 than with dong file2 dong file1 ValueError: let\'s try it <b> B </b> True xin chao False"]',
    'py_json': '[pn.ma_hoa_json({"numbers": [2, 3, 5, 7, 11, 13], "name": "Eric", "vip": True, "note": None}), True, pn.ma_hoa_json((1, 2)), pn.ma_hoa_json({1: "mot"}), "Se nho ban, Eric Mung tro lai, Eric Chuoi nay khong phai JSON."]',
    'py_mui_gio': '["2017-10-29T08:00:00+07:00 ->", ["2017-10-29T%02d:%02d:00+00:00" % pn.ve_utc(0, g, p, l)[1:] for g, p, l in ((8, 0, 420), (2, 30, 120), (2, 30, 60))], "Khong so sanh duoc hai loai datetime. 2018-06-15T21:45:21+07:00"]',
    'py_mro': '(lambda c: [[repr(x) for x in pn.tinh_mro("D", c) + ["object"]], [repr(x) for x in pn.tinh_mro("D", c)], [repr(x) for x in pn.tinh_mro("B", c)], "Khong xep duoc MRO."])({"A": [], "B": ["A"], "C": ["A"], "D": ["B", "C"]})',
    'py_lru': '["tinh 2 4 4 tinh 3 9 tinh 4 16 9", (lambda n: [sum(pn.goi_co_nho(abs, x, n, 2)[1] for x in (2, 2, 3, 4, 3)), 3, 2, len(n)])({}), 23416728348467685, 81]',
    'py_asyncio': '["\'A\' \'B\' \'C\' Nhanh hon lam lan luot (9): True Khong the duoi viec dai nhat (4): True"]',
    'py_xuc_xac': '(lambda d: [[t, "%.1f%%" % (d[t - 2] / 1000), "#" * round(d[t - 2] / 500)] for t in range(2, 13)])(pn.dem_tong_hai_vien(pn.XucXac(), pn.XucXac(), 100000, random.Random(1)))',
    'c_printf': '[ch0.in_dinh_dang("Toi la %s, %d tuoi, cao %f m", ["An", "20", "1.65"]), "1.65 20 20"]',
    'c_kieu': '[[ch0.luu_vao_kieu(300, b, d)[0] for b, d in ((8, True), (8, False), (16, True), (32, True))], "1 2 4 8 A 65 B"]',
    'c_toan_tu': '[ch0.chia_kieu_c(-29, 5), "%.1f" % (-29 / 5), -29 & 5, -29 | 5, -29 ^ 5, "1 1 0 0 0 -25 6"]',
    'c_if': '[ch0.xep_loai(d) for d in (9, 6.5, 4.9, 11, 5)]',
    'c_switch': '[ch0.chay_switch(i, [1, 2, 3], ["Pha trà", "Pha cà phê", "Rót nước cam", "Báo không có món này"], [1, 0, 1, 1]) for i in (1, 2, 3, 4)]',
    'c_while': '[ch0.tach_chu_so(2024), 1]',
    'c_for': '[ch0.bang_nhan(4, 5), ch0.tam_giac_sao(4)]',
    'c_mang': '(lambda o: [ch0.chen_vao_mang(o, 5, 1, 11), o][::-1] + [32, 8, 12])([10, 12, 13, 14, 20, 0, 0, 0])',
    'c_chuoi': '(lambda v: [8, 9, "".join(v[:-1]), ch0.do_dai_chuoi(v), "abc 1"])(ch0.chep_chuoi([*"Xin chao", "\\0"], 6))',
    'c_doi_so': '(lambda v: [len(v), v, 21])(ch0.tach_doi_so(\'./chao An "Tran Binh" 20\'))',
    'c_ham': '[3, 103, ch0.thu_hai_cach_doi_cho(3, 7)[1]]',
    'c_pham_vi': '(lambda t: [ch0.giai_thua(5, t), t["so_lan_goi"], ch0.giai_thua(5, t) and t["so_lan_goi"], "3 2 1"])({"so_lan_goi": 0})',
    'c_con_tro': '(lambda a: [ch0.tong_bang_con_tro(a, 0, 5), a[0], a[2], a[2], ch0.dao_bang_con_tro(a, 0, 4) or a, 4])([23, 43, 12, 89, 2])',
    'c_con_tro_ham': '[ch0.sap_xep_theo([41, 17, 30, 25, 8, 72], f) for f in (ch0.tang, ch0.giam, ch0.theo_hang_don_vi, ch0.tang)]',
    'c_struct': '["An 25 20", ch0.bo_cuc_struct([1, 4, 1, 8])[0], len(ch0.bo_cuc_struct([1, 4, 1, 8])[1]), len(ch0.bo_cuc_struct([8, 4, 1, 1])[1])]',
    'c_heap': '[[i * i for i in range(5)], "bonho"]',
    'c_mang_dong': '(lambda o, so, _: [so, len(o), o[so - 1]])(*ch0.them_lien_tiep(20, ch0.gap_doi))',
    'c_nhap': '["sai" if loi else so for loi, so in map(ch0.doc_so_nguyen, ["42", " -7", "12abc", "hello", "99999999999"])]',
    'c_phong_thu': '[ch0.trung_binh([2000000000, 100000000, 50000000])[0], ch0.trung_binh([])[0], ch0.trung_binh([1, 2, 6])]',
    'cpp_khoi_tao': '[pp.khoi_tao_vector("(", ["10", "20"]), "(10 phan tu)", pp.khoi_tao_vector("{", ["10", "20"]), "(2 phan tu)", pp.khoi_tao_int("(", ["7.9"]), pp.khoi_tao_int("{", []), 5, 3]',
    'cpp_raii': '[" ".join(pp.chay_pham_vi("{ a b { c } d throw e }".split())).replace("ạ", "a").replace("huỷ", "huy").replace("throw ", ""), "bat duoc loi"]',
    'cpp_vtable': '["vuong 9 Hinh hinh 12 Hinh"]',
    'cpp_variadic': '["first: 1 2.2 hello", pp.in_tung_doi_so(["string", "int", "double", "string"], []), "lan goi 7 8 15 9 binh"]',
    'cpp_suy_kieu': '[" ".join(pp.suy_kieu(d, k, lv)).replace("const int", "const-int") for d, n in (("T", 3), ("T&", 3), ("T&&", 4)) for k, lv in (("int", True), ("const int", True), ("const int&", True), ("int", False))[:n]] + ["int const-int&"]',
    'cpp_forward': '[pp.chuyen_qua_cac_lop(lv, [c]) for c in ("forward", "khong", "move") for lv in (True, False)]',
    'cpp_move': '["1000 1000 0", ["%d copy %d move" % pp.day_vao_vector(10, c) for c in (True, False)]]',
    'cpp_unique': '["p null 1 xoa #1 1 con tro xoa #2"]',
    'cpp_shared': '(lambda n: [n[i][2]["#1"] for i in (0, 1, 2, 4)] + ["con song", n[5][2]["#1"], "huy het han null"])(pp.chay_shared([("p", "new", None), ("q", "copy", "p"), ("r", "move", "q"), ("w", "weak", "p"), ("p", "null", None), ("s", "lock", "w")])[2])',
    'cpp_lambda': '[pp.loc_bang_lambda([5, 7, 10, 14, 35], 5, 7, c) for c in "=&"] + [3]',
    'cpp_stl': '[pp.unique_copy([3, 1, 3, 3, 2, 1, 2]), pp.unique_copy([1, 1, 2, 2, 3, 3, 3]), "4 khong co be:2 not:1 or:1 to:2"]',
    'cpp_luong': '[pp.dem_hai_luong([0, 1] * 100000, True)] * 2',
    'euclid': 'ch1.ucln(48, 18)[0]',
    'mang_co_ban': '(lambda a: [ch1.tim_max(a), ch1.tim_min(a), ch1.dem_am(a), ch1.dao_nguoc_tai_cho(a)])([3, -1, 7, 0, -5, 9, 2])',
    'fizzbuzz': 'ch1.fizz_buzz(30)',
    'nguyen_to': '(lambda r: [int(r[0]), r[1]])(ch1.la_nguyen_to(1000000007))',
    'doan_con': '(lambda a: [ch1.doan_con_cach1(a)[0], ch1.doan_con_cach2(a)[0], ch1.kadane(a)[0], ch1.kadane(a)[2]])([-2, 3, -1, 4, -5, 2])',
    'fibonacci': '[ch1.fib_lap(20), ch1.fib_de_quy(20), ch1.fib_ghi_nho(20)[0]]',
    'tuan_tu_tb': '(lambda n: [ch1.tim_kiem_tuan_tu(list(range(n)), 700), "%.1f" % ((n + 1) / 2)])(1000)',
    'dem_cap': '(lambda a: [ch1.dem_cap_n2(a, 6), ch1.dem_cap_nlogn(a, 6), ch1.dem_cap_bam(a, 6)])([1, 5, 7, -1, 5, 3, 3])',
    'lang_gieng': '(lambda r: [r[0], "%.3f" % r[1]])(ch1.phan_loai_1nn((4.8, 1.4), ch1.HOA_DIEN_VI))',
    'bon_sap_xep': '(lambda a: [[(k["so_sanh"], k["doi_cho"], k["ket_qua"]) for k in (f(a) for f in (ch2.sap_xep_doi_cho, ch2.sap_xep_lua_chon, ch2.sap_xep_chen, ch2.sap_xep_noi_bot))]])([8, 3, 5, 1, 9, 2])',
    'doi_cho': '(lambda k: [[(v[1], v[2]) for v in k["vet"]], k["so_sanh"], k["doi_cho"]])(ch2.sap_xep_doi_cho([8, 3, 5, 1, 9, 2]))',
    'lua_chon': '(lambda k: [[(v[1], v[2]) for v in k["vet"]], k["so_sanh"], k["doi_cho"]])(ch2.sap_xep_lua_chon([8, 3, 5, 1, 9, 2]))',
    'chen': '(lambda k: [[(v[1], v[2]) for v in k["vet"]], k["so_sanh"], k["doi_cho"]])(ch2.sap_xep_chen([8, 3, 5, 1, 9, 2]))',
    'noi_bot': '(lambda k: [[(v[1], v[2]) for v in k["vet"]], k["so_sanh"], k["doi_cho"]])(ch2.sap_xep_noi_bot([8, 3, 5, 1, 9, 2]))',
    'nhanh': 'ch2.sap_xep_nhanh([6, 1, 7, 5, 3, 8, 2, 4])["ket_qua"]',
    'co_so': '[v[2] for v in ch2.sap_xep_co_so([329, 457, 657, 839, 436, 720, 355])["vet"]]',
    'tim_kiem': '(lambda a: [ch2.tim_tuyen_tinh(a, 23)[0], ch2.tim_nhi_phan(a, 23)[0], ch2.tim_noi_suy(a, 23)[0]])(ch2.DAY_TIM_KIEM)',
    'bai_tap_ch2': '(lambda a: [ch2.dem_nho_hon(sorted(a), 8), ch2.vi_tri_dau_cuoi(sorted(a), 8)[:2], ch2.hai_phan_tu_tong_s(a, 11), ch2.lon_thu_k_quickselect(a, 2), ch2.can_bac_hai_nguyen(11)])([5, 3, 8, 3, 1, 9, 3, 8])',
    'tron_day': 'ch2.tron_hai_day([1, 4, 9, 12], [2, 3, 10, 15, 20])',
    'sinh_vien': '[[m, t, "%.1f" % d] for m, t, d in ch2.sap_xep_sinh_vien([("SV1", "An", 8), ("SV2", "Bình", 9), ("SV3", "Chi", 8), ("SV4", "Dũng", 7.5), ("SV5", "Anh", 8)])]',
    'knn': '(lambda r: [r[0], [(i, "%.4f" % d) for i, _, d in r[1][:3]]])(ch2.k_lang_gieng(ch2.SINH_VIEN_HUAN_LUYEN, (14, 800), 3))',
    'top_k': '(lambda d: [ch2.top_k_lua_chon(d, 5), ch2.top_k_sap_xep(d, 5)])([i * 7919 % 10007 for i in range(1, 1001)])',
    'nhi_phan': '["".join(map(str, x)) for x in ch3.sinh_xau_nhi_phan(4)]',
    'to_hop': 'ch3.sinh_to_hop(5, 3)',
    'hoan_vi': 'ch3.sinh_hoan_vi(4)',
    'chinh_hop_lap': 'ch3.sinh_chinh_hop_lap(3, 2)',
    'ha_noi': 'ch3.thap_ha_noi(3)',
    'luy_thua': 'ch3.luy_thua_nhanh(2, 10)',
    'chinh_hop': '[logic.so_chinh_hop(3, 2), logic.liet_ke_chinh_hop(3, 2)]',
    'hau': '(lambda k: [k["so_loi_giai"], k["so_nut"], k["loi_giai"][0]])(ch3.n_quan_hau(8))',
    'ma_di_tuan': '(lambda k: [k["so_nut"], k["ban_co"]])(ch3.ma_di_tuan(6, warnsdorff=True))',
    'tap_con': '(lambda k: [len(k[0]), k[0]])(ch3.tap_con_tong_s(10, 15))',
    'phan_tich': 'ch3.phan_tich_so(6)',
    'ngoac': 'ch3.day_ngoac_dung(3)',
    'tsp': '(lambda k: [k["chi_phi"], k["so_nut"], k["hanh_trinh"], ch3.tsp_quy_hoach_dong(ch3.MA_TRAN_TSP_MAU)[0]])(ch3.nguoi_du_lich(ch3.MA_TRAN_TSP_MAU))',
    'cai_tui': '(lambda d: (lambda k: [k["gia_tri"], k["so_nut"], ch3.cai_tui_quy_hoach_dong(26, d)])(ch3.cai_tui_nhanh_can(26, d)))([(12, 24), (7, 13), (11, 23), (8, 15), (9, 16)])',
    'sudoku': '(lambda k: [k["so_loi_goi"], k["loi_giai"]])(ch3.giai_sudoku(ch3.DE_SUDOKU_MAU))',
    'sudoku_csp': '(lambda k: [k["so_loi_goi"], k["loi_giai"]])(ch3.giai_sudoku_nang_cao(ch3.DE_SUDOKU_MAU, forward_checking=True))',
    'tao_sudoku': '[40, 1]',
    'hau_csp': '(lambda k: [len(k["loi_giai"]), k["so_nut"]])(ch3.n_quan_hau_csp(8, tim_tat_ca=True))',
    'to_mau': '(lambda k: [k["so_nut"], k["mau"]])(ch3.to_mau_do_thi(10, [(0,1),(1,2),(2,3),(3,4),(4,0),(0,5),(1,6),(2,7),(3,8),(4,9),(5,7),(7,9),(9,6),(6,8),(8,5)], 3, mrv=False))',
    'lich_thi': 'ch3.xep_lich_thi({"An": ["Toán", "Lý"], "Bình": ["Lý", "Hoá"], "Chi": ["Toán", "Hoá"], "Dũng": ["Văn", "Sử"], "Em": ["Sử", "Toán"]})["so_ca"]',
    'pascal': 'ch3.tam_giac_pascal(8)',
    'catalan': 'ch3.so_catalan(10)',
    'sap_xep_tron': '(lambda a: [ch4.sap_xep_tron(a)["ket_qua"], ch4.sap_xep_tron(a)["so_sanh"], ch4.dem_nghich_the(a)])([38, 27, 43, 3, 9, 82, 10])',
    'min_max': 'ch4.min_max_chia_de_tri([7, 2, 9, 4, 1, 6, 8, 3])',
    'luy_thua_mod': 'ch4.luy_thua_mod(3, 45, 1000000007)[0]',
    'fib_ma_tran': 'ch4.fib_ma_tran(90)',
    'doi_tien': '(lambda m: [sum(ch4.doi_tien_tham_lam(m, 6)[0].values()), sum(ch4.doi_tien_qhd(m, 6).values()), sum(ch4.doi_tien_tham_lam(ch4.MENH_GIA_VN, 386000)[0].values())])([4, 3, 1])',
    'hoat_dong': 'ch4.chon_hoat_dong(ch4.HOAT_DONG_MAU)',
    'huffman': '(lambda r: [r[1], len(r[0])])(ch4.huffman("cau truc du lieu va giai thuat"))',
    'lis': '(lambda a: [ch4.lis_n2(a)[0], ch4.lis_n2(a)[1], ch4.lis_nlogn(a)])([3, 10, 2, 1, 20, 4, 6, 21, 8])',
    'cai_tui_qhd': '(lambda d: [ch4.cai_tui_bang(10, d)[:2], ch4.cai_tui_mot_chieu(10, d)])([(5, 10), (4, 40), (6, 30), (3, 50)])',
    'chia_hai': '(lambda r: [r[0], sum(r[1]), sum(r[2])])(ch4.chia_hai_phan([3, 1, 4, 2, 2, 1]))',
    'lcs': 'ch4.lcs("ABCBDAB", "BDCABA")[0]',
    'luoi': 'ch4.duong_di_luoi(ch4.LUOI_MAU)[0]',
    'nhan_ma_tran': '(lambda r: [r[0], r[1].replace(" ", "")])(ch4.nhan_day_ma_tran([10, 30, 5, 60]))',
    'edit': 'ch4.khoang_cach_chinh_sua("kitten", "sitting")[0]',
    'giai_ma': '(lambda f: [f(ch4.giai_ma_tham_lam(ch4.MO_HINH_2_TU, "tôi", 2)), f(ch4.giai_ma_chum(ch4.MO_HINH_2_TU, "tôi", 2, 2))])(lambda r: [r[0], "%.4f" % r[1]])',
    'viterbi': '(lambda r: [r[0], "%.5f" % r[1]])(ch4.viterbi(["tôi", "ăn", "cơm"]))',
    'hmm': '(lambda r: ["%.3f" % r[0]["N"], "%.3f" % r[1]["N"]["V"], "%.3f" % r[1]["V"]["N"], "%.3f" % r[2]["V"]["ăn"]])(ch4.huan_luyen_hmm(ch4.KHO_GAN_NHAN))',
    'dslk': '[str(v[1]).replace("→", " ") for v in ch5.thuc_hien_lenh_danh_sach(["cuoi 5", "cuoi 9", "dau 2", "xoa 9", "cuoi 7", "chen_sau 2 4", "dao"])]',
    'josephus': 'ch5.josephus(7, 3)',
    'ngoac_ngan_xep': '[int(ch5.kiem_tra_ngoac(s)) for s in ("{[(a+b)*c]-[d/(e-f)]}", "([)]", "((a)")]',
    'bieu_thuc': '(lambda h: [h, ch5.tinh_hau_to(h)])(ch5.trung_to_sang_hau_to("3 + 4 * 2 - ( 1 + 1 )"))',
    'hoan_tac': '[v[1] for v in ch5.soan_thao_hoan_tac(["go xin", "go  chào", "undo", "redo", "xoa 3", "undo"])]',
    'cau_truc_khac': '[1, 5, 1, 2, 3, int(ch5.doi_xung_ngan_xep("Able was I ere I saw Elba"))]',
    'hang_doi_vong': '[[v[2], v[3]] for v in ch5.vet_hang_doi_vong(5, ["them 1", "them 2", "them 3", "them 4", "them 5", "them 6", "lay", "them 6"])]',
    'cua_so': '(lambda a: [ch5.max_cua_so_truot(a, 3), ch5.phan_tu_lon_hon_ke_tiep(a)])([1, 3, -1, -3, 5, 3, 6, 7])',
    'mo_phong': '[hang_doi_chuan(m) for m in (2, 3, 4)]',
    'phat_lai': '(lambda b: [[b.them(i) for i in range(1, 9)] and [], b.a, b.theo_thoi_gian()])(ch5.BoNhoPhatLai(5))',
    'bieu_dien': '(lambda e: [ch6.danh_sach_ke(8, e), ch6.ma_tran_ke(8, e)])([(0,1),(0,2),(1,3),(1,4),(2,5),(3,6),(4,6),(5,6),(5,7),(6,7)])',
    'duyet': '(lambda k: [ch6.dfs_ngan_xep(k, 0)[0], ch6.bfs(k, 0)[:2]])(ch6.danh_sach_ke(8, [(0,1),(0,2),(1,3),(1,4),(2,5),(3,6),(4,6),(5,6),(5,7),(6,7)]))',
    'tinh_chat': '(lambda e: (lambda k: [len(ch6.thanh_phan_lien_thong(k)), int(ch6.co_chu_trinh_vo_huong(9, e)), int(ch6.hai_phia(k)[0]), ch6.duong_it_canh_nhat(k, 5, 8)])(ch6.danh_sach_ke(9, e)))([(0,1),(1,2),(2,0),(3,4),(5,6),(6,7),(7,8)])',
    'dijkstra': '(lambda r: [r[0], ch6.truy_vet(r[1], 0, 6)])(ch6.dijkstra(ch6.danh_sach_ke(8, [(0,1,4),(0,2,8),(1,2,11),(1,3,8),(2,4,7),(2,5,1),(3,4,2),(3,6,7),(3,7,4),(4,5,6),(4,7,9),(5,7,2),(6,7,14)]), 0))',
    'bellman': '(lambda e: [ch6.bellman_ford(5, e, 0)[0], ch6.floyd_warshall(5, e)])([(0,1,6),(0,2,7),(1,2,8),(1,3,5),(1,4,-4),(2,3,-3),(2,4,9),(3,1,-2),(4,0,2),(4,3,7)])',
    'cay_khung': '(lambda e: [ch6.prim(ch6.danh_sach_ke(8, e))[0], ch6.kruskal(8, e)[0], ch6.kruskal(8, e)[1]])([(0,1,4),(0,2,8),(1,2,11),(1,3,8),(2,4,7),(2,5,1),(3,4,2),(3,6,7),(3,7,4),(4,5,6),(4,7,9),(5,7,2),(6,7,14)])',
    'topo': '(lambda e: [ch6.sap_xep_topo_kahn(6, e), len(ch6.tplt_manh_tarjan(6, e))])([(5,2),(5,0),(4,0),(4,1),(2,3),(3,1)])',
    'luong': 'ch6.luong_cuc_dai(6, [(0,1,16),(0,2,13),(1,2,10),(2,1,4),(1,3,12),(3,2,9),(2,4,14),(4,3,7),(3,5,20),(4,5,4)], 0, 5)',
    'euler': 'ch6.chu_trinh_euler(5, [(0,1),(1,2),(2,0),(0,3),(3,4),(4,0)])',
    'a_sao': '(lambda b: [ch6.a_sao_sach(b, (4, 2), (4, 16)), ch6.a_sao_sach(b, (4, 2), (4, 16), False)])("####################\\n#..................#\\n#..................#\\n#........#.........#\\n#.S......#......G..#\\n#........#.........#\\n#..................#\\n#..................#\\n####################".split("\\n"))',
    'a_sao_ngau_nhien': '(lambda b: [ch6.a_sao_sach(b, (0, 0), (39, 39))[0], int(ch6.a_sao_sach(b, (0, 0), (39, 39))[1] < ch6.a_sao_sach(b, (0, 0), (39, 39), False)[1])])(["".join("#" if (i * 7 + j * 13 + i * j) % 11 < 3 and (i, j) not in ((0, 0), (39, 39)) else "." for j in range(40)) for i in range(40)])',
    'bst': '(lambda g: [int(ch7.tim(g, 40)[0]), ch7.duyet_giua(g), [ch7.duyet_giua(ch7.xoa(g, x)) for x in (20, 30, 70)][-1], ch7.duyet_truoc(g)])(ch7.xay_bst([50, 30, 70, 20, 40, 60, 80]))',
    'khoi_phuc_cay': '(lambda g: [ch7.duyet_sau(g), ch7.duyet_theo_muc(g), int(ch7.la_bst(g)), ch7.lca_tong_quat(g, 20, 40).gt])(ch7.khoi_phuc_truoc_giua([50,30,20,40,70,60,80],[20,30,40,50,60,70,80]))',
    'avl': '(lambda g: [ch7.duyet_truoc(g), ch7.chieu_cao(g), ch7.duyet_truoc(ch7.xoa_avl(g, 10))])(__import__("functools").reduce(ch7.chen_avl, [10, 20, 30, 40, 50, 25], None))',
    'chieu_cao': '[ch7.chieu_cao_bst([pow(5, i, 10007) for i in range(1, 10007)]), ch7.chieu_cao_avl_tang_dan(10000)]',
    'dong': '(lambda d: [[d.them(x) for x in (3, 9, 2, 15, 7, 1, 20)] and list(d.a), d.them(18) or list(d.a), d.lay(), list(d.a), ch7.sap_xep_vun_dong([3, 9, 2, 15, 7, 1, 20])])(ch7.Dong())',
    'fenwick': '(lambda a: (lambda f, p: [f.t[1:], f.tong_doan(2, 6), p.tong_doan(2, 6), f.cong(4, 100 - a[4]) or p.gan(4, 100) or f.tong_doan(2, 6), p.tong_doan(2, 6)])(ch7.CayFenwick(a), ch7.CayPhanDoan(a)))([5, 2, 9, -3, 5, 20, 10, -7, 2, 3])',
    'huffman_dong': '(lambda s: [ch7.huffman_dong(s)[0][c] for c in sorted(set(s))] + list(ch7.huffman_dong(s)[1:]))("học học nữa học mãi, cấu trúc dữ liệu và giải thuật")',
    'cay_quyet_dinh': '" ".join(ch7.in_cay_quyet_dinh(ch7.xay_cay_quyet_dinh(ch7.DU_LIEU_DI_CHOI, ["thời tiết", "gió"])))',
    'qua_khop': '(lambda X, y: [["%d %.3f %.3f" % (s, *[ch7.do_chinh_xac([ch7.du_doan_so(c, x) for x in X[a:b]], y[a:b]) for a, b in ((0, 200), (200, 300))]) for c in [ch7.xay_cay_so(X[:200], y[:200], s)]][0] for s in (1, 2, 4, 20)])([((i * i * 7 + i * 31) % 101 / 10, (i * i * 3 + i * 57) % 103 / 10) for i in range(300)], [int((((i * i * 7 + i * 31) % 101 / 10 - 5) ** 2 + ((i * i * 3 + i * 57) % 103 / 10 - 5) ** 2 < 9) != (i % 10 == 3)) for i in range(300)])',
    'minimax_cay': 'ch7.minimax_cay([3, 12, 8, 2, 4, 6, 14, 5, 2], 3)',
    'caro': '[ch7.dem_nut_caro("minimax"), ch7.dem_nut_caro("alpha_beta"), ch7.dem_nut_caro("alpha_beta", ch7.THU_TU_UU_TIEN)]',
    'caro_4': '[["%.4f %d" % (getattr(g, h)([" "] * 16, True, sau=3), g.so_nut) for g in [ch7.CoCaro(4)]][0] for h in ("minimax", "alpha_beta")]',
    'lap_lich_trong_so': '(lambda v: [an.lap_lich_co_trong_so(v), an.lap_lich_nlogn(v)])(an.CONG_VIEC_MAU)',
    'xau_con_chung': 'an.xau_con_chung_dai_nhat("GeeksforGeeks", "GeeksQuiz")',
    'cache': '[[c, an.mo_phong_cache("a a d e b b a c f d e a f b e c".split(), 3, c, ("a", "b", "c"))[0]] for c in ("FIFO", "LIFO", "LRU", "LFU", "LFD", "FWF")]',
    'may_ban_ve': 'an.may_ban_ve(13, 50)',
    'tre_han': '(lambda t, d: [[an.giam_tre_han(t, d, c) for c in ("EDF", "SPT", "SLACK")], an.giam_tre_han_vet_can(t, d)])([3, 2, 1, 4, 3, 2], [6, 8, 9, 9, 10, 11])',
    'tim_xau': '[f("abcabdabcabcabdabcabdabd", "abcabd") for f in (an.kmp, an.tim_xau_ngay_tho, an.rabin_karp)]',
    'dao_chu': '[int(an.la_dao_chu("Listen", "Silent")), an.nhom_dao_chu("eat tea tan ate nat bat".split())]',
    'bam': '(lambda k: [an.bang_bam(k, 11), [-1 if v is None else v for v in an.bang_bam(k, 11, "chia", "do_tuyen_tinh")[0]], an.bang_bam(k, 11, "chia", "do_tuyen_tinh")[1], an.bam_xau("hello", 101)])([54, 26, 93, 17, 77, 31, 44, 55, 20, 65])',
    'sap_xep_an': '(lambda a: [an.sap_xep_dem(a)[0], an.sap_xep_thung(a)[0], an.sap_xep_chu_trinh(a), an.sap_xep_chan_le(a), an.sap_xep_nhanh_lomuto(a), an.sap_xep_tron_duoi_len(a)])([29, 25, 3, 49, 9, 37, 21, 43, 3, -4, 18, 0])',
    'phuong_trinh': '(lambda f: ["%.4f %d" % r for r in (an.chia_doi(f, 1, 2), an.day_cung(f, 1, 2), an.newton_raphson(f, 2), an.day_cat(f, 1, 2))])(an.bien_dich_ham("x^3 - x - 2"))',
    'he_tuyen_tinh': '(lambda A, b: [[["%.4f" % v for v in x], k] for gs in (False, True) for x, k in [an.jacobi(A, b, gauss_seidel=gs)]])([[10, -1, 2, 0], [-1, 11, -1, 3], [2, -1, 10, -1], [0, 3, -1, 8]], [6, 25, -11, 15])',
    'truy_hoi': '[an.truy_hoi_tuyen_tinh([1, 1], [0, 1], n) for n in (10, 100, 10**18)]',
    'fft': '[["%.3f %.3f" % (round(z.real, 3) + 0.0, round(z.imag, 3) + 0.0) for z in an.fft([1, 1, 1, 1, 0, 0, 0, 0])], an.nhan_da_thuc_fft([1, 2, 3], [4, 5])]',
    'dtw': '(lambda r: [r[0], [list(p) for p in r[2]]])(an.dtw([1, 2, 3, 5, 5, 5, 6], [1, 1, 2, 2, 3, 5]))',
    'bresenham': '[list(p) for p in an.bresenham(1, 1, 14, 6)]',
    'xoan_oc': 'an.xoan_oc([[r * 5 + c + 1 for c in range(5)] for r in range(4)])',
    'phu_dinh': '(lambda e: [an.phu_dinh_an(7, e), an.phu_dinh_xap_xi_2(e), an.phu_dinh_tham_lam_bac(7, e), an.phu_dinh_toi_uu(7, e)])([(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5), (4, 6), (5, 6)])',
    'da_luong': '(lambda C: [sum(map(sum, C)), C[59][:5], an.sap_xep_tron_da_luong([i * 7919 % 1009 for i in range(1000)])[::100]])(an.nhan_ma_tran_da_luong([[(i * j + i) % 10 for j in range(60)] for i in range(60)], [[(i + 2 * j) % 10 for j in range(60)] for i in range(60)]))',
}
TEN = {"logic": logic, "random": random, "pn": pn, "pp": pp, "an": an, "ch0": ch0, "p0": p0, "ch1": ch1, "ch2": ch2, "ch3": ch3, "ch4": ch4, "ch5": ch5, "ch6": ch6, "ch7": ch7,
       "hang_doi_chuan": hang_doi_chuan}


def phang(x):
    if isinstance(x, (list, tuple)):
        return [t for y in x for t in phang(y)]
    return re.sub(r"\binf\b", "1000000000", re.sub(r"[\[\],]", " ", str(x))).split()


def so_loi(khoa, chay):
    dung = phang(eval(KY_VONG[khoa], dict(TEN)))
    return None if chay.returncode == 0 and phang(chay.stdout) == dung else f"{khoa}: in {chay.stdout[:200]!r}, cần {dung[:40]} {chay.stderr[-300:]}"


def test_du_ngon_ngu_cho_moi_bai():
    assert {f.name for f in THU_MUC.iterdir()} == {f"{k}.{d}" for k in DANH_MUC for d in DUOI[k]}
    assert set(KY_VONG) == {k for k in DANH_MUC if DUOI[k]}


@pytest.mark.parametrize("duoi", LENH)
def test_chay_giong_python(duoi, tmp_path):
    if not shutil.which(LENH[duoi][0]):
        pytest.skip(f"máy không có {LENH[duoi][0]}")

    def thu(khoa):
        tep = tmp_path / khoa
        bien_dich = subprocess.run([*LENH[duoi], str(THU_MUC / f"{khoa}.{duoi}"), "-o", str(tep)], capture_output=True, text=True)
        if bien_dich.returncode or bien_dich.stderr.strip():
            return f"{khoa}: {bien_dich.stderr[:500]}"
        chay = subprocess.run([str(tep)], capture_output=True, text=True, timeout=60)
        tep.unlink()
        return so_loi(khoa, chay)

    with ThreadPoolExecutor(max(2, (os.cpu_count() or 2) - 2)) as ex:
        loi = [x for x in ex.map(thu, [k for k in KY_VONG if duoi in DUOI[k]]) if x]
    assert not loi, "\n".join(loi)


@pytest.mark.parametrize("khoa", [*p0.DANH_MUC, *pn.DANH_MUC])
def test_chuong_trinh_python(khoa):
    chay = subprocess.run([sys.executable, "-I", "-W", "error", str(THU_MUC / f"{khoa}.py"), *DOI_SO.get(khoa, [])], input=VAO.get(khoa, ""), capture_output=True, text=True, timeout=30)
    assert so_loi(khoa, chay) is None
