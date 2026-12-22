"""Bản C++ và Rust của mỗi bài phải biên dịch không cảnh báo và in ra đúng kết quả của mã Python."""
import heapq
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

import logic
from thuat_toan import DANH_MUC, an_bo_sung as an, ch1_co_ban as ch1, ch2_sap_xep as ch2, ch3_liet_ke as ch3
from thuat_toan import ch4_mo_hinh as ch4, ch5_cau_truc as ch5, ch6_do_thi as ch6, ch7_cay as ch7

THU_MUC = Path(__file__).parents[1] / "thuat_toan" / "ma_khac"
LENH = {"cpp": ["g++", "-std=c++17", "-O1", "-Wall", "-Wextra", "-pthread"], "rs": ["rustc", "--edition", "2021", "-O"]}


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
TEN = {"logic": logic, "an": an, "ch1": ch1, "ch2": ch2, "ch3": ch3, "ch4": ch4, "ch5": ch5, "ch6": ch6, "ch7": ch7,
       "hang_doi_chuan": hang_doi_chuan}


def phang(x):
    if isinstance(x, (list, tuple)):
        return [t for y in x for t in phang(y)]
    return re.sub(r"\binf\b", "1000000000", re.sub(r"[\[\],]", " ", str(x))).split()


def test_du_hai_ngon_ngu_cho_moi_bai():
    assert {f.name for f in THU_MUC.iterdir()} == {f"{k}.{d}" for k in DANH_MUC for d in LENH}
    assert set(KY_VONG) == set(DANH_MUC)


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
        dung = phang(eval(KY_VONG[khoa], dict(TEN)))
        return None if chay.returncode == 0 and phang(chay.stdout) == dung else f"{khoa}: in {chay.stdout[:200]!r}, cần {dung[:40]}"

    with ThreadPoolExecutor(max(2, (os.cpu_count() or 2) - 2)) as ex:
        loi = [x for x in ex.map(thu, KY_VONG) if x]
    assert not loi, "\n".join(loi)
