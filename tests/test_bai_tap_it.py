"""Bài tập SQL, Git, Docker, hệ điều hành: lời giải mẫu khớp cách tính độc lập, cách làm khác cũng đậu, cách làm sai thì trượt."""
import fnmatch
import io
import itertools as it
import re
import sqlite3
from contextlib import redirect_stdout
from fractions import Fraction

import pytest

from app import app
from test_bai_tap import dong, phang, so
from thuat_toan import DANH_MUC
from thuat_toan.bai_tap import BAI_TAP, bo_test
from thuat_toan.bai_tap_it import KHUNG
from thuat_toan.bai_tap_tt import BAI_THEO_BAI_HOC

IT = [k for k in BAI_TAP if k[:3] in ("sq_", "gi_", "dc_", "os_")]


def cham(khoa, ma):
    """Số test đậu và tổng số test khi nộp bài ma cho bài có khung."""
    dung = tong = 0
    khung = compile(KHUNG[BAI_TAP[khoa]["khung"]], khoa, "exec")
    for s in range(4):
        for t in bo_test(khoa, s)["tests"]:
            ra, tong = io.StringIO(), tong + 1
            with pytest.MonkeyPatch.context() as m, redirect_stdout(ra):
                m.setattr("sys.stdin", io.StringIO(t["vao"] + "\n"))
                try:
                    exec(khung, {"__name__": "__main__", "MA": ma})
                except Exception:
                    continue
            dung += ra.getvalue().split() == t["ra"].split()
    return dung, tong


# ---------- Tính lại bằng Python thuần ----------
def nap(v):
    """Các bảng trong input: {tên: [dòng]}, đọc bằng SELECT * rồi tính tiếp ngoài SQL."""
    db = sqlite3.connect(":memory:")
    db.executescript(v.partition("-- KIEM TRA")[0])
    return {t: db.execute(f"SELECT * FROM {t}").fetchall() for t, in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()}


viet = lambda ds: [" | ".join("NULL" if o is None else str(o) for o in d) for d in ds]
co_diem = lambda b: [x for x in b["sv"] if x[3] is not None]


def tb_lop(b):
    nhom = {}
    for *_, lop, d in co_diem(b):
        nhom.setdefault(lop, []).append(d)
    return {k: sum(v) / len(v) for k, v in nhom.items()}, nhom


def don_khach(b):
    tien = {}
    for _, k, n, t in sorted(b["don"], key=lambda d: d[2]):
        truoc = tien.setdefault(k, [])
        truoc.append(t)
        yield k, n, t, sum(truoc), t - truoc[-2] if len(truoc) > 1 else None


def cap_duoi(b):
    sep = {m: s for m, _, s in b["nv"]}

    def cap(m):
        d = 0
        while m != 1:
            m, d = sep[m], d + 1
            if m is None:
                return None
        return d
    return sorted(((t, cap(m)) for m, t, _ in b["nv"] if cap(m)), key=lambda x: (x[1], x[0]))


def chuyen(b):
    (tu, den, tien), = b["lenh"]
    du = dict(b["tk"])
    if du[tu] >= tien:
        du[tu] -= tien
        du[den] += tien
    return du.items()


def round_robin(v):
    (n, q), *viec = (so(d) for d in dong(v))
    con, xong, luc, hang, toi = [x[1] for x in viec], [0] * n, 0, [], set()
    while any(con):
        den = lambda: hang.extend(i for i in sorted(set(range(n)) - toi, key=lambda i: (viec[i][0], i)) if viec[i][0] <= luc and not toi.add(i))
        den()
        if not hang:
            luc += 1
            continue
        i = hang.pop(0)
        for _ in range(q):                 # từng giây một; ai tới trong lượt này thì vào hàng trước việc bị ngắt
            luc, con[i] = luc + 1, con[i] - 1
            den()
            if not con[i]:
                xong[i] = luc
                break
        else:
            hang.append(i)
    return xong


def muc_mlfq(v):
    (k, S), q, ts = map(so, dong(v))
    vong = [min(m, k - 1) for m in range(k) for _ in range(q[m] if m < k - 1 else S)][:S]      # mức ở từng giây của một chu kỳ
    return [vong[(t - 1) % S] for t in ts]


def cong_bang(v):
    (n, T), w = map(so, dong(v))
    # nhịp thứ j của việc i bắt đầu ở thời gian ảo j / w[i]; T nhịp đầu tiên theo thứ tự (thời gian ảo, i)
    dau = sorted((Fraction(j, w[i]), i) for i in range(n) for j in range(T))[:T]
    return [sum(i == x for _, x in dau) for i in range(n)]


def dich_trang(v):
    n, *d = dong(v)
    bang = {int(a) * 1024 + int(b): int(k) for a, b, k in map(str.split, d[:-1])}
    return [("%08X" % (bang[int(x, 16) // 4096] * 4096 + int(x, 16) % 4096)) if int(x, 16) // 4096 in bang else "LOI TRANG" for x in d[-1].split()]


def dong_ho(v):
    from thuat_toan.he_dieu_hanh import thay_trang
    (k,), t = map(so, dong(v))
    kq = thay_trang(t, k, "CLOCK")
    return [sum(not c for _, c, _ in kq), kq[-1][2]]


def malloc(v):
    d = [x.split() for x in dong(v)]
    o, ra = [None] * int(d[0][0]), []
    for lenh, i, *c in d[1:]:
        if lenh == "free":
            o = [None if x == i else x for x in o]
            continue
        n = int(c[0])
        vt = next((a for a in range(len(o) - n + 1) if not any(o[a:a + n]) and (a == 0 or o[a - 1])), -1)
        if vt >= 0:
            o[vt:vt + n] = [i] * n
        ra.append(vt)
    return ra + [max((len(list(g)) for t, g in it.groupby(o) if t is None), default=0)]


def xen_ke(v):
    gt, tt = map(so, dong(v))
    vt = [[j for j, t in enumerate(tt) if t == i + 1] for i in range(len(gt))]
    # giá trị mà luồng đọc được là kết quả của lần ghi gần nhất trước đó
    cua = lambda i: gt[i] + max(((vt[k][2], cua(k)) for k in range(len(gt)) if vt[k][2] < vt[i][0]), default=(0, 0))[1]
    return [cua(max(range(len(gt)), key=lambda i: vt[i][2])), sum(gt)]


def bo_dem(v):
    k, tt = int(dong(v)[0]), dong(v)[1]
    co = p = c = 0
    for x in tt:
        p, c = p + (x == "P"), c + (x == "C")
        while p and co < k or c and co:
            if p and co < k:
                p, co = p - 1, co + 1
            else:
                c, co = c - 1, co - 1
    return [p, c, co]


def vong_cho(v):
    n, *w = so(v)
    toi = {i: {w[i - 1]} - {0} for i in range(1, n + 1)}
    for _ in range(n):
        toi = {i: s | set().union(*(toi[j] for j in s)) for i, s in toi.items()}
    return [i for i in toi if i in toi[i]] or "KHONG"


def compose(v):
    d = [x.split() for x in dong(v)[1:]]
    chay = dict.fromkeys((x[0] for x in d), 0)
    khoe = dict(chay)
    for _ in d:                            # lặp tới khi ổn định, không cần thứ tự
        for t, a, b, can in d:
            chay[t] = int(a) + max([0] + [(khoe if c[-1] == "h" else chay)[c[:-2]] for c in can.split(",") if can != "-"])
            khoe[t] = chay[t] + int(b)
    return max(khoe.values())


def bo_qua(v):
    d = dong(v)
    n = int(d[0])
    mau, tep = d[1:n + 1], d[n + 2:]
    # đi từ dưới lên: dòng khớp đầu tiên gặp được là dòng quyết định
    return [t for t in tep if next((m[0] == "!" for m in mau[::-1] if fnmatch.fnmatchcase(t, m.lstrip("!"))), True)] or "KHONG CO"


CACH_KHAC = {
    "sq_top3": lambda v: viet(sorted(((x[1], x[3]) for x in co_diem(nap(v))), key=lambda x: (-x[1], x[0]))[:3]),
    "sq_chua_diem": lambda v: viet(sorted((x[1], x[2], 0) for x in nap(v)["sv"] if x[3] is None)),
    "sq_tb_lop": lambda v: (lambda b: viet((k, sum(x[2] == k for x in b["sv"]), int(tb_lop(b)[0][k] * 100 + .5) / 100) for k in sorted(tb_lop(b)[1]) if len(tb_lop(b)[1][k]) > 1))(nap(v)),
    "sq_khong_don": lambda v: (lambda b: sorted(t for m, t in b["khach"] if m not in {d[1] for d in b["don"]}))(nap(v)),
    "sq_tong_khach": lambda v: (lambda b: viet(sorted(((t, len(x := [d[3] for d in b["don"] if d[1] == m]), sum(x)) for m, t in b["khach"]), key=lambda x: (-x[2], x[0]))))(nap(v)),
    "sq_tren_tb": lambda v: (lambda b: viet(sorted(((x[1], x[2], x[3]) for x in co_diem(b) if x[3] > tb_lop(b)[0][x[2]]), key=lambda x: (x[1], x[0]))))(nap(v)),
    "sq_dau_lop": lambda v: (lambda b: viet(sorted((x[2], x[1], x[3]) for x in co_diem(b) if x[3] == max(tb_lop(b)[1][x[2]]))))(nap(v)),
    "sq_cong_don": lambda v: viet(sorted(don_khach(nap(v)), key=lambda x: x[:2])),
    "sq_cap_duoi": lambda v: viet(cap_duoi(nap(v))),
    "sq_xoa_trung": lambda v: viet(sorted((m, e) for e, m in {e: m for m, e in sorted(nap(v)["tk"], reverse=True)}.items())),
    "sq_chuyen_tien": lambda v: viet(chuyen(nap(v))),
    "sq_tach_bang": lambda v: (lambda b: viet(sorted({x[1:] for x in b["dk_cu"]})) + viet(sorted(x[:2] for x in b["dk_cu"])))(nap(v)),
    "sq_sua_mat": lambda v: (lambda b: viet((m, d + sum(t for k, t in b["nap"] if k == m)) for m, d in b["tk"]))(nap(v)),
    # một chỉ mục (khach, ngay): câu nào có khach = thì tìm thẳng, câu chỉ có ngay thì quét
    "sq_chi_muc": lambda v: [("SEARCH -" if "khach = 2" in c else "SCAN -") if c.startswith("EXPLAIN") else sum(d[1] == 2 for d in nap(v)["don"]) for c in dong(v.split("-- KIEM TRA\n")[1])],
    "dc_cong": lambda v: (lambda d: [[t, "LOI" if c.split(":")[0] in [x[1].split(":")[0] for x in d[:i]] else "OK"] for i, (t, c) in enumerate(d)])([x.split() for x in dong(v)[1:]]),
    "dc_compose": compose,
    "dc_bo_qua": bo_qua,
    "os_fork": lambda v: sum(2 ** v.split()[1][:i].count("F") for i, c in enumerate(v.split()[1]) if c == "P") % (10 ** 9 + 7),
    "os_round_robin": round_robin,
    "os_uu_tien": muc_mlfq,
    "os_cong_bang": cong_bang,
    "os_dich_trang": dich_trang,
    "os_dong_ho": dong_ho,
    "os_malloc": malloc,
    "os_tranh_chap": xen_ke,
    "os_bo_dem": bo_dem,
    "os_be_tac": vong_cho,
    "os_thang_may": lambda v: (lambda h, yc: (lambda t: [t, max(yc + h) - h[0] + (max(yc + h) - min(yc) if min(yc) < h[0] else 0)])(sorted(yc, key=lambda x: (x < h[0], abs(x - h[0])))))(*map(so, dong(v))),
    "os_inode": lambda v: (lambda B, xs: [next((c for c, m in enumerate(it.accumulate((B // 4) ** c if c else 12 for c in range(4))) if x < m * B), -1) for x in xs])(so(v)[0], so(v)[1:]),
}

# Bài Git và Dockerfile: (cách làm khác vẫn đúng, cách làm hay sai)
CACH_LAM = {
    "gi_nhanh_moi": (["git branch tinh-nang\ngit checkout tinh-nang\necho xin-chao > moi.txt\ngit add .\ngit commit -m them-moi\ngit checkout main"], ["git switch -c tinh-nang\necho xin-chao > moi.txt\ngit commit -m them-moi\ngit switch main", "echo xin-chao > moi.txt\ngit add .\ngit commit -m them-moi"]),
    "gi_quen_tep": (["git reset --soft HEAD~0\ngit add quen.txt\ngit commit --amend"], ["git add quen.txt\ngit commit -m them", "git commit --amend --no-edit"]),
    "gi_nham_nhanh": (["git switch -c sua-loi\ngit branch -f main HEAD~2"], ["git reset --hard HEAD~2\ngit switch -c sua-loi", "git branch sua-loi\ngit reset --hard HEAD~1\ngit switch sua-loi"]),
    "gi_gop": (["git merge x --no-ff x\ngit branch -D x"], ["git switch x\ngit merge main\ngit switch main\ngit branch -D x", "git merge --no-ff x"]),
    "gi_lich_su_thang": (["git switch x\ngit rebase main\ngit branch -f main x\ngit switch main"], ["git merge x", "git rebase x"]),
    "gi_hoan_tac_chung": (["git revert --no-edit HEAD~"], ["git revert HEAD", "git reset --hard HEAD~2"]),
    "gi_cuu_commit": (["git branch cuu HEAD@{1}\ngit merge cuu\ngit branch -d cuu"], ["git reset --hard HEAD@{0}", "git reset HEAD@{1}"]),
    "gi_nhat_commit": (["git cherry-pick thu^"], ["git cherry-pick thu", "git merge thu"]),
    "dc_python": (['FROM python:3.13-slim\nWORKDIR /app\nEXPOSE 8000\nCOPY ./requirements.txt /app/\nRUN pip3 install -r requirements.txt\nCOPY ./ /app\nCMD [ "python" , "app.py" ]'],
                  ['FROM python:3.13-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nEXPOSE 8000\nCMD ["python", "app.py"]', 'FROM python:3.13-slim\nCMD ["python", "app.py"]', "xin chao"]),
    "dc_go": (['FROM golang:1.25 as b\nCOPY main.go go.mod /src/\nWORKDIR /src\nRUN CGO_ENABLED=0 go build -o /out/app .\nFROM alpine:3.22\nCOPY --from=0 /out/app /\nENTRYPOINT ["/app"]'],
              ['FROM golang:1.25\nWORKDIR /src\nCOPY . .\nRUN go build -o /out/app .\nCMD ["/out/app"]', 'FROM alpine:3.22\nCOPY . .\nRUN go build -o /app .\nCMD ["/app"]']),
    "dc_don_rac": (['FROM debian:13-slim\n# goi\nRUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*\nCOPY chay.sh /\nENTRYPOINT ["/chay.sh"]'],
                   ['FROM debian:13-slim\nRUN apt-get update && apt-get install -y curl\nRUN rm -rf /var/lib/apt/lists/*\nCOPY chay.sh /chay.sh\nCMD ["/chay.sh"]']),
    "dc_quyen": (['FROM node:24-alpine\nWORKDIR /app\nCOPY package*.json ./\nRUN npm ci --omit=dev\nCOPY server.js ./\nUSER node\nEXPOSE 3000\nCMD ["node","server.js"]'],
                 ['FROM node:24-alpine\nWORKDIR /app\nCOPY . .\nRUN npm install\nEXPOSE 3000\nCMD ["node", "server.js"]']),
}
CACH_LAM_SQL = {
    "sq_khong_don": (["SELECT k.ten FROM khach k LEFT JOIN don d ON d.khach = k.ma WHERE d.ma IS NULL ORDER BY 1"], ["SELECT ten FROM khach WHERE ma NOT IN (SELECT khach FROM don) ORDER BY ten"]),
    "sq_tong_khach": ([], ["SELECT k.ten, COUNT(*), COALESCE(SUM(tien), 0) t FROM khach k LEFT JOIN don d ON d.khach = k.ma GROUP BY k.ma ORDER BY t DESC, k.ten"]),
    "sq_xoa_trung": (["DELETE FROM tk AS a WHERE EXISTS (SELECT 1 FROM tk b WHERE b.email = a.email AND b.ma < a.ma)"], ["DELETE FROM tk;", "SELECT * FROM tk"]),
    "sq_chuyen_tien": (["BEGIN;\nUPDATE tk SET so_du = so_du - (SELECT tien FROM lenh) WHERE ma = (SELECT tu FROM lenh) AND so_du >= (SELECT tien FROM lenh);\nUPDATE tk SET so_du = so_du + (SELECT tien FROM lenh) WHERE changes() = 1 AND ma = (SELECT den FROM lenh);\nCOMMIT;"],
                       ["UPDATE tk SET so_du = so_du - (SELECT tien FROM lenh) WHERE ma = (SELECT tu FROM lenh);\nUPDATE tk SET so_du = so_du + (SELECT tien FROM lenh) WHERE ma = (SELECT den FROM lenh)"]),
    "sq_chi_muc": (["create unique index a on don(khach, ngay, tien)"], ["CREATE INDEX a ON don (ngay, khach)", "CREATE INDEX a ON don (khach)", "CREATE INDEX a ON don (khach, ngay); CREATE INDEX b ON don (ngay)"]),
}


def test_du_cach_khac():
    assert set(CACH_KHAC) | set(CACH_LAM) == set(IT) and len(IT) == 41
    assert {BAI_TAP[k]["bai"] for k in IT} == {k for k in DANH_MUC if k.startswith(("sql_", "git_", "dk_", "hdh_"))} - {"git_doi_tuong", "git_to_tien", "git_bisect", "git_day_len", "git_so_sanh", "sql_chi_muc"}


@pytest.mark.parametrize("khoa", CACH_KHAC)
def test_loi_giai_khop_cach_khac(khoa):
    for s in range(12):
        for t in bo_test(khoa, s)["tests"]:
            assert t["ra"].split() == phang(CACH_KHAC[khoa](t["vao"])), t["vao"]


@pytest.mark.parametrize("khoa", {**CACH_LAM, **CACH_LAM_SQL})
def test_cach_lam_khac_dau_cach_sai_truot(khoa):
    dung, sai = {**CACH_LAM, **CACH_LAM_SQL}[khoa]
    for ma in [BAI_TAP[khoa]["loi_giai"], *dung]:
        d, tong = cham(khoa, ma)
        assert d == tong, ma
    for ma in sai:
        d, tong = cham(khoa, ma)
        assert d < tong, ma


@pytest.mark.parametrize("khoa", IT)
def test_gan_voi_bai_hoc(khoa):
    b, c = BAI_TAP[khoa], app.test_client()
    assert khoa in BAI_THEO_BAI_HOC[b["bai"]] and b["muc"] in (1, 2, 3) and len(b["goi_y"]) == 2
    trang = c.get(f"/bai-tap/{khoa}?lang=vi").text
    assert f'algo={b["bai"]}"' in trang and f'href="/bai-tap/{khoa}"' in c.get(f"/thuat-toan?algo={b['bai']}&lang=vi").text
    assert ('id="ngon-ngu"' in trang) == ("khung" not in b) == ('id="tab-dan"' in trang)


def test_khung_khong_hong_vi_bai_la():
    """Bài làm bất kỳ chỉ được làm trượt test hoặc báo lỗi ngắn, không in gì trông như đáp án."""
    for khoa in IT:
        if "khung" in BAI_TAP[khoa]:
            for ma in ("", "abc", "git", "SELECT", 'FROM a\nCOPY [', "git reset --hard HEAD~99"):
                assert cham(khoa, ma)[0] < cham(khoa, ma)[1], (khoa, ma)


def test_khung_docker_doc_dung():
    assert re.search(r"def khung_docker", KHUNG["docker"]) and "MA" in KHUNG["sql"]
