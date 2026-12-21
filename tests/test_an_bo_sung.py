import random

import pytest

from thuat_toan.an_bo_sung import (
    CHIEN_LUOC_CACHE, CONG_VIEC_MAU, bang_bam, bang_lps, bien_dich_ham, bresenham, chia_doi,
    day_cat, day_cung, dft_ngay_tho, dtw, fft, giam_tre_han, giam_tre_han_vet_can, ifft, jacobi,
    kmp, la_dao_chu, la_phu_dinh, lap_lich_co_trong_so, lap_lich_nlogn, may_ban_ve, mo_phong_cache,
    newton_raphson, nhan_da_thuc_fft, nhan_da_thuc_ngay_tho, nhan_ma_tran, nhan_ma_tran_da_luong,
    nhom_dao_chu, phu_dinh_an, phu_dinh_toi_uu, phu_dinh_xap_xi_2, rabin_karp, sap_xep_chan_le,
    sap_xep_chu_trinh, sap_xep_dem, sap_xep_lua_chon_khoa, sap_xep_nhanh_lomuto, sap_xep_thung,
    sap_xep_tron_da_luong, sap_xep_tron_duoi_len, tim_xau_ngay_tho, truy_hoi_tuyen_tinh,
    xau_con_chung_dai_nhat, xoan_oc,
)

YEU_CAU = "a a d e b b a c f d e a f b e c".split()


def test_an_14_2_lap_lich():
    best, chon, _ = lap_lich_co_trong_so(CONG_VIEC_MAU)
    assert best == 17 and chon == ["A", "E"]
    rng = random.Random(2)
    for _ in range(100):
        v = []
        for i in range(rng.randint(1, 10)):
            s = rng.randint(0, 20)
            v.append((str(i), s, s + rng.randint(1, 6), rng.randint(1, 20)))
        assert lap_lich_nlogn(v) == lap_lich_co_trong_so(v)[0]


def test_an_14_5_xau_con_chung():
    assert xau_con_chung_dai_nhat("GeeksforGeeks", "GeeksQuiz") == (5, "Geeks")
    assert xau_con_chung_dai_nhat("abc", "xyz") == (0, "")


def test_an_18_1_cache():
    assert mo_phong_cache(YEU_CAU, 3, "FIFO", ("a", "b", "c"))[0] == 13
    assert mo_phong_cache(YEU_CAU, 3, "LFD", ("a", "b", "c"))[0] == 8
    vet = mo_phong_cache(YEU_CAU, 3, "FIFO", ("a", "b", "c"))[1]
    assert "".join(o[0] for _, o, _ in vet) == "aadddd" + "aaaddd" + "fffc"
    # LFD là tối ưu ngoại tuyến
    rng = random.Random(1)
    for _ in range(50):
        yc = [rng.choice("abcdef") for _ in range(30)]
        lfd = mo_phong_cache(yc, 3, "LFD")[0]
        assert all(lfd <= mo_phong_cache(yc, 3, c)[0] for c in CHIEN_LUOC_CACHE)
    with pytest.raises(ValueError):
        mo_phong_cache(YEU_CAU, 3, "XYZ")


def test_an_18_2_may_ban_ve():
    assert may_ban_ve(13, 50) == [20, 10, 5, 2]
    assert may_ban_ve(30, 50) == [20]          # mã giả AN (D > c) sẽ sai ở đây
    with pytest.raises(ValueError):
        may_ban_ve(10, 5)


def test_an_18_4_tre_han():
    t, d = [3, 2, 1, 4, 3, 2], [6, 8, 9, 9, 10, 11]
    assert giam_tre_han(t, d)[0] == giam_tre_han_vet_can(t, d) == 4
    assert giam_tre_han([1, 5], [10, 5], "SPT")[0] == 1 > giam_tre_han([1, 5], [10, 5])[0]
    assert giam_tre_han([1, 5], [3, 5], "SLACK")[0] == 3 > giam_tre_han([1, 5], [3, 5])[0]


def test_an_21_bresenham():
    d = bresenham(1, 1, 14, 6)
    assert d[0] == (1, 1) and d[-1] == (14, 6) and len(d) == 14
    assert bresenham(5, 5, 0, 0) == [(5 - i, 5 - i) for i in range(6)]
    assert all(abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1 for a, b in zip(d, d[1:]))


def test_an_24_da_luong():
    rng = random.Random(0)
    A = [[rng.randint(-3, 3) for _ in range(12)] for _ in range(12)]
    assert nhan_ma_tran_da_luong(A, A, 3) == nhan_ma_tran(A, A)
    a = [rng.randint(0, 100) for _ in range(500)]
    assert sap_xep_tron_da_luong(a) == sorted(a)


def test_an_25_kmp_rabin_karp():
    assert kmp("abcabdabc", "abc")[0] == [0, 6]
    assert bang_lps("AAACAAAA") == [0, 1, 2, 0, 1, 2, 3, 3]
    rng = random.Random(4)
    for _ in range(200):
        t = "".join(rng.choice("ab") for _ in range(rng.randint(0, 40)))
        p = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        dung = [i for i in range(len(t) - len(p) + 1) if t[i:i + len(p)] == p]
        assert kmp(t, p)[0] == tim_xau_ngay_tho(t, p)[0] == rabin_karp(t, p)[0] == dung
        assert kmp(t, p)[1] <= 2 * len(t)


def test_an_49_dao_chu():
    assert la_dao_chu("Listen", "Silent")
    assert la_dao_chu("Dormitory", "dirty room")
    assert not la_dao_chu("abc", "abd")
    assert sorted(map(sorted, nhom_dao_chu("eat tea tan ate nat bat".split()))) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]


def test_an_51_xoan_oc():
    assert xoan_oc([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
    assert xoan_oc([[1, 2, 3, 4]]) == [1, 2, 3, 4]
    assert xoan_oc([[1], [2], [3]]) == [1, 2, 3]
    M = [[i * 5 + j for j in range(5)] for i in range(4)]
    assert sorted(xoan_oc(M)) == list(range(20))


def test_sap_xep_bo_sung():
    rng = random.Random(9)
    for _ in range(100):
        a = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        s = sorted(a)
        assert sap_xep_dem(a)[0] == s
        assert sap_xep_thung(a)[0] == s
        assert sap_xep_chu_trinh(a)[0] == s
        assert sap_xep_chan_le(a)[0] == s
        assert sap_xep_nhanh_lomuto(a)[0] == s
        assert sap_xep_tron_duoi_len(a)[0] == s
    assert sap_xep_chu_trinh([1, 2, 3])[1] == 0     # đã sắp: không ghi lần nào
    assert sap_xep_chu_trinh([2, 1])[1] == 2


def test_an_28_on_dinh():
    ban_ghi = [(1, "a"), (1, "b"), (0, "c")]
    assert sap_xep_lua_chon_khoa(ban_ghi) != sorted(ban_ghi, key=lambda r: r[0])
    assert sap_xep_dem([3, 1, 3, 2])[0] == [1, 2, 3, 3]


def test_an_43_bam():
    o, vc = bang_bam([54, 26, 93, 17, 77, 31, 44, 55, 20], 11)
    assert o[0] == [77, 44, 55] and vc == 3
    o2, _ = bang_bam([54, 26, 93, 17, 77, 31, 44, 55, 20], 11, xu_ly="do_tuyen_tinh")
    assert sorted(x for x in o2 if x is not None) == sorted([54, 26, 93, 17, 77, 31, 44, 55, 20])
    with pytest.raises(ValueError):
        bang_bam(list(range(5)), 3, xu_ly="do_tuyen_tinh")


def test_an_46_phi_tuyen():
    f = bien_dich_ham("x^3 - x - 2")
    for x, _ in (chia_doi(f, 1, 2), day_cung(f, 1, 2), newton_raphson(f, 2), day_cat(f, 1, 2)):
        assert x == pytest.approx(1.5213797, abs=1e-4)
    assert newton_raphson(f, 2)[1] < chia_doi(f, 1, 2)[1]
    assert bien_dich_ham("sin(x) + pi")(0) == pytest.approx(3.14159265)
    for xau in ("__import__('os')", "x.__class__", "open('a')", "x ** 1000", "lambda: 1"):
        with pytest.raises(ValueError):
            bien_dich_ham(xau)
    with pytest.raises(ValueError):
        chia_doi(f, 2, 3)


def test_an_46_tuyen_tinh():
    A = [[10, -1, 2, 0], [-1, 11, -1, 3], [2, -1, 10, -1], [0, 3, -1, 8]]
    b = [6, 25, -11, 15]
    xj, kj = jacobi(A, b)
    xg, kg = jacobi(A, b, gauss_seidel=True)
    for x in (xj, xg):
        assert x == pytest.approx([1, 2, -1, 1], abs=1e-5)
    assert kg < kj


def test_an_52_truy_hoi():
    assert truy_hoi_tuyen_tinh([1, 1], [0, 1], 50, 10 ** 18) == 12586269025
    assert truy_hoi_tuyen_tinh([1, 1, 1], [0, 0, 1], 10) == 81
    assert truy_hoi_tuyen_tinh([2], [1], 10) == 1024
    with pytest.raises(ValueError):
        truy_hoi_tuyen_tinh([1, 1], [0], 5)


def test_an_53_phu_dinh():
    e = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5), (4, 6), (5, 6)]
    assert not la_phu_dinh(e, phu_dinh_an(7, e))     # mã giả AN không cho phủ đỉnh
    toi_uu = phu_dinh_toi_uu(7, e)
    xx = phu_dinh_xap_xi_2(e)
    assert la_phu_dinh(e, toi_uu) and la_phu_dinh(e, xx)
    assert len(toi_uu) == 4 and len(xx) <= 2 * len(toi_uu)


def test_an_54_dtw():
    d, T, duong = dtw([1, 2, 3, 5, 5, 5, 6], [1, 1, 2, 2, 3, 5])
    assert d == 1
    assert duong[0] == (0, 0) and duong[-1] == (6, 5)
    assert dtw([1, 2, 3], [1, 2, 3])[0] == 0


def test_an_55_fft():
    rng = random.Random(3)
    x = [rng.uniform(-1, 1) for _ in range(16)]
    X = fft(x)
    assert max(abs(a - b) for a, b in zip(X, dft_ngay_tho(x))) < 1e-9
    assert max(abs(a - b) for a, b in zip(ifft(X), x)) < 1e-12
    assert nhan_da_thuc_fft([1, 2, 3], [4, 5]) == [4, 13, 22, 15]
    p = [rng.randint(-9, 9) for _ in range(30)]
    q = [rng.randint(-9, 9) for _ in range(17)]
    assert nhan_da_thuc_fft(p, q) == nhan_da_thuc_ngay_tho(p, q)
    with pytest.raises(ValueError):
        fft([1, 2, 3])
