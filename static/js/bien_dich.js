// Trang Trình biên dịch: Python, C, C++, SQL chạy trong Web Worker của trình duyệt (chay_python.js, chay_c.js), không gửi mã đi đâu; Rust chạy ở Rust Playground (chay_rust.js).
KHUNG_MA.sql = `CREATE TABLE sinh_vien (ma INTEGER PRIMARY KEY, ten TEXT, lop TEXT, diem REAL);
INSERT INTO sinh_vien VALUES (1, 'An', 'A1', 8.5), (2, 'Binh', 'A1', 6), (3, 'Chi', 'A2', 9);

SELECT lop, COUNT(*) AS so_ban, AVG(diem) AS trung_binh
FROM sinh_vien
GROUP BY lop
ORDER BY trung_binh DESC;
`;
// Tách từng câu SQL và in bảng kết quả của câu nào trả về hàng
const KHUNG_SQL = `
import sqlite3
_db, _cau, _so = sqlite3.connect(":memory:", isolation_level=None), "", 0
_db.execute("PRAGMA foreign_keys = ON")
_viet = lambda v: "NULL" if v is None else str(v)
for _m in (MA.rstrip().rstrip(";") + "\\n;").replace(";", ";\\0").split("\\0"):
    _cau += _m
    if not sqlite3.complete_statement(_cau):
        continue
    _so += 1
    try:
        _kq = _db.execute(_cau)
        if _kq.description:
            _ten, _hang = [c[0] for c in _kq.description], [[_viet(v) for v in h] for h in _kq.fetchmany(500)]
            _rong = [max(map(len, cot)) for cot in zip(_ten, *_hang)]
            for _h in [_ten, ["-" * r for r in _rong], *_hang]:
                print("  ".join(v.ljust(r) for v, r in zip(_h, _rong)).rstrip())
            print(f"({len(_hang)})\\n")
    except sqlite3.Error as e:
        raise RuntimeError(f"SQL {_so}: {e}") from None
    _cau = ""
`;

function trangBienDich({ urlWorker, chu, viDu }) {
  const $ = (id) => document.getElementById(id), nut = $("chay"), nutHuy = $("huy"), tt = $("trang-thai"), ra = $("ra"), loi = $("loi");
  const { o, chay, dung, daMo, nn, doi } = oSoanMa({ khoa: "trinh-bien-dich", urlWorker, chu, khungSql: KHUNG_SQL, han: 10000 });
  async function lam() {
    if (!o.value.trim()) { tt.textContent = chu.chuaCoMa; return; }
    const luc = performance.now();
    nut.disabled = $("ngon-ngu").disabled = true;
    nutHuy.hidden = false;
    ra.textContent = loi.textContent = "";
    loi.hidden = true;
    tt.textContent = daMo() ? chu.dangChay : ["py", "sql"].includes(nn()) ? chu.dangTai : nn() === "rs" ? chu.dangTaiRs : chu.dangTaiC;
    const baoLoi = (s) => { loi.textContent = s; loi.hidden = !s; };
    try {
      await chay(o.value, [$("vao").value], (_, kq) => {
        ra.textContent = kq.ra;
        baoLoi(kq.loi);
        tt.textContent = kq.loi ? chu.coLoi : `${chu.chayXong} ${((performance.now() - luc) / 1000).toFixed(1)} s`;
      });
    } catch (e) { tt.textContent = e.message; baoLoi(e.chiTiet ?? ""); }
    nut.disabled = $("ngon-ngu").disabled = false;
    nutHuy.hidden = true;
  }
  nut.addEventListener("click", lam);
  nutHuy.addEventListener("click", dung);
  document.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !nut.disabled) { e.preventDefault(); lam(); } });
  $("tai-ve").addEventListener("click", () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([o.value], { type: "text/plain" }));
    a.download = { py: "bai.py", c: "bai.c", cpp: "bai.cpp", rs: "bai.rs", sql: "bai.sql" }[nn()];
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  chonViDu($("vi-du"), viDu, (v) => { doi(v.nn, v.ma); $("vao").value = v.vao ?? ""; }, () => o.value);
}
