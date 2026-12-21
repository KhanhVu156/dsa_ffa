"""Kiểm thử Chương 2, đối chiếu các bảng lần vết trong giáo trình."""
import math
import random

import pytest

from thuat_toan.ch2_sap_xep import (
    DAY_MAU, sap_xep_doi_cho, sap_xep_lua_chon, sap_xep_chen, sap_xep_noi_bot,
    phan_hoach_hoare, sap_xep_nhanh, sap_xep_co_so, sap_xep_co_so_dem, sap_xep_co_so_co_am,
    DAY_TIM_KIEM, tim_tuyen_tinh, tim_nhi_phan, tim_noi_suy, vi_tri_dau_cuoi, dem_nho_hon,
    can_bac_hai_nguyen, da_sap_xep, tron_hai_day, phan_tu_nhieu_nhat_n2,
    phan_tu_nhieu_nhat_sap_xep, hai_phan_tu_tong_s, hai_phan_tu_tong_s_nhi_phan,
    lon_thu_k_lua_chon, lon_thu_k_sap_xep, lon_thu_k_quickselect, sap_xep_sinh_vien,
    SINH_VIEN_HUAN_LUYEN, k_lang_gieng, top_k_lua_chon, top_k_sap_xep,
)

DON_GIAN = [sap_xep_doi_cho, sap_xep_lua_chon, sap_xep_chen, sap_xep_noi_bot]


@pytest.mark.parametrize("ham,so_sanh,doi_cho", [
    (sap_xep_doi_cho, 15, 9), (sap_xep_lua_chon, 15, 5), (sap_xep_chen, 12, 9), (sap_xep_noi_bot, 15, 9),
])
def test_bang_2_5(ham, so_sanh, doi_cho):
    kq = ham(DAY_MAU)
    assert kq["ket_qua"] == [1, 2, 3, 5, 8, 9]
    assert (kq["so_sanh"], kq["doi_cho"]) == (so_sanh, doi_cho)
    assert DAY_MAU == [8, 3, 5, 1, 9, 2]          # không sửa dãy vào


@pytest.mark.parametrize("ham", DON_GIAN + [lambda a: sap_xep_nhanh(a), lambda a: sap_xep_nhanh(a, True)])
def test_sap_xep_ngau_nhien(ham):
    rng = random.Random(5)
    for _ in range(40):
        a = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert ham(a)["ket_qua"] == sorted(a)


@pytest.mark.parametrize("ham", DON_GIAN)
def test_giam_dan_bai_20(ham):
    assert ham([4, 1, 3, 9, 2], giam_dan=True)["ket_qua"] == [9, 4, 3, 2, 1]


def test_chen_va_noi_bot_tot_nhat_bai_16():
    a = list(range(50))
    assert sap_xep_chen(a)["so_sanh"] == 49
    assert sap_xep_noi_bot(a)["so_sanh"] == 49     # dừng sau lượt đầu tiên


def test_on_dinh():
    a = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]

    class K:
        def __init__(s, t): s.t = t
        def __lt__(s, o): return s.t[0] < o.t[0]
        def __gt__(s, o): return s.t[0] > o.t[0]
    for ham in (sap_xep_chen, sap_xep_noi_bot):
        kq = [k.t for k in ham([K(t) for t in a])["ket_qua"]]
        assert kq == [(1, "b"), (1, "d"), (2, "a"), (2, "c")]


def test_phan_hoach_bang_2_6():
    a = [6, 1, 7, 5, 3, 8, 2, 4]
    i, j, chot, tt = phan_hoach_hoare(a, 0, 7)
    assert chot == 5 and (i, j) == (4, 3)
    assert [x[:2] for x in tt] == [(0, 7), (2, 6), (3, 4)]
    assert a == [4, 1, 2, 3, 5, 8, 7, 6]


def test_sap_xep_nhanh_bang_2_7():
    kq = sap_xep_nhanh([6, 1, 7, 5, 3, 8, 2, 4])
    assert [(m, d, c) for m, d, c, _ in kq["vet"]] == [
        (0, (0, 7), 5), (1, (0, 3), 1), (2, (1, 3), 2), (3, (2, 3), 4), (1, (4, 7), 8), (2, (4, 6), 6)]
    # Bài 2.2: chốt đầu đoạn trên dãy đã sắp => độ sâu n - 1
    assert sap_xep_nhanh(list(range(500)), chot_dau=True)["do_sau"] == 499
    assert sap_xep_nhanh(list(range(500)))["do_sau"] <= 10
    assert sap_xep_nhanh([7] * 100)["ket_qua"] == [7] * 100


def test_co_so_vi_du_2_2():
    kq = sap_xep_co_so([329, 457, 657, 839, 436, 720, 355])
    assert [v[2] for v in kq["vet"]] == [
        [720, 355, 436, 457, 657, 329, 839],
        [720, 329, 436, 839, 355, 457, 657],
        [329, 355, 436, 457, 657, 720, 839]]
    assert kq["vet"][0][1][7] == [457, 657]
    a = [170, 45, 75, 90, 802, 24, 2, 66]          # Bài 13
    assert sap_xep_co_so(a)["ket_qua"] == sap_xep_co_so_dem(a) == sorted(a)
    with pytest.raises(ValueError):
        sap_xep_co_so([3, -1])
    b = [5, -3, 0, -100, 42, -7, 7]                # Bài 30
    assert sap_xep_co_so_co_am(b) == sorted(b)


def test_tim_kiem_bang_2_9():
    i, buoc, vet = tim_nhi_phan(DAY_TIM_KIEM, 23)
    assert i == 5 and buoc == 3 and [v[:3] for v in vet] == [(0, 9, 4), (5, 9, 7), (5, 6, 5)]
    i, buoc, vet = tim_nhi_phan(DAY_TIM_KIEM, 7)
    assert i == -1 and [v[:3] for v in vet] == [(0, 9, 4), (0, 3, 1), (2, 3, 2)]
    assert tim_tuyen_tinh(DAY_TIM_KIEM, 91) == (9, 10)
    for x in DAY_TIM_KIEM + [0, 7, 100]:
        dung = DAY_TIM_KIEM.index(x) if x in DAY_TIM_KIEM else -1
        assert tim_nhi_phan(DAY_TIM_KIEM, x)[0] == tim_noi_suy(DAY_TIM_KIEM, x)[0] == dung


def test_noi_suy_vi_du_2_3():
    a = list(range(10, 201, 10))
    assert [tim_noi_suy(a, x)[1] for x in (70, 190, 10)] == [1, 1, 1]
    assert [tim_nhi_phan(a, x)[1] for x in (70, 190, 10)] == [3, 4, 4]
    assert tim_noi_suy([5, 5, 5], 5)[0] == 0
    lech = list(range(1, 100)) + [10 ** 9]
    assert tim_noi_suy(lech, 99)[1] > tim_nhi_phan(lech, 99)[1]


def test_bai_tap_tim_kiem():
    b = [1, 3, 3, 3, 5, 8, 8, 9]
    assert vi_tri_dau_cuoi(b, 3) == (1, 3, 3) and vi_tri_dau_cuoi(b, 4) == (-1, -1, 0)
    assert dem_nho_hon(b, 5) == 4
    assert [can_bac_hai_nguyen(n) for n in (0, 1, 15, 16, 10 ** 12)] == [0, 1, 3, 4, 10 ** 6]
    assert da_sap_xep(b) and not da_sap_xep([2, 1])
    assert tron_hai_day([1, 4, 9], [2, 3, 10, 15]) == [1, 2, 3, 4, 9, 10, 15]
    a = [5, 3, 8, 3, 1, 9, 3, 8]
    assert phan_tu_nhieu_nhat_n2(a) == phan_tu_nhieu_nhat_sap_xep(a) == (3, 3)
    assert sum(hai_phan_tu_tong_s(a, 11)) == 11 and sum(hai_phan_tu_tong_s_nhi_phan(a, 11)) == 11
    assert hai_phan_tu_tong_s(a, 100) is None and hai_phan_tu_tong_s_nhi_phan(a, 100) is None
    rng = random.Random(2)
    for _ in range(30):
        c = [rng.randint(0, 50) for _ in range(rng.randint(1, 20))]
        K = rng.randint(1, len(c))
        assert lon_thu_k_lua_chon(c, K) == lon_thu_k_sap_xep(c, K) == lon_thu_k_quickselect(c, K)


def test_sinh_vien_bai_27():
    ds = [("1", "Chi", 8), ("2", "An", 9), ("3", "An", 8), ("4", "Binh", 8)]
    assert [s[0] for s in sap_xep_sinh_vien(ds)] == ["2", "3", "4", "1"]


def test_knn_bang_2_12():
    for k in (1, 3, 5):
        assert k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (14, 800), k)[0] == "đạt"
    assert k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (14, 800), 3, chuan_hoa=None)[0] == "chưa đạt"
    _, xh = k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (14, 800), 3)
    assert [i for i, _, _ in xh] == [8, 4, 5, 3, 2, 1, 6, 7]
    assert [round(d, 4) for _, _, d in xh[:3]] == [0.1935, 0.4803, 0.5849]
    _, tho = k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (14, 800), 3, chuan_hoa=None)
    assert [i for i, _, _ in tho] == [8, 3, 2, 1, 4, 5, 7, 6]
    assert round(tho[0][2], 3) == 100.045
    assert k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (14, 800), 3, chuan_hoa="z")[0] in ("đạt", "chưa đạt")
    assert k_lang_gieng(SINH_VIEN_HUAN_LUYEN, (14, 800), 7, trong_so=True)[0] == "đạt"


def test_top_k_2_7_4():
    rng = random.Random(1)
    d = [rng.randint(0, 10 ** 6) for _ in range(100000)]
    top, ss = top_k_lua_chon(d, 5)
    assert ss == 499985 and top == top_k_sap_xep(d, 5)
