"""Ghi trước các bước chạy thật của chương trình C, C++, Rust trong thuat_toan/ma_khac/ cho phần mô phỏng từng dòng.

    python cong_cu/ghi_buoc.py            # mọi chương trình có mã khác với bản đã ghi
    python cong_cu/ghi_buoc.py avl.rs     # chỉ chương trình này, ghi lại dù mã không đổi

Cần gdb, gcc, g++, rustc (chỉ trên máy người soạn bài; máy chủ web chỉ đọc tệp đã ghi). Kết quả nằm ở
thuat_toan/buoc/<tệp>.json.gz, cùng dạng với mo_phong(), thêm "ma" là mã băm của chương trình.
Tệp này chạy ở hai nơi: bình thường thì biên dịch rồi gọi gdb; bên trong gdb thì chạy chương trình và ghi từng bước.
"""
import gzip
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

try:
    import gdb
except ImportError:
    gdb = None

GOC = Path(__file__).resolve().parent.parent / "thuat_toan"
SO_BUOC = 400
LENH = {"c": ["gcc", "-std=c11", "-lm"], "cpp": ["g++", "-std=c++17", "-pthread"], "rs": ["rustc", "--edition", "2021", "-C", "codegen-units=1"]}
# Bộ cấp phát khi ghi: vùng mới tô 0x5A, vùng đã trả tô 0xA5 và không dùng lại, để nhận ra biến chưa có giá trị hoặc đã bị giải phóng.
# 16 byte ngay trước mỗi vùng: số byte đã xin, rồi dấu nhận dạng, để biết con trỏ int* trỏ tới dãy dài bao nhiêu.
DAU_VUNG = 0x5AFEC0DE5AFEC0DE
CAP_PHAT = """
#include <malloc.h>
#include <stdint.h>
#include <string.h>
void *__libc_malloc(size_t);
static size_t co(void *p) { uint64_t *q = p; return q[-1] == DAU ? q[-2] : malloc_usable_size(p); }
void *malloc(size_t n) {
    uint64_t *q = __libc_malloc(n + 16);
    if (!q) return 0;
    q[0] = n, q[1] = DAU;
    return memset(q + 2, 0x5A, n);
}
void *calloc(size_t n, size_t c) { void *p = malloc(n * c); return p ? memset(p, 0, n * c) : p; }
void free(void *p) { if (p) memset(p, 0xA5, co(p)); }
void *realloc(void *p, size_t n) {
    void *q = malloc(n);
    if (p && q) { size_t cu = co(p); memcpy(q, p, cu < n ? cu : n); free(p); }
    return q;
}
"""


def bam(ma):
    return hashlib.sha256(ma.encode()).hexdigest()[:16]


# ---------- Bên ngoài gdb ----------
def ghi(tep):
    ma, nn = tep.read_text(encoding="utf-8").rstrip(), tep.suffix[1:]
    with tempfile.TemporaryDirectory() as tam:
        nguon = Path(tam, "bai." + nn)
        nguon.write_text(ma + "\n", encoding="utf-8")
        Path(tam, "cap_phat.c").write_text(CAP_PHAT)
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-fno-builtin", f"-DDAU={DAU_VUNG:#x}ULL", "cap_phat.c", "-o", "cap_phat.so"], cwd=tam, check=True, capture_output=True, text=True)
        lenh, *co = LENH[nn]
        subprocess.run([lenh, "-g", *(["-O0"] if nn != "rs" else []), nguon.name, "-o", "bai", *co], cwd=tam, check=True, capture_output=True, text=True)
        rust = Path(subprocess.run(["rustc", "--print", "sysroot"], capture_output=True, text=True, check=True).stdout.strip(), "lib/rustlib/etc") if nn == "rs" else ""
        r = subprocess.run(["gdb", "-batch", "-nx", "-iex", "set auto-load safe-path /usr", "-x", __file__, "bai"], cwd=tam, capture_output=True, text=True, errors="replace",
                           timeout=60, stdin=subprocess.DEVNULL, env={**os.environ, "GHI_BUOC": nn, "GHI_RUST": str(rust), "DEBUGINFOD_URLS": ""})
        ra = Path(tam, "ra.json")
        if not ra.exists():
            raise RuntimeError(r.stdout[-1500:] + r.stderr[-1500:])
        kq = json.loads(ra.read_text(encoding="utf-8"))
    kq = {"ma": bam(ma), **kq, "index": chi_so(ma, nn)}
    (GOC / "buoc" / (tep.name + ".json.gz")).write_bytes(gzip.compress(json.dumps(kq, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0))
    return kq


def bo_chu(ma, nn):
    """Thay chú thích và xâu bằng dấu cách, giữ nguyên số dòng và vị trí."""
    mau = r"//[^\n]*|/\*[\s\S]*?\*/|\"(?:\\.|[^\"\\])*\"" + (r"|'(?:\\.|[^'\\])'" if nn == "rs" else r"|'(?:\\.|[^'\\])+'")
    return re.sub(mau, lambda m: re.sub(r"[^\n]", " ", m[0]), ma)


def chi_so(ma, nn):
    """Như hinh.chi_so() của Python: a[i][j - 1] → {"a": [["i"], ["j"]]}."""
    kq, bo = {}, set("as usize i32 i64 u32 u64 u8 int size_t sizeof char long".split())
    for m in re.finditer(r"([A-Za-z_][\w.]*(?:->\w+)?)\[([^\[\]\n]+)\](?:\[([^\[\]\n]+)\])?", bo_chu(ma, nn)):
        o = kq.setdefault(m[1].replace("->", "."), [[], []])
        for d, bt in enumerate(m.groups()[1:]):
            for x in re.findall(r"(?<![\w.>])[A-Za-z_]\w*(?![\w(.:])", bt or ""):
                if x not in o[d] and x not in bo:
                    o[d].append(x)
    return {t: o for t, o in kq.items() if o[0] or o[1]}


def cuoi_cau_lenh(ma, nn):
    """cuoi[L]: dòng cuối của câu lệnh bắt đầu ở dòng L (từ 1), để không đọc biến khi nó còn đang được tạo."""
    dong = [""] + bo_chu(ma, nn).split("\n")
    cuoi = {}
    for L in range(1, len(dong)):
        sau, dau_khoi = 0, bool(re.match(r"\s*(\}\s*)?(for|while|if|else|match|loop|switch)\b", dong[L]))
        cuoi[L] = L
        for k in range(L, len(dong)):
            for i, c in enumerate(dong[k]):
                if c == "{" and sau == 0 and (dau_khoi or re.search(r"\)\s*(const|mutable|->.*)?\s*$", dong[k][:i]) and nn != "rs"):
                    sau = -1
                elif c in "([{":
                    sau += 1
                elif c in ")]}":
                    sau -= 1
                    if c == ")" and sau == 0 and dau_khoi and nn != "rs":
                        sau = -1
                elif c != ";" or sau:
                    continue
                if sau < 0 or c == ";":
                    sau = -1
                    break
            if sau < 0:
                cuoi[L] = k
                break
    return cuoi


# ---------- Bên trong gdb ----------
class Hong(Exception):
    """Biến chưa khởi tạo, đã giải phóng, hoặc thuộc loại không cần hiện."""


class Ky(str):
    """Một ký tự."""


class Tho:
    """Chữ hiện nguyên văn, không có hình."""
    def __init__(self, chu):
        self.chu = chu


class Dai(list):
    """Danh sách chỉ đọc phần đầu nhưng nhớ độ dài thật."""
    that = 0

    def __len__(self):
        return self.that


class CauTruc(dict):
    ten = ""


BO_TEN = re.compile(r"^(__\w+|iter|args|<.*|\{.*|_\d*)$")
BO_LOAI = re.compile(r"lambda|closure|function<|mersenne|random|thread|mutex|atomic|condition_var|chrono|stream|_iterator|::iter|Iter\b|initializer_list|future|promise|\bdyn |^std::(less|greater)|fn\(")
MAX_PT = 64
DA_GIAI_PHONG, CHUA_GHI = (int.from_bytes(bytes([b]) * 4, "little") for b in (0xA5, 0x5A))


def viet(x, nn, sau=0):
    if x is None:
        return {"c": "NULL", "cpp": "nullptr", "rs": "None"}[nn]
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, Tho):
        return x.chu
    if isinstance(x, float):
        return f"{x:.6g}"
    if x == "?":                                               # chưa có giá trị
        return x
    if isinstance(x, str):
        return f"'{x}'" if isinstance(x, Ky) else '"' + (x if len(x) <= 60 else x[:59] + "…") + '"'
    if isinstance(x, int):
        return str(x)
    if sau > 4:
        return "…"
    v = lambda y: viet(y, nn, sau + 1)
    if isinstance(x, dict):
        ds = [f"{k if isinstance(x, CauTruc) else v(k)}: {v(y)}" for k, y in list(x.items())[:16]]
        return getattr(x, "ten", "") + "{" + ", ".join(ds + ["…"] * (len(x) > 16)) + "}"
    if isinstance(x, (list, tuple, deque, set)):
        mo, dong = "{}" if nn != "rs" or isinstance(x, set) else "()" if isinstance(x, tuple) else "[]"
        ds = [v(y) for _, y in zip(range(16), x)]
        return mo + ", ".join(ds + ["…"] * (len(x) > 16)) + dong
    return type(x).__name__ + "{" + ", ".join(f"{t}: {v(y)}" for t, y in vars(x).items() if isinstance(y, (int, float, str)) and not t.startswith("_") and t != getattr(x, "_an", None)) + "}"


def het_gio(*_):
    raise Hong("quá lâu")


def cat(chu):
    return chu if len(chu) <= 200 else chu[:199] + "…"


class MayGhi:
    def __init__(self, nn):
        self.nn, self.ma = nn, Path("bai." + nn).read_text(encoding="utf-8")
        self.cuoi = cuoi_cau_lenh(self.ma, nn)
        self.dong_ma = [""] + self.ma.split("\n")
        # Biến khai báo ở chính dòng đang đứng: chỉ xét for (int i = 0; ...; i++) và for (x : a) có thân nằm cùng dòng
        self.for_dem = {i for i, d in enumerate(self.dong_ma) if nn != "rs" and re.search(r"\bfor\s*\([^;]*(;[^;]*;|[^:]:[^:][^;{]*;\s*(//.*)?$)", d)}
        self.lop, self.nut, self.vung = {}, {}, []
        self.buoc, self.ngan_xep, self.so_goi, self.bien_cu, self.hoan, self.so_hoan = [], [], 0, {}, None, None
        self.truoc_vong = {}
        s = spec_from_file_location("hinh", GOC / "hinh.py")
        hinh = module_from_spec(s)
        s.loader.exec_module(hinh)
        self.ve = hinh.BoVe()
        if nn == "rs":
            sys.path.insert(0, os.environ["GHI_RUST"])
            import gdb_lookup
            self.in_dep = gdb_lookup.printer
        else:
            self.in_dep = gdb.default_visualizer

    # ----- Đổi giá trị của gdb sang đối tượng Python mà hinh.py vẽ được -----
    def tao(self, ten):
        return self.lop.setdefault(ten, type(ten, (), {"__module__": "thuat_toan.ma_khac"}))()

    def day(self, ds, that=None):
        kq = Dai()
        for x in ds:
            kq.append(self.doi(x, 1))
            if list.__len__(kq) >= MAX_PT:
                break
        n = list.__len__(kq)
        kq.that = n if that is None else that
        return kq

    def con(self, v):
        """Các phần tử theo bộ in của thư viện chuẩn, kèm số lượng thật (đếm tới 5000)."""
        ds, n = [], 0
        for _, x in self.in_dep(v).children():
            if n < 2 * MAX_PT:
                ds.append(x)
            n += 1
            if n > 5000:
                raise Hong
        return ds, n

    def chu(self, v):
        s = self.in_dep(v).to_string()
        s = s if isinstance(s, str) else s.value().string() if hasattr(s, "value") else s.string()
        return s[1:-1] if s[:1] == '"' == s[-1:] else s

    def doi(self, v, sau=0):
        if not isinstance(v, gdb.Value):                       # bộ in của thư viện đã đổi sẵn (vector<bool>, khoá String)
            return v
        t = v.type.strip_typedefs()
        ma, ten = t.code, str(t.unqualified())
        if ma in (gdb.TYPE_CODE_REF, gdb.TYPE_CODE_RVALUE_REF):
            return self.doi(v.referenced_value(), sau)
        if ma == gdb.TYPE_CODE_BOOL:
            if int(v) not in (0, 1):
                raise Hong
            return bool(v)
        if ma == gdb.TYPE_CODE_CHAR or ten == "char":
            x = int(v)
            return Ky(chr(x)) if 32 <= x < 0x110000 and x != 127 else Ky("\\0") if x == 0 else Ky("\\n") if x == 10 else Ky("?")
        if ma == gdb.TYPE_CODE_INT:
            x = int(v)
            if x & 0xFFFFFFFF == DA_GIAI_PHONG:
                raise Hong
            return "?" if x & 0xFFFFFFFF == CHUA_GHI else x
        if ma == gdb.TYPE_CODE_FLT:
            x = float(v)
            return "?" if 0 < abs(x) < 1e-300 or 1.783e127 < x < 1.784e127 else x      # chưa ghi: rác, hoặc toàn byte 0x5A
        if ma == gdb.TYPE_CODE_ENUM:
            return str(v).split("::")[-1]
        if ma == gdb.TYPE_CODE_ARRAY:
            dau, cuoi = t.range()
            if str(t.target().strip_typedefs().unqualified()) == "char":
                return "".join(chr(b) if 32 <= b < 127 else "·" for b in bytes(v[i].cast(gdb.lookup_type("unsigned char")) for i in range(dau, min(cuoi, 200) + 1)).split(b"\0")[0])
            return self.day((v[i] for i in range(dau, cuoi + 1)), cuoi - dau + 1)
        if ma == gdb.TYPE_CODE_PTR:
            return self.con_tro(v, t, sau)
        if ma != gdb.TYPE_CODE_STRUCT or BO_LOAI.search(ten):
            raise Hong
        return self.rust(v, t, ten, sau) if self.nn == "rs" else self.cpp(v, t, ten, sau)

    def con_tro(self, v, t, sau):
        if int(v) == 0:
            return None
        dich = t.target().strip_typedefs()
        if dich.code in (gdb.TYPE_CODE_FUNC, gdb.TYPE_CODE_VOID):
            raise Hong
        if self.nn == "rs" or dich.code in (gdb.TYPE_CODE_STRUCT, gdb.TYPE_CODE_PTR):
            for ten, dau, co, n in self.vung:
                if self.nn != "rs" and dau <= int(v) <= dau + co * n and not (int(v) - dau) % co:
                    return self.noi(f"&{ten}[{(int(v) - dau) // co}]", sau)
            return self.doi(v.dereference(), sau)
        for ten, dau, co, n in self.vung:
            if dau <= int(v) <= dau + co * n and not (int(v) - dau) % co:
                return self.noi(f"&{ten}[{(int(v) - dau) // co}]" if n > 1 else f"&{ten}", sau)
        if str(dich.unqualified()) == "char":
            chu = bytes(v[i].cast(gdb.lookup_type("unsigned char")) for i in range(4))
            if chu[0] == 0xA5:
                raise Hong
            return "?" if chu == b"ZZZZ" else v.string("utf-8", "replace", length=60).split("\0")[0]
        if not sau:
            u64 = v.cast(gdb.lookup_type("unsigned long").pointer())
            n = int(u64[-2]) // dich.sizeof if int(u64[-1]) == DAU_VUNG else 0
            if 1 < n < 100_000:                                # dãy xin bằng malloc: hiện cả dãy như mảng thường
                self.vung.append((self.dang_doc, int(v), dich.sizeof, n))
                return self.day((v[i] for i in range(n)), n)
        return self.noi("→ " + viet(self.doi(v.dereference(), 1), self.nn), sau)

    def noi(self, chu, sau):
        return chu if sau else Tho(chu)

    def cau_truc(self, v, t, ten, sau):
        """struct / class của bài: nút cây, nút danh sách, đối tượng, hoặc {tên trường: giá trị} khi nằm trong dãy."""
        bien = {}

        def truong(v, t):
            for f in t.fields():
                if f.is_base_class:
                    truong(v[f], f.type.strip_typedefs())
                elif f.name and not f.name.startswith("_vptr") and hasattr(f, "bitpos"):
                    bien[f.name] = v[f]
        truong(v, t)
        ngan = re.sub(r"<.*", "", ten).split("::")[-1]
        la_nut = {"trai", "phai"} <= bien.keys() and self.loai_con_tro(bien["trai"]) or "tiep" in bien and self.loai_con_tro(bien["tiep"])
        if la_nut:
            dia_chi = int(v.address)
            nut = self.nut.get(dia_chi)
            if nut is None:
                nut = self.nut[dia_chi] = self.tao(ngan)
            if dia_chi in self.rac:
                raise Hong
            if dia_chi in self.da_doc:
                return nut
            self.da_doc.add(dia_chi)
            chinh = "gt" if "trai" in bien else "gia_tri"
            nut.trai = nut.phai = nut.tiep = None
            setattr(nut, chinh, None)
            if "trai" in bien:
                del nut.tiep
            else:
                del nut.trai, nut.phai
            for k, x in bien.items():
                try:
                    setattr(nut, k, self.doi(x, 1))
                except (Hong, gdb.error, gdb.MemoryError):
                    if k in ("trai", "phai", "tiep"):
                        setattr(nut, k, None)                  # trỏ tới nút đã giải phóng
                        if str(x.format_string(raw=True)).count("a5a5a5a5a5a5a5a5"):
                            raise Hong from None               # chính nút này đã giải phóng
            co = [x for t, x in vars(nut).items() if isinstance(x, (int, float, str)) and t != "_an"]
            if not co:
                self.rac.add(dia_chi)
                raise Hong                                     # con trỏ rác, không đọc được gì
            if chinh not in bien:
                setattr(nut, chinh, co[0])
                nut._an = chinh                                # chỉ để vẽ, không hiện trong bảng biến
            return nut
        kq = CauTruc()
        kq.ten = ngan
        for k, x in bien.items():
            try:
                kq[k] = self.doi(x, 1 if sau else 0)
            except (Hong, gdb.error, gdb.MemoryError):
                pass
        if bien and not kq:
            raise Hong
        if sau or "trai" in kq or "tiep" in kq:
            return kq
        o = self.tao(ngan)
        o.__dict__.update(kq)
        return o

    @staticmethod
    def loai_con_tro(v):
        t = v.type.strip_typedefs()
        return t.code == gdb.TYPE_CODE_PTR or bool(re.search(r"_ptr<|Box<|Rc<", str(t)))

    def cpp(self, v, t, ten, sau):
        if not ten.startswith("std::"):
            return self.cau_truc(v, t, ten, sau)
        loai = re.match(r"std::(?:__cxx11::)?(\w+)", ten)[1]
        if loai in ("basic_string", "basic_string_view"):
            return self.chu(v)
        if loai in ("vector", "deque", "list"):
            ds, n = self.con(v)
            return self.day(ds, n) if loai != "deque" else deque(self.day(ds, n))
        if loai == "array":
            return self.doi(v["_M_elems"], sau)
        if loai in ("queue", "stack", "priority_queue"):
            return self.doi(v["c"], sau)
        if loai in ("set", "multiset", "unordered_set"):
            return self.tap(self.con(v)[0])
        if loai in ("map", "unordered_map", "multimap"):
            return self.tu_dien(self.con(v)[0])
        if loai == "pair":
            return (self.doi(v["first"], 1), self.doi(v["second"], 1))
        if loai == "tuple":
            return tuple(self.doi(x, 1) for x in self.con(v)[0])
        if loai == "unique_ptr":
            return self.doi(self.con(v)[0][0], sau)
        if loai == "shared_ptr":
            return self.doi(v["_M_ptr"], sau)
        if loai == "optional":
            ds = self.con(v)[0]
            return self.doi(ds[0], sau) if ds else None
        raise Hong

    def tap(self, ds):
        kq = [self.khoa(self.doi(x, 1)) for x in ds[:MAX_PT]]
        return set(kq)

    def tu_dien(self, ds):
        return {self.khoa(self.doi(k, 1)): self.doi(x, 1) for k, x in zip(ds[::2], ds[1::2])}

    def khoa(self, x):
        return x if isinstance(x, (int, float, str)) else tuple(map(self.khoa, x)) if isinstance(x, (tuple, list)) else viet(x, self.nn)

    def rust(self, v, t, ten, sau):
        if ten in ("&str", "&mut str", "alloc::string::String"):
            return self.chu(v)
        if ten.startswith("("):
            return tuple(self.doi(v[f], 1) for f in t.fields())
        truong = [f.name for f in t.fields()]
        if ten.startswith("&") and "data_ptr" in truong:
            n = int(v["length"])
            if n > 100_000:
                raise Hong
            return self.day((v["data_ptr"][i] for i in range(n)), n)
        if re.match(r"(alloc|core|std|hashbrown)::", ten):
            loai = re.sub(r"<.*", "", ten).split("::")[-1]
            if loai in ("Vec", "VecDeque"):
                ds, n = self.con(v)
                return self.day(ds, n) if loai == "Vec" else deque(self.day(ds, n))
            if loai == "BinaryHeap":
                return self.doi(v["data"], sau)
            if loai in ("HashSet", "BTreeSet"):
                return self.tap(self.con(v)[0])
            if loai in ("HashMap", "BTreeMap"):
                return self.tu_dien(self.con(v)[0])
            if loai in ("Reverse", "Wrapping"):
                return self.doi(v["__0"], sau)
            if loai in ("Rc", "Arc"):
                return self.doi(v["ptr"]["pointer"].dereference()["value"], sau)
            if loai in ("RefCell", "Cell"):
                return self.doi(v["value"]["value"], sau)
            if loai == "Option":
                return None if truong[-1] == "None" else self.doi(v["Some"]["__0"], sau)
            raise Hong
        if None in truong:                                     # enum của bài: [None, tên nhánh đang dùng]
            nhanh = v[truong[-1]]
            phan = [viet(self.doi(nhanh[f], 1), self.nn) for f in nhanh.type.fields()]
            return self.noi(truong[-1] + (f"({', '.join(phan)})" if phan else ""), sau)
        return self.cau_truc(v, t, ten, sau)

    # ----- Các bước -----
    def bien_cua(self, f, pc, dong, qua, chi_nut=False):
        """Biến đã được khai báo xong của một khung."""
        ky, b = [], f.block()
        while b is not None and b.function is None:
            ky += b
            b = b.superblock
        ham = b
        ky += list(b) if b is not None else []
        ky += self.toan_cuc
        ten_co, chon = set(), []
        if not chi_nut and dong in self.for_dem and pc == self.dau_dong.get((ham.start, dong)):
            for s in ky:
                if s.is_variable and s.line == dong:
                    try:
                        self.truoc_vong[ham.start, s.name] = s.value(f).format_string(raw=True)
                    except gdb.error:
                        self.truoc_vong[ham.start, s.name] = ""
        for s in ky:
            if not (s.is_variable or s.is_argument) or not s.name or BO_TEN.match(s.name) or s.name in ten_co:
                continue
            L = s.line
            if not s.is_argument and s not in self.toan_cuc and (
                    L not in qua or L < dong <= self.cuoi.get(L, L) or L == dong and (L not in self.for_dem or pc == self.dau_dong.get((ham.start, L)))):
                continue
            ten_co.add(s.name)
            chon.append(s)
        kq = {}
        con_tro = lambda s: s.type.strip_typedefs().code == gdb.TYPE_CODE_PTR
        for s in sorted(chon, key=con_tro):                    # dãy trước, con trỏ sau, để viết được &a[i]
            signal.setitimer(signal.ITIMER_REAL, 0.5)            # cây đỏ-đen rác làm bộ in của thư viện chạy vòng mãi
            try:
                v = s.value(f)
                t = v.type.strip_typedefs()
                if s.line == dong and not s.is_argument:       # vẫn y nguyên như trước khi vào vòng lặp: chưa được gán
                    tho = v.format_string(raw=True)
                    if self.truoc_vong.get((ham.start, s.name)) == tho:
                        continue
                    self.truoc_vong[ham.start, s.name] = None
                elif not chi_nut:
                    self.truoc_vong.pop((ham.start, s.name), None)
                if self.nn != "rs" and v.address is not None and t.code not in (gdb.TYPE_CODE_PTR, gdb.TYPE_CODE_REF, gdb.TYPE_CODE_RVALUE_REF):
                    if t.code == gdb.TYPE_CODE_ARRAY:
                        self.vung.append((s.name, int(v.address), t.target().sizeof, t.range()[1] + 1))
                    elif t.code in (gdb.TYPE_CODE_INT, gdb.TYPE_CODE_FLT):
                        self.vung.append((s.name, int(v.address), t.sizeof, 1))
                if not chi_nut or self.co_nut:
                    self.dang_doc = s.name
                    kq[s.name] = self.doi(v)
            except (Hong, gdb.error, gdb.MemoryError, RuntimeError, RecursionError, UnicodeDecodeError, OverflowError):
                pass
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
        return {s.name.split("[")[0]: kq[s.name] for s in reversed(chon) if s.name in kq}

    def ten_ham(self, f):
        s = f.function().name
        s = re.sub(r"^bai::", "", s) if self.nn == "rs" else s
        s = re.sub(r"\{lambda[^{}]*\}", "lambda", s).replace("<lambda", "lambda<").replace("operator()", "")
        for _ in range(8):
            s = re.sub(r"<[^<>]*>|\([^()]*\)|\[[^\[\]]*\]", "", s)
        s = re.sub(r"\{impl#\d+\}", "", re.sub(r"\{closure[#\w]*\}", "closure", s)).strip()
        s = re.sub(r"::(const|::)*\s*$", "", s.replace(" const", "")).split(" ")[-1]
        return re.sub(r"(::)+", "::", s).strip(":") or "main"

    def chay(self):
        signal.signal(signal.SIGALRM, het_gio)
        for l in ("set pagination off", "set confirm off", "set breakpoint always-inserted on", "set environment LD_PRELOAD ./cap_phat.so",
                  "set startup-with-shell off", "set print frame-arguments none", "set print entry-values no"):
            gdb.execute(l)
        gdb.execute("break " + ("bai::main" if self.nn == "rs" else "main"), to_string=True)
        gdb.execute("run", to_string=True)
        f = gdb.newest_frame()
        bang = f.find_sal().symtab
        gdb.execute("delete", to_string=True)
        self.co_nut = bool(re.search(r"\b(trai|tiep)\b", self.ma))
        self.toan_cuc = []
        for b in (f.block().global_block, f.block().static_block):
            for s in b:
                if s.is_variable and s.symtab and s.symtab.filename == bang.filename and not re.match(r"(const|static const)\b", str(s.type)) and not re.search(r"\bconst(expr)?\b.*\b" + re.escape(s.name.split("::")[-1]) + r"\b", self.ma):
                    self.toan_cuc.append(s)
        dau_ham, self.dau_dong, dia_chi = {}, {}, set()
        for e in bang.linetable():
            b = gdb.block_for_pc(e.pc)
            while b is not None and b.function is None:
                b = b.superblock
            if b is None or e.line == 0:
                continue
            dau_ham[b.start] = b
            k = (b.start, e.line)
            self.dau_dong[k] = min(self.dau_dong.get(k, e.pc), e.pc)
            dia_chi.add(e.pc)
        # Lối vào hàm chỉ dùng để đếm lời gọi; biến chỉ đọc được từ sau phần mở đầu. Điểm dừng đầu của mỗi hàm cũng là chỗ này.
        diem = {}
        for pc in dia_chi | set(dau_ham):
            b = gdb.Breakpoint(f"*{pc:#x}")
            b.thread = 1
            diem[b] = gdb.block_for_pc(pc)
        self.vao(f)
        dau, het = True, False
        while len(self.buoc) < SO_BUOC:
            f = gdb.newest_frame()
            pc = f.pc()
            if pc in dau_ham and not dau:
                self.vao(f)
            elif f.is_valid() and f.find_sal().symtab == bang:
                self.ghi(f, pc)
            dau = False
            if diem and len(gdb.selected_inferior().threads()) > 1:       # chỉ theo luồng chính; bỏ các điểm dừng mà luồng khác đang chạm liên tục
                trong_main = f.block()
                while trong_main.function is None:
                    trong_main = trong_main.superblock
                for b, khoi in diem.items():
                    if not trong_main.start <= khoi.start < trong_main.end:
                        b.enabled = False
                diem = {}
            gdb.execute("continue", to_string=True)
            if not gdb.selected_inferior().pid:
                het = True
                self.chot()
                break
        Path("ra.json").write_text(json.dumps({"steps": self.buoc, "truncated": not het}, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def day_khung(f):
        return int(f.older().read_register("rsp")) if f.older() else 1 << 63

    def vao(self, f):
        self.chot()
        d = self.day_khung(f)
        while self.ngan_xep and self.ngan_xep[-1][0] <= d:
            self.ngan_xep.pop()
        self.ngan_xep.append((d, self.so_goi, set()))          # (đáy khung, số hiệu lời gọi, các dòng đã qua)
        self.so_goi += 1

    def chot(self, so=None):
        """Ghi bước ở dấu } đang chờ, nếu lời gọi kế tiếp là lời gọi khác (hàm đã kết thúc)."""
        if self.hoan and so != self.so_hoan:
            self.hoan()
        self.hoan, self.so_hoan = None, so

    def ghi(self, f, pc):
        d, dong = self.day_khung(f), f.find_sal().line
        while len(self.ngan_xep) > 1 and self.ngan_xep[-1][0] < d:
            self.ngan_xep.pop()
        _, so, qua = self.ngan_xep[-1]
        self.chot(so)
        self.da_doc, self.rac, self.vung = set(), set(), []
        cho, g, k = [], f.older(), len(self.ngan_xep) - 2
        while g is not None and k >= 0 and (self.co_nut or self.nn == "c"):
            if self.day_khung(g) == self.ngan_xep[k][0]:
                cho.append(self.bien_cua(g, g.pc(), g.find_sal().line, self.ngan_xep[k][2], True))
                k -= 1
            g = g.older()
        bien = self.bien_cua(f, pc, dong, qua)
        if re.search(r"\b(\w+)::\1$", self.ten_ham(f)) and dong not in range(min(qua, default=dong) + 1, 1 << 30):
            bien.pop("this", None)                             # hàm tạo chưa chạy dòng nào: các trường còn là rác
        len_goi = len(self.ngan_xep)
        qua.add(dong)
        ham = self.ten_ham(f)
        if ham.startswith("__") or re.match(r"\s*#\[" if self.nn == "rs" else r"\s*(struct|class)\b[^(]*$", self.dong_ma[dong]) or ham.split("::")[-1] in ("default", "clone", "eq", "cmp", "partial_cmp", "hash", "fmt") and re.match(r"\s*\w+: [\w<>, ]+,$", self.dong_ma[dong]):
            return                                             # hàm do trình biên dịch tự sinh: #[derive], hàm huỷ mặc định
        self.hoan = lambda: self.them(so, dong, ham, len_goi, bien, cho)
        if self.dong_ma[dong].strip() != "}":                  # dấu } chỉ ghi khi đúng là hết hàm: g++ cũng gán việc huỷ biến tạm cho dòng này
            self.hoan()
            self.hoan = None

    def them(self, so, dong, ham, len_goi, bien, cho):
        cu = self.bien_cu.get(so, {})
        moi = self.bien_cu[so] = {t: cat(viet(x, self.nn)) for t, x in bien.items()}
        thay = {t: moi.get(t) for t in {**cu, **moi} if cu.get(t) != moi.get(t)}
        hinh = self.ve.buoc(so, bien, [bien, *cho])
        truoc = self.buoc[-1] if self.buoc else None
        if truoc and truoc["line"] == dong - 1 and truoc["frame"] == so and not thay and not hinh:
            return
        b = {"line": dong - 1, "func": ham, "depth": len_goi, "frame": so, "vars": thay}
        if hinh:
            b["draw"] = hinh
        self.buoc.append(b)


if __name__ == "__main__":
    if gdb:
        MayGhi(os.environ["GHI_BUOC"]).chay()
    else:
        tat_ca = sorted(t for t in (GOC / "ma_khac").iterdir() if t.suffix[1:] in LENH)

        def cu(t):
            tep = GOC / "buoc" / (t.name + ".json.gz")
            return tep.exists() and json.loads(gzip.decompress(tep.read_bytes()))["ma"] == bam(t.read_text(encoding="utf-8").rstrip())

        chon = [t for t in tat_ca if t.name in sys.argv[1:]] if sys.argv[1:] else [t for t in tat_ca if not cu(t)]

        def lam(t):
            try:
                return t.name, len(ghi(t)["steps"]), ""
            except Exception as e:                                # một chương trình hỏng không chặn các chương trình khác
                return t.name, 0, str(getattr(e, "stderr", "") or e)

        with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as ex:
            for ten, n, loi in ex.map(lam, chon):
                print(ten, n, loi, flush=True)
