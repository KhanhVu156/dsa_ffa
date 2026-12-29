"""Đăng ký, đăng nhập, quên và đặt lại mật khẩu, đồng bộ tiến trình.
Chạy với PostgreSQL thật: TEST_DATABASE_URL=postgresql://... pytest tests/test_tai_khoan.py"""
import json
import os
import re
import subprocess
import sys
import uuid

import pytest

import tai_khoan
import tinh_toan
from app import _dia_chi_redis, app, kiem_tra_db, ky_dat_lai, loi_co_so_du_lieu

MK = "mat-khau-1"


def may(ip=None):
    """Một trình duyệt mới; mỗi máy một IP để giới hạn theo ngày không dính giữa các test."""
    c = app.test_client()
    c.environ_base["REMOTE_ADDR"] = ip or uuid.uuid4().hex
    return c


@pytest.fixture
def c():
    return may()


@pytest.fixture
def email():
    return f"{uuid.uuid4().hex}@example.com"


def gui(c, url, **o):
    return c.post(url, data=o)


def dong_bo(c):
    return json.loads(re.search(r'id="tai-khoan">(.*?)</script>', c.get("/").text)[1])


def test_dang_ky_dang_xuat_dang_nhap(c, email):
    assert dong_bo(c) == {"id": None}
    assert gui(c, "/dang-ky", email=f" {email.upper()} ", mat_khau=MK).status_code == 302
    assert email in c.get("/").text and c.get("/").headers["Cache-Control"] == "no-store"
    assert MK not in tai_khoan.tim(email)["mat_khau"]
    gui(c, "/dang-xuat")
    assert dong_bo(c) == {"id": None}
    assert gui(c, "/dang-ky", email=email, mat_khau=MK).status_code == 400
    assert gui(c, "/dang-nhap", email=email, mat_khau="sai-mat-khau").status_code == 400
    assert gui(c, "/dang-nhap", email="la" + email, mat_khau=MK).status_code == 400
    assert gui(c, "/dang-nhap", email=email, mat_khau=MK).status_code == 302
    assert dong_bo(c)["id"]


@pytest.mark.parametrize("e,mk", [("khong-phai-email", MK), ("a@b.c", "ngan"), ("a@b.c", "x" * 129), ("a@b.c" + "c" * 250, MK)])
def test_dang_ky_sai(c, e, mk):
    assert gui(c, "/dang-ky", email=e, mat_khau=mk).status_code == 400
    assert dong_bo(c) == {"id": None}


def test_quen_va_dat_lai_mat_khau(c, email, capsys):
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    khach = may()
    co, khong = gui(khach, "/quen-mat-khau", email=email), None
    lien_ket = re.search(r"http://localhost(/dat-lai-mat-khau\S+)", capsys.readouterr().out)[1]
    khong = gui(khach, "/quen-mat-khau", email="la" + email)
    assert "dat-lai" not in capsys.readouterr().out
    bo_nonce = lambda r: re.sub(r'nonce="[^"]+"', "", r.text)
    assert co.status_code == khong.status_code == 200 and bo_nonce(co) == bo_nonce(khong)     # không lộ email nào có tài khoản

    assert khach.get(lien_ket).status_code == 200
    assert gui(khach, lien_ket, mat_khau="ngan").status_code == 400
    assert gui(khach, lien_ket, mat_khau="mat-khau-2").status_code == 302
    assert dong_bo(khach)["id"]
    assert dong_bo(c) == {"id": None}                                   # phiên cũ bị đăng xuất
    assert gui(khach, lien_ket, mat_khau="mat-khau-3").status_code == 400     # chỉ dùng được một lần
    assert gui(c, "/dang-nhap", email=email, mat_khau=MK).status_code == 400
    assert gui(c, "/dang-nhap", email=email, mat_khau="mat-khau-2").status_code == 302


def test_toi_da_5_lan_dat_lai_mot_ngay(email, monkeypatch):
    xin = lambda c, e: gui(c, "/quen-mat-khau", email=e).status_code
    assert [xin(may(), email) for _ in range(6)] == [200] * 5 + [429]             # một email, nhiều máy
    mot_nguoi = [may(f"2001:db8:{email[:4]}:{email[4:8]}::{i}") for i in range(1, 7)]
    assert [xin(c, f"{i}{email}") for i, c in enumerate(mot_nguoi)] == [200] * 5 + [429]   # một dải IPv6, nhiều email
    assert "quá 5 lần" in gui(mot_nguoi[0], "/quen-mat-khau", email=email).text

    class NgayMai(tai_khoan.datetime):
        @classmethod
        def now(cls, tz=None):
            return super().now(tz) + tai_khoan.timedelta(days=1)
    monkeypatch.setattr(tai_khoan, "datetime", NgayMai)
    assert xin(mot_nguoi[0], email) == 200


def test_lien_ket_sai_hoac_het_han(c, email, monkeypatch):
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    nd = tai_khoan.tim(email)
    ma = ky_dat_lai.dumps([nd["id"], tai_khoan.dau(nd)])
    assert c.get("/dat-lai-mat-khau?ma=" + ma).status_code == 200
    monkeypatch.setattr("app.HAN_DAT_LAI", -1)
    for m in (ma, ma + "x", ""):
        assert c.get("/dat-lai-mat-khau?ma=" + m).status_code == 400


def test_email_khong_dung_ten_mien_tu_host(c, email, monkeypatch):
    da_gui = []
    monkeypatch.setattr(tai_khoan, "BREVO_API_KEY", "x")
    monkeypatch.setattr(tai_khoan, "EMAIL_GUI", "a@b.c")
    monkeypatch.setattr(tai_khoan, "gui_email", lambda *a: da_gui.append(a))
    monkeypatch.setattr("app.threading.Thread", lambda target, args: type("T", (), {"start": lambda _: target(*args)})())
    monkeypatch.setenv("DIA_CHI_WEB", "https://that.example/")
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    c.post("/quen-mat-khau", data={"email": email}, headers={"Host": "ke-gian.example"})
    assert [x[0] for x in da_gui] == [email] * 2 and da_gui[1][3].startswith("https://that.example/dat-lai-mat-khau?ma=")
    assert da_gui[0][3].startswith("https://that.example/xac-minh?ma=")


def test_dong_bo_tien_trinh(c, email):
    api = lambda o: c.post("/api/tien-trinh", json=o).status_code
    assert api({}) == 401
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    assert api({"noi_bot": {"xong": True, "luc": 5, "dung": 9, "tong": 2}, "la": {"xong": True, "luc": 5}, "lcs": 1}) == 204
    assert api([]) == 400
    api({"noi_bot": {"xong": False, "luc": 4, "dung": 0, "tong": 1}})        # máy khác gửi bản cũ
    assert dong_bo(c)["tien_trinh"] == {"noi_bot": {"xong": True, "luc": 5, "dung": 2, "tong": 2}}
    api({"noi_bot": {"xong": False, "luc": 6, "tong": "x"}})
    assert dong_bo(c)["tien_trinh"]["noi_bot"] == {"xong": False, "luc": 6, "dung": 2, "tong": 2}


def test_chan_trang_khac_gui_ho(c, email):
    r = c.post("/dang-ky", data={"email": email, "mat_khau": MK}, headers={"Sec-Fetch-Site": "cross-site"})
    assert r.status_code == 403 and tai_khoan.tim(email) is None


def test_do_mat_khau_bi_chan(c, email, monkeypatch):
    monkeypatch.setattr(tinh_toan, "BAT", True)
    tinh_toan._thung.clear()
    ma = [gui(c, "/dang-nhap", email=email, mat_khau="sai").status_code for _ in range(12)]
    assert ma[:10] == [400] * 10 and ma[-1] == 429


def test_mat_co_so_du_lieu_van_hoc_duoc(c, email, monkeypatch):
    gui(c, "/dang-ky", email=email, mat_khau=MK)

    def hong(*_):
        raise tai_khoan.LOI_DB[-1]("mất kết nối")
    monkeypatch.setattr(tai_khoan, "_chay", hong)
    r = c.get("/thuat-toan")
    assert r.status_code == 200 and 'id="tai-khoan"' not in r.text         # trình duyệt không xoá tiến trình đang có
    assert c.post("/api/tien-trinh", json={}).status_code == 503


def test_tat_phan_tai_khoan(c, monkeypatch):
    monkeypatch.setitem(app.config, "TAI_KHOAN", False)
    assert c.get("/dang-ky").status_code == 404
    assert "/dang-ky" not in c.get("/").text and c.get("/thuat-toan").status_code == 200


@pytest.mark.parametrize("url", ["/dang-ky", "/dang-nhap", "/quen-mat-khau", "/dat-lai-mat-khau", "/"])
def test_tieng_anh(url):
    from tests.test_tieng_anh_va_hinh import con_viet
    trang = app.test_client().get(url + "?lang=en").text
    trang = re.sub(r"(?s)<(?:script|a [^>]*hreflang|footer).*?</(?:script|a|footer)>", "", trang)
    assert con_viet(re.sub(r"<[^>]+>", "\n", trang)) == []


def test_doc_chuoi_ket_noi():
    u = 'postgresql://u:p@ep-x-pooler.aws.neon.tech/neondb?sslmode=require&channel_binding=require'
    for dan in (u, f' {u}\n', f"'{u}'", f'"{u}"', f"psql '{u}'", f'DATABASE_URL={u}'):
        assert tai_khoan._dia_chi_db(dan) == u
    assert tai_khoan._dia_chi_db(None) == tai_khoan._dia_chi_db('  ') == ''


def test_doc_dia_chi_redis():
    u = 'rediss://default:mk@a-b.upstash.io:6379'
    for dan in (u, f'"{u}"', 'redis-cli --tls -u redis://default:mk@a-b.upstash.io:6379',
                'rediss://default:<redis-cli --tls -u redis://default:mk@a-b.upstash.io:6379>@a-b.upstash.io:6379'):
        assert _dia_chi_redis(dan) == u
    assert _dia_chi_redis('redis://redis:6379/0') == 'redis://redis:6379/0' and not _dia_chi_redis(None)


def test_vi_sao_khong_noi_khong_lo_mat_khau():
    vi_sao = tai_khoan.vi_sao_khong_noi
    assert vi_sao() is None
    assert 'Show password' in vi_sao('postgresql://u:****@h/db') and 'Show password' in vi_sao('postgresql://u@h/db')
    assert 'không đúng dạng' in vi_sao('bimat123') and 'bimat123' not in vi_sao('bimat123')
    ly_do = vi_sao('postgresql://u:bimat123@127.0.0.1:1/db')
    assert '127.0.0.1' in ly_do and 'bimat123' not in ly_do


def test_trang_loi_ghi_ma_loi_database(monkeypatch, capsys):
    monkeypatch.setitem(app.config, 'MA_LOI_DB', None)
    monkeypatch.setattr(tai_khoan, 'DATABASE_URL', 'postgresql://u:bimat123@khong-co.invalid/db')
    kiem_tra_db()
    assert 'DB-SAI-MAY-CHU' in (ra := capsys.readouterr().out) and 'bimat123' not in ra
    with app.test_request_context('/hoi-dap'):
        tra_loi, ma, _ = loi_co_so_du_lieu(None)
    assert ma == 503 and tra_loi.get_data(as_text=True).endswith('[DB-SAI-MAY-CHU]')


def test_chua_mo_ket_noi_luc_nap_ma():
    """gunicorn --preload nạp mã rồi mới tách tiến trình: pool mở sớm thì luồng của nó chết theo và mọi kết nối đều hết giờ."""
    ma = 'import tai_khoan, threading; assert tai_khoan._ho.closed and threading.active_count() == 1'
    subprocess.run([sys.executable, '-c', ma], check=True, timeout=30, env={**os.environ, 'DATABASE_URL': 'postgresql://u:p@h/db'})


def test_khuon_email():
    from html.parser import HTMLParser
    t = tai_khoan.than_email("Đặt <b>", "dòng 1\nx < y", 'https://that.example/a?ma=1&lang="en', ("Tắt", "https://that.example/tat"), "Nút & chữ")
    the = []
    doc = HTMLParser()
    doc.handle_starttag = lambda ten, ds: the.append((ten, dict(ds)))
    doc.feed(t)
    lien_ket = [d["href"] for ten, d in the if ten == "a"]
    assert lien_ket == ["https://that.example/", *['https://that.example/a?ma=1&lang="en'] * 2, "https://that.example/tat"]
    assert "Đặt &lt;b&gt;" in t and "x &lt; y" in t and "Nút &amp; chữ" in t and "b" not in [ten for ten, _ in the]
    assert [d["src"] for ten, d in the if ten == "img"] == ["https://that.example/static/icon.png"]
