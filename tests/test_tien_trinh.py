"""Tiến trình học lưu trong trình duyệt: chạy static/js/tien_trinh.js bằng Node với DOM giả."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app import app
from mon import MON

JS = Path(__file__).parent.parent / "static/js/tien_trinh.js"
KIEM = """
const assert = require("assert"), nghe = {};
// như trình duyệt: Object.keys(localStorage) là các khoá đã lưu
const kho = Object.create({ getItem(k) { return Object.hasOwn(this, k) ? this[k] : null; }, setItem(k, v) { this[k] = String(v); }, removeItem(k) { delete this[k]; } }), localStorage = kho;
const addEventListener = (ten, ham) => { nghe[ten] = ham; };
const tich = { dataset: { xong: "a" } }, chua = { dataset: { chua: "a" } }, dem = { dataset: { bai: "a b c" } };
let the = null;
const gui = [], fetch = async (url, o) => gui.push(JSON.parse(o.body));
const nut = { dataset: { chu: "tiep" }, textContent: "dau" };
const document = { getElementById: (id) => (id === "tai-khoan" ? the : nut),
  querySelectorAll: (s) => ({ "[data-xong]": [tich], "[data-chua]": [chua], "[data-bai]": [dem] })[s] };
kho["tien-trinh"] = "{hong";                              // dữ liệu hỏng không làm sập trang
const nap = () => { %s; return tienTrinh; };
const tienTrinh = nap();
assert.deepEqual([tich.hidden, chua.hidden, dem.textContent, nut.textContent], [true, false, 3, "dau"]);
tienTrinh.sua("a", { dung: 1, tong: 2 });
assert.equal(tich.hidden, true);                          // làm câu hỏi chưa phải là đã học
tienTrinh.sua("a", { xong: true });
const { luc, ...a } = tienTrinh.doc().a;
assert.deepEqual(a, { dung: 1, tong: 2, xong: true });
assert.ok(luc > 0 && gui.length === 0);                   // khách: không gửi gì lên máy chủ
assert.deepEqual([tich.hidden, chua.hidden, dem.textContent], [false, true, "1/3"]);
kho["bai-gan-nhat"] = "b"; nghe.pageshow();
assert.deepEqual([nut.search, nut.textContent], ["?algo=b", "tiep"]);
tienTrinh.sua("a", { xong: false });
assert.deepEqual([tich.hidden, dem.textContent, tienTrinh.doc().a.tong], [true, 3, 2]);

// Đăng nhập: gộp phần học thử vào tài khoản rồi gửi lên đúng phần mới
const vao = (id, tien_trinh) => { the = { textContent: JSON.stringify({ id, tien_trinh, url: "/x" }) }; return nap(); };
kho["tien-trinh"] = JSON.stringify({ a: { dung: 1, tong: 1 }, b: { xong: true, luc: 9 }, c: { xong: false, luc: 1 } });
const cuaToi = { a: { xong: true, luc: 5 }, c: { xong: true, luc: 5 } };
let tk = vao(7, cuaToi);
const gop = { a: { xong: true, luc: 5, dung: 1, tong: 1 }, b: { xong: true, luc: 9 }, c: { xong: true, luc: 5 } };
assert.deepEqual(tk.doc(), gop);
assert.deepEqual(gui, [{ a: gop.a, b: gop.b }]);
vao(7, gop);
assert.equal(gui.length, 1);                              // đã khớp thì không gửi lại
tk.sua("c", { dung: 1, tong: 1 });
assert.deepEqual(gui[1], { c: { xong: true, luc: 5, dung: 1, tong: 1 } });
assert.deepEqual(vao(8, {}).doc(), {});                   // người khác đăng nhập: không nhận tiến trình của người trước
vao(7, gop);
assert.deepEqual(vao(null).doc(), {});                    // đăng xuất: dọn khỏi máy
assert.equal(kho["bai-gan-nhat"], undefined);

// Bản nháp mã và các lần chấm: đăng xuất rồi vào lại vẫn còn, người khác vào thì xoá
kho["nhap-bt1"] = "print(1)"; kho["nop-bt1"] = "[]";
vao(7, gop); vao(null); vao(7, gop);
assert.deepEqual([kho["nhap-bt1"], kho["nop-bt1"]], ["print(1)", "[]"]);
vao(8, {});
assert.deepEqual([kho["nhap-bt1"], kho["nop-bt1"]], [undefined, undefined]);
"""


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node.js")
def test_luu_va_hien_tien_trinh():
    r = subprocess.run(["node", "-e", KIEM % JS.read_text(encoding="utf-8")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def cua(*mon):
    return {k for m in mon for _, ds in MON[m][2] for k in ds}


@pytest.mark.parametrize("url, bai", [("/", cua(*MON)), ("/chinh-hop", cua("it")), ("/thuat-toan", cua("it")), ("/thuat-toan?algo=hk_sql", cua("an-ninh-mang")), ("/electrical-engineering/ic_cong", cua("electrical-engineering"))])
def test_trang_co_du_bai_de_dem(url, bai):
    trang = app.test_client().get(url).get_data(as_text=True)
    assert "js/tien_trinh.js" in trang
    assert set(" ".join(re.findall(r'data-bai="([^"]+)"', trang)).split()) == bai
