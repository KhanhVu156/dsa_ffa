"""Bài tập tự chấm: lời giải mẫu khớp ví dụ trong sách và khớp một cách tính khác, trang và API, bộ so output."""
import collections
import datetime
import fnmatch
import html
import itertools
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app import app
from mon import MUC
from thuat_toan import DANH_MUC
from thuat_toan.bai_tap import BAI_TAP, bo_test, chay_loi_giai
from thuat_toan.dich import _VIET

GOC = Path(__file__).parents[1]


@pytest.fixture(scope="module")
def c():
    return app.test_client()


@pytest.mark.parametrize("khoa", BAI_TAP)
def test_loi_giai_khop_vi_du_trong_sach(khoa):
    assert [chay_loi_giai(khoa, v) for v, _ in BAI_TAP[khoa]["mau"]] == [ra for _, ra in BAI_TAP[khoa]["mau"]]
    bo = [bo_test(khoa, s) for s in range(4)]
    assert bo[0] == bo_test(khoa, 0) and all(len(b["tests"]) >= 4 for b in bo)
    assert len({t["ra"] for b in bo for t in b["tests"]}) > 1            # in cố định một kết quả thì không thể đậu


# ---------- Tính lại bằng cách khác ----------
def so(v):
    return [int(x) for x in v.split()]


def ma_tran(ds, m):
    return [ds[i:i + m] for i in range(0, len(ds), m)]


def ngay(v):
    d, m, y = so(v)
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def nguyen_to(n):
    return n > 1 and all(n % i for i in range(2, math.isqrt(n) + 1))


def det(M):
    """Tổng trên mọi hoán vị, dấu theo số nghịch thế."""
    n = len(M)
    return sum((-1) ** sum(p[i] > p[j] for i, j in itertools.combinations(range(n), 2)) * math.prod(M[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))


def nhan(A, B):
    return [[sum(x * y for x, y in zip(h, c)) for c in zip(*B)] for h in A]


def bst(v):
    """Tổ tiên của mỗi nút BST: các giá trị chèn trước mà chưa bị giá trị nào chèn trước nữa ngăn cách."""
    ds = so(v)
    return {x: [y for i, y in enumerate(ds[:ds.index(x) + 1]) if not any(min(x, y) < z < max(x, y) for z in ds[:i])] for x in ds}


def duong_bst(v):
    d1, d2 = v.split("\n")
    (x, y), to = so(d2), bst(d1)
    chung = [a for a, b in zip(to[x], to[y]) if a == b]
    return to[x][:len(chung) - 1:-1] + [chung[-1]] + to[y][len(chung):], chung[-1]


def xoa_ngoai(v, i, j):
    n, m, *a = so(v)
    A = ma_tran(a, m)
    return sum(A[r][c] for r in range(n) for c in range(m) if r != i and c != j)


def ma_phuong(v):
    n, *a = so(v)
    A = ma_tran(a, n)
    h, cot = [sum(x) for x in A], [sum(x) for x in zip(*A)]
    return [h, cot, "YES" if len({*h, *cot, sum(A[i][i] for i in range(n)), sum(A[i][n - 1 - i] for i in range(n))}) == 1 else "NO"]


def yen_ngua(v):
    n, *a = so(v)
    A = ma_tran(a, n)
    cot = list(zip(*A))
    return [[i, j, x] for i in range(n) for j, x in enumerate(A[i]) if (x, x) in ((min(A[i]), max(cot[j])), (max(A[i]), min(cot[j])))] or "KHONG CO"


def la_ma(n):
    ra = ""
    for g, k in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        ra, n = ra + k * (n // g), n % g
    return ra


LA_MA = {la_ma(n): n for n in range(1, 4000)}
dong = lambda v: v.split("\n")
CACH_KHAC = {
    "bt1": lambda v: "%.4f" % ((float(v) ** 3 / (36 * math.pi)) ** 0.5),
    "bt2": lambda v: "%.4f" % abs(complex(*map(float, dong(v)[0].split())) - complex(*map(float, dong(v)[1].split()))),
    "bt6": lambda v: sorted(so(v)),
    "bt10": lambda v: "YES" if sum(sum(map(int, str(int(x) * (1 + i % 2)))) for i, x in enumerate(v.strip()[::-1])) % 10 == 0 else "NO",
    "bt13": lambda v: ngay(v).isoweekday() % 7 if ngay(v) else "KHONG HOP LE",
    "bt14": lambda v: [(ngay(v) + datetime.timedelta(d)).strftime("%d/%m/") + "%04d" % (ngay(v) + datetime.timedelta(d)).year for d in (1, -1)],
    "bt15": lambda v: ngay(v).timetuple().tm_yday,
    "bt18": lambda v: [int(v) // 168, int(v) // 24 % 7, int(v) % 24],
    "bt20": lambda v: sum(500 if k <= 100 else 800 if k <= 250 else 1000 if k <= 350 else 1500 for k in range(1, int(v) + 1)),
    "bt22": lambda v: (lambda u: [u, len(u), sum(u)])([d for d in range(1, int(v) + 1) if int(v) % d == 0]),
    "bt25": lambda v: [math.gcd(*so(v)), math.lcm(*so(v))],
    "bt35": lambda v: "YES" if nguyen_to(int(v)) else ["NO", next(p for p in range(int(v) - 1, 1, -1) if nguyen_to(p))],
    "bt36": lambda v: list(itertools.islice(filter(nguyen_to, itertools.count(2)), int(v))),
    "bt38": lambda v: min(a + b + (int(v) - 2 * a - b) // 5 for a in range(int(v) // 2 + 1) for b in range(int(v) - 2 * a + 1)
                          if (int(v) - 2 * a - b) % 5 == 0 and a > b + (int(v) - 2 * a - b) // 5),
    "bt40": lambda v: [[x, y, int(v) - x - y] for x in range(1, int(v)) for y in range(1, int(v) - x) if 15 * x + 9 * y + int(v) - x - y == 3 * int(v)] or "KHONG CO",
    "bt48": lambda v: (lambda t: [int(v) // t, t])(int(v) & -int(v)),
    "bt53": lambda v: "%.4f" % math.sin(float(v)),
    "bt54": lambda v: math.comb(*so(v)),
    "bt55": lambda v: "%.4f" % math.sqrt(int(v)),
    "bt56": lambda v: (lambda b: [*[b[i:i + 8] for i in range(0, 32, 8)], "%08X" % int(b, 2)])(format(int(v) % 2 ** 32, "032b")),
    "bt57": lambda v: bin(int(v)).count("1") % 2,
    "bt74": lambda v: list(collections.Counter(so(v)[1:]).items()),
    "bt83": lambda v: (lambda a, b: [sorted(x) or "RONG" for x in (a & b, a | b, a - b)])(*(set(so(dong(v)[i])) for i in (1, 3))),
    "bt93": lambda v: (lambda n, k, *a: __import__("functools").reduce(nhan, [ma_tran(a, n)] * k))(*so(v)),
    "bt99": lambda v: (lambda n, *a: [[x + y for x, y in zip(a, a[n * n:])], nhan(ma_tran(a[:n * n], n), ma_tran(a[n * n:], n))])(*so(v)),
    "bt98": lambda v: (lambda n, m, *a: list(zip(*ma_tran(a, m)[::-1])))(*so(v)),
    "bt101": ma_phuong,
    "bt105": lambda v: [xoa_ngoai(v, i, j) for i in range(so(v)[0]) for j in range(so(v)[1])],
    "bt106": yen_ngua,
    "bt113": lambda v: (lambda k: [k, v.find("0" * k) if k else -1])(max(map(len, v.strip().split("1")))),
    "bt122": lambda v: int(v, 2),
    "bt123": lambda v: bin(sum(int(x, 2) for x in v.split()))[2:],
    "bt125": lambda v: math.prod(so(v)),
    "bt129": lambda v: max("".join(t) for t in itertools.combinations(re.sub(r"\D", "", v), 4)),
    "bt130": lambda v: [w for w in dong(v)[1].split() if fnmatch.fnmatchcase(w, dong(v)[0].strip())] or "KHONG CO",
    "bt133": lambda v: int(v, 16),
    "bt134": lambda v: LA_MA.get(v.strip(), "KHONG HOP LE"),
    "bt139": lambda v: "".join((str(n) if (n := len([*g])) > 1 else "") + k for k, g in itertools.groupby(v.strip())),
    "bt157": lambda v: det(ma_tran(so(v)[1:], so(v)[0])),
    "bt158": lambda v: math.gcd(*so(v)) or "KHONG XAC DINH",
    "bt160": lambda v: ["".join(p) for p in itertools.permutations("ABCDEF"[:int(v)])],
    "bt225": lambda v: (lambda n, to: (lambda x: [x or "RONG", sum(x)])(sorted(k for k in to if len(to[k]) == n + 1)))(int(dong(v)[1]), bst(dong(v)[0])),
    "bt226": lambda v: (lambda x, to: len(to[x]) - 1 if x in to else "KHONG CO")(int(dong(v)[1]), bst(dong(v)[0])),
    "bt227": lambda v: duong_bst(v)[1],
    "bt228": lambda v: duong_bst(v)[0],
}


def phang(x):
    return [t for y in x for t in phang(y)] if isinstance(x, (list, tuple)) else str(x).split()


@pytest.mark.parametrize("khoa", CACH_KHAC)
def test_loi_giai_khop_cach_tinh_khac(khoa):
    for s in range(6):
        for t in bo_test(khoa, s)["tests"]:
            assert t["ra"].split() == phang(CACH_KHAC[khoa](t["vao"])), t["vao"]


# ---------- Trang và API ----------
def test_danh_sach(c):
    r = c.get("/bai-tap")
    assert r.status_code == 200 and all(f'href="/bai-tap/{k}"' in r.text for k in BAI_TAP)
    assert c.get("/bai-tap/khong-co").status_code == 404 and c.get("/api/exercises/khong-co/tests").status_code == 404


@pytest.mark.parametrize("khoa", BAI_TAP)
def test_trang_bai_tap_hai_ngon_ngu(c, khoa):
    assert html.escape(BAI_TAP[khoa]["ten"]) in c.get(f"/bai-tap/{khoa}?lang=vi").text
    trang = re.sub(r"(?s)<(?:script|style|a [^>]*hreflang).*?</(?:script|style|a)>", "", c.get(f"/bai-tap/{khoa}?lang=en").text)
    trang = trang.replace("300 bài code thiếu nhi", "")                 # tên sách
    assert [d.strip() for d in html.unescape(re.sub(r"<[^>]+>", "\n", trang)).split("\n") if _VIET.search(d) and "Vũ Duy Khánh" not in d] == []


def test_api_bo_test(c):
    b = c.get("/api/exercises/bt25/tests?seed=5").json
    assert b == bo_test("bt25", 5) and b["tests"][0] == {"vao": "12 8", "ra": "4 24", "mau": True}


def test_ma_nguoi_hoc_bi_cach_ly(c):
    """Worker chỉ tải được máy chạy của nó và các tệp giải mạch; trang thường không nới lỏng CSP."""
    csp = c.get("/static/js/chay_c.js").headers["Content-Security-Policy"]
    goc = re.search(r'const GOC = "(.+/)bundle.js"', (GOC / "static/js/chay_c.js").read_text(encoding="utf-8"))[1]
    mach = " ".join(f"localhost/static/js/{t}.js" for t in ("bo_mach", "linh_kien", "mach", "chay_mach"))
    assert csp == f"default-src 'none'; script-src {goc} {mach} 'wasm-unsafe-eval'; connect-src {goc}"
    worker, trang = (c.get(u).headers["Content-Security-Policy"] for u in ("/static/js/chay_python.js", "/bai-tap/bt25"))
    assert "default-src 'none'" in worker and re.findall(r"https?://\S+?(?=[;\s]|$)", worker) == ["https://cdn.jsdelivr.net/pyodide/"] * 2 and "'self'" not in worker
    assert "wasm-unsafe-eval" not in trang and "jsdelivr" not in trang
    for ten, nguon in (("chay_rust", ["https://cdn.jsdelivr.net/npm/wabt@1.0.39/", "https://play.rust-lang.org"]), ("chay_firmware", ["https://cdn.jsdelivr.net/npm/avr8js@0.21.2/"])):
        csp = c.get(f"/static/js/{ten}.js").headers["Content-Security-Policy"]
        assert re.findall(r"https?://\S+?(?=[;\s]|$)", csp) == nguon and "'self'" not in csp and ("may_arm" in csp) == (ten == "chay_firmware")


def test_luu_duoc_tien_trinh_bai_tap():
    assert set(BAI_TAP) <= set(MUC) and not set(BAI_TAP) & set(DANH_MUC)


def test_trang_chu_hien_bai_ngau_nhien(c):
    khoa = {re.search(r'id="mh-mau"[^>]*data-khoa="(\w+)"', c.get("/").text)[1] for _ in range(12)}
    assert len(khoa) > 3 and khoa <= set(DANH_MUC)


def test_so_output():
    if not shutil.which("node"):
        pytest.skip("máy không có node")
    ca = [["1 2", "1 2\n", False, None], ["1 2", " 1  2 ", False, None], ["1 2", "1  2", True, 1], ["a\nb", "a\nc", False, 2], ["a\nb", "a", False, 2], ["a", "a\nb", False, 2],
          ["0.7500", "0.75", False, None], ["0.7500", "0.7501", False, None], ["0.7500", "0.7503", False, 1], ["12", "12.0", False, 1], ["YES", "yes", False, 1], ["  *", "*", True, 1], ["", "", False, None]]
    ma = (GOC / "static/js/cham_bai.js").read_text(encoding="utf-8") + f"\nconsole.log(JSON.stringify({json.dumps(ca)}.map(([m, n, k]) => chamBai.soSanh(m, n, k)?.dong ?? null)))"
    assert json.loads(subprocess.run(["node", "-e", ma], capture_output=True, text=True, check=True).stdout) == [x[3] for x in ca]


def _node(ma):
    if not shutil.which("node"):
        pytest.skip("máy không có node")
    js = "\n".join((GOC / "static/js" / t).read_text(encoding="utf-8") for t in ("to_mau.js", "cham_bai.js"))
    return json.loads(subprocess.run(["node", "-"], input=js + "\n" + ma, capture_output=True, text=True, check=True).stdout)


def test_to_mau_giu_nguyen_ma():
    """Ghép các mảnh lại phải đúng từng ký tự, nếu không chữ màu lệch khỏi con trỏ."""
    ma = [[m.read_text(encoding="utf-8"), "c"] for d in ("*.c", "*.cpp") for m in (GOC / "thuat_toan/ma_khac").glob(d)]
    ma += [[b["loi_giai"], b.get("khung", "py")] for b in BAI_TAP.values()] + [["s = \"\"\"chưa đóng\nx", "py"], ["/* chưa đóng\nint", "c"], ["'", "py"], ["", "c"]]
    assert _node(f"console.log(JSON.stringify({json.dumps(ma)}.filter(([m, n]) => toMau.tach(m, n).map((x) => x[1]).join('') !== m)))") == []


def test_to_mau_dung_loai():
    ca = [["if x == 10:  # ghi", "py", [["khoa", "if"], ["so", "10"], ["ct", "# ghi"]]], ['f"a#b" + sum1', "py", [["xau", 'f"a#b"']]],
          ["#include <a.h>\nint x = 0xFF; // c", "cpp", [["tien", "#include <a.h>"], ["san", "int"], ["so", "0xFF"], ["ct", "// c"]]],
          ["char c = '\\''; return;", "c", [["san", "char"], ["xau", "'\\''"], ["khoa", "return"]]], ["SELECT ten -- het\nfrom sv WHERE a = 'x''y'", "sql", [["khoa", "SELECT"], ["ct", "-- het"], ["khoa", "from"], ["khoa", "WHERE"], ["xau", "'x''y'"]]],
          ["FROM a:1\nRUN pip x", "docker", [["khoa", "FROM"], ["so", "1"], ["khoa", "RUN"], ["san", "pip"]]], ["git commit -m 'a b'", "git", [["khoa", "git"], ["san", "commit"], ["xau", "'a b'"]]], ['x = """a\nb"""', "py", [["xau", '"""a\nb"""']]]]
    assert _node(f"console.log(JSON.stringify({json.dumps(ca)}.map(([m, n]) => toMau.tach(m, n).filter((x) => x[0]))))") == [x[2] for x in ca]


def test_lich_su_nop():
    kq = _node("""const kho = {}; globalThis.localStorage = { getItem: (k) => kho[k] ?? null, setItem: (k, v) => { kho[k] = v; } };
      for (let i = 0; i < 25; i++) lichSuNop.them("a", { luc: i, nn: "c", dung: 1, tong: 2, ma: "m" + i });
      lichSuNop.them("a", { luc: 99, nn: "c", dung: 2, tong: 2, ma: "m20" });
      kho["nop-b"] = "hỏng";
      const a = lichSuNop.doc("a"); console.log(JSON.stringify([a.length, a[0].luc, a.filter((x) => x.ma === "m20").length, lichSuNop.doc("b")]))""")
    assert kq == [20, 99, 1, []]


def test_trang_bai_va_chi_co_python(c):
    assert 'id="ngon-ngu"' in c.get("/bai-tap/bt25").text and 'id="ngon-ngu"' not in c.get("/bai-tap/" + next(k for k in BAI_TAP if k.startswith("va_"))).text
