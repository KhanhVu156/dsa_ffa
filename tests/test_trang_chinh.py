"""Kiểm thử trang chỉnh hợp và API: phân trang ngoài phạm vi, tham số sai, số dòng CSV."""

import re
from pathlib import Path

import pytest

from app import app
from thuat_toan import DANH_MUC


@pytest.fixture
def client():
    return app.test_client()


@pytest.mark.parametrize("duoi", ["", "&co_rang_buoc=1"])
@pytest.mark.parametrize("page,tuong_duong", [(-3, 1), (0, 1), (999, 2)])
def test_trang_ngoai_pham_vi_ve_trang_gan_nhat(client, page, tuong_duong, duoi):
    url = "/chinh-hop?n=6&k=3&che_do=liet_ke" + duoi
    if not duoi:
        tuong_duong = 3 if page == 999 else 1           # 120 kết quả -> 3 trang
    lay = lambda p: client.get(f"{url}&page={p}").get_data(as_text=True).split('id="btn-verify"')[0]
    assert "bg-white px-2 py-0.5 font-mono" in lay(page)
    assert lay(page).split("Kết quả liệt kê")[1] == lay(tuong_duong).split("Kết quả liệt kê")[1]


def test_verify_tham_so_sai_tra_400(client):
    assert client.get("/api/verify?n=a&k=1").status_code == 400


def test_nut_csv_ghi_dung_so_dong_khi_co_rang_buoc(client):
    so_dong = len(client.get("/api/export?n=4&k=3&co_rang_buoc=1").get_data(as_text=True).splitlines()) - 1
    assert so_dong != 24
    assert f"(toàn bộ {so_dong} kết quả)" in client.get("/chinh-hop?n=4&k=3&co_rang_buoc=1").get_data(as_text=True)


def test_trang_chu_va_lien_ket_cu(client):
    trang = client.get("/").get_data(as_text=True)
    assert 'href="/thuat-toan"' in trang and "DT035" not in trang
    r = client.get("/?n=5&k=3&che_do=liet_ke&page=2")
    assert r.status_code == 302 and r.location == "/chinh-hop?n=5&k=3&che_do=liet_ke&page=2"


def test_chinh_hop_la_bai_hoc_binh_thuong(client):
    r = client.get("/thuat-toan?algo=chinh_hop&chay=1&n=4&k=2")
    assert r.status_code == 200 and "def liet_ke_chinh_hop" in r.get_data(as_text=True)
    assert client.get("/api/algorithms/chinh_hop?n=4&k=2").get_json()["so_luong"] == 12
    assert client.post("/chinh-hop", data={"n": "2", "k": "3"}).status_code == 200


def test_chuyen_bai_truoc_sau(client):
    bai = list(DANH_MUC)
    lay = lambda k: client.get(f"/thuat-toan?algo={k}").get_data(as_text=True).split('aria-label="Chuyển bài"')[1]
    assert "←" not in lay(bai[0]) and f"algo={bai[1]}" in lay(bai[0])
    assert "→" not in lay(bai[-1]) and f"algo={bai[-2]}" in lay(bai[-1])


def test_moi_o_chon_deu_dung_dropdown_tu_ve():
    """static/js/chon.js chỉ thay <select class="field"> và cần id để nối với nhãn."""
    for tep in (Path(__file__).parent.parent / "templates").glob("*.html"):
        html = tep.read_text(encoding="utf-8")
        for the in re.findall(r"<select\b[^>]*>", html):
            khoa = re.search(r'\bid="([^"]+)"', the)
            assert khoa and 'class="field"' in the and f'for="{khoa[1]}"' in html and "js/chon.js" in html, (tep.name, the)
