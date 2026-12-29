"""Bảo mật và chịu tải: tiến trình con, trần CPU, hàng đợi, giới hạn theo IP."""
import gzip
import json
import os
import signal
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

import tinh_toan
from app import app, cache
from thuat_toan import DANH_MUC


def quay_mai():
    while True:
        pass


def tu_ket_thuc():
    os.kill(os.getpid(), signal.SIGKILL)


def ngon_ram():
    return len(bytearray(2 ** 31))


def ngu(_):
    time.sleep(0.4)


def nhieu_luong():
    """16 luồng cùng sống, luồng nào cũng xin bộ nhớ; trả về bộ nhớ ảo (MB)."""
    threading.stack_size(1 << 20)               # mặc định theo ulimit -s: 8 MB ở đây, 16 MB trên GitHub Actions
    cho = threading.Barrier(17)
    ds = [threading.Thread(target=lambda: (bytearray(50_000), cho.wait(10))) for _ in range(16)]
    for t in ds:
        t.start()
    cho.wait(10)
    for t in ds:
        t.join()
    with open("/proc/self/status") as f:
        return next(int(d.split()[1]) // 1024 for d in f if d.startswith("VmPeak"))


@pytest.fixture
def c(monkeypatch):
    monkeypatch.setattr(tinh_toan, "BAT", True)
    tinh_toan._thung.clear()
    cache.clear()
    return app.test_client()


def test_qua_tran_cpu_va_ram_thi_bao_loi_roi_chay_tiep(c):
    for ham, chu in ((quay_mai, "thời gian"), (ngon_ram, "bộ nhớ")):
        with pytest.raises(ValueError, match=chu):
            tinh_toan.tinh("a", ham)
    assert tinh_toan.tinh("a", tinh_toan.kiem_tra_bai, "euclid", 1, "vi")["all_passed"]


def test_nhieu_luong_khong_cham_tran_bo_nho(c):
    assert tinh_toan.tinh("a", nhieu_luong) < 300


def test_tien_trinh_con_chet_thi_dung_lai(c):
    with pytest.raises(tinh_toan.QuaTai):
        tinh_toan.tinh("a", tu_ket_thuc)
    assert tinh_toan.tinh("a", tinh_toan.kiem_tra_bai, "euclid", 1, "vi")["all_passed"]


def test_hang_doi_day_thi_tu_choi_ngay(c, monkeypatch):
    monkeypatch.setattr(tinh_toan, "HANG_DOI", 3)

    def mot(i):
        try:
            return tinh_toan.tinh(f"ip{i}", ngu, i)
        except tinh_toan.QuaTai as e:
            return e.ma
    with ThreadPoolExecutor(10) as p:
        assert list(p.map(mot, range(10))).count(503) == 7


def test_trung_du_lieu_chi_tinh_mot_lan(c):
    tinh_toan.tinh("a", ngu, 99)
    t = time.time()
    with ThreadPoolExecutor(10) as p:
        list(p.map(lambda i: tinh_toan.tinh(f"ip{i}", ngu, 0), range(10)))
    assert time.time() - t < 1.2


def test_gioi_han_theo_ip(c, monkeypatch):
    monkeypatch.setattr(tinh_toan, "THUNG", 0.1)
    monkeypatch.setattr(tinh_toan, "DAY_LAI", 0)
    ma = [c.get("/").status_code for _ in range(8)]
    assert ma[:4] == [200] * 4 and ma[-1] == 429
    assert c.get("/", environ_base={"REMOTE_ADDR": "9.9.9.9"}).status_code == 200
    # tự khai địa chỉ khác không thoát được giới hạn
    assert c.get("/", headers={"X-Forwarded-For": "1.2.3.4", "CF-Connecting-IP": "1.2.3.4"}).status_code == 429
    assert c.get("/static/js/theme.js").status_code == 200


def test_tham_so_rac_van_trung_bo_nho_dem(c, monkeypatch):
    c.get("/api/algorithms/euclid?a=5")
    monkeypatch.setattr(tinh_toan, "tinh", lambda *_: pytest.fail("phải lấy từ bộ nhớ đệm"))
    assert c.get("/api/algorithms/euclid?a=5&rac=1").status_code == 200


def test_ket_qua_lon_bi_cat(c):
    kq = c.get("/api/algorithms/nhi_phan?n=14").json
    assert kq["so_dong"] == 2 ** 14 and len(kq["ket_qua"]) == tinh_toan.SO_DONG
    r = c.get("/api/algorithms/nhi_phan/trace?n=14", headers={"Accept-Encoding": "gzip"})
    assert r.content_encoding == "gzip" and len(r.data) < 60_000
    assert json.loads(gzip.decompress(r.data)) == c.get("/api/algorithms/nhi_phan/trace?n=14").json


@pytest.mark.parametrize("khoa, q", [("tap_con", "n=30&s=232"), ("doi_tien", "S=2000000&menh_gia=1 2 3 4 5 6 7 8")])
def test_du_lieu_qua_nang_bi_tu_choi_som(khoa, q):
    t = time.time()
    r = app.test_client().get(f"/api/algorithms/{khoa}?{q}")
    assert r.status_code == 400 and time.time() - t < 0.5


def test_so_rat_lon():
    kq = app.test_client().get("/api/algorithms/luy_thua?a=1000&n=10000").json
    assert "30001 chữ số" in kq["cong_thuc"]


SQL = "1'; DROP TABLE history;--"
XSS = "<script>alert(1)</script>"


def test_khong_chen_duoc_sql_va_ma_script():
    c = app.test_client()
    assert SQL not in c.get("/chinh-hop", query_string={"n": SQL, "k": XSS}).location
    for khoa, muc in DANH_MUC.items():
        q = {t: XSS for t, _, _ in muc[3]}
        for qs in ({"algo": khoa, "chay": 1, **q}, {"algo": XSS, "lang": XSS}):
            r = c.get("/thuat-toan", query_string=qs)
            assert r.status_code == 200 and XSS not in r.text


def test_tieu_de_bao_mat_va_chuyen_huong():
    c = app.test_client()
    r = c.get("/")
    csp = r.headers["Content-Security-Policy"]
    nonce = csp.split("'nonce-")[1].split("'")[0]
    assert f'<script nonce="{nonce}">' in r.text and "'unsafe-inline'" not in csp.split("style-src")[0]
    assert "onclick=" not in c.get("/thuat-toan?algo=chinh_hop&n=3&k=2").text
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    r = c.get("/?n=1&endpoint=x&_external=1&_scheme=javascript")
    assert r.status_code == 301 and r.location == "/thuat-toan?algo=chinh_hop&n=1&chay=1"
    assert c.post("/dang-nhap", data={"n": "1" * 100_000}).status_code == 413
    for tep in ("/.env", "/history.db", "/app.py", "/static/../app.py", "/.git/config"):
        assert c.get(tep).status_code == 404
