"""Kiểm thử danh mục thuật toán (mọi chương) và các route web / API."""
import json
import re
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

from thuat_toan import CHUONG, DANH_MUC, chay_thuat_toan
from thuat_toan.bai_giang import BAI_GIANG, ma_nguon
from thuat_toan.cau_hoi import TINH_TAY, tao_cau_hoi
from thuat_toan.mo_phong import SO_BUOC_TOI_DA, mo_phong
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


@pytest.mark.parametrize("khoa", list(DANH_MUC))
def test_cau_hoi_ngau_nhien(khoa):
    assert khoa in TINH_TAY
    ds = [tao_cau_hoi(khoa, s) for s in range(40)]
    for q in ds:
        assert 2 <= len(q["options"]) == len(set(q["options"])) <= 4 and 0 <= q["answer"] < len(q["options"])
        assert q["question"] and q["explain"]
        if q["code"]:                    # điền lại đúng dòng thì được mã giả gốc (không kể chú thích)
            dong = q["code"].replace("▢▢▢▢▢▢", q["options"][q["answer"]])
            sach = lambda s: [d.split("//")[0].rstrip() for d in s.split("\n")]
            assert sach(dong) == sach(MA_GIA[khoa])
    assert len({q["question"] + str(q["code"]) for q in ds}) > 5
    assert tao_cau_hoi(khoa, 7) == tao_cau_hoi(khoa, 7)


@pytest.mark.parametrize("khoa", list(DANH_MUC))
def test_mo_phong_tung_dong(khoa):
    kq, ma = mo_phong(khoa, {}), ma_nguon(DANH_MUC[khoa][4]).split("\n")
    assert 5 < len(kq["steps"]) <= SO_BUOC_TOI_DA
    for b in kq["steps"]:
        assert ma[b["line"]].strip(), (khoa, b)          # không trỏ vào dòng trống
        assert f"def {b['func'].split('.')[-1]}(" in "\n".join(ma[: b["line"] + 1])
        assert " at 0x" not in str(b["vars"])


def test_mo_phong_dung_dong_va_bien():
    truoc = sys.gettrace()
    kq = mo_phong("euclid", {"a": "12", "b": "18"})
    ma = ma_nguon(DANH_MUC["euclid"][4]).split("\n")
    bien = {}
    vong = [dict(bien) for b in kq["steps"] if bien.update(b["vars"]) or ma[b["line"]].strip() == "a, b = b, a % b"]
    assert [(v["a"], v["b"]) for v in vong] == [("12", "18"), ("18", "12"), ("12", "6")]
    assert kq["steps"][-1]["ret"].startswith("Trả về (6, 3") and not kq["truncated"]
    assert sys.gettrace() is truoc
    chon = mo_phong("hau_csp", {}, "giai_csp")["steps"]
    assert chon[0]["func"] == "giai_csp"


def test_api_mo_phong(client):
    assert client.get("/api/algorithms/euclid/trace?a=x").status_code == 400
    assert client.get("/api/algorithms/abc/trace").status_code == 404
    assert client.get("/api/algorithms/euclid/trace?ham=khong_co").get_json()["steps"] == []


def test_api_cau_hoi(client):
    q = client.get("/api/algorithms/dijkstra/quiz?seed=3").get_json()
    assert q == tao_cau_hoi("dijkstra", 3)
    assert client.get("/api/algorithms/abc/quiz").status_code == 404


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


def test_du_lieu_mac_dinh_dung_chung_o_nho_dem():
    """Gửi lại đúng giá trị mặc định (kể cả xuống dòng kiểu biểu mẫu) phải trùng với không gửi gì."""
    from app import app, tham_so
    for khoa, bai in DANH_MUC.items():
        q = {ten: str(md).replace("\n", "\r\n") for ten, _, md in bai[3]}
        with app.test_request_context(query_string=q):
            assert tham_so(khoa) == (), khoa
    with app.test_request_context("/?a=7&la=1"):
        assert tham_so("euclid") == (("a", "7"),)


def test_dia_chi_xin_som_trung_du_lieu_dang_xem(client):
    """Trang xin mô phỏng ngay ở <head>: địa chỉ phải mang đúng dữ liệu người dùng vừa nhập và ngôn ngữ."""
    html = client.get("/thuat-toan?algo=euclid&chay=1&a=7&b=%26x&lang=en").get_data(as_text=True)
    url = json.loads(re.search(r"traSom = fetch\((.*?)\)", html)[1])
    q = parse_qs(urlsplit(url).query)
    assert (q["a"], q["b"], q["lang"]) == (["7"], ["&x"], ["en"]) and "chay" not in q
    r = client.get("/api/algorithms/euclid/trace?a=7&v=1")
    assert "max-age" in r.headers["Cache-Control"] and r.get_json()["steps"]
    assert "max-age" not in client.get("/api/algorithms/euclid/trace?a=x&v=1").headers.get("Cache-Control", "")
