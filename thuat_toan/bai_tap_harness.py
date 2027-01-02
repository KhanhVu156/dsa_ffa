"""
BÀI TẬP HARNESS ENGINEERING

Mỗi bài đọc ở bai_doc/ha_*.txt có ít nhất một bài. Người học viết từng phần của harness: luật quyền, cảm biến, khoá việc, cổng dừng.
Không bài nào gọi mô hình thật.
"""

from .bai_tap_nc import nc


# ==============================================================================
# NỀN MÓNG
# ==============================================================================
_KIEM_SOAT = ["agents_md", "linter", "typecheck", "review_agent", "skill", "codemod", "unit_tests", "template", "llm_judge", "arch_test"]


def _huong_cam(r):
    ten = r.sample(_KIEM_SOAT, r.randint(1, 8))
    return f"{len(ten)}\n" + "\n".join(f"{t} {r.choice(['before', 'after', 'after'])} {r.choice(['tool', 'model'])}" for t in ten)


nc("lm_huong_cam", "ha_la_gi", 1, ("Hướng dẫn hay cảm biến", "Guide or sensor"),
   ("Bộ phận tác động trước khi tác tử làm là hướng dẫn, đo sau khi làm là cảm biến. Máy tính toán cho kết quả chắc chắn, mô hình thì không. Hãy xếp từng bộ phận và chỉ ra harness còn thiếu loại nào.",
    "A control acting before the agent is a guide; one measuring afterwards is a sensor. Tools are deterministic, models are not. Sort each control and point out what the harness lacks."),
   ("Dòng 1: n. Sau đó n dòng: tên, before hoặc after, tool hoặc model.", "Line 1: n. Then n lines: name, before or after, tool or model."),
   ("Bốn dòng theo thứ tự computational guide, inferential guide, computational sensor, inferential sensor: tên loại, dấu hai chấm, các bộ phận theo thứ tự nhập, hoặc none.",
    "Four lines in the order computational guide, inferential guide, computational sensor, inferential sensor: the kind, a colon, its controls in input order, or none."),
   [("3\nagents_md before model\nlinter after tool\narch_test after tool", "computational guide: none\ninferential guide: agents_md\ncomputational sensor: linter arch_test\ninferential sensor: none")],
   ["1\nllm_judge after model"],
   [("before nghĩa là guide, after nghĩa là sensor.", "before means guide, after means sensor."), ("Lặp qua bốn cặp theo đúng thứ tự cần in.", "Loop over the four pairs in the order to print.")],
   _huong_cam, '''
rows = [input().split() for _ in range(int(input()))]
for when, side in (("before", "guide"), ("after", "sensor")):
    for how, kind in (("tool", "computational"), ("model", "inferential")):
        names = [name for name, w, h in rows if (w, h) == (when, how)]
        print(f"{kind} {side}: {' '.join(names) or 'none'}")
''')


def _hoi_phuc(r):
    dong, mo = [], []
    for i in range(1, r.randint(3, 9)):
        dong.append(f"call {i} {r.choice(['read_file', 'search', 'send_email', 'run_tests', 'transfer', 'write_file'])}")
        mo.append(i)
        while mo and r.random() < 0.6:
            dong.append(f"result {mo.pop(r.randrange(len(mo)))}")
    return "read_file search run_tests\n" + f"{len(dong)}\n" + "\n".join(dong)


nc("lm_hoi_phuc", "ha_vong_lap", 2, ("Nối lại phiên bị đứt", "Resume a broken session"),
   ("Harness chết giữa chừng. Nhật ký phiên ghi lời gọi trước khi chạy và kết quả sau khi chạy. Hãy tìm các lời gọi chưa có kết quả: công cụ an toàn khi chạy lại thì gọi lại, công cụ khác phải kiểm tra trước.",
    "The harness died midway. The session log records each call before it runs and its result afterwards. Find the calls without a result: tools that are safe to repeat are retried, others must be checked first."),
   ("Dòng 1: các công cụ an toàn khi chạy lại. Dòng 2: n. Sau đó n dòng: call MÃ CÔNG_CỤ hoặc result MÃ.", "Line 1: tools that are safe to repeat. Line 2: n. Then n lines: call ID TOOL or result ID."),
   ("Mỗi lời gọi còn mở một dòng theo thứ tự trong nhật ký: RETRY MÃ hoặc CHECK MÃ. Nếu không có, in CLEAN. Dòng cuối: NEXT và mã kế tiếp (mã lớn nhất cộng 1).",
    "One line per open call in log order: RETRY ID or CHECK ID. If there are none, print CLEAN. Last line: NEXT and the next id (largest id plus 1)."),
   [("read_file search\n5\ncall 1 read_file\nresult 1\ncall 2 send_email\ncall 3 search\nresult 3", "CHECK 2\nNEXT 4")],
   ["read_file\n2\ncall 1 read_file\nresult 1", "read_file\n2\ncall 1 read_file\ncall 2 transfer"],
   [("Dùng từ điển mã → công cụ; gặp result thì xoá mã đó.", "Use a dictionary id → tool; on result, remove the id."), ("Từ điển của Python giữ thứ tự thêm vào.", "Python dictionaries keep insertion order.")],
   _hoi_phuc, '''
safe = set(input().split())
still_open, last = {}, 0
for _ in range(int(input())):
    kind, number, *tool = input().split()
    if kind == "call":
        still_open[number] = tool[0]
        last = max(last, int(number))
    else:
        still_open.pop(number)
for number, tool in still_open.items():
    print("RETRY" if tool in safe else "CHECK", number)
if not still_open:
    print("CLEAN")
print("NEXT", last + 1)
''')


def _tim_log(r):
    n = r.randint(6, 16)
    dong = [r.choice(["ok request", "ok cache hit", "WARN slow query", "ERROR timeout", "ok login"]) for _ in range(n)]
    return f"{r.choice(['ERROR', 'ERROR', 'WARN', 'login', 'FATAL'])} {r.randint(0, 2)} {r.randint(1, 3)}\n{n}\n" + "\n".join(dong)


nc("lm_tim_log", "ha_cong_cu", 2, ("Công cụ tìm log cho tác tử", "A log search tool for agents"),
   ("Trả cả tệp log là đốt ngữ cảnh. Hãy viết công cụ chỉ trả vài chỗ khớp đầu tiên kèm dòng xung quanh, gộp các đoạn chồng hoặc kề nhau, và nói rõ còn bao nhiêu chỗ chưa xem.",
    "Returning a whole log file burns context. Write a tool that returns only the first few matches with surrounding lines, merges pieces that overlap or touch, and says how many matches remain."),
   ("Dòng 1: từ cần tìm, số dòng ngữ cảnh c, giới hạn k. Dòng 2: n. Sau đó n dòng log.", "Line 1: the word to find, context lines c, limit k. Line 2: n. Then n log lines."),
   ("Dòng đầu: số chỗ khớp rồi chữ hits. Sau đó các dòng quanh k chỗ khớp đầu tiên, dạng SỐ: NỘI DUNG, tính từ 1; giữa hai đoạn rời nhau in --. Nếu còn chỗ khớp chưa xem, dòng cuối là MORE và số còn lại.",
    "First line: the number of matches and the word hits. Then the lines around the first k matches as NUMBER: TEXT, counted from 1; print -- between separate pieces. If matches remain, end with MORE and how many."),
   [("ERROR 1 2\n8\nok a\nERROR b\nok c\nok d\nok e\nok f\nERROR g\nERROR h", "3 hits\n1: ok a\n2: ERROR b\n3: ok c\n--\n6: ok f\n7: ERROR g\n8: ERROR h\nMORE 1")],
   ["FATAL 2 3\n2\nok a\nok b", "ERROR 1 3\n4\nERROR a\nok b\nok c\nERROR d"],
   [("Gom số dòng cần in vào một tập rồi sắp xếp; đoạn chồng nhau tự gộp.", "Collect the line numbers into a set and sort it; overlapping pieces merge by themselves."),
    ("In -- khi số dòng nhảy quá 1 so với dòng vừa in.", "Print -- when the line number jumps by more than 1.")],
   _tim_log, '''
word, c, k = input().split()
c, k = int(c), int(k)
lines = [input() for _ in range(int(input()))]
hits = [i for i, line in enumerate(lines) if word in line]
print(len(hits), "hits")
show = sorted({j for i in hits[:k] for j in range(max(0, i - c), min(len(lines), i + c + 1))})
for before, j in zip([None] + show, show):
    if before is not None and j > before + 1:
        print("--")
    print(f"{j + 1}: {lines[j]}")
if len(hits) > k:
    print("MORE", len(hits) - k)
''')


def _ban_do_tai_lieu(r):
    ten = ["AGENTS.md"] + r.sample(["ARCHITECTURE.md", "docs/plans.md", "docs/billing.md", "docs/cache.md", "docs/api.md", "docs/style.md", "docs/old.md"], r.randint(2, 6))
    dong = [f"{t}: {' '.join(r.sample(ten + ['docs/gone.md', 'docs/todo.md'], r.randint(0, 3)))}".rstrip() for t in ten]
    return f"{len(dong)}\n" + "\n".join(dong)


nc("lm_ban_do_tai_lieu", "ha_ban_do", 2, ("Kiểm tra bản đồ tài liệu", "Check the documentation map"),
   ("Tác tử bắt đầu ở AGENTS.md và đi theo liên kết. Hãy báo những liên kết chết nó sẽ gặp và những trang nó không bao giờ tới được.",
    "The agent starts at AGENTS.md and follows links. Report the dead links it will meet and the pages it can never reach."),
   ("Dòng 1: n. Sau đó n dòng TRANG: các liên kết (có thể trống). AGENTS.md luôn có.", "Line 1: n. Then n lines PAGE: its links (possibly none). AGENTS.md is always present."),
   ("Các dòng DEAD TRANG LIÊN_KẾT chỉ cho những trang tới được, rồi các dòng LOST TRANG cho trang không tới được, đều theo thứ tự nhập. Nếu không có gì, in OK.",
    "Lines DEAD PAGE LINK, only for reachable pages, then lines LOST PAGE for unreachable pages, both in input order. If there is nothing, print OK."),
   [("4\nAGENTS.md: docs/plans.md docs/api.md\ndocs/api.md: docs/gone.md\ndocs/old.md: docs/api.md docs/lost.md\ndocs/plans.md:", "DEAD docs/api.md docs/gone.md\nLOST docs/old.md")],
   ["1\nAGENTS.md:", "2\nAGENTS.md: docs/a.md\ndocs/a.md: AGENTS.md"],
   [("Duyệt đồ thị từ AGENTS.md, chỉ đi vào trang có thật.", "Traverse the graph from AGENTS.md, entering only pages that exist."), ("Trang trỏ vòng lại nhau là chuyện thường; nhớ tập đã thăm.", "Pages that link back to each other are normal; keep a visited set.")],
   _ban_do_tai_lieu, '''
pages = {}
for _ in range(int(input())):
    page, links = input().split(":")
    pages[page] = links.split()
seen, todo = set(), ["AGENTS.md"]
while todo:
    page = todo.pop()
    if page in pages and page not in seen:
        seen.add(page)
        todo += pages[page]
out = [f"DEAD {p} {link}" for p in pages if p in seen for link in pages[p] if link not in pages]
out += [f"LOST {p}" for p in pages if p not in seen]
print("\\n".join(out) or "OK")
''')


def _tang_ma(r):
    tang = ["types", "config", "repo", "service", "runtime", "ui"][:r.randint(3, 6)]
    mien = ["billing", "search"]
    dong = [f"{r.choice(mien)}.{r.choice(tang)} {r.choice(mien)}.{r.choice(tang)}" for _ in range(r.randint(3, 8))]
    return " ".join(tang) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("lm_tang_ma", "ha_cam_bien", 2, ("Luật kiến trúc biết chỉ cách sửa", "An architecture rule that explains the fix"),
   ("Trong mỗi miền, một tầng chỉ được import tầng nằm bên trái nó. Giữa hai miền khác nhau, chỉ được import tầng types. Hãy viết cảm biến báo vi phạm và nói luôn tầng nào được phép.",
    "Within a domain a layer may import only layers to its left. Across domains only the types layer may be imported. Write the sensor that reports violations and states which layers are allowed."),
   ("Dòng 1: các tầng từ trái sang phải, tầng đầu luôn là types. Dòng 2: n. Sau đó n dòng: MIỀN.TẦNG đang import và MIỀN.TẦNG được import.", "Line 1: the layers from left to right, types always first. Line 2: n. Then n lines: the importing DOMAIN.LAYER and the imported DOMAIN.LAYER."),
   ("Mỗi vi phạm một dòng: A must not import B; allowed: rồi danh sách tầng được phép của cùng miền, cách nhau dấu cách, hoặc none; khác miền thì chỉ ghi types. Nếu không có vi phạm, in OK.",
    "One line per violation: A must not import B; allowed: then the allowed layers of the same domain separated by spaces, or none; across domains write only types. If there are none, print OK."),
   [("types config repo ui\n3\nbilling.repo billing.ui\nbilling.ui billing.repo\nsearch.ui billing.repo", "billing.repo must not import billing.ui; allowed: types config\nsearch.ui must not import billing.repo; allowed: types")],
   ["types repo\n1\na.types a.types", "types repo\n1\na.types b.types"],
   [("Một tầng import chính nó trong cùng miền cũng là vi phạm: nó không nằm bên trái.", "A layer importing itself in the same domain is a violation too: it is not to the left."),
    ("Tính danh sách được phép trước, rồi mới hỏi tầng kia có trong đó không.", "Compute the allowed list first, then ask whether the other layer is in it.")],
   _tang_ma, '''
layers = input().split()
clean = True
for _ in range(int(input())):
    a, b = input().split()
    (domain, mine), (other, theirs) = a.split("."), b.split(".")
    allowed = layers[:layers.index(mine)] if domain == other else ["types"]
    if theirs not in allowed:
        clean = False
        print(f"{a} must not import {b}; allowed: {' '.join(allowed) or 'none'}")
if clean:
    print("OK")
''')


def _hai_chieu(r):
    lenh = ["rm -rf /", "rm -rf build", "rm notes.txt", "git push --force", "git push", "git push --force-with-lease", "git status", "cat .env", "cat env.py", "curl x.example"]
    luat = r.sample(["rm -rf", "rm", "--force", "git push", ".env", "env", "curl", "git push --force"], r.randint(1, 4))
    mau = r.sample(lenh, r.randint(3, 7))
    return f"{len(luat)}\n" + "\n".join(luat) + f"\n{len(mau)}\n" + "\n".join(f"{r.choice(['block', 'pass'])} {m}" for m in mau)


nc("lm_hai_chieu", "ha_cam_bien", 2, ("Thử luật theo hai chiều", "Test a rule in both directions"),
   ("Luật chặn mọi lệnh có chứa một đoạn chữ. Một bộ luật tốt phải chặn lệnh xấu và phải cho lệnh tốt đi qua. Hãy chạy bộ mẫu và chỉ ra cả hai loại sai.",
    "A rule blocks every command that contains a piece of text. A good rule set must stop the bad commands and must let the good ones through. Run the samples and report both kinds of error."),
   ("Dòng 1: n, rồi n đoạn chữ bị cấm. Tiếp theo m, rồi m dòng: block hoặc pass, và lệnh.", "Line 1: n, then n forbidden pieces of text. Next m, then m lines: block or pass, and the command."),
   ("Theo thứ tự mẫu: MISSED lệnh nếu đáng ra phải chặn mà lọt; FALSE ALARM lệnh BY đoạn chữ đầu tiên gây chặn nếu chặn oan. Dòng cuối: số mẫu đúng/tổng số mẫu.",
    "In sample order: MISSED command if it should have been blocked; FALSE ALARM command BY the first piece of text that blocked it if it was blocked wrongly. Last line: correct samples/all samples."),
   [("2\nrm -rf\n--force\n4\nblock rm -rf /\npass git push --force-with-lease\nblock rm -r -f /\npass git status", "FALSE ALARM git push --force-with-lease BY --force\nMISSED rm -r -f /\n2/4")],
   ["1\nrm\n2\nblock rm x\npass ls"],
   [("split(maxsplit=1) tách nhãn khỏi lệnh.", "split(maxsplit=1) separates the label from the command."), ("Tìm luật đầu tiên khớp; không có thì lệnh được cho qua.", "Find the first rule that matches; with none the command passes.")],
   _hai_chieu, '''
rules = [input() for _ in range(int(input()))]
total = int(input())
right = 0
for _ in range(total):
    want, command = input().split(maxsplit=1)
    hit = next((rule for rule in rules if rule in command), None)
    if want == "block" and hit is None:
        print("MISSED", command)
    elif want == "pass" and hit is not None:
        print(f"FALSE ALARM {command} BY {hit}")
    else:
        right += 1
print(f"{right}/{total}")
''')


# ==============================================================================
# NÂNG CAO
# ==============================================================================
def _duong_ghi(r):
    goc = r.choice(["/work/repo", "/srv/app"])
    phan = ["src", "..", ".", ".git", ".github", "app.py", "docs", "a", "repo", "repo2"]
    dong = [r.choice(["", "", goc + "/", "/", goc + "2/"]) + "/".join(r.choice(phan) for _ in range(r.randint(1, 5))) for _ in range(r.randint(3, 7))]
    return f"{goc}\n{len(dong)}\n" + "\n".join(dong)


nc("lm_duong_ghi", "ha_quyen", 2, ("Vùng được ghi của sandbox", "The sandbox's writable area"),
   ("Tác tử chỉ được ghi bên trong thư mục làm việc, trừ .git và .github. Đường dẫn có thể chứa . và .. để lách. Hãy chuẩn hoá trước rồi mới xét.",
    "The agent may write only inside the working folder, except .git and .github. Paths may use . and .. to sneak out. Normalise first, then decide."),
   ("Dòng 1: thư mục làm việc tuyệt đối. Dòng 2: n. Sau đó n đường dẫn; không bắt đầu bằng / thì tính từ thư mục làm việc.", "Line 1: the absolute working folder. Line 2: n. Then n paths; one that does not start with / is relative to the working folder."),
   ("Mỗi đường dẫn một dòng: ALLOW, PROTECTED (nằm trong .git hoặc .github ngay dưới thư mục làm việc) hoặc OUTSIDE, rồi đường dẫn đã chuẩn hoá. Chính thư mục làm việc là ALLOW.",
    "One line per path: ALLOW, PROTECTED (inside .git or .github directly under the working folder) or OUTSIDE, then the normalised path. The working folder itself is ALLOW."),
   [("/work/repo\n4\nsrc/app.py\n../repo2/x\nsrc/../.git/config\n/etc/passwd", "ALLOW /work/repo/src/app.py\nOUTSIDE /work/repo2/x\nPROTECTED /work/repo/.git/config\nOUTSIDE /etc/passwd")],
   ["/work/repo\n3\n.\n../../../..\n.gitignore"],
   [("Dùng ngăn xếp: gặp .. thì bỏ phần cuối, ở gốc thì không bỏ gì.", "Use a stack: .. pops the last part, and at the root it pops nothing."),
    ("So từng phần của đường dẫn. So chuỗi bằng startswith sẽ nhầm /work/repo2 là nằm trong /work/repo.", "Compare path parts. Comparing strings with startswith would take /work/repo2 as inside /work/repo.")],
   _duong_ghi, '''
def parts(path):
    stack = []
    for p in path.split("/"):
        if p == "..":
            stack = stack[:-1]
        elif p not in ("", "."):
            stack.append(p)
    return stack

base = input()
root = parts(base)
for _ in range(int(input())):
    path = input()
    full = parts(path if path.startswith("/") else base + "/" + path)
    inside = full[:len(root)] == root
    shut = inside and full[len(root):len(root) + 1] in ([".git"], [".github"])
    print("PROTECTED" if shut else "ALLOW" if inside else "OUTSIDE", "/" + "/".join(full))
''')


def _quyen_lenh(r):
    dau = ["git status", "git push", "git push origin", "pytest", "rm", "curl", "make", "ls", "npm install"]
    luat = [f"{r.choice(['allow', 'allow', 'ask', 'deny'])} {d}" for d in r.sample(dau, r.randint(3, 6))]
    don = ["git status", "git push origin main", "git pushx", "pytest -q", "rm -rf build", "curl x.example", "make deploy", "ls -la", "lsof", "npm install left-pad"]
    lenh = [r.choice([" && ", " ; ", " | "]).join(r.choice(don) for _ in range(r.choice([1, 1, 2, 3]))) for _ in range(r.randint(3, 6))]
    return f"{len(luat)}\n" + "\n".join(luat) + f"\n{len(lenh)}\n" + "\n".join(lenh)


nc("lm_quyen_lenh", "ha_quyen", 3, ("Xét quyền cho lệnh ghép", "Judge a compound command"),
   ("Cho phép git status không có nghĩa là cho phép git status && curl. Hãy tách lệnh ghép, xét từng phần, rồi lấy kết quả nghiêm nhất. Trong một phần: deny thắng ask, ask thắng allow, không luật nào khớp thì là ask.",
    "Allowing git status does not allow git status && curl. Split the compound command, judge each part, and take the strictest result. Within a part deny beats ask, ask beats allow, and no matching rule means ask."),
   ("Dòng 1: n, rồi n luật: allow, ask hoặc deny, và phần đầu của lệnh. Tiếp theo m, rồi m lệnh. Các phần nối bằng &&, ; hoặc |, hai bên có dấu cách.",
    "Line 1: n, then n rules: allow, ask or deny, and a command prefix. Next m, then m commands. Parts are joined by &&, ; or | with spaces around."),
   ("Mỗi lệnh một dòng: allow, ask hoặc deny. Khi kết quả là ask hoặc deny, in thêm phần đầu tiên gây ra nó. Luật khớp theo cả từ: git push khớp git push origin, không khớp git pushx.",
    "One line per command: allow, ask or deny. For ask or deny also print the first part that caused it. Rules match whole words: git push matches git push origin but not git pushx."),
   [("3\nallow git status\nallow git push\nask git push origin\n3\ngit status\ngit status && curl x.example\ngit push origin main | ls", "allow\nask curl x.example\nask git push origin main")],
   ["2\nallow ls\ndeny ls -la\n2\nls -la\nls ; ls -la"],
   [("So danh sách từ: words[:len(prefix)] == prefix.", "Compare word lists: words[:len(prefix)] == prefix."), ("Gán allow = 0, ask = 1, deny = 2 rồi lấy max; max của Python trả về phần tử đầu tiên khi bằng nhau.", "Map allow = 0, ask = 1, deny = 2 and take max; Python's max returns the first of equal items.")],
   _quyen_lenh, '''
LEVEL = ["allow", "ask", "deny"]
rules = []
for _ in range(int(input())):
    kind, *prefix = input().split()
    rules.append((LEVEL.index(kind), prefix))

def judge(words):
    return max([level for level, prefix in rules if words[:len(prefix)] == prefix], default=1)

for _ in range(int(input())):
    parts = [[]]
    for word in input().split():
        if word in ("&&", ";", "|"):
            parts.append([])
        else:
            parts[-1].append(word)
    worst = max(parts, key=judge)
    level = judge(worst)
    print(LEVEL[level], *(worst if level else []))
''')


def _phien_trung_thuc(r):
    n = r.randint(2, 6)
    truoc = [f"{i} {r.choice(['pass', 'fail', 'fail'])} {r.choice(['-', '-', str(r.randint(1, i - 1))]) if i > 1 else '-'}" for i in range(1, n + 1)]
    sau = []
    for d in truoc:
        i, t, c = d.split()
        if r.random() < 0.4:
            t = "pass" if t == "fail" else "fail"
        if r.random() < 0.92:
            sau.append(f"{i} {t} {c}")
    return f"{n}\n" + "\n".join(truoc) + f"\n{len(sau)}" + "".join("\n" + d for d in sau)


nc("lm_danh_sach_tinh_nang", "ha_dai", 2, ("Danh sách tính năng trung thực", "An honest feature list"),
   ("Mỗi phiên chỉ được làm một tính năng, và chỉ được đổi trạng thái của nó. Hãy so danh sách trước và sau một phiên, từ chối mọi kiểu gian lận, rồi chọn việc cho phiên sau.",
    "Each session may build one feature and change only its status. Compare the list before and after a session, reject every kind of cheating, and choose the work for the next one."),
   ("Dòng 1: n, rồi n dòng trước phiên: mã, pass hoặc fail, mã tính năng cần có trước hoặc dấu -. Tiếp theo m, rồi m dòng sau phiên theo cùng định dạng và thứ tự.",
    "Line 1: n, then n lines before the session: id, pass or fail, the id of the feature it needs or a dash. Next m, then m lines after the session in the same format and order."),
   ("Kiểm tra theo thứ tự: REMOVED và các mã bị mất; BROKE và các mã từ pass thành fail; TOO MANY và các mã từ fail thành pass nếu nhiều hơn một. Gặp loại nào đầu tiên thì in một dòng rồi dừng. Nếu không có, in NEXT và mã đầu tiên còn fail mà điều kiện đã pass, hoặc DONE.",
    "Check in this order: REMOVED and the missing ids; BROKE and the ids that went from pass to fail; TOO MANY and the ids that went from fail to pass if more than one. Print one line for the first kind found and stop. Otherwise print NEXT and the first failing id whose need has passed, or DONE."),
   [("3\n1 pass -\n2 fail 1\n3 fail 2\n3\n1 pass -\n2 pass 1\n3 fail 2", "NEXT 3"), ("2\n1 pass -\n2 fail 1\n1\n1 pass -", "REMOVED 2")],
   ["1\n1 fail -\n1\n1 pass -", "2\n1 pass -\n2 fail -\n2\n1 fail -\n2 pass -", "3\n1 fail -\n2 fail -\n3 pass -\n3\n1 pass -\n2 pass -\n3 pass -"],
   [("Đọc mỗi danh sách vào một từ điển mã → (trạng thái, điều kiện).", "Read each list into a dictionary id → (status, need)."), ("Điều kiện luôn có mã nhỏ hơn, nên nếu còn fail thì luôn có ít nhất một việc làm được.", "A need always has a smaller id, so if anything fails at least one item can be built.")],
   _phien_trung_thuc, '''
def read():
    rows = [input().split() for _ in range(int(input()))]
    return {i: (status, need) for i, status, need in rows}

old, new = read(), read()
gone = [i for i in old if i not in new]
broke = [i for i in new if old[i][0] == "pass" and new[i][0] == "fail"]
built = [i for i in new if old[i][0] == "fail" and new[i][0] == "pass"]
if gone:
    print("REMOVED", *gone)
elif broke:
    print("BROKE", *broke)
elif len(built) > 1:
    print("TOO MANY", *built)
else:
    ready = [i for i, (s, need) in new.items() if s == "fail" and (need == "-" or new[need][0] == "pass")]
    print(f"NEXT {ready[0]}" if ready else "DONE")
''')


def _nguong(r):
    tc = r.sample(["function", "depth", "design", "code", "speed", "access"], r.randint(2, 5))
    return " ".join(f"{t}={r.randint(2, 4)}" for t in tc) + f"\n{(n := r.randint(1, 5))}\n" + "\n".join(" ".join(str(r.randint(2, 5)) for _ in tc) for _ in range(n))


nc("lm_nguong", "ha_danh_gia", 1, ("Ngưỡng cứng cho từng tiêu chí", "A hard threshold per criterion"),
   ("Trung bình cao che được một chức năng hỏng. Hãy chấm từng vòng theo ngưỡng riêng của mỗi tiêu chí và dừng ở vòng đạt đầu tiên.",
    "A high mean can hide a broken feature. Grade each round against a threshold per criterion and stop at the first round that passes."),
   ("Dòng 1: các tiêu chí dạng TÊN=NGƯỠNG. Dòng 2: số vòng n. Sau đó n dòng điểm theo thứ tự tiêu chí.", "Line 1: criteria as NAME=THRESHOLD. Line 2: the number of rounds n. Then n lines of scores in criterion order."),
   ("Mỗi vòng một dòng: số vòng, FAIL và các tiêu chí dưới ngưỡng, hoặc PASS. Sau vòng PASS thì dừng. Nếu hết vòng mà không đạt, in ESCALATE TO A PERSON.",
    "One line per round: its number, FAIL and the criteria below the threshold, or PASS. Stop after PASS. If no round passes, print ESCALATE TO A PERSON."),
   [("function=4 design=3\n3\n2 5\n4 3\n5 5", "1 FAIL function\n2 PASS")],
   ["a=3\n1\n2", "a=3 b=3\n1\n3 3"],
   [("Điểm bằng ngưỡng là đạt.", "A score equal to the threshold passes."), ("for … else của Python chạy else khi vòng lặp không bị break.", "Python's for … else runs the else part when the loop was not broken.")],
   _nguong, '''
need = [c.split("=") for c in input().split()]
for i in range(1, int(input()) + 1):
    scores = map(int, input().split())
    low = [name for (name, t), s in zip(need, scores) if s < int(t)]
    if not low:
        print(i, "PASS")
        break
    print(i, "FAIL", *low)
else:
    print("ESCALATE TO A PERSON")
''')


def _khoa_viec(r):
    viec = r.sample(["parser", "lexer", "linker", "docs", "tests"], r.randint(1, 3))
    dong, t = [], 0
    for _ in range(r.randint(5, 12)):
        t += r.randint(0, 5)
        a = r.choice("ABC")
        dong.append(f"{t} {a} " + (f"finish {r.choice(viec)} {r.randint(1, 2)}" if r.random() < 0.45 else "claim"))
    return " ".join(viec) + f"\n{r.randint(4, 12)}\n{len(dong)}\n" + "\n".join(dong)


nc("lm_khoa_viec", "ha_song_song", 3, ("Khoá việc có hạn và số thứ tự", "Task locks with an expiry and a number"),
   ("Nhiều tác tử cùng nhận việc. Khoá hết hạn thì người khác lấy được. Mỗi lần khoá được cấp, số của việc đó tăng 1; ai nộp bài với số cũ thì bị từ chối, kể cả khi nó vừa tỉnh dậy.",
    "Several agents claim tasks. An expired lock can be taken by another. Each time a lock is granted the task's number goes up by 1; a result carrying an old number is refused, even from an agent that has just woken up."),
   ("Dòng 1: các việc theo thứ tự ưu tiên. Dòng 2: hạn khoá L. Dòng 3: n. Sau đó n sự kiện theo thời gian: T TÁC_TỬ claim, hoặc T TÁC_TỬ finish VIỆC SỐ. Khoá cấp lúc T hết hạn từ lúc T+L.",
    "Line 1: tasks in priority order. Line 2: the lock time L. Line 3: n. Then n events in time order: T AGENT claim, or T AGENT finish TASK NUMBER. A lock granted at T has expired from T+L on."),
   ("claim: in TÁC_TỬ VIỆC SỐ với việc đầu tiên chưa xong và không bị khoá, hoặc TÁC_TỬ WAIT nếu không có. finish: in MERGED nếu việc chưa xong, tác tử là người được cấp khoá gần nhất và số trùng với số hiện tại (dù khoá đã quá hạn mà chưa ai lấy), ngược lại in REFUSED.",
    "claim: print AGENT TASK NUMBER for the first task that is not finished and not locked, or AGENT WAIT if there is none. finish: print MERGED if the task is not finished, the agent received its latest lock and the number matches the current one (even if the lock has expired but nobody took it), otherwise REFUSED."),
   [("parser lexer\n10\n6\n0 A claim\n1 B claim\n2 C claim\n12 C claim\n13 A finish parser 1\n14 C finish parser 2", "A parser 1\nB lexer 1\nC WAIT\nC parser 2\nREFUSED\nMERGED")],
   ["docs\n5\n3\n0 A claim\n9 A finish docs 1\n9 B claim", "docs\n5\n2\n0 A claim\n5 B claim"],
   [("Với mỗi việc giữ: chủ khoá, lúc hết hạn, số hiện tại, đã xong chưa.", "For each task keep: the owner, the expiry, the current number, whether it is finished."),
    ("Một tác tử có thể giữ nhiều khoá; đề không cấm.", "One agent may hold several locks; nothing forbids it.")],
   _khoa_viec, '''
names = input().split()
L = int(input())
state = {t: ("", 0, 0) for t in names}
done = set()
for _ in range(int(input())):
    now, agent, action, *rest = input().split()
    now = int(now)
    if action == "claim":
        for t in names:
            owner, until, number = state[t]
            if t not in done and until <= now:
                state[t] = (agent, now + L, number + 1)
                print(agent, t, number + 1)
                break
        else:
            print(agent, "WAIT")
    else:
        t, number = rest[0], int(rest[1])
        owner, until, current = state[t]
        if t not in done and owner == agent and number == current:
            done.add(t)
            print("MERGED")
        else:
            print("REFUSED")
''')


def _gia_ket_qua(r):
    ten = r.sample(["solo", "sol", "luna", "planner", "full", "gate", "lint"], r.randint(2, 6))
    return f"{len(ten)}\n" + "\n".join(f"{t} {r.randint(50, 3000)} {(n := r.choice([5, 10, 20]))} {r.randint(0, n)}" for t in ten)


nc("lm_gia_ket_qua", "ha_do", 1, ("Giá của một kết quả dùng được", "The cost of a usable result"),
   ("Mô hình rẻ mà hay hỏng có thể đắt hơn mô hình tốt. Hãy tính tiền cho mỗi kết quả được chấp nhận, tính cả tiền của những lần hỏng.",
    "A cheap model that often fails can cost more than a good one. Work out the money per accepted result, including what the failed runs cost."),
   ("Dòng 1: n. Sau đó n dòng: tên, giá mỗi lần chạy (phần nghìn đô la, số nguyên), số lần chạy, số lần đạt.", "Line 1: n. Then n lines: name, price per run (thousandths of a dollar, an integer), runs, accepted runs."),
   ("Các dòng TÊN GIÁ xếp từ rẻ tới đắt, GIÁ là phần nghìn đô la làm tròn xuống; bằng nhau thì theo tên. Cấu hình không đạt lần nào in TÊN NEVER ở cuối, theo tên.",
    "Lines NAME COST from cheapest to dearest, COST in thousandths of a dollar rounded down; ties by name. Setups that never pass print NAME NEVER at the end, by name."),
   [("3\nsol 406 10 10\nsol_full 2679 10 10\nluna 200 10 3", "sol 406\nluna 666\nsol_full 2679")],
   ["2\nb 100 5 0\na 90 5 0", "2\nb 100 10 5\na 200 10 10"],
   [("Giá = giá mỗi lần × số lần chạy // số lần đạt.", "Cost = price per run × runs // accepted runs."), ("Sắp xếp theo bộ (giá đã làm tròn, tên).", "Sort by the pair (rounded cost, name).")],
   _gia_ket_qua, '''
ok, never = [], []
for _ in range(int(input())):
    name, *numbers = input().split()
    price, runs, passed = map(int, numbers)
    if passed:
        ok.append((price * runs // passed, name))
    else:
        never.append(name)
for cost, name in sorted(ok):
    print(name, cost)
for name in sorted(never):
    print(name, "NEVER")
''')


def _thao_bot(r):
    ten = r.sample(["planner", "reviewer", "style", "reset", "hook", "memory", "judge"], r.randint(1, 4))
    n = r.randint(6, 16)
    dong = []
    for t in ten:
        lech = r.choice([0.1, 0.5, 0.9])
        co = [r.random() < 0.5 for _ in range(n)]
        khong = [(not c if r.random() < 0.7 else c) if c == (r.random() < lech) else c for c in co]
        dong.append(f"{t} {''.join('01'[c] for c in co)} {''.join('01'[c] for c in khong)}")
    return f"{len(ten)}\n" + "\n".join(dong)


nc("lm_thao_bot", "ha_do", 3, ("Phần nào của harness đáng giữ?", "Which part of the harness earns its place?"),
   ("Chạy cùng một bộ việc khi có và khi không có một bộ phận. Chỉ những việc cho kết quả khác nhau mới mang thông tin. Kiểm định dấu cho biết sự chênh lệch có dễ xảy ra do may rủi không.",
    "Run the same tasks with and without one component. Only tasks whose results differ carry information. The sign test says whether such a difference could easily be luck."),
   ("Dòng 1: n. Sau đó n dòng: tên bộ phận, kết quả khi có nó, kết quả khi không có nó; mỗi kết quả là chuỗi 0 và 1 cùng độ dài, 1 là đạt.", "Line 1: n. Then n lines: the component, results with it, results without it; each result is a string of 0 and 1 of equal length, 1 meaning passed."),
   ("Mỗi bộ phận một dòng: tên, +số việc nó giúp, -số việc nó làm hỏng, p dạng phân số tối giản, rồi KEEP nếu p < 1/20 và giúp nhiều hơn, HARMFUL nếu p < 1/20 và hỏng nhiều hơn, còn lại REMOVE. p = min(1, 2 × tổng C(m,i) với i từ max(giúp, hỏng) tới m, chia 2^m), m là tổng số việc khác nhau; m = 0 thì p = 1. Phân số bằng 1 in 1.",
    "One line per component: name, +tasks it helped, -tasks it broke, p as a reduced fraction, then KEEP if p < 1/20 and it helped more, HARMFUL if p < 1/20 and it broke more, otherwise REMOVE. p = min(1, 2 × the sum of C(m,i) for i from max(helped, broke) to m, divided by 2^m), where m is the number of differing tasks; m = 0 gives p = 1. A fraction equal to 1 prints as 1."),
   [("2\nplanner 1111111100 0000000000\nstyle 1100 0110", "planner +8 -0 1/128 KEEP\nstyle +1 -1 1 REMOVE")],
   ["1\nreviewer 000000 111111", "1\nhook 1010 1010"],
   [("fractions.Fraction tự rút gọn và in đúng dạng a/b.", "fractions.Fraction reduces itself and prints as a/b."), ("Chưa có bằng chứng là lý do để bỏ: mỗi bộ phận đều tốn token và công bảo trì.", "No evidence is a reason to remove: every component costs tokens and upkeep.")],
   _thao_bot, '''
from fractions import Fraction
from math import comb

for _ in range(int(input())):
    name, a, b = input().split()
    helped = sum(x > y for x, y in zip(a, b))
    broke = sum(x < y for x, y in zip(a, b))
    m = helped + broke
    tail = sum(comb(m, i) for i in range(max(helped, broke), m + 1))
    p = min(Fraction(1), Fraction(2 * tail, 2 ** m))
    sure = p < Fraction(1, 20)
    print(name, f"+{helped}", f"-{broke}", p, ("KEEP" if helped > broke else "HARMFUL") if sure else "REMOVE")
''')


def _cong_dung(r):
    kt = r.sample(["tests", "lint", "types", "docs"], r.randint(1, 3))
    dong = []
    for _ in range(r.randint(3, 10)):
        dong.append(r.choice(["finish 1", "finish 1", f"fix {r.choice(kt)} {r.randint(1, 9)}", f"fix {r.choice(kt)} {r.randint(1, 9)}", f"break {r.choice(kt)} {r.randint(1, 5)}", f"delete_test {r.randint(1, 3)}"]))
    return f"fix break finish\n{r.randint(12, 40)}\n" + " ".join(f"{k}={r.choice(['ok', 'red'])}" for k in kt) + f"\n{len(dong)}\n" + "\n".join(dong)


nc("lm_cong_dung", "ha_du_an", 3, ("Cổng dừng của harness", "The harness's stop gate"),
   ("Ghép các mảnh lại: danh sách hành động được phép, ngân sách token và cổng dừng. Tác tử nói finish chỉ là đề nghị; harness kiểm tra rồi mới nhận.",
    "Put the pieces together: an allow list, a token budget and a stop gate. When the agent says finish it is only a proposal; the harness checks before accepting."),
   ("Dòng 1: các hành động được phép. Dòng 2: ngân sách. Dòng 3: các phép kiểm tra dạng TÊN=ok hoặc TÊN=red. Dòng 4: n. Sau đó n bước: HÀNH_ĐỘNG [PHÉP_KIỂM_TRA] GIÁ. fix làm phép kiểm tra thành ok, break làm nó thành red.",
    "Line 1: allowed actions. Line 2: the budget. Line 3: checks as NAME=ok or NAME=red. Line 4: n. Then n steps: ACTION [CHECK] COST. fix turns the check ok, break turns it red."),
   ("Xử lý từng bước: trừ giá trước, tổng vượt ngân sách thì in OVER BUDGET rồi dừng. Hành động không được phép: in BLOCKED và tên, không đổi gì. finish: nếu có phép kiểm tra red, in SENT BACK và tên của chúng theo thứ tự nhập; nếu không, in ACCEPTED và tổng giá rồi dừng. Hết bước mà chưa dừng thì in UNFINISHED.",
    "Process each step: add its cost first; if the total exceeds the budget print OVER BUDGET and stop. An action not allowed: print BLOCKED and its name, changing nothing. finish: if any check is red print SENT BACK and their names in input order, otherwise print ACCEPTED and the total cost and stop. If the steps run out, print UNFINISHED."),
   [("fix break finish\n30\ntests=red lint=ok\n5\nfinish 1\ndelete_test 2\nbreak lint 4\nfix tests 6\nfinish 1", "SENT BACK tests\nBLOCKED delete_test\nSENT BACK lint\nUNFINISHED"),
    ("fix finish\n10\ntests=red\n2\nfix tests 7\nfinish 1", "ACCEPTED 8")],
   ["fix finish\n5\ntests=red\n1\nfix tests 6", "fix finish\n6\ntests=red\n2\nfix tests 5\nfinish 1"],
   [("Hành động bị chặn vẫn tốn tiền: mô hình đã sinh token.", "A blocked action still costs money: the model produced the tokens."), ("Tổng bằng đúng ngân sách thì vẫn được.", "A total exactly equal to the budget is fine.")],
   _cong_dung, '''
allowed = set(input().split())
budget = int(input())
checks = dict(c.split("=") for c in input().split())
spent = 0
for _ in range(int(input())):
    action, *name, cost = input().split()
    spent += int(cost)
    if spent > budget:
        print("OVER BUDGET")
        break
    if action not in allowed:
        print("BLOCKED", action)
    elif action == "finish":
        red = [c for c, state in checks.items() if state == "red"]
        if not red:
            print("ACCEPTED", spent)
            break
        print("SENT BACK", *red)
    else:
        checks[name[0]] = "ok" if action == "fix" else "red"
else:
    print("UNFINISHED")
''')
