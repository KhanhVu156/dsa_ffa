"""Lịch học hằng tuần, xác nhận qua email và luồng gửi nhắc."""
import re
import threading
import time
import uuid
from datetime import datetime

import pytest

import lich_hoc
import tai_khoan
from app import app, duong_dan_nhac, gui_nhac
from tests.test_tai_khoan import MK, gui, may

GIO = 3600
T2_20H = int(datetime(2027, 1, 4, 20, 0, tzinfo=lich_hoc.VN).timestamp())        # một Thứ Hai


@pytest.fixture
def nd(monkeypatch):
    """(trình duyệt đã đăng nhập, tài khoản); mỗi test một bảng lịch trống."""
    c, email = may(), f"{uuid.uuid4().hex}@example.com"
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    tai_khoan._chay("DELETE FROM lich_hoc")
    monkeypatch.setattr("app.threading.Thread", lambda target, args: type("T", (), {"start": lambda _: target(*args)})())
    return c, tai_khoan.tim(email)


def them(c, thu=(0,), gio="20:00", truoc=30, chuong=""):
    return gui(c, "/lich-hoc", viec="them", thu=list(thu), gio=gio, truoc=truoc, chuong=chuong)


def dat_buoi(uid, bat_dau=T2_20H, truoc=30):
    tai_khoan._chay("INSERT INTO lich_hoc (nguoi_dung, bat_dau, truoc, chuong, lang) VALUES (?, ?, ?, '', 'vi')", uid, bat_dau, truoc)
    lich_hoc.dat_nhac(uid, 1)


def test_buoi_toi_dung_thu_gio():
    for lech in range(0, lich_hoc.TUAN, 5 * GIO + 7):
        for thu, gio in ((0, "20:00"), (3, "00:00"), (6, "23:59")):
            nay = T2_20H + lech
            luc = lich_hoc.buoi_toi(thu, gio, nay)
            assert nay < luc <= nay + lich_hoc.TUAN and lich_hoc.thu_gio({"bat_dau": luc}) == (thu, gio)


def test_dat_xac_nhan_nhac_roi_tat(nd, capsys):
    c, tk = nd
    assert them(c, (0, 2)).status_code == 302
    link = re.search(r"/nhac-lich\?\S+", capsys.readouterr().out)[0]
    them(c, (4,))
    assert "/nhac-lich" not in capsys.readouterr().out                    # chỉ buổi đầu mới tự gửi email xác nhận
    assert [lich_hoc.thu_gio(b)[0] for b in lich_hoc.cua(tk["id"])] == [0, 2, 4]

    toi = lich_hoc.cua(tk["id"])[0]["bat_dau"]
    da_gui = []
    lich_hoc.nhac(da_gui.append, toi)
    assert da_gui == []                                                    # chưa xác nhận thì không gửi
    may().get(link)
    assert not lich_hoc.dang_bat(tk["id"])                                 # máy quét thư chỉ mở liên kết, không bấm nút
    assert may().post(link).status_code == 200 and lich_hoc.dang_bat(tk["id"])
    assert tk["email"] in c.get("/lich-hoc").text

    tat = re.search(r'href="(/nhac-lich[^"]+)"', c.get("/lich-hoc").text)[1].replace("&amp;", "&")
    may().post(tat)
    assert not lich_hoc.dang_bat(tk["id"])
    assert may().get("/nhac-lich?ma=gia").status_code == 400


def test_nhac_dung_gio_mot_lan_moi_tuan(nd):
    uid, da_gui = nd[1]["id"], []
    dat_buoi(uid)
    nhac = lambda luc: lich_hoc.nhac(lambda b: da_gui.append(b["bat_dau"]), luc)
    assert nhac(T2_20H - GIO) == GIO // 2 and da_gui == []
    assert nhac(T2_20H - GIO // 2) == lich_hoc.TUAN and da_gui == [T2_20H]
    nhac(T2_20H)
    assert da_gui == [T2_20H]
    nhac(T2_20H + 3 * lich_hoc.TUAN + 2 * GIO)                             # web ngủ ba tuần: không nhắc muộn
    assert da_gui == [T2_20H] and lich_hoc.cua(uid)[0]["bat_dau"] == T2_20H + 4 * lich_hoc.TUAN


def test_gui_hong_thi_thu_lai(nd):
    dat_buoi(nd[1]["id"])
    da_gui = []

    def hong(b):
        raise OSError("Brevo lỗi")
    assert lich_hoc.nhac(hong, T2_20H - 60) == 60
    lich_hoc.nhac(da_gui.append, T2_20H)
    assert len(da_gui) == 1


def test_hai_may_chu_chi_gui_mot_lan(nd, monkeypatch):
    monkeypatch.undo()                                                     # cần threading.Thread thật
    dat_buoi(nd[1]["id"])
    da_gui, cung_luc = [], threading.Barrier(2)

    def chay():
        cung_luc.wait()
        lich_hoc.nhac(da_gui.append, T2_20H)
    luong = [threading.Thread(target=chay) for _ in range(2)]
    for x in luong:
        x.start()
    for x in luong:
        x.join()
    assert len(da_gui) == 1


def test_email_nhac(nd, monkeypatch):
    c, tk = nd
    thu = []
    monkeypatch.setattr(tai_khoan, "BREVO_API_KEY", "x")
    monkeypatch.setattr(tai_khoan, "EMAIL_GUI", "a@b.c")
    monkeypatch.setattr(tai_khoan, "gui_email", lambda *a: thu.append(a))
    monkeypatch.setenv("DIA_CHI_WEB", "https://that.example/")
    dau, hai = list(dict(lich_hoc.CHUONG_TAT)["Chương 7 · Cây"])[:2]
    c.post("/api/tien-trinh", json={dau: {"xong": True, "luc": 5}})
    c.get("/?lang=en")
    them(c, chuong="Chương 7 · Cây")
    lich_hoc.dat_nhac(tk["id"], 1)
    lich_hoc.nhac(gui_nhac, lich_hoc.cua(tk["id"])[0]["bat_dau"])
    den, tieu_de, loi_dan, lien_ket, chan, nut = thu[-1]
    assert (den, tieu_de) == (tk["email"], "Study reminder: Monday, 20:00") and "Next lesson:" in loi_dan and nut == "Start the lesson"
    assert lien_ket == f"https://that.example/thuat-toan?lang=en&algo={hai}"
    assert chan[1].startswith("https://that.example/nhac-lich?ma=")
    may().post(chan[1].removeprefix("https://that.example"))
    assert not lich_hoc.dang_bat(tk["id"])


def test_nhap_sai_va_tran(nd):
    c, tk = nd
    for sai in ({"thu": ()}, {"thu": (7,)}, {"gio": "24:00"}, {"gio": "٢٠:00"}, {"truoc": 5}, {"chuong": "lạ"}):
        assert them(c, **sai).status_code == 400, sai
    assert them(c, range(7)).status_code == them(c, range(7), "06:00").status_code == 302
    assert them(c, (1,), "07:00").status_code == 400
    assert them(c, (1,), "06:00", 60).status_code == 302                   # trùng giờ: thay buổi cũ
    assert len(lich_hoc.cua(tk["id"])) == 14


def test_xoa_chi_buoi_cua_minh(nd):
    c, tk = nd
    them(c)
    ma = lich_hoc.cua(tk["id"])[0]["id"]
    khac = may()
    gui(khac, "/dang-ky", email=f"{uuid.uuid4().hex}@example.com", mat_khau=MK)
    gui(khac, "/lich-hoc", viec="xoa", ma=ma)
    assert lich_hoc.cua(tk["id"])
    gui(c, "/lich-hoc", viec="xoa", ma=ma)
    assert not lich_hoc.cua(tk["id"])


def test_khach_va_gioi_han_xin_xac_nhan(nd):
    assert may().get("/lich-hoc").headers["Location"] == "/dang-nhap"
    assert [gui(nd[0], "/lich-hoc", viec="xac_nhan").status_code for _ in range(6)] == [302] * 5 + [429]


def test_luong_nen_thuc_day_khi_co_buoi_moi(nd, monkeypatch):
    monkeypatch.undo()                                                     # cần threading.Thread thật
    da_gui = threading.Event()
    lich_hoc.chay_nen(lambda b: da_gui.set())
    time.sleep(0.2)
    dat_buoi(nd[1]["id"], int(time.time()) + 60)
    assert da_gui.wait(5)
    tai_khoan._chay("DELETE FROM lich_hoc")


def test_tieng_anh(nd):
    from tests.test_tieng_anh_va_hinh import con_viet
    c, tk = nd
    them(c, range(7))
    with app.test_request_context():
        link = [duong_dan_nhac(tk["id"], i, "en") for i in (0, 1)]
    for url in ("/lich-hoc?lang=en", *link):
        trang = re.sub(r"(?s)<(?:script|a [^>]*hreflang).*?</(?:script|a)>", "", c.get(url).text)
        assert con_viet(re.sub(r"<[^>]+>", "\n", trang)) == []
