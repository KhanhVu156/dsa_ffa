import random

import pytest

from thuat_toan.ch6_do_thi import CANH_TRONG_SO_MAU, danh_sach_ke, dijkstra
from thuat_toan.ch7_cay import (
    DU_LIEU_DI_CHOI, THU_TU_UU_TIEN, CayFenwick, CayPhanDoan, CoCaro, Dong, Nut, chen_avl,
    chieu_cao, chieu_cao_avl_tang_dan, chieu_cao_bst, dem_la, dem_mot_con, dem_nut, dem_nut_caro,
    dijkstra_dong, do_loi_thong_tin, duyet_giua, duyet_giua_lap, duyet_sau, duyet_sau_lap,
    duyet_theo_muc, duyet_truoc, duyet_truoc_lap, entropy, gini, gini_chia, giong_nhau,
    huffman_dong, in_cay_quyet_dinh, in_thut_dong, khoi_phuc_truoc_giua, la_avl, la_bst,
    la_bst_sai, la_cay_con, la_dong_cuc_dai, lca_bst, lca_tong_quat, lon_nhat, minimax_cay,
    nho_nhat, phan_loai_cay, sap_xep_vun_dong, sinh_du_lieu_so, the_co_ngau_nhien, tim, tong_la,
    tong_nut, tu_mang, xay_bst, xay_cay_quyet_dinh, xay_cay_so, du_doan_so, xoa, xoa_avl,
)

HINH_7_1 = [50, 30, 70, 20, 40, 60, 80]


def test_bang_7_2_ba_cach_duyet():
    g = xay_bst(HINH_7_1)
    assert duyet_truoc(g) == [50, 30, 20, 40, 70, 60, 80]
    assert duyet_giua(g) == [20, 30, 40, 50, 60, 70, 80]
    assert duyet_sau(g) == [20, 40, 30, 60, 80, 70, 50]
    assert duyet_theo_muc(g) == HINH_7_1
    assert (dem_nut(g), chieu_cao(g), dem_la(g)) == (7, 3, 4)
    assert duyet_truoc_lap(g) == duyet_truoc(g)
    assert duyet_giua_lap(g) == duyet_giua(g)
    assert duyet_sau_lap(g) == duyet_sau(g)


def test_bieu_dien_mang_hinh_7_2():
    g = tu_mang([20, 9, 15, 3, 7, 1, 2])
    assert duyet_theo_muc(g) == [20, 9, 15, 3, 7, 1, 2]
    assert g.trai.gt == 9 and g.phai.phai.gt == 2


@pytest.mark.parametrize("v, truong_hop, giua", [
    (20, "nút lá", [30, 40, 50, 60, 70, 80]),
    (30, "hai con", [20, 40, 50, 60, 70, 80]),
    (70, "hai con", [20, 30, 40, 50, 60, 80]),
])
def test_vi_du_7_1_xoa(v, truong_hop, giua):
    nk = []
    g = xoa(xay_bst(HINH_7_1), v, nk)
    assert nk[0].startswith(truong_hop)
    assert duyet_giua(g) == giua
    if v == 30:
        assert g.trai.gt == 40


def test_bai_21_22():
    g = xay_bst([45, 15, 79, 90, 12, 38, 60, 25])
    assert duyet_truoc(g) == [45, 15, 12, 38, 25, 79, 60, 90]
    assert duyet_sau(g) == [12, 25, 38, 15, 60, 90, 79, 45]
    assert chieu_cao(g) == 4
    ca = []
    for v in (12, 15, 45):
        nk = []
        g = xoa(g, v, nk)
        ca.append(nk[0])
    assert ca == ["nút lá", "một con", "hai con, kế vị 60"]
    assert duyet_giua(g) == [25, 38, 60, 79, 90]


def test_tim_va_cuc_tri():
    g = xay_bst(HINH_7_1)
    assert tim(g, 60) == (True, [50, 70, 60])
    assert tim(g, 65) == (False, [50, 70, 60])
    assert nho_nhat(g).gt == 20 and lon_nhat(g).gt == 80


def test_bst_ngau_nhien_2000_kich_ban():
    rng = random.Random(7)
    for _ in range(2000):
        tap = rng.sample(range(1000), rng.randint(1, 30))
        g = xay_bst(tap)
        assert duyet_giua(g) == sorted(tap)
        v = rng.choice(tap)
        g = xoa(g, v)
        assert duyet_giua(g) == sorted(set(tap) - {v})
        assert la_bst(g)


def test_kiem_tra_bst_ca_cay_con():
    # 50 -> trái 30 -> phải 60: hai con trực tiếp đúng nhưng 60 > 50 nằm trong cây con trái
    g = Nut(50, Nut(30, None, Nut(60)), Nut(70))
    assert la_bst_sai(g)
    assert not la_bst(g)


def test_cac_ham_dem():
    g = xay_bst([45, 15, 79, 90, 12, 38, 60, 25])
    assert dem_mot_con(g) == 1          # nút 38 chỉ có con trái 25
    assert tong_nut(g) == 364
    assert tong_la(g) == 12 + 25 + 60 + 90
    assert in_thut_dong(Nut(1, None, Nut(2))) == ["1", "    L: ∅", "    R: 2"]


def test_bai_23_khoi_phuc():
    g = khoi_phuc_truoc_giua([50, 30, 20, 40, 70, 60, 80], [20, 30, 40, 50, 60, 70, 80])
    assert giong_nhau(g, xay_bst(HINH_7_1))
    with pytest.raises(ValueError):
        khoi_phuc_truoc_giua([1, 2], [1, 3])


def test_lca_va_cay_con():
    g = xay_bst(HINH_7_1)
    assert lca_bst(g, 20, 40).gt == 30
    assert lca_bst(g, 20, 80).gt == 50
    assert lca_tong_quat(g, 60, 80).gt == 70
    assert lca_tong_quat(g, 30, 40).gt == 30
    assert la_cay_con(g, xay_bst([70, 60, 80]))
    assert not la_cay_con(g, xay_bst([70, 60]))


def test_bai_24_avl():
    g, nk = None, []
    for x in [10, 20, 30, 40, 50, 25]:
        g = chen_avl(g, x, nk)
    assert g.gt == 30 and g.h == 3
    assert duyet_truoc(g) == [30, 20, 10, 25, 40, 50]
    assert nk[-1].startswith("Phải–Trái")
    assert la_avl(g)


def test_vi_du_7_2_chieu_cao_avl():
    assert [chieu_cao_avl_tang_dan(n) for n in (10, 100, 1000, 10000)] == [4, 7, 10, 14]
    assert chieu_cao_bst(range(1, 101)) == 100


def test_xoa_avl_giu_can_bang():
    rng = random.Random(3)
    g, tap = None, set()
    for x in rng.sample(range(500), 200):
        g = chen_avl(g, x)
        tap.add(x)
    for x in rng.sample(sorted(tap), 150):
        g = xoa_avl(g, x)
        tap.discard(x)
        assert la_avl(g)
    assert duyet_giua(g) == sorted(tap)


def test_vi_du_7_3_dong():
    h = Dong()
    vet = []
    for x in [3, 9, 2, 15, 7, 1, 20]:
        h.them(x)
        vet.append(list(h.a))
    assert vet[3] == [15, 9, 2, 3]
    assert vet[-1] == [20, 9, 15, 3, 7, 1, 2]
    assert [h.lay() for _ in range(7)] == [20, 15, 9, 7, 3, 2, 1]
    assert h.lay() is None


def test_bai_25_dong():
    a = [20, 9, 15, 3, 7, 1, 2]
    assert la_dong_cuc_dai(a)
    h = Dong()
    h.a = list(a)
    h.them(18)
    assert h.a == [20, 18, 15, 9, 7, 1, 2, 3]
    assert h.lay() == 20
    assert h.a == [18, 9, 15, 3, 7, 1, 2]


def test_sap_xep_vun_dong_va_dong_cuc_tieu():
    rng = random.Random(1)
    for _ in range(200):
        a = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        assert sap_xep_vun_dong(a)[0] == sorted(a)
    h = Dong(cuc_dai=False)
    for x in [5, 1, 4, 2]:
        h.them(x)
    assert [h.lay() for _ in range(4)] == [1, 2, 4, 5]


def test_bai_36_dijkstra_dong():
    ke = danh_sach_ke(8, CANH_TRONG_SO_MAU)
    assert dijkstra_dong(ke, 0) == dijkstra(ke, 0)[0]


def test_bai_41_fenwick_phan_doan():
    rng = random.Random(5)
    a = [rng.randint(-20, 20) for _ in range(50)]
    fw, st = CayFenwick(a), CayPhanDoan(a)
    for _ in range(300):
        if rng.random() < 0.4:
            i, x = rng.randrange(50), rng.randint(-20, 20)
            fw.cong(i, x - a[i])
            st.gan(i, x)
            a[i] = x
        else:
            l = rng.randrange(50)
            r = rng.randrange(l, 50)
            assert fw.tong_doan(l, r) == st.tong_doan(l, r) == sum(a[l:r + 1])


def test_bai_42_huffman():
    ma, bit, goc = huffman_dong("aaaabbc")
    assert bit == 10 and goc == 56
    assert len(ma["a"]) == 1
    ma2 = list(ma.values())
    assert not any(x != y and y.startswith(x) for x in ma2 for y in ma2)   # mã tiền tố


def test_vi_du_7_4_gini():
    D = DU_LIEU_DI_CHOI
    assert gini([m["nhãn"] for m in D]) == pytest.approx(0.5)
    assert gini_chia(D, "thời tiết") == pytest.approx(1 / 6)
    assert gini_chia(D, "gió") == pytest.approx(3 / 8)
    assert entropy([m["nhãn"] for m in D]) == pytest.approx(1.0)
    assert do_loi_thong_tin(D, "thời tiết") > do_loi_thong_tin(D, "gió")


def test_bai_26_gini():
    assert gini(["c"] * 5) == 0
    assert gini(["c"] * 3 + ["k"] * 3) == pytest.approx(0.5)
    assert gini(["c"] * 4 + ["k"]) == pytest.approx(0.32)


def test_hinh_7_6_cay_quyet_dinh():
    cay = xay_cay_quyet_dinh(DU_LIEU_DI_CHOI, ["thời tiết", "gió"])
    assert cay[1] == "thời tiết"
    assert in_cay_quyet_dinh(cay) == ["thời tiết = mây → có", "thời tiết = mưa → không", "thời tiết = nắng",
                                      "    gió = mạnh → không", "    gió = nhẹ → có"]
    assert phan_loai_cay(cay, {"thời tiết": "nắng", "gió": "mạnh"}) == "không"
    assert phan_loai_cay(cay, {"thời tiết": "mây", "gió": "nhẹ"}) == "có"
    assert in_cay_quyet_dinh(xay_cay_quyet_dinh(DU_LIEU_DI_CHOI, ["thời tiết", "gió"], "entropy")) == in_cay_quyet_dinh(cay)


def test_cay_so_qua_khop():
    X, y = sinh_du_lieu_so(300, 0, 0.1)
    sau = xay_cay_so(X, y)
    assert sum(du_doan_so(sau, x) == t for x, t in zip(X, y)) == 300   # nhớ thuộc lòng tập huấn luyện
    nong = xay_cay_so(X, y, 1)
    assert nong[0] == "chia" and nong[3][0] == "lá"


def test_bai_28_va_hinh_7_7():
    assert minimax_cay([3, 12, 8, 2, 4, 6, 14, 5, 2], 3) == (3, 3, [4, 5])
    with pytest.raises(ValueError):
        minimax_cay([1, 2, 3], 2)


def test_bang_7_7_ca_ro():
    assert dem_nut_caro("minimax") == (0, 549946)
    assert dem_nut_caro("ab") == (0, 18297)
    v, n = dem_nut_caro("ab", THU_TU_UU_TIEN)
    assert v == 0 and n < 18297
    v, n = dem_nut_caro("ab", bo_nho=True)
    assert v == 0 and n < 18297


def test_ca_ro_100_the_ngau_nhien():
    rng = random.Random(0)
    for _ in range(100):
        b = "".join(the_co_ngau_nhien(rng.randint(1, 5), rng))
        assert dem_nut_caro("minimax", b=b)[0] == dem_nut_caro("ab", b=b)[0]


def test_may_khong_thua():
    g = CoCaro(3)
    b = list("XX  O    ")           # O phải chặn ô 2
    assert g.nuoc_tot_nhat(b, False)[0] == 2
