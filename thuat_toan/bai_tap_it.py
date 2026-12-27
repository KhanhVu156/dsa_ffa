"""
BÀI TẬP SQL, GIT, DOCKER, HỆ ĐIỀU HÀNH

Cùng khuôn với bai_tap_tt.py. Bài SQL, Git và Dockerfile có thêm "khung": một chương trình Python nhận bài làm trong biến MA
và input trong stdin, rồi in ra trạng thái để so. Khung chạy cùng bài làm trong trình duyệt; máy chủ chỉ chạy nó với lời giải mẫu.
"""

import inspect
import random

from .bai_tap import BAI_TAP, _so, chay_loi_giai
from .bai_tap_tt import _tt
from .dich import them
from .git_co_ban import Kho, LoiGit


# ==============================================================================
# KHUNG CHẤM
# ==============================================================================

def khung_sql(ma, vao):
    """vao: lệnh tạo dữ liệu, rồi (nếu có) các câu kiểm tra sau dòng '-- KIEM TRA'. In kết quả của câu cuối, hoặc của các câu kiểm tra."""
    import sqlite3
    db = sqlite3.connect(":memory:", isolation_level=None)
    tao, _, xem = vao.partition("-- KIEM TRA\n")
    db.executescript(tao)

    def chay(van_ban):
        cau, ket_qua = "", []
        for doan in (van_ban + "\n;").split(";"):
            cau += doan + ";"
            if sqlite3.complete_statement(cau):
                if cau.strip(" \n\t;"):
                    con_tro = db.execute(cau)
                    if con_tro.description:
                        ket_qua.append((cau, con_tro.fetchall()))
                cau = ""
        return ket_qua
    cua_ban = chay(ma)
    can_in = chay(xem) if xem.strip() else cua_ban[-1:]
    if not can_in:
        raise ValueError("SELECT ?")
    for cau, dong in can_in:
        if cau.lstrip().upper().startswith("EXPLAIN"):         # chỉ cần biết tìm hay quét, chữ cụ thể khác nhau giữa các bản SQLite
            chu = " ".join(str(d[-1]) for d in dong)
            print("SEARCH" if "SEARCH" in chu else "SCAN", "SORT" if "TEMP B-TREE" in chu else "-")
            continue
        for d in dong:
            print(" | ".join("NULL" if o is None else str(round(o, 4)) if isinstance(o, float) else str(o) for o in d))


def khung_git(ma, vao):
    kho = Kho()
    for d in vao.split("\n"):
        kho.chay(d)
    for d in ma.split("\n"):
        try:
            kho.chay(d)
        except (IndexError, KeyError, TypeError, ValueError):
            raise LoiGit("unknown command: " + d)
        except LoiGit as e:
            raise LoiGit(d.strip() + "\n" + str(e))
    print("\n".join(kho.tom_tat()))


def khung_docker(ma, vao):
    """vao: các dòng 'tep X' (tệp của dự án) rồi các câu hỏi: sua X, co X, nen, chay, nguoi, cong, rac."""
    import fnmatch
    import json
    import posixpath
    import re
    du_an, hoi = [], []
    for d in vao.split("\n"):
        (du_an if d.startswith("tep ") else hoi).append(d.removeprefix("tep ").strip())
    lenh = []
    for d in re.sub(r"\\[ \t]*\n", " ", re.sub(r"(?m)^\s*#.*\n?", "", ma + "\n")).split("\n"):
        if d.strip():
            ten, _, than = d.strip().partition(" ")
            lenh.append((ten.upper(), than.strip()))
    if not lenh or lenh[0][0] != "FROM":
        raise ValueError("Dockerfile: FROM ?")

    def dung(sua):
        """Chạy các lệnh trên hệ thống tệp giả. Trả về (tầng cuối, [(lệnh RUN, có phải chạy lại không)])."""
        tang, t, chay, so = {}, None, [], -1
        for ten, than in lenh:
            if ten == "FROM":
                m = re.fullmatch(r"(?:--platform=\S+ )?(\S+)(?:\s+as\s+(\S+))?", than, re.I)
                if not m:
                    raise ValueError("FROM " + than)
                goc = tang.get(m[1])
                t = {"nen": goc["nen"] if goc else m[1], "cwd": goc["cwd"] if goc else "/", "tep": dict(goc["tep"]) if goc else {}, "hong": bool(goc and goc["hong"]),
                     "cmd": goc["cmd"] if goc else "-", "user": goc["user"] if goc else "root", "cong": list(goc["cong"]) if goc else [], "rac": goc["rac"] if goc else False}
                so += 1
                tang[m[2] or str(so)] = tang[str(so)] = t                # COPY --from nhận cả tên lẫn số thứ tự
                continue
            o = posixpath.normpath
            if ten == "WORKDIR":
                t["cwd"] = o(posixpath.join(t["cwd"], than))
            elif ten in ("COPY", "ADD"):
                co = [x for x in than.split() if x.startswith("--")]
                nguon = json.loads(than[than.index("["):]) if "[" in than else [x for x in than.split() if not x.startswith("--")]
                if len(nguon) < 2:
                    raise ValueError(ten + " " + than)
                *nguon, dich = nguon
                tu = next((x[7:] for x in co if x.startswith("--from=")), None)
                if tu is not None and tu not in tang:
                    raise ValueError("COPY --from=" + tu + " ?")
                kho = tang[tu]["tep"] if tu is not None else {"/" + x: x in sua for x in du_an}
                dich_tm = dich.endswith("/") or dich in (".", "..") or len(nguon) > 1
                dich = o(posixpath.join(t["cwd"], dich))
                for n in nguon:
                    g = o(posixpath.join("/", n))
                    thay = False
                    for duong, moi in list(kho.items()):
                        if duong == g or fnmatch.fnmatchcase(duong, g) and duong.count("/") == g.count("/"):
                            t["tep"][o(posixpath.join(dich, posixpath.basename(duong))) if dich_tm else dich] = moi
                        elif g == "/" or duong.startswith(g + "/"):
                            t["tep"][o(posixpath.join(dich, duong[len(g):].lstrip("/")))] = moi
                        else:
                            continue
                        thay = True
                        t["hong"] |= bool(moi)
                    if not thay:
                        raise ValueError("COPY " + n + ": not found")
            elif ten == "RUN":
                chay.append((than, t["hong"]))
                trong = lambda f: o(posixpath.join(t["cwd"], f)) in t["tep"]
                if m := re.search(r"pip3? install .*-r\s+(\S+)", than):
                    if not trong(m[1]):
                        raise ValueError(m[1] + ": not found")
                if "apt-get install" in than and "apt-get update" not in than:
                    raise ValueError("apt-get install: run apt-get update in the same RUN")
                if "apt-get install" in than and not re.search(r"install.*&&.*rm -rf /var/lib/apt/lists", than):
                    t["rac"] = True
                if m := re.search(r"go build .*?-o\s+(\S+)", than):
                    if t["nen"].split(":")[0] != "golang":
                        raise ValueError("go: not found")
                    if not trong("main.go"):
                        raise ValueError("main.go: not found")
                    t["tep"][o(posixpath.join(t["cwd"], m[1]))] = t["hong"]
            elif ten in ("CMD", "ENTRYPOINT"):
                t["cmd"] = " ".join(json.loads(than)) if than.startswith("[") else "/bin/sh -c " + than
            elif ten == "USER":
                t["user"] = than
            elif ten == "EXPOSE":
                t["cong"] += than.split()
            elif ten not in ("ENV", "ARG", "LABEL", "HEALTHCHECK", "VOLUME", "STOPSIGNAL", "SHELL"):
                raise ValueError("unknown instruction: " + ten)
        return t, chay
    cuoi, _ = dung(set())
    for h in hoi:
        viec, _, x = h.partition(" ")
        if viec == "sua":
            print(h + ":", " ".join(sorted({"install " + ("rebuilt" if hong else "cached") for r, hong in dung({x})[1] if re.search(r"install|npm ci|mod download", r)})) or "-")
        elif viec == "co":
            print(h + ":", "yes" if any(posixpath.basename(f) == x for f in cuoi["tep"]) else "no")
        elif viec:
            print(viec + ":", {"nen": cuoi["nen"], "chay": cuoi["cmd"], "nguoi": "root" if cuoi["user"] in ("root", "0") else "not root", "cong": " ".join(cuoi["cong"]) or "-", "rac": "yes" if cuoi["rac"] else "no"}[viec])


_goi = "\nimport sys\n{}(MA, sys.stdin.read().strip('\\n'))\n"
KHUNG = {
    "sql": inspect.getsource(khung_sql) + _goi.format("khung_sql"),
    "git": "import re, shlex\n" + "\n\n".join(map(inspect.getsource, (LoiGit, Kho, khung_git))) + _goi.format("khung_git"),
    "docker": inspect.getsource(khung_docker) + _goi.format("khung_docker"),
}


def _it(khoa, bai, muc, ten, de, vao, ra, goi_y, sinh, loi_giai, khung=None, them_vao=(), mau=None):
    """Mọi chữ là cặp (tiếng Việt, tiếng Anh). mau: input của ví dụ, mặc định sinh ngẫu nhiên từ hạt cố định."""
    _tt(khoa, bai, muc, them(*ten), them(*de), them(*vao), them(*ra), [], list(them_vao), tuple(them(*g) for g in goi_y), sinh, loi_giai, dau="")
    b = BAI_TAP[khoa]
    if khung:
        b["khung"], b["ma_khung"] = khung, KHUNG[khung]
    vd = mau or sinh(random.Random(khoa))
    b["mau"] = [(vd, chay_loi_giai(khoa, vd))]


# ==============================================================================
# SQL
# ==============================================================================

_TEN = "An Binh Chi Dung Ha Khoa Lan Minh Nam Oanh Phuc Quan".split()
_VS = ("Các lệnh tạo bảng và dữ liệu, đã được chạy trước câu của bạn.", "The statements that create the tables and data, already run before yours.")
_RS = ("Các dòng câu SELECT của bạn trả về, cột cách nhau bằng dấu |.", "The rows your SELECT returns, with columns separated by |.")
_RK = ("Kết quả của các câu SELECT kiểm tra ở cuối input, chạy sau câu của bạn.", "The result of the check SELECTs at the end of the input, run after your statements.")


def _nap(*bang):
    """[(định nghĩa bảng, các dòng)] -> CREATE TABLE và INSERT."""
    gia = lambda o: "NULL" if o is None else str(o) if isinstance(o, (int, float)) else f"'{o}'"
    ra = []
    for dn, dong in bang:
        ra.append(f"CREATE TABLE {dn};")
        if dong:
            ra.append(f"INSERT INTO {dn.split('(')[0]} VALUES\n  " + ",\n  ".join("(" + ", ".join(map(gia, d)) + ")" for d in dong) + ";")
    return "\n".join(ra)


def _sv(r, trong=.2):
    ten = r.sample(_TEN, r.randint(5, 9))
    return "sv(ma INTEGER PRIMARY KEY, ten TEXT, lop TEXT, diem REAL)", [(i, t, r.choice(["CNTT", "DTVT", "ATTT"]), None if r.random() < trong else r.randint(8, 20) / 2) for i, t in enumerate(ten, 1)]


def _don(r):
    khach = r.sample(_TEN, 4)
    ngay = sorted(r.sample(range(1, 29), r.randint(5, 8)))
    return ("khach(ma INTEGER PRIMARY KEY, ten TEXT)", list(enumerate(khach, 1))), ("don(ma INTEGER PRIMARY KEY, khach INTEGER, ngay TEXT, tien INTEGER)", [(i, r.randint(1, 3), f"2026-11-{n:02}", r.randrange(20, 300, 10)) for i, n in enumerate(ngay, 1)])


_it("sq_top3", "sql_chon", 1, ("Ba điểm cao nhất", "The three highest scores"),
    ("In ten và diem của 3 sinh viên có điểm cao nhất, cao đứng trước. Ai chưa có điểm (NULL) thì bỏ qua. Bằng điểm thì xếp theo ten.", "Return ten and diem of the 3 students with the highest scores, highest first. Skip students without a score (NULL). Break ties by ten."),
    _VS, _RS, (("Bỏ dòng NULL ở WHERE bằng IS NOT NULL.", "Drop the NULL rows in WHERE with IS NOT NULL."), ("ORDER BY nhận nhiều cột: diem DESC, ten. LIMIT đứng cuối.", "ORDER BY takes several columns: diem DESC, ten. LIMIT goes last.")),
    lambda r: _nap(_sv(r)), "SELECT ten, diem FROM sv WHERE diem IS NOT NULL ORDER BY diem DESC, ten LIMIT 3;", "sql")

_it("sq_chua_diem", "sql_null", 1, ("Ai chưa có điểm?", "Who has no score yet?"),
    ("In ten và lop của những sinh viên chưa có điểm, xếp theo ten. Thêm một cột thứ ba là diem, thay NULL bằng 0.", "Return ten and lop of the students without a score, ordered by ten. Add diem as a third column, with NULL replaced by 0."),
    _VS, _RS, (("diem = NULL không bao giờ đúng, phải dùng IS NULL.", "diem = NULL is never true; use IS NULL."), ("COALESCE(a, b) trả về b khi a là NULL.", "COALESCE(a, b) returns b when a is NULL.")),
    lambda r: _nap((lambda d: (d[0], d[1] + [(20, "Zung", "CNTT", None)]))(_sv(r, .4))), "SELECT ten, lop, COALESCE(diem, 0) FROM sv WHERE diem IS NULL ORDER BY ten;", "sql")

_it("sq_tb_lop", "sql_nhom", 1, ("Điểm trung bình từng lớp", "Average score per class"),
    ("Với mỗi lớp có ít nhất 2 sinh viên đã có điểm, in lop, số sinh viên của lớp (kể cả người chưa có điểm) và điểm trung bình làm tròn 2 chữ số. Xếp theo lop.",
     "For each class with at least 2 scored students, return lop, the number of students (including those without a score) and the average score rounded to 2 decimals. Order by lop."),
    _VS, _RS, (("COUNT(*) đếm mọi dòng, COUNT(diem) chỉ đếm dòng có điểm.", "COUNT(*) counts all rows, COUNT(diem) only the scored ones."), ("Điều kiện dùng COUNT phải đặt ở HAVING.", "A condition that uses COUNT belongs in HAVING.")),
    lambda r: _nap(_sv(r)), "SELECT lop, COUNT(*), ROUND(AVG(diem), 2)\nFROM sv\nGROUP BY lop\nHAVING COUNT(diem) >= 2\nORDER BY lop;", "sql")

_it("sq_khong_don", "sql_noi", 2, ("Khách chưa từng mua", "Customers who never bought"),
    ("In ten của những khách không có đơn nào, xếp theo ten. Cẩn thận: có đơn bị bỏ trống cột khach.", "Return ten of the customers with no order, ordered by ten. Careful: some orders have an empty khach column."),
    _VS, _RS, (("NOT IN với danh sách có NULL sẽ không trả về dòng nào.", "NOT IN with a NULL in the list returns no rows."), ("Dùng NOT EXISTS, hoặc LEFT JOIN rồi giữ những dòng có don.ma IS NULL.", "Use NOT EXISTS, or LEFT JOIN and keep the rows where don.ma IS NULL.")),
    lambda r: (lambda k, d: _nap(k, (d[0], d[1] + [(20, None, "2026-11-30", 50)])))(*_don(r)), "SELECT ten FROM khach\nWHERE NOT EXISTS (SELECT 1 FROM don WHERE don.khach = khach.ma)\nORDER BY ten;", "sql")

_it("sq_tong_khach", "sql_noi", 2, ("Tổng tiền từng khách", "Total spent per customer"),
    ("In ten, số đơn và tổng tien của mọi khách, kể cả khách chưa mua gì (số đơn 0, tổng 0). Tổng lớn đứng trước, bằng nhau thì theo ten.", "Return ten, the number of orders and the total tien for every customer, including those who bought nothing (0 orders, total 0). Largest total first, ties by ten."),
    _VS, _RS, (("LEFT JOIN giữ lại khách không có đơn.", "LEFT JOIN keeps customers without orders."), ("COUNT(*) sẽ đếm cả dòng NULL do LEFT JOIN thêm vào; hãy đếm don.ma.", "COUNT(*) would count the NULL row added by LEFT JOIN; count don.ma instead.")),
    lambda r: _nap(*_don(r)), "SELECT k.ten, COUNT(d.ma), COALESCE(SUM(d.tien), 0) AS tong\nFROM khach k LEFT JOIN don d ON d.khach = k.ma\nGROUP BY k.ma\nORDER BY tong DESC, k.ten;", "sql")

_it("sq_tren_tb", "sql_nhom", 2, ("Trên trung bình lớp mình", "Above the class average"),
    ("In ten, lop, diem của những sinh viên có điểm cao hơn điểm trung bình của chính lớp mình. Xếp theo lop rồi ten.", "Return ten, lop and diem of the students who score above the average of their own class. Order by lop, then ten."),
    _VS, _RS, (("Tính trung bình từng lớp trong một câu con, rồi nối lại với sv.", "Compute each class average in a subquery, then join it back to sv."), ("Cách khác: AVG(diem) OVER (PARTITION BY lop) trong CTE, rồi lọc ở câu ngoài.", "Another way: AVG(diem) OVER (PARTITION BY lop) in a CTE, filtered by the outer query.")),
    lambda r: _nap(_sv(r)), "SELECT sv.ten, sv.lop, sv.diem\nFROM sv JOIN (SELECT lop, AVG(diem) AS tb FROM sv GROUP BY lop) t ON t.lop = sv.lop\nWHERE sv.diem > t.tb\nORDER BY sv.lop, sv.ten;", "sql")

_it("sq_dau_lop", "sql_cua_so", 2, ("Người đứng đầu mỗi lớp", "Top of each class"),
    ("In lop, ten, diem của người có điểm cao nhất mỗi lớp. Nhiều người cùng điểm cao nhất thì in hết. Xếp theo lop rồi ten.", "Return lop, ten and diem of the best student in each class. If several share the top score, return them all. Order by lop, then ten."),
    _VS, _RS, (("RANK() OVER (PARTITION BY lop ORDER BY diem DESC) cho hạng 1 với mọi người đồng điểm cao nhất.", "RANK() OVER (PARTITION BY lop ORDER BY diem DESC) gives rank 1 to everyone tied at the top."), ("Hàm cửa sổ không dùng được trong WHERE: đặt nó vào CTE rồi lọc hạng = 1. Nhớ bỏ điểm NULL.", "Window functions are not allowed in WHERE: put it in a CTE, then keep rank 1. Remember to drop NULL scores.")),
    lambda r: _nap((lambda d: (d[0], [(a, b, c, e and round(e)) for a, b, c, e in d[1]]))(_sv(r))), "WITH h AS (\n  SELECT lop, ten, diem, RANK() OVER (PARTITION BY lop ORDER BY diem DESC) AS hang\n  FROM sv WHERE diem IS NOT NULL\n)\nSELECT lop, ten, diem FROM h WHERE hang = 1 ORDER BY lop, ten;", "sql")

_it("sq_cong_don", "sql_cua_so", 2, ("Cộng dồn và chênh lệch", "Running total and difference"),
    ("Với mỗi đơn, in khach, ngay, tien, tổng tiền khách đó đã mua tính tới đơn này, và chênh lệch so với đơn liền trước của cùng khách (NULL nếu là đơn đầu). Xếp theo khach rồi ngay.",
     "For each order return khach, ngay, tien, that customer's total up to and including this order, and the difference from the customer's previous order (NULL for the first). Order by khach, then ngay."),
    _VS, _RS, (("SUM(tien) OVER (PARTITION BY khach ORDER BY ngay) là tổng cộng dồn.", "SUM(tien) OVER (PARTITION BY khach ORDER BY ngay) is the running total."), ("LAG(tien) lấy giá trị của dòng liền trước trong cùng cửa sổ.", "LAG(tien) reads the previous row in the same window.")),
    lambda r: _nap(_don(r)[1]), "SELECT khach, ngay, tien,\n       SUM(tien) OVER w,\n       tien - LAG(tien) OVER w\nFROM don\nWINDOW w AS (PARTITION BY khach ORDER BY ngay)\nORDER BY khach, ngay;", "sql")


def _nv(r):
    ten = r.sample(_TEN, r.randint(6, 9))
    return _nap(("nv(ma INTEGER PRIMARY KEY, ten TEXT, sep INTEGER)", [(i, t, None if i == 1 or r.random() < .1 else r.randint(max(1, i - 4), i - 1)) for i, t in enumerate(ten, 1)]))


_it("sq_cap_duoi", "sql_de_quy", 3, ("Mọi cấp dưới của giám đốc", "Everyone under the director"),
    ("Cột sep là mã của sếp trực tiếp. In ten và cấp của mọi người dưới quyền nhân viên mã 1: cấp dưới trực tiếp là cấp 1, cấp dưới của họ là cấp 2, và cứ thế. Xếp theo cấp rồi ten.",
     "Column sep is the id of the direct boss. Return ten and the level of everyone under employee 1: direct reports are level 1, their reports level 2, and so on. Order by level, then ten."),
    _VS, _RS, (("WITH RECURSIVE có hai phần nối bằng UNION ALL: dòng bắt đầu, và câu nối nv với chính CTE.", "WITH RECURSIVE has two parts joined by UNION ALL: the starting row, and a query joining nv with the CTE itself."), ("Mang theo cột cap và cộng 1 ở mỗi vòng, cuối cùng bỏ dòng cấp 0.", "Carry a level column, add 1 each round, and drop level 0 at the end.")),
    _nv, "WITH RECURSIVE cay(ma, ten, cap) AS (\n  SELECT ma, ten, 0 FROM nv WHERE ma = 1\n  UNION ALL\n  SELECT nv.ma, nv.ten, cay.cap + 1 FROM nv JOIN cay ON nv.sep = cay.ma\n)\nSELECT ten, cap FROM cay WHERE cap > 0 ORDER BY cap, ten;", "sql")


def _trung(r):
    ten = [t.lower() + "@vd.vn" for t in r.sample(_TEN, 4)]
    return _nap(("tk(ma INTEGER PRIMARY KEY, email TEXT)", [(i, r.choice(ten)) for i in range(1, r.randint(6, 10))])) + "\n-- KIEM TRA\nSELECT ma, email FROM tk ORDER BY ma;"


_it("sq_xoa_trung", "sql_nhom", 2, ("Xoá email trùng", "Delete duplicate emails"),
    ("Bảng tk có những email bị đăng ký nhiều lần. Xoá các dòng trùng, mỗi email chỉ giữ dòng có ma nhỏ nhất.", "Table tk has emails registered several times. Delete the duplicates, keeping only the row with the smallest ma for each email."),
    _VS, _RK, (("Những dòng cần giữ: SELECT MIN(ma) FROM tk GROUP BY email.", "The rows to keep: SELECT MIN(ma) FROM tk GROUP BY email."), ("DELETE FROM tk WHERE ma NOT IN (…). Ở đây NOT IN an toàn vì MIN(ma) không bao giờ NULL.", "DELETE FROM tk WHERE ma NOT IN (…). NOT IN is safe here because MIN(ma) is never NULL.")),
    _trung, "DELETE FROM tk\nWHERE ma NOT IN (SELECT MIN(ma) FROM tk GROUP BY email);", "sql")


def _chuyen(r):
    du = [r.randrange(0, 500, 50) for _ in range(3)]
    tu, den = r.sample([1, 2, 3], 2)
    return _nap(("tk(ma INTEGER PRIMARY KEY, so_du INTEGER)", list(enumerate(du, 1))), ("lenh(tu INTEGER, den INTEGER, tien INTEGER)", [(tu, den, r.randrange(50, 400, 50))])) + "\n-- KIEM TRA\nSELECT ma, so_du FROM tk ORDER BY ma;"


_it("sq_chuyen_tien", "sql_phuc_hoi", 3, ("Chuyển tiền không được nửa vời", "A transfer is all or nothing"),
    ("Bảng lenh có đúng một dòng: chuyển tien từ tài khoản tu sang den. Hãy cập nhật bảng tk. Nếu tài khoản tu không đủ tiền thì không tài khoản nào được đổi.",
     "Table lenh has exactly one row: move tien from account tu to account den. Update table tk. If account tu does not have enough, no account may change."),
    _VS, _RK, (("Một câu UPDATE là một khối: hoặc sửa đủ cả hai dòng, hoặc không sửa dòng nào.", "A single UPDATE is one unit: it changes both rows or none."), ("Trừ hay cộng tuỳ dòng bằng CASE WHEN ma = lenh.tu; điều kiện đủ tiền đặt ở WHERE.", "Subtract or add per row with CASE WHEN ma = lenh.tu; put the balance check in WHERE.")),
    _chuyen, "UPDATE tk\nSET so_du = so_du + (SELECT CASE WHEN tk.ma = tu THEN -tien ELSE tien END FROM lenh)\nWHERE ma IN (SELECT tu FROM lenh UNION SELECT den FROM lenh)\n  AND (SELECT so_du FROM tk JOIN lenh ON tk.ma = lenh.tu) >= (SELECT tien FROM lenh);", "sql")


def _dk(r):
    mon = r.sample([("CSDL", "Co so du lieu"), ("HDH", "He dieu hanh"), ("MMT", "Mang may tinh"), ("CTDL", "Cau truc du lieu")], 3)
    dong = [(sv, ma, ten) for sv in range(1, r.randint(4, 6)) for ma, ten in r.sample(mon, r.randint(1, 3))]
    return _nap(("dk_cu(sv INTEGER, mon TEXT, ten_mon TEXT)", dong)) + "\n-- KIEM TRA\nSELECT ma, ten FROM mon ORDER BY ma;\nSELECT sv, mon FROM dk ORDER BY sv, mon;"


_it("sq_tach_bang", "sql_chuan_hoa", 2, ("Tách bảng cho hết lặp", "Split a table to remove repetition"),
    ("Trong dk_cu, ten_mon phụ thuộc vào mon nên bị chép lại nhiều lần. Tạo bảng mon(ma, ten) có ma là khoá chính và bảng dk(sv, mon), rồi chép dữ liệu từ dk_cu sang.",
     "In dk_cu, ten_mon depends on mon, so it is repeated many times. Create table mon(ma, ten) with primary key ma and table dk(sv, mon), then copy the data over from dk_cu."),
    _VS, _RK, (("INSERT INTO mon SELECT DISTINCT … chép mỗi môn một lần.", "INSERT INTO mon SELECT DISTINCT … copies each course once."), ("Bảng dk nên có khoá chính gồm cả hai cột: PRIMARY KEY (sv, mon).", "Table dk should have both columns as its key: PRIMARY KEY (sv, mon).")),
    _dk, "CREATE TABLE mon (ma TEXT PRIMARY KEY, ten TEXT NOT NULL);\nCREATE TABLE dk (sv INTEGER, mon TEXT REFERENCES mon(ma), PRIMARY KEY (sv, mon));\nINSERT INTO mon SELECT DISTINCT mon, ten_mon FROM dk_cu;\nINSERT INTO dk SELECT sv, mon FROM dk_cu;", "sql")


def _ix(r):
    cau = ["EXPLAIN QUERY PLAN SELECT * FROM don WHERE khach = 2;", "EXPLAIN QUERY PLAN SELECT * FROM don WHERE khach = 2 AND ngay >= '2026-11-10';",
           "EXPLAIN QUERY PLAN SELECT * FROM don WHERE khach = 2 ORDER BY ngay;", "EXPLAIN QUERY PLAN SELECT * FROM don WHERE ngay = '2026-11-10';", "SELECT COUNT(*) FROM don WHERE khach = 2;"]
    return _nap(_don(r)[1]) + "\n-- KIEM TRA\n" + "\n".join([cau[0], *r.sample(cau[1:], 3)])


_it("sq_chi_muc", "sql_ghep_cot", 2, ("Một chỉ mục cho ba câu truy vấn", "One index for three queries"),
    ("Tạo đúng một chỉ mục trên bảng don để ba loại câu sau đều tìm thẳng (SEARCH) và không phải sắp xếp riêng: lọc theo khach; lọc theo khach và khoảng ngay; lọc theo khach rồi ORDER BY ngay.",
     "Create exactly one index on table don so that three kinds of query can all SEARCH and need no separate sort: filter by khach; filter by khach and a range of ngay; filter by khach, then ORDER BY ngay."),
    _VS, ("Với mỗi câu EXPLAIN: SEARCH hoặc SCAN, rồi SORT nếu phải sắp xếp riêng, dấu - nếu không. Câu SELECT thường thì in kết quả.", "For each EXPLAIN: SEARCH or SCAN, then SORT if a separate sort is needed or - if not. A plain SELECT prints its result."),
    (("Cột so sánh bằng đứng trước, cột so khoảng hoặc sắp xếp đứng sau.", "Equality columns come first, range or sort columns after."), ("CREATE INDEX tên ON don (cột thứ nhất, cột thứ hai);", "CREATE INDEX name ON don (first column, second column);")),
    _ix, "CREATE INDEX don_khach_ngay ON don (khach, ngay);", "sql")

_it("sq_sua_mat", "sql_co_lap", 1, ("Cộng mà không đọc trước", "Add without reading first"),
    ("Bảng nap có nhiều lần nạp tiền cho nhiều tài khoản. Viết một câu UPDATE cộng tổng các lần nạp vào so_du của đúng tài khoản, để cơ sở dữ liệu tự làm phép cộng thay vì đọc ra rồi ghi lại. Tài khoản không có lần nạp nào giữ nguyên.",
     "Table nap holds several deposits for several accounts. Write one UPDATE that adds each account's total deposits to so_du, letting the database do the addition instead of reading and writing back. Accounts without deposits stay unchanged."),
    _VS, _RK, (("SET so_du = so_du + (câu con tính tổng).", "SET so_du = so_du + (a subquery with the sum)."), ("SUM trên tập rỗng là NULL, mà cộng với NULL ra NULL: bọc bằng COALESCE.", "SUM over nothing is NULL, and adding NULL gives NULL: wrap it in COALESCE.")),
    lambda r: _nap(("tk(ma INTEGER PRIMARY KEY, so_du INTEGER)", [(i, r.randrange(0, 500, 50)) for i in range(1, 5)]), ("nap(tk INTEGER, tien INTEGER)", [(r.randint(1, 3), r.randrange(10, 100, 10)) for _ in range(r.randint(2, 6))])) + "\n-- KIEM TRA\nSELECT ma, so_du FROM tk ORDER BY ma;",
    "UPDATE tk\nSET so_du = so_du + COALESCE((SELECT SUM(tien) FROM nap WHERE nap.tk = tk.ma), 0);", "sql")


# ==============================================================================
# GIT
# ==============================================================================

_VG = ("Các lệnh đã chạy sẵn để dựng kho. Lệnh lam X tạo tệp X.txt rồi commit với lời nhắn X.", "Commands already run to set up the repository. The command lam X creates X.txt and commits it with message X.")
_RG = ("Trạng thái kho sau lệnh của bạn: HEAD, các nhánh, tệp ở đỉnh mỗi nhánh, từng commit và cha của nó, tệp đang chờ và tệp đang sửa.", "The state of the repository after your commands: HEAD, the branches, the files at each branch tip, each commit with its parents, staged files and modified files.")


def _lam(r, dau, it, nhieu):
    return "\n".join(f"lam {dau}{i}" for i in range(1, r.randint(it, nhieu) + 1))


_it("gi_nhanh_moi", "git_kho", 1, ("Làm việc trên nhánh riêng", "Work on your own branch"),
    ("Tạo nhánh tinh-nang từ main. Trên nhánh đó tạo tệp moi.txt có nội dung xin-chao và commit với lời nhắn them-moi. Cuối cùng quay về main.", "Create branch tinh-nang from main. On it, create file moi.txt containing xin-chao and commit it with message them-moi. Finally go back to main."),
    _VG, _RG, (("git switch -c tên tạo nhánh và chuyển sang luôn.", "git switch -c name creates a branch and moves to it."), ("Tạo tệp bằng: echo xin-chao > moi.txt. Nhớ git add trước khi git commit -m.", "Create the file with: echo xin-chao > moi.txt. Remember git add before git commit -m.")),
    lambda r: _lam(r, r.choice("abc"), 1, 5), "git switch -c tinh-nang\necho xin-chao > moi.txt\ngit add moi.txt\ngit commit -m them-moi\ngit switch main", "git")

_it("gi_quen_tep", "git_ba_vung", 1, ("Commit thiếu một tệp", "A commit missing one file"),
    ("Bạn vừa commit nhưng quên tệp quen.txt. Đưa tệp đó vào chính commit vừa rồi, giữ nguyên lời nhắn, không tạo thêm commit. Các tệp khác đang sửa dở thì để yên.", "You just committed but forgot quen.txt. Put it into that same commit, keeping the message and adding no new commit. Leave other edited files alone."),
    _VG, _RG, (("Chỉ git add đúng tệp bị quên.", "git add only the forgotten file."), ("git commit --amend --no-edit thay commit cuối bằng một commit mới có thêm vùng chờ.", "git commit --amend --no-edit replaces the last commit with one that includes the staging area.")),
    lambda r: _lam(r, "a", 2, 4) + "\necho bo-sung > quen.txt" + ("\necho dang-sua > a1.txt" if r.random() < .5 else ""), "git add quen.txt\ngit commit --amend --no-edit", "git")

_it("gi_nham_nhanh", "git_ba_vung", 2, ("Commit nhầm vào main", "Committed to main by mistake"),
    ("Hai commit cuối cùng đáng ra phải nằm trên nhánh sua-loi. Tạo nhánh sua-loi giữ hai commit đó, rồi đưa main lùi về trước chúng. Kết thúc ở nhánh sua-loi.", "The last two commits should have been on branch sua-loi. Create sua-loi holding those two commits, then move main back to before them. Finish on branch sua-loi."),
    _VG, _RG, (("Nhánh chỉ là cái tên: git branch sua-loi đặt thêm một tên vào commit hiện tại.", "A branch is only a name: git branch sua-loi adds a name to the current commit."), ("Sau đó git reset --hard HEAD~2 dời main, rồi git switch sua-loi.", "Then git reset --hard HEAD~2 moves main, and git switch sua-loi.")),
    lambda r: _lam(r, r.choice("abc"), 3, 7), "git branch sua-loi\ngit reset --hard HEAD~2\ngit switch sua-loi", "git")

_it("gi_gop", "git_tron", 1, ("Gộp nhánh và dọn dẹp", "Merge a branch and clean up"),
    ("Gộp nhánh x vào main sao cho luôn có một commit gộp, kể cả khi có thể dời thẳng. Sau đó xoá nhánh x.", "Merge branch x into main so that there is always a merge commit, even when a fast-forward is possible. Then delete branch x."),
    _VG, _RG, (("git merge --no-ff x luôn tạo commit có hai cha.", "git merge --no-ff x always creates a commit with two parents."), ("git branch -d chỉ xoá nhánh đã gộp, an toàn hơn -D.", "git branch -d deletes only merged branches, which is safer than -D.")),
    lambda r: _lam(r, "a", 1, 2) + "\ngit switch -c x\n" + _lam(r, "x", 1, 3) + "\ngit switch main" + ("\n" + _lam(r, "b", 1, 2) if r.random() < .6 else ""), "git merge --no-ff x\ngit branch -d x", "git")

_it("gi_lich_su_thang", "git_rebase", 2, ("Giữ lịch sử thẳng", "Keep history straight"),
    ("Đưa mọi commit của nhánh x lên main sao cho lịch sử là một đường thẳng, không có commit gộp. Cuối cùng main và x cùng trỏ vào commit mới nhất, và bạn đang ở main.", "Bring all commits of branch x onto main with a straight history and no merge commit. In the end main and x point at the newest commit and you are on main."),
    _VG, _RG, (("Đứng ở x rồi git rebase main: các commit của x được chép lên đầu main.", "While on x, run git rebase main: the commits of x are copied on top of main."), ("Lúc này main là tổ tiên của x, nên git merge x chỉ dời nhánh.", "Now main is an ancestor of x, so git merge x only moves the branch.")),
    lambda r: _lam(r, "a", 1, 2) + "\ngit switch -c x\n" + _lam(r, "x", 1, 3) + "\ngit switch main\n" + _lam(r, "b", 1, 3), "git switch x\ngit rebase main\ngit switch main\ngit merge x", "git")

_it("gi_hoan_tac_chung", "git_kho", 2, ("Hoàn tác commit đã chia sẻ", "Undo a shared commit"),
    ("Commit đứng ngay trước commit cuối có lỗi, nhưng cả nhóm đã lấy về. Hoàn tác riêng commit đó mà không viết lại lịch sử.", "The commit just before the last one is broken, but the whole team already has it. Undo that one commit without rewriting history."),
    _VG, _RG, (("reset và rebase đổi lịch sử mà người khác đang có, không dùng ở đây.", "reset and rebase change history other people have, so do not use them here."), ("git revert tạo commit mới làm ngược lại. Commit đó gọi được là HEAD~1.", "git revert creates a new commit that does the opposite. That commit can be named HEAD~1.")),
    lambda r: _lam(r, r.choice("abc"), 3, 7), "git revert HEAD~1", "git")

_it("gi_cuu_commit", "git_rac", 2, ("Cứu commit sau reset --hard", "Rescue commits after reset --hard"),
    ("Dòng cuối của input là một lệnh git reset --hard gõ nhầm. Đưa main về đúng chỗ trước khi gõ lệnh đó.", "The last line of the input is a git reset --hard typed by mistake. Put main back exactly where it was before that command."),
    _VG, _RG, (("Reflog ghi lại mọi chỗ HEAD từng đứng; HEAD@{1} là chỗ ngay trước lần dời gần nhất.", "The reflog records everywhere HEAD has been; HEAD@{1} is where it was before the latest move."), ("Dùng lại git reset --hard, lần này với vị trí lấy từ reflog.", "Use git reset --hard again, this time with the position from the reflog.")),
    lambda r: _lam(r, "a", 4, 7) + f"\ngit reset --hard HEAD~{r.randint(1, 3)}", "git reset --hard HEAD@{1}", "git")

_it("gi_nhat_commit", "git_rebase", 3, ("Lấy đúng một bản vá", "Take just one fix"),
    ("Nhánh thu có nhiều commit thử nghiệm, trong đó commit va-loi nằm ngay trước commit cuối. Đưa riêng thay đổi của commit va-loi vào main. Nhánh thu giữ nguyên.", "Branch thu has several experimental commits; the commit va-loi is the one just before its last. Bring only the change of va-loi into main. Leave thu as it is."),
    _VG, _RG, (("git cherry-pick chép một commit bất kỳ lên nhánh đang đứng.", "git cherry-pick copies any commit onto the current branch."), ("Gọi commit theo nhánh: thu~1 là cha của đỉnh nhánh thu.", "Name the commit from the branch: thu~1 is the parent of the tip of thu.")),
    lambda r: _lam(r, "a", 1, 3) + "\ngit switch -c thu\n" + _lam(r, "t", 1, 3) + "\nlam va-loi\nlam do-dang\ngit switch main" + ("\nlam b1" if r.random() < .6 else ""), "git cherry-pick thu~1", "git")


# ==============================================================================
# DOCKER
# ==============================================================================

_VD = ("Các dòng tep là tệp có trong dự án. Các dòng còn lại là câu hỏi về ảnh: sua X (sửa tệp X rồi dựng lại thì bước cài đặt có phải chạy lại không), co X (ảnh cuối có tệp X không), nen (ảnh nền của tầng cuối), chay (lệnh mặc định), nguoi (chạy bằng quyền gì), cong (EXPOSE), rac (có để lại danh sách gói apt không).",
       "Lines starting with tep are the project files. The other lines are questions about the image: sua X (after editing X and rebuilding, does the install step run again), co X (does the final image contain X), nen (base image of the last stage), chay (default command), nguoi (which user it runs as), cong (EXPOSE), rac (are apt package lists left behind).")
_RD = ("Mỗi câu hỏi một dòng trả lời. Viết CMD dạng danh sách. Dockerfile được đọc bằng một bộ mô phỏng nhỏ, không dựng ảnh thật.", "One answer line per question. Write CMD as a list. The Dockerfile is read by a small simulator; no real image is built.")


def _hoi(r, tep, hoi, it):
    return "\n".join([f"tep {t}" for t in tep] + r.sample(hoi, r.randint(it, len(hoi))))


_it("dc_python", "dk_bo_dem", 1, ("Dockerfile cho ứng dụng Python", "A Dockerfile for a Python app"),
    ("Viết Dockerfile từ ảnh python:3.13-slim, làm việc ở /app, cài thư viện trong requirements.txt, chép mã nguồn, mở cổng 8000 và chạy python app.py. Sửa app.py không được làm chạy lại bước cài thư viện.",
     "Write a Dockerfile from python:3.13-slim that works in /app, installs requirements.txt, copies the source, exposes port 8000 and runs python app.py. Editing app.py must not rerun the install step."),
    _VD, _RD, (("Chép riêng requirements.txt rồi cài, sau đó mới COPY . .", "Copy requirements.txt alone and install, and only then COPY . ."), ('Viết CMD dạng danh sách: CMD ["python", "app.py"], để chương trình nhận được tín hiệu dừng.', 'Write CMD as a list: CMD ["python", "app.py"], so the program receives stop signals.')),
    lambda r: _hoi(r, ["app.py", "requirements.txt", "mau/trang.html"], ["sua app.py", "sua requirements.txt", "sua mau/trang.html", "co app.py", "nen", "chay", "cong"], 4),
    'FROM python:3.13-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY . .\nEXPOSE 8000\nCMD ["python", "app.py"]', "docker")

_it("dc_go", "dk_nhieu_tang", 2, ("Ảnh chỉ còn tệp chạy", "An image with only the binary"),
    ("Dự án Go có main.go và go.mod. Viết Dockerfile nhiều tầng: tầng đầu từ golang:1.25 biên dịch ra /out/app bằng go build -o /out/app ., tầng cuối từ alpine:3.22 chỉ chứa tệp app và chạy nó bằng /app. Ảnh cuối không được có mã nguồn.",
     "A Go project has main.go and go.mod. Write a multi-stage Dockerfile: the first stage from golang:1.25 compiles to /out/app with go build -o /out/app ., and the last stage from alpine:3.22 holds only the file app and runs it as /app. The final image must not contain source code."),
    _VD, _RD, (("Đặt tên tầng: FROM golang:1.25 AS build.", "Name the stage: FROM golang:1.25 AS build."), ("Ở tầng cuối: COPY --from=build /out/app /app.", "In the last stage: COPY --from=build /out/app /app.")),
    lambda r: _hoi(r, ["main.go", "go.mod", "README.md"], ["co app", "co main.go", "co go.mod", "co README.md", "nen", "chay"], 3),
    'FROM golang:1.25 AS build\nWORKDIR /src\nCOPY . .\nRUN go build -o /out/app .\n\nFROM alpine:3.22\nCOPY --from=build /out/app /app\nCMD ["/app"]', "docker")

_it("dc_don_rac", "dk_lop", 2, ("Cài gói mà không để lại rác", "Install packages without leftovers"),
    ("Từ ảnh debian:13-slim, cài curl bằng apt-get và chép chay.sh vào /chay.sh, chạy bằng /chay.sh. Danh sách gói trong /var/lib/apt/lists không được nằm lại trong lớp nào của ảnh.",
     "From debian:13-slim, install curl with apt-get and copy chay.sh to /chay.sh, run as /chay.sh. The package lists in /var/lib/apt/lists must not remain in any layer of the image."),
    _VD, _RD, (("Xoá ở lệnh RUN sau không làm ảnh nhỏ đi.", "Deleting in a later RUN does not shrink the image."), ("Nối ba việc bằng &&: apt-get update, apt-get install -y curl, rm -rf /var/lib/apt/lists/*.", "Join three steps with &&: apt-get update, apt-get install -y curl, rm -rf /var/lib/apt/lists/*.")),
    lambda r: _hoi(r, ["chay.sh", "GHICHU.md"], ["rac", "sua chay.sh", "co chay.sh", "co GHICHU.md", "nen", "chay"], 3),
    'FROM debian:13-slim\nRUN apt-get update \\\n && apt-get install -y --no-install-recommends curl \\\n && rm -rf /var/lib/apt/lists/*\nCOPY chay.sh /chay.sh\nCMD ["/chay.sh"]', "docker")

_it("dc_quyen", "dk_gioi_han", 2, ("Đừng chạy bằng root", "Do not run as root"),
    ("Từ ảnh node:24-alpine, làm việc ở /app, chép package.json và package-lock.json rồi chạy npm install --omit=dev, chép server.js, mở cổng 3000, chuyển sang người dùng node và chạy node server.js. Sửa server.js không được làm cài lại thư viện.",
     "From node:24-alpine, work in /app, copy package.json and package-lock.json and run npm install --omit=dev, copy server.js, expose port 3000, switch to user node and run node server.js. Editing server.js must not reinstall the libraries."),
    _VD, _RD, (("USER node đứng sau các lệnh cần quyền root và trước CMD.", "Put USER node after the steps that need root and before CMD."), ("COPY nhận nhiều tệp, đích phải kết thúc bằng dấu /: COPY package.json package-lock.json ./", "COPY takes several files; the target must end in /: COPY package.json package-lock.json ./")),
    lambda r: _hoi(r, ["server.js", "package.json", "package-lock.json", ".env"], ["nguoi", "sua server.js", "sua package.json", "co server.js", "co .env", "cong", "chay"], 4),
    'FROM node:24-alpine\nWORKDIR /app\nCOPY package.json package-lock.json ./\nRUN npm install --omit=dev\nCOPY server.js .\nEXPOSE 3000\nUSER node\nCMD ["node", "server.js"]', "docker")


def _mang(r):
    ten = r.sample(["web", "api", "db", "cache", "log"], r.randint(3, 5))
    return f"{len(ten)}\n" + "\n".join(f"{t} {r.choice([80, 8080, 5432])}:{r.choice([80, 5432, 6379])}" for t in ten)


_it("dc_cong", "dk_mang", 1, ("Trùng cổng máy chủ", "Host port already in use"),
    ("Các container được bật lần lượt với -p cổng_máy_chủ:cổng_container. Cổng máy chủ đã có container khác dùng thì container đó không bật được và không chiếm cổng nào. Cho biết từng container có bật được không.",
     "Containers start one after another with -p host_port:container_port. If the host port is already used by another container, that container fails to start and takes no port. Report whether each one starts."),
    ("Dòng đầu là n. n dòng sau: tên và cặp cổng.", "The first line is n. Then n lines: name and port pair."), ("Mỗi container một dòng: tên rồi OK hoặc LOI.", "One line per container: name, then OK or LOI (error)."),
    (("Chỉ cổng máy chủ (số bên trái) mới bị trùng; nhiều container cùng nghe cổng 80 bên trong không sao.", "Only the host port (the left number) can clash; many containers may listen on port 80 inside."), ("Giữ một tập các cổng đã dùng.", "Keep a set of the ports in use.")),
    _mang, '''
dung = set()
for _ in range(int(input())):
    ten, cap = input().split()
    ngoai = cap.split(":")[0]
    print(ten, "LOI" if ngoai in dung else "OK")
    dung.add(ngoai)
''')


def _dv(r):
    ten = r.sample(["db", "cache", "api", "web", "nginx", "worker"], r.randint(3, 6))
    dong = [f"{t} {r.randint(1, 5)} {r.randint(0, 9)} " + (",".join(x + r.choice([":s", ":h"]) for x in ten[:i] if r.random() < .5) or "-") for i, t in enumerate(ten)]
    r.shuffle(dong)
    return f"{len(dong)}\n" + "\n".join(dong)


_it("dc_compose", "dk_compose", 3, ("Bao lâu thì cả hệ thống sẵn sàng?", "When is the whole system ready?"),
    ("Mỗi dịch vụ cần a giây để chạy, thêm b giây để khoẻ. Nó chỉ bắt đầu khi mọi thứ nó cần đã đạt: x:s chờ x chạy, x:h chờ x khoẻ. Dịch vụ không cần gì bắt đầu ở giây 0. Các phụ thuộc không tạo thành vòng tròn. In giây mà mọi dịch vụ đều đã khoẻ.",
     "Each service takes a seconds to run and b more to become healthy. It begins only when everything it needs is reached: x:s waits until x runs, x:h until x is healthy. A service with no needs begins at second 0. The dependencies have no cycle. Print the second at which all services are healthy."),
    ("Dòng đầu là n. n dòng sau: tên, a, b và danh sách cần (dấu - nếu không cần gì), theo thứ tự bất kỳ.", "The first line is n. Then n lines, in any order: name, a, b and the needs (- if none)."), ("Một số nguyên.", "One integer."),
    (("Viết hàm đệ quy trả về lúc một dịch vụ chạy, và nhớ kết quả đã tính.", "Write a recursive function that returns when a service runs, and remember computed results."), ("Lúc chạy = a + max các thời điểm phải chờ.", "Run time = a + the max of the times it must wait for.")),
    _dv, '''
from functools import cache
dv = {}
for _ in range(int(input())):
    ten, a, b, can = input().split()
    dv[ten] = int(a), int(b), [] if can == "-" else [x.split(":") for x in can.split(",")]

@cache
def chay(t):
    return dv[t][0] + max((chay(x) + (dv[x][1] if k == "h" else 0) for x, k in dv[t][2]), default=0)

print(max(chay(t) + dv[t][1] for t in dv))
''')


def _ig(r):
    m = r.sample(["*.md", "!README.md", ".env", "*.log", "!quan-trong.log", "*", "!app.py", "?.txt"], r.randint(2, 5))
    d = r.sample(["app.py", "README.md", "GHICHU.md", ".env", "loi.log", "quan-trong.log", "a.txt", "ab.txt"], 5)
    return f"{len(m)}\n" + "\n".join(m) + f"\n{len(d)}\n" + "\n".join(d)


_it("dc_bo_qua", "dk_bo_qua", 2, (".dockerignore: tệp nào được gửi đi?", ".dockerignore: which files are sent?"),
    ("Cho các dòng của .dockerignore và các tệp nằm ở thư mục gốc. Dấu * thay cho nhiều ký tự bất kỳ, ? thay cho đúng một ký tự, dấu ! ở đầu dòng nghĩa là giữ lại. Dòng khớp cuối cùng quyết định. In các tệp được gửi, theo thứ tự đã cho.",
     "Given the lines of .dockerignore and files in the root directory. * stands for any characters, ? for exactly one, and a leading ! means keep. The last matching line decides. Print the files that are sent, in the given order."),
    ("Dòng đầu là số mẫu, rồi các mẫu; tiếp theo là số tệp, rồi các tệp.", "The number of patterns, then the patterns; the number of files, then the files."), ("Mỗi tệp một dòng. Không có tệp nào thì in KHONG CO.", "One file per line, or KHONG CO if there are none."),
    (("Bắt đầu với bỏ = sai, rồi cập nhật qua từng dòng khớp.", "Start with ignored = false and update it at every matching line."), ("Thư viện fnmatch có fnmatchcase(tên, mẫu).", "The fnmatch library has fnmatchcase(name, pattern).")),
    _ig, '''
from fnmatch import fnmatchcase
mau = [input() for _ in range(int(input()))]
gui = []
for _ in range(int(input())):
    tep, bo = input(), False
    for m in mau:
        if fnmatchcase(tep, m.lstrip("!")):
            bo = not m.startswith("!")
    if not bo:
        gui.append(tep)
print("\\n".join(gui) or "KHONG CO")
''')


# ==============================================================================
# HỆ ĐIỀU HÀNH
# ==============================================================================

_1SO = ("Một số nguyên.", "One integer.")

_it("os_fork", "hdh_fork", 1, ("Bao nhiêu dòng được in?", "How many lines are printed?"),
    ("Chương trình gồm các lệnh fork và print. Mọi tiến trình đều chạy tiếp các lệnh phía sau. Tính tổng số dòng được in, lấy dư cho 1000000007.", "A program is a sequence of fork and print. Every process runs the commands that follow. Compute the total number of printed lines modulo 1000000007."),
    ("Dòng đầu là n (n ≤ 100000). Dòng thứ hai là n chữ F hoặc P viết liền.", "The first line is n (n ≤ 100000). The second line is n letters F or P, written together."), _1SO,
    (("Chỉ cần nhớ số tiến trình hiện có, mỗi F nhân đôi nó.", "Just keep the number of processes; each F doubles it."), ("Lấy dư ngay sau mỗi bước để số không phình to.", "Reduce modulo at every step so the numbers stay small.")),
    lambda r: (lambda s: f"{len(s)}\n{s}")("".join(r.choice("FP") for _ in range(r.choice([3, 5, 8, 60, 300])))), '''
input()
so, tong, M = 1, 0, 10 ** 9 + 7
for c in input():
    if c == "F":
        so = so * 2 % M
    else:
        tong = (tong + so) % M
print(tong)
''', mau="4\nPFPP", them_vao=["1\nF", "6\nFFFPPP"])


def _viec(r):
    n = r.randint(2, 6)
    return f"{n} {r.randint(1, 4)}\n" + "\n".join(f"{r.randint(0, 8)} {r.randint(1, 9)}" for _ in range(n))


_it("os_round_robin", "hdh_lap_lich", 2, ("Lập lịch Round Robin", "Round Robin scheduling"),
    ("Mỗi việc i có lúc tới và thời gian cần chạy. CPU chạy từng việc tối đa q giây rồi chuyển. Việc mới tới (kể cả tới đúng lúc hết lượt) xếp vào hàng trước việc vừa bị ngắt; cùng lúc thì số thứ tự nhỏ trước. In lúc hoàn thành của từng việc theo thứ tự nhập.",
     "Each job i has an arrival time and a run time. The CPU runs a job for at most q seconds, then switches. Newly arrived jobs (including those arriving exactly when a slice ends) enter the queue before the interrupted job; at equal times the smaller index goes first. Print each job's completion time in input order."),
    ("Dòng đầu là n và q. n dòng sau: lúc tới, thời gian chạy.", "The first line has n and q. Then n lines: arrival, run time."), ("n số trên một dòng.", "n numbers on one line."),
    (("Dùng hàng đợi các chỉ số và một mảng thời gian còn lại.", "Use a queue of indexes and an array of remaining times."), ("Khi hàng trống mà chưa hết việc, nhảy đồng hồ tới lúc việc kế tiếp tới.", "When the queue is empty but jobs remain, jump the clock to the next arrival.")),
    _viec, '''
from collections import deque
n, q = map(int, input().split())
viec = [tuple(map(int, input().split())) for _ in range(n)]
sap = deque(sorted(range(n), key=lambda i: viec[i][0]))
con, xong, cho, luc = [v[1] for v in viec], [0] * n, deque(), 0
while sap or cho:
    if not cho:
        luc = max(luc, viec[sap[0]][0])
    while sap and viec[sap[0]][0] <= luc:
        cho.append(sap.popleft())
    i = cho.popleft()
    chay = min(q, con[i])
    luc, con[i] = luc + chay, con[i] - chay
    while sap and viec[sap[0]][0] <= luc:
        cho.append(sap.popleft())
    if con[i]:
        cho.append(i)
    else:
        xong[i] = luc
print(*xong)
''', mau="3 2\n0 5\n1 3\n2 1")

_it("os_uu_tien", "hdh_mlfq", 2, ("Việc rơi xuống mức nào?", "Which level does the job sink to?"),
    ("MLFQ có k mức, mức i (từ 0) cho mỗi việc q[i] giây rồi hạ xuống mức kế; mức cuối thì chạy tới khi xong. Cứ S giây CPU mà chính việc đó đã chạy, nó được đưa về mức 0 và phần thời gian tính lại từ đầu. Với mỗi việc cần chạy t giây một mình, in mức của giây cuối cùng.",
     "An MLFQ has k levels. Level i (from 0) gives a job q[i] seconds and then drops it one level; the last level runs it until done. After every S seconds of its own CPU time the job returns to level 0 with fresh allotments. For each job that needs t seconds and runs alone, print the level of its last second."),
    ("Dòng đầu là k và S. Dòng hai là k số q. Dòng ba là các giá trị t (t ≤ 10^12).", "Line 1: k and S. Line 2: the k numbers q. Line 3: the values t (t ≤ 10^12)."), ("Mỗi t một mức, trên một dòng.", "One level per t, on one line."),
    (("Chỉ phần dư của t − 1 khi chia cho S là quan trọng.", "Only the remainder of t − 1 divided by S matters."), ("Trừ dần q[0], q[1]… tới khi phần còn lại nhỏ hơn q[i].", "Subtract q[0], q[1]… until the rest is smaller than q[i].")),
    lambda r: (lambda k: f"{k} {r.randint(5, 40)}\n{_so(r, k, 1, 8)}\n{_so(r, 5, 1, 60)} {r.randint(10 ** 11, 10 ** 12)}")(r.randint(2, 4)), '''
k, S = map(int, input().split())
q = list(map(int, input().split()))
ra = []
for t in map(int, input().split()):
    con, muc = (t - 1) % S, 0
    while muc < k - 1 and con >= q[muc]:
        con -= q[muc]
        muc += 1
    ra.append(muc)
print(*ra)
''', mau="3 20\n2 4 8\n1 3 7 20 21")

_it("os_cong_bang", "hdh_eevdf", 2, ("Chia CPU theo trọng số", "Share the CPU by weight"),
    ("Mỗi việc có trọng số w và thời gian ảo ban đầu bằng 0. Ở mỗi nhịp, việc có thời gian ảo nhỏ nhất được chạy (bằng nhau thì số thứ tự nhỏ), và thời gian ảo của nó tăng thêm 1/w. In số nhịp mỗi việc nhận được sau T nhịp. So sánh phải chính xác, đừng dùng số thực.",
     "Each job has a weight w and a virtual time starting at 0. At every tick the job with the smallest virtual time runs (ties: smaller index) and its virtual time grows by 1/w. Print how many ticks each job gets after T ticks. Compare exactly; do not use floating point."),
    ("Dòng đầu là n và T (T ≤ 10000). Dòng hai là n trọng số.", "Line 1: n and T (T ≤ 10000). Line 2: the n weights."), ("n số trên một dòng.", "n numbers on one line."),
    (("Thời gian ảo của việc i là c[i] / w[i], với c[i] là số nhịp đã chạy.", "The virtual time of job i is c[i] / w[i], where c[i] is its tick count."), ("So a/b < c/d bằng cách nhân chéo: a·d < c·b.", "Compare a/b < c/d by cross-multiplying: a·d < c·b.")),
    lambda r: (lambda n: f"{n} {r.randint(5, 200)}\n{_so(r, n, 1, 9)}")(r.randint(2, 5)), '''
n, T = map(int, input().split())
w = list(map(int, input().split()))
c = [0] * n
for _ in range(T):
    tot = 0
    for i in range(1, n):
        if c[i] * w[tot] < c[tot] * w[i]:
            tot = i
    c[tot] += 1
print(*c)
''', mau="3 12\n1 2 3")


def _trang(r):
    muc = r.sample([(a, b) for a in (0, 1, 768) for b in (0, 1, 2, 1023)], 5)
    dc = [f"{(a << 22 | b << 12 | r.randrange(4096)):08X}" for a, b in r.sample(muc, 3) + [(r.choice([0, 5]), r.randrange(1024))]]
    return f"{len(muc)}\n" + "\n".join(f"{a} {b} {r.randrange(1, 4096)}" for a, b in muc) + "\n" + " ".join(dc)


_it("os_dich_trang", "hdh_bang_trang", 2, ("Dịch địa chỉ qua bảng trang hai cấp", "Translate addresses with a two-level page table"),
    ("Địa chỉ 32 bit gồm 10 bit chỉ số cấp 1, 10 bit chỉ số cấp 2 và 12 bit độ lệch. Cho các dòng của bảng trang, hãy dịch từng địa chỉ ảo.", "A 32-bit address has a 10-bit level 1 index, a 10-bit level 2 index and a 12-bit offset. Given the page table entries, translate each virtual address."),
    ("Dòng đầu là n. n dòng sau: chỉ số cấp 1, chỉ số cấp 2, số khung (hệ 10). Dòng cuối là các địa chỉ ảo dạng hex 8 chữ số.", "Line 1: n. Then n lines: level 1 index, level 2 index, frame number (decimal). Last line: virtual addresses as 8 hex digits."),
    ("Mỗi địa chỉ một dòng: địa chỉ thật dạng hex 8 chữ số in hoa, hoặc LOI TRANG.", "One line per address: the physical address as 8 uppercase hex digits, or LOI TRANG (page fault)."),
    (("Dùng dịch bit: v >> 22, (v >> 12) & 1023, v & 4095.", "Use shifts: v >> 22, (v >> 12) & 1023, v & 4095."), ("Địa chỉ thật = khung << 12 | độ lệch.", "Physical address = frame << 12 | offset.")),
    _trang, '''
bang = {}
for _ in range(int(input())):
    a, b, khung = map(int, input().split())
    bang[a, b] = khung
for x in input().split():
    v = int(x, 16)
    khung = bang.get((v >> 22, v >> 12 & 1023))
    print("LOI TRANG" if khung is None else f"{khung << 12 | v & 4095:08X}")
''')

_it("os_dong_ho", "hdh_thay_trang", 2, ("Thay trang bằng đồng hồ", "Page replacement with a clock"),
    ("Bộ nhớ có k khung, ban đầu trống và được điền lần lượt từ khung 0. Mỗi trang có một bit: bằng 1 mỗi khi trang được dùng (kể cả lúc mới nạp). Khi cần thay, kim đang ở một khung: nếu bit là 1 thì xoá về 0 và đi tiếp, nếu là 0 thì thay trang đó rồi kim bước sang khung kế. Kim bắt đầu ở khung 0. In số lỗi trang và nội dung các khung lúc cuối.",
     "Memory has k frames, empty at first and filled from frame 0. Each page has a bit that becomes 1 whenever the page is used (including when it is loaded). To replace a page, look at the frame under the hand: if its bit is 1, clear it and move on; if 0, replace that page and move the hand to the next frame. The hand starts at frame 0. Print the number of page faults and the final contents of the frames."),
    ("Dòng đầu là k. Dòng hai là dãy trang.", "Line 1: k. Line 2: the page references."), ("Dòng đầu là số lỗi, dòng hai là các khung từ khung 0.", "Line 1: number of faults. Line 2: the frames from frame 0."),
    (("Lần nạp vào khung trống không làm kim di chuyển.", "Loading into an empty frame does not move the hand."), ("Kim đi vòng bằng phép chia lấy dư: (kim + 1) % k.", "Move the hand round with a remainder: (hand + 1) % k.")),
    lambda r: f"{r.randint(2, 4)}\n{_so(r, r.randint(6, 16), 1, 6)}", '''
k = int(input())
khung, bit, kim, loi = [], {}, 0, 0
for t in input().split():
    if t not in khung:
        loi += 1
        if len(khung) < k:
            khung.append(t)
        else:
            while bit[khung[kim]]:
                bit[khung[kim]] = 0
                kim = (kim + 1) % k
            khung[kim] = t
            kim = (kim + 1) % k
    bit[t] = 1
print(loi)
print(*khung)
''', mau="3\n1 2 3 4 1 2 5 1 2 3 4 5")


def _cap(r):
    ra, dang = [], []
    for i in range(r.randint(5, 12)):
        if dang and r.random() < .4:
            ra.append(f"free {dang.pop(r.randrange(len(dang)))}")
        else:
            ra.append(f"malloc {i} {r.randint(5, 40)}")
            dang.append(i)
    return f"100 {len(ra)}\n" + "\n".join(ra)


_it("os_malloc", "hdh_cap_phat", 3, ("Tự viết malloc theo first fit", "Write your own first-fit malloc"),
    ("Vùng nhớ có N byte. malloc id cỡ lấy vùng trống đầu tiên đủ lớn và cắt phần đầu; free id trả lại, các vùng trống liền nhau phải gộp. free một id chưa được cấp thì bỏ qua. Với mỗi malloc in địa chỉ bắt đầu, hoặc -1. Dòng cuối in cỡ vùng trống lớn nhất.",
     "The heap has N bytes. malloc id size takes the first free region large enough and cuts from its start; free id returns it, and adjacent free regions must merge. Ignore free for an id that was never allocated. Print the start address for each malloc, or -1. On the last line print the size of the largest free region."),
    ("Dòng đầu là N và số lệnh. Mỗi dòng sau là một lệnh.", "Line 1: N and the number of commands. Then one command per line."), ("Mỗi malloc một dòng, rồi một dòng cuối.", "One line per malloc, then a final line."),
    (("Giữ danh sách vùng trống (đầu, cỡ) xếp theo địa chỉ.", "Keep the free regions (start, size) sorted by address."), ("Sau khi free, đi một lượt qua danh sách và gộp vùng nào có đầu bằng cuối của vùng trước.", "After free, walk the list once and merge a region whose start equals the end of the previous one.")),
    _cap, '''
N, m = map(int, input().split())
trong, dung = [(0, N)], {}
for _ in range(m):
    lenh, id, *co = input().split()
    if lenh == "malloc":
        n = int(co[0])
        for i, (a, c) in enumerate(trong):
            if c >= n:
                trong[i:i + 1] = [(a + n, c - n)] if c > n else []
                dung[id] = a, n
                print(a)
                break
        else:
            print(-1)
    elif id in dung:
        moi = []
        for a, c in sorted(trong + [dung.pop(id)]):
            if moi and sum(moi[-1]) == a:
                moi[-1] = moi[-1][0], moi[-1][1] + c
            else:
                moi.append((a, c))
        trong = moi
print(max((c for _, c in trong), default=0))
''')

_it("os_tranh_chap", "hdh_tranh_chap", 2, ("Kết quả của một cách xen kẽ", "The result of one interleaving"),
    ("n luồng cùng chạy x = x + v[i] không khoá. Mỗi luồng có ba bước: đọc x vào thanh ghi riêng, cộng v[i] vào thanh ghi, ghi thanh ghi vào x. x ban đầu bằng 0. Cho thứ tự luồng chạy từng bước, in giá trị cuối của x và tổng đúng nếu có khoá.",
     "n threads all run x = x + v[i] without a lock. Each has three steps: load x into its own register, add v[i] to the register, store the register in x. x starts at 0. Given which thread runs at each step, print the final x and the correct sum with a lock."),
    ("Dòng đầu là các v[i]. Dòng hai là thứ tự luồng (đánh số từ 1), mỗi luồng xuất hiện đúng 3 lần.", "Line 1: the values v[i]. Line 2: the thread order (numbered from 1); each thread appears exactly 3 times."), ("Hai số trên một dòng.", "Two numbers on one line."),
    (("Nhớ cho mỗi luồng nó đang ở bước mấy và thanh ghi của nó.", "For each thread remember its current step and its register."), ("Lần xuất hiện thứ nhất là đọc, thứ hai là cộng, thứ ba là ghi.", "The first appearance is the load, the second the add, the third the store.")),
    lambda r: (lambda n: f"{_so(r, n, 1, 9)}\n" + " ".join(map(str, r.sample([i for i in range(1, n + 1) for _ in "123"], 3 * n))))(r.randint(2, 4)), '''
v = list(map(int, input().split()))
x, buoc, thanh_ghi = 0, [0] * len(v), [0] * len(v)
for t in map(int, input().split()):
    t -= 1
    if buoc[t] == 0:
        thanh_ghi[t] = x
    elif buoc[t] == 1:
        thanh_ghi[t] += v[t]
    else:
        x = thanh_ghi[t]
    buoc[t] += 1
print(x, sum(v))
''', mau="5 7\n1 1 2 2 2 1")

_it("os_bo_dem", "hdh_semaphore", 1, ("Bộ đệm có giới hạn", "The bounded buffer"),
    ("Bộ đệm có k ô. Lần lượt có các yêu cầu P (đặt một món) và C (lấy một món). Yêu cầu chưa làm được thì ngủ, và được đánh thức ngay khi làm được. In số luồng P và C còn đang ngủ sau yêu cầu cuối, rồi số món còn trong bộ đệm.",
     "A buffer has k slots. Requests come in turn: P puts an item, C takes one. A request that cannot proceed sleeps and wakes as soon as it can. Print how many P and C are still asleep after the last request, then the number of items in the buffer."),
    ("Dòng đầu là k. Dòng hai là chuỗi chữ P và C.", "Line 1: k. Line 2: a string of P and C."), ("Ba số trên một dòng.", "Three numbers on one line."),
    (("P và C không bao giờ cùng ngủ một lúc.", "P and C are never asleep at the same time."), ("Chỉ cần một con số: số P trừ số C, tính cả những yêu cầu đang ngủ.", "One number is enough: P count minus C count, including sleeping requests.")),
    lambda r: f"{r.randint(1, 4)}\n" + "".join(r.choice(r.choice(["PC", "PPC", "PCC"])) for _ in range(r.randint(3, 25))), '''
k = int(input())
hieu = sum(1 if c == "P" else -1 for c in input())
print(max(0, hieu - k), max(0, -hieu), min(k, max(0, hieu)))
''', mau="2\nCPPPPCC", them_vao=["1\nPPP", "3\nCCP"])


def _cho(r):
    n = r.randint(3, 7)
    return f"{n}\n" + " ".join(str(r.choice([0] + [x for x in range(1, n + 1) if x != i])) if r.random() < .8 else "0" for i in range(1, n + 1))


_it("os_be_tac", "hdh_be_tac", 2, ("Tìm vòng chờ", "Find the waiting circle"),
    ("Tiến trình i đang chờ khoá do tiến trình w[i] giữ; w[i] = 0 nghĩa là nó không chờ ai. Tiến trình nằm trên một vòng chờ thì không bao giờ chạy tiếp được. In số hiệu các tiến trình nằm trên vòng, tăng dần, hoặc KHONG nếu không có bế tắc.",
     "Process i waits for a lock held by process w[i]; w[i] = 0 means it waits for nobody. A process on a waiting circle can never continue. Print the ids of the processes on a circle in increasing order, or KHONG if there is no deadlock."),
    ("Dòng đầu là n. Dòng hai là n số w[i].", "Line 1: n. Line 2: the n numbers w[i]."), ("Các số hiệu trên một dòng, hoặc KHONG.", "The ids on one line, or KHONG."),
    (("Mỗi tiến trình chỉ chờ một tiến trình khác, nên cứ đi theo w từ i; quay lại đúng i thì i nằm trên vòng.", "Each process waits for only one other, so follow w from i; if you return to i, then i is on a circle."), ("Không cần đi quá n bước.", "You never need more than n steps.")),
    _cho, '''
n = int(input())
w = [0] + list(map(int, input().split()))
vong = []
for i in range(1, n + 1):
    x = w[i]
    for _ in range(n):
        if x in (0, i):
            break
        x = w[x]
    if x == i:
        vong.append(i)
print(*vong or ["KHONG"])
''', mau="5\n2 3 1 1 0")

_it("os_thang_may", "hdh_dia", 1, ("Đầu đọc đi như thang máy", "The head moves like an elevator"),
    ("Đầu đọc ở rãnh h và đang đi lên. Theo cách LOOK, nó phục vụ các rãnh từ h trở lên theo thứ tự tăng, rồi quay lại phục vụ phần còn lại theo thứ tự giảm, không đi tới mép đĩa. In thứ tự phục vụ và tổng quãng đường.",
     "The head is at track h, moving up. With LOOK it serves the tracks from h upwards in increasing order, then turns back and serves the rest in decreasing order, without going to the edge. Print the order of service and the total distance."),
    ("Dòng đầu là h. Dòng hai là các rãnh cần đọc.", "Line 1: h. Line 2: the requested tracks."), ("Dòng đầu là thứ tự phục vụ, dòng hai là tổng quãng đường.", "Line 1: the order of service. Line 2: the total distance."),
    (("Chia yêu cầu thành hai phần: ≥ h và < h.", "Split the requests in two: ≥ h and < h."), ("Quãng đường là tổng trị tuyệt đối của hiệu hai rãnh liên tiếp, bắt đầu từ h.", "The distance is the sum of absolute differences of consecutive tracks, starting from h.")),
    lambda r: f"{r.randint(20, 180)}\n" + " ".join(map(str, r.sample(range(200), r.randint(3, 8)))), '''
h = int(input())
yc = list(map(int, input().split()))
thu_tu = sorted(x for x in yc if x >= h) + sorted((x for x in yc if x < h), reverse=True)
print(*thu_tu)
print(sum(abs(a - b) for a, b in zip([h] + thu_tu, thu_tu)))
''', mau="53\n98 183 37 122 14 124 65 67")

_it("os_inode", "hdh_inode", 2, ("Khối dữ liệu nằm sau mấy con trỏ?", "How many pointers to the data block?"),
    ("inode có 12 con trỏ trực tiếp, một con trỏ gián tiếp một cấp, một hai cấp và một ba cấp. Mỗi khối B byte, mỗi con trỏ 4 byte. Với mỗi vị trí (tính bằng byte) trong tệp, in số khối con trỏ phải đọc trước khi tới khối dữ liệu, hoặc -1 nếu vượt cỡ tệp tối đa.",
     "An inode has 12 direct pointers, one single, one double and one triple indirect pointer. A block is B bytes and a pointer is 4 bytes. For each byte position in the file, print how many pointer blocks must be read before the data block, or -1 beyond the largest file."),
    ("Dòng đầu là B. Dòng hai là các vị trí.", "Line 1: B. Line 2: the positions."), ("Mỗi vị trí một số, trên một dòng.", "One number per position, on one line."),
    (("Đổi vị trí ra số thứ tự khối bằng phép chia nguyên.", "Turn the position into a block number with integer division."), ("Một khối con trỏ chứa B / 4 con trỏ. Trừ dần sức chứa của từng cấp.", "A pointer block holds B / 4 pointers. Subtract the capacity of each level in turn.")),
    lambda r: (lambda B: f"{B}\n" + " ".join(str(r.randrange(B * x)) for x in (12, 12 + B // 4, 2 * (B // 4) ** 2, 2 * (B // 4) ** 3)))(r.choice([512, 1024, 4096])), '''
B = int(input())
P, ra = B // 4, []
for x in map(int, input().split()):
    khoi = x // B
    for cap, suc in enumerate((12, P, P ** 2, P ** 3)):
        if khoi < suc:
            ra.append(cap)
            break
        khoi -= suc
    else:
        ra.append(-1)
print(*ra)
''', mau="4096\n0 49152 5000000 5000000000 99999999999999", them_vao=["512\n6143 6144 71679 71680"])
