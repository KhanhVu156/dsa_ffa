"""Ô tìm kiếm ở mọi trang, ba công cụ (trình biên dịch, xem thuật toán chạy, dựng mạch) và cách gom chương thành nhóm."""
import contextlib
import io
import json
import re
import sqlite3
import sys

import pytest

import khung_xem
from app import app
from giao_dien import vi_du_dich, vi_du_xem
from mon import MON, NHOM
from test_mach_ic import GOC, can_node, node
from thuat_toan.dich import _VIET
from tim_kiem import DAI_NHAT, tim

CONG_CU = ("/trinh-bien-dich", "/xem-thuat-toan", "/dung-mach")


@pytest.fixture(scope="module")
def c():
    return app.test_client()


# ---------- Tìm kiếm ----------
@pytest.mark.parametrize("q, dau", [("dijkstra", "Dijkstra"), ("dijsktra", "Dijkstra"), ("sap xep noi bot", "nổi bọt"), ("sắp xếp nổi bọt", "nổi bọt"), ("bubble sort", "nổi bọt"),
                                    ("thevenin", "Thévenin"), ("kirchhof", "Kirchhoff"), ("dung mach", "Dựng mạch điện"), ("compiler", "Trình biên dịch"), ("visualizer", "Xem thuật toán chạy")])
def test_tim_ra_dung_bai(q, dau):
    assert any(dau.lower() in ten.lower() for ten, *_ in tim(q)[:3]), [k[0] for k in tim(q)[:3]]


def test_tim_trong_va_la(c):
    assert not tim("") and not tim("   ") and not tim("!!!") and not tim("zzzzqqqq")
    r = c.get("/api/search", query_string={"q": "x" * 5000}).json
    assert r == {"total": 0, "results": []} and len("x" * 5000) > DAI_NHAT
    xau = "<script>alert(1)</script>"
    assert xau not in c.get("/tim", query_string={"q": xau}).text


def test_api_tim(c):
    for lang in ("vi", "en"):
        r = c.get("/api/search", query_string={"q": "sort", "lang": lang}).json
        assert r["total"] >= len(r["results"]) == 8
        for m in r["results"]:
            assert c.get(m["url"]).status_code == 200
            assert lang == "vi" or not _VIET.search(m["name"] + m["kind"] + m["chapter"])


@pytest.mark.parametrize("trang", ["/", "/it", "/thuat-toan?algo=bst", "/electrical-engineering/md_ohm", "/bai-tap", "/ctf", "/tieng-anh", "/tai-lieu", "/lo-trinh", "/tim?q=git", *CONG_CU])
def test_o_tim_kiem_o_moi_trang(c, trang):
    html = c.get(trang).text
    assert html.count('id="o-tim"') == 1 and "js/dau_trang.js" in html
    assert all(f'href="{u}"' in html for u in CONG_CU)


def test_menu_dien_thoai_mo_duoc():
    """Thẻ #menu mang lớp hidden (tầng utilities), nên luật mở menu phải có !important mới thắng."""
    assert re.search(r"#dau-trang\.mo :is\(#menu,#menu-phu\)\{display:flex!important", (GOC / "static/css/app.css").read_text(encoding="utf-8"))


# ---------- Nhóm chương ----------
def test_nhom_chua_du_chuong(c):
    for ma, (_, _, chuong, _) in MON.items():
        assert [ch for _, ds in NHOM[ma] for ch in ds] == list(chuong)
        for lang in ("vi", "en"):
            assert c.get(f"/{ma}?lang={lang}").status_code == 200


# ---------- Công cụ ----------
@pytest.mark.parametrize("trang", CONG_CU)
def test_trang_cong_cu_tieng_anh(c, trang):
    html = re.sub(r"<a [^>]*hreflang=.*?</a>", "", c.get(trang + "?lang=en").text)
    assert not (con := [d.strip()[:120] for d in html.split("\n") if _VIET.search(d) and "Vũ Duy Khánh" not in d and not d.lstrip().startswith("//")]), con
    assert c.get(trang).status_code == 200


def xem(ma, vao=""):
    """Chạy khung ghi bước đúng như trình duyệt làm. Chỉ dùng cho mã viết sẵn trong kho này."""
    ra, cu = io.StringIO(), sys.gettrace()
    try:
        with contextlib.redirect_stdout(ra):
            exec(compile(khung_xem.NGUON, "bai.py", "exec"), {"__name__": "__main__", "MA": ma, "input": lambda *_: vao})
    finally:
        sys.settrace(cu)
    return json.loads(ra.getvalue())


@pytest.mark.parametrize("i", range(len(vi_du_xem("vi"))))
def test_chuong_trinh_mau_ghi_duoc_buoc(i):
    r = xem(vi_du_xem("vi")[i]["ma"])
    assert not r["error"] and not r["truncated"] and len(r["steps"]) > 5 and any(b.get("draw") for b in r["steps"])


def test_ghi_buoc_ma_loi_va_lap_vo_han():
    assert xem("adj = [[1], [0]]\nx = 1 / 0\n")["error"]
    assert xem("a = [\n")["error"]
    r = xem("while True:\n    pass\n")
    assert r["truncated"] and len(r["steps"]) == khung_xem.SO_BUOC


def test_mau_sql_chay_duoc():
    mau = [v for v in vi_du_dich("vi") if v["nn"] == "sql"]
    assert mau
    for v in mau:
        sqlite3.connect(":memory:").executescript(v["ma"])


@can_node
def test_mach_mau_giai_duoc():
    """Mạch mẫu đọc được, không hở chân, giải ra đúng; viết lại thành chữ rồi đọc lại vẫn là mạch đó; chữ xấu thì báo lỗi."""
    ra = json.loads(node("vi", "static/js/mach.js", "static/js/mach_ve.js", "static/js/dung_mach.js", them="""
const bao = (s) => { try { dungMach.doc(s); return 0; } catch { return 1; } };
const V = dungMach.VI_DU.map(([ten, s]) => { const ds = dungMach.doc(s), lai = ds.map(dungMach.chu).join("\\n"), b = mach.doc(s), d = new Array(b.so).fill(0);
  b.pt.filter((p) => p.loai !== "NUT").forEach((p) => p.nut.forEach((i) => i >= 0 && d[i]++));
  return { ten, lai: dungMach.doc(lai).map(dungMach.chu).join("\\n") === lai, ho: d.filter((n) => n < 2).length, x: [...mach.may(b).tinh().x].every(Number.isFinite), ra: "ra" in b.ten ? mach.may(b).tinh().v("ra") : null }; });
console.log(JSON.stringify({ V, xau: ["R R1 1,1 1,1 R=1", "X a 1,1", "R R1 1,1 2,2 onclick=1", "R R1 99,1 2,2 R=1", "R <b> 1,1 2,2 R=1", "W 1,1"].map(bao) }));"""))
    assert all(v["lai"] and not v["ho"] and v["x"] for v in ra["V"]), ra["V"]
    assert abs(ra["V"][0]["ra"] - 4) < 1e-6 and all(ra["xau"]), ra
