"""Chủ tự xoá tài khoản, và dọn tài khoản bỏ không: luôn báo trước hai lần, không bao giờ xoá khi chưa báo được."""
import re
import time
import uuid

import pytest

import app as ung_dung
import lich_hoc
import tai_khoan
from app import app
from tai_khoan import NGAY
from tests.test_tai_khoan import MK, gui, may

NAY = int(time.time())


def don_dep(gui, luc, da_toi=lambda nd: True):
    return tai_khoan.don_bo_khong(gui, luc, da_toi)


@pytest.fixture
def nd():
    """(trình duyệt đã đăng nhập, id, email); mọi tài khoản khác bị dọn khỏi bảng để đếm được."""
    c, email = may(), f"{uuid.uuid4().hex}@example.com"
    tai_khoan._tao_bang()
    for bang in ("nguoi_dung", "lich_hoc", "nhac_lich", "luot_dat_lai"):
        tai_khoan._chay(f"DELETE FROM {bang}")
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    return c, tai_khoan.tim(email)["id"], email


def bo_khong(uid, ngay):
    tai_khoan._chay("UPDATE nguoi_dung SET lan_cuoi = ? WHERE id = ?", NAY - ngay * NGAY, uid)


def test_chu_tu_xoa(nd):
    c, uid, email = nd
    lich_hoc.them(uid, {0}, "20:00", 30, "", "vi")
    lich_hoc.dat_nhac(uid, 1)
    assert gui(c, "/tai-khoan", viec="xoa", mat_khau="sai mat khau").status_code == 400 and tai_khoan.lay(uid)
    r = gui(c, "/tai-khoan", viec="xoa", mat_khau=MK)
    assert r.status_code == 200 and email not in r.text
    assert not tai_khoan.lay(uid) and not lich_hoc.cua(uid) and not lich_hoc.dang_bat(uid)
    assert c.get("/tai-khoan").status_code == 302


def test_bao_hai_lan_roi_moi_xoa(nd):
    _, uid, email = nd
    lich_hoc.them(uid, {0}, "20:00", 30, "", "vi")
    thu, don = [], lambda ngay: don_dep(lambda n, con: thu.append((n["email"], con)), NAY + ngay * NGAY)
    bo_khong(uid, 0)
    nhat_ky = {}
    for ngay in range(0, 32):
        truoc = len(thu)
        if don(ngay):
            nhat_ky[ngay] = "xoa"
        elif len(thu) > truoc:
            nhat_ky[ngay] = thu[-1]
    assert nhat_ky == {23: (email, 7), 29: (email, 1), 30: "xoa"}
    assert not tai_khoan.lay(uid) and not lich_hoc.cua(uid)


def test_web_ngu_lau_van_phai_bao_du_hai_lan(nd):
    _, uid, _ = nd
    bo_khong(uid, 400)
    thu, don = [], lambda ngay: don_dep(lambda n, con: thu.append(con), NAY + ngay * NGAY)
    assert [don(0), don(1), don(5), don(6), don(6.5), don(7)] == [0, 0, 0, 0, 0, 1] and thu == [7, 1]


def test_gui_hong_thi_khong_xoa_va_khong_chan_nguoi_sau(nd):
    _, uid, _ = nd
    khac = tai_khoan.tao(f"{uuid.uuid4().hex}@example.com", MK)["id"]
    bo_khong(uid, 90), bo_khong(khac, 80)
    def hong(n, con):
        if n["id"] == uid:
            raise OSError("Brevo từ chối")
    for ngay in range(0, 12):
        don_dep(hong, NAY + ngay * NGAY)
    assert tai_khoan.lay(uid)["so_nhac"] == 0 and not tai_khoan.lay(khac)


def test_dang_nhap_lai_hoac_bam_giu_thi_dem_lai(nd, monkeypatch):
    c, uid, email = nd
    lien_ket = []
    monkeypatch.setattr(ung_dung, "gui_hoac_in", lambda den, tieu_de, loi_dan, duong_dan, nut: lien_ket.append((den, tieu_de, duong_dan)))
    bo_khong(uid, 25)
    don_dep(ung_dung.gui_bao_xoa, NAY)
    (den, tieu_de, duong_dan), = lien_ket
    assert den == email and "7 ngày" in tieu_de and "7 day" in tieu_de
    assert may().get(duong_dan).status_code == 200 and tai_khoan.lay(uid)["so_nhac"] == 1     # máy quét thư chỉ mở liên kết
    assert may().post(duong_dan).status_code == 200
    n = tai_khoan.lay(uid)
    assert n["so_nhac"] == 0 and n["lan_cuoi"] >= NAY
    assert may().post(re.sub(r"ma=.", "ma=x", duong_dan)).status_code == 400

    bo_khong(uid, 25)
    don_dep(ung_dung.gui_bao_xoa, NAY)
    c.get("/")                                                                                # mở trang khi còn phiên cũng tính
    assert tai_khoan.lay(uid)["so_nhac"] == 0 and don_dep(ung_dung.gui_bao_xoa, NAY + 8 * NGAY) == 0


def test_thu_khong_toi_noi_thi_giu_toi_180_ngay(nd):
    """Email gõ sai: Brevo nhận thư nhưng không giao được, chủ tài khoản không hề được báo."""
    _, uid, _ = nd
    bo_khong(uid, 0)
    don = lambda ngay: don_dep(lambda n, con: None, NAY + ngay * NGAY, lambda n: False)
    assert [don(n) for n in (23, 29, 30, 60, 179)] == [0] * 5 and tai_khoan.lay(uid)
    assert don(180) == 1


def test_hoi_brevo_thu_da_toi(nd, monkeypatch):
    import io
    hoi = []
    def mo(yc, timeout):
        hoi.append(yc.full_url)
        if len(hoi) == 3:
            raise OSError("mất mạng")
        return io.BytesIO([b'{"events": [{"event": "delivered"}]}', b'{}'][len(hoi) - 1])
    monkeypatch.setattr(tai_khoan, "BREVO_API_KEY", "x")
    monkeypatch.setattr(tai_khoan.urllib.request, "urlopen", mo)
    n = {"email": "a+b@example.com", "nhac_luc": 1798243200}
    assert [tai_khoan.thu_da_toi(n) for _ in range(3)] == [True, False, False]
    assert "email=a%2Bb%40example.com&event=delivered&startDate=2026-12-26" in hoi[0]


def test_quay_lai_dung_luc_dang_don(nd):
    _, uid, _ = nd
    bo_khong(uid, 25)
    don_dep(lambda n, con: tai_khoan.ghi_hoat_dong({**dict(n), "lan_cuoi": 0}), NAY)
    assert tai_khoan.lay(uid)["so_nhac"] == 0


def test_han_muc_email_moi_ngay(nd, monkeypatch):
    monkeypatch.setattr(tai_khoan, "MAX_THU_DON", 2)
    for _ in range(4):
        bo_khong(tai_khoan._chay("INSERT INTO nguoi_dung (email, mat_khau) VALUES (?, 'x') RETURNING id", uuid.uuid4().hex)["id"], 50)
    thu = []
    don_dep(lambda n, con: thu.append(n), NAY)
    don_dep(lambda n, con: thu.append(n), NAY)
    assert len(thu) == 2


def test_khong_co_email_thi_khong_don(monkeypatch):
    luong = []
    monkeypatch.setattr(ung_dung.threading, "Thread", lambda target, **_: type("T", (), {"start": lambda _: luong.append(target)})())
    monkeypatch.setattr(ung_dung.lich_hoc, "chay_nen", lambda gui: None)
    monkeypatch.setattr(ung_dung.logging.getLogger(), "handlers", [])     # bộ ghi lỗi gắn vào đây không được ở lại
    monkeypatch.setitem(app.config, "TAI_KHOAN", True)
    monkeypatch.setattr(ung_dung, "cau_hinh_email", lambda: (None, False))
    ung_dung.khoi_dong_nhac()
    assert luong == []
    monkeypatch.setattr(ung_dung, "cau_hinh_email", lambda: ("https://x", True))
    ung_dung.khoi_dong_nhac()
    assert luong == [ung_dung.don_tai_khoan]


@pytest.mark.skipif(bool(tai_khoan._ho), reason="chỉ SQLite")
def test_nang_cap_bang_cu(tmp_path, monkeypatch):
    """Cơ sở dữ liệu có từ trước: thêm cột, tài khoản cũ được tính từ hôm nay chứ không bị coi là bỏ không."""
    import sqlite3
    tep = tmp_path / "cu.db"
    with sqlite3.connect(tep) as db:
        db.execute("CREATE TABLE nguoi_dung (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE, mat_khau TEXT NOT NULL, tien_trinh TEXT NOT NULL DEFAULT '{}')")
        db.execute("INSERT INTO nguoi_dung (email, mat_khau) VALUES ('cu@example.com', 'x')")
    monkeypatch.setattr(tai_khoan, "DATABASE", str(tep))
    tai_khoan._tao_bang.cache_clear()
    try:
        thu = []
        assert don_dep(lambda *a: thu.append(a), time.time()) == 0 and thu == []
        assert tai_khoan.tim("cu@example.com")["lan_cuoi"] >= NAY
        tai_khoan._tao_bang.cache_clear()
        assert tai_khoan.tim("cu@example.com")["tien_trinh"] == "{}"         # chạy lại lần nữa không lỗi
    finally:
        tai_khoan._tao_bang.cache_clear()
