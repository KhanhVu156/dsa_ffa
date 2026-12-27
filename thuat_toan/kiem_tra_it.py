"""Phép kiểm tra của các chương SQL, Git, Docker và hệ điều hành: đối chiếu với SQLite, thư viện chuẩn hoặc cách vét cạn."""

import bisect
import collections
import itertools

from . import csdl as cs, docker_co_ban as dk, git_co_ban as gb, he_dieu_hanh as hd
from .dich import them
from .kiem_tra import kt as _kt


def kt(khoa, vi, en, lan=100):
    return _kt(khoa, them(vi, en), lan)


def _dong(r, n=12, rong=True):
    return [(f"t{i}", r.choice("ABC"), None if rong and r.random() < .2 else r.randint(0, 6)) for i in range(r.randint(1, n))]


def _dag(r):
    """Lịch sử ngẫu nhiên: mỗi commit có một hoặc hai cha đứng trước nó."""
    cha = {"c0": []}
    for i in range(1, r.randint(2, 10)):
        cha[f"c{i}"] = r.sample(list(cha), r.randint(1, min(i, 2)))
    return cha


# ---------- SQL ----------
@kt("sql_chon", "Cùng câu SELECT chạy trên SQLite ra đúng các dòng đó, đúng thứ tự", "The same SELECT on SQLite gives exactly these rows in this order")
def _(r):
    b, ng, k = _dong(r), r.randint(0, 6), r.randint(0, 6)
    return cs.truy_van(b, "A", ng, k) == cs._sqlite({"sv(ten, lop, diem)": b}, "SELECT ten, diem FROM sv WHERE lop = 'A' AND diem >= ? ORDER BY diem DESC, ten LIMIT ?", (ng, k))


@kt("sql_null", "NOT IN khớp SQLite với mọi cách trộn NULL", "NOT IN matches SQLite for every mix of NULLs", 200)
def _(r):
    cot, ds = ([r.choice([None, 1, 2, 3, 4]) for _ in range(r.randint(1, 6))] for _ in "12")
    return [(x,) for x in cs.loc_khong_trong(cot, ds)] == cs._sqlite({"t(x)": [(x,) for x in cot]}, f"SELECT x FROM t WHERE x NOT IN ({', '.join('?' * len(ds))})", ds)


@kt("sql_nhom", "Số dòng, số điểm và trung bình từng nhóm khớp SQLite, kể cả nhóm toàn NULL", "Row counts, score counts and averages match SQLite, including all-NULL groups", 200)
def _(r):
    b, ng = _dong(r), r.randint(0, 5)
    that = cs._sqlite({"sv(ten, lop, diem)": b}, "SELECT lop, COUNT(*), COUNT(diem), AVG(diem) FROM sv GROUP BY lop HAVING AVG(diem) >= ? ORDER BY lop", (ng,))
    kq = cs.nhom_theo(b, ng)
    return [h[:3] for h in kq] == [h[:3] for h in that] and all(abs(x[3] - y[3]) < 1e-9 for x, y in zip(kq, that))


@kt("sql_noi", "Vòng lặp lồng nhau, bảng băm và SQLite ra cùng các dòng", "Nested loops, hash join and SQLite give the same rows", 200)
def _(r):
    a, b = [(f"a{i}", r.choice([None, 1, 2, 3])) for i in range(r.randint(0, 6))], [(r.choice([None, 1, 2, 3]), f"b{i}") for i in range(r.randint(0, 6))]
    trai = r.random() < .5
    that = cs._sqlite({"a(ten, ma)": a, "b(ma, mo_ta)": b}, f"SELECT ten, mo_ta FROM a {'LEFT' if trai else ''} JOIN b ON a.ma = b.ma")
    dem = collections.Counter
    return dem(cs.noi_long_nhau(a, b, trai)[0]) == dem(cs.noi_bam(a, b, trai)[0]) == dem(that)


@kt("sql_cua_so", "ROW_NUMBER, RANK, DENSE_RANK và SUM khớp SQLite khi có nhiều dòng đồng hạng", "ROW_NUMBER, RANK, DENSE_RANK and SUM match SQLite with many ties")
def _(r):
    b = _dong(r, rong=False)
    cau = "SELECT lop, ten, diem, ROW_NUMBER() OVER (PARTITION BY lop ORDER BY diem DESC, ten), RANK() OVER w, DENSE_RANK() OVER w, SUM(diem) OVER w FROM sv WINDOW w AS (PARTITION BY lop ORDER BY diem DESC) ORDER BY lop, diem DESC, ten"
    return cs.cua_so(b) == cs._sqlite({"sv(ten, lop, diem)": b}, cau)


@kt("sql_de_quy", "Tập người tìm được khớp WITH RECURSIVE của SQLite, kể cả khi dữ liệu có vòng tròn", "The people found match SQLite's WITH RECURSIVE, even with cycles in the data", 200)
def _(r):
    ql = [(r.choice("ABCDEF"), r.choice("ABCDEF")) for _ in range(r.randint(0, 8))]
    kq = cs.de_quy(ql, "A")
    that = cs._sqlite({"nv(ten, sep)": ql}, "WITH RECURSIVE c(ten) AS (SELECT 'A' UNION SELECT nv.ten FROM nv JOIN c ON nv.sep = c.ten) SELECT ten FROM c")
    return sorted(t for t, _ in kq) == sorted(t for t, in that)


@kt("sql_chuan_hoa", "Bao đóng và khoá khớp cách thử mọi cặp dòng giả định của bảng", "Closures and keys match a check over every hypothetical pair of rows", 60)
def _(r):
    cot = "ABCD"
    tap = lambda k: set(r.sample(cot, k))
    pt = [(tap(r.randint(1, 2)), tap(r.randint(1, 2))) for _ in range(r.randint(0, 4))]
    # hai dòng giống nhau đúng ở tập g là hợp lệ khi g đóng với mọi phụ thuộc; X suy ra c khi mọi g hợp lệ chứa X đều chứa c
    hop_le = [g for k in range(5) for g in map(set, itertools.combinations(cot, k)) if all(not a <= g or b <= g for a, b in pt)]
    suy = lambda x: set.intersection(*(g for g in hop_le if x <= g))
    x = tap(r.randint(1, 3))
    sieu = [g for k in range(1, 5) for g in map(set, itertools.combinations(cot, k)) if suy(g) == set(cot)]
    khoa = [g for g in sieu if not any(h < g for h in sieu)]
    return cs.bao_dong(x, pt) == suy(x) and sorted(map(sorted, cs.tim_khoa(cot, pt))) == sorted(map(sorted, khoa)) and cs.vi_pham(cot, pt) == [(a, b) for a, b in pt if not b <= a and a not in sieu]


@kt("sql_chi_muc", "Cây luôn cân bằng, đúng thứ tự, không nút nào quá đầy, và tìm khớp với danh sách", "The tree stays balanced and ordered, no node overflows, and searches match a plain list", 60)
def _(r):
    ds, suc = r.sample(range(300), r.randint(1, 80)), r.randint(2, 6)
    cay, sau, la = cs.dung_cay(ds, suc), set(), []

    def di(n, d):
        if len(n["khoa"]) > suc:
            raise ValueError
        if "con" not in n:
            sau.add(d)
            la.extend(n["khoa"])
        for c in n.get("con", ()):
            di(c, d + 1)
    di(cay, 1)
    return la == sorted(ds) and len(sau) == 1 and all(cs.tim_b(cay, k) == (k in ds, max(sau)) for k in range(300))


@kt("sql_ghep_cot", "Tên tìm được khớp cách lọc cả bảng, và số mục đọc đúng bằng số mục có cùng phần đầu", "The names match a full scan, and the entries read equal those sharing the prefix")
def _(r):
    b = [(l, d, t) for t, l, d in _dong(r, 20, False)]
    lop, diem = r.choice([None, *"ABC"]), r.choice([None, *range(7)])
    doc, kq = cs.quet_chi_muc(sorted(b), lop, diem)
    dau = [x for x in b if lop is None or x[0] == lop and (diem is None or x[1] == diem)]
    return sorted(kq) == sorted(t for l, d, t in b if lop in (None, l) and diem in (None, d)) and doc == len(dau)


@kt("sql_phuc_hoi", "Mất điện ở bất kỳ chỗ nào, sau phục hồi chỉ còn kết quả của giao dịch đã commit", "Wherever the power fails, recovery leaves only what committed transactions wrote", 200)
def _(r):
    dau = {"x": 0, "y": 0}
    that, tam, nk = dict(dau), dict(dau), []
    for i in range(r.randint(1, 5)):                 # các giao dịch chạy lần lượt, có cái không kịp commit
        for _ in range(r.randint(1, 3)):
            o, moi = r.choice("xy"), r.randint(1, 99)
            nk.append((f"T{i}", "ghi", o, tam[o], moi))
            tam[o] = moi
        if r.random() < .6:
            nk.append((f"T{i}", "commit"))
            that = dict(tam)
        else:
            break
    dia = {o: r.choice([dau[o], *(m[4] for m in nk if m[1] == "ghi" and m[2] == o)]) for o in dau}
    return cs.phuc_hoi(dia, nk) == that


@kt("sql_co_lap", "REPEATABLE READ không bao giờ mất cập nhật: x cuối bằng tổng phần của các giao dịch được commit", "REPEATABLE READ never loses an update: final x equals the sum from committed transactions", 200)
def _(r):
    viec = {f"T{i}": [("doc", "x"), ("cong", "x", 10 ** i), ("commit",)] for i in range(3)}
    lich = []
    while any(viec.values()):
        t = r.choice([t for t in viec if viec[t]])
        lich.append((t, *viec[t].pop(0)))
    kq, cuoi = cs.chay_lich(lich, {"x": 0}, True)
    xong = [t for (t, v, *_), k in zip(lich, kq) if v == "commit" and k == "commit"]
    return cuoi["x"] == sum(10 ** int(t[1]) for t in xong) and len(xong) > 0


# ---------- Git ----------
@kt("git_ba_vung", "git reset --hard làm ba nơi giống nhau; add rồi commit thì cả ba cũng giống nhau", "git reset --hard makes the three places equal; so do add and commit")
def _(r):
    lenh = [("ghi", "a", "0"), ("add", "a"), ("commit",)]
    for i in range(1, r.randint(2, 8)):
        lenh += r.choice([[("ghi", "a", str(i))], [("ghi", "a", str(i)), ("add", "a")], [("add", "a"), ("commit",)]])
    a, b, c = gb.ba_vung([*lenh, ("add", "a"), ("commit",)])[-1]
    x, y, z = gb.ba_vung([*lenh, ("reset", "--hard", 0)])[-1]
    u, v, w = gb.ba_vung([*lenh, ("reset", "--mixed", 0)])[-1]
    return a == b == c and x == y == z and v == w and u == gb.ba_vung(lenh)[-1][0]


@kt("git_doi_tuong", "Mã băm trùng với Git thật ở ba đối tượng ai cũng kiểm được; đổi một tệp thì mã gốc đổi", "Hashes equal real Git's for three well-known objects; changing one file changes the root hash")
def _(r):
    tep = {f"{r.choice('ab')}/{i}": str(r.random()) for i in range(4)}
    khac = tep | {r.choice(list(tep)): "khac"}
    return (gb.ma_doi_tuong("blob", b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391" and gb.ghi_cay({}, {}) == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
            and gb.ma_doi_tuong("blob", b"hello world\n") == "3b18e512dba79e4c8300dd08aeb37f8e728b8dad" and gb.ghi_cay(tep, {}) != gb.ghi_cay(khac, {}) == gb.ghi_cay(dict(reversed(khac.items())), {}))


@kt("git_kho", "Merge hay rebase đều ra đủ tệp của cả hai nhánh, và revert trả lại đúng các tệp cũ", "Merging and rebasing both keep the files of both branches, and revert restores the old files")
def _(r):
    lenh = ["lam goc", "git switch -c x", *(f"lam x{i}" for i in range(r.randint(1, 4))), "git switch main", *(f"lam m{i}" for i in range(r.randint(0, 3)))]
    kho = [gb.Kho(), gb.Kho()]
    for k, cuoi in zip(kho, (["git merge x"], ["git switch x", "git rebase main"])):
        for d in lenh + cuoi:
            k.chay(d)
    truoc = dict(kho[0].tep)
    kho[0].chay("lam moi")
    kho[0].chay("git revert HEAD")
    return truoc == kho[1].tep == kho[0].tep == {d[4:] + ".txt": d[4:] for d in lenh if d.startswith("lam")}


@kt("git_to_tien", "Khớp cách thử từng cặp commit bằng ma trận tới được", "Matches a pair-by-pair check with a reachability matrix")
def _(r):
    cha = _dag(r)
    toi = {c: {c} for c in cha}
    for c in cha:                                    # cha đứng trước con
        for p in cha[c]:
            toi[c] |= toi[p]
    a, b = r.choice(list(cha)), r.choice(list(cha))
    chung = toi[a] & toi[b]
    return gb.to_tien(cha, a) == toi[a] and gb.goc_chung(cha, a, b) == sorted(c for c in chung if not any(c != d and c in toi[d] for d in chung))


@kt("git_rebase", "Sau rebase, nhánh là một đường thẳng trên nền mới, đủ các commit cũ theo đúng thứ tự", "After a rebase the branch is a straight line on the new base with the old commits in order")
def _(r):
    cha = {"B": []} | {f"x{i}": [f"x{i - 1}" if i else "B"] for i in range(r.randint(1, 6))} | {f"m{i}": [f"m{i - 1}" if i else "B"] for i in range(r.randint(1, 6))}
    x, m = max(c for c in cha if c[0] == "x"), max(c for c in cha if c[0] == "m")
    moi, dinh, chep = gb.rebase(cha, x, m)
    duong = []
    while dinh != m:
        duong.append(dinh)
        dinh, = moi[dinh]
    return duong[::-1] == [c + "'" for c in chep] == [f"x{i}'" for i in range(len(chep))] and len(chep) == sum(c[0] == "x" for c in cha)


@kt("git_bisect", "Luôn tìm ra đúng commit hỏng đầu tiên, trên đường thẳng không quá log₂ n lần thử", "Always finds the first bad commit; on a straight line within log₂ n tests")
def _(r):
    n = r.randint(1, 60)
    cha, h = {0: []} | {i: [i - 1] for i in range(1, n + 1)}, r.randint(1, n)
    dau, thu = gb.bisect(cha, 0, n, lambda c: c >= h)
    g = _dag(r)
    cuoi = list(g)[-1]
    nghi = sorted(gb.to_tien(g, cuoi) - {"c0"})
    x = r.choice(nghi) if nghi else None
    return dau == h and len(thu) <= (n - 1).bit_length() and (x is None or gb.bisect(g, "c0", cuoi, lambda c: x in gb.to_tien(g, c))[0] == x)


@kt("git_rac", "Commit còn giữ là đúng những commit có đường đi từ một nhánh hoặc reflog", "The commits kept are exactly those with a path from a branch or the reflog")
def _(r):
    cha = _dag(r)
    dau = r.sample(list(cha), min(2, len(cha)))
    con, tang = set(), set(dau)
    while tang:
        con |= tang
        tang = {p for c in tang for p in cha[c]} - con
    return gb.con_dung(cha, {"main": dau[0]}, dau[1:]) == con


@kt("git_day_len", "Không dùng --force thì commit trên máy chủ không bao giờ mất ngoài ý muốn", "Without --force, commits on the server are never lost by surprise", 200)
def _(r):
    cha = _dag(r)
    mc, toi, biet = (r.choice(list(cha)) for _ in "123")
    con = gb.to_tien(cha, mc) <= gb.to_tien(cha, toi)
    return gb.day_len(cha, mc, toi, biet, "")[0] == con and gb.day_len(cha, mc, toi, biet, "--force-with-lease")[0] == (con or mc == biet) and gb.day_len(cha, mc, toi, biet, "--force")[0]


def _lcs(a, b):
    f = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            f[i + 1][j + 1] = f[i][j] + 1 if x == y else max(f[i][j + 1], f[i + 1][j])
    return f[-1][-1]


@kt("git_so_sanh", "Áp các dòng thêm bớt thì ra bản mới, và số dòng sửa khớp quy hoạch động dãy con chung", "Applying the edits gives the new version, and their number matches the LCS dynamic program", 200)
def _(r):
    a, b = ([r.choice("abc") for _ in range(r.randint(0, 9))] for _ in "12")
    kq = gb.dem_sua(a, b)
    return [s for d, s in kq if d != "+"] == a and [s for d, s in kq if d != "-"] == b and sum(d != " " for d, _ in kq) == len(a) + len(b) - 2 * _lcs(a, b)


@kt("git_tron", "Chỉ một bên sửa thì ra đúng bản bên đó; đổi vai hai bên thì số xung đột không đổi", "If only one side changed, the result is that side; swapping sides keeps the number of conflicts", 200)
def _(r):
    goc = [str(i) for i in range(r.randint(0, 8))]
    sua = lambda: [x for d in goc for x in ([d] if r.random() < .7 else r.choice([[], [d + "x"], [d, "moi"]]))]
    a, b = sua(), sua()
    return gb.tron_ba_ban(goc, a, goc) == (a, 0) == gb.tron_ba_ban(goc, a, a) and gb.tron_ba_ban(goc, goc, b) == (b, 0) and gb.tron_ba_ban(goc, a, b)[1] == gb.tron_ba_ban(goc, b, a)[1]


# ---------- Docker ----------
@kt("dk_lop", "Mỗi tệp nhìn thấy đúng bằng lần ghi cuối cùng, và cỡ ảnh không bao giờ nhỏ hơn phần nhìn thấy", "Each visible file is its last write, and the image is never smaller than what is visible")
def _(r):
    lop = [{t: r.choice([None, r.randint(1, 9)]) for t in r.sample("abcd", r.randint(1, 3))} for _ in range(r.randint(1, 6))]
    thay, tong = dk.chong_lop(lop)
    cuoi = {t: next((l[t] for l in reversed(lop) if t in l), None) for t in "abcd"}
    return thay == {t: c for t, c in cuoi.items() if c is not None} and tong == sum(c or 0 for l in lop for c in l.values()) >= sum(thay.values())


@kt("dk_bo_dem", "Lệnh được dùng lại đúng là đoạn đầu trước lệnh đầu tiên chép tệp vừa sửa", "The cached instructions are exactly the ones before the first copy of an edited file")
def _(r):
    lenh = [(str(i), r.randint(0, 9), set(r.sample("abc", r.randint(0, 1)))) for i in range(r.randint(1, 8))]
    doi = set(r.sample("abc", r.randint(0, 2)))
    n = next((i for i, l in enumerate(lenh) if l[2] & doi), len(lenh))
    kq, giay = dk.bo_dem(lenh, doi)
    return [v for _, v in kq] == ["dùng lại"] * n + ["chạy lại"] * (len(lenh) - n) and giay == sum(l[1] for l in lenh[n:])


@kt("dk_nhieu_tang", "Tầng nào cũng dựng sau những tầng nó cần, không dựng tầng thừa, và cỡ chỉ tính chuỗi FROM", "Every stage is built after what it needs, no extra stage is built, and only the FROM chain counts")
def _(r):
    tang = {f"t{i}": (r.choice(["nen", *(f"t{j}" for j in range(i))]), r.sample([f"t{j}" for j in range(i)], r.randint(0, min(i, 2))), 2 ** i) for i in range(r.randint(1, 7))}
    dich = r.choice(list(tang))
    can = {dich}
    for t in reversed(tang):
        if t in can:
            can |= {tang[t][0], *tang[t][1]} & set(tang)
    kq, mb, nen = dk.nhieu_tang(tang, dich)
    chuoi = [dich]
    while tang[chuoi[-1]][0] in tang:
        chuoi.append(tang[chuoi[-1]][0])
    return set(kq) == can and len(kq) == len(can) and nen == "nen" and all(kq.index(x) < kq.index(t) for t in kq for x in {tang[t][0], *tang[t][1]} & set(tang)) and mb == sum(tang[t][2] for t in chuoi)


@kt("dk_bo_qua", "Khớp bảng kết quả đúng của các mẫu trong tài liệu Docker, và dòng cuối cùng luôn thắng", "Matches the expected results for the patterns in the Docker docs, and the last line always wins")
def _(r):
    bang = [("*/temp*", "somedir/temporary.txt", True), ("*/temp*", "a/b/temp", False), ("*/*/temp*", "somedir/subdir/temporary.txt", True), ("temp?", "tempa", True), ("temp?", "temp", False),
            ("**/*.go", "a.go", True), ("**/*.go", "x/y/a.go", True), ("*.md", "docs/a.md", False), ("docs", "docs/a/b.md", True), (".git", ".gitignore", False), ("/app", "app/x", True), ("a/**", "a/b/c", True)]
    m, d, dung = r.choice(bang)
    return dk.bi_bo_qua([m], d) is dung and not dk.bi_bo_qua([m, "!" + m], d) and dk.bi_bo_qua(["!" + m, m], d) is dung


@kt("dk_mang", "Gọi bằng tên được đúng khi có mạng tự tạo chung và cổng đang nghe; ngoài Docker chỉ vào qua cổng publish", "A call by name works exactly with a shared user network and a listening port; outsiders need a published port", 200)
def _(r):
    may = {t: (set(r.sample(["bridge", "x", "y"], r.randint(1, 2))), set(r.sample([80, 443], r.randint(0, 2))), {8080: 80} if r.random() < .5 else {}) for t in "ab"}
    cong = r.choice([80, 443])
    dung = bool((may["a"][0] - {"bridge"}) & may["b"][0]) and cong in may["b"][1]
    return dk.goi_duoc(may, "a", "b", cong)[0] == dung and dk.goi_duoc(may, "may-chu", "b", 8080)[0] == (bool(may["b"][2]) and 80 in may["b"][1])


@kt("dk_compose", "Giờ chạy khớp cách tính đường dài nhất bằng đệ quy; vòng tròn thì báo không chạy được", "Start times match a recursive longest-path computation; a cycle is reported")
def _(r):
    dv = {}
    for i in range(r.randint(1, 7)):
        dv[f"d{i}"] = (r.randint(0, 5), r.randint(0, 5), [(f"d{j}", r.choice(["service_started", "service_healthy"])) for j in range(i) if r.random() < .4])
    ten = list(dv)
    r.shuffle(ten)

    def luc(t):
        giay, _, can = dv[t]
        return giay + max((luc(c) + (dv[c][1] if k == "service_healthy" else 0) for c, k in can), default=0)
    vong = {"a": (1, 1, [("b", "service_started")]), "b": (1, 1, [("a", "service_started")])}
    return dk.len_song({t: dv[t] for t in ten}) == {t: (luc(t), luc(t) + dv[t][1]) for t in dv} and dk.len_song(vong) is None


@kt("dk_gioi_han", "Thời gian khớp cách mô phỏng từng ms; dữ liệu trong volume còn sau docker rm", "The time matches a millisecond-by-millisecond simulation; volume data survives docker rm")
def _(r):
    can, q = r.randint(1, 500), r.randint(1, 100)
    con, ms = can, 0
    while con:
        con -= ms % 100 < q
        ms += 1
    return dk.bop_cpu(can, q)[0] == ms and dk.con_lai("volume", ["rm"]) and not dk.con_lai("container", ["rm"]) and dk.con_lai("container", ["restart"])


# ---------- Hệ điều hành ----------
@kt("hdh_fork", "Mỗi lần in ở sau k lệnh fork xuất hiện 2^k lần, và ai cũng có đúng một cha", "A print after k forks appears 2^k times, and everyone has exactly one parent")
def _(r):
    lenh = [r.choice(["fork", f"in {i}"]) for i in range(r.randint(1, 9))]
    cha, ra = hd.chay_fork(lenh)
    dem = collections.Counter(c for _, c in ra)
    return len(cha) == 2 ** lenh.count("fork") and all(dem[x[3:]] == 2 ** lenh[:i].count("fork") for i, x in enumerate(lenh) if x != "fork") and all(c < t for t, c in cha.items())


@kt("hdh_lap_lich", "Không cách nào có thời gian hoàn thành trung bình tốt hơn STCF; mọi việc chạy đủ và không chồng nhau", "No policy beats STCF on average turnaround; every job runs in full with no overlap")
def _(r):
    viec = [(str(i), r.randint(0, 10), r.randint(1, 8)) for i in range(r.randint(1, 5))]
    tb = {}
    for c in ("FCFS", "SJF", "STCF", "RR"):
        lich = hd.lap_lich(viec, c, r.randint(1, 4))
        dem = collections.Counter()
        for t, a, b in lich:
            dem[t] += b - a
        if dem != {t: n for t, _, n in viec} or any(x[2] > y[1] for x, y in zip(lich, lich[1:])) or any(a < d for t, d, _ in viec for x, a, _ in lich if x == t):
            return False
        tb[c] = hd.do_lich(viec, lich)[0]
    return tb["STCF"] <= min(tb.values()) + 1e-9


@kt("hdh_mlfq", "Mỗi nhịp luôn chạy việc ở mức cao nhất còn việc, và không việc nào dùng quá phần ở một mức", "Every tick runs a job from the highest non-empty level, and no job exceeds its allotment there")
def _(r):
    viec, q = {str(i): r.randint(1, 15) for i in range(r.randint(1, 4))}, [r.randint(1, 4) for _ in range(3)]
    lich = hd.mlfq(viec, q, 0)
    dung, muc = collections.Counter(), dict.fromkeys(viec, 0)
    for t, m in lich:
        con = [x for x in viec if sum(v for (y, _), v in dung.items() if y == x) < viec[x]]
        if m != muc[t] or m != min(muc[x] for x in con):
            return False
        dung[t, m] += 1
        if dung[t, m] == q[m] and m < 2:
            muc[t] += 1
    return collections.Counter(t for t, _ in lich) == viec


@kt("hdh_eevdf", "Phần CPU mỗi việc nhận không bao giờ lệch phần công bằng quá một lát cắt dài nhất", "What each job receives never strays from its fair share by more than the longest slice", 60)
def _(r):
    viec = {str(i): (r.randint(1, 5), r.randint(1, 5)) for i in range(r.randint(1, 5))}
    tong, dem = sum(w for w, _ in viec.values()), collections.Counter()
    for n, t in enumerate(hd.eevdf(viec, 120), 1):
        dem[t] += 1
        if any(abs(dem[x] - n * w / tong) > max(s for _, s in viec.values()) + 1e-6 for x, (w, _) in viec.items()):
            return False
    return True


@kt("hdh_bang_trang", "Địa chỉ thật khớp cách tra một bảng phẳng bằng phép chia", "The physical address matches a flat table lookup done with division", 200)
def _(r):
    phang = {r.randrange(2 ** 20): r.randrange(2 ** 20) for _ in range(5)}
    tm = {}
    for vpn, k in phang.items():
        tm.setdefault(vpn // 1024, {})[vpn % 1024] = k
    vpn = r.choice([*phang, r.randrange(2 ** 20)])
    lech = r.randrange(4096)
    return hd.dich_dia_chi(vpn * 4096 + lech, tm)[0] == (phang[vpn] * 4096 + lech if vpn in phang else None)


@kt("hdh_thay_trang", "OPT ít lỗi nhất và khớp cách vét cạn; thêm khung thì LRU không bao giờ lỗi nhiều hơn", "OPT has the fewest faults and matches brute force; more frames never hurt LRU", 60)
def _(r):
    yc, k = [r.randint(1, 5) for _ in range(r.randint(1, 9))], r.randint(1, 3)
    loi = lambda c, n: sum(not t for _, t, _ in hd.thay_trang(yc, n, c))

    def vet(i, khung):
        if i == len(yc):
            return 0
        if yc[i] in khung:
            return vet(i + 1, khung)
        if len(khung) < k:
            return 1 + vet(i + 1, khung | {yc[i]})
        return 1 + min(vet(i + 1, khung - {x} | {yc[i]}) for x in khung)
    gan, lru = [], 0                                  # LRU: giữ k trang dùng gần nhất
    for t in yc:
        lru += t not in gan[:k]
        gan = [t] + [x for x in gan if x != t]
    return loi("OPT", k) == vet(0, frozenset()) <= min(loi(c, k) for c in ("FIFO", "CLOCK", "LRU")) and loi("LRU", k) == lru >= loi("LRU", k + 1)


@kt("hdh_cap_phat", "Khớp cách tô từng byte: không vùng nào chồng nhau, vùng trống liền nhau luôn được gộp", "Matches a byte-by-byte painting: no overlap, and adjacent free regions are always merged")
def _(r):
    co, viec, dang, cach = 40, [], [], r.choice(["first", "best", "worst"])
    for i in range(r.randint(1, 12)):
        if dang and r.random() < .4:
            viec.append(("tra", dang.pop(r.randrange(len(dang)))))
        else:
            viec.append(("xin", f"v{i}", r.randint(1, 15)))
            dang.append(f"v{i}")
    o = [None] * co
    for (loai, ten, *c), (trong, vt) in zip(viec, hd.cap_phat(co, viec, cach)):
        doan = [(k, len(list(g))) for k, g in itertools.groupby(x is None for x in o)]
        vua = [n for t, n in doan if t and loai == "xin" and n >= c[0]]
        if loai == "tra":
            o = [None if x == ten else x for x in o]
        elif (vt is None) != (not vua) or vt is not None and any(x is not None for x in o[vt:vt + c[0]]):
            return False
        elif vt is not None:
            that = next((i for i in range(vt, co) if o[i] is not None), co) - vt
            if that != {"first": vua[0], "best": min(vua), "worst": max(vua)}[cach]:
                return False
            o[vt:vt + c[0]] = [ten] * c[0]
        vung, dau = [], 0
        for t, g in itertools.groupby(x is None for x in o):
            n = len(list(g))
            if t:
                vung.append((dau, n))
            dau += n
        if trong != vung:
            return False
    return True


@kt("hdh_tranh_chap", "Có khoá thì mọi thứ tự đều ra 2; không khoá chỉ đúng khi một luồng làm xong hẳn rồi luồng kia mới đọc", "With a lock every order gives 2; without one, only when a thread finishes before the other loads")
def _(r):
    tt = [0, 0, 0, 1, 1, 1]
    r.shuffle(tt)
    xong = lambda t: max(i for i, x in enumerate(tt) if x == t)
    return hd.tang_dem(tt, True) == 2 and hd.tang_dem(tt, False) == (2 if tt.index(1) > xong(0) or tt.index(0) > xong(1) else 1)


@kt("hdh_semaphore", "Hai con số luôn cộng lại bằng số ô, hàng ra đúng thứ tự vào, và không ai ngủ khi làm được", "The two counters always add up to the slots, items leave in order, and nobody sleeps when able to act")
def _(r):
    suc, tt = r.randint(1, 4), "".join(r.choice("PC") for _ in range(r.randint(1, 20)))
    p = c = 0
    for ai, dem, trong, co, np, nc in hd.san_xuat_tieu_thu(suc, tt):
        p, c = p + (ai == "P"), c + (ai == "C")
        so = c - nc
        if trong + co != suc or len(dem) != co or dem != list(range(so + 1, so + 1 + co)) or np and trong or nc and co or p - np != so + co:
            return False
    return True


@kt("hdh_be_tac", "An toàn đúng khi vét cạn mọi thứ tự có ít nhất một thứ tự chạy được", "Safe exactly when a brute force over all orders finds one that works", 200)
def _(r):
    giu, can = ({t: [r.randint(0, 3), r.randint(0, 3)] for t in "abcd"} for _ in "12")
    can = {t: [2 * x for x in v] for t, v in can.items()}
    con = [r.randint(0, 3), r.randint(0, 3)]

    def duoc(tt):
        c = list(con)
        for t in tt:
            if any(x > y for x, y in zip(can[t], c)):
                return False
            c = [x + y for x, y in zip(c, giu[t])]
        return True
    kq = hd.an_toan(con, giu, can)
    return duoc(kq) and len(kq) == 4 if kq else not any(map(duoc, itertools.permutations("abcd")))


@kt("hdh_dia", "Cách nào cũng phục vụ đủ yêu cầu; SCAN đổi chiều nhiều nhất một lần; SSTF luôn tới rãnh gần nhất", "Every policy serves all requests; SCAN turns at most once; SSTF always goes to the nearest track")
def _(r):
    yc, dau = r.sample(range(200), r.randint(1, 8)), r.randint(0, 199)
    d = {c: hd.dau_doc(yc, dau, c) for c in ("FCFS", "SSTF", "SCAN", "C-SCAN")}
    chieu = [b > a for a, b in zip(d["SCAN"], d["SCAN"][1:]) if a != b]
    s, con = d["SSTF"], list(yc)
    for a, b in zip(s, s[1:]):
        if abs(a - b) != min(abs(a - x) for x in con):
            return False
        con.remove(b)
    return all(collections.Counter(x) >= collections.Counter(yc) for x in d.values()) and sum(a != b for a, b in zip(chieu, chieu[1:])) <= 1


@kt("hdh_inode", "Số tầng con trỏ khớp cách cộng dồn sức chứa từng tầng; mở tệp sâu d cấp đọc 2d + 1 lần", "Pointer levels match the running total of capacities; opening a file d levels deep takes 2d + 1 reads", 200)
def _(r):
    moc = list(itertools.accumulate([12, 1024, 1024 ** 2, 1024 ** 3]))
    i, d = r.choice([r.randrange(2000), r.randrange(moc[2]), r.randrange(moc[3] * 2), *moc, *(m - 1 for m in moc)]), r.randint(1, 9)
    tang = bisect.bisect_right(moc, i)
    doc = hd.mo_tep("/" + "/".join("abcdefghi"[:d]))
    return hd.doc_khoi(i)[1] == (tang if tang < 4 else None) and len(doc) == 2 * d + 1 and [x.split()[0] for x in doc] == ["inode", "data"] * d + ["inode"]
