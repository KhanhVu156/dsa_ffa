# Chỉ dùng thư viện có sẵn. Chạy với đối số "serve" rồi mở http://localhost:8080/hello
import sys
from html import escape
from urllib.parse import parse_qs, urlsplit
from wsgiref.simple_server import make_server

BIEU_MAU = '<form method="POST">Loi chao <input name="greet"> Ten <input name="name"> <button>Gui</button></form>'


def tra_loi(phuong_thuc, dia_chi, than=""):
    duong_dan, truy_van = urlsplit(dia_chi).path, urlsplit(dia_chi).query
    if duong_dan == "/":
        return 200, "<h1>Hello world</h1>"
    if duong_dan == "/hello" and phuong_thuc == "GET" and not truy_van:
        return 200, BIEU_MAU
    if duong_dan == "/hello":
        tham_so = parse_qs(than if phuong_thuc == "POST" else truy_van)
        loi_chao = tham_so.get("greet", ["Hello"])[0]
        ten = tham_so.get("name", ["Nobody"])[0]
        return 200, f"<h1>{escape(loi_chao)}, {escape(ten)}</h1>"     # escape: không tin chữ người dùng gõ
    return 404, "Not Found"


def ung_dung(moi_truong, bat_dau):
    dai = int(moi_truong.get("CONTENT_LENGTH") or 0)
    than = moi_truong["wsgi.input"].read(dai).decode()
    dia_chi = moi_truong["PATH_INFO"] + "?" + moi_truong.get("QUERY_STRING", "")
    ma, trang = tra_loi(moi_truong["REQUEST_METHOD"], dia_chi, than)
    bat_dau("200 OK" if ma == 200 else "404 Not Found", [("Content-Type", "text/html; charset=utf-8")])
    return [trang.encode()]


if __name__ == "__main__" and "serve" in sys.argv:
    make_server("localhost", 8080, ung_dung).serve_forever()

print(*tra_loi("GET", "/"))
print(*tra_loi("GET", "/hello?name=An"))
print(*tra_loi("POST", "/hello", "greet=Xin+chao&name=%3Cb%3EAn"))
print(*tra_loi("GET", "/abc"))
