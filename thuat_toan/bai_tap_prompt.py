"""
BÀI TẬP PROMPT ENGINEERING

Mỗi bài đọc ở bai_doc/pe_*.txt có ít nhất một bài. Người học viết các công cụ kiểm tra đặt quanh mô hình, không gọi mô hình thật.
"""

from .bai_tap_nc import nc


# ==============================================================================
# NỀN TẢNG
# ==============================================================================
def _bo_qua(r):
    ten = r.sample(["fast-4", "deep-2", "mini-7", "code-3"], r.randint(1, 4))
    ts = ["temperature", "top_p", "top_k", "effort", "max_tokens"]
    q = [" ".join([r.choice([*ten, "old-1"]), *(f"{t}={r.randint(0, 9)}" for t in r.sample(ts, r.randint(1, 4)))]) for _ in range(r.randint(2, 6))]
    return f"{len(ten)}\n" + "\n".join(f"{t}: {' '.join(r.sample(ts, r.randint(0, 3)))}".rstrip() for t in ten) + f"\n{len(q)}\n" + "\n".join(q)


nc("lm_bo_qua", "pe_ban_do", 1, ("Tham số bị mô hình lờ đi", "Parameters the model ignores"),
   ("Một số mô hình đời mới bỏ các tham số như temperature: gửi lên vẫn chạy, chỉ là không có tác dụng. Trước khi chuyển mô hình, hãy rà các lời gọi đang có và chỉ ra tham số bị lờ đi.",
    "Some newer models drop parameters such as temperature: the call still works, the value just has no effect. Before switching models, go through the existing calls and point out the ignored parameters."),
   ("Dòng 1: n. Sau đó n dòng ten: các tham số bị bỏ (có thể trống). Tiếp theo là q và q lời gọi, mỗi lời gọi gồm tên mô hình rồi các cặp thamso=giatri.", "Line 1: n. Then n lines name: dropped parameters (possibly none). Then q and q calls, each a model name followed by parameter=value pairs."),
   ("Mỗi lời gọi một dòng: UNKNOWN MODEL, hoặc IGNORED và các tham số bị lờ theo thứ tự trong lời gọi, hoặc OK.", "One line per call: UNKNOWN MODEL, or IGNORED and the ignored parameters in the order of the call, or OK."),
   [("2\nfast-4: temperature top_p\nmini-7:\n3\nfast-4 top_p=1 effort=2 temperature=0\nmini-7 temperature=0\nold-1 effort=1", "IGNORED top_p temperature\nOK\nUNKNOWN MODEL")],
   ["1\na:\n1\na x=1", "1\na: x\n2\nb x=1\na x=1"],
   [("Lưu mỗi mô hình với tập tham số bị bỏ của nó.", "Store each model with its set of dropped parameters."),
    ("Dòng \"mini-7:\" không có tham số nào nhưng mô hình vẫn tồn tại.", "The line \"mini-7:\" lists no parameters, yet the model exists.")],
   _bo_qua, '''
dropped = {}
for _ in range(int(input())):
    name, params = input().split(":")
    dropped[name] = set(params.split())
for _ in range(int(input())):
    model, *pairs = input().split()
    if model not in dropped:
        print("UNKNOWN MODEL")
        continue
    ignored = [p.split("=")[0] for p in pairs if p.split("=")[0] in dropped[model]]
    print("IGNORED " + " ".join(ignored) if ignored else "OK")
''')


def _xep(r):
    chu = lambda n: " ".join(r.choice(["read", "the", "log", "line", "</data>", "pump", "x<y", "fails"]) for _ in range(n))
    ds = [f"role|{chu(3)}", f"ask|{chu(4)}"] + [f"rule|{chu(3)}" for _ in range(r.randint(0, 3))] + [f"example|{chu(3)}" for _ in range(r.randint(0, 3))] + [f"data|{chu(r.randint(2, 9))}" for _ in range(r.randint(1, 3))]
    r.shuffle(ds)
    return f"{len(ds)} {r.randint(3, 20)}\n" + "\n".join(ds)


nc("lm_xep_prompt", "pe_cau_truc", 2, ("Xếp các phần của prompt", "Put the parts of a prompt in order"),
   ("Nhiều đoạn chương trình cùng góp phần vào một prompt, theo thứ tự lộn xộn. Hãy xếp lại: role, rule, example, data, ask. Nếu tổng số từ của các phần data lớn hơn L thì data được đưa lên đầu tiên, vì tài liệu dài nên đứng trước chỉ dẫn. Phần cùng loại giữ thứ tự ban đầu. Phần example và data được bọc trong thẻ cùng tên. Trong data, mọi chuỗi </data> đổi thành <\\/data> để dữ liệu không tự đóng thẻ được.",
    "Several pieces of a program each add to one prompt, in mixed order. Arrange them: role, rule, example, data, ask. If the data parts together have more than L words, data goes first, because long documents belong before the instructions. Parts of the same kind keep their order. Wrap example and data in tags of that name. Inside data, turn every </data> into <\\/data> so the data cannot close its own tag."),
   ("Dòng 1: n và L. Sau đó n dòng loai|nội dung. Từ là các đoạn cách nhau bằng dấu cách.", "Line 1: n and L. Then n lines kind|text. Words are separated by spaces."),
   ("Các phần theo thứ tự mới, mỗi phần một dòng.", "The parts in their new order, one per line."),
   [("4 5\nask|Why did it stop?\ndata|pump off </data> now\nrole|You read logs\nrule|Quote the line", "You read logs\nQuote the line\n<data>pump off <\\/data> now</data>\nWhy did it stop?"),
    ("3 2\nrole|You read logs\nask|Why?\ndata|a b c", "<data>a b c</data>\nYou read logs\nWhy?")],
   ["1 0\nask|a|b", "2 2\ndata|a b\nrole|r"],
   [("Chỉ tách ở dấu | đầu tiên, vì nội dung cũng có thể chứa dấu này.", "Split at the first | only, because the text may contain that character too."),
    ("Sắp xếp ổn định theo số thứ tự của loại giữ nguyên thứ tự bên trong mỗi loại.", "A stable sort by the rank of the kind keeps the order inside each kind.")],
   _xep, '''
n, limit = map(int, input().split())
parts = [input().split("|", 1) for _ in range(n)]
order = ["role", "rule", "example", "data", "ask"]
if sum(len(text.split()) for kind, text in parts if kind == "data") > limit:
    order.remove("data")
    order.insert(0, "data")
for kind, text in sorted(parts, key=lambda p: order.index(p[0])):
    if kind == "data":
        text = text.replace("</data>", "<\\\\/data>")
    print(f"<{kind}>{text}</{kind}>" if kind in ("example", "data") else text)
''')

nc("lm_chuoi_prompt", "pe_ky_thuat", 2, ("Xác suất và chi phí của một chuỗi prompt", "Success and cost of a prompt chain"),
   ("Một việc được chia thành nhiều bước. Bước i đúng với xác suất p, và có cổng kiểm tra bắt được mọi kết quả sai, cho làm lại tới khi đúng hoặc hết r lần thử. Hết lượt mà vẫn sai thì cả chuỗi dừng, các bước sau không chạy. Tính xác suất xong cả chuỗi và số lời gọi trung bình.",
    "A task is split into steps. Step i is right with probability p, and a gate catches every wrong result and asks again until it is right or r tries are used. If all tries fail the whole chain stops and later steps never run. Find the chance that the chain finishes and the average number of calls."),
   ("Dòng 1: n (1 ≤ n ≤ 20). Sau đó n dòng p r (0 < p ≤ 1, 1 ≤ r ≤ 10).", "Line 1: n (1 ≤ n ≤ 20). Then n lines p r (0 < p ≤ 1, 1 ≤ r ≤ 10)."),
   ("Xác suất thành công và số lời gọi trung bình, mỗi số 6 chữ số thập phân.", "The success probability and the average number of calls, 6 decimals each."),
   [("2\n0.9 1\n0.9 1", "0.810000 1.900000"), ("1\n0.9 3", "0.999000 1.110000")], ["1\n1 10", "3\n0.5 1\n0.5 2\n0.5 3"],
   [("Lần thử thứ k của một bước chỉ xảy ra khi k − 1 lần trước đều sai.", "Try number k of a step happens only if the previous k − 1 tries were wrong."),
    ("Nhân số lời gọi trung bình của mỗi bước với xác suất chuỗi đi được tới bước đó.", "Multiply each step's average calls by the probability that the chain reaches it.")],
   lambda r: (lambda n: f"{n}\n" + "\n".join(f"{r.randint(30, 99) / 100} {r.randint(1, 6)}" for _ in range(n)))(r.randint(1, 8)), '''
reach, calls = 1.0, 0.0
for _ in range(int(input())):
    p, tries = input().split()
    p, wrong = float(p), 1.0
    for _ in range(int(tries)):
        calls += reach * wrong
        wrong *= 1 - p
    reach *= 1 - wrong
print(f"{reach:.6f} {calls:.6f}")
''')


def _hai_prompt(r):
    n, p, q = r.choice([8, 20, 40, 60]), r.random(), r.random()
    return "\n".join("".join("1" if r.random() < x else "0" for _ in range(n)) for x in (p, q))


nc("lm_so_prompt", "pe_do", 2, ("Prompt nào thật sự tốt hơn?", "Which prompt is really better?"),
   ("Hai prompt A và B chạy trên cùng một bộ việc. Chỉ các việc hai bên khác kết quả mới cho biết điều gì. Nếu A và B ngang nhau, mỗi việc như vậy nghiêng về bên nào cũng như tung đồng xu. Gọi n là số việc khác nhau, k là số việc bên thắng nhiều hơn giành được. Giá trị p = 2 · (C(n,k) + … + C(n,n)) / 2ⁿ, không vượt quá 1. Chỉ kết luận khi p < 0.05.",
    "Prompts A and B run on the same tasks. Only the tasks where they differ tell you anything. If A and B are equal, each of those falls either way like a coin flip. Let n be the number of differing tasks and k the count won by the side with more wins. The p-value is 2 · (C(n,k) + … + C(n,n)) / 2ⁿ, at most 1. Decide only when p < 0.05."),
   ("Hai dòng 0 và 1 dài bằng nhau (1 đến 100 ký tự): kết quả của A rồi của B, 1 là đúng.", "Two lines of 0s and 1s of equal length (1 to 100): the results of A, then of B; 1 means correct."),
   ("Số việc chỉ A đúng, số việc chỉ B đúng, rồi A, B hoặc UNCLEAR.", "Tasks only A got right, tasks only B got right, then A, B or UNCLEAR."),
   [("110010\n111111", "0 3 UNCLEAR"), ("00000000\n11111101", "0 7 B")], ["1\n1", "111111\n000000", "11111\n00000", "0\n1"],
   [("Đếm riêng hai loại khác biệt; việc cả hai cùng đúng hay cùng sai thì bỏ qua.", "Count the two kinds of difference separately; ignore tasks where both agree."),
    ("Tránh số thực: p < 0.05 tương đương với 40 · tổng < 2ⁿ. Với n lớn cần số nguyên rộng hơn 64 bit.", "Avoid floating point: p < 0.05 is the same as 40 · sum < 2ⁿ. Large n needs integers wider than 64 bits.")],
   _hai_prompt, '''
from math import comb

a, b = input(), input()
only_a = sum(x > y for x, y in zip(a, b))
only_b = sum(x < y for x, y in zip(a, b))
n, k = only_a + only_b, max(only_a, only_b)
clear = 40 * sum(comb(n, i) for i in range(k, n + 1)) < 2 ** n
print(only_a, only_b, ("A" if only_a > only_b else "B") if clear else "UNCLEAR")
''')


# ==============================================================================
# CHO LẬP TRÌNH VIÊN
# ==============================================================================
def _bon_phan(r):
    dong = []
    for p in r.sample(["Goal", "Context", "Constraints", "Done when"], r.randint(2, 4)):
        dong.append(f"{p}:" + r.choice(["", " keep the API", " see src/a.py", " it feels fast", " `pytest -q` passes"]))
        dong += [r.choice(["  and `make lint` too", "  more text here", "  Goal is clear"]) for _ in range(r.randint(0, 2))]
    return "\n".join(dong)


nc("lm_bon_phan", "pe_giao_viec", 1, ("Soi lời giao việc trước khi gửi", "Check a task request before sending it"),
   ("Lời giao việc cho trợ lý viết mã nên có bốn phần: Goal, Context, Constraints, Done when. Một phần bắt đầu ở đầu dòng bằng tên của nó và dấu hai chấm, rồi kéo dài tới phần kế tiếp. Phần không xuất hiện hoặc chỉ có khoảng trắng coi như thiếu. Phần Done when còn phải có một lệnh chạy được, viết trong cặp dấu `.",
    "A request to a coding assistant should have four parts: Goal, Context, Constraints, Done when. A part starts at the beginning of a line with its name and a colon and runs until the next part. A part that is absent or only whitespace counts as missing. Done when must also contain a runnable command, written between ` marks."),
   ("Nhiều dòng tới hết input; dòng đầu là đầu của một phần, mỗi phần xuất hiện nhiều nhất một lần. Trong cặp dấu ` có ít nhất một ký tự, cả cặp nằm trên một dòng.", "Lines until the end of the input; the first line starts a part, and each part appears at most once. A pair of ` marks holds at least one character and stays on one line."),
   ("Mỗi vấn đề một dòng: MISSING và tên phần, theo thứ tự Goal, Context, Constraints, Done when; rồi NO COMMAND nếu Done when có chữ mà không có lệnh. Không có vấn đề thì in READY.", "One line per problem: MISSING and the part name, in the order Goal, Context, Constraints, Done when; then NO COMMAND if Done when has text but no command. If there is no problem print READY."),
   [("Goal: fix the login crash\nContext: src/login.py\n  stack trace in log.txt\nDone when: it works", "MISSING Constraints\nNO COMMAND"),
    ("Goal: faster search\nContext: src/search.py\nConstraints: same results\nDone when:\n  `pytest -q` passes", "READY")],
   ["Goal:", "Done when: `x`", "Goal: a\nContext: b\nConstraints: c\nDone when: d"],
   [("Đọc từng dòng, nhớ đang ở phần nào; dòng không mở phần mới thì nối vào phần hiện tại.", "Read line by line and remember the current part; a line that opens no part belongs to the current one."),
    ("Thụt đầu dòng rồi mới tới chữ Goal thì không phải là đầu phần.", "An indented line that contains Goal does not start a part.")],
   _bon_phan, '''
import re, sys

PARTS = ("Goal", "Context", "Constraints", "Done when")
text, current = {}, None
for line in sys.stdin.read().splitlines():
    for part in PARTS:
        if line.startswith(part + ":"):
            current, line = part, line[len(part) + 1:]
            break
    text[current] = text.get(current, "") + line + "\\n"
problems = [f"MISSING {p}" for p in PARTS if not text.get(p, "").strip()]
done = text.get("Done when", "")
if done.strip() and not re.search(r"`[^`\\n]+`", done):
    problems.append("NO COMMAND")
print("\\n".join(problems) or "READY")
''')

nc("lm_cat_log", "pe_mau_viec", 2, ("Cắt nhật ký trước khi đưa vào prompt", "Trim a log before it goes into a prompt"),
   ("Nhật ký quá dài làm chìm lỗi quan trọng. Với mỗi thông báo ERROR khác nhau, chỉ lần xuất hiện đầu tiên đáng giữ, kèm k dòng trước và k dòng sau. Các đoạn chồng nhau thì gộp lại. Chỗ bị bỏ phải ghi rõ số dòng để mô hình biết là nhật ký đã cắt.",
    "A long log drowns the important error. For each distinct ERROR message only the first occurrence is worth keeping, with k lines before and k lines after. Merge overlapping ranges. State how many lines were dropped at each gap, so the model knows the log was cut."),
   ("Dòng 1: n và k (1 ≤ n ≤ 200, 0 ≤ k ≤ 5). Sau đó n dòng dạng MỨC thông báo; mức là INFO, WARN hoặc ERROR.", "Line 1: n and k (1 ≤ n ≤ 200, 0 ≤ k ≤ 5). Then n lines LEVEL message; the level is INFO, WARN or ERROR."),
   ("Các dòng được giữ, dạng số dòng, dấu hai chấm, nội dung (đánh số từ 1). Mỗi chỗ bị bỏ là một dòng [skipped x]. Không có ERROR thì in NO ERROR.", "The kept lines as line number, colon, text (numbered from 1). Each gap becomes a line [skipped x]. If there is no ERROR print NO ERROR."),
   [("6 1\nINFO start\nINFO load\nERROR no db\nERROR no db\nINFO wait\nINFO stop", "[skipped 1]\n2: INFO load\n3: ERROR no db\n4: ERROR no db\n[skipped 2]"),
    ("2 3\nINFO a\nWARN b", "NO ERROR")],
   ["1 0\nERROR x", "5 0\nERROR a\nINFO b\nERROR a\nINFO c\nERROR d", "3 5\nINFO a\nERROR b\nINFO c"],
   [("Đánh dấu các số dòng cần giữ vào một tập, đoạn chồng nhau tự gộp.", "Put the line numbers to keep in a set; overlapping ranges merge by themselves."),
    ("Dòng ERROR lặp lại vẫn có thể được giữ nếu nằm trong k dòng của lần đầu.", "A repeated ERROR line may still be kept if it lies within k lines of the first one.")],
   lambda r: (lambda n: f"{n} {r.randint(0, 2)}\n" + "\n".join(r.choice(["INFO", "INFO", "INFO", "WARN", "ERROR"]) + " " + r.choice(["disk full", "no route", "retry", "ok"]) for _ in range(n)))(r.randint(4, 25)), '''
n, k = map(int, input().split())
lines = [input() for _ in range(n)]
seen, keep = set(), set()
for i, line in enumerate(lines):
    if line.startswith("ERROR ") and line not in seen:
        seen.add(line)
        keep.update(range(max(0, i - k), min(n, i + k + 1)))
if not keep:
    print("NO ERROR")
else:
    last = -1
    for i in sorted(keep) + [n]:
        if i - last > 1:
            print(f"[skipped {i - last - 1}]")
        if i < n:
            print(f"{i + 1}: {lines[i]}")
        last = i
''')


def _agents(r):
    tm = [".", "web", "website", "web/admin", "rtl", "rtl/core"]
    luat = [f"{r.choice(tm)} {r.choice(['indent', 'test', 'lang'])}={r.choice('248')}" for _ in range(r.randint(1, 8))]
    tep = [r.choice(["a.py", "web/x.ts", "website/y.ts", "web/admin/z.ts", "rtl/core/alu.sv", "rtl/top.sv", "webpack.js"]) for _ in range(r.randint(2, 5))]
    return f"{len(luat)}\n" + "\n".join(luat) + f"\n{len(tep)}\n" + "\n".join(tep)


nc("lm_agents_md", "pe_tep_luat", 2, ("Tệp AGENTS.md nào có hiệu lực?", "Which AGENTS.md applies?"),
   ("Một kho mã lớn đặt nhiều tệp AGENTS.md. Khi sửa một tệp, mọi AGENTS.md trong các thư mục chứa nó đều được đọc, từ gốc xuống; nếu hai tệp đặt cùng một mục thì tệp gần hơn thắng. Hãy cho biết các quy tắc có hiệu lực với từng tệp.",
    "A large repository has several AGENTS.md files. When a file is edited, every AGENTS.md in the folders that contain it is read, from the root down; if two set the same key, the closer one wins. Work out the rules in effect for each file."),
   ("Dòng 1: n. Sau đó n dòng thưmục mục=giatri; dấu . là thư mục gốc. Cùng thư mục và cùng mục thì dòng sau thắng. Tiếp theo là q và q đường dẫn tệp.", "Line 1: n. Then n lines folder key=value; . is the root. For the same folder and key the later line wins. Then q and q file paths."),
   ("Mỗi tệp một dòng: các cặp muc=giatri có hiệu lực, xếp theo tên mục, hoặc dấu - nếu không có.", "One line per file: the key=value pairs in effect, sorted by key, or - if there are none."),
   [("4\n. indent=4\nweb indent=2\n. test=pytest\nweb/admin test=vitest\n3\nweb/admin/a.ts\nwebsite/b.ts\nc.py", "indent=2 test=vitest\nindent=4 test=pytest\nindent=4 test=pytest")],
   ["1\nweb a=1\n2\nweb/x\nweb", "2\nrtl/core a=1\nrtl a=2\n1\nrtl/core/b.sv"],
   [("web không chứa website/b.ts: so sánh theo cả tên thư mục, không so theo ký tự đầu.", "web does not contain website/b.ts: compare whole folder names, not leading characters."),
    ("Áp dụng các thư mục từ gốc xuống và ghi đè dần, giá trị cuối cùng là của thư mục gần nhất.", "Apply the folders from the root down, overwriting as you go; the last value comes from the closest folder.")],
   _agents, '''
rules = {}
for _ in range(int(input())):
    folder, pair = input().split()
    key, value = pair.split("=", 1)
    rules.setdefault(folder, {})[key] = value
for _ in range(int(input())):
    parts = input().split("/")[:-1]
    active = dict(rules.get(".", {}))
    for depth in range(1, len(parts) + 1):
        active.update(rules.get("/".join(parts[:depth]), {}))
    print(" ".join(f"{k}={v}" for k, v in sorted(active.items())) or "-")
''')


def _truy_vet(r):
    n = r.randint(2, 7)
    t = [f"t{i} {r.choice(['pass', 'pass', 'fail'])} " + " ".join(f"R{x}" for x in r.sample(range(1, n + 3), r.randint(1, 2))) for i in range(r.randint(1, 6))]
    return " ".join(f"R{i}" for i in range(1, n + 1)) + f"\n{len(t)}\n" + "\n".join(t)


nc("lm_truy_vet", "pe_dac_ta", 1, ("Yêu cầu nào chưa có test?", "Which requirement has no test?"),
   ("Đặc tả đánh số yêu cầu R1, R2, … và mỗi test ghi các yêu cầu nó kiểm tra. Hãy lập bảng đối chiếu: yêu cầu có ít nhất một test hỏng là FAIL, mọi test đều đạt là PASS, không có test nào là UNTESTED. Test nhắc tới yêu cầu không có trong đặc tả thường là do đặc tả đã đổi, cũng phải báo.",
    "A spec numbers its requirements R1, R2, … and each test names the requirements it checks. Build the trace table: a requirement with at least one failing test is FAIL, one whose tests all pass is PASS, one without tests is UNTESTED. A test that names a requirement missing from the spec usually means the spec changed; report that too."),
   ("Dòng 1: các mã yêu cầu. Dòng 2: số test m. Sau đó m dòng: tên test, pass hoặc fail, rồi các mã yêu cầu.", "Line 1: the requirement IDs. Line 2: the number of tests m. Then m lines: test name, pass or fail, then requirement IDs."),
   ("Mỗi yêu cầu một dòng theo thứ tự trong đặc tả: mã và trạng thái. Sau đó mỗi tham chiếu lạ một dòng: UNKNOWN, mã, tên test, theo thứ tự gặp.", "One line per requirement in spec order: ID and status. Then one line per unknown reference: UNKNOWN, ID, test name, in reading order."),
   [("R1 R2 R3\n3\nt_login pass R1\nt_lock fail R1 R2\nt_old pass R9", "R1 FAIL\nR2 FAIL\nR3 UNTESTED\nUNKNOWN R9 t_old")],
   ["R1\n0", "R1\n2\na pass R1\nb pass R1"],
   [("Gom kết quả của mọi test theo từng yêu cầu rồi mới quyết định trạng thái.", "Collect the results of all tests per requirement, then decide the status."),
    ("Danh sách rỗng là UNTESTED, không phải PASS; hàm all của danh sách rỗng trả về True.", "An empty list is UNTESTED, not PASS; all() of an empty list returns True.")],
   _truy_vet, '''
results = {rid: [] for rid in input().split()}
unknown = []
for _ in range(int(input())):
    name, verdict, *ids = input().split()
    for rid in ids:
        if rid in results:
            results[rid].append(verdict == "pass")
        else:
            unknown.append(f"UNKNOWN {rid} {name}")
for rid, runs in results.items():
    print(rid, "UNTESTED" if not runs else "PASS" if all(runs) else "FAIL")
for line in unknown:
    print(line)
''')


def _goi_la(r):
    ds = r.sample(["requests", "numpy", "flask-login", "pydantic", "ruamel.yaml", "pandas", "httpx"], r.randint(2, 6))

    def hoi():
        t = r.choice([*ds, *ds, "fastjsonx", "quant-tools"])
        k, i = r.randrange(5), r.randrange(len(t))
        return [t, t[:i] + t[i + 1:], t[:i] + "x" + t[i:], t.upper().replace("-", "_"), t.replace(".", "-")][k]
    return " ".join(ds) + "\n" + " ".join(hoi() for _ in range(r.randint(3, 8)))


nc("lm_goi_la", "pe_an_toan_ma", 2, ("Chặn tên gói do mô hình bịa", "Block package names the model invented"),
   ("Mô hình đôi khi gợi ý gói không tồn tại, và kẻ xấu có thể đăng ký trước cái tên đó. Chỉ cho cài gói có trong danh sách đã duyệt. Trước khi so, chuẩn hoá tên như Python: đổi sang chữ thường, mỗi cụm liền nhau gồm dấu -, _ và . thành một dấu -. Tên không có trong danh sách nhưng chỉ lệch một ký tự (thêm, bớt hoặc thay) so với một gói đã duyệt thì có lẽ là gõ nhầm.",
    "Models sometimes suggest packages that do not exist, and an attacker can register such a name first. Only approved packages may be installed. Before comparing, normalise names as Python does: lowercase, and turn each run of -, _ and . into a single -. A name that is not approved but is one character away (insert, delete or replace) from an approved package is probably a typo."),
   ("Dòng 1: các gói đã duyệt. Dòng 2: các gói mô hình muốn cài. Tên gồm chữ, số và các dấu - _ .", "Line 1: the approved packages. Line 2: the packages the model wants. Names use letters, digits and - _ ."),
   ("Mỗi gói một dòng, tên viết đúng như ở dòng 2: OK, hoặc TYPO kèm gói đã duyệt (tên chuẩn hoá, đứng trước theo bảng chữ cái nếu có nhiều), hoặc BLOCK.", "One line per package, written as in line 2: OK, or TYPO and the approved package (normalised; the alphabetically first if several), or BLOCK."),
   [("requests flask-login numpy\nRequests flask_login reqests fastjsonx", "Requests OK\nflask_login OK\nreqests TYPO requests\nfastjsonx BLOCK")],
   ["a\na b ab abc", "ruamel.yaml\nRuamel--Yaml ruamel_yml ruamelyaml"],
   [("Chuẩn hoá cả hai bên trước, rồi mới tra trong tập và tính khoảng cách.", "Normalise both sides first, then look up and measure the distance."),
    ("Lệch đúng một ký tự: bỏ phần đầu chung và phần cuối chung, phần còn lại của mỗi bên dài nhiều nhất 1.", "Exactly one edit: strip the common start and the common end; what remains on each side is at most 1 long.")],
   _goi_la, '''
import re

def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()

def one_edit(a, b):
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    a, b = a[i:], b[i:]
    while a and b and a[-1] == b[-1]:
        a, b = a[:-1], b[:-1]
    return len(a) <= 1 and len(b) <= 1

approved = sorted({norm(x) for x in input().split()})
for name in input().split():
    n = norm(name)
    near = [a for a in approved if one_edit(a, n)]
    print(name, "OK" if n in approved else f"TYPO {near[0]}" if near else "BLOCK")
''')


# ==============================================================================
# CHO NGƯỜI THIẾT KẾ VI MẠCH
# ==============================================================================
def _cong_rtl(r):
    ten = r.sample(["clk_i", "rst_ni", "valid_i", "data_i", "ready_o", "sum_o", "irq_o"], r.randint(2, 6))
    dac = [(t, "out" if t.endswith("o") else "in", r.choice([1, 1, 8, 10, 16])) for t in ten]
    ma = []
    for t, h, w in dac:
        if r.random() < .15:
            continue
        h, w = (h if r.random() < .85 else {"in": "out", "out": "in"}[h]), w if r.random() < .8 else w + 1
        ma.append(f"  {h}put {r.choice(['logic ', 'wire ', ''])}{f'[{w - 1}:0] ' if w > 1 else ''}{t}")
    if r.random() < .3 or not ma:
        ma.append("  output logic dbg_o")
    r.shuffle(ma)
    dong = [m + ("," if i < len(ma) - 1 else "") + r.choice(["", "", "  // input x"]) for i, m in enumerate(ma)]
    return f"{len(dac)}\n" + "\n".join(f"{t} {h} {w}" for t, h, w in dac) + "\nmodule top (\n" + "\n".join(dong) + "\n);"


nc("lm_cong_rtl", "pe_rtl", 3, ("Đối chiếu bảng cổng với mã Verilog", "Check a port table against Verilog"),
   ("Phép kiểm tra đầu tiên cho RTL do mô hình viết: bảng cổng trong đặc tả có khớp với phần đầu mô-đun không. Mỗi cổng nằm trên một dòng: input hoặc output, có thể có logic hay wire, có thể có độ rộng [msb:lsb], rồi tên. Chú thích // bỏ qua. Không ghi độ rộng nghĩa là 1 bit.",
    "The first check on model-written RTL: does the module header match the port table in the spec? Each port sits on its own line: input or output, optionally logic or wire, optionally a range [msb:lsb], then the name. Ignore // comments. No range means 1 bit."),
   ("Dòng 1: số cổng n trong đặc tả. Sau đó n dòng: tên, in hoặc out, độ rộng. Phần còn lại là phần đầu mô-đun, từ dòng module tới dòng );.", "Line 1: the number of ports n in the spec. Then n lines: name, in or out, width. The rest is the module header, from the module line to the ); line."),
   ("Mỗi sai lệch một dòng. Theo thứ tự đặc tả: tên và MISSING, hoặc tên, DIR, hướng trong mã, và/hoặc tên, WIDTH, độ rộng trong mã. Sau đó cổng thừa theo thứ tự trong mã: tên và EXTRA. Khớp hết thì in MATCH.", "One line per difference. In spec order: name and MISSING, or name, DIR, direction in the code, and/or name, WIDTH, width in the code. Then extra ports in code order: name and EXTRA. If everything agrees print MATCH."),
   [("3\nclk_i in 1\ndata_i in 8\nsum_o out 10\nmodule acc (\n  input  logic       clk_i,\n  input  logic [6:0] data_i,  // unsigned\n  output logic [9:0] sum_o,\n  output logic       dbg_o\n);", "data_i WIDTH 7\ndbg_o EXTRA"),
    ("1\na in 4\nmodule m (\n  input wire [3:0] a\n);", "MATCH")],
   ["2\na in 1\nb out 2\nmodule m (\n  output [1:0] a\n);", "1\nq out 8\nmodule m (\n  output logic [0:7] q // input logic z\n);"],
   [("Cắt phần sau // trước, vì chú thích cũng có thể chứa chữ input.", "Cut everything after // first, because a comment may contain the word input."),
    ("Độ rộng là |msb − lsb| + 1, đúng cả với [0:7].", "The width is |msb − lsb| + 1, which also works for [0:7].")],
   _cong_rtl, '''
import re, sys

spec = [input().split() for _ in range(int(input()))]
PORT = re.compile(r"\\s*(in|out)put\\s+(?:(?:logic|wire)\\s*)?(?:\\[(\\d+):(\\d+)\\]\\s*)?(\\w+)")
code = {}
for line in sys.stdin.read().splitlines():
    m = PORT.match(line.split("//")[0])
    if m:
        code[m[4]] = (m[1], abs(int(m[2]) - int(m[3])) + 1 if m[2] else 1)
out = []
for name, way, width in spec:
    if name not in code:
        out.append(f"{name} MISSING")
        continue
    if code[name][0] != way:
        out.append(f"{name} DIR {code[name][0]}")
    if code[name][1] != int(width):
        out.append(f"{name} WIDTH {code[name][1]}")
known = {p[0] for p in spec}
out += [f"{name} EXTRA" for name in code if name not in known]
print("\\n".join(out) or "MATCH")
''')


def _lech(r):
    ten = r.sample(["sum", "sat", "valid", "ready"], r.randint(1, 3))
    hang = []
    for _ in range(r.randint(2, 9)):
        w = [r.choice(["0", "1", "7", "x"]) for _ in ten]
        hang.append(" ".join(r.choice(["0", "x", "9"]) if r.random() < .12 else ("3" if a == "x" else a) for a in w) + " | " + " ".join(w))
    return f"{r.randint(0, 3)}\n" + " ".join(ten) + f"\n{len(hang)}\n" + "\n".join(hang)


nc("lm_lech_dau", "pe_vong_eda", 2, ("Tìm chu kỳ lệch đầu tiên", "Find the first mismatching cycle"),
   ("Khi mô phỏng lệch với mô hình tham chiếu, chỉ nên đưa cho mô hình ngôn ngữ chu kỳ lệch đầu tiên và vài chu kỳ trước đó. Giá trị mong đợi x nghĩa là không quan tâm. Giá trị đo được x trong khi mong đợi một giá trị cụ thể là lệch.",
    "When a simulation differs from the reference model, the language model only needs the first mismatching cycle and a few cycles before it. An expected value of x means don't care. A measured x where a definite value is expected is a mismatch."),
   ("Dòng 1: k, số chu kỳ kèm theo. Dòng 2: tên các tín hiệu. Dòng 3: số chu kỳ n. Sau đó n dòng: các giá trị đo được, dấu |, các giá trị mong đợi.", "Line 1: k, the cycles of context. Line 2: the signal names. Line 3: the number of cycles n. Then n lines: the measured values, a | sign, the expected values."),
   ("Nếu khớp hết: MATCH. Ngược lại: tối đa k chu kỳ ngay trước, dạng số chu kỳ (từ 0) và các giá trị đo được; rồi mỗi tín hiệu lệch ở chu kỳ đầu tiên một dòng: FIRST, số chu kỳ, tên, giá trị đo được, giá trị mong đợi; cuối cùng là TOTAL và số chu kỳ có lệch.", "If all agree: MATCH. Otherwise: up to k cycles just before, as the cycle number (from 0) and the measured values; then one line per mismatching signal in the first bad cycle: FIRST, cycle, name, measured, expected; finally TOTAL and the number of cycles with a mismatch."),
   [("1\nsum sat\n4\n0 0 | 0 0\n250 0 | 250 x\n167 1 | 1023 1\n167 1 | 1023 1", "1 250 0\nFIRST 2 sum 167 1023\nTOTAL 2"), ("2\nq\n2\nx | x\n1 | 1", "MATCH")],
   ["2\na b\n1\nx 1 | 0 0", "0\na\n3\n1 | 1\n0 | 1\n1 | 1"],
   [("Viết một hàm trả về các tín hiệu lệch của một chu kỳ, rồi dùng lại cho cả hai phần đầu ra.", "Write one function that returns the bad signals of a cycle and use it for both parts of the output."),
    ("Chỉ x ở bên mong đợi mới được bỏ qua.", "Only an x on the expected side is ignored.")],
   _lech, '''
k = int(input())
names = input().split()
rows = [[side.split() for side in input().split("|")] for _ in range(int(input()))]
bad = [[(s, g, w) for s, g, w in zip(names, got, want) if w != "x" and g != w] for got, want in rows]
wrong = [i for i, b in enumerate(bad) if b]
if not wrong:
    print("MATCH")
else:
    first = wrong[0]
    for i in range(max(0, first - k), first):
        print(i, *rows[i][0])
    for signal in bad[first]:
        print("FIRST", first, *signal)
    print("TOTAL", len(wrong))
''')

nc("lm_khang_dinh", "pe_kiem_chung", 2, ("Assertion đạt thật hay đạt rỗng?", "Did the assertion pass or never fire?"),
   ("Chấm assertion a |-> ##[m:n] b trên một dạng sóng: mỗi khi a bằng 1 ở chu kỳ i thì b phải bằng 1 ở ít nhất một chu kỳ từ i + m tới i + n. Nếu dạng sóng kết thúc trước khi cửa sổ đó khép lại và chưa thấy b thì lần đó còn treo, chưa hỏng. Assertion không được kích hoạt lần nào là đạt rỗng.",
    "Judge the assertion a |-> ##[m:n] b on a waveform: whenever a is 1 in cycle i, b must be 1 in at least one cycle from i + m to i + n. If the waveform ends before that window closes and b has not been seen, the attempt is pending, not failed. An assertion that never triggers passes vacuously."),
   ("Dòng 1: m và n (0 ≤ m ≤ n ≤ 10). Dòng 2 và 3: a và b, hai chuỗi 0 và 1 dài bằng nhau (1 đến 200).", "Line 1: m and n (0 ≤ m ≤ n ≤ 10). Lines 2 and 3: a and b, two strings of 0s and 1s of equal length (1 to 200)."),
   ("Dòng 1: số lần đạt, số lần hỏng, số lần treo. Dòng 2: FAIL và các chu kỳ i bị hỏng; hoặc VACUOUS nếu a không bao giờ bằng 1; hoặc PENDING nếu không hỏng nhưng còn lần treo; hoặc PASS.", "Line 1: attempts passed, failed, pending. Line 2: FAIL and the failing cycles i; or VACUOUS if a is never 1; or PENDING if nothing failed but some attempts are open; or PASS."),
   [("1 2\n01001001\n00100000", "1 1 1\nFAIL 4"), ("1 1\n0000\n1111", "0 0 0\nVACUOUS")], ["0 0\n1\n1", "0 0\n1\n0", "1 3\n0001\n0000", "1 1\n0110\n0011"],
   [("Cắt cửa sổ của b theo cuối dạng sóng, rồi hỏi ba câu theo thứ tự: có số 1 không, cửa sổ có đủ không, còn lại là hỏng.", "Clip b's window at the end of the waveform, then ask in order: is there a 1, is the window complete, otherwise it failed."),
    ("Cửa sổ đủ khi i + n vẫn nằm trong dạng sóng.", "The window is complete when i + n is still inside the waveform.")],
   lambda r: (lambda m, n, pa, pb: f"{m} {m + r.randint(0, 3)}\n" + "".join("1" if r.random() < pa else "0" for _ in range(n)) + "\n" + "".join("1" if r.random() < pb else "0" for _ in range(n)))(r.randint(0, 2), r.randint(4, 30), r.choice([0, .1, .3]), r.choice([.3, .6, .95])), '''
m, n = map(int, input().split())
a, b = input(), input()
passed, pending, failed = 0, 0, []
for i, bit in enumerate(a):
    if bit == "0":
        continue
    if "1" in b[i + m:i + n + 1]:
        passed += 1
    elif i + n >= len(a):
        pending += 1
    else:
        failed.append(i)
print(passed, len(failed), pending)
if failed:
    print("FAIL", *failed)
else:
    print("VACUOUS" if "1" not in a else "PENDING" if pending else "PASS")
''')


def _dot_bien(r):
    t, m = r.randint(1, 5), r.randint(2, 7)
    p = r.choice([.2, .4, .7])
    return f"{t} {m}\n" + "\n".join(f"t{i} " + "".join("1" if r.random() < p else "0" for _ in range(m)) for i in range(t))


nc("lm_dot_bien", "pe_kiem_chung", 2, ("Testbench bắt được bao nhiêu lỗi cài sẵn?", "How many planted bugs does the testbench catch?"),
   ("Muốn biết một bộ test do mô hình viết có giá trị không, người ta cài từng lỗi nhỏ vào RTL rồi chạy lại. Mỗi test có một chuỗi: ký tự thứ j là 1 nếu test đó phát hiện lỗi j. Hãy tính tỉ lệ lỗi bị bắt, các lỗi lọt lưới, và các test thừa: bỏ riêng test đó đi thì tập lỗi bị bắt không đổi.",
    "To learn whether model-written tests are worth anything, plant small bugs in the RTL one at a time and run again. Each test has a string whose character j is 1 if the test detects bug j. Find the share of bugs caught, the bugs that slip through, and the redundant tests: removing that test alone leaves the set of caught bugs unchanged."),
   ("Dòng 1: số test t và số lỗi m. Sau đó t dòng: tên test và chuỗi m ký tự 0 hoặc 1.", "Line 1: the number of tests t and bugs m. Then t lines: a test name and a string of m characters 0 or 1."),
   ("Dòng 1: số lỗi bị bắt / m. Dòng 2: SURVIVED và số thứ tự các lỗi lọt (từ 0), hoặc -. Dòng 3: REDUNDANT và tên các test thừa theo thứ tự nhập, hoặc -.", "Line 1: bugs caught / m. Line 2: SURVIVED and the numbers of the surviving bugs (from 0), or -. Line 3: REDUNDANT and the redundant test names in input order, or -."),
   [("3 4\nreset 1000\nrandom 1100\ncorner 0010", "3/4\nSURVIVED 3\nREDUNDANT reset")], ["1 1\na 1", "2 2\na 00\nb 11", "2 3\na 101\nb 101"],
   [("Đếm mỗi lỗi bị bao nhiêu test bắt.", "Count how many tests catch each bug."),
    ("Test là thừa khi mọi lỗi nó bắt đều có ít nhất hai test bắt. Test không bắt lỗi nào cũng là thừa.", "A test is redundant when every bug it catches is caught by at least two tests. A test that catches nothing is redundant too.")],
   _dot_bien, '''
t, m = map(int, input().split())
tests = [input().split() for _ in range(t)]
hits = [sum(row[j] == "1" for _, row in tests) for j in range(m)]
survived = [j for j in range(m) if hits[j] == 0]
extra = [name for name, row in tests if all(hits[j] > 1 for j in range(m) if row[j] == "1")]
print(f"{m - len(survived)}/{m}")
print("SURVIVED", *(survived or "-"))
print("REDUNDANT", *(extra or "-"))
''')

nc("lm_slack", "pe_dinh_thoi", 2, ("Tính slack, WNS và TNS", "Compute slack, WNS and TNS"),
   ("Đừng nhờ mô hình ngôn ngữ cộng số trong báo cáo định thời; hãy để mã tính rồi đưa kết quả cho nó giải thích. Với đường thiết lập: slack = (T − t_setup − độ bất định) − (t_clkq + tổng trễ các cổng). WNS là slack xấu nhất nếu có vi phạm, bằng 0 nếu không. TNS là tổng các slack âm.",
    "Do not ask a language model to add up a timing report; let code compute it and hand over the result to explain. For a setup path: slack = (T − t_setup − uncertainty) − (t_clkq + sum of cell delays). WNS is the worst slack if anything violates, otherwise 0. TNS is the sum of the negative slacks."),
   ("Dòng 1: T, t_setup, độ bất định, t_clkq (số nguyên, ps). Dòng 2: số đường n. Sau đó n dòng: tên điểm cuối, rồi các trễ (ps).", "Line 1: T, t_setup, uncertainty, t_clkq (integers, ps). Line 2: the number of paths n. Then n lines: endpoint name, then the delays (ps)."),
   ("Dòng 1: WNS TNS số đường vi phạm. Sau đó mỗi đường vi phạm một dòng: tên, slack, vị trí (từ 1) của phần trễ lớn nhất; xấu nhất trước, bằng nhau thì theo thứ tự nhập.", "Line 1: WNS TNS number of violations. Then one line per violating path: name, slack, position (from 1) of its largest delay; worst first, ties in input order."),
   [("2000 60 100 120\n3\nalu 1310 220 350\ndec 710 180\nlsu 920 200 630", "-160 -190 2\nalu -160 1\nlsu -30 1"), ("1000 50 0 50\n1\na 900", "0 0 0")], ["100 0 0 0\n2\na 101\nb 50 51", "100 10 10 10\n1\nq 70"],
   [("Slack bằng đúng 0 là đạt.", "A slack of exactly 0 is met."),
    ("Sắp xếp ổn định theo slack giữ thứ tự nhập khi bằng nhau.", "A stable sort by slack keeps the input order for ties.")],
   lambda r: (lambda n: f"{r.randint(8, 20) * 100} {r.randint(3, 8) * 10} {r.randint(0, 10) * 10} {r.randint(5, 12) * 10}\n{n}\n" + "\n".join(f"ff{i} " + " ".join(str(r.randint(5, 60) * 10) for _ in range(r.randint(1, 6))) for i in range(n)))(r.randint(1, 8)), '''
period, setup, uncertainty, clk_q = map(int, input().split())
bad = []
for _ in range(int(input())):
    name, *cells = input().split()
    cells = list(map(int, cells))
    slack = period - setup - uncertainty - clk_q - sum(cells)
    if slack < 0:
        bad.append((name, slack, cells.index(max(cells)) + 1))
print(min((b[1] for b in bad), default=0), sum(b[1] for b in bad), len(bad))
for row in sorted(bad, key=lambda b: b[1]):
    print(*row)
''')


def _sdc(r):
    def dong(o):
        d = [f"create_clock {c} {p}" for c, p in o.items()] + r.sample(["set_input_delay 0.6 data_i", "set_output_delay 0.5 q_o", "set_false_path rst_ni", "set_max_fanout 16"], r.randint(1, 3))
        return d
    cu = {c: r.choice([2, 4, 5]) for c in r.sample(["core", "spi", "usb"], r.randint(1, 3))}
    a = dong(cu)
    b = [x for x in a if r.random() < .85]
    b = [f"create_clock {x.split()[1]} {int(x.split()[2]) + r.choice([0, 0, 1, -1])}" if x.startswith("create") else x for x in b]
    b += r.sample(["set_false_path u_alu/res", "set_multicycle_path 2 u_mul/q", "set_clock_groups core spi", "set_max_delay 1 a", "set_disable_timing u_mux/s"], r.randint(0, 2))
    r.shuffle(b)
    return "\n".join([str(len(a)), *a, str(len(b)), *b])


nc("lm_soi_sdc", "pe_dinh_thoi", 3, ("Ai đã nới ràng buộc?", "Who loosened the constraints?"),
   ("Trợ lý báo đã hết vi phạm định thời. Hãy so tệp SDC trước và sau, chỉ ra những thay đổi làm công cụ kiểm tra ít đi: thêm lệnh set_false_path, set_multicycle_path, set_clock_groups hoặc set_disable_timing; tăng chu kỳ của một clock; và bỏ mất bất kỳ lệnh nào không thuộc bốn loại trên.",
    "The assistant reports that the timing violations are gone. Compare the SDC file before and after and list the changes that make the tool check less: an added set_false_path, set_multicycle_path, set_clock_groups or set_disable_timing; a longer clock period; and the loss of any command outside those four kinds."),
   ("Số dòng cũ n rồi n lệnh, số dòng mới m rồi m lệnh. Lệnh tạo clock có dạng create_clock tên chu_kỳ (số nguyên). Trong mỗi tệp không có lệnh nào trùng, mỗi clock tạo một lần. Khoảng trắng luôn là một dấu cách.", "The old line count n and n commands, then the new line count m and m commands. A clock is written create_clock name period (an integer). No command repeats within a file and each clock is created once. Words are separated by single spaces."),
   ("Trước hết theo thứ tự tệp mới: ADDED và lệnh, hoặc SLOWER, tên clock, chu kỳ cũ, chu kỳ mới. Sau đó theo thứ tự tệp cũ: REMOVED và lệnh; clock chỉ đổi chu kỳ thì không tính là bị bỏ. Không có gì thì in CLEAN.", "First in the order of the new file: ADDED and the command, or SLOWER, clock name, old period, new period. Then in the order of the old file: REMOVED and the command; a clock whose period merely changed is not removed. If there is nothing to report print CLEAN."),
   [("3\ncreate_clock core 2\nset_input_delay 0.6 data_i\nset_false_path rst_ni\n3\ncreate_clock core 3\nset_false_path rst_ni\nset_false_path u_alu/res", "SLOWER core 2 3\nADDED set_false_path u_alu/res\nREMOVED set_input_delay 0.6 data_i"),
    ("1\ncreate_clock core 4\n1\ncreate_clock core 3", "CLEAN")],
   ["1\nset_false_path a\n0", "2\ncreate_clock a 1\nset_max_delay 1 b\n1\nset_max_delay 1 b"],
   [("Tách riêng các clock vào một từ điển tên → chu kỳ, phần còn lại so như tập dòng.", "Keep the clocks in a dictionary from name to period and compare everything else as a set of lines."),
    ("Bỏ một set_false_path làm công cụ kiểm tra nhiều hơn, nên không báo.", "Removing a set_false_path makes the tool check more, so do not report it.")],
   _sdc, '''
LOOSE = {"set_false_path", "set_multicycle_path", "set_clock_groups", "set_disable_timing"}
old = [input() for _ in range(int(input()))]
new = [input() for _ in range(int(input()))]

def clocks(lines):
    return {l.split()[1]: int(l.split()[2]) for l in lines if l.startswith("create_clock ")}

before, after, out = clocks(old), clocks(new), []
for line in new:
    word = line.split()
    if word[0] == "create_clock":
        if word[1] in before and before[word[1]] < int(word[2]):
            out.append(f"SLOWER {word[1]} {before[word[1]]} {word[2]}")
    elif word[0] in LOOSE and line not in old:
        out.append("ADDED " + line)
for line in old:
    word = line.split()
    kept = word[1] in after if word[0] == "create_clock" else line in new
    if not kept and word[0] not in LOOSE:
        out.append("REMOVED " + line)
print("\\n".join(out) or "CLEAN")
''')

nc("lm_don_vi_spice", "pe_tuong_tu", 2, ("Đọc giá trị linh kiện kiểu SPICE", "Read SPICE component values"),
   ("Mô hình ngôn ngữ hay viết 1M khi muốn nói một mêga-ôm, nhưng SPICE đọc M là mili. Hậu tố không phân biệt hoa thường: T = 12, G = 9, Meg = 6, K = 3, M = −3, U = −6, N = −9, P = −12, F = −15 là số mũ của 10. Chữ đứng sau hậu tố bị bỏ qua, nên 10pF và 10p như nhau. Chữ đầu không phải hậu tố thì coi như không có hậu tố.",
    "Language models often write 1M for one megaohm, but SPICE reads M as milli. Suffixes ignore case: T = 12, G = 9, Meg = 6, K = 3, M = −3, U = −6, N = −9, P = −12, F = −15 give the power of ten. Letters after the suffix are ignored, so 10pF equals 10p. If the first letter is no suffix, there is none."),
   ("Một dòng gồm các giá trị cách nhau dấu cách; mỗi giá trị là một số thập phân không âm rồi tới các chữ cái (có thể không có).", "One line of values separated by spaces; each is a non-negative decimal number followed by letters (possibly none)."),
   ("Mỗi giá trị một dòng: phần số viết như trong input, rồi số mũ của 10. Thêm CHECK nếu hậu tố là mili và viết bằng chữ M hoa, vì có thể người viết muốn nói mêga.", "One line per value: the number as written, then the power of ten. Add CHECK if the suffix is milli and written with a capital M, because the author may have meant mega."),
   [("4.7k 1M 1Meg 100nF 10F 5V", "4.7 3\n1 -3 CHECK\n1 6\n100 -9\n10 -15\n5 0")], ["0.18u", "2MEGohm 2mA 2MA 2me", "3 3T 3G 3P 3KHz"],
   [("Xét Meg trước M, nếu không mọi giá trị mêga sẽ thành mili.", "Test Meg before M, or every mega value becomes milli."),
    ("10F là 10 femto, không phải 10 fara. Đó là cách SPICE đọc.", "10F is 10 femto, not 10 farads. That is how SPICE reads it.")],
   lambda r: " ".join(f"{r.choice(['1', '4.7', '10', '0.18', '2.2', '100'])}{r.choice(['', 'k', 'K', 'M', 'm', 'Meg', 'MEG', 'meg', 'u', 'n', 'p', 'f', 'F', 'G', 'T', 'V', 'mA', 'pF', 'Mohm', 'Hz'])}" for _ in range(r.randint(3, 9))), '''
import re

POWER = {"t": 12, "g": 9, "k": 3, "m": -3, "u": -6, "n": -9, "p": -12, "f": -15}
for value in input().split():
    number, letters = re.fullmatch(r"([\\d.]+)([A-Za-z]*)", value).groups()
    if letters.lower().startswith("meg"):
        print(number, 6)
    else:
        print(number, POWER.get(letters[:1].lower(), 0), *(["CHECK"] if letters[:1] == "M" else []))
''')


def _an_danh(r):
    bi_mat = r.sample(["falcon", "SVT_X4", "n5p", "u_mac"], r.randint(1, 4))
    tu = [*bi_mat, *bi_mat, "falcon_tb", "slack", "-0.12", "at", "0.72", "V", "cell", "FALCON", "top/u_mac/q", "svt_x4", "n5p."]
    return " ".join(bi_mat) + "\n" + "\n".join(" ".join(r.choice(tu) for _ in range(r.randint(3, 8))) for _ in range(r.randint(1, 4)))


nc("lm_an_danh", "pe_bao_mat_ip", 2, ("Thay tên mật trước khi gửi đi", "Mask secret names before sending"),
   ("Công ty cho phép gửi báo cáo ra ngoài nếu đã thay tên dự án và tên cell. Tên là một dãy liền nhau gồm chữ, số và dấu gạch dưới. Tên trùng khớp hoàn toàn với danh sách mật, có phân biệt hoa thường, được thay bằng N1, N2, … theo thứ tự xuất hiện đầu tiên; cùng một tên luôn nhận cùng một mã. Những tên chưa thay nhưng có chứa một tên mật bên trong, không phân biệt hoa thường, phải được báo để người đọc lại.",
    "The company allows reports to leave if project and cell names are replaced. A name is a run of letters, digits and underscores. A name that equals an entry of the secret list exactly, case included, becomes N1, N2, … in order of first appearance; the same name always gets the same code. Names that were not replaced but contain a secret name, ignoring case, must be reported for a person to read."),
   ("Dòng 1: các tên mật. Các dòng sau tới hết input: báo cáo, chỉ gồm ký tự ASCII.", "Line 1: the secret names. All following lines: the report, ASCII only."),
   ("Báo cáo đã thay. Dòng cuối: CHECK và các tên đáng ngờ khác nhau theo thứ tự gặp, hoặc SAFE.", "The masked report. Last line: CHECK and the distinct suspicious names in order of appearance, or SAFE."),
   [("falcon SVT_X4\nfalcon/u_mac fails at SVT_X4\nfalcon_tb is clean, falcon too", "N1/u_mac fails at N2\nfalcon_tb is clean, N1 too\nCHECK falcon_tb")], ["a\nb c", "n5p\nN5P n5p n5p", "x\nx x-x x_x"],
   [("Dùng một biểu thức chính quy bắt trọn từng tên rồi quyết định cho cả tên, đừng thay chuỗi con.", "Match whole names with a regular expression and decide for the whole name; do not replace substrings."),
    ("Mã được cấp lúc gặp lần đầu trong báo cáo, không theo thứ tự trong danh sách mật.", "Codes are given at first appearance in the report, not in the order of the secret list.")],
   _an_danh, '''
import re, sys

secrets = input().split()
codes, doubtful = {}, {}

def mask(m):
    name = m[0]
    if name in secrets:
        return codes.setdefault(name, f"N{len(codes) + 1}")
    if any(s.lower() in name.lower() for s in secrets):
        doubtful[name] = True
    return name

for line in sys.stdin.read().splitlines():
    print(re.sub(r"\\w+", mask, line))
print("CHECK " + " ".join(doubtful) if doubtful else "SAFE")
''')


def _bang_chung(r):
    tep = ["rtl", "tb", "sdc", "spec"]
    buoc = [f"{b} " + " ".join(r.sample(tep, r.randint(1, 3))) for b in r.sample(["lint", "sim", "synth", "sta"], r.randint(1, 4))]
    ten = [b.split()[0] for b in buoc]
    p = r.choice([.1, .3])
    sk = [f"run {b} {'fail' if r.random() < .2 else 'pass'}" if r.random() > p else f"edit {r.choice(tep)}" for b in (r.choice(ten) for _ in range(r.randint(2, 6)))]
    sk += [f"run {b} pass" for b in ten if r.random() < .75]
    return f"{len(buoc)}\n" + "\n".join(buoc) + f"\n{len(sk)}\n" + "\n".join(sk)


nc("lm_bang_chung", "pe_du_an", 3, ("Bằng chứng còn khớp với mã không?", "Does the evidence still match the code?"),
   ("Mỗi bước kiểm tra phụ thuộc vào một số tệp. Nhật ký ghi các lần sửa tệp và các lần chạy. Kết quả chỉ có giá trị nếu từ lần chạy cuối của bước đó, không tệp nào nó phụ thuộc bị sửa nữa. Hãy cho biết đã sẵn sàng để người duyệt chưa.",
    "Each check depends on some files. The log records edits and runs. A result counts only if, since the last run of that check, none of its files has been edited. Decide whether the work is ready for review."),
   ("Dòng 1: số bước n. Sau đó n dòng: tên bước và các tệp nó phụ thuộc. Tiếp theo là số sự kiện q và q dòng: edit tệp, hoặc run bước pass hay fail.", "Line 1: the number of checks n. Then n lines: check name and the files it depends on. Then the number of events q and q lines: edit file, or run check pass or fail."),
   ("Mỗi bước một dòng theo thứ tự nhập: NEVER nếu chưa chạy; STALE và các tệp bị sửa sau lần chạy cuối, theo thứ tự khai báo; FAILED; hoặc OK. Dòng cuối: READY nếu mọi bước đều OK, ngược lại NOT READY. STALE được xét trước FAILED.", "One line per check in input order: NEVER if it has not run; STALE and the files edited after its last run, in declaration order; FAILED; or OK. Last line: READY if every check is OK, otherwise NOT READY. STALE is decided before FAILED."),
   [("3\nlint rtl\nsim rtl tb\nsynth rtl sdc\n5\nedit rtl\nrun lint pass\nrun sim fail\nedit tb\nrun synth pass", "lint OK\nsim STALE tb\nsynth OK\nNOT READY")], ["1\nlint rtl\n0", "1\nlint rtl\n2\nrun lint pass\nedit tb", "1\nsim rtl\n2\nrun sim pass\nrun sim fail"],
   [("Lưu thời điểm sửa cuối của mỗi tệp và thời điểm chạy cuối của mỗi bước rồi so hai số.", "Store the time of the last edit of each file and of the last run of each check, then compare the two."),
    ("Thời điểm ở đây chỉ cần là số thứ tự của sự kiện.", "The position of an event in the log is enough as its time.")],
   _bang_chung, '''
checks = [input().split() for _ in range(int(input()))]
edited, ran = {}, {}
for time in range(int(input())):
    kind, name, *verdict = input().split()
    if kind == "edit":
        edited[name] = time
    else:
        ran[name] = (time, verdict[0])
ready = True
for name, *files in checks:
    if name not in ran:
        state = "NEVER"
    else:
        time, verdict = ran[name]
        changed = [f for f in files if edited.get(f, -1) > time]
        state = "STALE " + " ".join(changed) if changed else "OK" if verdict == "pass" else "FAILED"
    ready &= state == "OK"
    print(name, state)
print("READY" if ready else "NOT READY")
''')
