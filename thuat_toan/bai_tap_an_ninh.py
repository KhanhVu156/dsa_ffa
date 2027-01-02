"""
BÀI TẬP KỸ SƯ AN NINH MẠNG

Mỗi bài đọc ở bai_doc/sc_*.txt có ít nhất một bài, đi theo 12 chặng. Tất cả là việc của người phòng thủ: soát cấu hình, viết luật phát hiện,
ghép sự kiện, ứng phó. Dữ liệu là chữ trong bộ nhớ, không có gì chạm tới máy thật.
"""

from .bai_tap_nc import nc


# ==============================================================================
# NỀN TẢNG: CHẶNG 1–5
# ==============================================================================
_CSF = ["govern", "identify", "protect", "detect", "respond", "recover"]


def _khung_csf(r):
    viec = ["policy", "asset-list", "mfa", "patching", "backups", "central-logs", "alert-rules", "incident-plan", "on-call", "restore-test", "risk-owner"]
    dong = [f"{v} {r.choice(_CSF)} {r.choice(['yes', 'yes', 'no'])}" for v in r.sample(viec, r.randint(3, 10))]
    return f"{len(dong)}\n" + "\n".join(dong)


nc("sv_khung_csf", "sc_ban_do", 1, ("Chúng ta còn thiếu gì?", "What are we missing?"),
   ("Xếp các biện pháp vào sáu chức năng của CSF 2.0 rồi chỉ ra chức năng yếu nhất.", "Place the controls in the six CSF 2.0 functions and point out the weakest function."),
   ("Dòng 1: n. Sau đó n dòng: tên biện pháp, chức năng, yes nếu đã có hoặc no.", "Line 1: n. Then n lines: control name, function, yes if in place or no."),
   ("Sáu dòng theo thứ tự govern, identify, protect, detect, respond, recover: tên chức năng, số đã có/tổng số. Dòng cuối: WEAKEST và chức năng có ít biện pháp đã có nhất; bằng nhau thì lấy chức năng đứng trước.",
    "Six lines in the order govern, identify, protect, detect, respond, recover: the function and in place/total. Last line: WEAKEST and the function with the fewest controls in place; on a tie take the earlier one."),
   [("3\nmfa protect yes\nbackups protect yes\npolicy govern no", "govern 0/1\nidentify 0/0\nprotect 2/2\ndetect 0/0\nrespond 0/0\nrecover 0/0\nWEAKEST govern")],
   ["1\npolicy govern yes"],
   [("Đếm hai số cho mỗi chức năng.", "Keep two counters per function."), ("min của Python trả về phần tử đầu tiên khi bằng nhau.", "Python's min returns the first of equal items.")],
   _khung_csf, '''
names = ["govern", "identify", "protect", "detect", "respond", "recover"]
have, total = dict.fromkeys(names, 0), dict.fromkeys(names, 0)
for _ in range(int(input())):
    control, function, state = input().split()
    total[function] += 1
    have[function] += state == "yes"
for name in names:
    print(f"{name} {have[name]}/{total[name]}")
print("WEAKEST", min(names, key=have.get))
''')


def _gia_co(r):
    khoa = {"NoNewPrivileges": ["yes", "no"], "ProtectSystem": ["strict", "full", "yes"], "ProtectHome": ["yes", "no", "read-only"], "PrivateTmp": ["yes", "no"], "User": ["shop", "root", "web"]}
    can = r.sample(list(khoa), r.randint(2, 5))
    dong = []
    for muc in ["Unit", "Service"] + (["Service"] if r.random() < 0.7 else []):
        dong.append(f"[{muc}]")
        for _ in range(r.randint(1, 4)):
            k = r.choice(list(khoa))
            dong.append(r.choice([f"{k}={r.choice(khoa[k])}"] * 4 + [f"# {k}=yes", ""]))
    return f"{len(can)}\n" + "\n".join(f"{k}={khoa[k][0]}" for k in can) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_gia_co", "sc_linux", 2, ("Dịch vụ này đã gia cố chưa?", "Is this service hardened?"),
   ("systemd đọc tệp dịch vụ rồi tới các tệp bổ sung; giá trị ghi sau đè giá trị ghi trước. Hãy tìm giá trị cuối cùng có hiệu lực và so với chuẩn.",
    "systemd reads the unit file and then its drop-ins; a later value replaces an earlier one. Find the value that finally applies and compare it with the baseline."),
   ("Dòng 1: n, rồi n dòng KHOÁ=GIÁ_TRỊ của chuẩn. Tiếp theo m, rồi m dòng cấu hình đã nối lại. Dòng trống và dòng bắt đầu bằng # bị bỏ qua. Chỉ khoá trong mục [Service] có hiệu lực.",
    "Line 1: n, then n baseline lines KEY=VALUE. Next m, then m lines of joined configuration. Empty lines and lines starting with # are ignored. Only keys inside a [Service] section count."),
   ("Mỗi khoá của chuẩn một dòng theo thứ tự: OK KHOÁ, hoặc FIX KHOÁ giá trị đang có -> giá trị chuẩn (missing nếu chưa đặt). Dòng cuối: số khoá đạt/tổng số.",
    "One line per baseline key in order: OK KEY, or FIX KEY current value -> baseline value (missing if unset). Last line: passing keys/all keys."),
   [("3\nNoNewPrivileges=yes\nProtectSystem=strict\nPrivateTmp=yes\n9\n[Unit]\nPrivateTmp=yes\n[Service]\nProtectSystem=full\nNoNewPrivileges=no\n# PrivateTmp=yes\n\n[Service]\nNoNewPrivileges=yes", "OK NoNewPrivileges\nFIX ProtectSystem full -> strict\nFIX PrivateTmp missing -> yes\n1/3")],
   ["1\nUser=shop\n1\n[Service]"],
   [("Giữ tên mục hiện tại; gặp dòng bắt đầu bằng [ thì đổi.", "Track the current section; change it on a line starting with [."), ("Từ điển tự ghi đè giá trị cũ, đúng luật giá trị sau thắng.", "A dictionary overwrites old values, which is exactly the last-wins rule.")],
   _gia_co, '''
want = [input().split("=", 1) for _ in range(int(input()))]
section, have = "", {}
for _ in range(int(input())):
    line = input().strip()
    if line.startswith("["):
        section = line
    elif section == "[Service]" and line and not line.startswith("#"):
        key, value = line.split("=", 1)
        have[key] = value
good = 0
for key, value in want:
    if have.get(key) == value:
        good += 1
        print("OK", key)
    else:
        print(f"FIX {key} {have.get(key, 'missing')} -> {value}")
print(f"{good}/{len(want)}")
''')


def _phan_vung(r):
    nut = ["internet", "web", "app", "db", "vpn", "admin", "office", "mail"][:r.randint(4, 8)]
    canh = {tuple(r.sample(nut, 2)) for _ in range(r.randint(len(nut), 2 * len(nut)))}
    if r.random() < 0.7:
        canh |= {("internet", "web"), ("web", "app"), ("app", "db")}
    return f"{len(canh)}\n" + "\n".join(" ".join(c) for c in sorted(canh)) + "\ninternet db"


nc("sv_phan_vung", "sc_mang", 3, ("Đường tới cơ sở dữ liệu", "The path to the database"),
   ("Mỗi luật tường lửa cho phép một vùng nói chuyện với vùng khác. Kẻ tấn công đi từng bước qua các máy đã chiếm. Hãy tính đường ngắn nhất và tìm những vùng mà mọi đường đều phải đi qua: đó là chỗ đáng đặt giám sát nhất.",
    "Each firewall rule lets one zone talk to another. An attacker moves step by step through machines already taken. Find the shortest path length and the zones every path must cross: those are the best places to watch."),
   ("Dòng 1: n. Sau đó n dòng: vùng nguồn, vùng đích. Dòng cuối: điểm xuất phát và mục tiêu, hai vùng khác nhau.", "Line 1: n. Then n lines: source zone, destination zone. Last line: start and target, two different zones."),
   ("Nếu không tới được, in ISOLATED. Ngược lại, dòng 1: STEPS và số luật ít nhất phải đi qua. Dòng 2: WATCH và các vùng bắt buộc phải qua, không kể điểm đầu và mục tiêu, theo bảng chữ cái, hoặc none.",
    "If the target cannot be reached print ISOLATED. Otherwise line 1: STEPS and the fewest rules to cross. Line 2: WATCH and the zones every path must cross, excluding start and target, in alphabetical order, or none."),
   [("5\ninternet web\nweb app\napp db\ninternet vpn\nvpn app\ninternet db", "STEPS 3\nWATCH app"), ("2\ninternet web\napp db\ninternet db", "ISOLATED")],
   ["1\ninternet db\ninternet db", "4\ninternet web\nweb db\ninternet vpn\nvpn db\ninternet db"],
   [("BFS cho số bước ít nhất.", "BFS gives the fewest steps."), ("Thử bỏ từng vùng rồi BFS lại; không tới được nữa thì vùng đó là bắt buộc.", "Remove each zone in turn and search again; if the target becomes unreachable, that zone is on every path.")],
   _phan_vung, '''
edges = [input().split() for _ in range(int(input()))]
start, goal = input().split()

def steps(without=None):
    far, todo = {start: 0}, [start]
    for here in todo:
        for a, b in edges:
            if a == here and b != without and b not in far:
                far[b] = far[here] + 1
                todo.append(b)
    return far.get(goal)

best = steps()
if best is None:
    print("ISOLATED")
else:
    zones = sorted({z for e in edges for z in e} - {start, goal})
    watch = [z for z in zones if steps(z) is None]
    print("STEPS", best)
    print("WATCH", *(watch or ["none"]))
''')


def _giai_nen(r):
    ten = ["report.txt", "img/logo.png", "../etc/passwd", "/etc/cron.d/x", "a/../../b", "data/..hidden", "docs/a.md", "big.bin", "a/b/../c.txt"]
    dong = [f"{t} {(n := r.randint(1, 900))} {n * r.choice([1, 2, 3, 3, 4, 150, 1000])}" for t in r.sample(ten, r.randint(2, 7))]
    return f"{r.randint(20, 500) * 100} 100\n{len(dong)}\n" + "\n".join(dong)


nc("sv_giai_nen", "sc_python", 2, ("Mở tệp nén của người lạ", "Opening a stranger's archive"),
   ("Một tệp nén có thể ghi đè tệp hệ thống bằng đường dẫn chứa .. hoặc nở ra hàng trăm GB. Hãy soát danh sách tệp trước khi giải nén.",
    "An archive may overwrite system files through a path with .. or swell to hundreds of GB. Check its list of files before unpacking."),
   ("Dòng 1: giới hạn tổng số byte sau khi giải nén, tỷ lệ nén tối đa. Dòng 2: n. Sau đó n dòng: đường dẫn, số byte nén, số byte thật.", "Line 1: the limit on total unpacked bytes, the maximum compression ratio. Line 2: n. Then n lines: path, compressed bytes, real bytes."),
   ("Mỗi tệp một dòng, dừng ở lý do đầu tiên đúng: BAD PATH nếu bắt đầu bằng / hoặc có phần nào đúng bằng ..; BOMB nếu số byte thật lớn hơn tỷ lệ × số byte nén; FULL nếu cộng vào sẽ vượt giới hạn; còn lại OK và cộng vào tổng. Sau đó in đường dẫn. Dòng cuối: TOTAL và tổng số byte đã nhận.",
    "One line per file, stopping at the first reason that holds: BAD PATH if it starts with / or has a part equal to ..; BOMB if the real size exceeds the ratio × the compressed size; FULL if adding it would exceed the limit; otherwise OK, and it is added to the total. Then print the path. Last line: TOTAL and the accepted bytes."),
   [("1000 100\n5\nreport.txt 100 400\n../etc/passwd 10 20\nzeros.bin 5 501\nphoto.jpg 600 700\na/..b 50 60", "OK report.txt\nBAD PATH ../etc/passwd\nBOMB zeros.bin\nFULL photo.jpg\nOK a/..b\nTOTAL 460")],
   ["500 10\n2\na 50 500\nb 1 1"],
   [("Tách theo / rồi so từng phần với .., đừng tìm chuỗi .. trong cả đường dẫn.", "Split on / and compare each part with ..; do not search the whole path for it."), ("Khi giải nén thật còn phải đếm byte đọc ra, vì kích thước ghi trong tệp có thể sai.", "When really unpacking also count the bytes you read, because the recorded size can lie.")],
   _giai_nen, '''
limit, ratio = map(int, input().split())
total = 0
for _ in range(int(input())):
    path, packed, real = input().split()
    packed, real = int(packed), int(real)
    if path.startswith("/") or ".." in path.split("/"):
        print("BAD PATH", path)
    elif real > ratio * packed:
        print("BOMB", path)
    elif total + real > limit:
        print("FULL", path)
    else:
        total += real
        print("OK", path)
print("TOTAL", total)
''')


def _quet_bi_mat(r):
    luat = [("demo_", 12), ("tok-", 10), ("key_", 16)][:r.randint(1, 3)]
    chu = "abcdefghijkmnpqrstuvwxyz0123456789"
    def tu():
        d, n = r.choice(luat)
        return r.choice(["timeout", "= 30", "name", "x" * 9, d + "short", d + "".join(r.choice(chu) for _ in range(n)), d + "".join(r.choice(chu) for _ in range(n + 3))])
    dong, moi = [], 0
    for _ in range(r.randint(3, 8)):
        dong.append(r.choice("+++- ") + " ".join(tu() for _ in range(r.randint(1, 3))))
    return f"{len(luat)}\n" + "\n".join(f"{d} {n}" for d, n in luat) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_quet_bi_mat", "sc_git", 2, ("Chặn bí mật trước khi đẩy", "Stop secrets before the push"),
   ("Push protection soát phần thay đổi trước khi nó lên kho. Hãy tìm token theo tiền tố trong những dòng được thêm, và không in lại cả token vào log.",
    "Push protection checks a change before it reaches the repository. Find tokens by prefix in the added lines, and never print the whole token in the log."),
   ("Dòng 1: n, rồi n dòng: tiền tố, độ dài tối thiểu của phần sau tiền tố. Tiếp theo m, rồi m dòng của diff: ký tự đầu là +, - hoặc dấu cách, phần còn lại là nội dung.",
    "Line 1: n, then n lines: a prefix and the minimum length of the part after it. Next m, then m diff lines: the first character is +, - or a space, the rest is the content."),
   ("Dòng của tệp mới được đánh số từ 1, gồm dòng + và dòng dấu cách. Mỗi token trong dòng + in: số dòng, tiền tố, bốn ký tự cuối, dạng 3 demo_...wxyz. Token là một từ (cách nhau dấu cách) bắt đầu bằng tiền tố và có phần sau đủ dài. Dòng cuối: PUSH BLOCKED nếu có token, ngược lại PUSH OK.",
    "Lines of the new file are numbered from 1 and consist of the + and the space lines. For each token in a + line print: line number, prefix, last four characters, as in 3 demo_...wxyz. A token is a word (separated by spaces) that starts with a prefix and is long enough after it. Last line: PUSH BLOCKED if there was a token, otherwise PUSH OK."),
   [("1\ndemo_ 8\n4\n name = shop\n-old demo_aaaabbbbcccc\n+port = 80\n+token demo_abcdefghwxyz", "3 demo_...wxyz\nPUSH BLOCKED")],
   ["1\ntok- 5\n2\n tok-abcdefgh\n+tok-abc"],
   [("Dòng - không thuộc tệp mới nên không làm tăng số dòng.", "A - line is not in the new file, so it does not advance the line number."), ("Một token chỉ khớp một tiền tố: dừng ở tiền tố đầu tiên khớp.", "A token matches one prefix only: stop at the first that fits.")],
   _quet_bi_mat, '''
rules = []
for _ in range(int(input())):
    prefix, size = input().split()
    rules.append((prefix, int(size)))
number, found = 0, False
for _ in range(int(input())):
    line = input()
    if line[:1] == "-":
        continue
    number += 1
    if line[:1] != "+":
        continue
    for word in line[1:].split():
        for prefix, size in rules:
            if word.startswith(prefix) and len(word) - len(prefix) >= size:
                found = True
                print(f"{number} {prefix}...{word[-4:]}")
                break
print("PUSH BLOCKED" if found else "PUSH OK")
''')


def _bo_quyen(r):
    goi, dong, so = ["open", "read", "write", "exec", "bind", "connect"], [], 1
    for _ in range(r.randint(5, 12)):
        p = r.randint(1, so)
        x = r.random()
        if x < 0.25:
            dong.append(f"fork {p}"); so += 1
        elif x < 0.55:
            dong.append(f"limit {p} {' '.join(r.sample(goi, r.randint(1, 4)))}")
        else:
            dong.append(f"call {p} {r.choice(goi)}")
    dong.append(f"call {r.randint(1, so)} {r.choice(goi)}")
    return " ".join(r.sample(goi, r.randint(4, 6))) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_bo_quyen", "sc_he_dieu_hanh", 2, ("Giới hạn chỉ siết thêm", "Restrictions only tighten"),
   ("Một tiến trình tự bỏ bớt quyền trước khi đọc dữ liệu lạ. Quyền đã bỏ thì không lấy lại được, và tiến trình con thừa hưởng giới hạn tại lúc fork. Hãy mô phỏng nhân hệ điều hành.",
    "A process gives up rights before it reads untrusted data. Rights given up never come back, and a child inherits the limits at the moment of the fork. Simulate the kernel."),
   ("Dòng 1: các lời gọi tiến trình 1 được phép lúc đầu. Dòng 2: n. Sau đó n lệnh: fork P (con nhận số kế tiếp), limit P rồi các lời gọi muốn giữ, call P LỜI_GỌI.",
    "Line 1: the calls process 1 may make at first. Line 2: n. Then n commands: fork P (the child gets the next number), limit P and the calls to keep, call P CALL."),
   ("Với mỗi lệnh call in một dòng: P LỜI_GỌI ok hoặc P LỜI_GỌI EPERM. Cuối cùng, mỗi tiến trình một dòng theo số: P: các lời gọi còn được phép theo bảng chữ cái, hoặc none.",
    "For each call command print one line: P CALL ok or P CALL EPERM. At the end, one line per process by number: P: the calls still allowed in alphabetical order, or none."),
   [("open read write exec\n6\nfork 1\nlimit 1 read write\ncall 1 open\ncall 2 exec\nlimit 1 open read\ncall 1 read", "1 open EPERM\n2 exec ok\n1 read ok\n1: read\n2: exec open read write")],
   ["open\n2\nlimit 1 read\ncall 1 open"],
   [("limit là phép giao tập hợp, không phải phép gán.", "limit is a set intersection, not an assignment."), ("fork phải chép tập, không dùng chung một tập.", "fork must copy the set, not share it.")],
   _bo_quyen, '''
allowed = [set(input().split())]
for _ in range(int(input())):
    command, p, *rest = input().split()
    i = int(p) - 1
    if command == "fork":
        allowed.append(set(allowed[i]))
    elif command == "limit":
        allowed[i] &= set(rest)
    else:
        print(p, rest[0], "ok" if rest[0] in allowed[i] else "EPERM")
for i, calls in enumerate(allowed, 1):
    print(f"{i}: {' '.join(sorted(calls)) or 'none'}")
''')


# ==============================================================================
# WEB VÀ KIỂM THỬ: CHẶNG 6–7
# ==============================================================================
def _hoan_tac(r):
    ten = ["an", "binh", "shop"]
    dong = []
    for _ in range(r.randint(1, 4)):
        dong.append("begin")
        for _ in range(r.randint(1, 4)):
            dong.append(r.choice([f"add {r.choice(ten)} {r.randint(-60, 60)}"] * 4 + ["fail"]))
        dong.append("commit")
    if r.random() < 0.3:
        dong.pop()
    return f"{len(ten)}\n" + "\n".join(f"{t} {r.randint(0, 100)}" for t in ten) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_hoan_tac", "sc_owasp", 2, ("Lỗi giữa chừng thì hoàn tác", "Roll back on a fault"),
   ("OWASP A10:2025: một giao dịch hỏng giữa chừng phải trở về trạng thái đầu, không được để tiền mất một nửa. Hãy viết sổ cái đóng khi lỗi.",
    "OWASP A10:2025: a transaction that breaks halfway must return to its starting state, never leave money half moved. Write a ledger that fails closed."),
   ("Dòng 1: n, rồi n dòng: tài khoản, số dư. Tiếp theo m, rồi m lệnh: begin, add TÀI_KHOẢN SỐ (có thể âm), fail (một lỗi bất ngờ), commit. Lệnh luôn đúng cặp begin … commit, trừ giao dịch cuối có thể thiếu commit.",
    "Line 1: n, then n lines: account, balance. Next m, then m commands: begin, add ACCOUNT AMOUNT (may be negative), fail (an unexpected fault), commit. Commands come in begin … commit pairs, except that the last transaction may lack its commit."),
   ("Mỗi giao dịch một dòng: COMMITTED, hoặc ROLLED BACK và lý do đầu tiên gặp phải: fault nếu có fail, overdraft nếu một lệnh add làm số dư âm, unfinished nếu thiếu commit. Sau đó in các tài khoản và số dư theo thứ tự nhập.",
    "One line per transaction: COMMITTED, or ROLLED BACK and the first reason met: fault for a fail, overdraft if an add makes a balance negative, unfinished if the commit is missing. Then print the accounts and balances in input order."),
   [("2\nan 50\nshop 0\n11\nbegin\nadd an -30\nadd shop 30\ncommit\nbegin\nadd an -10\nfail\nadd shop 10\ncommit\nbegin\nadd an -5", "COMMITTED\nROLLED BACK fault\nROLLED BACK unfinished\nan 20\nshop 30")],
   ["1\nan 10\n4\nbegin\nadd an -20\nadd an 50\ncommit"],
   [("Làm trên bản sao; commit mới thay bản thật.", "Work on a copy; only commit replaces the real one."), ("Sau lý do đầu tiên, các lệnh còn lại của giao dịch không còn tác dụng.", "After the first reason the transaction's remaining commands have no effect.")],
   _hoan_tac, '''
real = {}
for _ in range(int(input())):
    name, amount = input().split()
    real[name] = int(amount)
draft = None
for _ in range(int(input())):
    command, *rest = input().split()
    if command == "begin":
        draft, reason = dict(real), None
    elif command == "commit":
        if reason:
            print("ROLLED BACK", reason)
        else:
            real = draft
            print("COMMITTED")
        draft = None
    elif not reason:
        if command == "fail":
            reason = "fault"
        else:
            draft[rest[0]] += int(rest[1])
            if draft[rest[0]] < 0:
                reason = "overdraft"
if draft is not None:
    print("ROLLED BACK", reason or "unfinished")
for name, amount in real.items():
    print(name, amount)
''')


def _ma_tran(r):
    vai, viec = ["guest", "user", "manager", "admin"][:r.randint(2, 4)], ["read", "pay", "delete"][:r.randint(2, 3)]
    o = [(v, x) for v in vai for x in viec]
    phep = [c for c in o if r.random() < 0.4]
    thu = [f"{v} {x} {r.choice([200, 200, 403, 404, 500]) if r.random() < 0.5 else (200 if (v, x) in phep else 403)}" for v, x in r.sample(o, r.randint(2, len(o)))]
    return " ".join(vai) + "\n" + " ".join(viec) + f"\n{len(phep)}" + "".join(f"\n{v} {x}" for v, x in phep) + f"\n{len(thu)}\n" + "\n".join(thu)


nc("sv_ma_tran", "sc_truy_cap", 2, ("Ma trận truy cập", "The access matrix"),
   ("Liệt kê ô được phép; mọi ô còn lại phải bị từ chối. So kết quả gọi thử với ma trận để tìm lỗ hổng, chỗ hỏng và ô chưa ai thử.",
    "List the allowed cells; every other cell must be refused. Compare trial calls with the matrix to find holes, breakage and cells nobody tried."),
   ("Dòng 1: các vai trò. Dòng 2: các hành động. Dòng 3: n, rồi n dòng VAI HÀNH_ĐỘNG được phép. Tiếp theo m, rồi m dòng: VAI HÀNH_ĐỘNG MÃ_HTTP, mỗi ô nhiều nhất một lần.",
    "Line 1: the roles. Line 2: the actions. Line 3: n, then n allowed lines ROLE ACTION. Next m, then m lines: ROLE ACTION HTTP_STATUS, each cell at most once."),
   ("Duyệt theo vai trò rồi hành động, in một dòng cho mỗi ô có vấn đề: HOLE nếu không được phép mà mã là 200; BROKEN nếu được phép mà mã khác 200; ERROR nếu không được phép mà mã không phải 200, 403 hay 404; UNTESTED nếu chưa thử. Theo sau là vai trò và hành động. Nếu không có ô nào, in ALL GOOD.",
    "Go through roles, then actions, and print one line per cell with a problem: HOLE if not allowed but the status is 200; BROKEN if allowed but the status is not 200; ERROR if not allowed and the status is not 200, 403 or 404; UNTESTED if not tried. Follow with the role and the action. If there are none, print ALL GOOD."),
   [("user admin\nread delete\n2\nuser read\nadmin read\n3\nuser read 200\nuser delete 200\nadmin read 500", "HOLE user delete\nBROKEN admin read\nUNTESTED admin delete")],
   ["user\nread\n1\nuser read\n1\nuser read 200"],
   [("Duyệt cả lưới, không chỉ duyệt các ô đã thử.", "Walk the whole grid, not only the cells that were tried."), ("Mã 500 ở ô bị cấm đáng ngờ: yêu cầu đã đi quá chỗ kiểm tra quyền.", "A 500 on a forbidden cell is suspicious: the request got past the permission check.")],
   _ma_tran, '''
roles, actions = input().split(), input().split()
allowed = {tuple(input().split()) for _ in range(int(input()))}
seen = {}
for _ in range(int(input())):
    role, action, status = input().split()
    seen[role, action] = int(status)
good = True
for role in roles:
    for action in actions:
        status = seen.get((role, action))
        if status is None:
            word = "UNTESTED"
        elif (role, action) in allowed:
            word = None if status == 200 else "BROKEN"
        elif status == 200:
            word = "HOLE"
        else:
            word = None if status in (403, 404) else "ERROR"
        if word:
            good = False
            print(word, role, action)
if good:
    print("ALL GOOD")
''')


def _pham_vi(r):
    def mang():
        return f"10.{r.randint(20, 21)}.{r.randint(0, 3) * 64}.0/{r.choice([8, 16, 18, 20, 24, 32])}"
    dong = [f"{r.choice(['allow', 'allow', 'deny'])} {mang()}" for _ in range(r.randint(1, 5))]
    ip = [f"10.{r.randint(20, 21)}.{r.choice([0, 1, 5, 64, 70, 128, 200])}.{r.choice([0, 1, 9, 255])}" for _ in range(r.randint(3, 6))]
    return f"{len(dong)}\n" + "\n".join(dong) + f"\n{len(ip)}\n" + "\n".join(ip)


nc("sv_pham_vi", "sc_kiem_thu", 2, ("Trong phạm vi hợp đồng hay không", "Inside the contract's scope or not"),
   ("Công cụ kiểm thử phải tự từ chối máy nằm ngoài phạm vi. Mạng bị loại trừ luôn thắng mạng được phép, kể cả khi rộng hơn.",
    "A testing tool must refuse machines outside the scope by itself. An excluded network always beats an allowed one, even when it is wider."),
   ("Dòng 1: n, rồi n dòng: allow hoặc deny, và một mạng dạng A.B.C.D/P. Các bit sau phần P có thể khác 0 và bị bỏ qua. Tiếp theo m, rồi m địa chỉ IPv4.",
    "Line 1: n, then n lines: allow or deny, and a network A.B.C.D/P. Bits after the first P may be non-zero and are ignored. Next m, then m IPv4 addresses."),
   ("Mỗi địa chỉ một dòng: địa chỉ, rồi IN SCOPE, hoặc EXCLUDED BY mạng deny đầu tiên khớp, hoặc NOT IN SCOPE.", "One line per address: the address, then IN SCOPE, or EXCLUDED BY the first matching deny network, or NOT IN SCOPE."),
   [("2\nallow 10.20.0.0/16\ndeny 10.20.5.0/24\n3\n10.20.1.9\n10.20.5.7\n10.21.0.1", "10.20.1.9 IN SCOPE\n10.20.5.7 EXCLUDED BY 10.20.5.0/24\n10.21.0.1 NOT IN SCOPE")],
   ["2\nallow 10.1.2.3/32\ndeny 10.0.0.0/8\n1\n10.1.2.3", "1\nallow 1.2.3.4/0\n1\n200.1.1.1"],
   [("Đổi IPv4 thành số 32 bit rồi so phần đầu: a >> (32 - p) == b >> (32 - p).", "Turn IPv4 into a 32-bit number and compare the top part: a >> (32 - p) == b >> (32 - p)."), ("Xét mọi luật deny trước, rồi mới tới allow.", "Look at all deny rules first, then at the allow rules.")],
   _pham_vi, '''
def number(ip):
    a, b, c, d = map(int, ip.split("."))
    return a << 24 | b << 16 | c << 8 | d

def inside(ip, net):
    base, bits = net.split("/")
    shift = 32 - int(bits)
    return number(ip) >> shift == number(base) >> shift

rules = [input().split() for _ in range(int(input()))]
for _ in range(int(input())):
    ip = input()
    deny = next((net for kind, net in rules if kind == "deny" and inside(ip, net)), None)
    if deny:
        print(ip, "EXCLUDED BY", deny)
    elif any(kind == "allow" and inside(ip, net) for kind, net in rules):
        print(ip, "IN SCOPE")
    else:
        print(ip, "NOT IN SCOPE")
''')


def _han_va(r):
    ten = r.sample(["vpn", "printer", "wiki", "shop", "mail", "db", "router", "build"], r.randint(2, 7))
    yn = lambda: r.choice(["yes", "no"])
    return f"{r.randint(5, 40)}\n{len(ten)}\n" + "\n".join(f"{t} {r.randint(0, 20)} {yn()} {yn()} {yn()} {r.choice(['total', 'partial'])}" for t in ten)


nc("sv_han_va", "sc_uu_tien", 2, ("Vá cái nào trước?", "Which one do we patch first?"),
   ("Áp dụng bảng thời hạn của chỉ thị CISA BOD 26-04: máy có phơi ra Internet không, lỗ hổng có trong danh mục KEV không, có tự động hoá được không, chiếm được toàn quyền hay một phần.",
    "Apply the timeline table of CISA directive BOD 26-04: is the machine exposed to the Internet, is the hole in the KEV catalogue, can it be automated, does it give total or partial control."),
   ("Dòng 1: hôm nay là ngày số mấy. Dòng 2: n. Sau đó n dòng: máy, ngày phát hiện, phơi ra ngoài, trong KEV, tự động hoá được (yes hoặc no), total hoặc partial. Bảng (phơi ra, KEV, tự động → total / partial): yyy 3+ / 3; yyn 3+ / 14; yny 3 / 14; ynn 14 / 60; nyy 3+ / 14; nyn 14 / 14; nny 60 / 60; nnn chờ nâng cấp. Dấu + nghĩa là phải điều tra máy.",
    "Line 1: today's day number. Line 2: n. Then n lines: machine, day found, exposed, in KEV, automatable (yes or no), total or partial. Table (exposed, KEV, automatable → total / partial): yyy 3+ / 3; yyn 3+ / 14; yny 3 / 14; ynn 14 / 60; nyy 3+ / 14; nyn 14 / 14; nny 60 / 60; nnn wait for the upgrade. A + means the machine must be investigated."),
   ("Các máy xếp theo hạn (ngày phát hiện + số ngày), rồi theo tên: TÊN DUE ngày, thêm TRIAGE nếu có dấu +, thêm OVERDUE nếu hạn nhỏ hơn hôm nay. Máy chờ nâng cấp in TÊN NEXT UPGRADE ở cuối, theo tên.",
    "Machines ordered by due day (day found + days), then by name: NAME DUE day, plus TRIAGE if there is a +, plus OVERDUE if the due day is before today. Machines waiting for the upgrade print NAME NEXT UPGRADE at the end, by name."),
   [("10\n4\nvpn 5 yes yes yes total\nshop 1 yes yes no partial\nwiki 2 no no yes total\nprinter 1 no no no total", "vpn DUE 8 TRIAGE OVERDUE\nshop DUE 15\nwiki DUE 62\nprinter NEXT UPGRADE")],
   ["3\n1\na 0 yes no yes total"],
   [("Đưa bảng vào từ điển với khoá ba ký tự như yny.", "Put the table in a dictionary with three-letter keys such as yny."), ("Hạn rơi đúng hôm nay thì chưa quá hạn.", "Due today is not overdue yet.")],
   _han_va, '''
TABLE = {"yyy": ("3+", "3"), "yyn": ("3+", "14"), "yny": ("3", "14"), "ynn": ("14", "60"),
         "nyy": ("3+", "14"), "nyn": ("14", "14"), "nny": ("60", "60")}
today = int(input())
due, later = [], []
for _ in range(int(input())):
    name, found, *flags, control = input().split()
    key = "".join(f[0] for f in flags)
    if key == "nnn":
        later.append(name)
        continue
    limit = TABLE[key][control == "partial"]
    due.append((int(found) + int(limit.rstrip("+")), name, " TRIAGE" if "+" in limit else ""))
for day, name, triage in sorted(due):
    print(f"{name} DUE {day}{triage}{' OVERDUE' if day < today else ''}")
for name in sorted(later):
    print(name, "NEXT UPGRADE")
''')


# ==============================================================================
# GIÁM SÁT VÀ ỨNG PHÓ: CHẶNG 8, 10, 11
# ==============================================================================
def _chuan_hoa(r):
    dong = []
    for _ in range(r.randint(3, 8)):
        ai, ip, gio = r.choice(["an", "binh", "admin", "lan"]), f"10.0.0.{r.randint(1, 4)}", f"{r.randint(8, 20):02}:{r.randint(0, 59):02}"
        dong.append(r.choice([f"{gio}{r.choice(['+07:00', '+00:00', '-05:30'])} ssh {r.choice(['Failed', 'Accepted'])} {ai} {ip}",
                              f"ip={ip};user={ai};time={gio}Z;result={r.choice(['ok', 'denied'])}", f"{gio} kernel: link up"][:3] if r.random() < 0.9 else ["??"]))
    return f"{len(dong)}\n" + "\n".join(dong)


nc("sv_chuan_hoa", "sc_siem", 3, ("Đưa log về một dạng", "Bring logs to one shape"),
   ("SIEM chỉ so được sự kiện khi chúng cùng tên trường và cùng múi giờ. Hãy đọc hai định dạng, đổi giờ về UTC, xếp thứ tự và đếm dòng không đọc được.",
    "A SIEM can compare events only when they share field names and a time zone. Read two formats, convert the time to UTC, sort, and count the lines you could not read."),
   ("Dòng 1: n. Sau đó n dòng log. Dạng 1: HH:MM±hh:mm ssh Failed hoặc Accepted NGƯỜI IP. Dạng 2: các cặp khoá=giá trị cách nhau dấu ;, thứ tự bất kỳ, có time=HH:MMZ, user, ip, result=ok hoặc denied. Dòng khác là không đọc được. Mọi sự kiện cùng một ngày UTC.",
    "Line 1: n. Then n log lines. Format 1: HH:MM±hh:mm ssh Failed or Accepted USER IP. Format 2: key=value pairs separated by ;, in any order, with time=HH:MMZ, user, ip, result=ok or denied. Any other line is unreadable. All events fall on one UTC day."),
   ("Các sự kiện xếp theo giờ UTC, cùng giờ thì giữ thứ tự nhập: HH:MM NGƯỜI IP success hoặc failure. Dòng cuối: UNPARSED và số dòng không đọc được.", "Events ordered by UTC time, keeping input order on ties: HH:MM USER IP success or failure. Last line: UNPARSED and the number of unreadable lines."),
   [("4\n09:00+07:00 ssh Failed lan 10.0.0.9\nuser=lan;ip=10.0.0.9;result=ok;time=02:05Z\n08:50 kernel: link up\n08:58+07:00 ssh Failed admin 10.0.0.9", "01:58 admin 10.0.0.9 failure\n02:00 lan 10.0.0.9 failure\n02:05 lan 10.0.0.9 success\nUNPARSED 1")],
   ["1\n09:00-05:30 ssh Accepted an 10.0.0.1"],
   [("UTC = giờ địa phương − độ lệch. +07:00 thì trừ 7 giờ, -05:30 thì cộng.", "UTC = local time − offset. Subtract 7 hours for +07:00, add for -05:30."), ("Sắp xếp ổn định giữ nguyên thứ tự nhập khi cùng giờ.", "A stable sort keeps input order for equal times.")],
   _chuan_hoa, '''
def minutes(text):
    return int(text[:2]) * 60 + int(text[3:5])

events, bad = [], 0
for _ in range(int(input())):
    line = input()
    words = line.split()
    if len(words) == 5 and words[1] == "ssh":
        stamp, _, result, user, ip = words
        offset = minutes(stamp[6:]) * (1 if stamp[5] == "+" else -1)
        events.append((minutes(stamp) - offset, user, ip, result == "Accepted"))
    elif "time=" in line:
        f = dict(pair.split("=") for pair in line.split(";"))
        events.append((minutes(f["time"]), f["user"], f["ip"], f["result"] == "ok"))
    else:
        bad += 1
for t, user, ip, ok in sorted(events, key=lambda e: e[0]):
    print(f"{t // 60:02}:{t % 60:02} {user} {ip} {'success' if ok else 'failure'}")
print("UNPARSED", bad)
''')


def _sigma(r):
    cha, con, lenh = ["/usr/sbin/nginx", "/usr/sbin/sshd", "/usr/bin/cron", "/opt/NGINX"], ["/bin/sh", "/usr/bin/bash", "/usr/bin/python3", "/bin/ls"], ["id", "/opt/backup/run.sh", "curl http://x", "-c whoami"]
    luat = [f"selection parent|endswith {r.choice(['/nginx', '/nginx,/cron', '/sshd', '/cron'])}"]
    if r.random() < 0.8:
        luat.append(f"selection image|endswith {r.choice(['/sh,/bash', 'sh', '/ls', '/sh'])}")
    if r.random() < 0.7:
        luat.append(r.choice(["filter cmd|contains backup", "filter cmd|contains|all curl,http", "filter cmd|startswith /opt", "filter image /bin/sh"]))
    dong = [f"parent={r.choice(cha)};image={r.choice(con)};cmd={r.choice(lenh)}" for _ in range(r.randint(3, 7))]
    return f"{len(luat)}\n" + "\n".join(luat) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_sigma", "sc_luat", 3, ("Bộ máy chạy luật kiểu Sigma", "An engine for Sigma-style rules"),
   ("Trong một khối, các dòng nối bằng AND; các giá trị cách nhau dấu phẩy nối bằng OR, trừ khi có bộ đổi all. Luật nổ khi khối selection đúng và khối filter không đúng.",
    "Within a block, lines are joined by AND; values separated by commas are joined by OR unless the modifier all is present. The rule fires when the selection block holds and the filter block does not."),
   ("Dòng 1: n, rồi n dòng: selection hoặc filter, trường kèm bộ đổi, các giá trị. Bộ đổi: endswith, startswith, contains, có thể thêm |all; không có bộ đổi là bằng nhau. So không phân biệt hoa thường. Luôn có selection, filter có thể không có. Tiếp theo m, rồi m sự kiện dạng trường=giá trị cách nhau dấu ;. Trường thiếu coi như chuỗi rỗng.",
    "Line 1: n, then n lines: selection or filter, a field with modifiers, the values. Modifiers: endswith, startswith, contains, optionally followed by |all; without a modifier it means equal. Comparison ignores case. There is always a selection, the filter may be absent. Next m, then m events as field=value separated by ;. A missing field counts as an empty string."),
   ("Mỗi sự kiện một dòng: số thứ tự từ 1, rồi ALERT, FILTERED (selection đúng nhưng filter cũng đúng) hoặc -. Dòng cuối: số ALERT.", "One line per event: its number from 1, then ALERT, FILTERED (the selection holds but so does the filter) or -. Last line: the number of ALERTs."),
   [("3\nselection parent|endswith /nginx,/php-fpm\nselection image|endswith /sh,/bash\nfilter cmd|contains backup\n3\nparent=/usr/sbin/NGINX;image=/bin/sh;cmd=id\nparent=/usr/sbin/nginx;image=/bin/bash;cmd=/opt/backup/run.sh\nparent=/usr/sbin/sshd;image=/bin/bash;cmd=-bash", "1 ALERT\n2 FILTERED\n3 -\n1")],
   ["1\nselection cmd|contains|all a,b\n2\ncmd=xaxb\ncmd=a"],
   [("Không có dòng filter nào thì khối filter không bao giờ đúng; cẩn thận vì all([]) là True.", "With no filter lines the filter never holds; careful, all([]) is True."), ("Tách trường bằng split(\"|\"), phần đầu là tên.", "Split the field on \"|\"; the first part is the name.")],
   _sigma, '''
blocks = {"selection": [], "filter": []}
for _ in range(int(input())):
    block, field, values = input().split(maxsplit=2)
    blocks[block].append((field.split("|"), values.lower().split(",")))

def holds(block, event):
    for (field, *mods), values in blocks[block]:
        have = event.get(field, "").lower()
        if "endswith" in mods:
            hits = [have.endswith(v) for v in values]
        elif "startswith" in mods:
            hits = [have.startswith(v) for v in values]
        elif "contains" in mods:
            hits = [v in have for v in values]
        else:
            hits = [have == v for v in values]
        if not (all(hits) if "all" in mods else any(hits)):
            return False
    return bool(blocks[block])

alerts = 0
for i in range(1, int(input()) + 1):
    event = dict(pair.split("=", 1) for pair in input().split(";"))
    if not holds("selection", event):
        print(i, "-")
    elif holds("filter", event):
        print(i, "FILTERED")
    else:
        alerts += 1
        print(i, "ALERT")
print(alerts)
''')


nc("sv_bao_nham", "sc_luat", 1, ("Bao nhiêu cảnh báo là thật?", "How many alerts are real?"),
   ("Tấn công rất hiếm, nên một luật nghe có vẻ chính xác vẫn có thể chôn đội trực dưới báo nhầm. Hãy tính trước khi bật luật.",
    "Attacks are very rare, so a rule that sounds accurate can still bury the team under false alarms. Work it out before switching the rule on."),
   ("Một dòng: số sự kiện bình thường mỗi ngày, số sự kiện tấn công mỗi ngày, phần trăm tấn công bị bắt, số báo nhầm trên 100000 sự kiện bình thường, số cảnh báo đội trực xem được mỗi ngày.",
    "One line: normal events a day, attack events a day, the percentage of attacks caught, false alarms per 100000 normal events, alerts the team can read in a day."),
   ("Dòng 1: REAL số tấn công bắt được (làm tròn xuống). Dòng 2: FALSE số báo nhầm (làm tròn xuống). Dòng 3: PRECISION phần nghìn cảnh báo là thật (làm tròn xuống), 0 nếu không có cảnh báo. Dòng 4: USABLE nếu tổng cảnh báo không vượt sức đội trực, ngược lại TOO NOISY.",
    "Line 1: REAL attacks caught (rounded down). Line 2: FALSE false alarms (rounded down). Line 3: PRECISION real alerts per thousand alerts (rounded down), 0 if there are none. Line 4: USABLE if the total does not exceed what the team can read, otherwise TOO NOISY."),
   [("1000000 10 90 1000 200", "REAL 9\nFALSE 10000\nPRECISION 0\nTOO NOISY"), ("1000000 10 90 1 200", "REAL 9\nFALSE 10\nPRECISION 473\nUSABLE")],
   ["0 0 50 10 5"],
   [("Dùng chia nguyên //, không cần số thực.", "Use integer division //; no floating point is needed."), ("Nhân với 1000 trước khi chia.", "Multiply by 1000 before dividing.")],
   lambda r: f"{r.choice([10000, 200000, 1000000, 5000000])} {r.randint(0, 60)} {r.choice([30, 60, 90, 100])} {r.choice([1, 3, 10, 100, 1000])} {r.choice([20, 100, 400])}", '''
normal, attacks, caught, per100k, capacity = map(int, input().split())
real = attacks * caught // 100
false = normal * per100k // 100000
total = real + false
print("REAL", real)
print("FALSE", false)
print("PRECISION", real * 1000 // total if total else 0)
print("USABLE" if total <= capacity else "TOO NOISY")
''')


def _rai_mk(r):
    t, dong = 0, []
    nguoi = ["an", "binh", "chi", "dung", "giang", "hoa", "lan"]
    for _ in range(r.randint(8, 25)):
        t += r.randint(0, 12)
        dong.append(f"{t} 10.0.0.{r.choice([1, 1, 1, 2, 3])} {r.choice(nguoi)} {r.choice(['fail', 'fail', 'fail', 'ok'])}")
    return f"{r.choice([20, 30, 60])} {r.randint(2, 5)}\n{len(dong)}\n" + "\n".join(dong)


nc("sv_rai_mk", "sc_tuong_quan", 3, ("Phát hiện rải mật khẩu", "Detect password spraying"),
   ("Kẻ rải mật khẩu thử một mật khẩu trên nhiều tài khoản, nên mỗi tài khoản chỉ sai một lần. Hãy đếm số tài khoản khác nhau bị sai từ cùng một nguồn trong cửa sổ trượt.",
    "A sprayer tries one password on many accounts, so each account fails only once. Count the distinct accounts that fail from one source within a sliding window."),
   ("Dòng 1: độ dài cửa sổ W (giây), ngưỡng K. Dòng 2: n. Sau đó n dòng theo thứ tự thời gian: T IP NGƯỜI fail hoặc ok. Cửa sổ tại T gồm các sự kiện có giờ lớn hơn T−W và không quá T.",
    "Line 1: the window length W (seconds), the threshold K. Line 2: n. Then n lines in time order: T IP USER fail or ok. The window at T holds the events with time greater than T−W and at most T."),
   ("Khi một IP có từ K tài khoản khác nhau bị fail trong cửa sổ, in T IP rồi các tài khoản đó theo bảng chữ cái; chỉ báo lần đầu cho mỗi IP. Sau đó, mỗi lần ok từ một IP đã bị báo, in COMPROMISED NGƯỜI T. Nếu không có gì, in QUIET.",
    "When an IP has at least K distinct failing accounts in the window, print T IP and those accounts in alphabetical order; report each IP only the first time. After that, for each ok from a reported IP print COMPROMISED USER T. If nothing is printed, print QUIET."),
   [("60 3\n6\n0 10.0.0.1 an fail\n5 10.0.0.1 binh fail\n8 10.0.0.2 an fail\n9 10.0.0.1 chi fail\n12 10.0.0.1 lan ok\n13 10.0.0.2 an ok", "9 10.0.0.1 an binh chi\nCOMPROMISED lan 12")],
   ["10 2\n2\n0 10.0.0.1 an fail\n10 10.0.0.1 binh fail", "10 2\n2\n0 10.0.0.1 an fail\n9 10.0.0.1 an fail"],
   [("Mỗi IP giữ một hàng đợi các lần sai; bỏ ở đầu những lần đã cũ.", "Keep a queue of failures per IP; drop the old ones from the front."), ("Đếm tập tài khoản trong hàng đợi, không đếm số lần sai.", "Count the set of accounts in the queue, not the number of failures.")],
   _rai_mk, '''
from collections import defaultdict, deque

W, K = map(int, input().split())
recent, flagged, quiet = defaultdict(deque), set(), True
for _ in range(int(input())):
    t, ip, user, result = input().split()
    t = int(t)
    if result == "ok":
        if ip in flagged:
            quiet = False
            print("COMPROMISED", user, t)
        continue
    box = recent[ip]
    box.append((t, user))
    while box[0][0] <= t - W:
        box.popleft()
    users = {u for _, u in box}
    if len(users) >= K and ip not in flagged:
        flagged.add(ip)
        quiet = False
        print(t, ip, *sorted(users))
if quiet:
    print("QUIET")
''')


def _chuoi_su_kien(r):
    loai = ["fail", "login", "newkey", "logoff"]
    mau = r.sample(loai, r.randint(2, 4))
    t, dong = 0, []
    for _ in range(r.randint(6, 18)):
        t += r.randint(1, 15)
        dong.append(f"{t} {r.choice(['an', 'an', 'lan'])} {r.choice(mau + loai)}")
    return f"{r.choice([30, 60, 90])} {' '.join(mau)}\n{len(dong)}\n" + "\n".join(dong)


nc("sv_chuoi_su_kien", "sc_tuong_quan", 3, ("Chuỗi sự kiện đúng thứ tự", "Events in the right order"),
   ("Đăng nhập sai, rồi đăng nhập được, rồi tạo khoá mới: từng việc là bình thường, cả chuỗi trong một phút thì không. Hãy tìm lần đầu chuỗi hoàn thành cho mỗi người, giống temporal_ordered của Sigma.",
    "A failed login, then a login, then a new key: each is normal, the whole sequence within a minute is not. Find the first time the sequence completes for each user, like Sigma's temporal_ordered."),
   ("Dòng 1: khoảng thời gian W, rồi các loại sự kiện theo thứ tự, mỗi loại một lần. Dòng 2: n. Sau đó n dòng theo thứ tự thời gian: T NGƯỜI LOẠI, các T khác nhau. Giữa các bước có thể có sự kiện khác.",
    "Line 1: the time span W, then the event types in order, each once. Line 2: n. Then n lines in time order: T USER TYPE, all T different. Other events may come between the steps."),
   ("Mỗi người có chuỗi hoàn thành trong W (giờ bước cuối − giờ bước đầu không quá W) in một dòng ở lần đầu: NGƯỜI giờ bước đầu giờ bước cuối, chọn bước đầu muộn nhất có thể. Nếu không có ai, in NONE.",
    "For each user whose sequence completes within W (last step's time − first step's time at most W) print one line the first time: USER first-step time last-step time, choosing the latest possible first step. If there is nobody, print NONE."),
   [("60 fail login newkey\n6\n0 an fail\n50 an fail\n55 an login\n60 lan login\n70 an logoff\n100 an newkey", "an 50 100")],
   ["10 a b\n2\n0 an a\n11 an b", "10 a b\n2\n0 an b\n5 an a"],
   [("Với mỗi người, giữ start[i]: bước đầu muộn nhất của một chuỗi đã xong i bước.", "For each user keep start[i]: the latest first step of a sequence that has completed i steps."), ("Gặp loại thứ i thì start[i] = start[i-1]; loại đầu tiên thì start = T. Không cần thử mọi tổ hợp.", "On type i set start[i] = start[i-1]; on the first type start = T. No need to try every combination.")],
   _chuoi_su_kien, '''
W, *steps = input().split()
W = int(W)
start, done = {}, set()
for _ in range(int(input())):
    t, user, kind = input().split()
    t = int(t)
    if kind not in steps:
        continue
    i = steps.index(kind)
    begin = t if i == 0 else start.get((user, i - 1))
    if begin is None:
        continue
    start[user, i] = begin
    if i == len(steps) - 1 and t - begin <= W and user not in done:
        done.add(user)
        print(user, begin, t)
if not done:
    print("NONE")
''')


def _ban_kinh(r):
    may, khoa = ["laptop", "web", "ci", "db", "mail", "backup"][:r.randint(3, 6)], ["deploy", "dbpass", "admin", "mailkey", "s3"][:r.randint(2, 5)]
    dong = [f"{r.choice(['stores', 'stores', 'opens'])} {r.choice(may)} {r.choice(khoa)}" for _ in range(r.randint(3, 10))]
    dong = [d if d.startswith("stores") else "opens " + " ".join(d.split()[:0:-1]) for d in dong]
    return f"{len(dong)}\n" + "\n".join(dong) + "\n" + " ".join(r.sample(may, r.choice([1, 1, 2])))


nc("sv_ban_kinh", "sc_ung_pho", 3, ("Bán kính thiệt hại", "The blast radius"),
   ("Máy bị chiếm thì mọi bí mật trên máy đó coi như lộ; bí mật lộ thì mọi máy nó mở được coi như đã bị chạm tới. Hãy tính hết trước khi dọn, để không sót cửa nào.",
    "When a machine is taken, every secret on it counts as leaked; when a secret leaks, every machine it opens counts as reached. Work it all out before cleaning so that no door is missed."),
   ("Dòng 1: n. Sau đó n dòng: stores MÁY BÍ_MẬT hoặc opens BÍ_MẬT MÁY. Dòng cuối: các máy chắc chắn đã bị chiếm.", "Line 1: n. Then n lines: stores MACHINE SECRET or opens SECRET MACHINE. Last line: the machines known to be taken."),
   ("Dòng 1: ROTATE và các bí mật phải đổi theo bảng chữ cái, hoặc none. Dòng 2: REBUILD và các máy đã bị chiếm hoặc có thể bị chạm tới theo bảng chữ cái. Dòng 3: ROUNDS và số lượt lan (mỗi lượt: lấy mọi bí mật trên các máy đã biết, rồi thêm mọi máy chúng mở được) cho tới khi không thêm máy mới; lượt không thêm máy nào thì không tính.",
    "Line 1: ROTATE and the secrets to change in alphabetical order, or none. Line 2: REBUILD and the machines taken or reachable in alphabetical order. Line 3: ROUNDS and the number of spreading rounds (each round: take every secret on the known machines, then add every machine they open) until no machine is added; a round that adds none does not count."),
   [("5\nstores laptop deploy\nopens deploy ci\nstores ci dbpass\nopens dbpass db\nstores mail mailkey\nlaptop", "ROTATE dbpass deploy\nREBUILD ci db laptop\nROUNDS 2")],
   ["1\nstores web admin\ndb"],
   [("Lặp theo lượt với hai tập: máy và bí mật.", "Iterate in rounds with two sets: machines and secrets."), ("Máy thêm ở lượt cuối vẫn phải lấy bí mật của nó.", "Secrets on machines added in the last round still count.")],
   _ban_kinh, '''
stores, opens = [], []
for _ in range(int(input())):
    kind, a, b = input().split()
    (stores if kind == "stores" else opens).append((a, b))
machines = set(input().split())
rounds = 0
while True:
    secrets = {s for m, s in stores if m in machines}
    reached = {m for s, m in opens if s in secrets} - machines
    if not reached:
        break
    machines |= reached
    rounds += 1
print("ROTATE", *(sorted(secrets) or ["none"]))
print("REBUILD", *sorted(machines))
print("ROUNDS", rounds)
''')


def _dong_thoi_gian(r):
    may = ["laptop", "vpn", "web", "db"][:r.randint(2, 4)]
    viec = ["macro", "login", "newkey", "download", "logoff", "delete"]
    dong = [f"{r.choice(may)} {r.randint(8, 11):02}:{r.randint(0, 59):02}:{r.randint(0, 59):02} {v}" for v in r.sample(viec, r.randint(2, 6))]
    return f"{len(may)}\n" + "\n".join(f"{m} {r.choice([0, 0, r.randint(-400, 400)])}" for m in may) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_dong_thoi_gian", "sc_bang_chung", 2, ("Dòng thời gian khi đồng hồ sai", "A timeline with wrong clocks"),
   ("Mỗi máy có đồng hồ lệch một chút. Ghép log mà không chỉnh thì thứ tự sự kiện bị đảo và kết luận điều tra sai theo.",
    "Each machine's clock is slightly off. Merge the logs without correcting and the order of events flips, and the conclusion with it."),
   ("Dòng 1: n, rồi n dòng: máy, số giây đồng hồ chạy nhanh so với giờ chuẩn (âm là chậm). Tiếp theo m, rồi m dòng: máy, giờ ghi trong log HH:MM:SS, sự kiện. Mọi giờ sau khi chỉnh vẫn trong ngày.",
    "Line 1: n, then n lines: machine, how many seconds its clock is ahead of true time (negative means behind). Next m, then m lines: machine, logged time HH:MM:SS, event. All corrected times stay within the day."),
   ("Các sự kiện theo giờ chuẩn, cùng giờ thì giữ thứ tự nhập: HH:MM:SS MÁY SỰ_KIỆN. Dòng cuối: MOVED và số sự kiện có vị trí khác với khi xếp theo giờ chưa chỉnh.",
    "Events ordered by true time, keeping input order on ties: HH:MM:SS MACHINE EVENT. Last line: MOVED and the number of events whose position differs from sorting by the uncorrected time."),
   [("2\nlaptop -185\nvpn 40\n3\nvpn 02:07:00 login\nlaptop 02:03:31 macro\nlaptop 02:05:02 download", "02:06:20 vpn login\n02:06:36 laptop macro\n02:08:07 laptop download\nMOVED 3")],
   ["1\nweb 0\n1\nweb 10:00:00 login"],
   [("Giờ chuẩn = giờ ghi − độ nhanh.", "True time = logged time − how far ahead the clock is."), ("Đổi ra giây, tính, rồi đổi lại.", "Convert to seconds, compute, convert back.")],
   _dong_thoi_gian, '''
ahead = {}
for _ in range(int(input())):
    machine, seconds = input().split()
    ahead[machine] = int(seconds)
rows = []
for i in range(int(input())):
    machine, clock, event = input().split()
    h, m, s = map(int, clock.split(":"))
    logged = h * 3600 + m * 60 + s
    rows.append((i, logged, logged - ahead[machine], machine, event))
before = sorted(rows, key=lambda r: r[1])
after = sorted(rows, key=lambda r: r[2])
for _, _, t, machine, event in after:
    print(f"{t // 3600:02}:{t // 60 % 60:02}:{t % 60:02} {machine} {event}")
print("MOVED", sum(a != b for a, b in zip(before, after)))
''')


def _kich_ban(r):
    t, dong = 0, []
    for _ in range(r.randint(5, 14)):
        t += r.choice([0, 1, 5, 60, 300])
        dong.append(f"{t} a{r.randint(1, 12)} 10.0.0.{r.randint(1, 7)} {r.choice([20, 50, 70, 80, 90])}")
    return f"{r.choice([50, 70])} {r.randint(1, 3)} 600 {r.choice([600, 3600])}\n10.0.0.1\n{len(dong)}\n" + "\n".join(dong)


nc("sv_kich_ban", "sc_tu_dong", 3, ("Kịch bản chặn IP có phanh", "An IP-blocking playbook with brakes"),
   ("Tự động chặn nhanh hơn người, nhưng một luật sai cũng chặn nhanh hơn người. Hãy viết kịch bản có bốn cái phanh: không lặp, danh sách không được chạm, giới hạn nhịp và tự hết hạn.",
    "Automation blocks faster than people do, but so does a wrong rule. Write a playbook with four brakes: no repeats, a never-touch list, a rate limit and automatic expiry."),
   ("Dòng 1: điểm tối thiểu S, số lần chặn tối đa K trong cửa sổ W giây, thời hạn chặn L giây. Dòng 2: các IP không được chặn. Dòng 3: n. Sau đó n cảnh báo theo thời gian: T MÃ IP ĐIỂM.",
    "Line 1: the minimum score S, the maximum number of blocks K within a window of W seconds, the block time L seconds. Line 2: IPs that must never be blocked. Line 3: n. Then n alerts in time order: T ID IP SCORE."),
   ("Mỗi cảnh báo một dòng: mã, rồi lý do đầu tiên đúng: DUPLICATE (mã đã gặp); IGNORE (điểm nhỏ hơn S); ASK protected (IP không được chặn); ALREADY BLOCKED (còn hạn: T nhỏ hơn lúc chặn + L); ASK rate (đã có K lần chặn với giờ lớn hơn T−W); còn lại BLOCK UNTIL T+L. Dòng cuối: số lần BLOCK.",
    "One line per alert: its id, then the first reason that holds: DUPLICATE (id seen before); IGNORE (score below S); ASK protected (the IP must not be blocked); ALREADY BLOCKED (still in force: T is less than block time + L); ASK rate (there are already K blocks with time greater than T−W); otherwise BLOCK UNTIL T+L. Last line: the number of BLOCKs."),
   [("50 2 600 3600\n10.0.0.1\n7\n0 a1 10.0.0.9 80\n0 a1 10.0.0.9 80\n5 a2 10.0.0.1 90\n6 a3 10.0.0.9 90\n7 a4 10.0.0.8 50\n8 a5 10.0.0.7 90\n600 a6 10.0.0.6 90",
     "a1 BLOCK UNTIL 3600\na1 DUPLICATE\na2 ASK protected\na3 ALREADY BLOCKED\na4 BLOCK UNTIL 3607\na5 ASK rate\na6 BLOCK UNTIL 4200\n3")],
   ["50 1 10 5\n10.0.0.1\n2\n0 a 10.0.0.2 60\n5 b 10.0.0.2 60"],
   [("Ghi lại giờ của mọi lần BLOCK để đếm trong cửa sổ.", "Record the time of every BLOCK to count within the window."), ("Mã bị bỏ qua vì điểm thấp vẫn tính là đã gặp.", "An id ignored for a low score still counts as seen.")],
   _kich_ban, '''
S, K, W, L = map(int, input().split())
never = set(input().split())
seen, until, blocks = set(), {}, []
for _ in range(int(input())):
    t, name, ip, score = input().split()
    t = int(t)
    if name in seen:
        out = "DUPLICATE"
    elif int(score) < S:
        out = "IGNORE"
    elif ip in never:
        out = "ASK protected"
    elif t < until.get(ip, 0):
        out = "ALREADY BLOCKED"
    elif sum(b > t - W for b in blocks) >= K:
        out = "ASK rate"
    else:
        until[ip] = t + L
        blocks.append(t)
        out = f"BLOCK UNTIL {t + L}"
    seen.add(name)
    print(name, out)
print(len(blocks))
''')


# ==============================================================================
# ĐÁM MÂY VÀ PRODUCTION: CHẶNG 9, 12
# ==============================================================================
def _cong_khai(r):
    tk = ["prod", "dev", "lab"][:r.randint(1, 3)]
    dong = [f"{r.choice(tk)} {t} {r.choice(['public', 'private'])} {r.choice(['public', 'private'])} {r.choice(['public', 'internal', 'personal', '-'])}" for t in r.sample(["site", "invoices", "logs", "photos", "backup", "tmp"], r.randint(2, 6))]
    return f"{len(tk)}\n" + "\n".join(f"{t} {r.choice(['on', 'off', 'off'])}" for t in tk) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("sv_cong_khai", "sc_cloud", 2, ("Kho nào đang mở cho cả thế giới?", "Which bucket is open to the world?"),
   ("Một kho lưu trữ công khai nếu ACL hoặc chính sách của nó cho phép, trừ khi tài khoản bật chế độ chặn công khai. Hãy tìm kho lộ dữ liệu thật, và những kho chỉ đang được che bởi cái chặn đó.",
    "A bucket is public if its ACL or its policy says so, unless the account has the public access block on. Find the buckets that really leak, and those saved only by that block."),
   ("Dòng 1: n, rồi n dòng: tài khoản, on hoặc off (chặn công khai). Tiếp theo m, rồi m dòng: tài khoản, kho, ACL, chính sách (public hoặc private), nhãn dữ liệu (public, internal, personal hoặc - nếu chưa gắn).",
    "Line 1: n, then n lines: account, on or off (public access block). Next m, then m lines: account, bucket, ACL, policy (public or private), data label (public, internal, personal, or - if unlabelled)."),
   ("In theo mức, trong mỗi mức theo thứ tự nhập. CRITICAL: công khai thật và nhãn là personal. HIGH: công khai thật và nhãn là internal hoặc -. LATENT: chỉ bị chặn bởi tài khoản và nhãn khác public. Mỗi dòng: MỨC tài khoản/kho. Nếu không có, in CLEAN.",
    "Print by level, in input order within a level. CRITICAL: really public and labelled personal. HIGH: really public and labelled internal or -. LATENT: held back only by the account block and not labelled public. Each line: LEVEL account/bucket. If there is nothing, print CLEAN."),
   [("2\nprod off\ndev on\n5\nprod site public private public\nprod logs private public -\nprod invoices public public personal\ndev tmp public private internal\ndev site private private -", "CRITICAL prod/invoices\nHIGH prod/logs\nLATENT dev/tmp")],
   ["1\na on\n1\na b public public public"],
   [("Tính muốn_công_khai = ACL công khai hoặc chính sách công khai trước.", "First compute wants_public = ACL public or policy public."), ("Gom vào ba danh sách rồi in lần lượt.", "Collect into three lists and print them in turn.")],
   _cong_khai, '''
block = dict(input().split() for _ in range(int(input())))
found = {"CRITICAL": [], "HIGH": [], "LATENT": []}
for _ in range(int(input())):
    account, bucket, acl, policy, label = input().split()
    if "public" not in (acl, policy) or label == "public":
        continue
    level = "LATENT" if block[account] == "on" else "CRITICAL" if label == "personal" else "HIGH"
    found[level].append(f"{account}/{bucket}")
lines = [f"{level} {name}" for level, names in found.items() for name in names]
print("\\n".join(lines) or "CLEAN")
''')


def _do_lech(r):
    khoa = {"ssh.password": ["no", "yes"], "tls.min": ["1.2", "1.0"], "debug": ["off", "on"], "root.login": ["no", "yes"], "port.extra": ["8081", "9000"]}
    chuan = r.sample(list(khoa)[:4], r.randint(2, 4))
    may = [f"{k}={khoa[k][r.random() < 0.4]}" for k in khoa if r.random() < 0.8]
    mien = [f"{r.choice(list(khoa))} 2027-{r.randint(1, 3):02}-{r.randint(1, 28):02}" for _ in range(r.randint(0, 3))]
    mien = list({m.split()[0]: m for m in mien}.values())
    return (f"2027-02-{r.randint(1, 28):02}\n{len(chuan)}\n" + "\n".join(f"{k}={khoa[k][0]}" for k in chuan) + f"\n{len(may)}" + "".join("\n" + m for m in may)
            + f"\n{len(mien)}" + "".join("\n" + m for m in mien))


nc("sv_do_lech", "sc_cung_hoa", 2, ("Soát độ lệch cấu hình", "Check configuration drift"),
   ("Máy thật dần khác với cấu hình chuẩn. Ngoại lệ được phép, nhưng ngoại lệ nào cũng phải có ngày hết hạn.", "Real machines slowly drift from the baseline. Exceptions are allowed, but every exception must have an end date."),
   ("Dòng 1: hôm nay, dạng YYYY-MM-DD. Rồi n và n dòng KHOÁ=GIÁ_TRỊ của chuẩn; m và m dòng KHOÁ=GIÁ_TRỊ của máy; k và k dòng KHOÁ NGÀY là ngoại lệ, mỗi khoá nhiều nhất một lần.",
    "Line 1: today as YYYY-MM-DD. Then n and n baseline lines KEY=VALUE; m and m lines KEY=VALUE from the machine; k and k lines KEY DATE for exceptions, each key at most once."),
   ("Xét mọi khoá có ở chuẩn hoặc ở máy theo bảng chữ cái; khoá có giá trị khác nhau (hoặc thiếu một bên) in: DRIFT KHOÁ giá trị máy want giá trị chuẩn, dùng - cho giá trị thiếu. Nếu có ngoại lệ còn hạn (hôm nay không quá ngày đó) thì DRIFT đổi thành WAIVED; đã quá hạn thì thành EXPIRED. Cuối cùng, mỗi ngoại lệ của khoá không lệch in STALE KHOÁ theo thứ tự nhập. Nếu không có dòng nào, in IN SYNC.",
    "Look at every key in the baseline or on the machine in alphabetical order; for a key whose values differ (or is missing on one side) print: DRIFT KEY machine value want baseline value, using - for a missing value. With an exception still valid (today is not after its date) DRIFT becomes WAIVED; past its date it becomes EXPIRED. Finally, for each exception whose key has no drift print STALE KEY in input order. If there are no lines, print IN SYNC."),
   [("2027-02-02\n2\ndebug=off\nssh.password=no\n3\ndebug=on\nssh.password=no\nport.extra=8081\n2\nport.extra 2027-01-31\nssh.password 2027-06-01", "DRIFT debug on want off\nEXPIRED port.extra 8081 want -\nSTALE ssh.password")],
   ["2027-01-01\n1\na=1\n1\na=1\n0", "2027-01-31\n1\na=1\n0\n1\na 2027-01-31"],
   [("Ngày dạng YYYY-MM-DD so sánh được như chuỗi.", "Dates written YYYY-MM-DD compare correctly as strings."), ("Lấy hợp hai tập khoá để không bỏ sót khoá thừa trên máy.", "Take the union of both key sets so that extra keys on the machine are not missed.")],
   _do_lech, '''
def read():
    return dict(input().split("=", 1) for _ in range(int(input())))

today = input()
want, have = read(), read()
waived = dict(input().split() for _ in range(int(input())))
drift = [k for k in sorted(want.keys() | have.keys()) if want.get(k) != have.get(k)]
for key in drift:
    word = "DRIFT" if key not in waived else "WAIVED" if today <= waived[key] else "EXPIRED"
    print(f"{word} {key} {have.get(key, '-')} want {want.get(key, '-')}")
stale = [k for k in waived if k not in drift]
for key in stale:
    print("STALE", key)
if not drift and not stale:
    print("IN SYNC")
''')


def _diem_khoi_phuc(r):
    vao = r.randint(20, 80)
    xoa = vao + r.randint(5, 60)
    gio = sorted(r.sample(range(1, xoa + 10), r.randint(3, 8)))
    return f"{vao} {xoa} {r.choice([6, 12, 24, 48])}\n{len(gio)}\n" + "\n".join(f"{g} {r.choice([0, 0, 24, 48, 96])}" for g in gio)


nc("sv_diem_khoi_phuc", "sc_sao_luu", 2, ("Khôi phục từ bản nào?", "Which backup do we restore?"),
   ("Kẻ tấn công vào lúc A, tới lúc D thì dùng quyền quản trị xoá mọi bản sao lưu xoá được. Bản chụp sau lúc A có thể đã chứa cửa hậu. Hãy chọn bản sạch mới nhất còn sống.",
    "The attacker got in at hour A and at hour D used admin rights to delete every backup that could be deleted. Copies taken after A may hold the back door. Choose the newest clean copy that survives."),
   ("Dòng 1: A, D, RPO (giờ). Dòng 2: n. Sau đó n dòng: giờ chụp T, số giờ khoá không cho xoá. Bản chụp tại T bị khoá tới trước T + số giờ khoá; bản có T không quá D và đã hết khoá tại D thì bị xoá.",
    "Line 1: A, D, RPO (hours). Line 2: n. Then n lines: hour taken T, hours locked against deletion. A copy taken at T is locked until just before T + the locked hours; a copy with T at most D whose lock has ended at D is deleted."),
   ("Dòng 1: SURVIVE và giờ chụp của các bản còn sống theo thứ tự nhập, hoặc none. Dòng 2: RESTORE giờ của bản còn sống mới nhất có T nhỏ hơn A, LOSS số giờ từ bản đó tới A, rồi WITHIN RPO hoặc RPO MISSED; nếu không có bản nào, in NO CLEAN COPY.",
    "Line 1: SURVIVE and the hours of the surviving copies in input order, or none. Line 2: RESTORE the hour of the newest surviving copy with T less than A, LOSS the hours from it to A, then WITHIN RPO or RPO MISSED; if there is none, print NO CLEAN COPY."),
   [("50 70 24\n5\n10 96\n30 48\n45 0\n48 24\n60 24", "SURVIVE 10 30 48 60\nRESTORE 48 LOSS 2 WITHIN RPO")],
   ["10 20 4\n2\n5 0\n9 0", "10 20 4\n2\n1 100\n12 50"],
   [("Còn sống khi T > D hoặc T + khoá > D.", "It survives when T > D or T + lock > D."), ("Bản mới nhất còn sống có thể chụp sau lúc bị xâm nhập: không dùng được.", "The newest survivor may have been taken after the intrusion: do not use it.")],
   _diem_khoi_phuc, '''
A, D, rpo = map(int, input().split())
copies = [tuple(map(int, input().split())) for _ in range(int(input()))]
alive = [t for t, lock in copies if t > D or t + lock > D]
print("SURVIVE", *(alive or ["none"]))
clean = [t for t in alive if t < A]
if clean:
    best = max(clean)
    print("RESTORE", best, "LOSS", A - best, "WITHIN RPO" if A - best <= rpo else "RPO MISSED")
else:
    print("NO CLEAN COPY")
''')


def _stride(r):
    ks = ["tls", "authn", "authz", "signature", "rate", "log"]
    ten = ["browser", "payment", "web", "db", "files", "worker"]
    dong = [f"{a} {b} {r.choice(['internet', 'partner', 'internal'])} {','.join(r.sample(ks, r.randint(0, 5))) or '-'}" for a, b in (r.sample(ten, 2) for _ in range(r.randint(1, 5)))]
    return f"{len(dong)}\n" + "\n".join(dong)


nc("sv_stride", "sc_mo_hinh", 2, ("STRIDE trên từng mũi tên", "STRIDE on every arrow"),
   ("Với mỗi luồng dữ liệu cắt qua ranh giới, hỏi sáu câu của STRIDE. Loại nào chưa có kiểm soát thì thành một việc phải làm, xếp theo mức phơi bày.",
    "For each data flow across a boundary ask the six STRIDE questions. Every kind without a control becomes a task, ordered by exposure."),
   ("Dòng 1: n. Sau đó n dòng: nguồn, đích, vùng (internet, partner hoặc internal), các kiểm soát cách nhau dấu phẩy hoặc -. S cần authn hoặc signature; T cần tls hoặc signature; R cần log; I cần tls; D cần rate; E cần authz.",
    "Line 1: n. Then n lines: source, destination, zone (internet, partner or internal), the controls separated by commas or -. S needs authn or signature; T needs tls or signature; R needs log; I needs tls; D needs rate; E needs authz."),
   ("Mỗi luồng còn hở một dòng: NGUỒN->ĐÍCH rồi các chữ còn hở theo thứ tự STRIDE viết liền. Xếp theo tích (trọng số vùng × số chữ) giảm dần, trọng số internet 3, partner 2, internal 1; bằng nhau thì theo thứ tự nhập. Dòng cuối: RISK và tổng các tích.",
    "One line per flow with gaps: SOURCE->DESTINATION and the open letters joined in STRIDE order. Order by the product (zone weight × number of letters) descending, weights internet 3, partner 2, internal 1; ties in input order. Last line: RISK and the sum of the products."),
   [("3\nweb db internal tls,authn\npayment web partner tls\nbrowser web internet tls,authn,authz,rate,log", "payment->web SRDE\nweb->db RDE\nRISK 11")],
   ["1\na b internal tls,authn,log,rate,authz", "1\na b internet -"],
   [("Ghi luật thành từ điển chữ → tập kiểm soát, rồi kiểm tra giao rỗng.", "Write the rules as a dictionary letter → set of controls and test for an empty intersection."), ("sorted giữ thứ tự nhập khi khoá bằng nhau.", "sorted keeps input order for equal keys.")],
   _stride, '''
NEED = {"S": {"authn", "signature"}, "T": {"tls", "signature"}, "R": {"log"}, "I": {"tls"}, "D": {"rate"}, "E": {"authz"}}
WEIGHT = {"internet": 3, "partner": 2, "internal": 1}
rows = []
for _ in range(int(input())):
    a, b, zone, controls = input().split()
    have = set(controls.split(","))
    gaps = "".join(letter for letter, need in NEED.items() if not need & have)
    if gaps:
        rows.append((WEIGHT[zone] * len(gaps), f"{a}->{b} {gaps}"))
for _, text in sorted(rows, key=lambda r: -r[0]):
    print(text)
print("RISK", sum(r[0] for r in rows))
''')


def _ba_so(r):
    dong = []
    for i in range(r.randint(1, 5)):
        a = r.randint(0, 600)
        b = a + r.randint(1, 300)
        c = b + r.randint(1, 120)
        dong.append(f"drill{i + 1} " + " ".join(f"{t // 60:02}:{t % 60:02}" for t in (a, b, c, c + r.randint(1, 300))))
    return f"{len(dong)}\n" + "\n".join(dong)


nc("sv_ba_so", "sc_du_an", 1, ("Ba con số sau mỗi lần diễn tập", "Three numbers after each exercise"),
   ("Thời gian phát hiện, ngăn chặn và khôi phục cho biết đội ngũ có tiến bộ không. Hãy tính từng lần và so lần cuối với lần đầu.",
    "Time to detect, contain and recover shows whether the team improves. Work out each exercise and compare the last with the first."),
   ("Dòng 1: n. Sau đó n dòng: tên lần diễn tập, bốn mốc HH:MM: bắt đầu, phát hiện, ngăn chặn, khôi phục; cùng một ngày, tăng dần.", "Line 1: n. Then n lines: the exercise's name and four times HH:MM: start, noticed, contained, restored; same day, increasing."),
   ("Mỗi lần một dòng: tên, rồi ba số phút phát hiện, ngăn chặn, khôi phục. Dòng cuối: CHANGE và ba hiệu lần cuối trừ lần đầu, có dấu + nếu dương.", "One line per exercise: its name and three numbers of minutes: detect, contain, recover. Last line: CHANGE and the three differences last minus first, with a + sign when positive."),
   [("2\nfirst 09:00 13:30 14:10 19:00\nsecond 09:00 09:12 09:59 11:05", "first 270 40 290\nsecond 12 47 66\nCHANGE -258 +7 -224")],
   ["1\nonly 08:00 08:01 08:02 08:03"],
   [("Đổi HH:MM ra phút rồi trừ hai mốc liền nhau.", "Turn HH:MM into minutes and subtract neighbouring times."), ("Định dạng :+d cho cả số 0 là +0, nên phải tự xử lý số 0.", "The format :+d prints zero as +0, so handle zero yourself.")],
   _ba_so, '''
rows = []
for _ in range(int(input())):
    name, *times = input().split()
    t = [int(x[:2]) * 60 + int(x[3:]) for x in times]
    rows.append([b - a for a, b in zip(t, t[1:])])
    print(name, *rows[-1])
change = [b - a for a, b in zip(rows[0], rows[-1])]
print("CHANGE", *[f"+{c}" if c > 0 else c for c in change])
''')
