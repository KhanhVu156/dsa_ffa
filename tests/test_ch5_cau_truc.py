"""Kiểm thử Chương 5, đối chiếu các ví dụ 5.1–5.5 của giáo trình."""
import random
from collections import deque

import pytest

from thuat_toan.ch5_cau_truc import (
    Nut, DanhSachLienKet, co_chu_trinh, tron_danh_sach, DanhSachKep, thuc_hien_lenh_danh_sach,
    kiem_tra_ngoac, trung_to_sang_hau_to, tinh_hau_to, duyet_cay_khu_de_quy, doi_xung_ngan_xep,
    MinStack, HangDoiHaiNganXep, soan_thao_hoan_tac, phan_tu_lon_hon_ke_tiep, HangDoiVong,
    vet_hang_doi_vong, Deque, max_cua_so_truot, josephus, BoNhoPhatLai, lay_mau_uu_tien,
    mo_phong_hang_doi,
)


def test_dao_nguoc_vi_du_5_1():
    ds = DanhSachLienKet([10, 20, 30])
    ds.dao_nguoc()
    assert ds.danh_sach() == [30, 20, 10] and ds.cuoi.gia_tri == 10
    ds.them_cuoi(5)
    assert ds.danh_sach() == [30, 20, 10, 5]
    rong = DanhSachLienKet()
    rong.dao_nguoc()
    assert rong.danh_sach() == []


def test_bai_13():
    vet = thuc_hien_lenh_danh_sach(["cuoi 5", "cuoi 9", "dau 2", "xoa 9", "cuoi 7", "dao"])
    assert [v[1] for v in vet] == ["5", "5 → 9", "2 → 5 → 9", "2 → 5", "2 → 5 → 7", "7 → 5 → 2"]
    with pytest.raises(ValueError):
        thuc_hien_lenh_danh_sach(["xoa 1"])


def test_danh_sach_ngau_nhien():
    """So với list Python trên dãy thao tác ngẫu nhiên."""
    rng = random.Random(0)
    ds, mau = DanhSachLienKet(), []
    for _ in range(2000):
        t = rng.randrange(4)
        x = rng.randint(0, 9)
        if t == 0:
            ds.them_dau(x); mau.insert(0, x)
        elif t == 1:
            ds.them_cuoi(x); mau.append(x)
        elif t == 2:
            assert ds.xoa(x) == (x in mau)
            if x in mau:
                mau.remove(x)
        else:
            ds.dao_nguoc(); mau.reverse()
        assert ds.danh_sach() == mau and ds.so_nut == ds.dem_duyet() == len(mau)
        assert (ds.cuoi.gia_tri if ds.cuoi else None) == (mau[-1] if mau else None)


def test_nut_giua_chu_trinh_tron():
    assert DanhSachLienKet([1, 2, 3, 4, 5]).nut_giua().gia_tri == 3
    assert DanhSachLienKet([1, 2, 3, 4]).nut_giua().gia_tri == 3
    ds = DanhSachLienKet([1, 2, 3, 4])
    assert not co_chu_trinh(ds.dau)
    ds.cuoi.tiep = ds.dau.tiep
    assert co_chu_trinh(ds.dau)
    a, b = DanhSachLienKet([1, 4, 9]), DanhSachLienKet([2, 3, 10, 11])
    nut_cu = {id(n) for n in (a.dau, a.dau.tiep, b.dau)}
    kq = tron_danh_sach(a, b)
    assert kq.danh_sach() == [1, 2, 3, 4, 9, 10, 11] and kq.cuoi.gia_tri == 11
    assert id(kq.dau) in nut_cu                        # dùng lại nút cũ


def test_danh_sach_kep():
    ds = DanhSachKep([1, 2, 3])
    n0 = ds.them_dau(0)
    giua = ds.dau.tiep.tiep
    ds.xoa_nut(giua)
    assert ds.xuoi() == [0, 1, 3] and ds.nguoc() == [3, 1, 0]
    ds.xoa_nut(n0); ds.xoa_nut(ds.cuoi)
    assert ds.xuoi() == ds.nguoc() == [1]


@pytest.mark.parametrize("s,dung", [
    ("(a+[b*c])-{d/e}", True), ("(a+[b)*c]", False), ("((()))", True), ("(()", False), ("", True), ("a+b", True),
    ("{[(a+b)*c]-[d/(e-f)]}", True), ("())", False),
])
def test_ngoac_vi_du_5_2(s, dung):
    assert kiem_tra_ngoac(s) is dung


@pytest.mark.parametrize("trung_to,hau_to,gia_tri", [
    ("3 + 4 * 2 - ( 1 + 1 )", "3 4 2 * + 1 1 + -", 9),
    ("( 2 + 3 ) * ( 4 - 1 )", "2 3 + 4 1 - *", 15),
    ("5 * ( 6 + 2 ) - 12 / 4", "5 6 2 + * 12 4 / -", 37),
    ("2 ^ 3 ^ 2", "2 3 2 ^ ^", 512),
    ("10 - 4 - 3", "10 4 - 3 -", 3),
    ("(1-8)/2", "1 8 - 2 /", -3),                      # cắt về 0 như C++
])
def test_bieu_thuc_vi_du_5_3(trung_to, hau_to, gia_tri):
    assert trung_to_sang_hau_to(trung_to) == hau_to
    assert tinh_hau_to(hau_to) == gia_tri


@pytest.mark.parametrize("sai", ["(1+2", "1+2)", "1 2", "+1", "1+", "1/0", "2*(", "a+1", "()"])
def test_bieu_thuc_sai_bai_29(sai):
    with pytest.raises(ValueError):
        tinh_hau_to(trung_to_sang_hau_to(sai))


def test_ngan_xep_ung_dung():
    assert duyet_cay_khu_de_quy({1: [2, 3], 2: [4, 5], 3: [6]}, 1) == [1, 2, 4, 5, 3, 6]
    assert doi_xung_ngan_xep("Able was I ere I saw Elba") and not doi_xung_ngan_xep("abca")
    ms = MinStack()
    for v in [5, 3, 7, 2, 8]:
        ms.push(v)
    assert ms.min() == 2
    ms.pop(); ms.pop()
    assert ms.min() == 3
    assert phan_tu_lon_hon_ke_tiep([4, 5, 2, 25]) == [5, 25, 25, -1]
    assert phan_tu_lon_hon_ke_tiep([13, 7, 6, 12]) == [-1, 12, 12, -1]


def test_hang_doi_hai_ngan_xep_ngau_nhien():
    rng = random.Random(1)
    q, mau = HangDoiHaiNganXep(), deque()
    for _ in range(3000):
        if rng.random() < 0.6:
            x = rng.randint(0, 100); q.them(x); mau.append(x)
        else:
            assert q.lay() == (mau.popleft() if mau else None)
        assert len(q) == len(mau)


def test_hoan_tac_bai_28():
    vet = soan_thao_hoan_tac(["go xin", "go  chào", "undo", "redo", "xoa 3", "undo", "undo", "redo"])
    assert [v for _, v in vet] == ["xin", "xin chào", "xin", "xin chào", "xin c", "xin chào", "xin", "xin chào"]


def test_hang_doi_vong_vi_du_5_4():
    vet = vet_hang_doi_vong(5, ["them 1", "them 2", "them 3", "them 4", "them 5", "them 6", "lay", "them 6"])
    assert vet[4][1:4] == ([1, 2, 3, 4, 5], 0, 5)
    assert vet[5][4] == "bị từ chối, hàng đầy"
    assert vet[6][1:5] == ([1, 2, 3, 4, 5], 1, 4, "trả về 1")
    assert vet[7][1:4] == ([6, 2, 3, 4, 5], 1, 5)
    q = HangDoiVong(5)
    for v in [1, 2, 3, 4, 5]:
        q.them(v)
    q.lay(); q.them(6)
    assert q.noi_dung() == [2, 3, 4, 5, 6]


def test_hang_doi_vong_bai_17():
    vet = vet_hang_doi_vong(4, ["them 1", "them 2", "lay", "them 3", "them 4", "them 5", "lay", "them 6"])
    assert [(a, d, s) for _, a, d, s, _ in vet][-1] == ([5, 6, 3, 4], 2, 4)


def test_deque_ngau_nhien_bai_31():
    rng = random.Random(2)
    d, mau = Deque(8), deque()
    for _ in range(3000):
        t = rng.randrange(4)
        x = rng.randint(0, 50)
        if t == 0:
            assert d.them_dau(x) == (len(mau) < 8)
            if len(mau) < 8:
                mau.appendleft(x)
        elif t == 1:
            assert d.them_cuoi(x) == (len(mau) < 8)
            if len(mau) < 8:
                mau.append(x)
        elif t == 2:
            assert d.lay_dau() == (mau.popleft() if mau else None)
        else:
            assert d.lay_cuoi() == (mau.pop() if mau else None)


def test_cua_so_truot_bai_32():
    assert max_cua_so_truot([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
    rng = random.Random(3)
    for _ in range(30):
        a = [rng.randint(-9, 9) for _ in range(rng.randint(1, 20))]
        k = rng.randint(1, len(a))
        assert max_cua_so_truot(a, k) == [max(a[i:i + k]) for i in range(len(a) - k + 1)]


def test_josephus_bai_27():
    assert josephus(7, 3) == ([3, 6, 2, 7, 5, 1], 4)
    assert josephus(1, 5) == ([], 1)
    assert josephus(41, 3)[1] == 31


def test_bo_nho_phat_lai_vi_du_5_5_bai_18():
    bn = BoNhoPhatLai(5, seed=0)
    for i in range(1, 9):
        bn.them(i)
    assert bn.a == [6, 7, 8, 4, 5] and bn.vt == 3 and bn.so == 5
    assert bn.theo_thoi_gian() == [4, 5, 6, 7, 8]
    assert set(bn.lay_mau(3)) <= {4, 5, 6, 7, 8} and bn.du_de_hoc(5) and not bn.du_de_hoc(6)
    bn4 = BoNhoPhatLai(4)
    for i in range(1, 12):
        bn4.them(i)
    assert bn4.a == [9, 10, 11, 8] and bn4.vt == 3 and set(bn4.theo_thoi_gian()) == {8, 9, 10, 11}


def test_lay_mau_uu_tien_bai_36():
    mau = lay_mau_uu_tien([1, 0, 3], 4000, seed=1)
    assert 1 not in mau
    assert 0.2 < mau.count(0) / 4000 < 0.3


def test_mo_phong_bai_38():
    cho = [mo_phong_hang_doi(m, 2000) for m in range(1, 6)]
    assert cho[0] > cho[2] > cho[4] >= 0
