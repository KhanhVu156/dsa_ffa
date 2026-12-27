"""Câu hỏi tính tay của các chương SQL, Git, Docker và hệ điều hành. Câu nào cũng viết sẵn hai thứ tiếng bằng mau() và them()."""

from . import csdl as cs, docker_co_ban as dk, git_co_ban as gb, he_dieu_hanh as hd
from .cau_hoi import _GAN_GIONG, hoi
from .dich import mau, them, them_nhieu

_GAN_GIONG += [{"sql_chi_muc", "sql_ghep_cot"}, {"hdh_tranh_chap", "hdh_semaphore"}, {"hdh_lap_lich", "hdh_mlfq", "hdh_eevdf"}, {"git_to_tien", "git_rac", "git_day_len", "git_kho"}, {"dk_lop", "dk_bo_dem"}]

_null = lambda ds: ", ".join("NULL" if x is None else str(x) for x in ds)


def _ma(khoa, vi, en, giai_vi, giai_en):
    """Đăng ký câu hỏi mẫu và lời giải; ham(rng) trả về (các giá trị điền vào câu, đáp án, [phương án sai])."""
    cau, giai = mau(vi, en) if "{1}" in vi else (lambda *_, c=them(vi, en): c), them(giai_vi, giai_en)

    def ghi(ham):
        @hoi(khoa)
        def _(r):
            gt, dung, sai = ham(r)
            return cau(*gt), dung, sai, giai
        return ham
    return ghi


# ---------- SQL ----------
@_ma("sql_chon", "Cột diem có các giá trị {1}. Câu SELECT diem FROM sv WHERE diem >= {2} ORDER BY diem DESC LIMIT {3} trả về dòng nào đứng cuối?",
     "Column diem holds {1}. SELECT diem FROM sv WHERE diem >= {2} ORDER BY diem DESC LIMIT {3} returns which value last?",
     "Lọc trước, sắp giảm dần, rồi mới cắt lấy vài dòng đầu.", "Filter first, sort descending, and only then take the first few rows.")
def _(r):
    ds, k = r.sample(range(1, 11), 6), r.randint(2, 3)
    ng = sorted(ds)[r.randint(1, 3)]
    kq = [d for _, d in cs.truy_van([("a", "x", d) for d in ds], "x", ng, k)]
    return (_null(ds), ng, k), kq[-1], [max(ds), min(ds), ng]


@_ma("sql_null", "Cột x có các giá trị {1}. Câu SELECT x FROM t WHERE x NOT IN ({2}) trả về mấy dòng?", "Column x holds {1}. How many rows does SELECT x FROM t WHERE x NOT IN ({2}) return?",
     "So với NULL ra NULL, mà WHERE chỉ giữ dòng TRUE. Có NULL trong danh sách thì không dòng nào chắc chắn khác hết.", "Comparing with NULL gives NULL, and WHERE keeps only TRUE rows. With a NULL in the list, no row is surely different from all of it.")
def _(r):
    cot = r.sample(range(1, 8), 4) + ([None] if r.random() < .5 else [])
    ds = r.sample(range(1, 8), 2) + ([None] if r.random() < .5 else [])
    return (_null(cot), _null(ds)), len(cs.loc_khong_trong(cot, ds)), [sum(x not in ds for x in cot), len(cot)]


@_ma("sql_nhom", "Một nhóm có các giá trị diem: {1}. COUNT(*), COUNT(diem) và AVG(diem) lần lượt là gì?", "One group has these diem values: {1}. What are COUNT(*), COUNT(diem) and AVG(diem)?",
     "COUNT(*) đếm mọi dòng; COUNT(diem) và AVG(diem) bỏ qua NULL.", "COUNT(*) counts every row; COUNT(diem) and AVG(diem) skip NULL.")
def _(r):
    tb, n, trong = r.randint(4, 8), r.choice([2, 4]), r.randint(1, 3)
    ds = [tb - 1, tb + 1] * (n // 2) + [None] * trong
    r.shuffle(ds)
    (_, a, b, c), = cs.nhom_theo([("t", "x", d) for d in ds], 0)
    return (_null(ds),), f"{a}, {b}, {c:g}", [f"{b}, {b}, {c:g}", f"{a}, {a}, {c:g}", f"{b}, {a}, {c:g}"]


@_ma("sql_noi", "Bảng a có cột ma: {1}. Bảng b có cột ma: {2}. a {3} b ON a.ma = b.ma ra mấy dòng?", "Table a has column ma: {1}. Table b has column ma: {2}. How many rows does a {3} b ON a.ma = b.ma give?",
     "Mỗi cặp khoá bằng nhau ra một dòng. LEFT JOIN thêm một dòng cho mỗi khoá bên trái không có đôi; NULL không khớp với gì.", "Every pair of equal keys gives a row. LEFT JOIN adds one row for each left key without a match; NULL matches nothing.")
def _(r):
    a, b, trai = [r.choice([1, 2, 3, None]) for _ in range(4)], [r.randint(1, 3) for _ in range(3)], r.random() < .5
    x, y = [(str(i), k) for i, k in enumerate(a)], [(k, str(i)) for i, k in enumerate(b)]
    return (_null(a), _null(b), "LEFT JOIN" if trai else "JOIN"), len(cs.noi_long_nhau(x, y, trai)[0]), [len(cs.noi_long_nhau(x, y, not trai)[0]), 12, 4]


@_ma("sql_cua_so", "Sắp theo diem DESC, một nhóm có diem: {1}. Dòng cuối cùng có ROW_NUMBER, RANK, DENSE_RANK là gì?", "Sorted by diem DESC, a group has diem: {1}. What are ROW_NUMBER, RANK and DENSE_RANK of the last row?",
     "ROW_NUMBER luôn tăng 1. RANK bằng số dòng đứng trên cộng 1. DENSE_RANK đếm số giá trị khác nhau.", "ROW_NUMBER always grows by 1. RANK is the number of higher rows plus 1. DENSE_RANK counts distinct values.")
def _(r):
    ds = sorted((r.randint(5, 9) for _ in range(5)), reverse=True)
    *_, a, b, c, _t = cs.cua_so([(str(i), "x", d) for i, d in enumerate(ds)])[-1]
    return (_null(ds),), f"{a}, {b}, {c}", [f"{a}, {c}, {b}", f"{a}, {a}, {a}", f"{b}, {b}, {c}", f"{a}, {a}, {c}", f"{a}, {a - 1}, {c}", f"{a - 1}, {b}, {c}"]


@_ma("sql_de_quy", "Bảng nv (nhân viên ← sếp): {1}. WITH RECURSIVE bắt đầu từ {2} thêm được mấy người ngoài {2}?", "Table nv (employee ← boss): {1}. Starting from {2}, how many people besides {2} does WITH RECURSIVE add?",
     "Mỗi vòng thêm cấp dưới trực tiếp của những người vừa thêm, tới khi không còn ai mới.", "Each round adds the direct reports of the people just added, until nobody new appears.")
def _(r):
    ten = "ABCDEFG"
    ql = [(ten[i], ten[r.randrange(max(0, i - 3), i)]) for i in range(1, 7)]
    goc = r.choice("ABC")
    kq = cs.de_quy(ql, goc)
    return (", ".join(f"{a} ← {b}" for a, b in ql), goc), len(kq) - 1, [sum(c == 1 for _, c in kq), 6, len(kq)]


@_ma("sql_chuan_hoa", "Bảng có các cột A B C D E và phụ thuộc hàm: {1}. Biết {2} thì suy ra được những cột nào?", "A table has columns A B C D E and dependencies: {1}. Which columns does {2} determine?",
     "Lặp lại: vế trái đã có đủ thì thêm vế phải, tới khi không thêm được nữa.", "Repeat: whenever the left side is complete, add the right side, until nothing changes.")
def _(r):
    c = r.sample("ABCDE", 5)
    pt = [({c[0]}, {c[1]}), ({c[1]}, {c[2]}), ({c[2], c[3]}, {c[4]})]
    r.shuffle(pt)
    dau = {c[0]} | ({c[3]} if r.random() < .5 else set())
    viet = lambda s: " ".join(sorted(s))
    return ("; ".join(f"{viet(a)} → {viet(b)}" for a, b in pt), viet(dau)), viet(cs.bao_dong(dau, pt)), [viet(dau | {c[1]}), viet("ABCDE"), viet({c[0], c[1], c[2]}), viet({c[0], c[1], c[2], c[4]})]


@_ma("sql_chi_muc", "Mỗi trang chỉ mục chia ra {1} nhánh. Cây cần ít nhất mấy tầng để phân biệt {2} dòng?", "Each index page branches {1} ways. How many levels does the tree need at least to tell {2} rows apart?",
     "h tầng phân biệt được (số nhánh)^h dòng, nên lấy h nhỏ nhất đủ lớn.", "h levels tell (branches)^h rows apart, so take the smallest h that is large enough.")
def _(r):
    nhanh, n = r.choice([10, 50, 100, 200]), r.choice([900, 5000, 40000, 10 ** 6, 5 * 10 ** 7])
    h = 1
    while nhanh ** h < n:
        h += 1
    return (nhanh, n), h, [n // nhanh, h + 1]


@_ma("sql_ghep_cot", "Chỉ mục được tạo trên ({1}). Điều kiện WHERE nào nhảy thẳng tới một đoạn liền nhau của chỉ mục?", "An index is created on ({1}). Which WHERE condition jumps straight to one contiguous range of the index?",
     "Phải có cột đứng đầu chỉ mục. Thiếu nó, các mục khớp nằm rải khắp nơi.", "The leading column must be present. Without it the matches are scattered all over.")
def _(r):
    a, b, c = r.sample(["lop", "diem", "ten", "ngay", "ma"], 3)
    return (f"{a}, {b}, {c}",), r.choice([f"{a} = 1", f"{a} = 1 AND {b} = 2", f"{a} = 1 AND {b} > 2"]), [f"{b} = 2", f"{c} = 3", f"{b} = 2 AND {c} = 3"]


@_ma("sql_phuc_hoi", "Ô x ban đầu bằng {1}. Nhật ký: {2}. Mất điện, rồi khởi động lại. x bằng bao nhiêu?", "Item x starts at {1}. Log: {2}. The power fails and the machine restarts. What is x?",
     "Giữ kết quả của giao dịch đã có commit, gỡ những gì giao dịch chưa commit đã ghi.", "Keep what committed transactions wrote, undo what uncommitted ones wrote.")
def _(r):
    a, b, c = r.sample(range(10, 100, 5), 3)
    nk = [("T1", "ghi", "x", a, b)] + ([("T1", "commit")] if r.random() < .6 else []) + [("T2", "ghi", "x", b, c)]
    if len(nk) == 3 and r.random() < .5:
        nk.append(("T2", "commit"))
    kq = cs.phuc_hoi({"x": c}, nk)["x"]
    return (a, "; ".join(f"T{m[0][1]} x: {m[3]} → {m[4]}" if m[1] == "ghi" else f"{m[0]} COMMIT" for m in nk)), str(kq), [str(x) for x in (a, b, c, b + 1)]


@_ma("sql_co_lap", "x = {1}. T1 đọc x, T2 đọc x, T1 ghi x + {2} rồi COMMIT, T2 ghi (số nó đã đọc + {3}) rồi COMMIT. Ở mức {4} của PostgreSQL, cuối cùng x bằng bao nhiêu?",
     "x = {1}. T1 reads x, T2 reads x, T1 writes x + {2} and COMMITs, T2 writes (what it read + {3}) and COMMITs. At PostgreSQL's {4} level, what is x in the end?",
     "READ COMMITTED để T2 ghi đè nên phần của T1 mất. REPEATABLE READ huỷ T2 vì x đã bị sửa sau lúc T2 chụp.", "READ COMMITTED lets T2 overwrite, losing T1's part. REPEATABLE READ aborts T2 because x changed after its snapshot.")
def _(r):
    x, a, b, lap = r.randrange(50, 200, 10), r.randint(1, 9), r.randint(11, 19), r.random() < .5
    lich = [("T1", "doc", "x"), ("T2", "doc", "x"), ("T1", "cong", "x", a), ("T1", "commit"), ("T2", "cong", "x", b), ("T2", "commit")]
    return (x, a, b, "REPEATABLE READ" if lap else "READ COMMITTED"), str(cs.chay_lich(lich, {"x": x}, lap)[1]["x"]), [str(x + b if lap else x + a), str(x + a + b), str(x)]


# ---------- Git ----------
@_ma("git_ba_vung", "Trong một kho mới, chạy: {1}. Tệp a.txt trong commit chứa gì?", "In a new repository, run: {1}. What does a.txt contain in the commit?",
     "Commit chụp vùng chờ, tức là bản của lần git add gần nhất, không phải bản đang nằm trong thư mục.", "A commit records the staging area, meaning the copy from the latest git add, not the one in the directory.")
def _(r):
    chu = r.sample(["mot", "hai", "ba", "bon", "nam"], 4)
    lenh = [("ghi", "a.txt", chu[0]), ("add", "a.txt"), ("ghi", "a.txt", chu[1])]
    lenh += [("add", "a.txt"), ("ghi", "a.txt", chu[2])] if r.random() < .5 else []
    viet = {"ghi": lambda t, n: f"echo {n} > {t}", "add": lambda t: f"git add {t}"}
    return ("; ".join([viet[v](*o) for v, *o in lenh] + ["git commit"]),), gb.ba_vung([*lenh, ("commit",)])[-1][2]["a.txt"], chu


@_ma("git_doi_tuong", "Commit đầu tiên có {1} tệp nằm trong {2} thư mục con (thư mục gốc không có tệp), trong đó {3} tệp có nội dung giống hệt nhau, còn lại khác nhau hết. Git tạo mấy đối tượng?",
     "The first commit has {1} files in {2} subdirectories (none at the root). {3} of the files have identical contents, the rest all differ. How many objects does Git create?",
     "Số blob theo nội dung khác nhau, cộng một tree cho mỗi thư mục, một tree gốc và một commit.", "One blob per distinct content, plus a tree for each directory, the root tree and the commit.")
def _(r):
    n, d, g = r.randint(4, 8), r.randint(1, 3), r.randint(2, 3)
    kho = {}
    # mỗi thư mục có số tệp khác nhau nên không tree nào trùng nhau
    tep = {f"t{min(i, d - 1)}/f{i}": "x" if i >= n - g else str(i) for i in range(n)}
    gb.ghi_commit(gb.ghi_cay(tep, kho), [], "a", "t", kho)
    return (n, d, g), len(kho), [n + d + 2, n + 1, n]


@_ma("git_kho", "Từ một commit A trên main: git switch -c x, tạo {1} commit, git switch main, tạo {2} commit, git merge x. Tính cả A, có mấy commit?",
     "From a single commit A on main: git switch -c x, make {1} commits, git switch main, make {2} commits, git merge x. Counting A, how many commits exist?",
     "main chưa có gì mới thì merge chỉ dời nhánh. Có commit mới ở cả hai bên thì merge tạo thêm một commit có hai cha.", "If main has nothing new, the merge only moves the branch. If both sides have new commits, it adds a commit with two parents.")
def _(r):
    a, b = r.randint(1, 5), r.choice([0, 0, 1, 2, 3])
    k = gb.Kho()
    for d in ["lam A", "git switch -c x", *(f"lam x{i}" for i in range(a)), "git switch main", *(f"lam m{i}" for i in range(b)), "git merge x"]:
        k.chay(d)
    return (a, b), len(k.cha), [a + b + 1, a + b + 2, a + b]


@_ma("git_to_tien", "Lịch sử (commit ← cha): {1}. Nhánh a ở {2}, nhánh b ở {3}. a đi trước b mấy commit?", "History (commit ← parents): {1}. Branch a is at {2}, branch b at {3}. How many commits is a ahead of b?",
     "Đếm các commit lùi tới được từ a mà không tới được từ b.", "Count the commits reachable from a but not from b.")
def _(r):
    cha = {"A": []}
    for c in "BCDEFG":
        cha[c] = [r.choice(list(cha)[-3:])]
    a, b = r.sample("DEFG", 2)
    n, m = (len(gb.to_tien(cha, x) - gb.to_tien(cha, y)) for x, y in ((a, b), (b, a)))
    return (", ".join(f"{c} ← {p[0]}" for c, p in cha.items() if p), a, b), n, [m, len(gb.to_tien(cha, a))]


@_ma("git_rebase", "Từ commit chung B, nhánh x có thêm {1} commit và main có thêm {2} commit. Chạy git rebase main khi đang ở x. Git tạo mấy commit mới?",
     "From the shared commit B, branch x has {1} more commits and main has {2} more. You run git rebase main while on x. How many new commits does Git create?",
     "Chỉ các commit riêng của x được chép lại; main giữ nguyên.", "Only the commits private to x are copied; main stays as it is.")
def _(r):
    a, b = r.randint(1, 6), r.randint(1, 6)
    cha = {"B": []} | {f"x{i}": [f"x{i - 1}" if i else "B"] for i in range(a)} | {f"m{i}": [f"m{i - 1}" if i else "B"] for i in range(b)}
    return (a, b), len(gb.rebase(cha, f"x{a - 1}", f"m{b - 1}")[2]), [b, a + b, 1]


@_ma("git_bisect", "Commit tốt cuối cùng được biết cách commit hỏng hiện tại {1} commit trên một đường thẳng. git bisect cần nhiều nhất mấy lần thử?",
     "The last known good commit is {1} commits before the bad one, in a straight line. How many tests does git bisect need at most?",
     "Mỗi lần thử bỏ được một nửa số nghi can, nên cần log₂ làm tròn lên.", "Each test removes half of the suspects, so it takes log₂ rounded up.")
def _(r):
    n = r.choice([5, 8, 10, 16, 20, 33, 50, 64, 100, 128, 200])
    return (n,), (n - 1).bit_length(), [n // 2, n - 1]


@_ma("git_rac", "Nhánh x có {1} commit chưa gộp vào đâu. Bạn chạy git branch -D x. Ngay sau đó, bao nhiêu trong số {1} commit ấy đã mất hẳn?", "Branch x has {1} commits merged nowhere. You run git branch -D x. Right afterwards, how many of those {1} commits are gone for good?",
     "Reflog còn nhớ các commit HEAD từng đứng, nên chưa commit nào bị dọn. Dùng git reflog rồi git branch để lấy lại.", "The reflog still remembers where HEAD has been, so nothing has been cleaned up yet. Use git reflog, then git branch, to bring them back.")
def _(r):
    n = r.randint(2, 30)
    cha = {"A": []} | {f"x{i}": [f"x{i - 1}" if i else "A"] for i in range(n)}
    return (n,), str(len(cha) - len(gb.con_dung(cha, {"main": "A"}, [f"x{n - 1}"]))), [str(n), str(n - 1), "1"]


them_nhieu(("nhận, không mất commit nào", "accepted, no commit is lost"), ("nhận, ghi đè commit của người khác", "accepted, overwriting someone else's commits"), ("từ chối", "rejected"))


@_ma("git_day_len", "Lần fetch cuối bạn thấy main trên máy chủ ở {1}. Bây giờ nó ở {2}. Bạn có {3} commit mới dựa trên {1} và chạy git push {4}. Máy chủ làm gì?",
     "At your last fetch, main on the server was at {1}. Now it is at {2}. You have {3} new commits based on {1} and run git push {4}. What does the server do?",
     "Đẩy thường chỉ được khi máy chủ chưa có gì mới. --force-with-lease còn xem máy chủ có đúng như lần fetch cuối không.", "A plain push works only when the server has nothing new. --force-with-lease also checks that the server is as you last fetched it.")
def _(r):
    n, doi, kieu = r.randint(1, 4), r.random() < .6, r.choice(["", "--force", "--force-with-lease"])
    cha = {"A": [], "B": ["A"], "C": ["A"]}
    ok, ly = gb.day_len(cha, "C" if doi else "A", "B", "A", kieu)
    dung = "từ chối" if not ok else "nhận, ghi đè commit của người khác" if ly == "ghi đè" else "nhận, không mất commit nào"
    return ("A", "C" if doi else "A", n, kieu or "origin main"), dung, ["từ chối", "nhận, ghi đè commit của người khác", "nhận, không mất commit nào"]


@_ma("git_so_sanh", "Bản cũ có các dòng {1}; bản mới có {2}. git diff cần ít nhất mấy dòng thêm và bớt?", "The old version has lines {1}; the new one has {2}. How many added and removed lines does git diff need at least?",
     "Bằng số dòng cả hai bản trừ hai lần độ dài dãy con chung dài nhất.", "It equals the total number of lines minus twice the longest common subsequence.")
def _(r):
    a, b = ([r.choice("abcd") for _ in range(r.randint(3, 5))] for _ in "12")
    n = sum(d != " " for d, _ in gb.dem_sua(a, b))
    return (" ".join(a), " ".join(b)), n, [n + 2, max(0, n - 2), len(a) + len(b)]


them_nhieu(("xung đột", "conflict"))


@_ma("git_tron", "Cùng một dòng: bản gốc là {1}, bản của bạn là {2}, bản của họ là {3}. git merge cho ra gì?", "The same line: the base has {1}, yours has {2}, theirs has {3}. What does git merge produce?",
     "Một bên giữ nguyên thì lấy bên đã sửa. Hai bên sửa khác nhau thì xung đột.", "If one side left it alone, take the changed side. If both changed it differently, it is a conflict.")
def _(r):
    g, a, b = r.sample(["x = 1", "x = 2", "x = 3", "x = 5", "x = 8"], 3)
    ta, ho = r.choice([(g, b), (a, g), (a, b), (a, a)])
    kq, xd = gb.tron_ba_ban([g], [ta], [ho])
    return (g, ta, ho), "xung đột" if xd else kq[0], ["xung đột", g, a, b]


# ---------- Docker ----------
@_ma("dk_lop", "Dockerfile: lệnh RUN thứ nhất tải gói {1} MB và cài ra {2} MB, lệnh RUN thứ hai xoá gói vừa tải. Hai lệnh này làm ảnh to thêm bao nhiêu MB?",
     "In a Dockerfile, the first RUN downloads a {1} MB package and installs {2} MB, and a second RUN deletes the package. How many MB do the two instructions add to the image?",
     "Xoá ở lớp sau chỉ che tệp đi, dữ liệu vẫn nằm ở lớp trước. Muốn bớt phải xoá trong cùng lệnh RUN.", "Deleting in a later layer only hides the file; the data stays in the earlier layer. To save space, delete it in the same RUN.")
def _(r):
    a, b = r.randrange(50, 300, 10), r.randrange(20, 200, 10)
    return (a, b), dk.chong_lop([{"goi": a, "cai": b}, {"goi": None}])[1], [b, a, abs(a - b)]


@_ma("dk_bo_dem", "Dockerfile: {1}. Bạn chỉ sửa app.py rồi dựng lại. Mấy lệnh phải chạy lại?", "Dockerfile: {1}. You edit only app.py and build again. How many instructions run again?",
     "Tìm lệnh đầu tiên chép app.py; từ đó trở xuống đều phải chạy lại.", "Find the first instruction that copies app.py; everything from there down runs again.")
def _(r):
    giua = ["RUN pip install flask", "RUN mkdir /data", "ENV DEBUG=0", "WORKDIR /app", "COPY requirements.txt .", "EXPOSE 80"]
    lenh = ["FROM python:3.13-slim", *r.sample(giua, r.randint(3, 5))]
    lenh.insert(r.randint(1, len(lenh)), "COPY app.py .")
    kq, _ = dk.bo_dem([(x, 1, {"app.py"} if "app.py" in x else set()) for x in lenh], {"app.py"})
    n = sum(v == "chạy lại" for _, v in kq)
    return ("; ".join(lenh),), n, [1, len(lenh)]


@_ma("dk_nhieu_tang", "Tầng build bắt đầu từ ảnh {1} MB và thêm {2} MB. Tầng cuối bắt đầu từ ảnh {3} MB, rồi COPY --from=build một tệp {4} MB. Ảnh cuối nặng bao nhiêu MB?",
     "The build stage starts from a {1} MB image and adds {2} MB. The final stage starts from a {3} MB image and uses COPY --from=build for a {4} MB file. How many MB is the final image?",
     "Chỉ tính ảnh nền của tầng cuối và những gì được chép sang.", "Count only the final stage's base image and what is copied into it.")
def _(r):
    a, b, c, d = r.randrange(300, 900, 50), r.randrange(100, 400, 50), r.randrange(5, 80, 5), r.randint(5, 30)
    _, mb, _ = dk.nhieu_tang({"build": ("x", [], b), "cuoi": ("y", ["build"], d)}, "cuoi")
    return (a, b, c, d), c + mb, [a + b + c + d, a + b, d, b + c + d]


@_ma("dk_bo_qua", "Tệp .dockerignore có các dòng, theo thứ tự: {1}. Tệp nào vẫn được gửi cho trình dựng ảnh?", ".dockerignore has these lines, in order: {1}. Which file is still sent to the builder?",
     "Dòng khớp cuối cùng quyết định, dấu ! là giữ lại, và mẫu không có **/ chỉ khớp từ thư mục gốc.", "The last matching line decides, ! means keep, and a pattern without **/ matches only from the root.")
def _(r):
    while True:
        m = r.sample(["*.md", "!README.md", ".env", "**/.env", "tests", "*.log", "**/*.log", "src/*.tmp"], 4)
        ds = r.sample(["README.md", "GHICHU.md", "docs/a.md", ".env", "src/.env", "tests/a.py", "loi.log", "src/loi.log", "src/x.tmp", "app.py"], 6)
        gui = [d for d in ds if not dk.bi_bo_qua(m, d)]
        bo = [d for d in ds if d not in gui]
        if gui and len(bo) >= 3:
            return (", ".join(m),), gui[0], bo[:3]


them_nhieu(("được", "yes"), ("không, vì không chung mạng", "no, they share no network"), ("không, vì bridge mặc định không có DNS", "no, the default bridge has no DNS"), ("không, vì phải publish cổng trước", "no, the port must be published first"))


@_ma("dk_mang", "Container web ở mạng {1}, container db ở mạng {2} và nghe cổng 5432, không publish cổng nào. web gọi được db:5432 không?", "Container web is on network {1}; container db is on network {2}, listens on 5432 and publishes no port. Can web reach db:5432?",
     "Cần chung một mạng tự tạo để gọi nhau bằng tên. Publish cổng chỉ dành cho bên ngoài Docker.", "They need a shared user-defined network to use names. Publishing a port is only for callers outside Docker.")
def _(r):
    tao = ["truoc", "sau", "noibo", "app"]
    a, b = r.choice([("bridge", "bridge"), *[(r.choice(tao), r.choice(tao)) for _ in range(3)], (r.choice(tao[:2]) + ", noibo", "noibo")])
    ok, ly = dk.goi_duoc({"web": (set(a.split(", ")), set(), {}), "db": (set(b.split(", ")), {5432}, {})}, "web", "db", 5432)
    dung = "được" if ok else "không, vì không chung mạng" if ly == "không chung mạng" else "không, vì bridge mặc định không có DNS"
    return (a, b), dung, ["được", "không, vì phải publish cổng trước", "không, vì không chung mạng", "không, vì bridge mặc định không có DNS"]


@_ma("dk_compose", "db chạy sau {1} giây và khoẻ sau {2} giây nữa. web cần db với điều kiện {3} và mất {4} giây để chạy. web chạy ở giây thứ mấy?",
     "db starts after {1} s and becomes healthy {2} s later. web needs db with condition {3} and takes {4} s to start. At which second is web running?",
     "service_started chỉ chờ container chạy; service_healthy chờ thêm tới khi healthcheck báo khoẻ.", "service_started waits only for the container to run; service_healthy also waits for the healthcheck to pass.")
def _(r):
    a, b, c, dk_ = r.randint(1, 4), r.randint(3, 12), r.randint(1, 4), r.choice(["service_started", "service_healthy"])
    return (a, b, dk_, c), dk.len_song({"db": (a, b, []), "web": (c, 0, [("db", dk_)])})["web"][0], [a + b + c, a + c, c]


@_ma("dk_gioi_han", "Chương trình một luồng cần {1} ms CPU, chạy với --cpus={2} (chu kỳ 100 ms). Mất bao nhiêu ms mới xong?", "A single-threaded program needs {1} ms of CPU and runs with --cpus={2} (100 ms period). How many ms does it take?",
     "Mỗi chu kỳ 100 ms chỉ chạy được phần hạn mức rồi chờ; chu kỳ cuối chỉ cần chạy nốt phần còn lại.", "In every 100 ms period it runs only for its quota and then waits; in the last period it just finishes the rest.")
def _(r):
    q, can = r.choice([20, 25, 40, 50]), r.randrange(60, 260, 10)
    return (can, f"{q / 100:g}"), dk.bop_cpu(can, q)[0], [can, can * 100 // q, can + 100]


# ---------- Hệ điều hành ----------
@_ma("hdh_fork", "Chương trình C: {1}. Có mấy dòng chữ được in ra tất cả?", "A C program: {1}. How many lines are printed in total?",
     "Mỗi fork nhân đôi số tiến trình đang có, và tiến trình nào cũng chạy tiếp các dòng sau.", "Every fork doubles the existing processes, and each of them runs the lines that follow.")
def _(r):
    lenh = [r.choice(["fork", "in x"]) for _ in range(r.randint(2, 5))] + ["in x"]
    n = len(hd.chay_fork(lenh)[1])
    return (" ".join("fork();" if x == "fork" else 'printf("x\\n");' for x in lenh),), n, [lenh.count("fork") + 1, lenh.count("in x"), 2 * n]


@_ma("hdh_lap_lich", "Các việc cùng tới lúc 0, cần chạy {1} giây theo thứ tự đó. Dùng {2}, tổng thời gian hoàn thành của mọi việc là bao nhiêu giây?",
     "The jobs all arrive at time 0 and need {1} seconds, in that order. With {2}, what is the sum of all turnaround times in seconds?",
     "Việc chạy sau phải chờ hết các việc trước. SJF xếp việc ngắn lên đầu nên tổng nhỏ nhất.", "Each job waits for all the ones before it. SJF puts short jobs first, which gives the smallest sum.")
def _(r):
    t, cach = r.sample(range(1, 10), 3), r.choice(["FCFS", "SJF"])
    viec = [(str(i), 0, x) for i, x in enumerate(t)]
    tong = {c: round(3 * hd.do_lich(viec, hd.lap_lich(viec, c))[0]) for c in ("FCFS", "SJF")}
    return (", ".join(map(str, t)), cach), tong[cach], [tong["FCFS" if cach == "SJF" else "SJF"], sum(t)]


@_ma("hdh_mlfq", "MLFQ có ba mức với phần thời gian {1} nhịp. Một việc cần {2} nhịp chạy một mình, không nâng mức. Nhịp cuối của nó chạy ở mức mấy (0 là cao nhất)?",
     "An MLFQ has three levels with allotments of {1} ticks. A job needing {2} ticks runs alone, with no boost. At which level does its last tick run (0 is the highest)?",
     "Cộng dồn phần thời gian từng mức: dùng hết phần ở mức nào thì xuống mức kế tiếp.", "Add up the allotments: once a level's allotment is used up, the job moves to the next one.")
def _(r):
    q, n = [r.randint(1, 4), r.randint(3, 8), 16], r.randint(1, 16)
    return (", ".join(map(str, q)), n), hd.mlfq({"a": n}, q, 0)[-1][1], [0, 1, 2]


@_ma("hdh_eevdf", "Ba việc luôn muốn chạy, trọng số {1}. Sau {2} nhịp CPU, việc đầu tiên nhận khoảng bao nhiêu nhịp?", "Three jobs always want to run, with weights {1}. After {2} CPU ticks, about how many ticks has the first one received?",
     "Phần CPU tỉ lệ với trọng số. Lát cắt chỉ đổi độ trễ, không đổi phần được nhận.", "CPU share is proportional to weight. The slice changes only latency, not the share.")
def _(r):
    w = [r.randint(1, 4) for _ in range(3)]
    n = sum(w) * r.randint(5, 12)
    return (", ".join(map(str, w)), n), hd.eevdf({str(i): (x, 1) for i, x in enumerate(w)}, n).count("0"), [n // 3, w[0], n - n * w[0] // sum(w)]


@_ma("hdh_bang_trang", "Địa chỉ 32 bit, trang 4 KB. Trang chứa địa chỉ 0x{1} nằm ở khung 0x{2}. Địa chỉ thật là gì?", "32-bit addresses, 4 KB pages. The page holding address 0x{1} is in frame 0x{2}. What is the physical address?",
     "12 bit cuối (ba chữ số hex) giữ nguyên, phần trước thay bằng số khung.", "The low 12 bits (three hex digits) stay the same; the rest is replaced by the frame number.")
def _(r):
    v, k = r.randrange(0x1000, 0x100000), r.randrange(1, 256)
    that, (i1, i2, lech) = hd.dich_dia_chi(v, {v >> 22: {v >> 12 & 1023: k}})
    return (f"{v:X}", f"{k:X}"), f"0x{that:X}", [f"0x{k + v:X}", f"0x{lech:X}", f"0x{(v >> 12) << 12 | k:X}", f"0x{k << 8 | lech & 255:X}"]


@_ma("hdh_thay_trang", "Bộ nhớ có {1} khung trống, dãy trang được dùng là {2}. Cách {3} gây ra mấy lỗi trang?", "Memory has {1} empty frames and the page references are {2}. How many page faults does {3} cause?",
     "Trang không có sẵn là một lỗi. FIFO bỏ trang vào sớm nhất, LRU bỏ trang lâu chưa dùng nhất.", "Every missing page is a fault. FIFO evicts the page that came in first, LRU the one unused for the longest.")
def _(r):
    yc, cach = [r.randint(1, 4) for _ in range(8)], r.choice(["FIFO", "LRU"])
    loi = {c: sum(not t for _, t, _ in hd.thay_trang(yc, 3, c)) for c in ("FIFO", "LRU", "OPT")}
    return (3, " ".join(map(str, yc)), cach), loi[cach], [loi["OPT"], len(set(yc)), 8]


@_ma("hdh_cap_phat", "Các vùng trống theo thứ tự địa chỉ có cỡ {1}. Xin {2} byte bằng {3} fit thì lấy vùng cỡ bao nhiêu?", "The free regions, in address order, have sizes {1}. Which size does {3} fit take for a request of {2} bytes?",
     "First fit lấy vùng đủ lớn đầu tiên, best fit lấy vùng đủ lớn nhỏ nhất, worst fit lấy vùng lớn nhất.", "First fit takes the first region that is large enough, best fit the smallest such region, worst fit the largest.")
def _(r):
    v, cach = r.sample(range(10, 100, 5), 5), r.choice(["first", "best", "worst"])
    xin = sorted(v)[r.randint(0, 2)] - r.randint(1, 4)
    # dựng đúng các vùng trống đó: xen giữa là những vùng đang dùng cỡ 1
    viec = [x for i, c in enumerate(v) for x in (("xin", f"t{i}", c), ("xin", f"g{i}", 1))] + [("tra", f"t{i}") for i in range(5)]
    dau = hd.cap_phat(sum(v) + 5, viec + [("xin", "x", xin)], cach)[-1][1]
    dung = next(c for i, c in enumerate(v) if sum(v[:i]) + i == dau)
    return (", ".join(map(str, v)), xin, cach), str(dung), [str(x) for x in r.sample(v, 5) if x != dung]


@_ma("hdh_tranh_chap", "Hai luồng cùng làm dem = dem + 1 không khoá, mỗi luồng ba bước đọc, cộng, ghi. dem ban đầu bằng {1}, thứ tự chạy là {2}. Cuối cùng dem bằng bao nhiêu?",
     "Two threads both run dem = dem + 1 without a lock, in three steps: load, add, store. dem starts at {1} and the order is {2}. What is dem at the end?",
     "Chỉ khi luồng sau đọc sau lúc luồng trước ghi thì mới cộng đủ hai lần.", "Both additions count only if the second thread loads after the first one stores.")
def _(r):
    x, tt = r.randint(0, 50), [0, 0, 0, 1, 1, 1]
    if r.random() < .7:
        r.shuffle(tt)
    kq = x + hd.tang_dem(tt, False)
    return (x, " ".join(str(t + 1) for t in tt)), str(kq), [str(x), str(x + 1), str(x + 2), str(x + 3)]


@_ma("hdh_semaphore", "Bộ đệm có {1} ô, thứ tự tới lượt là {2} (P đặt hàng, C lấy hàng). Cuối cùng trong bộ đệm còn mấy món?", "A buffer has {1} slots and the turns are {2} (P produces, C consumes). How many items are left in the buffer at the end?",
     "P gặp bộ đệm đầy thì ngủ, C gặp bộ đệm trống thì ngủ; ai ngủ được đánh thức ngay khi làm được.", "P sleeps when the buffer is full, C sleeps when it is empty; a sleeper wakes as soon as it can proceed.")
def _(r):
    suc, tt = r.randint(1, 3), "".join(r.choice("PPC") for _ in range(6))
    return (suc, " ".join(tt)), len(hd.san_xuat_tieu_thu(suc, tt)[-1][1]), [suc, tt.count("P"), abs(tt.count("P") - tt.count("C"))]


them_nhieu(("an toàn", "safe"), ("không an toàn", "unsafe"))


@_ma("hdh_be_tac", "Còn {1} đơn vị tài nguyên. Các tiến trình (đang giữ, cần thêm): {2}. Trạng thái này an toàn không?", "{1} units of a resource are free. Processes (held, still needed): {2}. Is this state safe?",
     "Tìm tiến trình có phần cần thêm không lớn hơn số còn lại, cho nó làm xong rồi lấy lại phần nó giữ, cứ thế tiếp.", "Find a process whose remaining need fits what is free, let it finish, take back what it held, and repeat.")
def _(r):
    con, giu, can = r.randint(1, 3), {f"P{i}": [r.randint(1, 4)] for i in range(3)}, {f"P{i}": [r.randint(1, 8)] for i in range(3)}
    ok = hd.an_toan([con], giu, can) is not None
    return (con, ", ".join(f"{t} ({giu[t][0]}, {can[t][0]})" for t in giu)), "an toàn" if ok else "không an toàn", ["không an toàn" if ok else "an toàn"]


@_ma("hdh_dia", "Đầu đọc ở rãnh {1}, các yêu cầu là {2}. Theo {3}, rãnh nào được phục vụ thứ hai?", "The head is at track {1} and the requests are {2}. Under {3}, which track is served second?",
     "SSTF luôn tới rãnh gần đầu đọc nhất. SCAN trong bài đi lên trước, hết đường mới quay lại.", "SSTF always goes to the track nearest the head. SCAN here moves up first and turns back at the end.")
def _(r):
    dau, yc, cach = r.randint(60, 140), r.sample(range(5, 195), 4), r.choice(["SSTF", "SCAN"])
    duong = [x for x in hd.dau_doc(yc, dau, cach)[1:] if x in yc]
    return (dau, ", ".join(map(str, yc)), cach), str(duong[1]), [str(x) for x in yc if x != duong[1]]


@_ma("hdh_inode", "Chưa có gì trong bộ đệm. Mở tệp {1} cần đọc đĩa mấy lần, tính tới lúc có inode của tệp?", "Nothing is cached. How many disk reads does opening {1} take, up to and including the file's inode?",
     "Mỗi thư mục trên đường đi cần hai lần đọc: inode và nội dung. Cuối cùng thêm một lần cho inode của tệp.", "Every directory on the way takes two reads: its inode and its contents. One more read gets the file's inode.")
def _(r):
    d = "/" + "/".join(r.sample(["home", "an", "tai-lieu", "bai", "nam1", "code"], r.randint(0, 4)) + [r.choice(["a.txt", "b.c", "x.py"])])
    n = len(hd.mo_tep(d))
    return (d,), n, [d.count("/"), n - 1, n + 1]
