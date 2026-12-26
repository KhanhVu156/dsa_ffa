"""Trang Cài đặt môi trường và Tài liệu tham khảo."""
import html
import re

import pytest

from app import app
from huong_dan import CAN_CAI, HE, MUC, SACH
from thuat_toan import DANH_MUC
from thuat_toan.dich import _VIET


@pytest.fixture(scope="module")
def c():
    return app.test_client()


def chu(trang):
    return html.unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"(?s)<(?:script|style|a [^>]*hreflang).*?</(?:script|style|a)>", "", trang)))


@pytest.mark.parametrize("he", HE)
def test_cai_dat_du_muc_hai_ngon_ngu(c, he):
    vi, en = (c.get(f"/cai-dat?he={he}&lang={lang}").text for lang in ("vi", "en"))
    assert all(f'<section id="{m[0]}"' in vi and m[3][he] for m in MUC)
    assert [d for d in chu(en).split("\n") if _VIET.search(d)] == []
    assert "`" not in chu(vi)                                  # dấu ` lẻ cặp sẽ làm lộn chữ và mã
    assert {k for _, cac in CAN_CAI for k in cac} <= {m[0] for m in MUC}


@pytest.mark.parametrize("may, he", [("Windows NT 10.0", "windows"), ("X11; Linux x86_64", "linux"), ("Macintosh; Intel Mac OS X", "macos"),
                                     ("Linux; Android 15", "windows"), ("iPhone; CPU iPhone OS 18 like Mac OS X", "windows")])
def test_doan_he_dieu_hanh(c, may, he):
    for q in ("", "?he=la"):
        assert f'he={he}" aria-current="page"' in c.get("/cai-dat" + q, headers={"User-Agent": may}).text


def test_tai_lieu(c):
    cac_sach = {vt for nhom in SACH.values() for vt in nhom}
    for k in DANH_MUC:                  # dòng Nguồn của mọi bài trỏ tới một sách có trong trang Tài liệu
        if k != "chinh_hop":            # trang riêng của đồ án gốc
            assert re.search(r'href="/tai-lieu#(\w+)"', c.get(f"/thuat-toan?algo={k}&lang=vi").text)[1] in cac_sach, k
    vi, en = (c.get(f"/tai-lieu?lang={lang}").text for lang in ("vi", "en"))
    assert all(f'<li id="{vt}"' in vi for vt in cac_sach) and all(f"algo={k}\"" in vi for k in DANH_MUC)
    assert {d.strip() for d in chu(en).split("\n") if _VIET.search(d)} <= {"300 bài code thiếu nhi", "· Dương Thiên Tứ"}
