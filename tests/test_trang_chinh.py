"""Trang chủ, địa chỉ cũ của trang chỉnh hợp và bài học chỉnh hợp."""

import itertools
import json
import re
import subprocess
from pathlib import Path

import pytest

from app import app
from bai_doc import BAI_DOC
from thuat_toan import DANH_MUC


@pytest.fixture
def client():
    return app.test_client()


def test_trang_chu_va_lien_ket_cu(client):
    trang = client.get("/").get_data(as_text=True)
    assert 'href="/bai/cb_may_tinh"' in trang and 'href="/ban-do"' in trang and "DT035" not in trang
    r = client.get("/?n=5&k=3&che_do=liet_ke&page=2")
    moi = "/thuat-toan?algo=chinh_hop&n=5&k=3&chay=1"
    assert r.status_code == 301 and r.location == moi == client.get("/chinh-hop?n=5&k=3&co_rang_buoc=1").location
    assert client.get("/chinh-hop").location == client.get("/chinh-hop?n=//xau.example&k=-1").location == "/thuat-toan?algo=chinh_hop"


def test_chinh_hop_la_bai_hoc_binh_thuong(client):
    r = client.get("/thuat-toan?algo=chinh_hop&chay=1&n=4&k=2")
    assert r.status_code == 200 and "def liet_ke_chinh_hop" in r.get_data(as_text=True)
    assert client.get("/api/algorithms/chinh_hop?n=4&k=2").get_json()["so_luong"] == 12


def test_chinh_hop_rang_buoc_va_nhay_thang(client):
    lay = lambda q: client.get("/api/algorithms/chinh_hop?" + q)
    ds = lambda q: [list(d) for d in lay(q).get_json()["ket_qua"]]
    for n, k in ((4, 2), (5, 3), (3, 0)):
        moi = [list(d) for d in itertools.permutations(range(1, n + 1), k)]
        canh = lambda d: any({a, b} == {2, 3} for a, b in zip(d, d[1:]))
        assert ds(f"n={n}&k={k}") == moi and ds(f"n={n}&k={k}&dau=1&ke=2 3") == [d for d in moi if d[:1] != [1] and not canh(d)]
        assert ds(f"n={n}&k={k}&ke=2 3") == [d for d in moi if not canh(d)]
        assert [lay(f"n={n}&k={k}&thu={i}").get_json()["bang"]["hang"][0][1] for i in range(1, len(moi) + 1)] == [str(d) for d in moi]
    assert [lay(q).status_code for q in ("n=3&k=2&thu=7", "n=3&k=2&ke=2", "n=3&k=2&ke=2 2", "n=9&k=1", "n=2&k=3")] == [400] * 5


def test_chuyen_bai_truoc_sau(client):
    bai = list(DANH_MUC)
    lay = lambda k: client.get(f"/thuat-toan?algo={k}").get_data(as_text=True).split('aria-label="Chuyển bài"')[1]
    truoc = [k for k in BAI_DOC if k.startswith(("cb_", "ru_"))]
    assert truoc[-1] in lay(bai[0]) and f"algo={bai[1]}" in lay(bai[0])                  # bài Python đầu tiên nối sau phần "con số 0" và phần Rust
    assert "←" not in client.get(f"/bai/{truoc[0]}").get_data(as_text=True)
    assert "→" not in lay(bai[-1]) and f"algo={bai[-2]}" in lay(bai[-1])


def test_moi_o_chon_deu_dung_dropdown_tu_ve():
    """static/js/chon.js chỉ thay <select class="field"> và cần id để nối với nhãn."""
    for tep in (Path(__file__).parent.parent / "templates").glob("*.html"):
        html = tep.read_text(encoding="utf-8")
        for the in re.findall(r"<select\b[^>]*>", html):
            khoa = re.search(r'\bid="([^"]+)"', the)
            assert khoa and 'class="field"' in the and f'for="{khoa[1]}"' in html and "js/chon.js" in html, (tep.name, the)


def test_css_khong_co_quy_tac_nen_toi_hong():
    """dark: viết trong quy tắc có ::before thành :where() rỗng, chữ của ô đang chọn chìm vào nền."""
    assert ":where()" not in (Path(__file__).parent.parent / "static/css/app.css").read_text(encoding="utf-8")


@pytest.mark.parametrize('tep', sorted(Path('static/js').glob('*.js')), ids=lambda t: t.name)
def test_tep_js_dung_cu_phap(tep):
    kq = subprocess.run(['node', '--check', str(tep)], capture_output=True, text=True)
    assert kq.returncode == 0, kq.stderr


def test_chuyen_trang():
    """Trang cũ tắt xong trang mới mới hiện; trang có tác dụng phụ khi mở không được tải trước."""
    css = Path('assets/tailwind.css').read_text(encoding='utf-8')
    ra, tre = re.search(r'canh-ra ([\d.]+)s', css)[1], re.search(r'canh-vao [\d.]+s ([\d.]+)s', css)[1]
    assert float(tre) >= float(ra)
    html = app.test_client().get('/bai-tap').get_data(as_text=True)
    luat = json.loads(re.search(r'type="speculationrules"[^>]*>(.*?)</script>', html, re.S)[1])
    chan = luat['prefetch'][0]['where']['and'][2]['not']['selector_matches']
    assert all(x in chan for x in ("'?'", '/dang-', '/google', '/tai-khoan', '/quan-tri', '[download]'))
