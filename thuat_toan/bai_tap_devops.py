"""
BÀI TẬP DEVOPS

Mỗi bài đọc ở bai_doc/do_*.txt có ít nhất một bài. Người học viết lại phần lõi của công cụ: bộ lập lịch, HPA, bộ trộn values, cảnh báo SLO.
Không bài nào cần cụm máy hay tài khoản đám mây.
"""

from .bai_tap_nc import nc


# ==============================================================================
# NỀN MÓNG
# ==============================================================================
def _thu_tu(r):
    ten = r.sample(["linux", "bash", "git", "yaml", "network", "tcp", "ssh", "docker", "ansible", "helm", "kubernetes", "logs"], r.randint(3, 9))
    can = [f"{t}: {' '.join(r.sample(ten[:i], min(i, r.randint(0, 3))))}".rstrip() for i, t in enumerate(ten) if i]
    for _ in range(r.randint(0, 2)):
        i, j = r.randrange(len(ten)), r.randrange(len(ten))
        ten[i], ten[j] = ten[j], ten[i]
    r.shuffle(can)
    return f"{len(can)}\n" + "\n".join(can) + "\n" + " ".join(ten)


nc("dv_thu_tu", "do_ban_do", 1, ("Học trước, học sau", "Learn this before that"),
   ("Docker cần Linux, Helm cần Kubernetes và YAML. Cho danh sách điều kiện và thứ tự bạn định học, hãy chỉ ra môn nào đang học quá sớm.",
    "Docker needs Linux, Helm needs Kubernetes and YAML. Given the prerequisites and the order you plan to study in, point out the topics that come too early."),
   ("Dòng 1: n. Sau đó n dòng chude: các chủ đề cần học trước (có thể trống). Dòng cuối: thứ tự định học.", "Line 1: n. Then n lines topic: topics to learn first (possibly none). Last line: the planned order."),
   ("Theo thứ tự định học, mỗi chủ đề học quá sớm một dòng: TÊN NEEDS rồi các chủ đề còn thiếu theo thứ tự đã cho. Nếu không có, in OK.", "In planned order, one line per topic that comes too early: NAME NEEDS and the missing topics in the given order. If there are none, print OK."),
   [("3\ndocker: linux\nhelm: kubernetes yaml\nkubernetes: docker\nlinux yaml helm docker kubernetes", "helm NEEDS kubernetes")],
   ["1\na: b c\na b c", "1\nb: a\na b"],
   [("Đi qua thứ tự định học và giữ một tập các chủ đề đã học.", "Walk through the plan and keep a set of topics already learned."),
    ("Chủ đề không có dòng điều kiện nào thì học lúc nào cũng được.", "A topic without a prerequisite line can be learned at any time.")],
   _thu_tu, '''
needs = {}
for _ in range(int(input())):
    topic, first = input().split(":")
    needs[topic] = first.split()
learned, ok = set(), True
for topic in input().split():
    missing = [t for t in needs.get(topic, []) if t not in learned]
    if missing:
        ok = False
        print(topic, "NEEDS", *missing)
    learned.add(topic)
if ok:
    print("OK")
''')

nc("dv_systemd", "do_linux", 2, ("systemd bỏ cuộc lúc nào?", "When does systemd give up?"),
   ("Một dịch vụ cứ chạy rồi chết. Sau mỗi lần chết, systemd đợi D giây rồi khởi động lại. Nhưng trong mỗi khoảng I giây chỉ được khởi động tối đa B lần: nếu đã có B lần khởi động ở các thời điểm lớn hơn t - I thì lần ở thời điểm t bị từ chối và dịch vụ dừng hẳn.",
    "A service keeps starting and dying. After each death systemd waits D seconds and starts it again. But at most B starts are allowed per I seconds: if B starts already happened at times greater than t - I, the start at time t is refused and the service stays down."),
   ("Dòng 1: I B D. Dòng 2: các số nguyên, lần chạy thứ k sống bao nhiêu giây trước khi chết. Sau lần chạy cuối trong danh sách, dịch vụ được khởi động thêm một lần và chạy ổn. Lần khởi động đầu tiên ở giây 0.", "Line 1: I B D. Line 2: integers, how many seconds the k-th run lives before dying. After the last listed run the service is started once more and stays up. The first start is at second 0."),
   ("Mỗi lần khởi động một dòng: t START. Nếu bị từ chối: t FAILED rồi dừng.", "One line per start: t START. If refused: t FAILED, then stop."),
   [("10 3 1\n0 0 0 0", "0 START\n1 START\n2 START\n3 FAILED"), ("10 3 4\n0 0 0", "0 START\n4 START\n8 START\n12 START")],
   ["5 1 5\n0 0", "300 5 2\n100"],
   [("Giữ danh sách các thời điểm đã khởi động và đếm những thời điểm còn nằm trong khoảng I giây.", "Keep the list of start times and count those still inside the I-second interval."),
    ("Kiểm tra giới hạn trước khi ghi nhận lần khởi động mới.", "Check the limit before recording the new start.")],
   lambda r: f"{r.choice([5, 10, 30, 60])} {r.randint(1, 5)} {r.randint(0, 5)}\n" + " ".join(str(r.choice([0, 0, 1, 2, r.randint(0, 20)])) for _ in range(r.randint(1, 9))), '''
interval, burst, delay = map(int, input().split())
starts, t = [], 0
for life in [*map(int, input().split()), 0]:
    if sum(s > t - interval for s in starts) >= burst:
        print(t, "FAILED")
        break
    print(t, "START")
    starts.append(t)
    t += life + delay
''')


def _bash(r):
    gt = ["my report.txt", "a b  c", "", "one", "  lead", "-rf /tmp/x", "x y"]
    ten = r.sample(["f", "dir", "opts", "name", "msg"], r.randint(1, 4))
    lenh = [r.choice(["rm", "cp", "grep", "echo"])] + [r.choice([f"${t}", f'"${t}"', r.choice(["-v", "--", "/tmp", "end"])]) for t in r.choices([*ten, "missing"], k=r.randint(1, 6))]
    return f"{len(ten)}\n" + "\n".join(f"{t}={r.choice(gt)}" for t in ten) + "\n" + " ".join(lenh)


nc("dv_dau_nhay", "do_bash", 2, ("Lệnh nhận được những tham số nào?", "Which arguments does the command get?"),
   ("Thiếu dấu nháy là lỗi Bash phổ biến nhất. Hãy viết phần tách từ của shell. $x không có dấu nháy: giá trị bị tách ở khoảng trắng thành 0, 1 hoặc nhiều tham số. \"$x\" có dấu nháy: luôn là đúng một tham số, kể cả khi rỗng. Biến chưa đặt coi như rỗng.",
    "Missing quotes are the most common Bash bug. Write the shell's word splitting. Unquoted $x: the value is split at white space into 0, 1 or more arguments. Quoted \"$x\": always exactly one argument, even when empty. An unset variable counts as empty."),
   ("Dòng 1: n. Sau đó n dòng ten=giá trị (giữ nguyên mọi dấu cách). Dòng cuối: câu lệnh, các từ cách nhau một dấu cách; mỗi từ là chữ thường, $ten hoặc \"$ten\".", "Line 1: n. Then n lines name=value (keep every space). Last line: the command, words separated by one space; each word is plain text, $name or \"$name\"."),
   ("Dòng đầu: số tham số, tính cả tên lệnh. Sau đó mỗi tham số một dòng trong ngoặc vuông.", "First line: the number of arguments including the command name. Then each argument on its own line in square brackets."),
   [('1\nf=my report.txt\nrm $f', "3\n[rm]\n[my]\n[report.txt]"), ('1\nf=my report.txt\nrm "$f"', "2\n[rm]\n[my report.txt]")],
   ['1\nx=\nrm $x "$x"', "1\na=1=2\necho $a $b"],
   [("Chỉ tách ở dấu = đầu tiên, vì giá trị cũng có thể chứa dấu này.", "Split at the first = only, because the value may contain that character too."),
    ("split() không tham số bỏ hết khoảng trắng thừa, đúng như shell làm.", "split() without arguments drops extra white space, just as the shell does.")],
   _bash, '''
values = {}
for _ in range(int(input())):
    name, value = input().split("=", 1)
    values[name] = value
args = []
for word in input().split(" "):
    if word.startswith('"$'):
        args.append(values.get(word[2:-1], ""))
    elif word.startswith("$"):
        args += values.get(word[1:], "").split()
    else:
        args.append(word)
print(len(args))
for a in args:
    print(f"[{a}]")
''')

nc("dv_chia_mang", "do_mang", 2, ("Chia mạng con cho một VPC", "Carve subnets out of a VPC"),
   ("Bạn có một dải địa chỉ và danh sách số máy từng mạng con cần. Trên AWS, mỗi mạng con mất 5 địa chỉ. Với từng nhu cầu theo thứ tự, hãy cấp khối nhỏ nhất đủ chỗ (cỡ từ /28 tới /16), bắt đầu ở địa chỉ thấp nhất chưa dùng mà chia hết cho cỡ của khối. Chỗ bị bỏ qua để căn lề không dùng lại.",
    "You have one address range and a list of how many machines each subnet needs. On AWS every subnet loses 5 addresses. For each need in order, allocate the smallest block that fits (sizes /28 to /16), starting at the lowest unused address that is a multiple of the block size. Space skipped for alignment is not reused."),
   ("Dòng 1: dải địa chỉ dạng a.b.c.d/p. Dòng 2: số máy từng mạng con.", "Line 1: the range as a.b.c.d/p. Line 2: the number of machines for each subnet."),
   ("Mỗi nhu cầu một dòng: mạng con được cấp, hoặc NO ROOM nếu không còn chỗ (khi đó không chiếm gì).", "One line per need: the subnet, or NO ROOM if it does not fit (then nothing is taken)."),
   [("10.0.0.0/24\n100 20 11 60", "10.0.0.0/25\n10.0.0.128/27\n10.0.0.160/28\nNO ROOM")],
   ["10.1.0.0/28\n11 1", "10.2.4.0/22\n12 500"],
   [("Đổi địa chỉ thành một số nguyên 32 bit thì việc căn lề chỉ là phép làm tròn lên.", "Turn the address into a 32-bit integer; alignment is then just rounding up."),
    ("Khối cỡ 2^k chứa được số máy + 5 khi 2^k ≥ số máy + 5.", "A block of size 2^k fits when 2^k ≥ machines + 5.")],
   lambda r: f"10.{r.randint(0, 99)}.{r.choice([0, 64, 128])}.0/{r.randint(20, 25)}\n" + " ".join(str(r.choice([r.randint(1, 30), r.randint(20, 130), 11, 12, 27, 59, 251])) for _ in range(r.randint(2, 8))), '''
net, prefix = input().split("/")
start = 0
for part in net.split("."):
    start = start * 256 + int(part)
end = start + 2 ** (32 - int(prefix))
for hosts in map(int, input().split()):
    bits = 4
    while 2 ** bits < hosts + 5:
        bits += 1
    size = 2 ** bits
    at = (start + size - 1) // size * size
    if at + size > end:
        print("NO ROOM")
        continue
    start = at + size
    print(".".join(str(at >> s & 255) for s in (24, 16, 8, 0)) + f"/{32 - bits}")
''')


def _ss(r):
    d = []
    for p in r.sample([80, 443, 5432, 6379, 8080, 9000], r.randint(1, 3)):
        sq = r.choice([128, 511, 4096])
        d.append(f"LISTEN {r.choice([0, 0, sq, sq + 1, sq - 1])} {sq} 0.0.0.0:{p} app{p}")
    for t in r.sample(["shop", "api", "cron", "worker"], r.randint(1, 4)):
        d += [f"{r.choice(['CLOSE-WAIT', 'CLOSE-WAIT', 'ESTAB', 'TIME-WAIT'])} {r.choice([0, 1, 200])} 0 10.0.0.5:{r.randint(40000, 50000)} {t}" for _ in range(r.randint(1, 6))]
    r.shuffle(d)
    return f"{len(d)} {r.randint(2, 4)}\n" + "\n".join(d)


nc("dv_ss", "do_tcp", 2, ("Đọc bảng kết nối của máy chủ", "Read a server's connection table"),
   ("Từ kết quả của lệnh ss, hãy tìm hai bệnh. FULL: cổng LISTEN có Recv-Q không nhỏ hơn Send-Q, tức là chương trình nhận kết nối không kịp. LEAK: chương trình giữ từ k kết nối CLOSE-WAIT trở lên, tức là quên đóng kết nối.",
    "From the output of ss, find two illnesses. FULL: a LISTEN port whose Recv-Q is not smaller than Send-Q, so the program accepts too slowly. LEAK: a program holding k or more CLOSE-WAIT connections, so it forgets to close them."),
   ("Dòng 1: n k. Sau đó n dòng: trạng thái, Recv-Q, Send-Q, địa chỉ:cổng của máy này, tên chương trình.", "Line 1: n k. Then n lines: state, Recv-Q, Send-Q, this machine's address:port, program name."),
   ("Các dòng FULL cổng theo số cổng tăng dần, rồi LEAK tên số lượng, nhiều trước, bằng nhau thì theo tên. Không có gì thì in HEALTHY.", "FULL port lines by increasing port, then LEAK name count, largest first and ties by name. If there is nothing, print HEALTHY."),
   [("5 2\nLISTEN 129 128 0.0.0.0:8080 shop\nCLOSE-WAIT 1 0 10.0.0.5:8080 shop\nCLOSE-WAIT 1 0 10.0.0.5:8080 shop\nESTAB 0 0 10.0.0.5:8080 shop\nLISTEN 0 511 0.0.0.0:80 nginx", "FULL 8080\nLEAK shop 2")],
   ["1 2\nLISTEN 128 128 [::]:443 web", "1 1\nESTAB 500 0 1.1.1.1:5 a"],
   [("Recv-Q chỉ so với Send-Q ở dòng LISTEN; ở trạng thái khác hai số này mang nghĩa khác.", "Compare Recv-Q with Send-Q only on LISTEN lines; in other states the two numbers mean something else."),
    ("Lấy cổng ở sau dấu hai chấm cuối cùng, vì địa chỉ IPv6 có nhiều dấu hai chấm.", "Take the port after the last colon, because IPv6 addresses contain several.")],
   _ss, '''
from collections import Counter
n, k = map(int, input().split())
full, waiting = [], Counter()
for _ in range(n):
    state, recv, send, local, program = input().split()
    if state == "LISTEN" and int(recv) >= int(send):
        full.append(int(local.rsplit(":", 1)[1]))
    if state == "CLOSE-WAIT":
        waiting[program] += 1
out = [f"FULL {port}" for port in sorted(full)]
out += [f"LEAK {name} {c}" for name, c in sorted(waiting.items(), key=lambda x: (-x[1], x[0])) if c >= k]
print("\\n".join(out) or "HEALTHY")
''')


def _sshcfg(r):
    mau = ["web-*", "db?", "*.prod", "!web-9", "bastion", "*", "web-1 db1", "* !bastion", "*.prod !db1.prod"]
    d = []
    for m in r.sample(mau, r.randint(2, 5)):
        if m.startswith("!"):
            m = "web-* " + m
        d.append("Host " + m)
        d += [f"{k} {r.choice(v)}" for k, v in r.sample([("User", ["ops", "deploy", "admin"]), ("Port", ["22", "2222"]), ("ProxyJump", ["bastion", "none"])], r.randint(1, 3))]
    q = r.sample(["web-1", "web-9", "db1", "db12", "web-1.prod", "db1.prod", "bastion", "x"], r.randint(2, 5))
    return f"{len(d)}\n" + "\n".join(d) + "\n" + " ".join(q)


nc("dv_ssh_config", "do_ssh", 3, ("SSH chọn cấu hình nào?", "Which configuration does SSH pick?"),
   ("Viết phần đọc ~/.ssh/config. Mỗi khối bắt đầu bằng dòng Host và các mẫu: * khớp mọi chuỗi kể cả rỗng, ? khớp đúng một ký tự, ! ở đầu là loại trừ. Khối áp dụng cho một máy khi có ít nhất một mẫu thường khớp và không mẫu ! nào khớp. Với mỗi tuỳ chọn, giá trị gặp đầu tiên được giữ.",
    "Write the part that reads ~/.ssh/config. Each block starts with a Host line of patterns: * matches any text including none, ? matches exactly one character, a leading ! excludes. A block applies to a host when at least one normal pattern matches and no ! pattern does. For each option the first value found is kept."),
   ("Dòng 1: n. Sau đó n dòng cấu hình: Host và các mẫu, hoặc tên tuỳ chọn và giá trị. Dòng cuối: các máy cần tra.", "Line 1: n. Then n configuration lines: Host and patterns, or an option name and its value. Last line: the hosts to look up."),
   ("Mỗi máy một dòng: tên máy rồi các cặp tuỳchọn=giátrị, xếp theo tên tuỳ chọn. Không có tuỳ chọn nào thì in tên máy và DEFAULTS.", "One line per host: its name, then option=value pairs sorted by option name. With no options, print the name and DEFAULTS."),
   [("7\nHost web-* !web-9\nUser deploy\nHost *.prod web-9\nProxyJump bastion\nUser ops\nHost db?\nPort 2222\nweb-1 web-9 db1.prod db1 db12", "web-1 User=deploy\nweb-9 ProxyJump=bastion User=ops\ndb1.prod ProxyJump=bastion User=ops\ndb1 Port=2222\ndb12 DEFAULTS")],
   ["4\nHost *\nUser a\nHost x\nUser b\nx", "2\nHost a*c*e\nUser z\nabcde ace ac"],
   [("Viết hàm khớp mẫu đệ quy: gặp * thì thử cho nó ăn 0 ký tự hoặc thêm 1 ký tự.", "Write the matcher recursively: at * let it take nothing or one more character."),
    ("Dùng setdefault để giá trị gặp sau không đè lên giá trị gặp trước.", "Use setdefault so later values never replace earlier ones.")],
   _sshcfg, '''
def match(p, s):
    if not p:
        return not s
    if p[0] == "*":
        return match(p[1:], s) or bool(s) and match(p, s[1:])
    return bool(s) and p[0] in ("?", s[0]) and match(p[1:], s[1:])

blocks = []
for _ in range(int(input())):
    key, *rest = input().split()
    if key == "Host":
        blocks.append((rest, []))
    else:
        blocks[-1][1].append((key, rest[0]))
for host in input().split():
    found = {}
    for patterns, options in blocks:
        yes = any(match(p, host) for p in patterns if p[0] != "!")
        no = any(match(p[1:], host) for p in patterns if p[0] == "!")
        if yes and not no:
            for key, value in options:
                found.setdefault(key, value)
    print(host, *([f"{k}={found[k]}" for k in sorted(found)] or ["DEFAULTS"]))
''')


# ==============================================================================
# GIAO HÀNG
# ==============================================================================
def _commit(r):
    d = [r.choice(["fix: empty cart", "fix(api): retry twice", "docs: readme", "chore: format", "feat: export csv", "feat(ui): dark mode", "perf: cache prices", "test: more cases",
                   "merge branch main", "refactor(core)!: drop old api", "feature: not a real type", "note: see fix: below"]) for _ in range(r.randint(1, 5))]
    if r.random() < 0.15:
        d.append("BREAKING CHANGE: tokens expire after one hour")
    return f"{r.randint(0, 4)}.{r.randint(0, 12)}.{r.randint(0, 20)}\n{len(d)}\n" + "\n".join(d)


nc("dv_phien_ban", "do_git", 1, ("Số phiên bản tiếp theo", "The next version number"),
   ("Nhóm viết commit theo Conventional Commits. Phần đứng trước dấu \": \" đầu tiên là loại, có thể kèm (phạm vi) và dấu ! ở cuối. Dấu ! hoặc loại BREAKING CHANGE: tăng MAJOR. feat: tăng MINOR. fix và perf: tăng PATCH. Loại khác hoặc dòng không có \": \" không tính. Lấy mức cao nhất, các số đứng sau về 0.",
    "The team writes Conventional Commits. The part before the first \": \" is the type, optionally with a (scope) and a final !. A ! or the type BREAKING CHANGE raises MAJOR. feat raises MINOR. fix and perf raise PATCH. Other types, or lines without \": \", do not count. Take the highest level and set the numbers after it to 0."),
   ("Dòng 1: phiên bản hiện tại. Dòng 2: n. Sau đó n dòng commit.", "Line 1: the current version. Line 2: n. Then n commit lines."),
   ("Phiên bản tiếp theo, hoặc NO RELEASE.", "The next version, or NO RELEASE."),
   [("1.4.2\n2\nfix(api): retry\nfeat: export csv", "1.5.0"), ("1.4.2\n1\ndocs: readme", "NO RELEASE")],
   ["0.9.9\n1\nfix!: x", "1.0.0\n2\nfeature: x\nprefix: y"],
   [("Cắt phần (phạm vi) ở dấu ngoặc mở đầu tiên rồi so loại với danh sách.", "Cut the (scope) at the first opening bracket, then compare the type with the list."),
    ("feature không phải là feat: phải so bằng nhau, đừng dùng startswith.", "feature is not feat: compare for equality, do not use startswith.")],
   _commit, '''
major, minor, patch = map(int, input().split("."))
level = 0
for _ in range(int(input())):
    head, colon, _rest = input().partition(": ")
    if not colon:
        continue
    kind = head.rstrip("!").split("(")[0]
    if head.endswith("!") or kind == "BREAKING CHANGE":
        level = 3
    else:
        level = max(level, {"feat": 2, "fix": 1, "perf": 1}.get(kind, 0))
print(["NO RELEASE", f"{major}.{minor}.{patch + 1}", f"{major}.{minor + 1}.0", f"{major + 1}.0.0"][level])
''')


def _uses(r):
    h = lambda n: "".join(r.choice("0123456789abcdef") for _ in range(n))
    d = []
    for _ in range(r.randint(2, 7)):
        d.append(r.choice([f"actions/checkout@v{r.randint(3, 6)}", f"actions/cache@{h(40)}", f"org/tool@{h(7)}", "./.github/actions/build", f"docker://alpine@sha256:{h(64)}",
                           f"docker://alpine:3.{r.randint(18, 23)}", f"org/scan/sub@{h(40)}", "org/deploy@main", f"org/odd@{h(39)}g"]))
    return f"{len(d)}\n" + "\n".join(d)


nc("dv_ghim_action", "do_cicd", 1, ("Action nào chưa được ghim?", "Which actions are not pinned?"),
   ("Thẻ v4 của một action có thể bị dời sang mã khác. Hãy rà các dòng uses của workflow. Đã ghim khi: bắt đầu bằng ./ (action trong cùng kho); bắt đầu bằng docker:// và có @sha256: kèm đúng 64 chữ số hệ 16; còn lại phải có @ kèm đúng 40 chữ số hệ 16. Chỉ tính chữ thường 0-9 và a-f.",
    "The v4 tag of an action can be moved to other code. Check the uses lines of a workflow. Pinned means: it starts with ./ (an action in the same repository); it starts with docker:// and has @sha256: with exactly 64 hex digits; otherwise it has @ with exactly 40 hex digits. Only lowercase 0-9 and a-f count."),
   ("Dòng 1: n. Sau đó n giá trị của uses.", "Line 1: n. Then n values of uses."),
   ("Mỗi action chưa ghim một dòng: số thứ tự (từ 1) và phần đứng trước dấu @ đầu tiên (không có @ thì in cả dòng). Nếu ghim hết, in ALL PINNED.", "One line per unpinned action: its number (from 1) and the part before the first @ (the whole line if there is no @). If all are pinned, print ALL PINNED."),
   [("3\nactions/checkout@v5\n./.github/actions/build\ndocker://alpine:3.22", "1 actions/checkout\n3 docker://alpine:3.22")],
   ["1\na/b@" + "0" * 40, "1\na/b@" + "A" * 40, "1\ndocker://x@" + "a" * 40],
   [("Viết một hàm kiểm tra chuỗi có đúng độ dài và chỉ gồm chữ số hệ 16.", "Write one function that checks the length and that every character is a hex digit."),
    ("partition(\"@\") trả về phần trước, dấu @ và phần sau.", "partition(\"@\") returns the part before, the @ and the part after.")],
   _uses, '''
def hexa(s, n):
    return len(s) == n and all(c in "0123456789abcdef" for c in s)

ok = True
for i in range(1, int(input()) + 1):
    line = input()
    name, _, ref = line.partition("@")
    if line.startswith("./"):
        continue
    if line.startswith("docker://"):
        pinned = ref.startswith("sha256:") and hexa(ref[7:], 64)
    else:
        pinned = hexa(ref, 40)
    if not pinned:
        ok = False
        print(i, name)
if ok:
    print("ALL PINNED")
''')


def _pipe(r):
    ten = r.sample(["lint", "unit", "build", "scan", "e2e", "sign", "deploy", "docs"], r.randint(3, 8))
    d = [f"{t} {r.randint(1, 9)} {r.choice(['pass'] * 5 + ['fail'])} {' '.join(r.sample(ten[:i], min(i, r.randint(0, 2))))}".rstrip() for i, t in enumerate(ten)]
    r.shuffle(d)
    return f"{len(d)}\n" + "\n".join(d)


nc("dv_pipeline", "do_cicd", 3, ("Pipeline xong lúc mấy phút?", "When does the pipeline finish?"),
   ("Các việc của pipeline tạo thành đồ thị phụ thuộc. Máy chạy không giới hạn: một việc bắt đầu ngay khi mọi việc nó cần đã xong tốt đẹp. Nếu có việc cần tới bị lỗi hoặc bị bỏ qua thì việc này cũng bị bỏ qua và không tốn thời gian.",
    "The jobs of a pipeline form a dependency graph. Runners are unlimited: a job starts as soon as everything it needs has passed. If anything it needs failed or was skipped, the job is skipped and takes no time."),
   ("Dòng 1: n. Sau đó n dòng: tên, số phút, pass hoặc fail, rồi các việc cần trước (có thể không có). Thứ tự các dòng tuỳ ý, không có vòng lặp.", "Line 1: n. Then n lines: name, minutes, pass or fail, then the jobs it needs (possibly none). Lines come in any order and there are no cycles."),
   ("Mỗi việc một dòng theo thứ tự đã cho: tên bắtđầu-kếtthúc PASS hoặc FAIL, hoặc tên SKIPPED. Dòng cuối: TOTAL và phút xong việc cuối cùng.", "One line per job in the given order: name start-end PASS or FAIL, or name SKIPPED. Last line: TOTAL and the minute the last job ends."),
   [("4\ndeploy 2 pass build unit\nbuild 3 pass lint\nlint 1 pass\nunit 6 pass", "deploy 6-8 PASS\nbuild 1-4 PASS\nlint 0-1 PASS\nunit 0-6 PASS\nTOTAL 8")],
   ["3\na 2 fail\nb 1 pass a\nc 1 pass b", "2\nb 1 pass a\na 5 pass"],
   [("Hàm đệ quy end(tên) có nhớ kết quả cho phép xử lý các dòng theo thứ tự bất kỳ.", "A recursive end(name) with memory handles lines in any order."),
    ("Một việc lỗi vẫn tốn thời gian của nó; chỉ việc bị bỏ qua là không.", "A failing job still uses its time; only skipped jobs do not.")],
   _pipe, '''
from functools import cache
jobs = {}
for _ in range(int(input())):
    name, minutes, result, *needs = input().split()
    jobs[name] = (int(minutes), result, needs)

@cache
def run(name):
    minutes, result, needs = jobs[name]
    before = [run(n) for n in needs]
    if any(state != "PASS" for _, _, state in before):
        return 0, 0, "SKIPPED"
    start = max((end for _, end, _ in before), default=0)
    return start, start + minutes, result.upper()

for name in jobs:
    start, end, state = run(name)
    print(name, state if state == "SKIPPED" else f"{start}-{end} {state}")
print("TOTAL", max(run(name)[1] for name in jobs))
''')

nc("dv_kieu_yaml", "do_yaml", 2, ("Một giá trị, hai bản YAML", "One value, two YAMLs"),
   ("Cùng một giá trị không có dấu nháy, bộ đọc YAML 1.1 và 1.2 có thể hiểu khác nhau. Luật rút gọn của bài này, xét theo thứ tự. null: ~ hoặc null. bool: true, false ở dạng thường, Hoa đầu hoặc HOA HẾT; riêng 1.1 có thêm yes, no, on, off cũng ở ba dạng đó. int: có thể có dấu + hoặc -, rồi toàn chữ số; ở 1.1, số có từ hai chữ số trở lên và bắt đầu bằng 0 là hệ 8, nếu chứa 8 hoặc 9 thì là str. float: có thể có dấu, chữ số, một dấu chấm, chữ số. Còn lại là str.",
    "YAML 1.1 and 1.2 parsers may read the same unquoted value differently. Simplified rules for this exercise, tried in order. null: ~ or null. bool: true, false in lower, Capitalised or UPPER case; 1.1 alone adds yes, no, on, off in the same three forms. int: an optional + or -, then digits only; in 1.1 a number of two or more digits starting with 0 is octal, and if it contains 8 or 9 it is a str. float: an optional sign, digits, one dot, digits. Everything else is str."),
   ("Dòng 1: n. Sau đó n giá trị, mỗi giá trị một dòng, không có dấu cách.", "Line 1: n. Then n values, one per line, without spaces."),
   ("Mỗi giá trị một dòng: cách hiểu của 1.1, rồi cách hiểu của 1.2. Với int in int:giátrị theo hệ 10. Nếu hai bên khác nhau thì thêm QUOTE IT ở cuối.", "One line per value: how 1.1 reads it, then how 1.2 does. For int print int:value in decimal. If the two differ, add QUOTE IT at the end."),
   [("5\nNO\n0755\n3.10\n-7\n1.2.3", "bool str QUOTE IT\nint:493 int:755 QUOTE IT\nfloat float\nint:-7 int:-7\nstr str")],
   ["3\n089\n0\n-010", "4\nyEs\n~\n+5\n.5"],
   [("Ba dạng chữ của từ w là w, w.capitalize() và w.upper().", "The three forms of a word w are w, w.capitalize() and w.upper()."),
    ("int(chuỗi, 8) đổi từ hệ 8 và hiểu cả dấu trừ.", "int(text, 8) converts from octal and understands the minus sign.")],
   lambda r: (lambda d: f"{len(d)}\n" + "\n".join(d))([r.choice(["NO", "no", "Yes", "on", "OFF", "true", "True", "tRUE", "null", "~", "3.10", "1.20", "0644", "0755", "089", "-012", "007", "0", "10", "+5", "-3", "1.2.3", "v1", "22:22", "5.", "-0.5", str(r.randint(0, 999)), "0" + str(r.randint(1, 777))]) for _ in range(r.randint(3, 8))]), '''
import re

def read(s, old):
    words = ["true", "false"] + (["yes", "no", "on", "off"] if old else [])
    if s in ("~", "null"):
        return "null"
    if s in [f for w in words for f in (w, w.capitalize(), w.upper())]:
        return "bool"
    if re.fullmatch("[-+]?[0-9]+", s):
        digits = s.lstrip("+-")
        if old and len(digits) > 1 and digits[0] == "0":
            return "str" if set(digits) & set("89") else f"int:{int(s, 8)}"
        return f"int:{int(s)}"
    return "float" if re.fullmatch("[-+]?[0-9]+[.][0-9]+", s) else "str"

for _ in range(int(input())):
    s = input()
    a, b = read(s, True), read(s, False)
    print(a, b, *(["QUOTE IT"] if a != b else []))
''')


def _ans(r):
    k = ["nginx", "shop.conf", "tls.conf", "user", "cron", "port"]
    co = [f"{x} {r.choice('123')}" for x in r.sample(k, r.randint(0, 4))]
    h = r.sample(["reload", "restart", "notify"], r.randint(1, 3))
    vi = [f"{r.choice(k)} {r.choice(['1', '2', '3', 'absent'])} {r.choice([*h, '-'])}" for _ in range(r.randint(2, 7))]
    return f"{len(co)}\n" + "\n".join(co + [" ".join(h), str(len(vi)), *vi])


nc("dv_ansible", "do_ansible", 2, ("Một playbook thu nhỏ", "A tiny playbook"),
   ("Mỗi task mô tả một thứ phải có giá trị nào, hoặc absent nếu phải không có. Task chỉ báo changed khi máy thật sự phải đổi. Handler được gọi khi có ít nhất một task changed nhắc tên nó; handler chạy một lần, ở cuối, theo thứ tự đã khai báo chứ không theo thứ tự được gọi.",
    "Each task says which value a thing must have, or absent if it must not exist. A task reports changed only when the machine really has to change. A handler runs if at least one changed task names it; handlers run once, at the end, in the order they were declared, not the order they were notified."),
   ("Dòng 1: m, rồi m dòng tên giá trị: trạng thái hiện tại của máy. Dòng tiếp: các handler theo thứ tự khai báo. Dòng tiếp: n, rồi n task: tên, giá trị hoặc absent, handler hoặc dấu -.", "Line 1: m, then m lines name value: the machine's current state. Next line: handlers in declared order. Next: n, then n tasks: name, value or absent, handler or -."),
   ("Mỗi task một dòng: ok hoặc changed. Sau đó HANDLERS và các handler chạy (none nếu không có). Dòng cuối: SECOND RUN và số task changed nếu chạy lại ngay playbook này.", "One line per task: ok or changed. Then HANDLERS and the handlers that run (none if there are none). Last line: SECOND RUN and how many tasks would be changed if the playbook ran again right away."),
   [("1\nnginx 1\nrestart reload\n3\nnginx 1 restart\nshop.conf 2 reload\ncron absent -", "ok\nchanged\nok\nHANDLERS reload\nSECOND RUN 0")],
   ["0\na b\n2\nx 1 b\nx 2 a", "1\nx 1\na\n1\nx absent a"],
   [("Viết một hàm chạy toàn bộ playbook rồi gọi nó hai lần.", "Write one function that runs the whole playbook and call it twice."),
    ("Lần hai vẫn có thể changed khi hai task đòi hai giá trị khác nhau cho cùng một thứ.", "The second run can still change things when two tasks want different values for the same name.")],
   _ans, '''
machine = dict(input().split() for _ in range(int(input())))
declared = input().split()
tasks = [input().split() for _ in range(int(input()))]

def play():
    results, called = [], set()
    for name, value, handler in tasks:
        want = None if value == "absent" else value
        if machine.get(name) == want:
            results.append("ok")
            continue
        results.append("changed")
        called.add(handler)
        if want is None:
            del machine[name]
        else:
            machine[name] = want
    return results, [h for h in declared if h in called]

results, handlers = play()
print("\\n".join(results))
print("HANDLERS", *(handlers or ["none"]))
print("SECOND RUN", play()[0].count("changed"))
''')


def _plan(r):
    ten = ["vm.web", "vm.job", "db.main", "net.a", "disk.x", "vm.old"]
    tt = lambda: " ".join(f"{k}={r.choice('123')}" for k in r.sample(["size", "image", "zone", "tag"], r.randint(1, 4)))
    st = {t: tt() for t in r.sample(ten, r.randint(1, 5))}
    cf = {t: (st[t] if t in st and r.random() < 0.4 else tt()) for t in r.sample(ten, r.randint(1, 5))}
    return " ".join(r.sample(["image", "zone", "size"], r.randint(1, 2))) + f"\n{len(st)}\n" + "\n".join(f"{k} {v}" for k, v in st.items()) + f"\n{len(cf)}\n" + "\n".join(f"{k} {v}" for k, v in cf.items())


nc("dv_plan", "do_iac", 2, ("Viết lại lệnh terraform plan", "Rebuild terraform plan"),
   ("So state (hạ tầng đang có) với config (hạ tầng muốn có) rồi in kế hoạch. Có trong config mà không có trong state: tạo (+). Ngược lại: xoá (-). Có ở cả hai mà khác thuộc tính: sửa (~), nhưng nếu có thuộc tính khác nằm trong danh sách buộc tạo mới thì phải thay (-/+). Thuộc tính chỉ có ở một bên cũng là khác.",
    "Compare the state (what exists) with the config (what you want) and print the plan. In config but not in state: create (+). The other way round: destroy (-). In both with different attributes: update (~), but if a differing attribute is on the list that forces a new object: replace (-/+). An attribute present on one side only also counts as different."),
   ("Dòng 1: các thuộc tính buộc tạo mới. Tiếp theo: s và s dòng của state, mỗi dòng tên rồi các cặp thuộctính=giátrị. Rồi c và c dòng của config theo cùng dạng.", "Line 1: attributes that force a new object. Then s and s state lines, each a name followed by attribute=value pairs. Then c and c config lines in the same form."),
   ("Mỗi thay đổi một dòng, theo tên: ký hiệu, tên, và với ~ hoặc -/+ thì thêm các thuộc tính khác nhau theo thứ tự chữ cái. Dòng cuối: Plan: A to add, C to change, D to destroy. Một lần thay tính cả vào add lẫn destroy.", "One line per change, sorted by name: symbol, name, and for ~ or -/+ the differing attributes in alphabetical order. Last line: Plan: A to add, C to change, D to destroy. A replacement counts as both add and destroy."),
   [("image\n3\nvm.web image=1 size=2\nvm.old size=1\ndb.main image=1\n3\nvm.web image=1 size=3\ndb.main image=2\nvm.new size=1", "-/+ db.main image\n+ vm.new\n- vm.old\n~ vm.web size\nPlan: 2 to add, 1 to change, 2 to destroy.")],
   ["zone\n1\na x=1\n1\na x=1", "x\n1\na y=1\n1\na x=1 y=1"],
   [("dict(cặp.split(\"=\") for cặp in ...) đổi một dòng thành từ điển.", "dict(pair.split(\"=\") for pair in ...) turns a line into a dictionary."),
    ("get trả về None khi thiếu thuộc tính, nên so sánh bằng get bắt được cả trường hợp chỉ một bên có.", "get returns None for a missing attribute, so comparing with get also catches attributes present on one side only.")],
   _plan, '''
force = set(input().split())

def read():
    out = {}
    for _ in range(int(input())):
        name, *pairs = input().split()
        out[name] = dict(p.split("=") for p in pairs)
    return out

state, config = read(), read()
add = change = destroy = 0
for name in sorted(state.keys() | config.keys()):
    if name not in state:
        add += 1
        print("+", name)
    elif name not in config:
        destroy += 1
        print("-", name)
    else:
        old, new = state[name], config[name]
        diff = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
        if force & set(diff):
            add, destroy = add + 1, destroy + 1
            print("-/+", name, *diff)
        elif diff:
            change += 1
            print("~", name, *diff)
print(f"Plan: {add} to add, {change} to change, {destroy} to destroy.")
''')

nc("dv_cuon_chieu", "do_trien_khai", 1, ("Cuốn chiếu chiếm thêm bao nhiêu chỗ?", "How much room does a rolling update need?"),
   ("Kubernetes cho đặt maxSurge và maxUnavailable bằng số hoặc phần trăm của số bản. Với phần trăm, maxSurge làm tròn lên, maxUnavailable làm tròn xuống. Nếu cả hai ra 0 thì maxUnavailable được lấy là 1 để việc thay bản còn tiến được. Hãy cho biết nhiều nhất có bao nhiêu Pod và ít nhất bao nhiêu Pod phục vụ trong lúc thay.",
    "Kubernetes lets you give maxSurge and maxUnavailable as a number or a percentage of the replicas. With percentages, maxSurge rounds up and maxUnavailable rounds down. If both come out as 0, maxUnavailable becomes 1 so the rollout can move. Report the most Pods that may exist and the fewest that keep serving during the update."),
   ("Dòng 1: q. Sau đó q dòng: số bản, maxSurge, maxUnavailable.", "Line 1: q. Then q lines: replicas, maxSurge, maxUnavailable."),
   ("Mỗi dòng: số Pod nhiều nhất và số Pod phục vụ ít nhất (không nhỏ hơn 0).", "Per line: the most Pods and the fewest serving (never below 0)."),
   [("3\n4 25% 25%\n3 25% 25%\n10 1 0", "5 3\n4 3\n11 10")],
   ["2\n3 0 10%\n1 0% 100%", "1\n2 0 5"],
   [("Làm tròn lên bằng số nguyên: (a * p + 99) // 100.", "Round up with integers: (a * p + 99) // 100."),
    ("Xử lý trường hợp cả hai bằng 0 sau khi đã làm tròn.", "Handle the case of both being 0 after rounding.")],
   lambda r: (lambda q: f"{q}\n" + "\n".join(f"{r.randint(1, 30)} {r.choice(['0', '1', '2', '0%', '10%', '25%', '30%', '50%', '100%'])} {r.choice(['0', '0', '1', '2', '0%', '10%', '25%', '30%', '50%'])}" for _ in range(q)))(r.randint(2, 6)), '''
for _ in range(int(input())):
    n, surge, down = input().split()
    n = int(n)
    surge = (n * int(surge[:-1]) + 99) // 100 if "%" in surge else int(surge)
    down = n * int(down[:-1]) // 100 if "%" in down else int(down)
    if surge == down == 0:
        down = 1
    print(n + surge, max(0, n - down))
''')


# ==============================================================================
# CONTAINER VÀ KUBERNETES
# ==============================================================================
def _lop(r):
    t = ["/app/main.py", "/app/.env", "/app/data/a.bin", "/app/data/b.bin", "/tmp/cache", "/usr/lib/x.so", "/root/.ssh/id"]
    lop = []
    for i in range(r.randint(2, 5)):
        ds = [f"{p} {r.randint(1, 90)}" for p in r.sample(t, r.randint(1, 3))]
        if i and r.random() < 0.7:
            ds += [f"- {r.choice([*t, '/app/data', '/app', '/tmp'])}"]
        lop.append(f"{len(ds)}\n" + "\n".join(ds))
    return f"{len(lop)}\n" + "\n".join(lop)


nc("dv_lop_image", "do_container", 2, ("Tệp đã xoá vẫn nằm trong image", "Deleted files still inside the image"),
   ("Một image gồm nhiều lớp. Mỗi dòng của một lớp ghi thêm hoặc đè một tệp (đường dẫn và cỡ), hoặc đánh dấu xoá (dấu - và đường dẫn). Xoá một thư mục thì mọi tệp bên trong biến mất. Trong cùng một lớp, dấu xoá chỉ tác động lên các lớp dưới, nên được áp dụng trước các tệp của chính lớp đó. Hãy tính phần nhìn thấy, phần phải tải, và chỉ ra tệp bị lộ: không còn nhìn thấy nhưng vẫn nằm trong một lớp.",
    "An image is a stack of layers. Each line of a layer adds or overwrites a file (path and size) or marks a deletion (- and a path). Deleting a folder removes every file inside it. Within one layer a deletion mark affects only the layers below, so it applies before that layer's own files. Work out the visible size, the download size, and the leaked files: no longer visible but still stored in some layer."),
   ("Dòng 1: số lớp. Mỗi lớp: một dòng số mục, rồi từng mục.", "Line 1: the number of layers. Each layer: a line with its number of entries, then the entries."),
   ("Dòng 1: VISIBLE tổng cỡ nhìn thấy. Dòng 2: DOWNLOAD tổng cỡ mọi lớp. Sau đó LEAK đường dẫn theo thứ tự chữ cái, hoặc CLEAN.", "Line 1: VISIBLE total. Line 2: DOWNLOAD total of all layers. Then LEAK path in alphabetical order, or CLEAN."),
   [("2\n2\n/app/main.py 5\n/app/.env 1\n2\n- /app/.env\n/app/main.py 6", "VISIBLE 6\nDOWNLOAD 12\nLEAK /app/.env")],
   ["2\n1\n/app2/x 1\n1\n- /app", "2\n2\n/a/b 1\n/a/c 2\n2\n/a/b 3\n- /a"],
   [("Thư mục /app không chứa /app2/x: hãy so với \"/app/\", có dấu gạch ở cuối.", "Folder /app does not contain /app2/x: compare with \"/app/\", slash included."),
    ("Giữ một tập mọi đường dẫn từng xuất hiện, rồi trừ đi những tệp còn nhìn thấy.", "Keep a set of every path ever stored, then subtract the visible files.")],
   _lop, '''
view, stored, total = {}, set(), 0
for _ in range(int(input())):
    entries = [input().split() for _ in range(int(input()))]
    for first, second in entries:
        if first == "-":
            view = {p: s for p, s in view.items() if p != second and not p.startswith(second + "/")}
    for first, second in entries:
        if first != "-":
            view[first] = int(second)
            stored.add(first)
            total += int(second)
print("VISIBLE", sum(view.values()))
print("DOWNLOAD", total)
leaks = sorted(stored - view.keys())
print("\\n".join(f"LEAK {p}" for p in leaks) or "CLEAN")
''')


def _xep(r):
    nut = [f"node-{c} {r.choice([1000, 2000, 4000])} {r.choice([2048, 4096, 8192])} {r.choice(['-', '-', 'gpu', 'db'])}" for c in "abcd"[:r.randint(1, 4)]]
    pod = [f"{t} {r.choice([100, 250, 500, 1000, 1500])} {r.choice([128, 512, 1024, 3000])} {r.choice(['-', '-', 'gpu', 'db', 'gpu,db'])}" for t in r.sample(["web", "api", "db", "job", "cache", "train", "log"], r.randint(2, 7))]
    return f"{len(nut)} {len(pod)}\n" + "\n".join(nut + pod)


nc("dv_xep_pod", "do_k8s", 2, ("Bộ lập lịch thu nhỏ", "A tiny scheduler"),
   ("Đặt lần lượt từng Pod lên node. Lọc: node phải còn đủ CPU và bộ nhớ theo requests, và nếu node có taint thì Pod phải có toleration cùng tên. Chấm điểm: chọn node còn nhiều CPU nhất sau khi đặt; bằng nhau thì còn nhiều bộ nhớ nhất; vẫn bằng thì tên nhỏ nhất.",
    "Place the Pods one by one. Filter: the node must have enough CPU and memory left for the requests, and if it has a taint the Pod needs the toleration of that name. Score: pick the node with the most CPU left after placing; on a tie the most memory left; then the smallest name."),
   ("Dòng 1: n p. Sau đó n node: tên, CPU (m), bộ nhớ (Mi), taint hoặc dấu -. Rồi p Pod: tên, CPU, bộ nhớ, các toleration cách nhau bằng dấu phẩy hoặc dấu -.", "Line 1: n p. Then n nodes: name, CPU (m), memory (Mi), taint or -. Then p Pods: name, CPU, memory, tolerations separated by commas or -."),
   ("Mỗi Pod một dòng: tên và node, hoặc tên và Pending.", "One line per Pod: its name and node, or its name and Pending."),
   [("2 3\nnode-a 1000 2048 -\nnode-b 4000 8192 gpu\nweb 500 512 -\ntrain 2000 4096 gpu\napi 600 512 -", "web node-a\ntrain node-b\napi Pending")],
   ["2 1\nb 1000 1000 -\na 1000 1000 -\nx 1000 1000 -", "1 1\na 100 100 db\nx 1 1 gpu,db"],
   [("Dùng khoá (-CPU còn, -bộ nhớ còn, tên) với hàm min.", "Use the key (-CPU left, -memory left, name) with min."),
    ("Pod Pending không chiếm gì trên node nào.", "A Pending Pod takes nothing on any node.")],
   _xep, '''
n, p = map(int, input().split())
nodes = {}
for _ in range(n):
    name, cpu, memory, taint = input().split()
    nodes[name] = [int(cpu), int(memory), taint]
for _ in range(p):
    pod, cpu, memory, tolerated = input().split()
    cpu, memory = int(cpu), int(memory)
    fits = [(-(c - cpu), -(m - memory), name) for name, (c, m, taint) in nodes.items()
            if c >= cpu and m >= memory and (taint == "-" or taint in tolerated.split(","))]
    if not fits:
        print(pod, "Pending")
        continue
    name = min(fits)[2]
    nodes[name][0] -= cpu
    nodes[name][1] -= memory
    print(pod, name)
''')


def _qos(r):
    c = lambda: r.choice([("500m", "500m"), ("0.5", "500m"), ("250m", "1"), ("-", "1"), ("-", "-"), ("200m", "-"), ("2", "2000m")])
    m = lambda: r.choice([("256Mi", "256Mi"), ("1Gi", "1024Mi"), ("128Mi", "1Gi"), ("-", "512Mi"), ("-", "-"), ("64Mi", "-")])
    g = lambda: (r.choice([("500m", "500m"), ("0.5", "500m"), ("-", "1")]), r.choice([("1Gi", "1024Mi"), ("-", "1Gi"), ("256Mi", "256Mi")]))
    n = lambda: (("-", "-"), ("-", "-"))
    ds = []
    for t in r.sample(["web", "api", "db", "job", "cache"], r.randint(2, 5)):
        k = r.choice([g, g, n, lambda: (c(), m())])
        cs = [k() for _ in range(r.randint(1, 3))]
        ds.append(f"{t} {len(cs)}\n" + "\n".join(" ".join([*a, *b]) for a, b in cs))
    return f"{len(ds)}\n" + "\n".join(ds)


nc("dv_qos", "do_k8s_tai_nguyen", 2, ("Pod nào bị đuổi trước?", "Which Pods are evicted first?"),
   ("Xếp lớp QoS cho từng Pod. BestEffort: không container nào khai gì. Guaranteed: mọi container đều có limit cho cả CPU lẫn bộ nhớ, và request bằng limit; khai limit mà thiếu request thì Kubernetes lấy request bằng limit. Còn lại là Burstable. Các giá trị bằng nhau có thể viết khác nhau: 0.5 là 500m, 1Gi là 1024Mi.",
    "Give each Pod its QoS class. BestEffort: no container declares anything. Guaranteed: every container has limits for both CPU and memory, with request equal to limit; if a limit is given without a request, Kubernetes sets the request to the limit. Everything else is Burstable. Equal values may be written differently: 0.5 is 500m, 1Gi is 1024Mi."),
   ("Dòng 1: số Pod. Mỗi Pod: một dòng tên và số container, rồi mỗi container một dòng: CPU request, CPU limit, bộ nhớ request, bộ nhớ limit; dấu - là không khai. CPU là số lõi hoặc số m; bộ nhớ dùng Mi hoặc Gi.", "Line 1: the number of Pods. Each Pod: a line with its name and container count, then one line per container: CPU request, CPU limit, memory request, memory limit; - means not set. CPU is in cores or m; memory uses Mi or Gi."),
   ("Các Pod theo thứ tự bị đuổi: BestEffort, Burstable, Guaranteed; cùng lớp thì giữ thứ tự đã cho. Mỗi dòng: tên và lớp.", "The Pods in eviction order: BestEffort, Burstable, Guaranteed; within a class keep the given order. Each line: name and class."),
   [("3\nweb 1\n500m 0.5 1Gi 1024Mi\njob 1\n- - - -\napi 2\n- 1 - 1Gi\n100m - - -", "job BestEffort\napi Burstable\nweb Guaranteed")],
   ["1\na 1\n- 1 - 1Gi", "1\na 2\n- 1 - 1Gi\n- - - -"],
   [("Đổi CPU sang m và bộ nhớ sang Mi trước khi so.", "Convert CPU to m and memory to Mi before comparing."),
    ("Chỉ một container thiếu limit là cả Pod mất lớp Guaranteed.", "A single container without limits costs the whole Pod its Guaranteed class.")],
   _qos, '''
def amount(s):
    if s == "-":
        return None
    if s.endswith("m"):
        return int(s[:-1])
    if s.endswith("Mi"):
        return int(s[:-2])
    if s.endswith("Gi"):
        return int(s[:-2]) * 1024
    return round(float(s) * 1000)

pods = []
for _ in range(int(input())):
    name, count = input().split()
    rows = [[amount(x) for x in input().split()] for _ in range(int(count))]
    if all(x is None for row in rows for x in row):
        rank = 0
    elif all(cl is not None and ml is not None and cr in (None, cl) and mr in (None, ml) for cr, cl, mr, ml in rows):
        rank = 2
    else:
        rank = 1
    pods.append((rank, name))
for rank, name in sorted(pods, key=lambda p: p[0]):
    print(name, ["BestEffort", "Burstable", "Guaranteed"][rank])
''')

nc("dv_hpa", "do_k8s_tai_nguyen", 3, ("Viết lại bộ tự co giãn HPA", "Rebuild the HPA autoscaler"),
   ("Mỗi phút HPA nhận tổng tải và tính số bản mong muốn bằng làm tròn lên của tổng tải chia cho mục tiêu mỗi bản. Nếu tổng tải lệch không quá 10% so với (số bản hiện tại × mục tiêu) thì mong muốn bằng số bản hiện tại. Kẹp kết quả vào [min, max] rồi ghi lại làm đề nghị của phút đó. Đề nghị lớn hơn số bản hiện tại thì tăng ngay. Nếu không, số bản mới là đề nghị lớn nhất trong w phút gần nhất, tính cả phút này, nhưng không vượt quá số bản hiện tại.",
    "Every minute the HPA receives the total load and computes the wanted replicas as the total load divided by the target per replica, rounded up. If the total load differs by at most 10% from (current replicas × target), the wish is the current number. Clamp it to [min, max] and record it as this minute's recommendation. If it is larger than the current replicas, scale up at once. Otherwise the new number is the largest recommendation of the last w minutes including this one, but never above the current number."),
   ("Dòng 1: mục tiêu, min, max, w. Dòng 2: tổng tải từng phút. Lúc đầu có min bản.", "Line 1: target, min, max, w. Line 2: the total load of each minute. It starts with min replicas."),
   ("Một dòng: số bản sau mỗi phút.", "One line: the replicas after each minute."),
   [("50 2 10 5\n90 104 300 420 180 90 90 90 90 90 90", "2 2 6 9 9 9 9 9 4 2 2"), ("50 1 10 1\n120 55 54 0", "3 2 2 1")],
   ["10 1 3 2\n1000 0 0 0", "100 1 9 3\n110 111"],
   [("Dung sai bằng số nguyên: abs(tải - bản × mục tiêu) × 10 <= bản × mục tiêu.", "The tolerance in integers: abs(load - replicas × target) × 10 <= replicas × target."),
    ("Ghi đề nghị vào lịch sử trước khi lấy giá trị lớn nhất.", "Add the recommendation to the history before taking the maximum.")],
   lambda r: (lambda t: f"{t} {r.randint(1, 3)} {r.randint(5, 20)} {r.randint(1, 6)}\n" + " ".join(str(max(0, int(t * r.choice([0, 1, 1.1, 2, 2.15, 3, 5, 8, 12]) + r.randint(-5, 5)))) for _ in range(r.randint(4, 14))))(r.choice([10, 50, 80, 100])), '''
target, low, high, window = map(int, input().split())
replicas, history, out = low, [], []
for load in map(int, input().split()):
    now = replicas * target
    want = replicas if abs(load - now) * 10 <= now else -(-load // target)
    want = max(low, min(high, want))
    history.append(want)
    replicas = want if want > replicas else min(replicas, max(history[-window:]))
    out.append(replicas)
print(*out)
''')


def _np(r):
    pod = [f"{t} app={t} tier={r.choice(['front', 'back'])}" for t in r.sample(["web", "api", "db", "job"], r.randint(2, 4))]
    nh = lambda: r.choice(["*", "app=web", "app=api", "app=db", "tier=front", "tier=back"])
    cs = [f"{nh()} {r.choice(['in', 'out'])} {r.choice([nh(), nh(), 'none'])} {r.choice(['*', '80', '5432'])}" for _ in range(r.randint(1, 6))]
    ten = [p.split()[0] for p in pod]
    kn = [f"{r.choice(ten)} {r.choice(ten)} {r.choice([80, 5432, 53])}" for _ in range(r.randint(2, 6))]
    return f"{len(pod)} {len(cs)} {len(kn)}\n" + "\n".join(pod + cs + kn)


nc("dv_netpol", "do_k8s_mang", 3, ("Ai được nói chuyện với ai trong cụm?", "Who may talk to whom in the cluster?"),
   ("Xét NetworkPolicy. Một policy chọn các Pod theo nhãn, cho một chiều (in hoặc out), và cho phép một nhóm bạn ở một cổng. Chiều nào của Pod không bị policy nào chọn thì mở hoàn toàn. Đã bị chọn thì chỉ được những gì ít nhất một policy cho phép. Kết nối qua được khi chiều out của bên gọi và chiều in của bên nhận đều cho phép. Pod gọi chính nó thì luôn được.",
    "Evaluate NetworkPolicies. A policy selects Pods by label for one direction (in or out) and allows one group of peers on one port. A direction that no policy selects is fully open. Once selected, only what at least one policy allows gets through. A connection passes when the caller's out and the receiver's in both allow it. A Pod may always call itself."),
   ("Dòng 1: p c q. Sau đó p Pod: tên và các nhãn. Rồi c policy: bộ chọn, in hoặc out, nhóm bạn, cổng. Bộ chọn và nhóm bạn là một nhãn k=v hoặc * (mọi Pod); nhóm bạn có thể là none (không ai). Cổng là số hoặc *. Cuối cùng là q kết nối: bên gọi, bên nhận, cổng.", "Line 1: p c q. Then p Pods: name and labels. Then c policies: selector, in or out, peers, port. Selector and peers are a label k=v or * (every Pod); peers may be none (nobody). Port is a number or *. Finally q connections: caller, receiver, port."),
   ("Mỗi kết nối một dòng: ALLOW, hoặc BLOCKED EGRESS nếu chiều ra của bên gọi chặn, ngược lại BLOCKED INGRESS.", "One line per connection: ALLOW, or BLOCKED EGRESS if the caller's side refuses, otherwise BLOCKED INGRESS."),
   [("3 4 4\nweb app=web\napi app=api\ndb app=db\n* in none *\napp=db in app=api 5432\napp=api in app=web 80\napp=web out app=api 80\nweb api 80\napi db 5432\nweb db 5432\napi web 80", "ALLOW\nALLOW\nBLOCKED EGRESS\nBLOCKED INGRESS")],
   ["2 0 1\na x=1\nb x=2\na b 1", "1 1 1\na x=1\n* out none *\na a 80"],
   [("Viết một hàm cho một phía: lấy các policy chọn trúng Pod ở chiều đó; rỗng thì trả về True.", "Write one function for one side: take the policies that select the Pod in that direction; if there are none return True."),
    ("Policy với nhóm bạn none không cho ai vào nhưng vẫn làm Pod bị khoá ở chiều đó.", "A policy with peers none lets nobody in, yet it still closes that direction.")],
   _np, '''
p, c, q = map(int, input().split())
labels = {}
for _ in range(p):
    name, *rest = input().split()
    labels[name] = rest
policies = [input().split() for _ in range(c)]

def matches(selector, pod):
    return selector == "*" or selector in labels[pod]

def side(pod, direction, peer, port):
    hits = [(peers, allowed) for selector, d, peers, allowed in policies if d == direction and matches(selector, pod)]
    return not hits or any(matches(peers, peer) and allowed in ("*", port) for peers, allowed in hits)

for _ in range(q):
    src, dst, port = input().split()
    if src == dst or side(src, "out", dst, port) and side(dst, "in", src, port):
        print("ALLOW")
    else:
        print("BLOCKED INGRESS" if side(src, "out", dst, port) else "BLOCKED EGRESS")
''')


def _helm(r):
    k = ["replicas", "image", "image.tag", "image.repo", "env", "probe.path", "probe.port", "probe", "resources.cpu", "resources.limits.memory", "resources"]
    gt = lambda: r.choice(["1", "3", "shop", "[a,b]", "[c]", "true", "null", "/ready", "1.4.2"])
    lop = [[f"{p}={r.choice(['1', 'shop', '[a,b]', '/ready'])}" for p in r.sample([x for x in k if x not in ("image", "probe", "resources")], r.randint(2, 6))]]
    lop += [[f"{r.choice(k)}={gt()}" for _ in range(r.randint(1, 4))] for _ in range(r.randint(1, 3))]
    return f"{len(lop)}\n" + "\n".join(f"{len(x)}\n" + "\n".join(x) for x in lop)


nc("dv_helm_values", "do_helm", 2, ("Trộn values của Helm", "Merge Helm values"),
   ("Giá trị đến từ nhiều lớp: values.yaml của chart, các tệp -f, rồi --set. Lớp sau đè lớp trước theo từng khoá. Ở đây mỗi giá trị viết thành một dòng đường.dẫn=giátrị. Gán một giá trị ở một đường dẫn thì xoá hết những gì nằm dưới đường dẫn đó, và nếu một đoạn phía trên đang là giá trị đơn thì giá trị đó cũng bị thay. Danh sách như [a,b] là một giá trị đơn nên bị thay cả cụm. Giá trị null xoá khoá.",
    "Values come from several layers: the chart's values.yaml, -f files, then --set. Later layers override earlier ones key by key. Here each value is written as one line path.to.key=value. Assigning at a path removes everything below that path, and if a part above it currently holds a single value, that value is replaced too. A list such as [a,b] is a single value, so it is replaced whole. The value null deletes the key."),
   ("Dòng 1: số lớp. Mỗi lớp: một dòng số mục rồi từng mục, áp dụng lần lượt.", "Line 1: the number of layers. Each layer: a line with its number of entries, then the entries, applied in order."),
   ("Các giá trị cuối cùng dạng đường.dẫn=giátrị, theo thứ tự chữ cái của đường dẫn. Không còn gì thì in EMPTY.", "The final values as path.to.key=value, sorted by path. If nothing is left, print EMPTY."),
   [("3\n4\nreplicas=1\nimage.repo=shop\nenv=[a,b]\nprobe.path=/ready\n3\nreplicas=3\nenv=[c]\nprobe=null\n1\nimage.tag=1.4.2", "env=[c]\nimage.repo=shop\nimage.tag=1.4.2\nreplicas=3")],
   ["2\n1\na.b=1\n1\na=null", "2\n2\na=1\nab=2\n1\na.b.c=3"],
   [("Giữ một từ điển phẳng từ đường dẫn tới giá trị, không cần dựng cây.", "Keep a flat dictionary from path to value; there is no need to build a tree."),
    ("Đường dẫn a.b nằm dưới a, nhưng ab thì không: hãy so với \"a.\".", "Path a.b is below a, but ab is not: compare with \"a.\".")],
   _helm, '''
values = {}
for _ in range(int(input())):
    for _ in range(int(input())):
        path, value = input().split("=", 1)
        values = {p: v for p, v in values.items() if p != path and not p.startswith(path + ".") and not path.startswith(p + ".")}
        if value != "null":
            values[path] = value
print("\\n".join(f"{p}={values[p]}" for p in sorted(values)) or "EMPTY")
''')


def _gitops(r):
    ten = ["api", "web", "queue", "cron", "debug", "cache"]
    v = lambda ds: {t: r.choice("123") for t in ds}
    last = v(r.sample(ten, r.randint(1, 5)))
    git = {t: (x if r.random() < 0.6 else r.choice("123")) for t, x in last.items() if r.random() < 0.8} | v(r.sample(ten, r.randint(0, 2)))
    cum = {t: (x if r.random() < 0.6 else r.choice("789")) for t, x in last.items() if r.random() < 0.85} | v(r.sample(ten, r.randint(0, 2)))
    w = lambda d: f"{len(d)}" + "".join(f" {k}={x}" for k, x in d.items())
    return f"{r.choice(['on', 'off'])} {r.choice(['on', 'off'])}\n{w(git)}\n{w(last)}\n{w(cum)}"


nc("dv_gitops", "do_gitops", 2, ("Một vòng đồng bộ GitOps", "One GitOps sync pass"),
   ("Tác nhân GitOps so ba thứ: Git (mong muốn), lần áp dụng trước, và cụm đang chạy. Có trong Git mà cụm không có: CREATE. Cụm có mà Git không có: nếu lần trước chính tác nhân đã tạo nó thì DELETE khi prune bật, ORPHAN khi prune tắt; nếu không thì bỏ qua, vì của người khác. Cả hai có mà khác phiên bản: nếu Git vừa đổi so với lần trước (hoặc lần trước chưa có) thì UPDATE; nếu Git không đổi tức là có người sửa tay, khi đó UPDATE nếu selfHeal bật, DRIFT nếu tắt.",
    "A GitOps agent compares three things: Git (the wish), the last applied set, and the running cluster. In Git but not in the cluster: CREATE. In the cluster but not in Git: if the agent applied it last time, DELETE with prune on and ORPHAN with prune off; otherwise ignore it, it belongs to someone else. In both with different versions: if Git changed since last time (or was not there), UPDATE; if Git did not change, somebody edited by hand, so UPDATE with selfHeal on and DRIFT with it off."),
   ("Dòng 1: prune và selfHeal, on hoặc off. Ba dòng tiếp: Git, lần áp dụng trước, cụm; mỗi dòng là số mục rồi các cặp tên=phiênbản.", "Line 1: prune and selfHeal, on or off. Three more lines: Git, last applied, cluster; each is a count followed by name=version pairs."),
   ("Mỗi hành động một dòng, theo tên: hành động và tên. Không có gì thì in SYNCED.", "One line per action, sorted by name: the action and the name. If there is nothing to do, print SYNCED."),
   [("off off\n3 api=2 web=1 queue=1\n3 api=1 web=1 cron=1\n4 api=1 web=7 cron=1 debug=1", "UPDATE api\nORPHAN cron\nCREATE queue\nDRIFT web")],
   ["on on\n1 a=1\n1 a=1\n1 a=1", "on on\n0\n1 a=1\n2 a=1 b=1"],
   [("Duyệt hợp của các tên trong Git và trong cụm.", "Walk the union of names in Git and in the cluster."),
    ("Chỉ có tên trong lần áp dụng trước mà không còn ở đâu nữa thì không cần làm gì.", "A name found only in the last applied set needs no action.")],
   _gitops, '''
prune, heal = (x == "on" for x in input().split())
git, last, cluster = (dict(p.split("=") for p in input().split()[1:]) for _ in range(3))
quiet = True
for name in sorted(git.keys() | cluster.keys()):
    action = None
    if name not in cluster:
        action = "CREATE"
    elif name not in git:
        if name in last:
            action = "DELETE" if prune else "ORPHAN"
    elif git[name] != cluster[name]:
        action = "UPDATE" if heal or last.get(name) != git[name] else "DRIFT"
    if action:
        quiet = False
        print(action, name)
if quiet:
    print("SYNCED")
''')


# ==============================================================================
# VẬN HÀNH
# ==============================================================================
def _wrr(r):
    may = [f"{t} {r.randint(1, 6)}" for t in r.sample(["a", "b", "c", "d"], r.randint(1, 4))]
    ten = [m.split()[0] for m in may]
    sk = [r.choice(["get"] * 6 + [f"down {r.choice(ten)}", f"up {r.choice(ten)}"]) for _ in range(r.randint(5, 18))]
    return f"{len(may)} {len(sk) + 1}\n" + "\n".join([*may, "get", *sk])


nc("dv_vong_tron", "do_lb", 2, ("Vòng tròn có trọng số của nginx", "nginx weighted round robin"),
   ("Mỗi máy có trọng số và một điểm, lúc đầu bằng 0. Với mỗi yêu cầu: mọi máy đang sống cộng trọng số vào điểm; chọn máy sống có điểm cao nhất (bằng nhau thì máy khai báo trước); trừ khỏi điểm của nó tổng trọng số các máy đang sống. Máy bị down không tham gia và giữ nguyên điểm tới khi up lại.",
    "Each server has a weight and a score that starts at 0. For each request: every live server adds its weight to its score; pick the live server with the highest score (ties go to the one declared first); subtract the total weight of the live servers from its score. A server that is down takes no part and keeps its score until it is up again."),
   ("Dòng 1: n q. Sau đó n dòng: tên và trọng số. Rồi q sự kiện: get, down tên, hoặc up tên.", "Line 1: n q. Then n lines: name and weight. Then q events: get, down name, or up name."),
   ("Với mỗi get, tên máy được chọn, hoặc 503 nếu không còn máy nào sống.", "For each get, the chosen server, or 503 if none is alive."),
   [("2 6\na 2\nb 1\nget\nget\nget\ndown a\nget\nget", "a\nb\na\nb\nb")],
   ["1 3\na 1\ndown a\nget\nup a", "3 4\na 1\nb 1\nc 1\nget\nget\nget\nget"],
   [("max trả về phần tử đầu tiên trong các phần tử bằng nhau, đúng với luật hoà của bài.", "max returns the first of equal items, which matches the tie rule here."),
    ("Tổng trọng số chỉ tính các máy đang sống ở lúc đó.", "The total weight counts only the servers alive at that moment.")],
   _wrr, '''
n, q = map(int, input().split())
weight = {}
for _ in range(n):
    name, w = input().split()
    weight[name] = int(w)
score, down = dict.fromkeys(weight, 0), set()
for _ in range(q):
    event, *name = input().split()
    if event == "down":
        down.add(name[0])
    elif event == "up":
        down.discard(name[0])
    else:
        live = [s for s in weight if s not in down]
        if not live:
            print(503)
            continue
        for s in live:
            score[s] += weight[s]
        best = max(live, key=score.get)
        score[best] -= sum(weight[s] for s in live)
        print(best)
''')


def _log(r):
    d = []
    for _ in range(r.randint(5, 25)):
        d.append(r.choice([f"{r.choice(['/home', '/cart', '/search'])} {r.choice([200, 200, 200, 201, 404, 500, 503])} {r.choice([r.randint(5, 60), r.randint(5, 60), r.randint(300, 2000)])}"] * 9 +
                          ["Traceback (most recent call last):", "/home 200", "/cart abc 12", ""]))
    return f"{len(d) + 1}\n/home 200 {r.randint(1, 99)}\n" + "\n".join(d)


nc("dv_phan_vi", "do_log", 2, ("Đường dẫn nào chậm và hay lỗi?", "Which route is slow and failing?"),
   ("Mỗi dòng log tốt có đúng ba phần: đường dẫn, mã trạng thái, số mili giây; hai phần sau là số nguyên không âm. Với mỗi đường dẫn, hãy tính số yêu cầu, số lỗi (mã từ 500) và p95 theo thứ hạng gần nhất: xếp tăng dần rồi lấy phần tử thứ ⌈0,95 × n⌉. Log thật luôn có dòng hỏng: đếm chúng, đừng để chương trình chết.",
    "A good log line has exactly three parts: route, status code, milliseconds; the last two are non-negative integers. For each route compute the number of requests, the errors (status 500 and up) and the nearest-rank p95: sort ascending and take item number ⌈0.95 × n⌉. Real logs always contain broken lines: count them, do not crash."),
   ("Dòng 1: n. Sau đó n dòng log, có thể có dòng trống.", "Line 1: n. Then n log lines, some possibly empty."),
   ("Mỗi đường dẫn một dòng: đường dẫn, số yêu cầu, số lỗi, p95; p95 lớn đứng trước, bằng nhau thì theo đường dẫn. Dòng cuối: BROKEN và số dòng hỏng.", "One line per route: route, requests, errors, p95; larger p95 first, ties by route. Last line: BROKEN and the number of broken lines."),
   [("5\n/home 200 12\n/cart 500 900\n/home 200 30\nTraceback (most recent call last):\n/cart 200 40", "/cart 2 1 900\n/home 2 0 30\nBROKEN 1")],
   ["2\n/a 499 5\n\n", "21\n" + "\n".join(f"/a 200 {i}" for i in range(21))],
   [("Làm tròn lên bằng số nguyên: (95 * n + 99) // 100.", "Round up with integers: (95 * n + 99) // 100."),
    ("isdigit() cho biết một phần có phải số nguyên không âm hay không.", "isdigit() tells whether a part is a non-negative integer.")],
   _log, '''
routes, broken = {}, 0
for _ in range(int(input())):
    parts = input().split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        broken += 1
        continue
    routes.setdefault(parts[0], []).append((int(parts[2]), int(parts[1])))
rows = []
for route, seen in routes.items():
    times = sorted(ms for ms, _ in seen)
    p95 = times[(95 * len(times) + 99) // 100 - 1]
    rows.append((-p95, route, len(seen), sum(code >= 500 for _, code in seen)))
for p95, route, count, errors in sorted(rows):
    print(route, count, errors, -p95)
print("BROKEN", broken)
''')


def _counter(r):
    def s():
        x, v = r.randint(0, 500), []
        for _ in range(r.randint(2, 8)):
            v.append(x)
            x = r.randint(0, 30) if r.random() < 0.2 else x + r.choice([0, r.randint(1, 90)])
        return " ".join(map(str, v))
    d = [f"{t} {s()}" for t in r.sample(["web-1", "web-2", "web-3", "web-4"], r.randint(1, 4))]
    return f"{len(d)}\n" + "\n".join(d)


nc("dv_bo_dem", "do_giam_sat", 1, ("Bộ đếm về 0 giữa chừng", "A counter that resets"),
   ("Counter chỉ tăng, và về 0 khi chương trình khởi động lại. Hãy tính lượng tăng của từng máy: cộng chênh lệch giữa hai mẫu liền nhau; nếu mẫu sau nhỏ hơn mẫu trước thì máy vừa khởi động lại, và lượng tăng của đoạn đó là chính giá trị mẫu sau. Tính từng máy trước rồi mới cộng.",
    "A counter only goes up, and returns to 0 when the program restarts. Compute the increase of each machine: add the differences between neighbouring samples; if a sample is smaller than the one before, the machine restarted and the increase of that step is the new sample itself. Work per machine first, then add up."),
   ("Dòng 1: n. Sau đó n dòng: tên máy và các mẫu theo thời gian (ít nhất hai).", "Line 1: n. Then n lines: machine name and its samples in time order (at least two)."),
   ("Mỗi máy một dòng: tên, lượng tăng, số lần khởi động lại. Dòng cuối: TOTAL và tổng lượng tăng.", "One line per machine: name, increase, number of restarts. Last line: TOTAL and the sum of the increases."),
   [("2\na 100 160 20 80\nb 5 5 9", "a 140 1\nb 4 0\nTOTAL 144")],
   ["1\nx 7 0", "1\nx 5 4 3 2"],
   [("zip(mẫu, mẫu[1:]) cho từng cặp liền nhau.", "zip(samples, samples[1:]) gives each neighbouring pair."),
    ("Với mẫu 160 rồi 20: lượng tăng là 20, không phải -140.", "For samples 160 then 20 the increase is 20, not -140.")],
   _counter, '''
total = 0
for _ in range(int(input())):
    name, *samples = input().split()
    samples = list(map(int, samples))
    grown = restarts = 0
    for before, after in zip(samples, samples[1:]):
        if after < before:
            restarts += 1
            grown += after
        else:
            grown += after - before
    total += grown
    print(name, grown, restarts)
print("TOTAL", total)
''')

nc("dv_dot_ngan_sach", "do_giam_sat", 3, ("Cảnh báo theo tốc độ đốt ngân sách", "Burn-rate alerting"),
   ("SLO cho phép b lỗi trên mỗi 1000 yêu cầu. Tốc độ đốt của một cửa sổ là tỷ lệ lỗi trong cửa sổ chia cho tỷ lệ được phép. Cảnh báo bật ở phút nào mà tốc độ đốt lớn hơn f ở cả cửa sổ dài L phút lẫn cửa sổ ngắn S phút, tính tới hết phút đó. Ở những phút đầu, cửa sổ chỉ gồm các phút đã có. Cửa sổ không có yêu cầu nào thì tốc độ đốt bằng 0.",
    "The SLO allows b failures per 1000 requests. The burn rate of a window is its error ratio divided by the allowed ratio. The alert is on in every minute where the burn rate exceeds f in both the long window of L minutes and the short window of S minutes ending with that minute. In the first minutes a window contains only the minutes so far. A window with no requests has burn rate 0."),
   ("Dòng 1: b f L S. Dòng 2: n. Sau đó n dòng: số yêu cầu và số lỗi của phút 1, 2, …", "Line 1: b f L S. Line 2: n. Then n lines: requests and failures of minute 1, 2, …"),
   ("Mỗi đợt cảnh báo một dòng: ALERT phút bắt đầu-phút cuối còn bật. Không có đợt nào thì in QUIET.", "One line per alert period: ALERT first minute-last minute on. If there is none, print QUIET."),
   [("10 5 4 2\n8\n100 0\n100 1\n100 30\n100 30\n100 0\n100 0\n100 0\n100 0", "ALERT 3-5")],
   ["1 1 1 1\n2\n0 0\n1000 1", "1 1 2 1\n1\n10 10"],
   [("Tránh số thực: lỗi × 1000 > f × b × yêu cầu.", "Avoid fractions: failures × 1000 > f × b × requests."),
    ("Mảng tổng cộng dồn cho tổng của mỗi cửa sổ trong một phép trừ.", "Prefix sums give each window's total with one subtraction.")],
   lambda r: (lambda L, n: f"{r.choice([1, 5, 10])} {r.randint(2, 15)} {L} {r.randint(1, L)}\n{n}\n" + "\n".join(f"{q} {min(q, r.choice([0, 0, 1, q // 20, q // 4, q // 2]))}" for q in (r.choice([0, 50, 100, 200, 400]) for _ in range(n))))(r.randint(2, 8), r.randint(4, 20)), '''
allowed, factor, long, short = map(int, input().split())
n = int(input())
asked, failed = [0], [0]
for _ in range(n):
    q, e = map(int, input().split())
    asked.append(asked[-1] + q)
    failed.append(failed[-1] + e)

def burning(t, window):
    start = max(0, t - window)
    return (failed[t] - failed[start]) * 1000 > factor * allowed * (asked[t] - asked[start])

periods = []
for t in range(1, n + 1):
    if burning(t, long) and burning(t, short):
        if periods and periods[-1][1] == t - 1:
            periods[-1][1] = t
        else:
            periods.append([t, t])
for first, last in periods:
    print(f"ALERT {first}-{last}")
if not periods:
    print("QUIET")
''')


def _tl(r):
    lu = [f"{r.choice(['accept', 'accept', 'drop'])} {r.choice(['in', 'out'])} {r.choice(['tcp', 'udp'])} {r.choice(['22', '53', '80', '443', '*'])}" for _ in range(r.randint(1, 6))]
    goi, da = [], []
    for _ in range(r.randint(3, 10)):
        if da and r.random() < 0.45:
            c, g, a, b = r.choice(da)
            goi.append(f"{'out' if c == 'in' else 'in'} {g} {b} {a}")
            continue
        c, g = r.choice(["in", "out"]), r.choice(["tcp", "udp"])
        ta, ho = f"10.0.0.5:{r.randint(40000, 40003)}", f"{r.choice(['1.1.1.1', '2.2.2.2'])}:{r.randint(50000, 50002)}"
        p = r.choice([22, 53, 80, 443, 5432])
        a, b = (ho, f"10.0.0.5:{p}") if c == "in" else (ta, f"{ho.split(':')[0]}:{p}")
        da.append((c, g, a, b))
        goi.append(f"{c} {g} {a} {b}")
    return f"{len(lu)} {len(goi)}\n" + "\n".join(lu + goi)


nc("dv_nho_ket_noi", "do_tuong_lua", 2, ("Tường lửa có nhớ kết nối", "A stateful firewall"),
   ("Xét từng gói. Nếu gói thuộc một kết nối đã được chấp nhận (cùng giao thức, cùng cặp địa chỉ:cổng, theo chiều nào cũng được) thì cho qua và in ESTABLISHED. Nếu không, xét luật từ trên xuống: luật đầu tiên khớp chiều, giao thức và cổng đích quyết định. Được accept thì ghi nhớ kết nối và in NEW. Bị drop, hoặc không luật nào khớp, thì in DROP.",
    "Judge each packet. If it belongs to an accepted connection (same protocol and the same pair of address:port, in either direction) let it pass and print ESTABLISHED. Otherwise go through the rules from the top: the first rule matching direction, protocol and destination port decides. On accept, remember the connection and print NEW. On drop, or if no rule matches, print DROP."),
   ("Dòng 1: n q. Sau đó n luật: accept hoặc drop, in hoặc out, tcp hoặc udp, cổng hoặc *. Rồi q gói: in hoặc out, giao thức, nguồn địachỉ:cổng, đích địachỉ:cổng.", "Line 1: n q. Then n rules: accept or drop, in or out, tcp or udp, port or *. Then q packets: in or out, protocol, source address:port, destination address:port."),
   ("Mỗi gói một dòng: ESTABLISHED, NEW hoặc DROP.", "One line per packet: ESTABLISHED, NEW or DROP."),
   [("2 4\naccept in tcp 443\naccept out udp 53\nin tcp 1.1.1.1:50000 10.0.0.5:443\nout tcp 10.0.0.5:443 1.1.1.1:50000\nin udp 9.9.9.9:53 10.0.0.5:40000\nout udp 10.0.0.5:40000 9.9.9.9:53", "NEW\nESTABLISHED\nDROP\nNEW")],
   ["2 1\ndrop in tcp 22\naccept in tcp *\nin tcp 1.1.1.1:1 10.0.0.5:22", "1 2\naccept in udp *\nin udp 1.1.1.1:5 10.0.0.5:6\nin tcp 1.1.1.1:5 10.0.0.5:6"],
   [("Lưu kết nối bằng (giao thức, tập hai đầu) thì không cần xét riêng chiều về.", "Store a connection as (protocol, set of both ends) and the return direction needs no special case."),
    ("Gói bị chặn không tạo ra kết nối nào.", "A dropped packet creates no connection.")],
   _tl, '''
n, q = map(int, input().split())
rules = [input().split() for _ in range(n)]
known = set()
for _ in range(q):
    direction, proto, src, dst = input().split()
    flow = (proto, frozenset((src, dst)))
    if flow in known:
        print("ESTABLISHED")
        continue
    port = dst.split(":")[1]
    verdict = next((v for v, d, p, allowed in rules if (d, p) == (direction, proto) and allowed in ("*", port)), "drop")
    if verdict == "accept":
        known.add(flow)
        print("NEW")
    else:
        print("DROP")
''')


def _acl(r):
    kh = lambda: r.choice(["443-443", "80-80", "22-22", "1024-65535", "0-65535", "50000-60000", "0-1023"])
    so = r.sample(range(10, 400, 10), r.randint(2, 7))
    lu = [f"{r.choice(['in', 'out'])} {x} {r.choice(['allow', 'allow', 'deny'])} {kh()}" for x in so]
    sg = [kh() for _ in range(r.randint(1, 3))]
    kn = [f"{r.choice([r.randint(1024, 65535), r.randint(50000, 60000)])} {r.choice([22, 80, 443, 5432])}" for _ in range(r.randint(2, 6))]
    return f"{len(lu)} {len(kn)}\n" + "\n".join(lu) + "\n" + " ".join(sg) + "\n" + "\n".join(kn)


nc("dv_nacl", "do_cloud", 2, ("Gói trả lời bị chặn ở đâu?", "Where is the reply blocked?"),
   ("Khách từ Internet mở kết nối tới máy chủ trong mạng ảo. Đường đi: network ACL chiều vào (theo cổng đích của yêu cầu), security group chiều vào (theo cùng cổng đó), rồi gói trả lời qua network ACL chiều ra, lúc này cổng đích là cổng của khách. ACL xét luật theo số từ nhỏ tới lớn, luật đầu tiên khớp quyết định, không khớp thì chặn. Security group chỉ có luật cho phép và nhớ kết nối nên không xét gói trả lời.",
    "A client on the Internet connects to a server in a virtual network. The path: the inbound network ACL (on the request's destination port), the inbound security group (on the same port), then the reply passes the outbound network ACL, where the destination port is the client's port. An ACL tries its rules from the smallest number; the first match decides, no match means blocked. The security group has only allow rules and remembers connections, so it does not check the reply."),
   ("Dòng 1: n q. Sau đó n luật ACL: in hoặc out, số thứ tự, allow hoặc deny, khoảng cổng a-b. Dòng tiếp: các khoảng cổng security group cho vào. Rồi q kết nối: cổng của khách, cổng máy chủ.", "Line 1: n q. Then n ACL rules: in or out, rule number, allow or deny, port range a-b. Next line: the port ranges the security group lets in. Then q connections: client port, server port."),
   ("Mỗi kết nối một dòng: chỗ chặn đầu tiên là ACL IN, SECURITY GROUP hoặc ACL OUT; nếu thông thì in OK.", "One line per connection: the first place that blocks it, ACL IN, SECURITY GROUP or ACL OUT; print OK if it works."),
   [("3 3\nin 100 allow 443-443\nin 90 deny 22-22\nout 100 allow 1024-50000\n443-443 22-22\n40000 443\n51000 443\n40000 22", "OK\nACL OUT\nACL IN")],
   ["0 1\n80-80\n5000 80", "2 1\nin 1 allow 0-65535\nout 1 allow 0-65535\n443-443\n5000 80"],
   [("Sắp xếp luật theo số, không theo thứ tự nhập.", "Sort the rules by number, not by input order."),
    ("Viết một hàm acl(chiều, cổng) rồi gọi nó hai lần với hai cổng khác nhau.", "Write acl(direction, port) and call it twice with two different ports.")],
   _acl, '''
n, q = map(int, input().split())
rules = []
for _ in range(n):
    direction, number, verdict, ports = input().split()
    rules.append((int(number), direction, verdict, *map(int, ports.split("-"))))
rules.sort()
group = [tuple(map(int, r.split("-"))) for r in input().split()]

def acl(way, port):
    return next((verdict == "allow" for _, d, verdict, a, b in rules if d == way and a <= port <= b), False)

for _ in range(q):
    client, server = map(int, input().split())
    if not acl("in", server):
        print("ACL IN")
    elif not any(a <= server <= b for a, b in group):
        print("SECURITY GROUP")
    elif not acl("out", client):
        print("ACL OUT")
    else:
        print("OK")
''')


def _dora(r):
    d, t = [], 0
    for _ in range(r.randint(2, 12)):
        t += r.randint(1, 40)
        h = r.random() < 0.3
        d.append(f"{max(0, t - r.randint(0, 60))} {t} {t + r.randint(1, 50) if h else '-'} {'fix' if r.random() < 0.25 else 'planned'}")
    return f"{r.choice([7, 14, 28, 30])}\n{len(d)}\n" + "\n".join(d)


nc("dv_dora", "do_su_co", 2, ("Năm chỉ số DORA từ nhật ký triển khai", "The five DORA metrics from a deploy log"),
   ("Từ nhật ký triển khai, hãy tính năm chỉ số DORA. Lead time: trung vị của (giờ triển khai - giờ commit). Tần suất: số lần triển khai mỗi tuần. Thời gian hồi phục: trung vị của (giờ hồi phục - giờ triển khai) ở các lần hỏng. Tỷ lệ thay đổi hỏng: phần lần triển khai bị hỏng. Tỷ lệ làm lại: phần lần triển khai loại fix, tức là ngoài kế hoạch để chữa sự cố.",
    "From a deployment log, compute the five DORA metrics. Lead time: the median of (deploy hour - commit hour). Frequency: deployments per week. Recovery time: the median of (recovery hour - deploy hour) over failed deployments. Change fail rate: the share of deployments that failed. Rework rate: the share of type fix, unplanned deployments that repair an incident."),
   ("Dòng 1: số ngày của nhật ký. Dòng 2: n. Sau đó n dòng: giờ commit, giờ triển khai, giờ hồi phục (dấu - nếu không hỏng), planned hoặc fix.", "Line 1: days covered by the log. Line 2: n. Then n lines: commit hour, deploy hour, recovery hour (- if it did not fail), planned or fix."),
   ("Năm dòng: LEAD trung vị h; FREQUENCY số lần mỗi tuần, làm tròn xuống; RECOVERY trung vị h hoặc none; FAIL và REWORK theo phần trăm làm tròn xuống, có dấu %. Trung vị của số phần tử chẵn là trung bình của hai số giữa; trung vị luôn in một chữ số sau dấu chấm.", "Five lines: LEAD median h; FREQUENCY per week, rounded down; RECOVERY median h or none; FAIL and REWORK as percentages rounded down, with %. The median of an even count is the mean of the two middle values; medians are always printed with one decimal."),
   [("7\n4\n0 5 - planned\n2 10 13 planned\n10 11 - fix\n12 30 - planned", "LEAD 6.5 h\nFREQUENCY 4\nRECOVERY 3.0 h\nFAIL 25%\nREWORK 25%")],
   ["30\n1\n0 0 - planned", "7\n3\n0 1 2 fix\n0 1 9 fix\n0 1 5 fix"],
   [("Trung vị của số nguyên luôn kết thúc bằng .0 hoặc .5, nên in một chữ số là chính xác.", "A median of integers always ends in .0 or .5, so one decimal is exact."),
    ("Số lần mỗi tuần làm tròn xuống: n * 7 // ngày.", "Per week rounded down: n * 7 // days.")],
   _dora, '''
from statistics import median
days, n = int(input()), int(input())
rows = [input().split() for _ in range(n)]
lead = [int(d) - int(c) for c, d, _, _ in rows]
recovery = [int(r) - int(d) for _, d, r, _ in rows if r != "-"]
print(f"LEAD {median(lead):.1f} h")
print("FREQUENCY", n * 7 // days)
print("RECOVERY", f"{median(recovery):.1f} h" if recovery else "none")
print(f"FAIL {100 * len(recovery) // n}%")
print(f"REWORK {100 * sum(kind == 'fix' for *_, kind in rows) // n}%")
''')


def _cong(r):
    h = "".join(r.choice("0123456789abcdef") for _ in range(64))
    d = []
    for t in r.sample(["shop", "api", "cron", "mail", "search"], r.randint(1, 4)):
        tot = {"image": f"reg/{t}@sha256:{h}", "replicas": str(r.randint(2, 5)), "cpu.request": "200m", "memory.request": "256", "memory.limit": "256", "probe": "/ready", "nonroot": "true"}
        if r.random() < 0.8:
            for k in r.sample([*tot], r.randint(1, 3)):
                v = {"image": f"reg/{t}:latest", "replicas": "1", "memory.limit": r.choice(["128", ""]), "nonroot": r.choice(["false", ""])}.get(k, "")
                if v:
                    tot[k] = v
                else:
                    del tot[k]
        if r.random() < 0.6:
            tot[r.choice(["env.DB_PASSWORD", "env.API_TOKEN", "env.MODE", "env.SECRET_KEY"])] = r.choice(["hunter2", "ref:vault/db", "prod"])
        d.append(" ".join([t, *(f"{k}={v}" for k, v in tot.items())]))
    return f"{len(d)}\n" + "\n".join(d)


nc("dv_cong_trien_khai", "do_du_an", 3, ("Cổng chặn trước production", "The gate before production"),
   ("Viết cổng kiểm tra cuối cùng của pipeline. Các lỗi, theo đúng thứ tự này. IMAGE: image không kết thúc bằng @sha256: và 64 chữ số hệ 16 thường. REPLICAS: ít hơn 2 bản (không khai là 1). REQUESTS: thiếu cpu.request hoặc memory.request. LIMIT: thiếu memory.limit, hoặc nó nhỏ hơn memory.request. PROBE: không có probe. ROOT: nonroot không phải true. SECRET: có biến env. mà tên chứa PASSWORD, TOKEN hoặc SECRET và giá trị không bắt đầu bằng ref:.",
    "Write the last gate of a pipeline. The faults, in exactly this order. IMAGE: the image does not end in @sha256: and 64 lowercase hex digits. REPLICAS: fewer than 2 copies (1 if not given). REQUESTS: cpu.request or memory.request is missing. LIMIT: memory.limit is missing or smaller than memory.request. PROBE: no probe. ROOT: nonroot is not true. SECRET: an env. variable whose name contains PASSWORD, TOKEN or SECRET and whose value does not start with ref:."),
   ("Dòng 1: n. Sau đó n dòng: tên ứng dụng rồi các cặp khoá=giátrị. Bộ nhớ là số nguyên Mi.", "Line 1: n. Then n lines: application name followed by key=value pairs. Memory is an integer in Mi."),
   ("Mỗi ứng dụng một dòng: tên rồi DEPLOY, hoặc tên rồi BLOCKED và các lỗi. Dòng cuối: số ứng dụng được triển khai trên tổng số, dạng a/b.", "One line per application: its name and DEPLOY, or its name, BLOCKED and the faults. Last line: applications deployed out of the total, as a/b."),
   [("2\nshop image=reg/shop:latest cpu.request=200m memory.request=256 memory.limit=128 nonroot=true env.DB_PASSWORD=x\napi image=reg/api@sha256:" + "ab" * 32 + " replicas=2 cpu.request=1 memory.request=64 memory.limit=64 probe=/ready nonroot=true env.DB_PASSWORD=ref:vault/db", "shop BLOCKED IMAGE REPLICAS LIMIT PROBE SECRET\napi DEPLOY\n1/2")],
   ["1\nx image=a@sha256:" + "0" * 63, "1\nx image=a@sha256:" + "0" * 64 + " replicas=2 cpu.request=1 memory.request=1 memory.limit=1 probe=/a nonroot=true env.TOKENS=ref:"],
   [("Tách ở dấu = đầu tiên, vì giá trị có thể chứa dấu =.", "Split at the first =, because values may contain one."),
    ("Thiếu memory.request đã được báo ở REQUESTS; khi đó LIMIT chỉ báo nếu thiếu memory.limit.", "A missing memory.request is already reported as REQUESTS; then LIMIT is reported only if memory.limit is missing.")],
   _cong, '''
import re
passed = 0
n = int(input())
for _ in range(n):
    name, *pairs = input().split()
    m = dict(p.split("=", 1) for p in pairs)
    faults = {
        "IMAGE": not re.search("@sha256:[0-9a-f]{64}$", m.get("image", "")),
        "REPLICAS": int(m.get("replicas", 1)) < 2,
        "REQUESTS": "cpu.request" not in m or "memory.request" not in m,
        "LIMIT": "memory.limit" not in m or int(m["memory.limit"]) < int(m.get("memory.request", 0)),
        "PROBE": "probe" not in m,
        "ROOT": m.get("nonroot") != "true",
        "SECRET": any(k.startswith("env.") and any(w in k for w in ("PASSWORD", "TOKEN", "SECRET")) and not v.startswith("ref:") for k, v in m.items()),
    }
    bad = [f for f, wrong in faults.items() if wrong]
    passed += not bad
    print(name, *(["BLOCKED", *bad] if bad else ["DEPLOY"]))
print(f"{passed}/{n}")
''')
