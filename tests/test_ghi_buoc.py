"""Mô phỏng từng dòng của chương trình C, C++, Rust: các bước đã ghi khớp với mã hiện tại, API và phần đọc mã của bộ ghi."""
import gzip
import json
import re
import sys
from pathlib import Path

import pytest

from app import app

GOC = Path(__file__).parent.parent
sys.path.insert(0, str(GOC / "cong_cu"))
from ghi_buoc import bam, chi_so, cuoi_cau_lenh  # noqa: E402

CHUONG_TRINH = sorted(t.name for t in (GOC / "thuat_toan/ma_khac").iterdir() if t.suffix in (".c", ".cpp", ".rs"))


@pytest.mark.parametrize("ten", CHUONG_TRINH)
def test_buoc_khop_ma(ten):
    """Sửa chương trình mà quên chạy cong_cu/ghi_buoc.py thì mô phỏng tô nhầm dòng."""
    ma = (GOC / "thuat_toan/ma_khac" / ten).read_text(encoding="utf-8").rstrip()
    chu = gzip.decompress((GOC / "thuat_toan/buoc" / (ten + ".json.gz")).read_bytes()).decode()
    kq, dong = json.loads(chu), ma.split("\n")
    assert kq["ma"] == bam(ma), f"chạy lại: python cong_cu/ghi_buoc.py {ten}"
    assert len(kq["steps"]) >= 3 and "/home/" not in chu
    truoc = 0
    for b in kq["steps"]:
        assert dong[b["line"]].strip() and not dong[b["line"]].strip().startswith("//")
        assert b["depth"] >= 1 and b["func"] and re.fullmatch(r"[\w:~=+\-*/<>!\[\]() &]+", b["func"]), b["func"]
        truoc = b
    assert kq["truncated"] or truoc["depth"] == 1 or "~" in truoc["func"]                        # hàm huỷ chạy sau dòng cuối của main


def _bien(ten):
    """[(dòng, {biến: giá trị} đầy đủ của lời gọi)] sau khi ghép các phần thay đổi."""
    kq, ra = {}, []
    for b in json.loads(gzip.decompress((GOC / "thuat_toan/buoc" / (ten + ".json.gz")).read_bytes()))["steps"]:
        k = kq[b["frame"]] = {t: v for t, v in {**kq.get(b["frame"], {}), **b["vars"]}.items() if v is not None}
        ra.append((b["line"] + 1, b["func"], k))
    return ra


@pytest.mark.parametrize("ten, ham, bien, cuoi", [
    ("dijkstra.cpp", "dijkstra", "d", "{0, 4, 8, 12, 14, 9, 19, 11}"),
    ("dijkstra.rs", "dijkstra", "d", "[0, 4, 8, 12, 14, 9, 19, 11]"),
    ("c_con_tro.c", "main", "a", "{2, 89, 12, 43, 23}"),
])
def test_gia_tri_cuoi_dung(ten, ham, bien, cuoi):
    assert [k[bien] for _, h, k in _bien(ten) if h == ham and bien in k][-1] == cuoi


def test_khong_hien_bien_chua_tao():
    """Dòng khai báo chưa chạy thì chưa có biến."""
    dong = (GOC / "thuat_toan/ma_khac/c_con_tro.c").read_text(encoding="utf-8").split("\n")
    L = next(i for i, d in enumerate(dong, 1) if "int tam" in d)
    assert all("tam" not in k for d, _, k in _bien("c_con_tro.c") if d == L)


def test_api():
    c = app.test_client()
    r = c.get("/api/algorithms/dijkstra/trace?nn=cpp&v=1", headers={"Accept-Encoding": "gzip"})
    assert r.headers["Content-Encoding"] == "gzip" and "max-age" in r.headers["Cache-Control"]
    assert json.loads(gzip.decompress(r.data)) == c.get("/api/algorithms/dijkstra/trace?nn=cpp").json
    for u in ("dijkstra/trace?nn=c", "dijkstra/trace?nn=../app", "khongco/trace?nn=cpp"):
        assert c.get("/api/algorithms/" + u).status_code == 404
    assert '["cpp", "rs"]' in c.get("/thuat-toan?algo=dijkstra").text


def test_chi_so():
    assert chi_so('a[i][j - 1] = b[c[k]]; // x[y]\ns = "q[w]"; f(p->d[u + 1]);', "cpp") == {"a": [["i"], ["j"]], "c": [["k"], []], "p.d": [["u"], []]}


def test_cuoi_cau_lenh():
    ma = "int a[] = {1,\n  2};\nfor (int i = 0; i < 3; i++)\n  x();\nint y = f(1,\n  2);\nint main() {\n  return 0;\n}"
    c = cuoi_cau_lenh(ma, "cpp")
    assert [c[i] for i in (1, 3, 5, 7, 8)] == [2, 3, 6, 7, 8]
    assert cuoi_cau_lenh("let x = match y {\n  1 => 2,\n  _ => 3,\n};\nwhile let Some(z) = q {\n}", "rs")[1] == 4
