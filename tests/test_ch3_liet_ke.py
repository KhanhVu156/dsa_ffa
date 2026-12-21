"""Kiểm thử các thuật toán bổ sung, đối chiếu với số liệu in trong giáo trình
(Chương 3) và với thư viện chuẩn / công thức đếm."""
import itertools
import math

import pytest

from thuat_toan.ch3_liet_ke import (
    sinh_xau_nhi_phan, liet_ke_nhi_phan_de_quy, to_hop_ke_tiep, sinh_to_hop,
    hoan_vi_ke_tiep, sinh_hoan_vi, sinh_chinh_hop_lap, thap_ha_noi, luy_thua_nhanh,
    n_quan_hau, n_quan_hau_vet_can, tap_con_tong_s, phan_tich_so, day_ngoac_dung,
    nguoi_du_lich, tsp_quy_hoach_dong, MA_TRAN_TSP_MAU, cai_tui_nhanh_can,
    cai_tui_quy_hoach_dong, giai_sudoku, kiem_tra_de_sudoku, DE_SUDOKU_MAU,
    tam_giac_pascal, so_catalan,
    ma_di_tuan, n_quan_hau_csp, to_mau_do_thi, xep_lich_thi, giai_sudoku_nang_cao,
    tao_de_sudoku, do_hieu_qua_sudoku, NUOC_MA,
)


# ---------------------------------------------------------------- Sinh kế tiếp
def test_xau_nhi_phan_vi_du_3_1():
    kq = sinh_xau_nhi_phan(4)
    assert len(kq) == 16
    assert kq[0] == [0, 0, 0, 0] and kq[-1] == [1, 1, 1, 1]
    assert kq == [list(t) for t in itertools.product((0, 1), repeat=4)]
    assert kq == liet_ke_nhi_phan_de_quy(4)
    assert sinh_xau_nhi_phan(0) == [[]]


def test_to_hop_vi_du_3_2_va_bai_14():
    kq = sinh_to_hop(5, 3)
    assert kq == [list(t) for t in itertools.combinations(range(1, 6), 3)]
    assert len(sinh_to_hop(20, 10)) == 184756          # Bài 3.1
    # Bài 14: ba tổ hợp kế tiếp của (2,4,6), n=7
    x, ba_tiep = [2, 4, 6], []
    for _ in range(3):
        x = to_hop_ke_tiep(x, 7)
        ba_tiep.append(x)
    assert ba_tiep == [[2, 4, 7], [2, 5, 6], [2, 5, 7]]
    assert sinh_to_hop(3, 0) == [[]] and sinh_to_hop(3, 4) == []


def test_hoan_vi_hinh_3_2_va_bai_15():
    assert hoan_vi_ke_tiep([1, 3, 5, 4, 2]) == [1, 4, 2, 3, 5]
    assert hoan_vi_ke_tiep([3, 2, 1]) is None
    assert sinh_hoan_vi(5) == [list(p) for p in itertools.permutations(range(1, 6))]
    assert len(sinh_hoan_vi(8)) == 40320                # Bài 3.1
    x, ba_tiep = [2, 5, 4, 3, 1], []
    for _ in range(3):
        x = hoan_vi_ke_tiep(x)
        ba_tiep.append(x)
    assert ba_tiep == [[3, 1, 2, 4, 5], [3, 1, 2, 5, 4], [3, 1, 4, 2, 5]]


def test_chinh_hop_lap():
    kq = sinh_chinh_hop_lap(3, 2)
    assert len(kq) == 9
    assert kq == [list(t) for t in itertools.product(range(1, 4), repeat=2)]
    assert sinh_chinh_hop_lap(4, 0) == [[]]
    assert sinh_chinh_hop_lap(0, 2) == []


# ---------------------------------------------------------------- Đệ quy
def test_thap_ha_noi_vi_du_3_3():
    assert thap_ha_noi(3) == [(1, 'A', 'C'), (2, 'A', 'B'), (1, 'C', 'B'), (3, 'A', 'C'),
                              (1, 'B', 'A'), (2, 'B', 'C'), (1, 'A', 'C')]
    assert len(thap_ha_noi(10)) == 1023
    assert thap_ha_noi(0) == []


def test_thap_ha_noi_hop_le():
    """Mô phỏng lại các nước đi: không bao giờ đặt đĩa lớn lên đĩa nhỏ."""
    n = 6
    coc = {'A': list(range(n, 0, -1)), 'B': [], 'C': []}
    for d, a, c in thap_ha_noi(n):
        assert coc[a][-1] == d
        assert not coc[c] or coc[c][-1] > d
        coc[c].append(coc[a].pop())
    assert coc['C'] == list(range(n, 0, -1))


@pytest.mark.parametrize("a,n", [(2, 0), (2, 1), (3, 13), (-2, 7), (7, 100)])
def test_luy_thua_nhanh(a, n):
    v, so_nhan = luy_thua_nhanh(a, n)
    assert v == a ** n
    assert so_nhan <= 2 * max(1, n.bit_length())


# ---------------------------------------------------------------- Quay lui
@pytest.mark.parametrize("n,so_loi_giai,so_nut", [
    (4, 2, 17), (5, 10, 54), (6, 4, 153), (7, 40, 552),
    (8, 92, 2057), (9, 352, 8394), (10, 724, 35539),
])
def test_n_quan_hau_bang_3_4(n, so_loi_giai, so_nut):
    kq = n_quan_hau(n)
    assert kq["so_loi_giai"] == so_loi_giai
    assert kq["so_nut"] == so_nut


def test_n_quan_hau_loi_giai_hop_le_va_vet_can():
    kq = n_quan_hau(6)
    for x in kq["loi_giai"]:
        assert sorted(x) == list(range(1, 7))
        for i in range(6):
            for j in range(i + 1, 6):
                assert abs(i - j) != abs(x[i] - x[j])
    assert [2, 4, 1, 3] in n_quan_hau(4)["loi_giai"]       # hình 3.4
    assert n_quan_hau_vet_can(7) == (40, 5040)


def test_tap_con_tong_s():
    kq, _ = tap_con_tong_s(10, 15)
    ky_vong = [list(c) for r in range(11) for c in itertools.combinations(range(1, 11), r)
               if sum(c) == 15]
    assert sorted(kq) == sorted(ky_vong)
    assert tap_con_tong_s(5, 0)[0] == [[]]


def test_phan_tich_so():
    assert phan_tich_so(4) == [[4], [3, 1], [2, 2], [2, 1, 1], [1, 1, 1, 1]]
    # p(n): 1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42
    assert [len(phan_tich_so(n)) for n in range(11)] == [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42]


def test_day_ngoac_dung_catalan():
    assert day_ngoac_dung(3) == ['((()))', '(()())', '(())()', '()(())', '()()()']
    c = so_catalan(10)
    for m in range(9):
        assert len(day_ngoac_dung(m)) == c[m]


# ---------------------------------------------------------------- Nhánh và cận
def test_nguoi_du_lich_bang_3_6():
    thuan = nguoi_du_lich(MA_TRAN_TSP_MAU, dung_can=False)
    can = nguoi_du_lich(MA_TRAN_TSP_MAU, dung_can=True)
    assert thuan["chi_phi"] == can["chi_phi"] == 119
    assert can["hanh_trinh"] == [0, 1, 2, 6, 7, 5, 3, 4, 0]
    assert thuan["so_nut"] == 13700
    assert can["so_nut"] == 499
    # Bài 31: thử thành phố gần trước không làm tăng số nút
    gan = nguoi_du_lich(MA_TRAN_TSP_MAU, uu_tien_gan=True)
    assert gan["chi_phi"] == 119 and gan["so_nut"] <= 499


def test_tsp_quy_hoach_dong_khop_nhanh_can():
    cost, tour = tsp_quy_hoach_dong(MA_TRAN_TSP_MAU)
    assert cost == 119
    assert tour[0] == tour[-1] == 0 and sorted(tour[:-1]) == list(range(8))
    assert sum(MA_TRAN_TSP_MAU[a][b] for a, b in zip(tour, tour[1:])) == 119
    C = [[0, 3, 9, 4], [5, 0, 2, 8], [7, 1, 0, 6], [2, 9, 4, 0]]     # bất đối xứng
    assert tsp_quy_hoach_dong(C)[0] == nguoi_du_lich(C)["chi_phi"]


def test_cai_tui_bai_3_3():
    W, ds = 26, [(12, 24), (7, 13), (11, 23), (8, 15), (9, 16)]
    co = cai_tui_nhanh_can(W, ds, True)
    khong = cai_tui_nhanh_can(W, ds, False)
    assert co["gia_tri"] == khong["gia_tri"] == cai_tui_quy_hoach_dong(W, ds) == 51
    assert sorted(co["chon"]) == sorted([(11, 23), (8, 15), (7, 13)])
    assert co["so_nut"] == 12 and khong["so_nut"] == 44


# ---------------------------------------------------------------- Sudoku
def test_sudoku_bai_33():
    quet = giai_sudoku(DE_SUDOKU_MAU, dung_mrv=False)
    mrv = giai_sudoku(DE_SUDOKU_MAU, dung_mrv=True)
    assert quet["so_loi_goi"] == 4209 and mrv["so_loi_goi"] == 52
    b = mrv["loi_giai"]
    assert b == quet["loi_giai"]
    full = set(range(1, 10))
    for i in range(9):
        assert set(b[i]) == full
        assert {b[r][i] for r in range(9)} == full
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            assert {b[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)} == full
    for r in range(9):
        for c in range(9):
            if DE_SUDOKU_MAU[r][c]:
                assert b[r][c] == DE_SUDOKU_MAU[r][c]
    assert DE_SUDOKU_MAU[0][2] == 0       # đề gốc không bị sửa


def test_sudoku_de_sai():
    de = [list(r) for r in DE_SUDOKU_MAU]
    de[0][2] = 5                            # trùng với số 5 cùng hàng
    assert not kiem_tra_de_sudoku(de)
    assert kiem_tra_de_sudoku([list(r) for r in DE_SUDOKU_MAU])


# ---------------------------------------------------------------- Bài tập vận dụng
def _kiem_tra_hanh_trinh_ma(ban):
    n = len(ban)
    vi_tri = {ban[r][c]: (r, c) for r in range(n) for c in range(n)}
    assert sorted(vi_tri) == list(range(1, n * n + 1))
    for b in range(1, n * n):
        (r1, c1), (r2, c2) = vi_tri[b], vi_tri[b + 1]
        assert (r2 - r1, c2 - c1) in NUOC_MA


def test_ma_di_tuan_bai_27():
    wd = ma_di_tuan(8, warnsdorff=True)
    assert wd["thanh_cong"] and wd["so_nut"] == 64      # Warnsdorff không cần quay lui
    _kiem_tra_hanh_trinh_ma(wd["ban_co"])
    bt = ma_di_tuan(5)
    assert bt["thanh_cong"] and bt["so_nut"] > 25
    _kiem_tra_hanh_trinh_ma(bt["ban_co"])
    assert not ma_di_tuan(4)["thanh_cong"]                # bàn 4x4 không có hành trình
    assert ma_di_tuan(8, gioi_han_nut=1000)["vuot_gioi_han"]


def test_n_quan_hau_csp_bai_37():
    kq = n_quan_hau_csp(8, tim_tat_ca=True)
    assert len(kq["loi_giai"]) == 92
    assert kq["so_nut"] == 2057                           # cùng cây với chương trình chuyên dụng
    fc = n_quan_hau_csp(8, mrv=True, forward_checking=True, tim_tat_ca=True)
    assert len(fc["loi_giai"]) == 92 and fc["so_nut"] < 2057


PETERSEN = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
            (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)]


@pytest.mark.parametrize("mrv,fc", [(False, False), (True, False), (True, True)])
def test_to_mau_bai_28(mrv, fc):
    kq = to_mau_do_thi(10, PETERSEN, 3, mrv=mrv, forward_checking=fc)
    assert kq["mau"] and all(kq["mau"][u] != kq["mau"][v] for u, v in PETERSEN)
    assert to_mau_do_thi(10, PETERSEN, 2, mrv=mrv, forward_checking=fc)["mau"] is None
    k4 = list(itertools.combinations(range(4), 2))
    assert to_mau_do_thi(4, k4, 3, mrv=mrv)["mau"] is None


def test_xep_lich_thi_bai_29():
    dk = {"An": ["Toan", "Ly"], "Binh": ["Ly", "Hoa"], "Chi": ["Toan", "Hoa"], "Dung": ["Van", "Su"]}
    kq = xep_lich_thi(dk)
    assert kq["so_ca"] == 3
    for ds in dk.values():
        assert len({kq["lich"][m] for m in ds}) == len(ds)


@pytest.mark.parametrize("lcv,fc", [(False, False), (True, False), (False, True), (True, True)])
def test_sudoku_lcv_fc_bai_34_35(lcv, fc):
    kq = giai_sudoku_nang_cao(DE_SUDOKU_MAU, lcv=lcv, forward_checking=fc)
    assert kq["loi_giai"] == giai_sudoku(DE_SUDOKU_MAU)["loi_giai"]
    assert kq["so_loi_goi"] <= 4209


def test_tao_de_sudoku_bai_32():
    de, lg = tao_de_sudoku(50, seed=7)
    assert sum(v == 0 for r in de for v in r) == 50
    assert giai_sudoku_nang_cao(de, forward_checking=True, dem_toi_da=2)["so_loi_giai"] == 1
    assert giai_sudoku(de)["loi_giai"] == lg
    assert tao_de_sudoku(50, seed=7) == (de, lg)          # cùng seed, cùng đề


def test_do_hieu_qua_sudoku_bai_36():
    tb = do_hieu_qua_sudoku(3, 50, seed=1)
    assert set(tb) == {"quet", "mrv", "mrv_lcv", "mrv_fc"}
    assert tb["mrv"] < tb["quet"]


# ---------------------------------------------------------------- Công thức đếm
def test_tam_giac_pascal():
    tg = tam_giac_pascal(12)
    for n, hang in enumerate(tg):
        assert hang == [math.comb(n, k) for k in range(n + 1)]


def test_so_catalan():
    c = so_catalan(20)
    assert c[:11] == [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862, 16796]
    assert all(c[n] == math.comb(2 * n, n) // (n + 1) for n in range(21))
