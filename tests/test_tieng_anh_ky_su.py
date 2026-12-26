"""Tiếng Anh cho kĩ sư: đủ dữ liệu cho phần kiểm tra và trang hiện đúng."""
import html

import pytest

import tai_khoan
from app import app
from mon import KHOA_TIENG_ANH
from tieng_anh_ky_su import BAI


def test_du_12_bai_va_luu_duoc_tien_trinh():
    assert len(BAI) == 12 == len(KHOA_TIENG_ANH)
    assert set(KHOA_TIENG_ANH.values()) == set(BAI) and set(KHOA_TIENG_ANH) <= set(tai_khoan.MUC)


@pytest.mark.parametrize("khoa", BAI)
def test_bai(khoa):
    b = BAI[khoa]
    tu = [t for t, *_ in b["tu"]]
    assert len(b["doc"]) >= 2 and len(tu) >= 8 and len(set(tu)) == len(tu)
    for t, nghia, dn, vd in b["tu"]:
        assert t and nghia and vd.count("*") == 2 and vd.split("*")[1].strip(), (t, vd)      # đúng một chỗ khoét
        assert t.lower() not in dn.lower().split(), (t, dn)                                     # định nghĩa không lộ đáp án
    trang = html.unescape(app.test_client().get(f"/tieng-anh/{khoa}?lang=vi").text)
    assert b["ten"] in trang and all(en in trang for en, _ in b["doc"]) and all(t in trang for t in tu)


def test_khong_co_bai():
    assert app.test_client().get("/tieng-anh/khong-co").status_code == 404
