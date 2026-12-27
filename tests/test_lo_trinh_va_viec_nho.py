"""Lộ trình, bài nên học trước, báo lỗi, riêng tư, sitemap, thẻ chia sẻ."""
import html
import re
import struct
import uuid
import xml.etree.ElementTree as ET
from graphlib import TopologicalSorter
from pathlib import Path

import pytest

import tai_khoan
from app import app
from mach_ic import BAI_IC, BAI_TAP_IC
from mon import MUC
from thuat_toan import DANH_MUC
from tieng_anh_ky_su import BAI as TIENG_ANH
from thuat_toan.bai_tap import BAI_TAP
from thuat_toan.ctf import CTF
from thuat_toan.dich import _VIET
from thuat_toan.lo_trinh import CAN_HOC, LO_TRINH


def test_bai_nen_hoc_truoc_co_that_va_khong_vong():
    assert {*CAN_HOC, *sum(CAN_HOC.values(), [])} <= set(DANH_MUC)
    list(TopologicalSorter(CAN_HOC).static_order())                       # ném CycleError nếu có vòng
    trang = app.test_client().get("/thuat-toan?algo=dijkstra&lang=vi").text
    assert "Nên học trước" in trang and 'href="/thuat-toan?algo=dong"' in trang


@pytest.mark.parametrize("ma", LO_TRINH)
def test_lo_trinh(ma):
    muc = [k for _, ds in LO_TRINH[ma][2] for k in ds]
    assert len(muc) == len(set(muc)) and set(muc) <= set(MUC)
    for i, k in enumerate(muc):                                           # bài cần học trước không bị xếp ra sau
        assert not set(CAN_HOC.get(k, ())) & set(muc[i:]), k
        bai = (BAI_TAP.get(k) or CTF.get(k) or BAI_TAP_IC.get(k) or {}).get("bai")
        assert bai not in muc[i:], (k, bai)
    trang = app.test_client().get(f"/lo-trinh/{ma}?lang=vi").text
    assert re.findall(r'data-muc="(\w+)"', trang) == muc


@pytest.mark.parametrize("duong", ["/lo-trinh", *(f"/lo-trinh/{m}" for m in LO_TRINH), "/bao-loi", "/rieng-tu", "/ctf", "/bai-tap", "/dang-ky", "/", "/it", "/an-ninh-mang", "/electrical-engineering",
                                   *(f"/electrical-engineering/{k}" for k in BAI_IC), *(f"/electrical-engineering/bai-tap/{k}" for k in BAI_TAP_IC), "/tieng-anh", *(f"/tieng-anh/{k}" for k in TIENG_ANH)])
def test_ban_tieng_anh(duong):
    trang = app.test_client().get(duong + "?lang=en").text
    trang = re.sub(r"(?s)<(?:script|style|a [^>]*hreflang).*?</(?:script|style|a)>", "", trang).replace("300 bài code thiếu nhi", "")
    assert [d for d in html.unescape(re.sub(r"<[^>]+>", "\n", trang)).split("\n") if _VIET.search(d) and "Vũ Duy Khánh" not in d and "Dương Thiên Tứ" not in d] == []


def test_sitemap_va_robots(monkeypatch):
    monkeypatch.setenv("DIA_CHI_WEB", "https://vi-du.example/")
    c = app.test_client()
    url = [u.text for u in ET.fromstring(c.get("/sitemap.xml").text).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert len(url) == len(set(url)) > len(DANH_MUC) + len(BAI_TAP) + len(CTF) and all(u.startswith("https://vi-du.example/") for u in url)
    assert all(c.get(u.removeprefix("https://vi-du.example")).status_code == 200 for u in url[::25] + url[:12])
    robots = c.get("/robots.txt").text
    assert "Sitemap: https://vi-du.example/sitemap.xml" in robots and "Disallow: /tai-khoan\n" in robots


def test_the_chia_se():
    trang = app.test_client().get("/thuat-toan?algo=lis&chay=1&lang=en").text
    assert '<link rel="canonical" href="http://localhost/thuat-toan?algo=lis&amp;lang=en" />' in trang
    assert 'hreflang="vi" href="http://localhost/thuat-toan?algo=lis"' in trang and "/static/chia-se.png" in trang
    dau = (Path(app.static_folder) / "chia-se.png").read_bytes()[16:24]
    assert struct.unpack(">II", dau) == (1200, 630)


def test_bao_loi(monkeypatch):
    c, chu = app.test_client(), "Hình bị lệch " + uuid.uuid4().hex
    assert 'value="/thuat-toan?algo=lis"' in c.get("/bao-loi?trang=/thuat-toan?algo%3Dlis").text
    for xau in ("//evil.example", "https://evil.example", "/\\evil.example", "javascript:alert(1)", "/a b"):
        assert 'name="trang" value="/"' in c.get("/bao-loi", query_string={"trang": xau}).text
    assert c.post("/bao-loi", data={"noi_dung": "ngắn"}).status_code == 400
    assert c.post("/bao-loi", data={"noi_dung": chu, "trang": "/ctf"}).status_code == 200
    assert tuple(tai_khoan._chay("SELECT trang, noi_dung FROM bao_loi ORDER BY id DESC")) == ("/ctf", chu) or tai_khoan._ho
    monkeypatch.setattr(tai_khoan, "con_luot_dat_lai", lambda *a: False)
    assert "10 tin hôm nay" in c.post("/bao-loi?lang=vi", data={"noi_dung": chu}).text


def test_chan_trang_co_o_moi_trang():
    c = app.test_client()
    for u in ("/", "/thuat-toan?algo=lis", "/bai-tap", "/bai-tap/bt25", "/ctf", "/ctf/ctf_xor", "/lo-trinh", "/cai-dat", "/tai-lieu", "/dang-nhap", "/rieng-tu"):
        assert 'href="/rieng-tu"' in c.get(u).text and "/bao-loi?trang=/" in c.get(u).text, u


def test_tep_xac_minh_google():
    c = app.test_client()
    tep = "google2d4199f4563e00ff.html"
    r = c.get(f"/{tep}")
    assert (r.status_code, r.text) == (200, f"google-site-verification: {tep}")
    assert f"Allow: /{tep}\n" in c.get("/robots.txt").text       # "Disallow: /google" chặn cả tệp này nếu không mở riêng
