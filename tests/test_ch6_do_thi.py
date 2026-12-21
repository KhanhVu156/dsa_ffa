import math

import pytest

from thuat_toan.ch6_do_thi import (
    BAN_DO_MAU, CANH_MAU, CANH_TRONG_SO_MAU, a_sao_sach, bellman_ford, bfs, cay_bao_trum_vet_can,
    chu_trinh_euler, co_chu_trinh_vo_huong, danh_sach_ke, danh_sach_sang_ma_tran, dfs, dfs_ngan_xep,
    dijkstra, doc_ban_do, duong_it_canh_nhat, floyd_warshall, hai_chieu, hai_phia, kruskal,
    luong_cuc_dai, ma_tran_ke, ma_tran_sang_danh_sach, prim, sap_xep_topo_dfs, sap_xep_topo_kahn,
    sinh_ban_do_ngau_nhien, thanh_phan_lien_thong, tim_duong_luoi, tplt_manh_kosaraju,
    tplt_manh_tarjan, truy_vet,
)

KE = danh_sach_ke(8, CANH_MAU)
KE_TS = danh_sach_ke(8, CANH_TRONG_SO_MAU)


def test_bieu_dien_chuyen_doi():
    A = ma_tran_ke(8, CANH_MAU)
    assert sum(map(sum, A)) == 2 * len(CANH_MAU)
    assert ma_tran_sang_danh_sach(A) == KE
    assert danh_sach_sang_ma_tran(KE) == A


def test_vi_du_6_1_dfs_bfs():
    assert dfs(KE, 0) == [0, 1, 3, 6, 4, 5, 2, 7]
    assert dfs_ngan_xep(KE, 0)[0] == dfs(KE, 0)
    tt, d, _, _ = bfs(KE, 0)
    assert tt == list(range(8))
    assert d == [0, 1, 1, 2, 2, 2, 3, 3]


def test_vi_du_6_2_dijkstra():
    d, cha, tt = dijkstra(KE_TS, 0)
    assert tt == [(0, 0), (1, 4), (2, 8), (5, 9), (7, 11), (3, 12), (4, 14), (6, 19)]
    assert truy_vet(cha, 0, 6) == [0, 1, 3, 6]
    assert truy_vet(cha, 0, 7) == [0, 2, 5, 7]
    assert bellman_ford(8, hai_chieu(CANH_TRONG_SO_MAU), 0)[0] == d
    assert floyd_warshall(8, hai_chieu(CANH_TRONG_SO_MAU))[0] == d


def test_vi_du_6_3_prim_kruskal():
    tp, cp = prim(KE_TS, 0)
    assert tp == 28
    assert cp == [(0, 1, 4), (0, 2, 8), (2, 5, 1), (5, 7, 2), (7, 3, 4), (3, 4, 2), (3, 6, 7)]
    tk, ck, bo = kruskal(8, CANH_TRONG_SO_MAU)
    assert tk == 28
    assert ck == [(2, 5, 1), (3, 4, 2), (5, 7, 2), (0, 1, 4), (3, 7, 4), (3, 6, 7), (0, 2, 8)]
    assert len(bo) == len(CANH_TRONG_SO_MAU) - 7
    assert cay_bao_trum_vet_can(8, CANH_TRONG_SO_MAU) == 28


def test_tinh_chat_do_thi():
    ke = danh_sach_ke(6, [(0, 1), (1, 2), (3, 4)])
    assert thanh_phan_lien_thong(ke) == [[0, 1, 2], [3, 4], [5]]
    assert not co_chu_trinh_vo_huong(6, [(0, 1), (1, 2), (3, 4)])
    assert co_chu_trinh_vo_huong(3, [(0, 1), (1, 2), (2, 0)])
    assert hai_phia(danh_sach_ke(4, [(0, 1), (1, 2), (2, 3), (3, 0)]))[0]
    assert not hai_phia(danh_sach_ke(3, [(0, 1), (1, 2), (2, 0)]))[0]
    assert duong_it_canh_nhat(KE, 0, 7) == [0, 2, 5, 7]
    assert duong_it_canh_nhat(ke, 0, 5) is None


def test_bellman_ford_chu_trinh_am():
    canh = [(0, 1, 6), (0, 2, 7), (1, 2, 8), (1, 3, 5), (1, 4, -4), (2, 3, -3), (2, 4, 9), (3, 1, -2), (4, 0, 2), (4, 3, 7)]
    d, _, am = bellman_ford(5, canh, 0)
    assert d == [0, 2, 7, 4, -2] and not am
    assert bellman_ford(3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)], 0)[2]
    assert floyd_warshall(5, canh)[0] == d


def test_dijkstra_tu_choi_trong_so_am():
    with pytest.raises(ValueError):
        dijkstra(danh_sach_ke(2, [(0, 1, -1)]), 0)


def test_topo_va_tplt_manh():
    canh = [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)]
    for tt in (sap_xep_topo_dfs(6, canh), sap_xep_topo_kahn(6, canh)):
        vt = {u: i for i, u in enumerate(tt)}
        assert all(vt[u] < vt[v] for u, v in canh)
    with pytest.raises(ValueError):
        sap_xep_topo_kahn(2, [(0, 1), (1, 0)])
    c = [(1, 0), (0, 2), (2, 1), (0, 3), (3, 4)]
    assert tplt_manh_kosaraju(5, c) == tplt_manh_tarjan(5, c) == [[0, 1, 2], [3], [4]]


def test_luong_cuc_dai_clrs():
    canh = [(0, 1, 16), (0, 2, 13), (1, 2, 10), (2, 1, 4), (1, 3, 12), (3, 2, 9), (2, 4, 14), (4, 3, 7), (3, 5, 20), (4, 5, 4)]
    assert luong_cuc_dai(6, canh, 0, 5)[0] == 23


def test_euler():
    canh = [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)]
    ct = chu_trinh_euler(5, canh)
    assert ct[0] == ct[-1] and len(ct) == 7
    assert sorted(tuple(sorted(p)) for p in zip(ct, ct[1:])) == sorted(tuple(sorted(e)) for e in canh)
    with pytest.raises(ValueError):
        chu_trinh_euler(3, [(0, 1), (1, 2)])


def _khong_tuong():
    return [r[0] + r[1:-1].replace("#", ".") + r[-1] if 0 < i < len(BAN_DO_MAU) - 1 else r
            for i, r in enumerate(BAN_DO_MAU)]


def test_bang_6_6_a_sao():
    bd, S, G = doc_ban_do(BAN_DO_MAU)
    assert a_sao_sach(bd, S, G, False) == (18, 114)
    assert a_sao_sach(bd, S, G, True) == (18, 75)
    bd2, S, G = doc_ban_do(_khong_tuong())
    assert a_sao_sach(bd2, S, G, False) == (14, 97)
    assert a_sao_sach(bd2, S, G, True) == (14, 15)


def test_bien_the_a_sao():
    bd, S, G = doc_ban_do(BAN_DO_MAU)
    a = tim_duong_luoi(bd, S, G, "a_sao")
    w = tim_duong_luoi(bd, S, G, "a_sao", alpha=2)
    gr = tim_duong_luoi(bd, S, G, "tham_lam")
    assert a["do_dai"] == 18 and w["do_dai"] >= 18 and gr["do_dai"] >= 18
    assert len(w["da_xet"]) <= len(a["da_xet"])
    tam = tim_duong_luoi(bd, S, G, "a_sao", tam_huong=True)
    assert tam["do_dai"] < 18
    # Địa hình: ô '9' giữa đường làm đường đi vòng qua
    bd3, S, G = doc_ban_do(["S9G", "..."])
    assert tim_duong_luoi(bd3, S, G, "a_sao")["do_dai"] == 4


def test_ban_do_ngau_nhien_a_sao_toi_uu():
    for seed in range(5):
        bd, S, G = sinh_ban_do_ngau_nhien(40, 40, 0.25, seed)
        a = tim_duong_luoi(bd, S, G, "a_sao")
        d = tim_duong_luoi(bd, S, G, "dijkstra")
        assert a["do_dai"] == d["do_dai"]
        assert len(a["da_xet"]) <= len(d["da_xet"])


def test_doc_ban_do_loi():
    with pytest.raises(ValueError):
        doc_ban_do(["S..", ".."])
    with pytest.raises(ValueError):
        doc_ban_do(["...", "..G"])


def test_luong_nguon_trung_dich():
    with pytest.raises(ValueError):
        luong_cuc_dai(3, [(0, 1, 5)], 0, 0)
