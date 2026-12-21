"""Kiểm thử danh mục thuật toán (mọi chương) và các route web / API."""
import re

import pytest

from thuat_toan import CHUONG, DANH_MUC, chay_thuat_toan
from thuat_toan.bai_giang import BAI_GIANG, ma_nguon
from thuat_toan.kiem_tra import KIEM_TRA, kiem_tra
from thuat_toan.ma_gia import MA_GIA


@pytest.mark.parametrize("khoa", list(DANH_MUC))
def test_chay_voi_tham_so_mac_dinh(khoa):
    ten, nhom, nguon, tham_so, ham = DANH_MUC[khoa]
    assert ten and nhom and nguon
    kq = chay_thuat_toan(khoa, {t: d for t, _, d in tham_so})
    assert "so_luong" in kq and "cong_thuc" in kq
    assert kq.get("ket_qua") or kq.get("bang") or kq.get("luoi")
    if kq.get("bang"):
        assert all(len(h) == len(kq["bang"]["cot"]) for h in kq["bang"]["hang"])


def test_moi_bai_co_noi_dung_va_ma_nguon():
    assert set(BAI_GIANG) == set(MA_GIA) == set(KIEM_TRA) == set(DANH_MUC)
    assert all(MA_GIA.values())
    for khoa, noi_dung in BAI_GIANG.items():
        assert len(noi_dung) == 3 and all(noi_dung), khoa
        assert "def " in ma_nguon(DANH_MUC[khoa][4]), khoa


@pytest.mark.parametrize("khoa", list(DANH_MUC))
def test_kiem_tra_tinh_dung(khoa):
    for seed in range(3):
        dat, _, kq = kiem_tra(khoa, seed)
        assert dat, kq


def test_kiem_tra_bat_duoc_loi(client, monkeypatch):
    from thuat_toan import ch1_co_ban
    monkeypatch.setattr(ch1_co_ban, "ucln", lambda a, b: (1, 0, []))
    kq = client.get("/api/algorithms/euclid/verify?seed=1").get_json()
    assert kq["all_passed"] is False and kq["seed"] == 1 and "Sai" in kq["results"][0]["msg"]
    assert client.get("/api/algorithms/abc/verify").status_code == 404


def test_chuong_khong_trung_khoa():
    assert sum(len(d) for _, d in CHUONG) == len(DANH_MUC)


def test_tu_choi_tham_so_sai():
    with pytest.raises(ValueError):
        chay_thuat_toan("hoan_vi", {"n": "99"})
    with pytest.raises(ValueError):
        chay_thuat_toan("to_hop", {"n": "5", "k": "abc"})
    with pytest.raises(ValueError):
        chay_thuat_toan("khong_ton_tai", {})


@pytest.fixture(scope="module")
def client():
    from app import app
    return app.test_client()


@pytest.mark.parametrize("khoa", list(DANH_MUC))
def test_trang_moi_thuat_toan(client, khoa):
    r = client.get(f"/thuat-toan?algo={khoa}&chay=1")
    assert r.status_code == 200
    assert "Lỗi:" not in re.sub(r"<script>.*?</script>", "", r.get_data(as_text=True), flags=re.S)


def test_api(client):
    r = client.get("/thuat-toan?algo=hau&chay=1&n=8")
    assert r.status_code == 200 and "92" in r.get_data(as_text=True)
    r = client.get("/api/algorithms")
    assert r.status_code == 200 and len(r.get_json()) == len(DANH_MUC)
    assert client.get("/api/algorithms/tsp").get_json()["so_luong"] == 119
    assert client.get("/api/algorithms/hoan_vi?n=50").status_code == 400
    assert client.get("/api/algorithms/abc").status_code == 404
