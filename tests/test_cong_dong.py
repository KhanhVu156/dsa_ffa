"""Xác minh và đổi email, đăng nhập Google, xếp hạng, hỏi đáp, trang quản trị, ghi lỗi, sao lưu."""
import base64
import io
import json
import logging
import re
import time
import uuid
import zipfile
from datetime import date
from urllib.parse import parse_qs, urlsplit

import pytest

import app as ung_dung
import cong_dong
import tai_khoan
import van_hanh
from app import app
from tests.test_tai_khoan import MK, gui, may
from thuat_toan import ctf


@pytest.fixture(autouse=True)
def chay_ngay(monkeypatch):
    monkeypatch.setattr(ung_dung.threading, "Thread", lambda target, args=(), **_: type("T", (), {"start": lambda _: target(*args)})())


def nguoi(ten="", xac_minh=True):
    """(trình duyệt đã đăng nhập, id, email)"""
    c, email = may(), f"{uuid.uuid4().hex}@example.com"
    gui(c, "/dang-ky", email=email, mat_khau=MK)
    uid = tai_khoan.tim(email)["id"]
    if xac_minh:
        tai_khoan.xac_minh(uid, email, email)
    if ten:
        assert cong_dong.dat_ten(uid, ten) is None
    return c, uid, email


la = lambda: "u" + uuid.uuid4().hex[:12]
lien_ket = lambda capsys: re.findall(r"/xac-minh\?\S+", capsys.readouterr().out)


# ---------- Email ----------
def test_xac_minh_khi_dang_ky(capsys):
    c, uid, email = nguoi(xac_minh=False)
    link, = lien_ket(capsys)
    assert "chưa được xác minh" in c.get("/").text
    assert may().get(link).status_code == 200 and not tai_khoan.lay(uid)["da_xac_minh"]     # máy quét thư chỉ mở
    assert may().post(link).status_code == 200 and tai_khoan.lay(uid)["da_xac_minh"]
    assert "chưa được xác minh" not in c.get("/").text
    assert may().get("/xac-minh?ma=x").status_code == 400


def test_doi_email(capsys):
    c, uid, email = nguoi(xac_minh=False)
    cu, = lien_ket(capsys)
    moi = "moi" + email
    assert gui(c, "/tai-khoan", viec="email", email=moi, mat_khau="sai mat khau").status_code == 400 and lien_ket(capsys) == []
    assert gui(c, "/tai-khoan", viec="email", email="khong-phai", mat_khau=MK).status_code == 400
    assert gui(c, "/tai-khoan", viec="email", email=nguoi()[2], mat_khau=MK).status_code == 400
    capsys.readouterr()
    assert gui(c, "/tai-khoan", viec="email", email=moi, mat_khau=MK).status_code == 200
    link, = lien_ket(capsys)
    assert tai_khoan.lay(uid)["email"] == email                              # chưa bấm thì chưa đổi
    assert may().post(link).status_code == 200 and tai_khoan.lay(uid)["email"] == moi
    assert may().post(link).status_code == 400 and may().post(cu).status_code == 400     # liên kết cũ không đổi ngược lại được


def test_hai_nguoi_cung_xin_mot_email(capsys):
    a, b = nguoi(), nguoi()
    capsys.readouterr()
    moi = f"{uuid.uuid4().hex}@example.com"
    for c, *_ in (a, b):
        gui(c, "/tai-khoan", viec="email", email=moi, mat_khau=MK)
    x, y = lien_ket(capsys)
    assert may().post(x).status_code == 200 and may().post(y).status_code == 400 and tai_khoan.tim(moi)["id"] == a[1]


# ---------- Google ----------
@pytest.fixture
def google(monkeypatch):
    monkeypatch.setattr(ung_dung, "GOOGLE_ID", "id-cua-toi")
    monkeypatch.setattr(ung_dung, "GOOGLE_SECRET", "bi-mat")

    def vao(c, email, **sua):
        q = parse_qs(urlsplit(c.get("/google").location).query)
        assert q["redirect_uri"] == ["http://localhost/google/ve"]
        tin = {"aud": "id-cua-toi", "iss": "https://accounts.google.com", "nonce": q["nonce"][0], "exp": time.time() + 60, "email": email, "email_verified": True, **sua}
        monkeypatch.setattr(ung_dung, "doi_ma_google", lambda ma: tin)
        return c.get("/google/ve", query_string={"code": "x", "state": q["state"][0]})
    return vao


def test_google_tao_va_vao_lai(google):
    email = f"{uuid.uuid4().hex}@example.com"
    c = may()
    assert google(c, email.upper()).status_code == 302
    nd = tai_khoan.tim(email)
    assert nd["da_xac_minh"] and not tai_khoan.dung_mat_khau(nd, nd["mat_khau"]) and email in c.get("/").text
    assert google(may(), email).status_code == 302 and tai_khoan.tim(email)["id"] == nd["id"]
    assert gui(c, "/tai-khoan", viec="xoa", mat_khau="khac@example.com").status_code == 400
    assert gui(c, "/tai-khoan", viec="xoa", mat_khau=email).status_code == 200 and not tai_khoan.tim(email)


def test_google_giu_mat_khau_neu_da_xac_minh_va_duoi_ke_dang_ky_truoc(google):
    c, uid, email = nguoi()
    google(may(), email)
    assert gui(may(), "/dang-nhap", email=email, mat_khau=MK).status_code == 302
    ke_gian, uid, email = nguoi(xac_minh=False)                               # chưa chứng minh được là chủ email
    google(may(), email)
    assert tai_khoan.tim(email)["id"] == uid and ke_gian.get("/tai-khoan").status_code == 302
    assert gui(may(), "/dang-nhap", email=email, mat_khau=MK).status_code == 400


@pytest.mark.parametrize("sua", [{"aud": "khac"}, {"iss": "https://evil.example"}, {"nonce": "khac"}, {"exp": 1}, {"email_verified": False}, {"email_verified": "true"}])
def test_google_tu_choi_token_sai(google, sua):
    email = f"{uuid.uuid4().hex}@example.com"
    assert google(may(), email, **sua).status_code == 400 and not tai_khoan.tim(email)


def test_google_doi_ma(monkeypatch):
    """Phần gọi Google thật: đúng địa chỉ, đủ tham số, đọc được id_token không có dấu = ở cuối."""
    monkeypatch.setattr(ung_dung, "GOOGLE_ID", "id"), monkeypatch.setattr(ung_dung, "GOOGLE_SECRET", "bi-mat")
    than = base64.urlsafe_b64encode(json.dumps({"email": "đ@example.com"}).encode()).decode().rstrip("=")
    da_goi = []
    monkeypatch.setattr(ung_dung.urllib.request, "urlopen", lambda url, du, timeout: da_goi.append((url, parse_qs(du.decode()))) or io.BytesIO(json.dumps({"id_token": f"a.{than}.c"}).encode()))
    with app.test_request_context():
        assert ung_dung.doi_ma_google("ma/1") == {"email": "đ@example.com"}
    (url, q), = da_goi
    assert url == "https://oauth2.googleapis.com/token"
    assert q == {"code": ["ma/1"], "client_id": ["id"], "client_secret": ["bi-mat"], "redirect_uri": ["http://localhost/google/ve"], "grant_type": ["authorization_code"]}


def test_google_state(google):
    c = may()
    c.get("/google")
    assert c.get("/google/ve?code=x&state=sai").status_code == 400
    assert may().get("/google/ve?code=x").status_code == 400


def test_nut_google_o_ca_hai_khung(monkeypatch):
    monkeypatch.setattr(ung_dung, "GOOGLE_ID", "id"), monkeypatch.setattr(ung_dung, "GOOGLE_SECRET", "bi-mat")
    assert all('href="/google"' in may().get(u).text for u in ("/dang-nhap", "/dang-ky"))


def test_dia_chi_cu_dan_sang_ten_mien_moi(monkeypatch):
    lay = lambda may_chu, u="/thuat-toan?algo=lis&lang=en": app.test_client().get(u, base_url="https://" + may_chu)
    monkeypatch.setenv("RENDER_EXTERNAL_HOSTNAME", "cu.onrender.com")
    assert lay("cu.onrender.com").status_code == 200                              # chưa đổi tên miền
    monkeypatch.setenv("DIA_CHI_WEB", "https://moi.example/")
    assert lay("cu.onrender.com").location == "https://moi.example/thuat-toan?algo=lis&lang=en"
    assert lay("cu.onrender.com", "//xau.example/a").location.startswith("https://moi.example/")
    assert lay("moi.example").status_code == 200
    monkeypatch.setenv("DIA_CHI_WEB", "https://cu.onrender.com")
    assert lay("cu.onrender.com").status_code == 200                              # không tự dẫn vòng về chính nó


def test_khong_cau_hinh_google_thi_an():
    assert may().get("/google").status_code == 404 and "Google" not in may().get("/dang-nhap?lang=vi").text


# ---------- Tên hiển thị, xếp hạng ----------
def test_ten_hien():
    a, b = nguoi(), nguoi()
    ten = la()
    assert gui(a[0], "/tai-khoan", viec="ten", ten=f"  {ten}  ").status_code == 200 and tai_khoan.lay(a[1])["ten_hien"] == ten
    assert gui(b[0], "/tai-khoan", viec="ten", ten=ten.upper()).status_code == 400
    for xau in ("a", "x" * 31, "<b>x</b>", "a\u202eb", "@admin"):
        assert cong_dong.dat_ten(b[1], xau), xau
    assert cong_dong.dat_ten(b[1], "Nguyễn Văn " + la()[:6]) is None and cong_dong.dat_ten(b[1], "") is None


def test_xep_hang_chi_tinh_co_that_va_nguoi_dat_ten():
    tai_khoan._chay("DELETE FROM thanh_tich")
    ten = [la() for _ in range(3)]
    (a, *_), (b, *_), (an, *_) = nguoi(ten[0]), nguoi(ten[1]), nguoi()

    def nop(c, khoa):
        with c.session_transaction() as s:
            uid = s["uid"]
        with app.test_request_context():
            from flask import g, session
            g.nguoi_dung = tai_khoan.lay(uid)
            co = ctf.du_lieu(khoa, ung_dung.hat_ctf())["co"]
        assert c.post(f"/api/ctf/{khoa}/co", json={"nhap": "sai"}).json == {"dung": False}
        assert c.post(f"/api/ctf/{khoa}/co", json={"nhap": co}).json["dung"]
    nop(a, "ctf_cookie"), nop(a, "ctf_cookie"), nop(b, "ctf_rsa"), nop(an, "ctf_rsa")
    assert [(h["ten_hien"], h["diem"], h["so"]) for h in cong_dong.xep_hang()] == [(ten[1], 30, 1), (ten[0], 10, 1)]
    trang = a.get("/ctf/xep-hang").text
    assert trang.index(ten[1]) < trang.index(ten[0])


# ---------- Hỏi đáp ----------
def test_hoi_dap():
    (c, uid, _), (d, *_), (chua, *_), (khong_ten, *_) = nguoi(la()), nguoi(la()), nguoi(la(), xac_minh=False), nguoi()
    chu = "Vì sao <script>alert(1)</script> lại hiện? " + la()
    for x in (may(), chua, khong_ten):
        assert gui(x, "/hoi-dap", noi_dung=chu, bai="lis").status_code == 400
    r = gui(c, "/hoi-dap", noi_dung=chu, bai="lis")
    ma = int(r.location.split("/")[-1])
    trang = may().get(r.location).text
    assert "&lt;script&gt;alert(1)" in trang and "<script>alert" not in trang and "algo=lis" in trang
    assert chu.split()[-1] in may().get("/hoi-dap?bai=lis").text and chu.split()[-1] not in may().get("/hoi-dap?bai=lcs").text
    assert gui(d, f"/hoi-dap/{ma}", noi_dung="Vì trang đã thoát ký tự.").status_code == 302
    assert "Vì trang đã thoát" in may().get(f"/hoi-dap/{ma}").text
    assert gui(d, f"/hoi-dap/{ma}/xoa").status_code == 404 and may().post(f"/hoi-dap/{ma}/xoa").status_code == 404   # không phải bài của mình
    assert gui(c, f"/hoi-dap/{ma}/xoa").status_code == 302 and may().get(f"/hoi-dap/{ma}").status_code == 404
    assert tai_khoan.tat_ca("SELECT * FROM bai_viet WHERE cha = ?", ma) == []
    assert gui(c, "/hoi-dap", noi_dung="ngắn").status_code == 400 and gui(c, "/hoi-dap", noi_dung=chu, bai="la").status_code == 404
    assert [may().get(u).status_code for u in ("/hoi-dap?truoc=999999999999999999999", "/hoi-dap/99999999999999999999", "/hoi-dap/0")] == [200, 404, 404]


def test_hoi_dap_gioi_han_va_phan_trang(monkeypatch):
    c, *_ = nguoi(la())
    monkeypatch.setattr(cong_dong, "MAX_MOI_NGAY", 4)
    monkeypatch.setattr(cong_dong, "MOI_TRANG", 2)
    ma = [gui(c, "/hoi-dap", noi_dung=f"Câu hỏi số {i} đây") for i in range(5)]
    assert [r.status_code for r in ma] == [302] * 4 + [400]
    moi = [b["id"] for b in cong_dong.cau_hoi()]
    assert moi == sorted(moi, reverse=True) and len(moi) == 2 and all(b["id"] < moi[-1] for b in cong_dong.cau_hoi(truoc=moi[-1]))


def test_xoa_tai_khoan_xoa_ca_bai_viet():
    (c, uid, _), (d, *_) = nguoi(la()), nguoi(la())
    ma = int(gui(c, "/hoi-dap", noi_dung="Câu hỏi sẽ bị xoá").location.split("/")[-1])
    gui(d, f"/hoi-dap/{ma}", noi_dung="Trả lời của người khác")
    cong_dong.ghi_co(uid, "ctf_rsa")
    gui(c, "/tai-khoan", viec="xoa", mat_khau=MK)
    assert tai_khoan.tat_ca("SELECT * FROM bai_viet WHERE id = ? OR cha = ?", ma, ma) == [] == tai_khoan.tat_ca("SELECT * FROM thanh_tich WHERE nguoi_dung = ?", uid)


# ---------- Quản trị, ghi lỗi, sao lưu ----------
def test_chi_quan_tri_da_xac_minh_moi_vao_duoc(monkeypatch):
    c, uid, email = nguoi(xac_minh=False)
    monkeypatch.setattr(ung_dung, "QUAN_TRI", email)
    assert c.get("/quan-tri").status_code == 404 == may().get("/quan-tri").status_code == nguoi()[0].get("/quan-tri").status_code
    tai_khoan.xac_minh(uid, email, email)
    assert c.get("/quan-tri").status_code == 200
    assert gui(c, "/quan-tri", mat_khau="sai mat khau").status_code == 400
    r = gui(c, "/quan-tri", mat_khau=MK)
    assert "attachment" in r.headers["Content-Disposition"] and any(json.loads(d)["dong"].get("email") == email for d in r.text.splitlines())
    d, *_ = nguoi(la())
    ma = int(gui(d, "/hoi-dap", noi_dung="Bài viết vi phạm").location.split("/")[-1])
    assert gui(c, f"/hoi-dap/{ma}/xoa").status_code == 302                  # quản trị xoá được bài của người khác


def test_ghi_loi(monkeypatch):
    monkeypatch.setattr(van_hanh.threading, "Thread", lambda target, args, **_: type("T", (), {"start": lambda _: target(*args)})())
    bao, chu = [], la()
    log = logging.getLogger("thu-ghi-loi")
    log.addHandler(van_hanh.GhiLoi(bao.append))
    log.propagate = False
    for so in (1, 22):
        try:
            raise RuntimeError(f"{chu} hỏng {so} của ai-do@example.com")
        except RuntimeError:
            log.exception("Có chuyện")
    log.warning("chỉ là cảnh báo")
    dong, = tai_khoan.tat_ca("SELECT * FROM loi_he_thong WHERE noi_dung LIKE ?", f"%{chu}%")
    assert "<email>" in dong["noi_dung"] and "ai-do@" not in dong["noi_dung"] and "Traceback" in dong["noi_dung"]
    assert bao == ["Có chuyện"]


def test_loi_js(monkeypatch):
    c, chu = may(), la()
    monkeypatch.setitem(van_hanh.GIU, "LIKE", 2)
    may_chu = lambda: tai_khoan.tat_ca("SELECT * FROM loi_he_thong WHERE dau NOT LIKE ?", "js:%")
    truoc = may_chu()
    goi = lambda **s: c.post("/api/loi-js", json={"trang": "/dat-lai", "loi": f"{chu} hỏng", "vet": "http://localhost/dat-lai?ma=BI-MAT:3:4 a@example.com", **s})
    assert [goi().status_code, goi().status_code] == [204, 204]
    dong, = tai_khoan.tat_ca("SELECT * FROM loi_he_thong WHERE noi_dung LIKE ?", f"%{chu}%")
    assert dong["so"] == 2 and "BI-MAT" not in dong["noi_dung"] and "a@" not in dong["noi_dung"] and "/dat-lai:3:4" in dong["noi_dung"]
    for x in "abc":
        assert goi(loi=x + "\0").status_code == 204
    assert len(tai_khoan.tat_ca("SELECT 1 FROM loi_he_thong WHERE dau LIKE ?", "js:%")) == 2 and may_chu() == truoc     # không đẩy lỗi máy chủ ra
    assert goi(loi=1).status_code == c.post("/api/loi-js", data="x").status_code == c.post("/api/loi-js", json=[]).status_code == 400
    assert c.post("/api/loi-js", json={}, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403


def test_sao_luu_hang_tuan(monkeypatch):
    _, uid, email = nguoi(la())
    tai_khoan._chay("DELETE FROM luot_dat_lai WHERE ai = 'sao-luu'")
    than = []
    monkeypatch.setattr(ung_dung, "QUAN_TRI", "chu@example.com")
    monkeypatch.setattr(ung_dung, "cau_hinh_email", lambda: ("https://web.example", True))
    monkeypatch.setattr(tai_khoan.urllib.request, "urlopen", lambda yc, timeout: than.append(json.loads(yc.data)) or io.BytesIO())
    def hong():
        raise OSError("mất mạng")
    with pytest.raises(OSError):
        van_hanh.sao_luu_dinh_ky(hong)                                  # gửi hỏng thì lần sau thử lại
    assert van_hanh.sao_luu_dinh_ky(ung_dung.gui_sao_luu)
    tai_khoan.con_luot_dat_lai("ai-do")                                 # việc dọn hằng ngày không được xoá dấu đã gửi
    assert not van_hanh.sao_luu_dinh_ky(ung_dung.gui_sao_luu)
    thu, = than
    tep, = thu["attachment"]
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(tep["content"]))) as z:
        dong = [json.loads(d)["dong"] for d in z.read(z.namelist()[0]).decode().splitlines()]
    toi = next(d for d in dong if d.get("email") == email)
    assert thu["to"] == [{"email": "chu@example.com"}] and tep["name"].endswith(".zip") and "scrypt" not in str(dong)
    assert toi["mat_khau"].startswith(tai_khoan.KHONG_MAT_KHAU) and not tai_khoan.dung_mat_khau(toi, MK)
    monkeypatch.setattr(van_hanh, "date", type("D", (van_hanh.date,), {"today": classmethod(lambda c: van_hanh.date.fromordinal(date.today().toordinal() + 7))}))
    assert van_hanh.sao_luu_dinh_ky(lambda: None)                       # đúng 7 ngày sau lại gửi


def test_sao_luu_roi_khoi_phuc(tmp_path, monkeypatch):
    c, uid, email = nguoi(la())
    gui(c, "/hoi-dap", noi_dung="Câu hỏi có dấu 'nháy' và\nxuống dòng")
    ban = list(van_hanh.sao_luu())
    with pytest.raises(ValueError):
        van_hanh.khoi_phuc(ban)
    if tai_khoan._ho:
        for bang in van_hanh.BANG:
            tai_khoan._chay(f"DELETE FROM {bang}")
    else:
        monkeypatch.setattr(tai_khoan, "DATABASE", str(tmp_path / "moi.db"))
        tai_khoan._tao_bang.cache_clear()
    try:
        assert van_hanh.khoi_phuc(ban) == len(ban)
        assert sorted(van_hanh.sao_luu()) == sorted(ban) and tai_khoan.dang_nhap(email, MK)["id"] == uid
        assert tai_khoan.tao(f"{uuid.uuid4().hex}@example.com", MK)["id"] > uid     # mã tự tăng không đụng mã cũ
    finally:
        tai_khoan._tao_bang.cache_clear()


@pytest.mark.parametrize("hong", ['{"bang": "sqlite_master", "dong": {}}', '{"bang": "nguoi_dung", "dong": {"id) VALUES (1); --": 1}}'])
def test_khoi_phuc_tu_choi_tep_la(hong, monkeypatch):
    monkeypatch.setattr(van_hanh, "tat_ca", lambda *_: [])
    with pytest.raises(ValueError):
        van_hanh.khoi_phuc([hong])


def test_trang_cong_dong_tieng_anh(monkeypatch):
    from tests.test_tieng_anh_va_hinh import con_viet
    c, uid, email = nguoi(la())
    monkeypatch.setattr(ung_dung, "QUAN_TRI", email)
    tai_khoan._chay("DELETE FROM bai_viet"), tai_khoan._chay("DELETE FROM bao_loi"), tai_khoan._chay("DELETE FROM loi_he_thong")
    khac, *_ = nguoi(xac_minh=False)
    for x, urls in ((c, ("/ctf/xep-hang", "/hoi-dap", "/quan-tri", "/tai-khoan")), (khac, ("/tai-khoan", "/hoi-dap", "/ctf/xep-hang", "/")), (may(), ("/hoi-dap", "/ctf/xep-hang", "/rieng-tu"))):
        for u in urls:
            trang = re.sub(r"(?s)<(?:script|a [^>]*hreflang).*?</(?:script|a)>", "", x.get(u + "?lang=en").text)
            assert con_viet(re.sub(r"<[^>]+>", "\n", trang)) == [], u
