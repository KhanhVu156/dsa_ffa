"""Bản tiếng Anh của toàn trang và dữ liệu mô hình 2D."""
import html
import re

import pytest

from app import app
from thuat_toan import DANH_MUC
from thuat_toan.bai_giang import ma_nguon
from thuat_toan.dich import TU_DIEN, _VIET, dich, dich_ma
from thuat_toan.mo_phong import mo_phong

# dữ liệu mẫu tiếng Việt (người học tự nhập được) nên giữ nguyên trong bản tiếng Anh
DU_LIEU = {"huffman", "huffman_dong", "giai_ma", "viterbi", "hmm", "hoan_tac", "sinh_vien", "lich_thi", "cay_quyet_dinh"}


@pytest.fixture(scope="module")
def c():
    return app.test_client()


def con_viet(s):
    return [d.strip() for d in s.split("\n") if _VIET.search(d)]


def chu(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, (list, dict)):
        for v in o.values() if isinstance(o, dict) else o:
            yield from chu(v)


def test_tu_dien_giu_du_cho_thay():
    cho = lambda s: sorted(set(re.findall(r"\{\d+\}", s)))
    assert [k for k, v in TU_DIEN.items() if cho(k) != cho(v)] == []


@pytest.mark.parametrize("khoa", DANH_MUC)
def test_trang_tieng_anh(c, khoa):
    r = c.get(f"/thuat-toan?algo={khoa}&chay=1&lang=en")
    assert r.status_code == 200 and '<html lang="en">' in r.text
    if khoa in DU_LIEU:
        return
    trang = re.sub(r'(?s)<(?:script|style|a [^>]*hreflang|pre id="ma-(?:bai|c|cpp|rs)").*?</(?:script|style|a|pre)>', "", r.text)
    assert con_viet(html.unescape(re.sub(r"<[^>]+>", "\n", trang))) == []


@pytest.mark.parametrize("khoa", DANH_MUC)
def test_cau_hoi_va_kiem_tra_tieng_anh(c, khoa):
    for s in range(12):
        en, vi = (c.get(f"/api/algorithms/{khoa}/quiz?seed={s}{q}").json for q in ("&lang=en", ""))
        assert (en["code"] or en["answer"] == vi["answer"]) and len(set(en["options"])) == len(en["options"])
        if khoa not in DU_LIEU:
            assert [x for v in chu(en) for x in con_viet(v)] == []
    assert [x for v in chu(c.get(f"/api/algorithms/{khoa}/verify?lang=en&seed=1").json) for x in con_viet(v)] == []


@pytest.mark.parametrize("khoa", DANH_MUC)
def test_dich_ma_khong_doi_so_dong(khoa):
    ma = ma_nguon(DANH_MUC[khoa][4])
    en = dich_ma(ma, "en")
    assert en.count("\n") == ma.count("\n")
    compile(en, khoa, "exec")


def test_chon_ngon_ngu():
    c = app.test_client()
    assert '<html lang="vi">' in c.get("/").text
    c.get("/?lang=en")
    assert '<html lang="en">' in c.get("/").text                       # nhớ bằng cookie
    assert "Không có" in c.get("/api/algorithms/abc").json["error"]      # API không theo cookie
    assert "no algorithm" in c.get("/api/algorithms/abc?lang=en").json["error"]
    c.get("/?lang=vi")
    assert '<html lang="vi">' in c.get("/").text
    assert 'lang=en"><script>' not in c.get('/?a="><script>').text


def test_dich_giu_nguyen_du_lieu_la():
    assert dich("dữ liệu lạ của người dùng 123", "vi") == "dữ liệu lạ của người dùng 123"
    assert dich("UCLN(12, 18)", "en") == "GCD(12, 18)"
    assert dich("Tham số n phải nằm trong khoảng [1, 8].", "en") == "Parameter n must be in the range [1, 8]."


@pytest.mark.parametrize("khoa", DANH_MUC)
def test_moi_bai_co_hinh(khoa):
    kq = mo_phong(khoa, {})
    assert any(b.get("draw") or b["vars"] for b in kq["steps"])
    for b in kq["steps"]:
        for ten, h in (b.get("draw") or {}).items():
            assert h is None or h[0] in "dstlgpncm", (ten, h)


def test_hinh_chi_gui_phan_vua_doi():
    """Ghép các phần thay đổi của bảng quy hoạch động phải ra đúng bảng cuối."""
    f = None
    for b in mo_phong("lcs", {})["steps"]:
        h = b.get("draw", {}).get("f")
        if h and h[1] == 0:
            for r, cot, v in h[2]:
                f[r][cot] = v
        elif h:
            f = [list(x) for x in h[1]]
    assert f[-1][-1] == 4
