"""Bài tập nhập môn, khoa học máy tính, an ninh mạng, nhúng: lời giải mẫu khớp một cách tính độc lập; lời giải C dịch được bằng gcc và cho cùng output."""
import collections
import fnmatch
import functools
import html
import ipaddress
import itertools as it
import math
import posixpath
import re
import shutil
import stat
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote

import pytest

from app import app, muc_hoc
from mon import MUC
from test_bai_tap import dong, so
from thuat_toan.bai_tap import BAI_TAP, bo_test
from thuat_toan.bai_tap_tt import BAI_THEO_BAI_HOC

NC = [k for k in BAI_TAP if k.split("_")[0] in ("cn", "cp", "an", "mc")]
MC = [k for k in NC if "c" in BAI_TAP[k]]
LM = [k for k in BAI_TAP if k.startswith(("lm_", "dv_", "sv_"))]      # kỹ sư AI, DevOps, kỹ sư an ninh mạng: lời giải Rust ở test_bai_tap_rust.py là cách tính độc lập
_VIET = re.compile("[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", re.I)


def o(v, bo=1):
    return [d.split() for d in dong(v)[bo:] if d.strip()]


# ---------- Nhập môn ----------
def tien_dien(v):
    return [sum(1800 if i <= 50 else 1900 if i <= 100 else 2200 if i <= 200 else 2600 for i in range(1, int(v) + 1))]


def dem_tu(v):
    d = collections.Counter(v.lower().split())
    return [x for tu in sorted(sorted(d), key=lambda t: d[t], reverse=True) for x in (tu, d[tu])]


def vao_ban(v):
    d = [x for x in dong(v)[1:]]
    dung = [x for x in d if re.fullmatch(r"-?\d+", x)]
    return [sum(map(int, dung)), len(d) - len(dung)]


def so_chi_tieu(v):
    ds, ra = [], []
    for x in o(v):
        if x[0] == "ADD":
            ds.append([x[1], int(x[2])])
        elif x[0] == "DEL" and int(x[1]) <= len(ds):
            ds[int(x[1]) - 1][1] = 0
        elif x[0] == "SUM":
            ra.append(sum(t for n, t in ds if x[1] in (n, "ALL")))
    return ra


# ---------- Khoa học máy tính ----------
def lru(v):
    (c, _), lenh = so(dong(v)[0]), o(v)
    gt, dung, ra = {}, {}, []
    for t, (l, k, *x) in enumerate(lenh):
        if l == "GET":
            ra.append(gt.get(k, -1))
            if k in gt:
                dung[k] = t
        else:
            if k not in gt and len(gt) == c:
                cu = min(gt, key=dung.get)
                del gt[cu]
            gt[k], dung[k] = x[0], t
    return ra


def goi_y_tu(v):
    d = v.split()
    n = int(d[0])
    return [x for h in d[n + 2:] for x in (lambda m: (len(m), min(m, default="-")))([t for t in d[1:n + 1] if t.startswith(h)])]


def huffman(v):
    """Hai hàng đợi thay cho heap."""
    a, b = collections.deque(sorted(collections.Counter(v).values())), collections.deque()
    if len(a) == 1:
        return [8 * len(v), len(v)]
    tong = 0
    while len(a) + len(b) > 1:
        x = sum((a if not b or a and a[0] <= b[0] else b).popleft() for _ in range(2))
        tong += x
        b.append(x)
    return [8 * len(v), tong]


def lap_dai(v):
    for n in range(len(v) - 1, 0, -1):
        d = [v[i:i + n] for i in range(len(v) - n + 1)]
        if len(set(d)) < len(d):
            return [min(x for x in d if d.count(x) > 1)]
    return ["NONE"]


def toi_duoc(n, canh):
    d = [[i == j for j in range(n + 1)] for i in range(n + 1)]
    for u, v in canh:
        d[u][v] = True
    for k, i, j in it.product(range(1, n + 1), repeat=3):
        d[i][j] |= d[i][k] and d[k][j]
    return d


def scc(v):
    n, _ = so(dong(v)[0])
    d = toi_duoc(n, [map(int, x) for x in o(v)])
    nhom = {frozenset(j for j in range(1, n + 1) if d[i][j] and d[j][i]) for i in range(1, n + 1)}
    return [len(nhom), max(map(len, nhom))]


def bao_loi(v):
    p = [tuple(map(int, x)) for x in o(v)]

    def lech(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    canh = [(a, b) for a, b in it.permutations(p, 2)
            if all(lech(a, b, c) > 0 or lech(a, b, c) == 0 and min(a, b) <= c <= max(a, b) for c in p)]
    return [len(canh), sum(a[0] * b[1] - a[1] * b[0] for a, b in canh)]


def crt(v):
    c = [tuple(map(int, x)) for x in o(v)]
    if math.prod(m for m, _ in c) > 10 ** 6:
        return None
    return [next(x for x in it.count() if all(x % m == a for m, a in c))]


def thu_gom(v):
    n, _, _ = so(dong(v)[0])
    goc, canh = set(so(dong(v)[1])), [tuple(map(int, x)) for x in o(v, 2)]
    d = toi_duoc(n, canh)
    rac = [i for i in range(1, n + 1) if not any(d[g][i] for g in goc)]
    vong = {i for i in rac if any(d[i][k] and d[k][i] and i != k for k in rac)}
    return (rac or [0]) + ([i for i in rac if any(d[k][i] for k in vong)] or [0])


def raft(v):
    n, k, T, C = so(dong(v)[0])
    ky, khop = so(dong(v)[1]), so(dong(v)[2])
    return [max([C] + [N for N in range(C + 1, k + 1) if 2 * sum(x >= N for x in khop) > n and ky[N - 1] == T])]


def thang_tu(v):
    tu, (a, b) = dong(v)[1].split(), dong(v)[2].split()
    d = {(x, y): 0 if x == y else 1 if sum(p != q for p, q in zip(x, y)) == 1 else math.inf for x in tu for y in tu}
    for k in tu:
        for x, y in list(d):
            d[x, y] = min(d[x, y], d[x, k] + d[k, y])
    return [d[a, b] if d[a, b] < math.inf else -1]


def luong_max(v):
    n, _ = so(dong(v)[0])
    c = [tuple(map(int, x)) for x in o(v)]
    return [min(sum(w for a, b, w in c if a in S and b not in S) for k in range(n - 1) for t in it.combinations(range(2, n), k) for S in [{1, *t}])]


def tram_sac(v):
    a = so(dong(v)[1])
    n = len(a)
    return [max(sum(a[i] for i in range(n) if m >> i & 1) for m in range(1 << n) if n == 1 or not m & (m >> 1 | (m & 1) << n - 1))]


def tach_tu(v):
    ra, i = [], 0
    while i < len(v):
        j = i + 1
        if v[i].isdigit():
            while j < len(v) and v[j].isdigit():
                j += 1
            loai = "NUM"
        elif v[i].isalpha() or v[i] == "_":
            while j < len(v) and (v[j].isalnum() or v[j] == "_"):
                j += 1
            loai = "KW" if v[i:j] in ("if", "else", "while", "return") else "ID"
        else:
            loai, j = "OP", i + 2 if v[i:i + 2] in ("==", "!=", "<=", ">=", "&&", "||") else j
        if v[i] != " ":
            ra += [loai, v[i:j]]
        i = j
    return ra


def vong_bam(v):
    (n, _, h), may, khoa = map(so, dong(v)[:3])

    def chu(x, bo=None):
        return min((i for i in range(n) if i != bo), key=lambda i: (may[i] - x) % 1000)
    c = [chu(x) for x in khoa]
    d = [chu(x, h - 1) for x in khoa]
    nhan = {b for a, b in zip(c, d) if a != b} or {chu(may[h - 1], h - 1)}
    return [c.count(i) for i in range(n)] + [sum(a != b for a, b in zip(c, d)), nhan.pop() + 1]


def bloom(v):
    m, k = so(dong(v)[0])
    h, co, hoi = [tuple(map(int, x)) for x in o(v)[:k]], so(dong(v)[k + 1]), so(dong(v)[k + 2])
    bit = 0
    for x, (a, b) in it.product(co, h):
        bit |= 1 << (a * x + b) % m
    return [("YES" if x in co else "FALSE") if all(bit >> (a * x + b) % m & 1 for a, b in h) else "NO" for x in hoi]


def semver(v):
    def truoc(a, b):
        (a, _, p), (b, _, q) = a.partition("-"), b.partition("-")
        for x, y in zip(map(int, a.split(".")), map(int, b.split("."))):
            if x != y:
                return x - y
        if not p or not q:
            return bool(q) - bool(p) if not (p and q) and (p or q) else 0
        for x, y in it.zip_longest(p.split("."), q.split(".")):
            if x != y:
                if x is None or y is None:
                    return -1 if x is None else 1
                if x.isdigit() and y.isdigit():
                    return int(x) - int(y)
                if x.isdigit() != y.isdigit():
                    return -1 if x.isdigit() else 1
                return -1 if x < y else 1
        return 0
    return sorted(dong(v)[1:], key=functools.cmp_to_key(truoc))


# ---------- An ninh mạng ----------
def otp(v):
    b, d = bytes.fromhex(dong(v)[0]), int(dong(v)[1])
    x, = struct.unpack_from(">I", b, b[19] % 16)
    return [f"{x % 2 ** 31:010d}"[-d:]]


def jwt(v):
    import binascii
    import json
    (nay, alg), the = dong(v)[0].split(), dong(v)[1].split(".")
    dau, than = (json.loads(binascii.a2b_base64(p.replace("-", "+").replace("_", "/") + "===")) for p in the[:2])
    return ["BAD", "ALG"] if dau["alg"] != alg else ["OK", than["sub"]] if int(nay) < than["exp"] else ["EXPIRED"]


def tuyen(v):
    d = v.split()
    n = int(d[0])
    mang = [ipaddress.ip_network(x) for x in d[1:n + 1]]
    return [max((m for m in mang if ipaddress.ip_address(x) in m), key=lambda m: m.prefixlen, default="-") for x in d[n + 2:]]


def do_mk(v):
    _, k, w = so(dong(v)[0])
    d, chan = [(int(t), ip, q) for t, ip, q in o(v)], {}
    for i, (t, ip, q) in enumerate(d):
        ok = max((j for j in range(i) if d[j][1:] == (ip, "OK")), default=-1)
        if ip not in chan and q == "FAIL" and sum(a == ip and b == "FAIL" and t - x < w for x, a, b in d[ok + 1:i + 1]) >= k:
            chan[ip] = t
    return [y for ip, t in chan.items() for y in (t, ip)] or ["NONE"]


def duong_dan(v):
    s = unquote(v, encoding="latin-1")
    ra = posixpath.normpath("/g/" + s) + "/"
    tung = [posixpath.normpath("/g/" + "/".join(s.split("/")[:i + 1])) + "/" for i in range(len(s.split("/")))]
    if "\0" in s or s != unquote(s) or not all(x.startswith("/g/") for x in tung):
        return ["DENY"]
    return [ra[2:].rstrip("/") or "/"]


def entropy(v):
    ra = []
    for i in range(0, len(v), 32):
        h = 4 - sum(n * math.log(n) for n in collections.Counter(bytes.fromhex(v[i:i + 32])).values()) / 16 / math.log(2) + 1e-12
        ra += [f"{h:.3f}"] + ["HIGH"] * (h >= 3.5)
    return ra


def luat_thua(v):
    l, ra = [], []
    for i, (_, g, m, a, b) in enumerate(o(v), 1):
        moi = ({"tcp", "udp"} if g == "any" else {g}, ipaddress.ip_network(m), range(int(a), int(b) + 1))
        for j, (g2, m2, r2) in enumerate(l, 1):
            if (g2 > moi[0] or g2 == moi[0]) and moi[1].subnet_of(m2) and moi[2][0] in r2 and moi[2][-1] in r2:
                ra += [i, j]
                break
        l.append(moi)
    return ra or ["NONE"]


def iam(v):
    d = o(v, 0)
    n, ra = int(d[0][0]), []
    for a, t in d[n + 2:]:
        k = [x for x, p, q in d[1:n + 1] if fnmatch.fnmatchcase(a, p) and fnmatch.fnmatchcase(t, q)]
        ra.append("DEFAULT" if not k else "DENY" if "Deny" in k else "ALLOW")
    return ra


def gao(v):
    """Rót từng mili giây."""
    c, r, _ = so(dong(v)[0])
    the, t, ra = c * 1000, 0, ""
    for x in so(dong(v)[1]):
        while t < x:
            the, t = min(c * 1000, the + r), t + 1
        ra += str(int(the >= 1000))
        the -= 1000 * (the >= 1000)
    return [ra]


def trung_khoa(v):
    a, b, p = dong(v)
    n = len(a)
    return (int(a, 16) ^ int(b, 16) ^ int(p.encode().hex(), 16)).to_bytes(n // 2, "big").decode().split()


def pkcs7(v):
    k, b = int(dong(v)[0]), bytes.fromhex(dong(v)[1])
    for n in range(k):
        for m in range(len(b) + 1):
            if (m + k - n) % k == 0 and b == b[:m] + bytes([k - n]) * (k - n):
                return [m, b[:m].hex() or "-"]
    return ["INVALID"]


def dh(v):
    (p, g, a), (B,) = map(so, dong(v))

    def mu(x, n):
        return 1 % p if n == 0 else mu(x * x % p, n // 2) * (x if n % 2 else 1) % p
    return [mu(g, a), "REJECT" if B in (0, 1) or B >= p - 1 else mu(B, a)]


def dns(v):
    b = bytes.fromhex(dong(v)[1])

    def ten(i, con):
        if con == 0 or i >= len(b):
            raise ValueError
        n = b[i]
        if n == 0:
            return []
        if n < 64:
            if i + n >= len(b):
                raise ValueError
            return [b[i + 1:i + n + 1].decode()] + ten(i + n + 1, con)
        if n < 192 or i + 1 >= len(b) or (toi := (n - 192) * 256 + b[i + 1]) >= i:
            raise ValueError
        return ten(toi, con - 1)
    try:
        return [".".join(ten(int(dong(v)[0]), len(b)))]
    except (ValueError, RecursionError):
        return ["INVALID"]


def kiem_ip(v):
    w = struct.unpack(">10H", bytes.fromhex(v))
    x = sum(w) - w[5]
    dung = 0xFFFF - (x % 0xFFFF or (0xFFFF if x else 0))
    return ["OK"] if dung == w[5] else ["BAD", f"{dung:04x}"]


def merkle(v):
    """Kiểm bằng chứng: đi từ lá theo các nút anh em phải ra đúng gốc; gốc tính bằng đệ quy."""
    (n, i), la = map(so, dong(v))
    if n == 1:
        return [la[0], "-"]

    def nut(tang, j):
        if tang == 0:
            return la[j]
        return (31 * nut(tang - 1, 2 * j) + 17 * nut(tang - 1, min(2 * j + 1, math.ceil(n / 2 ** (tang - 1)) - 1)) + 7) % 1000003
    cao, ra, j = math.ceil(math.log2(n)), [], i - 1
    for t in range(cao):
        a = min(j ^ 1, math.ceil(n / 2 ** t) - 1)
        ra.append(f"{nut(t, a)}{'L' if j % 2 else 'R'}")
        j //= 2
    return [nut(cao, 0)] + ra


def ten_gia(v):
    d = v.split()
    n = int(d[0])
    that, chu = d[1:n + 1], "abcdefghijklmnopqrstuvwxyz0123456789.-"

    def gan(s):
        cat = [(s[:i], s[i:]) for i in range(len(s) + 1)]
        return {a + b[1:] for a, b in cat} | {a + b[1:2] + b[:1] + b[2:] for a, b in cat} | {a + c + b[k:] for a, b in cat for c in chu for k in (0, 1)}

    def chuan(s):
        return re.sub("rn", "m", s.translate(str.maketrans("01", "ol")))
    ra = []
    for s in d[n + 2:]:
        g = [t for t in that if chuan(t) == chuan(s) or t in gan(s)]
        ra += ["OK"] if s in that else ["WARN", g[0]] if g else ["UNKNOWN"]
    return ra


def co_tcp(v):
    ra = []
    for x in bytes.fromhex(v):
        c = [t for t, b in (("FIN", 1), ("SYN", 2), ("RST", 4), ("PSH", 8), ("ACK", 16), ("URG", 32)) if x & b]
        ra += (c or ["-"]) + ["ODD"] * (not c or {"SYN", "FIN"} <= {*c} or {"SYN", "RST"} <= {*c} or "FIN" in c and "ACK" not in c)
    return ra


def quyen_tep(v):
    ra = []
    for q in v.split():
        m = int(q, 8)
        ra += [stat.filemode(m)[1:]] + ["SUID"] * bool(m & stat.S_ISUID) + ["WORLD"] * bool(m & stat.S_IWOTH and not m & stat.S_ISVTX)
    return ra


CACH_KHAC = {
    "cn_dong_ho": lambda v: [(lambda h, m, s: f"{h}:{m:02}:{s:02}")(*(lambda d: (d.days * 24 + d.seconds // 3600, d.seconds // 60 % 60, d.seconds % 60))(__import__("datetime").timedelta(seconds=int(v))))],
    "cn_ky_tu": lambda v: [len(re.findall(m, v)) for m in ("[A-Z]", "[a-z]", r"\d", "[^A-Za-z0-9]")],
    "cn_tien_dien": tien_dien,
    "cn_doan_so": lambda v: (lambda f: f(f, 1, *so(v)))(lambda f, a, b, x: (lambda g: [g] if g == x else [g] + (f(f, g + 1, b, x) if g < x else f(f, a, g - 1, x)))((a + b) // 2)),
    "cn_fizzbuzz": lambda v: [{1: "Fizz", 2: "Buzz", 3: "FizzBuzz"}.get((i % 3 == 0) + 2 * (i % 5 == 0), i) for i in range(1, int(v) + 1)],
    "cn_dem_tu": dem_tu, "cn_vao_ban": vao_ban, "cn_so_chi_tieu": so_chi_tieu,
    "cp_lru": lru, "cp_goi_y_tu": goi_y_tu, "cp_huffman": huffman,
    "cp_utf8": lambda v: " ".join(chr(int(x, 16)).encode().hex(" ") for x in v.split()).upper().split(),
    "cp_lap_dai": lap_dai, "cp_scc": scc, "cp_bao_loi": bao_loi, "cp_crt": crt, "cp_thu_gom": thu_gom, "cp_raft": raft, "cp_thang_tu": thang_tu,
    "cp_luong_max": luong_max, "cp_tram_sac": tram_sac, "cp_tach_tu": tach_tu, "cp_vong_bam": vong_bam, "cp_bloom": bloom, "cp_semver": semver,
    "an_otp": otp, "an_jwt": jwt, "an_tuyen": tuyen, "an_do_mk": do_mk, "an_duong_dan": duong_dan, "an_entropy": entropy, "an_luat_thua": luat_thua,
    "an_iam": iam, "an_gao": gao, "an_trung_khoa": trung_khoa, "an_pkcs7": pkcs7, "an_dh": dh, "an_dns": dns, "an_kiem_ip": kiem_ip,
    "an_merkle": merkle, "an_ten_gia": ten_gia, "an_co_tcp": co_tcp, "an_quyen_tep": quyen_tep,
    "an_thoat_html": lambda v: html.escape(v).split(),
}

# Điểm công bố của các lỗ hổng thật (NVD) và vài trường hợp biên của công thức.
CVSS = {"AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H": 10.0,      # CVE-2021-44228 Log4Shell
        "AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N": 7.5,       # CVE-2014-0160 Heartbleed
        "AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H": 7.8,       # CVE-2021-4034 PwnKit
        "AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H": 8.1,       # CVE-2017-0144 EternalBlue
        "AV:L/AC:H/PR:L/UI:N/S:C/C:H/I:N/A:N": 5.6,       # CVE-2017-5754 Meltdown
        "AV:N/AC:L/PR:L/UI:R/S:C/C:L/I:L/A:N": 5.4, "AV:P/AC:H/PR:H/UI:R/S:U/C:N/I:N/A:N": 0.0}


def test_du_cach_khac():
    assert len(NC) == 78 and len(MC) == 33 and set(CACH_KHAC) | {"an_cvss"} | set(MC) == set(NC)


@pytest.mark.parametrize("khoa", CACH_KHAC)
def test_loi_giai_khop_cach_khac(khoa):
    lam = 0
    for s in range(12):
        for t in bo_test(khoa, s)["tests"]:
            kq = CACH_KHAC[khoa](t["vao"])
            if kq is not None:
                lam += 1
                assert t["ra"].split() == [str(x) for x in kq], t["vao"]
    assert lam > 60


def test_cvss_khop_diem_cong_bo():
    from thuat_toan.bai_tap import chay_loi_giai
    for v, diem in CVSS.items():
        assert float(chay_loi_giai("an_cvss", "CVSS:3.1/" + v).split()[0]) == diem, v


@pytest.mark.parametrize("khoa", NC + LM)
def test_vi_du_trong_de(khoa):
    b, tests = BAI_TAP[khoa], bo_test(khoa, 1)["tests"]
    for (vao, ra), t in zip(b["mau"], tests):
        assert t["vao"] == vao and [d.split() for d in dong(ra)] == [d.split() for d in dong(t["ra"])]
    assert all(t["ra"].strip() for t in tests) and len({t["ra"] for s in range(8) for t in bo_test(khoa, s)["tests"]}) >= 5


@pytest.mark.skipif(not shutil.which("gcc"), reason="máy này không có gcc")
@pytest.mark.parametrize("khoa", MC)
def test_loi_giai_c(khoa, tmp_path):
    (tmp_path / "a.c").write_text(BAI_TAP[khoa]["c"])
    p = subprocess.run(["gcc", "-std=gnu17", "-O1", "-Wall", "-Wextra", "-Wno-unused-result", "-Werror", "-fsanitize=undefined,address", "-fno-sanitize-recover", "-o", "a", "a.c", "-lm"], cwd=tmp_path, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    tests = [t for s in range(6) for t in bo_test(khoa, s)["tests"]]
    with ThreadPoolExecutor(4) as e:
        ket = list(e.map(lambda t: subprocess.run([tmp_path / "a"], input=t["vao"] + "\n", capture_output=True, text=True, timeout=20), tests))
    for t, k in zip(tests, ket):
        assert k.returncode == 0, k.stderr[:600]
        assert [d.split() for d in dong(t["ra"].rstrip())] == [d.split() for d in dong(k.stdout.rstrip())], t["vao"]


def test_vecto_chuan_cua_nhung():
    """Giá trị kiểm tra công bố của các chuẩn, tính bằng đúng hàm mà bộ sinh dữ liệu dùng."""
    from thuat_toan.bai_tap_nhung import _crc8, _crc16
    assert _crc8(b"123456789") == 0xA1 and _crc16(b"123456789") == 0x4B37
    x, n = 0xACE1, 0
    while n == 0 or x != 0xACE1:
        x, n = x >> 1 | ((x ^ x >> 2 ^ x >> 3 ^ x >> 5) & 1) << 15, n + 1
    assert n == 65535


@pytest.mark.parametrize("khoa", NC + LM)
def test_trang_bai_tap(khoa):
    b, c = BAI_TAP[khoa], app.test_client()
    assert b["bai"] in MUC and khoa in BAI_THEO_BAI_HOC[b["bai"]] and b["muc"] in (1, 2, 3) and len(b["goi_y"]) == 2
    en, vi = (c.get(f"/bai-tap/{khoa}?lang={l}").get_data(as_text=True) for l in ("en", "vi"))
    than = en[en.index("<main"):en.index("</main>")]
    assert not _VIET.findall(than)
    with app.test_request_context():
        url = muc_hoc(b["bai"])[2]
    assert f'href="{url}"' in vi and f'href="{url}"' in en
    assert f'href="/bai-tap/{khoa}"' in c.get(url).get_data(as_text=True)
    assert ("cham-c" in vi) == ("c" in b) == ('value="c" class="size-4 accent-brand-700 dark:accent-brand-400" checked' in vi)
