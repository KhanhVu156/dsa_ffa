"""Ô tìm kiếm ở mọi trang, ba công cụ (trình biên dịch, xem thuật toán chạy, dựng mạch) và cách gom chương thành nhóm."""
import contextlib
import io
import json
import re
import sqlite3
import sys

import pytest

import khung_xem
from app import JS_DUNG_MACH, JS_GIAI_MACH, app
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


_DUNG = tuple(f"static/js/{t}.js" for t in JS_DUNG_MACH)


@can_node
def test_mach_mau_giai_duoc():
    """Mạch mẫu đọc được, không hở chân, giải ra đúng; viết lại thành chữ rồi đọc lại vẫn là mạch đó; chữ xấu thì báo lỗi."""
    ra = json.loads(node("vi", *_DUNG, them="""
const bao = (s) => { try { dungMach.doc(s); return 0; } catch { return 1; } };
const V = dungMach.VI_DU.map(([ten, s]) => { const ds = dungMach.doc(s), lai = ds.map(dungMach.chu).join("\\n"), b = mach.doc(s), d = new Array(b.so).fill(0);
  b.pt.filter((p) => !["NUT", "NOI"].includes(p.loai)).forEach((p) => p.nut.forEach((i) => i >= 0 && d[i]++));
  b.pt.filter((p) => ["VDK", "LK"].includes(p.loai)).forEach((p) => p.nut.forEach((i) => { if (i >= 0 && d[i] === 1) d[i] = 2; }));
  return { ten, lai: dungMach.doc(lai).map(dungMach.chu).join("\\n") === lai, ho: d.filter((n) => n < 2).length, x: [...mach.may(b).tinh().x].every(Number.isFinite), ra: "ra" in b.ten ? mach.may(b).tinh().v("ra") : null }; });
console.log(JSON.stringify({ V, xau: ["R R1 1,1 1,1 R=1", "X a 1,1", "R R1 1,1 2,2 onclick=1", "R R1 99,1 2,2 R=1", "R <b> 1,1 2,2 R=1", "W 1,1"].map(bao) }));"""))
    assert all(v["lai"] and not v["ho"] and v["x"] for v in ra["V"]), ra["V"]
    assert abs(ra["V"][0]["ra"] - 4) < 1e-6 and all(ra["xau"]), ra


_MACH_BO = tuple(f"static/js/{t}.js" for t in JS_GIAI_MACH)
_CHAY = """
const chay = (chu, giay, ma) => { let v, loi = ""; const h = moMach({ chu, giay, tuKhong: true }, (r) => { v = r; }); try { ma(h); h.het(); } catch (e) { if (!h.laHet(e)) loi = e.message; } return { v, loi, h }; };
const nhac = (chu, giay, ma) => { const { v } = chay(chu, giay, ma), b = mach.doc(chu), m = mach.may(b), p = m.pt.find((q) => q.loai === "VDK"); return boMach.loi(p, v.theo, boMach.dungChan(b, p), (vi) => vi, mach.gon).map(([, c]) => c).join(" | "); };
const day = (bo, chan) => { const b = boMach.BO[bo], [x, y] = b.vt[b.chan.indexOf(chan)], g = b.vt[b.gnd]; return [x, y, `VDK U1 0,0 bo=${bo}\\nW ${g} ${g[0] - 2},${g[1]}\\nGND ${g[0] - 2},${g[1]}\\nW ${x},${y} ${x + 2},${y}\\n`]; };
"""


@can_node
def test_ma_dieu_khien_mach():
    """Chân ra, ADC, PWM, ngắt và đồng hồ ảo của bo cho số đúng trên mạch thật."""
    ra = json.loads(node("vi", *_MACH_BO, them=_CHAY + """
const led = (bo, chan, R) => { const [x, y, d] = day(bo, chan); return d + `R R1 ${x + 2},${y} ${x + 6},${y} R=${R}\\nD D1 ${x + 6},${y} ${x + 6},${y + 4} nn=2 is=1.5e-19\\nGND ${x + 6},${y + 4}`; };
const dong = Object.entries({ uno: "D9", bluepill: "PB0", s3: "IO2", c3: "IO6", c5: "IO24" }).map(([bo, c]) => { const { v } = chay(led(bo, c, 220), 0.1, (h) => { const n = boMach.BO[bo].so(c); h.che(n, 1); h.ghi(n, 1); h.ngu(1); }); return v.i.at(-1)[1] * 1e3; });
const [x, y, d] = day("uno", "D9"), g = boMach.BO.uno.vt[boMach.BO.uno.chan.indexOf("A0")];
let so; chay(d + `R R1 ${x + 2},${y} ${x + 6},${y} R=1k\\nC C1 ${x + 6},${y} ${x + 6},${y + 4} C=10u\\nGND ${x + 6},${y + 4}\\nW ${x + 6},${y} ${x + 6},-4 -3,-4 -3,${g[1]} ${g}`, 1, (h) => { h.pwm(9, 490, 0.5); h.ngu(0.5); so = 0; for (let k = 0; k < 20; k++) { so += h.adc(14) / 20; h.ngu(1 / 490 / 20); } });      // trung bình một chu kỳ, vì điện áp gợn quanh 2,5 V
const [a, b, d2] = day("uno", "D2"); let canh = 0, luc = [];
chay(d2 + `SW S1 ${a + 2},${b} ${a + 2},${b + 4} tu=0.2 den=0.4 nay=0\\nGND ${a + 2},${b + 4}`, 1, (h) => { h.che(2, 2); h.ngat(2, 2, () => { canh++; luc.push(h.gio()); }); for (;;) h.ngu(0.01); });
console.log(JSON.stringify({ dong, so, canh, luc, sai: chay(led("c3", "IO6", 220), 0.1, (h) => h.ghi(99, 1)).loi,
  khongTro: nhac(led("c3", "IO6", 0.1), 0.05, (h) => { h.che(6, 1); h.ghi(6, 1); h.ngu(1); }),
  namVon: (() => { const [x, y, d] = day("c3", "IO4"); return nhac(d + `V V1 ${x + 2},${y} ${x + 2},${y + 4} dc=5\\nGND ${x + 2},${y + 4}`, 0.05, (h) => { h.che(4, 0); h.ngu(1); }); })(),
  on: nhac(led("c3", "IO6", 220), 0.05, (h) => { h.che(6, 1); h.ghi(6, 1); h.ngu(1); }) }));"""))
    for co, dung in zip(ra["dong"], (11.3, 4.9, 5.2, 5.2, 5.2)):
        assert abs(co - dung) < 0.15, ra["dong"]
    assert abs(ra["so"] - 511) <= 6 and ra["canh"] == 1 and abs(ra["luc"][0] - 0.2) < 0.002, ra
    assert "99" in ra["sai"] and "IO6" in ra["khongTro"] and re.search("3[.,]6", ra["namVon"]) and not ra["on"], ra


def test_khung_micropython(monkeypatch):
    """Mô-đun machine và time giả gọi đúng lệnh của bo, báo lỗi kèm dòng, và trả lại time thật cho Python."""
    import sys, time, types
    ffi = types.ModuleType("pyodide.ffi")
    ffi.JsException, ffi.create_proxy = type("JsException", (Exception,), {}), lambda f: type("P", (), {"__call__": lambda s, *a: f(*a), "destroy": lambda s: None})()
    monkeypatch.setitem(sys.modules, "pyodide", types.ModuleType("pyodide")); monkeypatch.setitem(sys.modules, "pyodide.ffi", ffi)
    nguon = (GOC / "static/js/chay_python.js").read_text(encoding="utf-8")
    ns = {}
    exec(nguon.split("const KHUNG_MACH = `", 1)[1].split("`;", 1)[0], ns)

    class Bo:
        def __init__(self): self.goi = []
        def __getattr__(self, ten): return lambda *a: (self.goi.append((ten, *a)), {"gio": 1.5, "adc": 2048, "doc": 1}.get(ten, 0))[1]
    bo = Bo()
    assert ns["_chay_mach"]("from machine import Pin, PWM, ADC\nimport time\nd = Pin(6, Pin.OUT)\nd.on()\ntime.sleep_ms(20)\nPWM(Pin(7), freq=1000, duty_u16=65535)\nprint(ADC(4).read(), time.ticks_ms())", bo) == ""
    assert ("che", 6, 1) in bo.goi and ("ghi", 6, 1) in bo.goi and ("ngu", 0.02) in bo.goi and ("pwm", 7, 1000, 1.0) in bo.goi
    assert "2048 1500" in "".join(g[1] for g in bo.goi if g[0] == "in")
    assert "line 2" in ns["_chay_mach"]("x = 1\nx.a", Bo()) and sys.modules["time"] is time


@can_node
def test_so_lieu_bo_trong_bai_tap_khop_mo_phong():
    from mach_ic.bai_tap import _BO
    ra = json.loads(node("vi", "static/js/bo_mach.js", them="console.log(JSON.stringify(Object.fromEntries(Object.entries(boMach.BO).map(([k, b]) => [k, [b.vdd, b.rh, b.keo, b.vih, ...b.adc]]))))"))
    assert ra.keys() == _BO.keys()
    for k, (_, *so) in _BO.items():
        assert all(abs(a - b) < 1e-6 * b for a, b in zip(ra[k], so)), (k, ra[k], so)
