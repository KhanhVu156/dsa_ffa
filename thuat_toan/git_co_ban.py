"""
GIT [GD: gitdatamodel; GM: tài liệu các lệnh trên git-scm.com; PO: Pro Git, bản 2]

Mọi kho ở đây là dữ liệu trong bộ nhớ, không đọc hay ghi kho thật. Riêng mã băm của đối tượng tính đúng như Git.
"""

import hashlib
import re
import shlex

from ._chung import so_nguyen
from .dich import mau, them, them_nhieu
from .hacking import _cac_dong, _cot


# ==============================================================================
# DỮ LIỆU CỦA GIT
# ==============================================================================

def ma_doi_tuong(loai, du_lieu):
    """Tên của một đối tượng là SHA-1 của loại, độ dài và nội dung."""
    dau = f"{loai} {len(du_lieu)}".encode() + b"\0"
    return hashlib.sha1(dau + du_lieu).hexdigest()


def ghi_cay(tep, kho):
    """tep: {đường dẫn: nội dung}. Ghi blob và tree vào kho, trả về mã của tree gốc."""
    muc = {}
    for duong, nd in tep.items():
        ten, _, con = duong.partition("/")
        if con:
            muc.setdefault(ten, {})[con] = nd     # thư mục con là một tree khác
        else:
            muc[ten] = nd
    than = b""
    for ten in sorted(muc, key=lambda t: t + "/" * isinstance(muc[t], dict)):
        if isinstance(muc[ten], dict):
            kieu, ma = "40000", ghi_cay(muc[ten], kho)
        else:
            nd = muc[ten].encode()
            kieu, ma = "100644", ma_doi_tuong("blob", nd)
            kho[ma] = ("blob", ten)
        than += f"{kieu} {ten}".encode() + b"\0" + bytes.fromhex(ma)
    ma = ma_doi_tuong("tree", than)
    kho[ma] = ("tree", " ".join(sorted(muc)))
    return ma


def ghi_commit(cay, cha, nguoi, tin, kho):
    dong = [f"tree {cay}"] + [f"parent {c}" for c in cha] + [f"author {nguoi}", f"committer {nguoi}", "", tin, ""]
    ma = ma_doi_tuong("commit", "\n".join(dong).encode())
    kho[ma] = ("commit", tin)
    return ma


def ba_vung(cac_lenh):
    """Ba nơi giữ tệp: thư mục làm việc, vùng chờ (index) và commit mà HEAD trỏ tới. Trả về trạng thái sau từng lệnh."""
    lam_viec, cho, lich_su, kq = {}, {}, [{}], []
    for lenh, *doi_so in cac_lenh:
        if lenh == "ghi":
            lam_viec[doi_so[0]] = doi_so[1]
        elif lenh == "add":
            cho[doi_so[0]] = lam_viec[doi_so[0]]
        elif lenh == "commit":
            lich_su.append(dict(cho))
        elif lenh == "restore":
            lam_viec[doi_so[0]] = cho[doi_so[0]]
        elif lenh == "reset":
            kieu, lui = doi_so
            lich_su = lich_su[:len(lich_su) - lui]            # cả ba kiểu đều dời HEAD
            if kieu != "--soft":
                cho = dict(lich_su[-1])
            if kieu == "--hard":
                lam_viec = dict(lich_su[-1])
        kq.append((dict(lam_viec), dict(cho), dict(lich_su[-1])))
    return kq


# ==============================================================================
# LỊCH SỬ LÀ MỘT ĐỒ THỊ
# ==============================================================================

def to_tien(cha, c):
    """c và mọi commit đi ngược theo cha mà tới được."""
    thay, cho = set(), [c]
    while cho:
        u = cho.pop()
        if u not in thay:
            thay.add(u)
            cho += cha[u]
    return thay


def goc_chung(cha, a, b):
    """Tổ tiên chung gần nhất: tổ tiên chung không phải là tổ tiên của một tổ tiên chung khác."""
    chung = to_tien(cha, a) & to_tien(cha, b)
    xa = set()
    for c in chung:
        for p in cha[c]:
            xa |= to_tien(cha, p)
    return sorted(chung - xa)


def rebase(cha, nhanh, moi):
    """Chép các commit chỉ có ở nhanh lên trên moi. Trả về (đồ thị mới, đỉnh nhánh mới, các commit bị chép)."""
    chi_nhanh = to_tien(cha, nhanh) - to_tien(cha, moi)
    chep = [c for c in cha if c in chi_nhanh and len(cha[c]) < 2]     # cha liệt kê từ cũ tới mới; bỏ commit gộp
    cha = dict(cha)
    dinh = moi
    for c in chep:
        cha[c + "'"] = [dinh]                     # cha khác thì mã băm khác: đây là commit mới
        dinh = c + "'"
    return cha, dinh, chep


def bisect(cha, tot, xau, la_xau):
    """Tìm commit hỏng đầu tiên. Mỗi lần thử commit chia đôi số nghi can đều nhất."""
    nghi = to_tien(cha, xau) - to_tien(cha, tot)
    thu = []
    while len(nghi) > 1:
        nang = {c: len(to_tien(cha, c) & nghi) for c in nghi}
        giua = max(sorted(nghi), key=lambda c: min(nang[c], len(nghi) - nang[c]))
        hong = la_xau(giua)
        thu.append((giua, hong, len(nghi)))
        nghi = nghi & to_tien(cha, giua) if hong else nghi - to_tien(cha, giua)
    return nghi.pop(), thu


def con_dung(cha, nhanh, nhat_ky):
    """Commit còn giữ lại khi dọn kho: tới được từ một nhánh hoặc từ reflog."""
    giu = set()
    for c in [*nhanh.values(), *nhat_ky]:
        giu |= to_tien(cha, c)
    return giu


def day_len(cha, may_chu, cua_toi, da_biet, kieu):
    """may_chu: đỉnh nhánh trên máy chủ. da_biet: đỉnh ta thấy ở lần fetch gần nhất. Trả về (nhận không, lý do)."""
    if may_chu in to_tien(cha, cua_toi):
        return True, "fast-forward"
    if kieu == "--force":
        return True, "ghi đè"
    if kieu == "--force-with-lease" and may_chu == da_biet:
        return True, "ghi đè"
    return False, "máy chủ có commit bạn chưa có"


# ==============================================================================
# SO SÁNH VÀ TRỘN
# ==============================================================================

def dem_sua(a, b):
    """Myers: ít thao tác thêm, bớt dòng nhất để biến a thành b. Trả về [(dấu, dòng)]."""
    xa, vet = {1: 0}, []
    for d in range(len(a) + len(b) + 1):          # d: số thao tác đã dùng
        vet.append(dict(xa))
        for k in range(-d, d + 1, 2):             # k = x − y: đường chéo
            xuong = k == -d or (k != d and xa[k - 1] < xa[k + 1])
            x = xa[k + 1] if xuong else xa[k - 1] + 1
            while x < len(a) and x - k < len(b) and a[x] == b[x - k]:
                x += 1                            # dòng giống nhau: đi chéo không tốn gì
            xa[k] = x
            if x >= len(a) and x - k >= len(b):
                return lan_nguoc(a, b, vet)


def lan_nguoc(a, b, vet):
    x, y, kq = len(a), len(b), []
    for d in range(len(vet) - 1, -1, -1):
        xa, k = vet[d], x - y
        xuong = k == -d or (k != d and xa[k - 1] < xa[k + 1])
        x0 = xa[k + 1] if xuong else xa[k - 1]
        y0 = x0 - (k + 1 if xuong else k - 1)
        while x > max(x0, 0) and y > max(y0, 0) and a[x - 1] == b[y - 1]:
            x, y = x - 1, y - 1
            kq.append((" ", a[x]))
        if d:
            kq.append(("+", b[y0]) if xuong else ("-", a[x0]))
            x, y = x0, y0
    return kq[::-1]


def cho_khop(a, b):
    """{dòng của a: dòng giống nó trong b}, lấy từ kết quả so sánh."""
    khop, i, j = {}, 0, 0
    for dau, _ in dem_sua(a, b):
        if dau == " ":
            khop[i] = j
        i += dau != "+"
        j += dau != "-"
    return khop


def tron_ba_ban(goc, ta, ho):
    """Trộn ba bản: chỗ nào chỉ một bên sửa thì lấy bên đó, hai bên sửa khác nhau thì báo xung đột."""
    khop_ta, khop_ho = cho_khop(goc, ta), cho_khop(goc, ho)
    kq, xung_dot = [], 0
    g = t = h = 0
    for i in range(len(goc) + 1):
        if i < len(goc) and not (i in khop_ta and i in khop_ho):
            continue                              # dòng này có bên đã sửa
        dt, dh = (khop_ta[i], khop_ho[i]) if i < len(goc) else (len(ta), len(ho))
        cu, cua_ta, cua_ho = goc[g:i], ta[t:dt], ho[h:dh]
        if cua_ta == cu or cua_ta == cua_ho:
            kq += cua_ho
        elif cua_ho == cu:
            kq += cua_ta
        else:
            kq += ["<<<<<<< HEAD", *cua_ta, "=======", *cua_ho, ">>>>>>> ho"]
            xung_dot += 1
        kq += goc[i:i + 1]
        g, t, h = i + 1, dt + 1, dh + 1
    return kq, xung_dot


# ==============================================================================
# KHO GIẢ LẬP NHẬN LỆNH GIT
# ==============================================================================

class LoiGit(Exception):
    pass


class Kho:
    """Kho Git rút gọn. Lệnh phụ 'lam X' tạo tệp X.txt rồi commit với lời nhắn X, để dựng lịch sử cho nhanh."""

    def __init__(self):
        self.cha, self.tin, self.anh = {}, {}, {}
        self.nhanh, self.head = {"main": None}, "main"
        self.nhat_ky, self.cho, self.tep = [], {}, {}

    def dinh(self):
        return self.nhanh[self.head] if self.head in self.nhanh else self.head

    def tro(self, ten):
        m = re.fullmatch(r"(.+?)((?:~\d*|\^)*)", ten)
        c = m[1]
        if n := re.fullmatch(r"HEAD@\{(\d+)\}", c):
            c = self.nhat_ky[-1 - int(n[1])] if int(n[1]) < len(self.nhat_ky) else None
        elif c in ("HEAD", "@"):
            c = self.dinh()
        else:
            c = self.nhanh.get(c, c)
        for lui in re.findall(r"~\d*|\^", m[2]):
            for _ in range(int(lui[1:] or 1)):
                c = self.cha[c][0] if self.cha.get(c) else None
        if c not in self.cha:
            raise LoiGit(f"fatal: {ten}: unknown revision")
        return c

    def to_tien(self, c):
        thay, cho = set(), [c]
        while cho:
            u = cho.pop()
            if u is not None and u not in thay:
                thay.add(u)
                cho += self.cha[u]
        return thay

    def dat(self, c):
        if self.head in self.nhanh:
            self.nhanh[self.head] = c
        else:
            self.head = c
        self.nhat_ky.append(c)

    def tao(self, tin, cha, anh):
        c = f"c{len(self.cha) + 1}"
        self.cha[c], self.tin[c], self.anh[c] = [p for p in cha if p], tin, dict(anh)
        self.dat(c)

    def lay(self, c):
        self.cho, self.tep = dict(self.anh.get(c, {})), dict(self.anh.get(c, {}))

    def sach(self):
        cu = self.anh.get(self.dinh(), {})
        if self.cho != cu or any(self.tep.get(t) != nd for t, nd in cu.items()):
            raise LoiGit("error: commit or restore your changes first")

    def ap(self, goc, ho, tin, cha):
        """Trộn ba bản theo từng tệp vào commit hiện tại."""
        goc, ta, ho = self.anh.get(goc, {}), self.anh.get(self.dinh(), {}), self.anh.get(ho, {})
        moi = {}
        for t in sorted({*goc, *ta, *ho}):
            g, a, h = goc.get(t), ta.get(t), ho.get(t)
            if a != g and h != g and a != h:
                raise LoiGit(f"CONFLICT: {t}")
            nd = h if a == g else a
            if nd is not None:
                moi[t] = nd
        self.tao(tin, cha, moi)
        self.lay(self.dinh())

    def chay(self, dong):
        o = shlex.split(dong, comments=True)
        if not o:
            return
        if o[0] == "lam" and len(o) == 2:
            for d in (f"echo {o[1]} > {o[1]}.txt", "git add .", f"git commit -m {o[1]}"):
                self.chay(d)
        elif o[0] == "echo" and len(o) >= 4 and o[-2] == ">":
            self.tep[o[-1]] = " ".join(o[1:-2])
        elif o[0] == "rm" and len(o) == 2 and o[1] in self.tep:
            del self.tep[o[1]]
        elif o[0] == "git" and len(o) > 1 and hasattr(self, "_" + o[1].replace("-", "_")):
            getattr(self, "_" + o[1].replace("-", "_"))(*o[2:])
        else:
            raise LoiGit(f"unknown command: {dong}")

    def _add(self, *ten):
        for t in ten:
            if t in (".", "-A"):
                self.cho = dict(self.tep)
            elif t in self.tep:
                self.cho[t] = self.tep[t]
            elif self.cho.pop(t, None) is None:
                raise LoiGit(f"fatal: pathspec '{t}' did not match any files")

    def _commit(self, *o):
        c = self.dinh()
        tin = o[o.index("-m") + 1] if "-m" in o[:-1] else self.tin[c] if "--amend" in o and c else None
        if tin is None:
            raise LoiGit("error: use git commit -m MESSAGE")
        if "--amend" in o and c:
            self.tao(tin, self.cha[c], self.cho)
        elif self.cho == self.anh.get(c, {}) and "--allow-empty" not in o:
            raise LoiGit("nothing to commit")
        else:
            self.tao(tin, [c], self.cho)

    def _branch(self, *o):
        if o[:1] in (("-d",), ("-D",)) and len(o) == 2:
            if o[1] == self.head or o[1] not in self.nhanh:
                raise LoiGit(f"error: cannot delete branch '{o[1]}'")
            if o[0] == "-d" and self.nhanh[o[1]] not in self.to_tien(self.dinh()):
                raise LoiGit(f"error: the branch '{o[1]}' is not fully merged")
            del self.nhanh[o[1]]
        elif o[:1] == ("-f",) and len(o) in (2, 3) and o[1] != self.head:
            self.nhanh[o[1]] = self.tro(o[2] if len(o) > 2 else "HEAD")
        elif len(o) in (1, 2) and o[0][0] != "-" and o[0] not in self.nhanh:
            self.nhanh[o[0]] = self.tro(o[1] if len(o) > 1 else "HEAD")
        else:
            raise LoiGit("error: git branch " + " ".join(o))

    def _switch(self, *o):
        if o[:1] == ("-c",) and len(o) in (2, 3):
            self._branch(*o[1:])
            o = o[1:2] if len(o) == 2 else self.sach() or o[1:2]
        elif len(o) == 1 and o[0] in self.nhanh:
            self.sach()
        elif o[:1] == ("--detach",) and len(o) == 2:
            self.sach()
            o = (self.tro(o[1]),)
        else:
            raise LoiGit("fatal: invalid reference: " + " ".join(o))
        cu, self.head = self.dinh(), o[0]
        self.nhat_ky.append(self.dinh())
        if cu != self.dinh():
            self.lay(self.dinh())

    def _checkout(self, *o):                      # tên cũ của switch
        self._switch(*(("-c", *o[1:]) if o[:1] == ("-b",) else o))

    def _status(self, *o):                        # các lệnh chỉ để xem, không đổi gì trong kho
        pass

    _log = _reflog = _diff = _show = _status

    def _merge(self, *o):
        ho = self.tro(o[-1])
        ta = self.dinh()
        self.sach()
        if ho in self.to_tien(ta):
            return
        if ta in self.to_tien(ho) and "--no-ff" not in o:         # fast-forward: chỉ dời nhánh, không tạo commit
            self.dat(ho)
            self.lay(ho)
            return
        chung = self.to_tien(ta) & self.to_tien(ho)
        gan = max(chung, key=lambda c: len(self.to_tien(c)), default=None)
        self.ap(gan, ho, f"Merge branch '{o[-1]}'", [ta, ho])

    def _rebase(self, *o):
        moi, ta = self.tro(o[-1]), self.dinh()
        self.sach()
        chep = sorted(self.to_tien(ta) - self.to_tien(moi), key=lambda c: int(c[1:]))
        if moi in self.to_tien(ta) and all(len(self.cha[c]) < 2 for c in chep):
            return                                                # đã nằm trên moi rồi
        self.dat(moi)
        for c in chep:
            if len(self.cha[c]) < 2:
                self.ap(self.cha[c][0] if self.cha[c] else None, c, self.tin[c], [self.dinh()])
        self.lay(self.dinh())

    def _cherry_pick(self, *o):
        self.sach()
        for c in map(self.tro, o):
            self.ap(self.cha[c][0] if self.cha[c] else None, c, self.tin[c], [self.dinh()])

    def _revert(self, *o):
        self.sach()
        for c in [self.tro(x) for x in o if x != "--no-edit"]:
            self.ap(c, self.cha[c][0] if self.cha[c] else None, f'Revert "{self.tin[c]}"', [self.dinh()])

    def _reset(self, *o):
        kieu = o[0] if o and o[0] in ("--soft", "--mixed", "--hard") else "--mixed"
        con = [x for x in o if x != kieu]
        if len(con) > 1:
            raise LoiGit("fatal: git reset [--soft | --mixed | --hard] <commit>")
        c = self.tro(con[0] if con else "HEAD")
        self.dat(c)
        if kieu != "--soft":
            self.cho = dict(self.anh[c])
        if kieu == "--hard":
            self.tep = dict(self.anh[c])

    def _restore(self, *o):
        nguon, dich_den = (self.anh.get(self.dinh(), {}), self.cho) if "--staged" in o else (self.cho, self.tep)
        for t in o:
            if t == "--staged":
                continue
            if t in nguon:
                dich_den[t] = nguon[t]
            elif dich_den.pop(t, None) is None:
                raise LoiGit(f"error: pathspec '{t}' did not match any files")

    def tom_tat(self):
        """Nhánh, đồ thị theo lời nhắn, và các tệp: đủ để so hai kho mà không phụ thuộc mã commit."""
        ten = lambda c: self.tin[c].replace(" ", "_") if c else "-"
        con = set().union(*(self.to_tien(c) for c in [*self.nhanh.values(), self.dinh()]))
        ra = [f"HEAD {self.head if self.head in self.nhanh else ten(self.head)}"]
        ra += [f"branch {n} {ten(c)}" for n, c in sorted(self.nhanh.items())]
        ra += [f"files {n} {' '.join(sorted(self.anh.get(c, {}))) or '-'}" for n, c in sorted(self.nhanh.items())]
        ra += sorted(f"commit {ten(c)} <- {' '.join(map(ten, self.cha[c])) or '-'}" for c in con)
        cu = self.anh.get(self.dinh(), {})
        ra.append("staged " + (" ".join(sorted(t for t in {*cu, *self.cho} if cu.get(t) != self.cho.get(t))) or "-"))
        ra.append("modified " + (" ".join(sorted(t for t in {*self.cho, *self.tep} if self.cho.get(t) != self.tep.get(t))) or "-"))
        return ra


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

def _bang(cot, hang):
    return {"cot": cot, "hang": [list(h) for h in hang]}


def _doc_cha(p, ten, mac_dinh):
    """Mỗi dòng: commit rồi các cha của nó; cha phải đứng trước."""
    cha = {}
    for d in _cac_dong(p, ten, mac_dinh, so_dong=30):
        c, *ps = d.split()
        if c in cha or len(ps) > 2 or any(x not in cha for x in ps):
            raise ValueError(f"Dòng '{d}': mỗi commit khai báo một lần, sau các cha của nó, tối đa 2 cha.")
        cha[c] = ps
    if not cha:
        raise ValueError("Cần ít nhất một commit.")
    return cha


def _commit(cha, ten):
    if ten not in cha:
        raise ValueError(f"Không có commit '{ten}'.")
    return ten


def _chay_doi_tuong(p):
    tep = {}
    for d in _cac_dong(p, "tep", "README.md Xin chao\nsrc/main.py print(1)\nsrc/phu.py print(1)", so_dong=20):
        duong, _, nd = d.partition(" ")
        if not re.fullmatch(r"[\w.-]+(/[\w.-]+){0,4}", duong) or {".", "..", ".git"} & set(duong.split("/")) or any(x.startswith(duong + "/") or duong.startswith(x + "/") for x in tep):
            raise ValueError(f"Đường dẫn '{duong}' không dùng được.")
        tep[duong] = nd + "\n"
    if not tep:
        raise ValueError("Cần ít nhất một tệp.")
    tin, kho = str(p.get("tin", "Commit dau tien")).strip()[:100] or "x", {}
    cay = ghi_cay(tep, kho)
    c = ghi_commit(cay, [], "An <an@example.com> 1767225600 +0700", tin, kho)
    return {"so_luong": len(kho), "cong_thuc": f"Số đối tượng Git lưu cho {len(tep)} tệp và một commit", "ket_qua": [f"commit {c}", f"tree   {cay}"],
            "bang": _bang(["SHA-1", "Loại", "Tên hoặc nội dung"], [(m, *v) for m, v in kho.items()]), "ghi_chu": "Hai tệp giống hệt nội dung dùng chung một blob, nên số blob có thể ít hơn số tệp."}


_BV = "echo mot > a.txt\ngit add a.txt\ngit commit\necho hai > a.txt\ngit add a.txt\necho ba > a.txt\ngit commit\ngit reset --soft HEAD~1\ngit reset --mixed HEAD~0"


def _chay_ba_vung(p):
    lenh, co, cho, so = [], set(), set(), 0
    for d in _cac_dong(p, "lenh", _BV, so_dong=25):
        if m := re.fullmatch(r"echo (\w{1,20}) > ([\w.]{1,20})", d):
            lenh.append(("ghi", m[2], m[1]))
            co.add(m[2])
        elif (m := re.fullmatch(r"git add ([\w.]{1,20})", d)) and m[1] in co:
            lenh.append(("add", m[1]))
            cho.add(m[1])
        elif (m := re.fullmatch(r"git restore ([\w.]{1,20})", d)) and m[1] in cho:
            lenh.append(("restore", m[1]))
        elif d == "git commit":
            lenh.append(("commit",))
            so += 1
        elif (m := re.fullmatch(r"git reset (--soft|--mixed|--hard) HEAD~(\d)", d)) and int(m[2]) <= so:
            lenh.append(("reset", m[1], int(m[2])))
            so -= int(m[2])
            if m[1] != "--soft":                  # vùng chờ quay về commit cũ, có thể mất tệp đã add
                cho, co = set(), co if m[1] == "--mixed" else set()
                luu = ba_vung(lenh)[-1]
                cho, co = set(luu[1]), set(luu[0])
        else:
            raise ValueError(f"Lệnh '{d}' không dùng được ở đây.")
    if not lenh:
        raise ValueError("Cần ít nhất một lệnh.")
    kq = ba_vung(lenh)
    viet = lambda o: " ".join(f"{t}={v}" for t, v in sorted(o.items())) or "∅"
    cuoi = kq[-1]
    return {"so_luong": sum(cuoi[0].get(t) != cuoi[1].get(t) for t in {*cuoi[0], *cuoi[1]}), "cong_thuc": "Số tệp sửa mà chưa git add sau lệnh cuối",
            "bang": _bang(["Lệnh", "Thư mục làm việc", "Vùng chờ", "HEAD"], [(d, *map(viet, k)) for d, k in zip(_cac_dong(p, "lenh", _BV), kq)])}


_LENH = "lam A\nlam B\ngit switch -c tinh-nang\nlam C\ngit switch main\nlam D\ngit merge tinh-nang"


def _chay_kho(p):
    kho, hang = Kho(), []
    for d in _cac_dong(p, "lenh", _LENH, so_dong=30):
        try:
            kho.chay(d)
            c = kho.dinh()
            hang.append((d, kho.head, f"{c} {kho.tin[c]}" if c else "∅", " ".join(f"{n}→{x}" for n, x in kho.nhanh.items() if x)))
        except (LoiGit, ValueError, IndexError, KeyError) as e:
            hang.append((d, kho.head, str(e)[:80], "—"))
    if not hang:
        raise ValueError("Cần ít nhất một lệnh.")
    return {"so_luong": len(kho.cha), "cong_thuc": "Số commit đã tạo", "ket_qua": kho.tom_tat(), "bang": _bang(["Lệnh", "HEAD", "Commit hiện tại", "Các nhánh"], hang)}


_DT = "A\nB A\nC B\nD B\nE D\nF C\nG F D"


def _chay_to_tien(p):
    cha = _doc_cha(p, "cha", _DT)
    a, b = _commit(cha, str(p.get("a", "G")).strip()), _commit(cha, str(p.get("b", "E")).strip())
    ta, tb, goc = to_tien(cha, a), to_tien(cha, b), goc_chung(cha, a, b)
    return {"so_luong": len(ta - tb), "cong_thuc": f"Số commit có ở {a} mà không có ở {b}", "ket_qua": [f"git merge-base --all {a} {b}: {' '.join(goc) or '—'}"],
            "bang": _bang(["Commit", "Cha", f"Từ {a}", f"Từ {b}"], [(c, " ".join(x) or "—", "có" if c in ta else "—", "có" if c in tb else "—") for c, x in cha.items()]),
            "ghi_chu": f"{b} đi trước {a}: {len(tb - ta)} commit."}


def _chay_rebase(p):
    cha = _doc_cha(p, "cha", "A\nB A\nC B\nD C\nE B\nF E")
    n, m = _commit(cha, str(p.get("nhanh", "F")).strip()), _commit(cha, str(p.get("moi", "D")).strip())
    moi, dinh, chep = rebase(cha, n, m)
    return {"so_luong": len(chep), "cong_thuc": "Số commit được chép lại thành commit mới", "ket_qua": [f"{c} → {c}'" for c in chep] or ["—"],
            "bang": _bang(["Commit", "Cha"], [(c, " ".join(x) or "—") for c, x in moi.items() if c in to_tien(moi, dinh)]), "ghi_chu": f"Đỉnh nhánh mới: {dinh}"}


def _chay_bisect(p):
    n, h = so_nguyen(p, "n", 20, 2, 40), so_nguyen(p, "hong", 13, 1, 40)
    if h > n:
        raise ValueError("Commit hỏng phải nằm trong lịch sử.")
    cha = {"c00": []} | {f"c{i:02}": [f"c{i - 1:02}"] for i in range(1, n + 1)}
    dau, thu = bisect(cha, "c00", f"c{n:02}", lambda c: int(c[1:]) >= h)
    return {"so_luong": len(thu), "cong_thuc": f"Số lần phải thử trên {n} commit nghi ngờ", "ket_qua": [f"Commit hỏng đầu tiên: {dau}"],
            "bang": _bang(["Thử commit", "Kết quả", "Số nghi can trước khi thử"], [(c, "git bisect bad" if x else "git bisect good", s) for c, x, s in thu])}


def _chay_rac(p):
    cha = _doc_cha(p, "cha", "A\nB A\nC B\nD C\nE B\nF E")
    nhanh = {t: _commit(cha, c) for t, c in (_cot(d, 2, "main D") for d in _cac_dong(p, "nhanh", "main B"))}
    nk = [_commit(cha, c) for c in str(p.get("nhat_ky", "D")).split()[:30]]
    co, khong = con_dung(cha, nhanh, nk), con_dung(cha, nhanh, [])
    return {"so_luong": len(cha) - len(co), "cong_thuc": "Số commit không còn đường nào tới, sẽ bị dọn",
            "bang": _bang(["Commit", "Tới được từ nhánh", "Còn cứu được qua reflog"], [(c, "có" if c in khong else "không", "có" if c in co else "không") for c in cha])}


def _chay_day_len(p):
    cha = _doc_cha(p, "cha", "A\nB A\nC B\nD B")
    mc, toi, biet = (_commit(cha, str(p.get(t, md)).strip()) for t, md in (("may_chu", "C"), ("cua_toi", "D"), ("da_biet", "B")))
    hang = [(f"git push {k}".strip(), "nhận" if ok else "từ chối", ly) for k in ("", "--force-with-lease", "--force") for ok, ly in [day_len(cha, mc, toi, biet, k)]]
    mat = to_tien(cha, mc) - to_tien(cha, toi)
    return {"so_luong": len(mat), "cong_thuc": "Số commit của người khác sẽ mất nếu ghi đè", "bang": _bang(["Lệnh", "Máy chủ", "Lý do"], hang),
            "ghi_chu": f"Bạn đi trước {len(to_tien(cha, toi) - to_tien(cha, mc))} commit, đi sau {len(mat)} commit."}


def _chay_so_sanh(p):
    a, b = (_cac_dong(p, t, md) for t, md in (("a", "trung\nduong\nbot\nmuoi"), ("b", "trung\nbo\nbot\nmuoi\nsua")))
    kq = dem_sua(a, b)
    return {"so_luong": sum(d != " " for d, _ in kq), "cong_thuc": "Số dòng thêm và bớt ít nhất", "ket_qua": [f"{d}{s}" for d, s in kq] or ["∅"]}


def _chay_tron(p):
    g, t, h = (_cac_dong(p, k, md) for k, md in (("goc", "bat bep\nap chao\ndap trung\ntat bep"), ("ta", "bat bep\nap chao\ncho dau\ndap trung\ntat bep"), ("ho", "bat bep nho\nap chao\ndap trung\ntat bep\nrua chao")))
    kq, xd = tron_ba_ban(g, t, h)
    return {"so_luong": xd, "cong_thuc": "Số chỗ xung đột phải tự sửa", "ket_qua": kq or ["∅"]}


them_nhieu(
    ("Số commit đã tạo", "Commits created"), ("Lệnh", "Command"), ("Thư mục làm việc", "Working tree"), ("Vùng chờ", "Index (staging)"), ("Commit hiện tại", "Current commit"), ("Các nhánh", "Branches"), ("Cha", "Parents"),
    ("Số tệp sửa mà chưa git add sau lệnh cuối", "Files changed but not added after the last command"), ("Số commit được chép lại thành commit mới", "Commits copied into new commits"), ("Thử commit", "Commit tested"),
    ("Số nghi can trước khi thử", "Suspects before the test"), ("Số commit không còn đường nào tới, sẽ bị dọn", "Unreachable commits, to be pruned"), ("Tới được từ nhánh", "Reachable from a branch"), ("Còn cứu được qua reflog", "Still reachable with the reflog"),
    ("Số commit của người khác sẽ mất nếu ghi đè", "Other people's commits lost by overwriting"), ("Máy chủ", "Server"), ("Lý do", "Reason"), ("Loại", "Type"), ("Tên hoặc nội dung", "Name or content"),
    ("ghi đè", "overwritten"), ("máy chủ có commit bạn chưa có", "the server has commits you do not have"), ("nhận", "accepted"), ("từ chối", "rejected"),
    ("Số dòng thêm và bớt ít nhất", "Fewest added and removed lines"), ("Số chỗ xung đột phải tự sửa", "Conflicts to resolve by hand"), ("Hai tệp giống hệt nội dung dùng chung một blob, nên số blob có thể ít hơn số tệp.", "Two files with identical content share one blob, so there can be fewer blobs than files."),
    ("Cần ít nhất một commit.", "At least one commit is needed."), ("Cần ít nhất một tệp.", "At least one file is needed."), ("Cần ít nhất một lệnh.", "At least one command is needed."), ("Commit hỏng phải nằm trong lịch sử.", "The bad commit must be in the history."),
    # chú thích trong mã
    ("tên cũ của switch", "the old name of switch"), ("các lệnh chỉ để xem, không đổi gì trong kho", "commands that only look and change nothing"),
    ("Tên của một đối tượng là SHA-1 của loại, độ dài và nội dung.", "An object's name is the SHA-1 of its type, length and content."), ("tep: {đường dẫn: nội dung}. Ghi blob và tree vào kho, trả về mã của tree gốc.", "tep: {path: content}. Writes blobs and trees to the store, returns the root tree's id."),
    ("thư mục con là một tree khác", "a subdirectory is another tree"), ("Ba nơi giữ tệp: thư mục làm việc, vùng chờ (index) và commit mà HEAD trỏ tới. Trả về trạng thái sau từng lệnh.", "Three places hold files: the working tree, the index and the commit HEAD points to. Returns the state after each command."),
    ("cả ba kiểu đều dời HEAD", "all three modes move HEAD"), ("c và mọi commit đi ngược theo cha mà tới được.", "c and every commit reachable by following parents."), ("Tổ tiên chung gần nhất: tổ tiên chung không phải là tổ tiên của một tổ tiên chung khác.", "Best common ancestor: a common ancestor that is not an ancestor of another one."),
    ("Chép các commit chỉ có ở nhanh lên trên moi. Trả về (đồ thị mới, đỉnh nhánh mới, các commit bị chép).", "Copy the commits found only on nhanh onto moi. Returns (new graph, new branch tip, commits copied)."), ("cha liệt kê từ cũ tới mới; bỏ commit gộp", "cha lists old to new; merge commits are dropped"),
    ("cha khác thì mã băm khác: đây là commit mới", "a different parent means a different hash: this is a new commit"), ("Tìm commit hỏng đầu tiên. Mỗi lần thử commit chia đôi số nghi can đều nhất.", "Find the first bad commit. Each time, test the commit that halves the suspects most evenly."),
    ("Commit còn giữ lại khi dọn kho: tới được từ một nhánh hoặc từ reflog.", "Commits kept by garbage collection: reachable from a branch or the reflog."), ("may_chu: đỉnh nhánh trên máy chủ. da_biet: đỉnh ta thấy ở lần fetch gần nhất. Trả về (nhận không, lý do).", "may_chu: branch tip on the server. da_biet: the tip we saw at the last fetch. Returns (accepted, reason)."),
    ("Myers: ít thao tác thêm, bớt dòng nhất để biến a thành b. Trả về [(dấu, dòng)].", "Myers: the fewest line insertions and deletions that turn a into b. Returns [(sign, line)]."), ("d: số thao tác đã dùng", "d: edits used so far"), ("k = x − y: đường chéo", "k = x − y: the diagonal"),
    ("dòng giống nhau: đi chéo không tốn gì", "equal lines: the diagonal move is free"), ("{dòng của a: dòng giống nó trong b}, lấy từ kết quả so sánh.", "{line of a: matching line of b}, taken from the diff."),
    ("Trộn ba bản: chỗ nào chỉ một bên sửa thì lấy bên đó, hai bên sửa khác nhau thì báo xung đột.", "Three-way merge: where one side changed, take it; where both changed differently, report a conflict."), ("dòng này có bên đã sửa", "one side changed this line"),
    ("Kho Git rút gọn. Lệnh phụ 'lam X' tạo tệp X.txt rồi commit với lời nhắn X, để dựng lịch sử cho nhanh.", "A tiny Git repository. The extra command 'lam X' creates X.txt and commits it with message X, to build history quickly."), ("Trộn ba bản theo từng tệp vào commit hiện tại.", "Three-way merge, file by file, into the current commit."),
    ("fast-forward: chỉ dời nhánh, không tạo commit", "fast-forward: only move the branch, create no commit"), ("đã nằm trên moi rồi", "already on top of moi"), ("Nhánh, đồ thị theo lời nhắn, và các tệp: đủ để so hai kho mà không phụ thuộc mã commit.", "Branches, the graph by message, and the files: enough to compare two repositories without commit ids."))
mau("Dòng '{1}': mỗi commit khai báo một lần, sau các cha của nó, tối đa 2 cha.", "Line '{1}': declare each commit once, after its parents, with at most 2 parents.")
mau("Không có commit '{1}'.", "There is no commit '{1}'.")
mau("Đường dẫn '{1}' không dùng được.", "Path '{1}' cannot be used.")
mau("Lệnh '{1}' không dùng được ở đây.", "Command '{1}' cannot be used here.")
mau("Số đối tượng Git lưu cho {1} tệp và một commit", "Objects Git stores for {1} files and one commit")
mau("Số commit có ở {1} mà không có ở {2}", "Commits in {1} but not in {2}")
mau("{1} đi trước {2}: {3} commit.", "{1} is ahead of {2} by {3} commits.")
mau("Từ {1}", "From {1}")
mau("Đỉnh nhánh mới: {1}", "New branch tip: {1}")
mau("Số lần phải thử trên {1} commit nghi ngờ", "Tests needed for {1} suspect commits")
mau("Commit hỏng đầu tiên: {1}", "First bad commit: {1}")
mau("Bạn đi trước {1} commit, đi sau {2} commit.", "You are {1} commits ahead and {2} behind.")

_LS, _DL, _TR = them("Git: nhánh và lịch sử", "Git: branches and history"), them("Git: dữ liệu bên trong", "Git: internal data"), them("Git: so sánh và trộn", "Git: diff and merge")
_NC = them("Mỗi dòng: commit rồi các cha của nó", "Each line: a commit, then its parents")

DANH_MUC = {
    "git_ba_vung":   (them("Ba nơi giữ tệp: add, commit, reset", "Three places for a file: add, commit, reset"), _DL, "GM git-reset; PO 7.7", [("lenh", them("Các lệnh", "Commands"), _BV)], _chay_ba_vung),
    "git_doi_tuong": (them("Blob, tree, commit: Git lưu gì?", "Blob, tree, commit: what does Git store?"), _DL, "GD Objects; PO 10.2", [("tep", them("Các tệp: đường dẫn rồi nội dung", "Files: path, then content"), "README.md Xin chao\nsrc/main.py print(1)\nsrc/phu.py print(1)"), ("tin", them("Lời nhắn commit", "Commit message"), "Commit dau tien")], _chay_doi_tuong),
    "git_kho":       (them("Thử lệnh Git trên kho giả lập", "Try Git commands on a simulated repository"), _LS, "GD References; PO Ch.3", [("lenh", them("Các lệnh ('lam X' là tạo tệp X.txt rồi commit)", "Commands ('lam X' creates X.txt and commits it)"), _LENH)], _chay_kho),
    "git_to_tien":   (them("Tổ tiên chung: đi trước, đi sau mấy commit?", "Merge base: ahead and behind"), _LS, "GM git-merge-base", [("cha", _NC, _DT), ("a", them("Nhánh thứ nhất", "First branch"), "G"), ("b", them("Nhánh thứ hai", "Second branch"), "E")], _chay_to_tien),
    "git_rebase":    (them("Rebase: chép commit sang nền mới", "Rebase: copying commits onto a new base"), _LS, "PO 3.6; GM git-rebase", [("cha", _NC, "A\nB A\nC B\nD C\nE B\nF E"), ("nhanh", them("Nhánh cần rebase", "Branch to rebase"), "F"), ("moi", them("Nền mới", "New base"), "D")], _chay_rebase),
    "git_bisect":    (them("git bisect: tìm commit gây lỗi", "git bisect: finding the commit that broke it"), _LS, "GM git-bisect; PO 7.10", [("n", them("Số commit nghi ngờ", "Suspect commits"), 20), ("hong", them("Commit hỏng đầu tiên là commit thứ", "The first bad commit is number"), 13)], _chay_bisect),
    "git_rac":       (them("Reflog: cứu commit lỡ tay xoá", "Reflog: rescuing lost commits"), _LS, "GD Reflogs; PO 10.7", [("cha", _NC, "A\nB A\nC B\nD C\nE B\nF E"), ("nhanh", them("Các nhánh: tên, commit", "Branches: name, commit"), "main B"), ("nhat_ky", them("Commit còn ghi trong reflog", "Commits still in the reflog"), "D")], _chay_rac),
    "git_day_len":   (them("git push bị từ chối vì sao?", "Why was my git push rejected?"), _LS, "GM git-push; PO 3.5", [("cha", _NC, "A\nB A\nC B\nD B"), ("may_chu", them("Đỉnh nhánh trên máy chủ", "Branch tip on the server"), "C"), ("cua_toi", them("Đỉnh nhánh của bạn", "Your branch tip"), "D"), ("da_biet", them("Đỉnh máy chủ ở lần fetch gần nhất", "Server tip at your last fetch"), "B")], _chay_day_len),
    "git_so_sanh":   (them("git diff: ít dòng sửa nhất", "git diff: the fewest changed lines"), _TR, "GM git-diff", [("a", them("Bản cũ", "Old version"), "trung\nduong\nbot\nmuoi"), ("b", them("Bản mới", "New version"), "trung\nbo\nbot\nmuoi\nsua")], _chay_so_sanh),
    "git_tron":      (them("Trộn ba bản và xung đột", "Three-way merge and conflicts"), _TR, "GM git-merge; PO 3.2", [("goc", them("Bản gốc chung", "Common base"), "bat bep\nap chao\ndap trung\ntat bep"), ("ta", them("Bản của bạn", "Your version"), "bat bep\nap chao\ncho dau\ndap trung\ntat bep"), ("ho", them("Bản của người kia", "Their version"), "bat bep nho\nap chao\ndap trung\ntat bep\nrua chao")], _chay_tron),
}
