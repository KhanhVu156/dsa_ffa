"""Kiểm thử Chương 4, đối chiếu các ví dụ 4.1–4.11 của giáo trình."""
import itertools
import math
import random

import pytest

from thuat_toan.ch4_mo_hinh import (
    sap_xep_tron, dem_nghich_the, min_max_chia_de_tri, luy_thua_mod, luy_thua_ma_tran,
    fib_ma_tran, MENH_GIA_VN, doi_tien_tham_lam, doi_tien_qhd, HOAT_DONG_MAU, chon_hoat_dong,
    chon_hoat_dong_vet_can, huffman, lis_n2, lis_nlogn, cai_tui_bang, cai_tui_mot_chieu,
    chia_hai_phan, lcs, LUOI_MAU, duong_di_luoi, nhan_day_ma_tran, khoang_cach_chinh_sua,
    MO_HINH_2_TU, kiem_tra_mo_hinh, giai_ma_tham_lam, giai_ma_chum, liet_ke_cau, viterbi,
    viterbi_vet_can, huan_luyen_hmm, KHO_GAN_NHAN,
)
from thuat_toan.ch1_co_ban import fib_lap


def test_sap_xep_tron():
    rng = random.Random(4)
    for _ in range(100):
        a = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        kq = sap_xep_tron(a)
        assert kq["ket_qua"] == sorted(a)
        if len(a) > 1:
            assert kq["so_sanh"] <= len(a) * math.log2(len(a)) + len(a)
    # Bài 17: phép trộn cuối cùng
    kq = sap_xep_tron([38, 27, 43, 3, 9, 82, 10])
    assert kq["vet"][-1] == ([3, 27, 38, 43], [9, 10, 82], [3, 9, 10, 27, 38, 43, 82])
    # Ví dụ 4.1: cỡ 8 687 phép so sánh với n = 1000 (dãy ngẫu nhiên), luôn < n log n = 9 966
    a = [rng.random() for _ in range(1000)]
    assert 8000 < sap_xep_tron(a)["so_sanh"] < 9966


def test_tron_on_dinh():
    a = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]

    class K:
        def __init__(s, t): s.t = t
        def __le__(s, o): return s.t[0] <= o.t[0]
    assert [k.t[1] for k in sap_xep_tron([K(t) for t in a])["ket_qua"]] == ["b", "d", "a", "c"]


def test_nghich_the_bai_27():
    rng = random.Random(1)
    for _ in range(30):
        a = [rng.randint(0, 9) for _ in range(rng.randint(0, 25))]
        assert dem_nghich_the(a) == sum(1 for i, j in itertools.combinations(range(len(a)), 2) if a[i] > a[j])


@pytest.mark.parametrize("n", [2, 4, 8, 16, 64])
def test_min_max_bai_18(n):
    a = random.Random(n).sample(range(1000), n)
    nho, lon, ss = min_max_chia_de_tri(a)
    assert (nho, lon) == (min(a), max(a)) and ss == 3 * n // 2 - 2


def test_luy_thua_vi_du_4_2_bai_19():
    assert luy_thua_mod(3, 45, 10 ** 9 + 7)[:2] == (644897553, 6)
    assert luy_thua_mod(7, 100, 13)[0] == pow(7, 100, 13) == 9
    assert luy_thua_mod(5, 0, 1)[0] == 0


def test_fib_ma_tran_bai_28():
    assert [fib_ma_tran(n) for n in range(1, 30)] == [fib_lap(n) for n in range(1, 30)]
    assert fib_ma_tran(0) == 0 and fib_ma_tran(1000, 10 ** 9 + 7) == fib_lap(1000) % (10 ** 9 + 7)
    assert luy_thua_ma_tran([[2, 0], [0, 3]], 5) == [[32, 0], [0, 243]]


def test_doi_tien_vi_du_4_3_4_4_bai_20():
    tl, du = doi_tien_tham_lam(MENH_GIA_VN, 386000)
    assert du == 0 and sum(tl.values()) == 7
    assert sum(doi_tien_qhd(MENH_GIA_VN, 386000).values()) == 7
    assert sum(doi_tien_tham_lam([1, 3, 4], 6)[0].values()) == 3
    assert doi_tien_qhd([1, 3, 4], 6) == {3: 2}
    assert sum(doi_tien_tham_lam([1, 5, 6, 9], 11)[0].values()) == 3
    assert sum(doi_tien_qhd([1, 5, 6, 9], 11).values()) == 2
    assert doi_tien_qhd([4, 6], 7) is None


def test_doi_tien_bai_30():
    """QHĐ không bao giờ tệ hơn tham lam và có bộ mệnh giá làm tham lam sai."""
    rng = random.Random(7)
    so_bo_sai = 0
    for _ in range(100):
        mg = sorted({1} | {rng.randint(2, 30) for _ in range(3)})
        S = rng.randint(1, 100)
        tl = sum(doi_tien_tham_lam(mg, S)[0].values())
        qhd = sum(doi_tien_qhd(mg, S).values())
        assert qhd <= tl
        so_bo_sai += qhd < tl
    assert so_bo_sai > 0


def test_chon_hoat_dong_vi_du_4_5():
    assert chon_hoat_dong(HOAT_DONG_MAU) == [(1, 4), (5, 7), (8, 11), (12, 16)]
    assert chon_hoat_dong_vet_can(HOAT_DONG_MAU) == 4
    # Bài 4.2: phản ví dụ cho các tiêu chí sai
    assert len(chon_hoat_dong([(0, 10), (1, 2), (3, 4)], "bat_dau")) == 1
    assert len(chon_hoat_dong([(0, 5), (4, 7), (6, 11)], "ngan_nhat")) == 1
    rng = random.Random(2)
    for _ in range(40):
        hd = [(s, s + rng.randint(1, 6)) for s in (rng.randint(0, 20) for _ in range(rng.randint(1, 10)))]
        assert len(chon_hoat_dong(hd)) == chon_hoat_dong_vet_can(hd)


def test_huffman_bai_38():
    ma, bit, goc = huffman("aaaabbc")
    assert bit == 10 and len(ma["a"]) == 1
    ma, bit, _ = huffman("xin chào thế giới")
    ma_hoa = "".join(ma[c] for c in "xin chào thế giới")
    assert len(ma_hoa) == bit
    assert all(not b.startswith(a) for a, b in itertools.permutations(ma.values(), 2))   # mã tiền tố


def test_lis_vi_du_4_7_bai_21_33():
    d, day, f = lis_n2([3, 10, 2, 1, 20, 4, 6, 21, 8])
    assert d == 4 and f == [1, 2, 1, 1, 3, 2, 3, 4, 4] and day == [3, 10, 20, 21]
    assert lis_n2([5, 2, 8, 6, 3, 6, 9, 7])[0] == 4
    rng = random.Random(3)
    for _ in range(50):
        a = [rng.randint(0, 20) for _ in range(rng.randint(0, 12))]
        d, day, _ = lis_n2(a)
        assert d == lis_nlogn(a)
        assert all(x < y for x, y in zip(day, day[1:])) and len(day) == d


def test_cai_tui_vi_du_4_8_bai_22():
    v, chon, f = cai_tui_bang(10, [(5, 10), (4, 40), (6, 30), (3, 50)])
    assert v == 90 and chon == [2, 4]
    assert f[2] == [0, 0, 0, 0, 40, 40, 40, 40, 40, 50, 50]
    assert f[3] == [0, 0, 0, 0, 40, 40, 40, 40, 40, 50, 70]
    assert f[4] == [0, 0, 0, 50, 50, 50, 50, 90, 90, 90, 90]
    assert cai_tui_bang(8, [(3, 4), (4, 5), (5, 6)])[:2] == (10, [1, 3])
    assert cai_tui_mot_chieu(10, [(5, 10), (4, 40), (6, 30), (3, 50)]) == 90


def test_chia_hai_bai_37():
    d, p1, p2 = chia_hai_phan([3, 1, 4, 2, 2, 1])
    assert d == 1 and sorted(p1 + p2) == [1, 1, 2, 2, 3, 4]
    assert chia_hai_phan([10, 1])[0] == 9


def test_lcs_vi_du_4_9_bai_23():
    d, s, f = lcs("ABCBDAB", "BDCABA")
    assert d == 4 and s == "BCBA"
    assert f[1][1:] == [0, 0, 0, 1, 1, 1] and f[5][1:] == [1, 2, 2, 2, 3, 3]
    assert lcs("AGGTAB", "GXTXAYB")[:2] == (4, "GTAB")


def test_luoi_hinh_4_4():
    v, duong, f = duong_di_luoi(LUOI_MAU)
    assert f == [[1, 4, 5, 7], [2, 7, 6, 9], [6, 8, 7, 8], [8, 9, 11, 9]]
    assert v == 9
    assert sum(LUOI_MAU[i][j] for i, j in duong) == 9


def test_nhan_day_ma_tran_bai_34():
    assert nhan_day_ma_tran([10, 30, 5, 60]) == (4500, "((A1 × A2) × A3)")
    assert nhan_day_ma_tran([40, 20, 30, 10, 30])[0] == 26000
    assert nhan_day_ma_tran([5, 7])[0] == 0


def test_edit_distance_bai_35():
    assert khoang_cach_chinh_sua("kitten", "sitting")[0] == 3
    assert khoang_cach_chinh_sua("", "abc")[0] == 3
    d, ops, _ = khoang_cach_chinh_sua("sunday", "saturday")
    assert d == 3 and len(ops) == 3


def test_giai_ma_bang_4_3_vi_du_4_10():
    assert kiem_tra_mo_hinh(MO_HINH_2_TU)
    c, d = giai_ma_tham_lam(MO_HINH_2_TU, "tôi", 2)
    assert c == ["tôi", "ăn", "cơm"] and abs(d - 0.231) < 1e-12
    ds = liet_ke_cau(MO_HINH_2_TU, "tôi", 2)
    assert [" ".join(c) for c, _ in ds] == ["tôi đi học", "tôi ăn cơm", "tôi ăn sáng", "tôi ăn tối", "tôi đi làm", "tôi đi chơi"]
    assert [round(d, 4) for _, d in ds] == [0.252, 0.231, 0.1815, 0.1375, 0.108, 0.09]
    assert giai_ma_chum(MO_HINH_2_TU, "tôi", 2, 1)[0] == ["tôi", "ăn", "cơm"]
    for k in (2, 3):
        c, d = giai_ma_chum(MO_HINH_2_TU, "tôi", 2, k)
        assert c == ["tôi", "đi", "học"] and abs(d - 0.252) < 1e-12
    assert giai_ma_chum(MO_HINH_2_TU, "tôi", 2, 3, chuan_hoa_do_dai=True)[0] == ["tôi", "đi", "học"]


def test_viterbi_vi_du_4_11():
    day, xs, f, tu = viterbi(["tôi", "ăn", "cơm"])
    assert day == ["N", "V", "N"] and abs(xs - 0.02352) < 1e-12
    assert abs(f[1]["N"] - 0.0042) < 1e-12 and abs(f[1]["V"] - 0.098) < 1e-12
    assert abs(f[2]["V"] - 0.000784) < 1e-12
    assert tu[1] == {"N": "N", "V": "N"} and tu[2] == {"N": "V", "V": "V"}
    vc = viterbi_vet_can(["tôi", "ăn", "cơm"])
    assert len(vc) == 8 and vc[0][0] == day and abs(vc[0][1] - xs) < 1e-12


def test_viterbi_log_bai_42():
    cau = (["tôi", "ăn", "cơm"] * 200)
    day_tt, xs, _, _ = viterbi(cau)
    day_log, lxs, _, _ = viterbi(cau, log=True)
    assert xs == 0.0                                    # tràn dưới
    assert lxs > -math.inf and day_log[:3] == ["N", "V", "N"]
    ngan = ["tôi", "ăn", "cơm", "tôi"]
    assert viterbi(ngan)[0] == viterbi(ngan, log=True)[0]


def test_hmm_bai_43():
    pi, A, B = huan_luyen_hmm(KHO_GAN_NHAN)
    assert abs(sum(pi.values()) - 1) < 1e-9 and all(abs(sum(r.values()) - 1) < 1e-9 for r in A.values())
    assert pi["N"] > pi["V"] and A["N"]["V"] > A["N"]["N"]
    assert viterbi("mẹ đọc sách".split(), pi, A, B)[0] == ["N", "V", "N"]
