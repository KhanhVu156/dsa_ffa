"""Bài tập theo thuật toán: lời giải mẫu khớp một cách tính độc lập (vét cạn hoặc thư viện chuẩn), liên kết hai chiều với bài học."""
import collections
import functools
import heapq
import itertools as it
import math
import re

import pytest

from app import app
from test_bai_tap import dong, phang, so
from thuat_toan import DANH_MUC
from thuat_toan.bai_tap import BAI_TAP, bo_test
from thuat_toan.bai_tap_tt import BAI_THEO_BAI_HOC

TT = [k for k in BAI_TAP if k.startswith("tt_")]


def day(v):
    return so(dong(v)[1])


def bang(v, bo=1):
    return [so(d) for d in dong(v)[bo:] if d.strip()]


def doan_con(a):
    return [a[i:j] for i in range(len(a)) for j in range(i + 1, len(a) + 1)]


def day_con(a):
    return [c for k in range(len(a) + 1) for c in it.combinations(a, k)]


def tang(c):
    return all(x < y for x, y in it.pairwise(c))


def ngoac_dung(s):
    while "()" in s:
        s = s.replace("()", "")
    return not s


def hai_dau(v):
    return so(dong(v)[0]), day(v)


def ngan_nhat(n, canh):
    """Floyd–Warshall trên các cung (u, v, c)."""
    d = [[0 if i == j else math.inf for j in range(n + 1)] for i in range(n + 1)]
    for u, v, c in canh:
        d[u][v] = min(d[u][v], c)
    for k, i, j in it.product(range(1, n + 1), repeat=3):
        d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d


def to_duoc(n, canh, k):
    return next((m for m in it.product(range(1, k + 1), repeat=n) if all(m[u - 1] != m[v - 1] for u, v in canh)), None)


def luoi(v):
    return {(i, j): c for i, d in enumerate(dong(v)[1:]) for j, c in enumerate(d)}


def lan(o, s, di_duoc):
    xa, bien = {s: 0}, [s]
    for x, y in bien:
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in o and di_duoc(o[p]) and p not in xa:
                xa[p] = xa[x, y] + 1
                bien.append(p)
    return xa


def dem_dao(v):
    o = luoi(v)
    dao = {frozenset(lan(o, p, "#".__eq__)) for p in o if o[p] == "#"}
    return len(dao), max(map(len, dao), default=0)


def me_cung(v):
    o = luoi(v)
    vt = {c: p for p, c in o.items()}
    return lan(o, vt["S"], "#".__ne__).get(vt["E"], -1)


def hai_doi(v):
    n, canh = so(v)[0], bang(v)
    return to_duoc(n, canh, 2) or "KHONG"


def co_lai(v):
    n, canh = so(v)[0], bang(v)
    d = ngan_nhat(n, canh)
    if any(d[i][i] < 0 for i in range(1, n + 1)):
        return "CO CHU TRINH AM"
    return ["X" if x == math.inf else x for x in d[1][1:]]


def keo_dien(v):
    n, canh = so(v)[0], bang(v)
    return min((sum(c for *_, c in ds) for ds in it.combinations(canh, n - 1)
                if all(x < math.inf for x in ngan_nhat(n, [c for a, b, _ in ds for c in ((a, b, 1), (b, a, 1))])[1][1:])), default=-1)


def mon_truoc(v):
    n, canh = so(v)[0], bang(v)
    con, kq = list(range(1, n + 1)), []
    while con:
        duoc = [x for x in con if not any(b == x and a in con for a, b in canh)]
        if not duoc:
            return "VONG"
        kq.append(duoc[0])
        con.remove(duoc[0])
    return kq


def la_bst(v):
    def dung(a):
        if not a:
            return True
        be = [x for x in a[1:] if x < a[0]]
        return a[1:len(be) + 1] == be and dung(be) and dung(a[len(be) + 1:])
    return "YES" if dung(day(v)) else "NO"


def duyet_sau(v):
    def di(t, g):
        if not t:
            return []
        i = g.index(t[0])
        return di(t[1:i + 1], g[:i]) + di(t[i + 1:], g[i + 1:]) + t[:1]
    return di(so(dong(v)[1]), so(dong(v)[2]))


def tong_doan(v):
    a, kq = [0, *day(v)], []
    for d in dong(v)[2:]:
        lenh, x, y = d.split()
        if lenh == "C":
            a[int(x)] += int(y)
        else:
            kq.append(sum(a[int(x):int(y) + 1]))
    return kq


def ngan_xep(v):
    a, kq = [], []
    for d in dong(v)[1:]:
        if d[:2] == "PU":
            a.append(int(d.split()[1]))
        elif d == "MIN":
            kq.append(min(a, default="RONG"))
        else:
            a = a[:-1]
    return kq


def ha_noi(n, a="A", c="C", b="B"):
    return [*ha_noi(n - 1, a, b, c), (n, a, c), *ha_noi(n - 1, b, c, a)] if n else []


def khoang_cach(a, b):
    @functools.lru_cache(None)
    def f(i, j):
        if not i or not j:
            return i + j
        return min(f(i - 1, j) + 1, f(i, j - 1) + 1, f(i - 1, j - 1) + (a[i - 1] != b[j - 1]))
    return f(len(a), len(b))


def nhan_day(v):
    @functools.lru_cache(None)
    def f(d):                      # bỏ dần từng mốc ở giữa: nhân hai ma trận kề nhau
        return min((d[i - 1] * d[i] * d[i + 1] + f(d[:i] + d[i + 1:]) for i in range(1, len(d) - 1)), default=0)
    return f(tuple(day(v)))


def nguoi_cuoi(v):
    n, k = so(v)
    hang, kq = collections.deque(range(1, n + 1)), []
    while hang:
        hang.rotate(1 - k)
        kq.append(hang.popleft())
    return kq


def xoan(v):
    a, kq = bang(v), []
    while a:
        kq += a[0]
        a = [list(c) for c in zip(*a[1:])][::-1]
    return kq


def viec(v):
    ds = bang(v)
    return max(sum(p for *_, p in c) for c in day_con(ds) if all(a[1] <= b[0] or b[1] <= a[0] for a, b in it.combinations(c, 2)))


def nguyen_to(n):
    return n > 1 and all(n % i for i in range(2, math.isqrt(n) + 1))


def bo_ba(v):
    return sorted({tuple(sorted(c)) for c in it.combinations(day(v), 3) if sum(c) == 0}) or "KHONG CO"


def hau(v):
    ban = dong(v)[1:]
    n = len(ban)
    return sum(all(ban[h][c] == "." for h, c in enumerate(p)) and len({h + c for h, c in enumerate(p)}) == n == len({h - c for h, c in enumerate(p)})
               for p in it.permutations(range(n)))


def cho_hang(v):
    (n, D), a = hai_dau(v)
    return min(max(sum(a[i:j]) for i, j in it.pairwise((0, *c, n))) for k in range(D) for c in it.combinations(range(1, n), k))


def phan_hoach(n):
    return [c for c in sorted((c[::-1] for c in day_con(range(1, n + 1)) if sum(c) == n), reverse=True)]


def dem_to_hop(v, k_co_dinh):
    dau, a = hai_dau(v)
    return sum(sum(c) == dau[-1] for c in (it.combinations(a, dau[1]) if k_co_dinh else day_con(a)))


def tang_nang(v):
    c = max((c for c in day_con(day(v)) if c and tang(c)), key=sum)
    return sum(c), c


def chu_ky(s):
    return next((s[:p], len(s) // p) for p in range(1, len(s) + 1) if s[:p] * (len(s) // p) == s)


def nhom(v):
    tu = v.split()
    return [[y for y in tu if sorted(y) == sorted(x)] for i, x in enumerate(tu) if not any(sorted(y) == sorted(x) for y in tu[:i])]


def noi_day(a):
    return 0 if len(a) == 1 else min(a[i] + a[j] + noi_day(tuple(sorted(a[:i] + a[i + 1:j] + a[j + 1:] + (a[i] + a[j],)))) for i, j in {(0, 1), (0, len(a) - 1), (len(a) - 2, len(a) - 1)})


def doi_tien(v, dem):
    (_, S), xu = hai_dau(v)
    so_dong = [n for lan in it.product(*(range(S // c + 1) for c in xu[1:])) if (con := S - sum(x * c for x, c in zip(lan, xu[1:]))) >= 0 and con % xu[0] == 0
               for n in [sum(lan) + con // xu[0]]]
    return len(so_dong) if dem else min(so_dong, default=-1)


def noi_bot(v):
    a = day(v)
    mot = a[:]
    for j in range(len(a) - 1):
        mot[j:j + 2] = sorted(mot[j:j + 2])
    return sum(x > y for x, y in it.combinations(a, 2)), mot


CACH_KHAC = {
    "cat_vuong": lambda v: math.prod(so(v)) // math.gcd(*so(v)) ** 2,
    "den_nhay": lambda v: math.lcm(*day(v)),
    "dem_nguyen_to": lambda v: [sum(map(nguyen_to, range(a, b + 1))) for a, b in bang(v)],
    "doan_max": lambda v: max(map(sum, doan_con(day(v)))),
    "doan_vong": lambda v: (lambda a: max(sum((a + a)[i:i + k]) for i in range(len(a)) for k in range(1, len(a) + 1)))(day(v)),
    "bac_hong": lambda v: (lambda n, h: functools.lru_cache(None)(f := lambda i: i == n or (i < n and i not in h and f(i + 1) + f(i + 2)))(0) if n < 25 else BO_QUA)(so(v)[0], day(v)),
    "cap_tong": lambda v: sum(x + y == so(v)[1] for x, y in it.combinations(day(v), 2)),
    "bo_ba": bo_ba,
    "so_lan_doi": noi_bot,
    "ba_phan": lambda v: (lambda p, a: sorted(a, key=lambda x: (x > p) - (x < p)))(so(v)[1], day(v)),
    "ghep_so": lambda v: max(int("".join(p)) for p in it.permutations(dong(v)[1].split())),
    "dem_x": lambda v: [day(v).count(x) for x in so(dong(v)[2])],
    "xoay": lambda v: (lambda x, a: a.index(x) if x in a else -1)(so(v)[1], day(v)),
    "cho_hang": cho_hang,
    "thu_k": lambda v: list(heapq.merge(*bang(v)))[so(v)[2] - 1],
    "hay_gap": lambda v: [x for x, _ in collections.Counter(sorted(day(v))).most_common(so(v)[1])],
    "xep_hang": lambda v: (lambda ds: [(1 + sum(int(e) > int(d) for _, e in ds), t) for t, d in sorted(sorted(ds), key=lambda x: int(x[1]), reverse=True)])([d.split() for d in dong(v)[1:]]),
    "gop_doan": lambda v: (lambda o: [((min(g)) // 2, max(g) // 2) for g in o])([[x for _, x in g] for _, g in it.groupby(enumerate(sorted({x for a, b in bang(v) for x in range(2 * a, 2 * b + 1)})), lambda t: t[1] - t[0])]),
    "khong_11": lambda v: [s for s in map("".join, it.product("01", repeat=int(v))) if "11" not in s],
    "chon_k": lambda v: dem_to_hop(v, True),
    "hoan_vi_sau": lambda v: (lambda a: (lambda p: p[p.index(a) + 1] if p.index(a) + 1 < len(p) else "HET")(list(it.permutations(sorted(a)))))(tuple(day(v))),
    "hoan_vi_k": lambda v: next(it.islice(it.permutations(range(1, so(v)[0] + 1)), so(v)[1] - 1, None)) if so(v)[0] < 9 else BO_QUA,
    "hau_cam": hau,
    "sinh_ngoac": lambda v: [s for s in map("".join, it.product("()", repeat=2 * int(v))) if ngoac_dung(s)],
    "dem_tap_con": lambda v: dem_to_hop(v, False) if so(v)[0] < 15 else BO_QUA,
    "phan_hoach": lambda v: phan_hoach(int(v)),
    "buoc_ha_noi": lambda v: ha_noi(so(v)[0])[so(v)[1] - 1] if so(v)[0] < 12 else BO_QUA,
    "so_mau": lambda v: next(k for k in it.count(1) if to_duoc(so(v)[0], bang(v), k)),
    "to_hop_mod": lambda v: (lambda n, k, m: math.comb(n, k) % m)(*so(v)),
    "mu_mod": lambda v: pow(*so(v)),
    "it_xu": lambda v: doi_tien(v, False),
    "dem_cach_doi": lambda v: doi_tien(v, True),
    "nhieu_viec": lambda v: max(len(c) for c in day_con(bang(v)) if all(a[1] <= b[0] or b[1] <= a[0] for a, b in it.combinations(c, 2))),
    "so_phong": lambda v: max(sum(s <= t < f for s, f in bang(v)) for t in range(60)),
    "noi_day": lambda v: noi_day(tuple(sorted(day(v)))),
    "tang_dai": lambda v: (lambda f: max(f))((lambda a: [functools.reduce(lambda f, i: f + [1 + max([f[j] for j in range(i) if a[j] < a[i]], default=0)], range(len(a)), [])])(day(v))[0]),
    "tang_nang": tang_nang,
    "ba_lo": lambda v: max(sum(g for _, g in c) for c in day_con(bang(v)) if sum(w for w, _ in c) <= so(v)[1]),
    "chia_deu": lambda v: min(abs(sum(day(v)) - 2 * sum(c)) for c in day_con(day(v))),
    "chung_dai": lambda v: (lambda x, y: max(len(c) for c in {*day_con(x)} & {*day_con(y)}))(*dong(v)),
    "sua_chinh_ta": lambda v: (lambda s, ds: min(((d, i, t) for i, t in enumerate(ds) for d in [khoang_cach(s, t)]))[::-2])(dong(v)[0], dong(v)[1].split()),
    "luoi_da": lambda v: (lambda o, n, m: functools.lru_cache(None)(f := lambda i, j: 0 if o.get((i, j), "#") == "#" else 1 if (i, j) == (n - 1, m - 1) else f(i + 1, j) + f(i, j + 1))(0, 0))(luoi(v), *so(dong(v)[0])),
    "nghich_the": lambda v: sum(x > y for x, y in it.combinations(day(v), 2)),
    "nhan_day": nhan_day,
    "bo_ngoac": lambda v: len(v) - max(len(c) for c in {*day_con(v)} if ngoac_dung("".join(c))),
    "ngoac_dai": lambda v: max([len(s) for s in doan_con(v) if ngoac_dung(s)], default=0),
    "may_tinh": lambda v: eval(v),
    "dao_nhom": lambda v: (lambda k, a: [(g[::-1] if len(g) == k else g) for g in (a[i:i + k] for i in range(0, len(a), k))])(so(v)[1], day(v)),
    "nguoi_cuoi": nguoi_cuoi,
    "max_cua_so": lambda v: (lambda k, a: [max(a[i:i + k]) for i in range(len(a) - k + 1)])(so(v)[1], day(v)),
    "ngay_am_hon": lambda v: (lambda a: [next((j - i for j in range(i, len(a)) if a[j] > a[i]), 0) for i in range(len(a))])(day(v)),
    "bang_quang_cao": lambda v: max(min(s) * len(s) for s in doan_con(day(v))),
    "ngan_xep_min": ngan_xep,
    "dem_dao": dem_dao,
    "me_cung": me_cung,
    "hai_doi": hai_doi,
    "duong_re": lambda v: [-1 if x == math.inf else x for x in ngan_nhat(so(v)[0], [c for a, b, w in bang(v) for c in ((a, b, w), (b, a, w))])[so(dong(v)[0])[2]][1:]],
    "co_lai": co_lai,
    "keo_dien": keo_dien,
    "mon_truoc": mon_truoc,
    "la_bst": la_bst,
    "trung_vi": lambda v: (lambda a: [sorted(a[:t])[(t + 1) // 2 - 1] for t in range(1, len(a) + 1)])(day(v)),
    "tong_doan": tong_doan,
    "duyet_sau": duyet_sau,
    "vi_tri_mau": lambda v: [m.start() for m in re.finditer(f"(?={dong(v)[1]})", dong(v)[0])] or "KHONG CO",
    "chu_ky": chu_ky,
    "nhom_dao_chu": nhom,
    "xoan": xoan,
    "viec_co_luong": viec,
    "tre_nhat": lambda v: min(max(0, *(sum(t for t, _ in p[:i + 1]) - p[i][1] for i in range(len(p)))) for p in it.permutations(bang(v))),
}
BO_QUA = object()                  # dữ liệu quá lớn cho vét cạn


def test_du_cach_khac():
    assert {"tt_" + k for k in CACH_KHAC} == set(TT) and len(TT) == 70


@pytest.mark.parametrize("khoa", CACH_KHAC)
def test_loi_giai_khop_vet_can(khoa):
    lam = 0
    for s in range(12):
        for t in bo_test("tt_" + khoa, s)["tests"]:
            kq = CACH_KHAC[khoa](t["vao"])
            if kq is not BO_QUA:
                lam += 1
                assert t["ra"].split() == [str(int(x)) if x in ("True", "False") else x for x in phang(kq)], t["vao"]
    assert lam > 80


@pytest.mark.parametrize("khoa", TT)
def test_gan_voi_bai_hoc(khoa):
    b = BAI_TAP[khoa]
    c = app.test_client()
    assert b["bai"] in DANH_MUC and khoa in BAI_THEO_BAI_HOC[b["bai"]] and b["muc"] in (1, 2, 3) and len(b["goi_y"]) == 2
    assert f'algo={b["bai"]}"' in c.get(f"/bai-tap/{khoa}?lang=vi").text
    assert f'href="/bai-tap/{khoa}"' in c.get(f"/thuat-toan?algo={b['bai']}&lang=vi").text
