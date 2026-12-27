"""
DOCKER [DK: tài liệu Docker (Build, Engine, Compose); OI: OCI Image Specification]

Mọi thứ là mô hình trong bộ nhớ: không gọi Docker, không tải ảnh, không mở mạng.
"""

from fnmatch import fnmatchcase

from ._chung import so_nguyen
from .dich import mau, them, them_nhieu
from .hacking import _cac_dong, _cot, _so


# ==============================================================================
# ẢNH VÀ LỚP
# ==============================================================================

def chong_lop(cac_lop):
    """cac_lop: [{tệp: cỡ, hoặc None nếu lớp này xoá tệp}], lớp dưới cùng trước. Trả về (các tệp nhìn thấy, tổng cỡ ảnh)."""
    thay, tong = {}, 0
    for lop in cac_lop:
        for tep, co in lop.items():
            if co is None:
                thay.pop(tep, None)               # chỉ che đi; dữ liệu vẫn nằm ở lớp dưới
            else:
                thay[tep] = co
                tong += co
    return thay, tong


def bo_dem(cac_lenh, tep_doi):
    """cac_lenh: [(lệnh, giây, các tệp mà lệnh chép vào)]. Trả về [(lệnh, dùng lại hay chạy lại)], số giây."""
    hong, giay, kq = False, 0, []
    for lenh, t, tep in cac_lenh:
        if tep_doi & tep:                         # COPY so nội dung tệp, không so ngày sửa
            hong = True
        if hong:                                  # một lệnh hỏng bộ đệm thì mọi lệnh sau phải chạy lại
            giay += t
        kq.append((lenh, "chạy lại" if hong else "dùng lại"))
    return kq, giay


def nhieu_tang(tang, dich_den):
    """tang: {tên: (tầng hoặc ảnh nền, [tầng được chép sang], MB thêm vào)}. Trả về (thứ tự dựng, cỡ ảnh cuối)."""
    thu_tu = []

    def dung(ten):
        if ten not in tang or ten in thu_tu:
            return
        nen, chep, _ = tang[ten]
        for t in [nen, *chep]:
            dung(t)
        thu_tu.append(ten)

    dung(dich_den)                                # BuildKit bỏ qua tầng không ai cần
    mb, ten = 0, dich_den
    while ten in tang:                            # ảnh cuối chỉ gồm chuỗi FROM, không gồm tầng chỉ để chép
        mb += tang[ten][2]
        ten = tang[ten][0]
    return thu_tu, mb, ten


def khop_mau(mau_loc, duong):
    """Một dòng .dockerignore có khớp đường dẫn, hoặc một thư mục cha của nó, không."""
    a, b = mau_loc.strip("/").split("/"), duong.split("/")

    def khop(i, j):
        if i == len(a):
            return True                           # khớp thư mục cha là khớp mọi thứ bên trong
        if a[i] == "**":
            return any(khop(i + 1, x) for x in range(j, len(b) + 1)) if i + 1 < len(a) else j < len(b)
        return j < len(b) and fnmatchcase(b[j], a[i]) and khop(i + 1, j + 1)

    return khop(0, 0)


def bi_bo_qua(cac_mau, duong):
    bo = False
    for m in cac_mau:                             # dòng khớp cuối cùng quyết định
        if khop_mau(m.lstrip("!"), duong):
            bo = not m.startswith("!")
    return bo


# ==============================================================================
# CHẠY CONTAINER
# ==============================================================================

def goi_duoc(may, tu, den, cong):
    """may: {tên: (tập mạng, cổng đang nghe, {cổng máy chủ: cổng container})}. Trả về (được không, lý do)."""
    mang_den, nghe, mo_ra = may[den]
    if tu == "may-chu":
        return (True, "cổng đã publish") if mo_ra.get(cong) in nghe else (False, "chưa publish cổng này")
    chung = may[tu][0] & mang_den
    if not chung:
        return False, "không chung mạng"
    if chung == {"bridge"}:
        return False, "mạng bridge mặc định không có DNS"
    if cong not in nghe:
        return False, "không ai nghe ở cổng này"
    return True, "cùng mạng, gọi bằng tên"


def len_song(dich_vu):
    """dich_vu: {tên: (giây khởi động, giây tới khi khoẻ, [(cần, điều kiện)])}. Trả về {tên: (lúc chạy, lúc khoẻ)}."""
    xong = {}
    while len(xong) < len(dich_vu):
        them_duoc = False
        for ten, (giay, khoe, can) in dich_vu.items():
            if ten in xong or any(c not in xong for c, _ in can):
                continue
            # service_started chỉ chờ container chạy, chưa chắc bên trong đã sẵn sàng
            cho = max([xong[c][1] if dk == "service_healthy" else xong[c][0] for c, dk in can], default=0)
            xong[ten] = (cho + giay, cho + giay + khoe)
            them_duoc = True
        if not them_duoc:
            return None                           # phụ thuộc vòng tròn
    return xong


def bop_cpu(can, quota, chu_ky=100):
    """can: ms CPU tiến trình muốn dùng. quota: ms CPU được dùng trong mỗi chu kỳ. Trả về (ms thực tế, số lần bị chặn)."""
    luc, chan = 0, 0
    while can > quota:
        can -= quota
        luc += chu_ky                             # hết hạn mức: đứng chờ tới chu kỳ sau
        chan += 1
    return luc + can, chan


def con_lai(noi_ghi, su_kien):
    """Dữ liệu ghi vào lớp của container, volume hay bind mount còn không sau lần lượt các sự kiện."""
    con = True
    for sk in su_kien:
        if sk == "rm" and noi_ghi == "container":
            con = False                           # lớp ghi được bị xoá cùng container
        elif sk == "volume rm" and noi_ghi == "volume":
            con = False
    return con


# ==============================================================================
# HÀM CHẠY
# ==============================================================================

def _bang(cot, hang):
    return {"cot": cot, "hang": [list(h) for h in hang]}


_LOP = "+he-dieu-hanh 80\n+goi-cai.tar 200 +thu-vien 150\n-goi-cai.tar\n+app.py 1"


def _chay_lop(p):
    lop = []
    for d in _cac_dong(p, "lop", _LOP, so_dong=20):
        o, l = d.split(), {}
        while o:
            t = o.pop(0)
            if t[0] == "+" and len(t) > 1 and o:
                l[t[1:][:40]] = _so(o.pop(0), 0, 10 ** 6)
            elif t[0] == "-" and len(t) > 1:
                l[t[1:][:40]] = None
            else:
                raise ValueError(f"Dòng '{d}' sai định dạng. Ví dụ: +app.py 1 -tam.txt")
        lop.append(l)
    thay, tong = chong_lop(lop)
    return {"so_luong": tong, "cong_thuc": f"Cỡ ảnh (MB), trong khi container chỉ thấy {sum(thay.values())} MB",
            "bang": _bang(["Lớp", "Thêm hoặc sửa", "Xoá", "MB của lớp"], [(i, " ".join(t for t, c in l.items() if c is not None) or "—", " ".join(t for t, c in l.items() if c is None) or "—", sum(c or 0 for c in l.values())) for i, l in enumerate(lop, 1)]),
            "ket_qua": [f"Container thấy: {' '.join(sorted(thay)) or '∅'}"]}


_XAU = "FROM python:3.13-slim|0|\nWORKDIR /app|1|\nCOPY . .|1|app.py requirements.txt\nRUN pip install -r requirements.txt|60|"
_TOT = "FROM python:3.13-slim|0|\nWORKDIR /app|1|\nCOPY requirements.txt .|1|requirements.txt\nRUN pip install -r requirements.txt|60|\nCOPY . .|1|app.py requirements.txt"


def _doc_lenh(p, ten, md):
    kq = []
    for d in _cac_dong(p, ten, md, so_dong=30):
        o = d.split("|")
        if len(o) != 3:
            raise ValueError("Mỗi dòng gồm: lệnh | số giây | các tệp được chép vào.")
        kq.append((o[0].strip(), _so(o[1].strip(), 0, 10 ** 5), set(o[2].split())))
    return kq


def _chay_bo_dem(p):
    doi = set(str(p.get("doi", "app.py")).split())
    (a, ta), (b, tb) = bo_dem(_doc_lenh(p, "xau", _XAU), doi), bo_dem(_doc_lenh(p, "tot", _TOT), doi)
    return {"so_luong": ta - tb, "cong_thuc": "Số giây tiết kiệm nhờ đổi thứ tự lệnh", "ket_qua": [f"Bản A: {ta} giây", f"Bản B: {tb} giây"],
            "bang": _bang(["Dockerfile", "Lệnh", "Bộ đệm"], [("A", *x) for x in a] + [("B", *x) for x in b])}


_TANG = "nen golang:1.25 - 0\nbien-dich nen - 900\nkiem-thu bien-dich - 40\ncuoi alpine:3.22 bien-dich 12"


def _chay_nhieu_tang(p):
    tang = {}
    for d in _cac_dong(p, "tang", _TANG, so_dong=15):
        ten, nen, chep, mb = _cot(d, 4, "cuoi alpine:3.22 bien-dich 12")
        chep = [] if chep == "-" else chep.split(",")
        if ten in tang or any(c not in tang for c in chep):
            raise ValueError(f"Tầng '{ten}': tên không được trùng, và chỉ chép được từ tầng ở trên.")
        tang[ten] = (nen, chep, _so(mb, 0, 10 ** 6))
    dich_den = str(p.get("dich", "cuoi")).strip()
    if dich_den not in tang:
        raise ValueError(f"Không có tầng '{dich_den}'.")
    thu_tu, mb, nen = nhieu_tang(tang, dich_den)
    return {"so_luong": mb, "cong_thuc": f"Số MB thêm vào trên ảnh nền {nen}", "ket_qua": [f"Thứ tự dựng: {' → '.join(thu_tu)}"],
            "bang": _bang(["Tầng", "FROM", "COPY --from", "Có dựng không"], [(t, n, " ".join(c) or "—", "có" if t in thu_tu else "không") for t, (n, c, _) in tang.items()])}


_IG = "*.md\n!README.md\n.git\n**/__pycache__\n.env"


def _chay_bo_qua(p):
    m = _cac_dong(p, "mau", _IG)
    ds = _cac_dong(p, "tep", "app.py\nREADME.md\nGHICHU.md\ndocs/a.md\n.git/config\nsrc/__pycache__/a.pyc\n.env\nsrc/.env")
    if any(len(x.split("/")) > 8 or x.count("**") > 3 for x in m + ds):
        raise ValueError("Đường dẫn quá dài.")
    kq = [(d, bi_bo_qua(m, d)) for d in ds]
    return {"so_luong": sum(not b for _, b in kq), "cong_thuc": "Số tệp được gửi cho trình dựng ảnh", "bang": _bang(["Tệp", "Kết quả"], [(d, "bỏ qua" if b else "gửi đi") for d, b in kq])}


_MAY = "web truoc 80 8080:80\napi truoc,sau 5000 -\ndb sau 5432 -\ncu bridge 80 -\ncu2 bridge 80 -"


def _chay_mang(p):
    may = {}
    for d in _cac_dong(p, "may", _MAY, so_dong=12):
        ten, mang, nghe, mo = _cot(d, 4, "web truoc 80 8080:80")
        cong = lambda s: _so(s, 1, 65535)
        ra = {}
        for c in [] if mo == "-" else mo.split(","):
            a, _, b = c.partition(":")
            ra[cong(a)] = cong(b)
        may[ten] = (set(mang.split(",")), {cong(x) for x in nghe.split(",")} if nghe != "-" else set(), ra)
    hang = []
    for d in _cac_dong(p, "goi", "may-chu web 8080\nmay-chu db 5432\nweb api 5000\nweb db 5432\napi db 5432\ncu cu2 80"):
        tu, den, c = _cot(d, 3, "web api 5000")
        if den not in may or tu not in may and tu != "may-chu":
            raise ValueError(f"Dòng '{d}': không có container này.")
        ok, ly = goi_duoc(may, tu, den, _so(c, 1, 65535))
        hang.append((f"{tu} → {den}:{c}", "được" if ok else "không", ly))
    return {"so_luong": sum(h[1] == "được" for h in hang), "cong_thuc": "Số lời gọi tới được đích", "bang": _bang(["Lời gọi", "Kết quả", "Lý do"], hang)}


def _chay_compose(p):
    dv = {}
    for d in _cac_dong(p, "dich_vu", "db 1 8 -\ncache 1 1 -\nweb 2 1 db:healthy,cache:started\nnginx 1 0 web:started", so_dong=12):
        ten, a, b, can = _cot(d, 4, "web 2 1 db:healthy")
        ds = []
        for c in [] if can == "-" else can.split(","):
            t, _, dk = c.partition(":")
            if dk not in ("healthy", "started"):
                raise ValueError("Điều kiện là started hoặc healthy.")
            ds.append((t, "service_" + dk))
        dv[ten] = (_so(a, 0, 3600), _so(b, 0, 3600), ds)
    if any(c not in dv for _, _, ds in dv.values() for c, _ in ds):
        raise ValueError("Có dịch vụ cần tới một dịch vụ chưa khai báo.")
    kq = len_song(dv)
    if kq is None:
        raise ValueError("Các dịch vụ chờ nhau thành vòng tròn, không cái nào chạy được.")
    return {"so_luong": max(x[1] for x in kq.values()) if kq else 0, "cong_thuc": "Số giây tới khi mọi dịch vụ sẵn sàng",
            "bang": _bang(["Dịch vụ", "Chạy lúc (giây)", "Sẵn sàng lúc (giây)", "Chờ"], [(t, *kq[t], " ".join(f"{c}:{dk}" for c, dk in dv[t][2]) or "—") for t in sorted(kq, key=lambda t: kq[t])])}


def _chay_gioi_han(p):
    can, phan = so_nguyen(p, "can", 250, 1, 5000), so_nguyen(p, "cpus", 50, 10, 100)
    ram, xin = so_nguyen(p, "ram", 256, 6, 10 ** 6), so_nguyen(p, "xin", 300, 0, 10 ** 6)
    tg, chan = bop_cpu(can, phan)
    hang = [(noi, *("còn" if con_lai(noi, sk) else "mất" for sk in (["restart"], ["restart", "rm"], ["rm", "volume rm"]))) for noi in ("container", "volume", "bind mount")]
    return {"so_luong": tg, "cong_thuc": f"Số ms để làm xong {can} ms CPU với --cpus={phan / 100:g}", "ket_qua": [f"Bị chặn {chan} lần", f"Xin {xin} MB, --memory={ram}m: {'bị kernel tắt (OOM)' if xin > ram else 'vẫn chạy'}"],
            "bang": _bang(["Dữ liệu ghi vào", "docker restart", "docker rm", "docker volume rm"], hang)}


them_nhieu(
    ("Lớp", "Layer"), ("Thêm hoặc sửa", "Added or changed"), ("Xoá", "Deleted"), ("MB của lớp", "Layer MB"), ("Số giây tiết kiệm nhờ đổi thứ tự lệnh", "Seconds saved by reordering the instructions"), ("Bộ đệm", "Cache"), ("chạy lại", "rebuilt"), ("dùng lại", "cached"),
    ("Có dựng không", "Built"), ("Số tệp được gửi cho trình dựng ảnh", "Files sent to the builder"), ("Tệp", "File"), ("bỏ qua", "ignored"), ("gửi đi", "sent"), ("Đường dẫn quá dài.", "Path too long."),
    ("Số lời gọi tới được đích", "Calls that reach their target"), ("Lời gọi", "Call"), ("cổng đã publish", "port is published"), ("chưa publish cổng này", "port not published"), ("không chung mạng", "no shared network"), ("mạng bridge mặc định không có DNS", "the default bridge has no DNS"),
    ("không ai nghe ở cổng này", "nothing listens on this port"), ("cùng mạng, gọi bằng tên", "same network, reached by name"), ("Điều kiện là started hoặc healthy.", "The condition is started or healthy."), ("Có dịch vụ cần tới một dịch vụ chưa khai báo.", "A service depends on one that is not declared."),
    ("Các dịch vụ chờ nhau thành vòng tròn, không cái nào chạy được.", "The services wait for each other in a circle, so none can start."), ("Số giây tới khi mọi dịch vụ sẵn sàng", "Seconds until every service is ready"), ("Dịch vụ", "Service"), ("Chạy lúc (giây)", "Started at (s)"), ("Sẵn sàng lúc (giây)", "Ready at (s)"), ("Chờ", "Waits for"),
    ("Dữ liệu ghi vào", "Data written to"), ("còn", "kept"), ("mất", "lost"), ("Mỗi dòng gồm: lệnh | số giây | các tệp được chép vào.", "Each line: instruction | seconds | files copied in."),
    # chú thích trong mã
    ("cac_lop: [{tệp: cỡ, hoặc None nếu lớp này xoá tệp}], lớp dưới cùng trước. Trả về (các tệp nhìn thấy, tổng cỡ ảnh).", "cac_lop: [{file: size, or None if this layer deletes it}], bottom layer first. Returns (visible files, image size)."), ("chỉ che đi; dữ liệu vẫn nằm ở lớp dưới", "only hidden; the data stays in the layer below"),
    ("cac_lenh: [(lệnh, giây, các tệp mà lệnh chép vào)]. Trả về [(lệnh, dùng lại hay chạy lại)], số giây.", "cac_lenh: [(instruction, seconds, files it copies)]. Returns [(instruction, cached or rebuilt)], seconds."), ("COPY so nội dung tệp, không so ngày sửa", "COPY compares file contents, not modification times"),
    ("một lệnh hỏng bộ đệm thì mọi lệnh sau phải chạy lại", "once one instruction misses the cache, all later ones rerun"), ("tang: {tên: (tầng hoặc ảnh nền, [tầng được chép sang], MB thêm vào)}. Trả về (thứ tự dựng, cỡ ảnh cuối).", "tang: {name: (base stage or image, [stages copied from], MB added)}. Returns (build order, final size)."),
    ("BuildKit bỏ qua tầng không ai cần", "BuildKit skips stages nobody needs"), ("ảnh cuối chỉ gồm chuỗi FROM, không gồm tầng chỉ để chép", "the final image holds only its FROM chain, not stages it copies from"),
    ("Một dòng .dockerignore có khớp đường dẫn, hoặc một thư mục cha của nó, không.", "Does one .dockerignore line match the path or a parent directory of it?"), ("khớp thư mục cha là khớp mọi thứ bên trong", "matching a parent directory matches everything inside"), ("dòng khớp cuối cùng quyết định", "the last matching line decides"),
    ("may: {tên: (tập mạng, cổng đang nghe, {cổng máy chủ: cổng container})}. Trả về (được không, lý do).", "may: {name: (networks, listening ports, {host port: container port})}. Returns (reachable, reason)."),
    ("dich_vu: {tên: (giây khởi động, giây tới khi khoẻ, [(cần, điều kiện)])}. Trả về {tên: (lúc chạy, lúc khoẻ)}.", "dich_vu: {name: (seconds to start, seconds to healthy, [(needs, condition)])}. Returns {name: (started at, healthy at)}."), ("service_started chỉ chờ container chạy, chưa chắc bên trong đã sẵn sàng", "service_started only waits for the container to run, not for the program inside to be ready"), ("phụ thuộc vòng tròn", "circular dependency"),
    ("can: ms CPU tiến trình muốn dùng. quota: ms CPU được dùng trong mỗi chu kỳ. Trả về (ms thực tế, số lần bị chặn).", "can: CPU ms the process needs. quota: CPU ms allowed per period. Returns (elapsed ms, times throttled)."), ("hết hạn mức: đứng chờ tới chu kỳ sau", "quota used up: wait for the next period"),
    ("Dữ liệu ghi vào lớp của container, volume hay bind mount còn không sau lần lượt các sự kiện.", "Does data written to the container layer, a volume or a bind mount survive these events?"), ("lớp ghi được bị xoá cùng container", "the writable layer is deleted with the container"))
mau("Dòng '{1}' sai định dạng. Ví dụ: +app.py 1 -tam.txt", "Line '{1}' has the wrong format. Example: +app.py 1 -tam.txt")
mau("Cỡ ảnh (MB), trong khi container chỉ thấy {1} MB", "Image size (MB), while the container sees only {1} MB")
mau("Container thấy: {1}", "The container sees: {1}")
mau("Bản A: {1} giây", "Version A: {1} seconds")
mau("Bản B: {1} giây", "Version B: {1} seconds")
mau("Tầng '{1}': tên không được trùng, và chỉ chép được từ tầng ở trên.", "Stage '{1}': names must be unique, and you can only copy from a stage above.")
mau("Không có tầng '{1}'.", "There is no stage '{1}'.")
mau("Số MB thêm vào trên ảnh nền {1}", "MB added on top of the base image {1}")
mau("Thứ tự dựng: {1}", "Build order: {1}")
mau("Dòng '{1}': không có container này.", "Line '{1}': no such container.")
mau("Số ms để làm xong {1} ms CPU với --cpus={2}", "Milliseconds to finish {1} ms of CPU work with --cpus={2}")
mau("Bị chặn {1} lần", "Throttled {1} times")
mau("Xin {1} MB, --memory={2}m: bị kernel tắt (OOM)", "Asks for {1} MB with --memory={2}m: killed by the kernel (OOM)")
mau("Xin {1} MB, --memory={2}m: vẫn chạy", "Asks for {1} MB with --memory={2}m: keeps running")

_AN, _CH = them("Docker: ảnh và Dockerfile", "Docker: images and Dockerfiles"), them("Docker: chạy container", "Docker: running containers")

DANH_MUC = {
    "dk_lop":        (them("Ảnh là các lớp chồng lên nhau", "An image is a stack of layers"), _AN, "DK Storage drivers; OI Layer", [("lop", them("Mỗi dòng một lớp: +tệp MB để thêm, -tệp để xoá", "One layer per line: +file MB to add, -file to delete"), _LOP)], _chay_lop),
    "dk_bo_dem":     (them("Bộ đệm khi dựng ảnh: xếp lệnh cho đúng", "Build cache: ordering instructions"), _AN, "DK Build cache invalidation", [("xau", them("Dockerfile A: lệnh | giây | tệp chép vào", "Dockerfile A: instruction | seconds | files copied"), _XAU), ("tot", them("Dockerfile B", "Dockerfile B"), _TOT), ("doi", them("Các tệp vừa sửa", "Files just edited"), "app.py")], _chay_bo_dem),
    "dk_nhieu_tang": (them("Dựng nhiều tầng cho ảnh nhỏ", "Multi-stage builds for small images"), _AN, "DK Multi-stage builds", [("tang", them("Mỗi tầng: tên, FROM, COPY --from (- là không), MB thêm", "Each stage: name, FROM, COPY --from (- for none), MB added"), _TANG), ("dich", them("Tầng cần dựng (--target)", "Stage to build (--target)"), "cuoi")], _chay_nhieu_tang),
    "dk_bo_qua":     (them(".dockerignore: đừng gửi thừa, đừng lộ .env", ".dockerignore: send less, leak nothing"), _AN, "DK Build context", [("mau", them("Nội dung .dockerignore", "Contents of .dockerignore"), _IG), ("tep", them("Các tệp trong thư mục", "Files in the directory"), "app.py\nREADME.md\nGHICHU.md\ndocs/a.md\n.git/config\nsrc/__pycache__/a.pyc\n.env\nsrc/.env")], _chay_bo_qua),
    "dk_mang":       (them("Mạng container: ai gọi được ai?", "Container networking: who can reach whom?"), _CH, "DK Bridge network driver", [("may", them("Container: tên, các mạng, cổng nghe, publish", "Container: name, networks, listening ports, publish"), _MAY), ("goi", them("Lời gọi: từ đâu, tới đâu, cổng", "Call: from, to, port"), "may-chu web 8080\nmay-chu db 5432\nweb api 5000\nweb db 5432\napi db 5432\ncu cu2 80")], _chay_mang),
    "dk_compose":    (them("Compose: chờ dịch vụ khoẻ rồi mới chạy", "Compose: wait until a service is healthy"), _CH, "DK Compose startup order", [("dich_vu", them("Dịch vụ: tên, giây khởi động, giây tới khi khoẻ, cần gì", "Service: name, seconds to start, seconds to healthy, needs"), "db 1 8 -\ncache 1 1 -\nweb 2 1 db:healthy,cache:started\nnginx 1 0 web:started")], _chay_compose),
    "dk_gioi_han":   (them("Giới hạn CPU, bộ nhớ và nơi giữ dữ liệu", "CPU and memory limits, and where data lives"), _CH, "DK Resource constraints; DK Volumes", [("can", them("Việc cần làm (ms CPU)", "Work to do (CPU ms)"), 250), ("cpus", them("--cpus tính theo phần trăm một nhân", "--cpus as a percentage of one core"), 50), ("ram", "--memory (MB)", 256), ("xin", them("Chương trình xin (MB)", "Memory requested (MB)"), 300)], _chay_gioi_han),
}
