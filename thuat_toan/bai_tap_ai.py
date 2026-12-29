"""
BÀI TẬP KỸ SƯ AI

Mỗi bài đọc ở bai_doc/ai_*.txt có ít nhất một bài. Mô hình được thay bằng số liệu cho sẵn trong input, nên máy chấm so được từng dòng.
"""

from .bai_tap_nc import nc


def _tu(r, n, kho):
    return " ".join(r.choice(kho) for _ in range(n))


# ==============================================================================
# MÔ HÌNH NGÔN NGỮ
# ==============================================================================
nc("lm_nhiet_do", "ai_bat_dau", 2, ("Chọn token với temperature và top-p", "Pick tokens with temperature and top-p"),
   ("Mô hình trả về một điểm (logit) cho mỗi token. Chia logit cho T rồi lấy softmax ra xác suất. Xếp các token theo xác suất giảm dần (bằng nhau thì số thứ tự nhỏ đứng trước), giữ ít token nhất ở đầu danh sách sao cho tổng xác suất ≥ p, rồi chia lại để tổng bằng 1. T = 0 nghĩa là chỉ giữ token có logit lớn nhất.",
    "The model returns one score (logit) per token. Divide the logits by T and apply softmax to get probabilities. Sort tokens by falling probability (ties: smaller index first), keep the shortest prefix whose probabilities add up to at least p, then rescale so they sum to 1. T = 0 means keep only the token with the largest logit."),
   ("Dòng 1: T và p (0 ≤ T ≤ 5, 0 < p < 1). Dòng 2: các logit, cách nhau dấu cách.", "Line 1: T and p (0 ≤ T ≤ 5, 0 < p < 1). Line 2: the logits, separated by spaces."),
   ("Mỗi token được giữ một dòng: số thứ tự (từ 0) và xác suất mới, 4 chữ số thập phân.", "One line per kept token: its index (from 0) and new probability, 4 decimals."),
   [("1 0.9\n2 1 0", "0 0.7311\n1 0.2689"), ("0 0.9\n1 3 3", "1 1.0000")], ["1 0.5\n5", "0.5 0.95\n1 2 3 4", "2 0.99\n0 0 0 1", "1 0.01\n-3 -2 -9"],
   [("Trừ logit lớn nhất trước khi lấy mũ để số không tràn; kết quả softmax không đổi.", "Subtract the largest logit before exponentiating so nothing overflows; the softmax result is the same."),
    ("Cộng dồn xác suất theo thứ tự giảm dần và dừng ngay khi tổng đạt p.", "Add probabilities in falling order and stop as soon as the sum reaches p.")],
   lambda r: f"{r.choice([0, 0.5, 0.7, 1, 1.5, 2])} {r.choice([0.3, 0.55, 0.8, 0.93])}\n" + " ".join(str(r.randint(-40, 60) / 10) for _ in range(r.randint(1, 9))), '''
import math

T, p = map(float, input().split())
logits = list(map(float, input().split()))
order = sorted(range(len(logits)), key=lambda i: (-logits[i], i))
top = logits[order[0]]
if T == 0:
    kept = [(order[0], 1.0)]
else:
    e = [math.exp((x - top) / T) for x in logits]
    total = sum(e)
    kept, seen = [], 0
    for i in order:
        kept.append((i, e[i] / total))
        seen += e[i] / total
        if seen >= p:
            break
s = sum(q for _, q in kept)
for i, q in kept:
    print(i, f"{q / s:.4f}")
''')


def _ma_tran(r, n, d):
    return "\n".join(" ".join(str(r.randint(-3, 3)) for _ in range(d)) for _ in range(n))


nc("lm_attention", "ai_transformer", 2, ("Một đầu attention có mặt nạ nhân quả", "One causal attention head"),
   ("Cho ba ma trận Q, K, V của n token. Token i chỉ được nhìn các token 1 đến i. Trọng số là softmax của Q_i · K_j / √d, đầu ra của token i là tổng các hàng V_j nhân trọng số.",
    "Given the matrices Q, K and V of n tokens. Token i may only look at tokens 1 to i. The weights are the softmax of Q_i · K_j / √d, and the output for token i is the weighted sum of the rows V_j."),
   ("Dòng 1: n và d (1 ≤ n ≤ 8, 1 ≤ d ≤ 6). Tiếp theo là n dòng Q, n dòng K, n dòng V, mỗi dòng d số nguyên.", "Line 1: n and d (1 ≤ n ≤ 8, 1 ≤ d ≤ 6). Then n rows of Q, n rows of K, n rows of V, each with d integers."),
   ("n dòng, mỗi dòng d số với 3 chữ số thập phân. Số làm tròn thành 0 in là 0.000, không có dấu trừ.", "n lines of d numbers with 3 decimals. A number that rounds to zero is printed as 0.000, without a minus sign."),
   [("2 1\n0\n0\n5\n5\n2\n4", "2.000\n3.000"), ("2 2\n1 0\n0 1\n1 0\n0 1\n10 0\n0 10", "10.000 0.000\n3.302 6.698")], ["1 1\n3\n3\n-2", "3 1\n1\n1\n1\n0\n0\n0\n3\n-3\n3"],
   [("Hàng 1 chỉ nhìn chính nó nên đầu ra luôn bằng V_1.", "Row 1 only sees itself, so its output is always V_1."),
    ("Mặt nạ nhân quả chính là vòng lặp j chạy tới i thay vì tới n.", "The causal mask is simply the loop over j ending at i instead of n.")],
   lambda r: (lambda n, d: f"{n} {d}\n" + "\n".join(_ma_tran(r, n, d) for _ in range(3)))(r.randint(1, 6), r.randint(1, 4)), '''
import math

n, d = map(int, input().split())
Q, K, V = ([list(map(int, input().split())) for _ in range(n)] for _ in range(3))
for i in range(n):
    scores = [sum(a * b for a, b in zip(Q[i], K[j])) / math.sqrt(d) for j in range(i + 1)]
    top = max(scores)
    e = [math.exp(s - top) for s in scores]
    total = sum(e)
    row = [sum(e[j] * V[j][c] for j in range(i + 1)) / total for c in range(d)]
    print(*(f"{0 if abs(x) < 0.0005 else x:.3f}" for x in row))
''')

nc("lm_cosine", "ai_token", 1, ("Tìm câu gần nghĩa bằng cosine", "Find similar texts with cosine"),
   ("Mỗi câu đã được đổi thành một vectơ embedding. Tìm k câu gần câu hỏi nhất theo độ tương đồng cosine: tích vô hướng chia cho tích hai độ dài. Vectơ toàn số 0 có độ tương đồng 0.",
    "Each text has been turned into an embedding vector. Find the k texts closest to the query by cosine similarity: the dot product divided by the product of the lengths. An all-zero vector has similarity 0."),
   ("Dòng 1: n và k (1 ≤ k ≤ n ≤ 50). Dòng 2: vectơ câu hỏi. Sau đó n dòng, mỗi dòng: tên rồi các số nguyên của vectơ.", "Line 1: n and k (1 ≤ k ≤ n ≤ 50). Line 2: the query vector. Then n lines, each: a name and the integers of its vector."),
   ("k dòng: tên và độ tương đồng với 3 chữ số thập phân, lớn trước. Bằng nhau sau khi làm tròn thì theo tên.", "k lines: name and similarity with 3 decimals, largest first. Ties after rounding are ordered by name."),
   [("3 2\n1 0\na 2 0\nb 1 1\nc 0 5", "a 1.000\nb 0.707")], ["1 1\n0 0\nx 1 2", "2 2\n1 2\nb 2 4\na 1 2", "2 1\n1 1\nneg -1 -1\nzero 0 0"],
   [("Vectơ (2, 0) và (1, 0) cùng hướng nên cosine bằng 1, dù độ dài khác nhau.", "(2, 0) and (1, 0) point the same way, so their cosine is 1 even though the lengths differ."),
    ("Làm tròn điểm trước, rồi sắp theo cặp (điểm giảm, tên tăng).", "Round the score first, then sort by (falling score, rising name).")],
   lambda r: (lambda n, d: f"{n} {r.randint(1, n)}\n" + " ".join(str(r.randint(0, 9)) for _ in range(d)) + "\n" + "\n".join(f"d{i} " + " ".join(str(r.randint(0, 9)) for _ in range(d)) for i in range(n)))(r.randint(2, 8), r.randint(2, 5)), '''
import math

n, k = map(int, input().split())
q = list(map(int, input().split()))
found = []
for _ in range(n):
    name, *v = input().split()
    v = list(map(int, v))
    size = math.sqrt(sum(x * x for x in q) * sum(x * x for x in v))
    sim = round(1000 * sum(a * b for a, b in zip(q, v)) / size) if size else 0
    found.append((-sim, name))
for sim, name in sorted(found)[:k]:
    print(name, f"{-sim / 1000:.3f}")
''')

nc("lm_bpe", "ai_token", 3, ("Tự huấn luyện BPE", "Train BPE yourself"),
   ("Bắt đầu, mỗi từ là một dãy ký tự. Lặp k lần: đếm mọi cặp ký hiệu đứng cạnh nhau (nhân với số lần từ xuất hiện), chọn cặp có số đếm lớn nhất, bằng nhau thì chọn cặp nhỏ nhất theo thứ tự từ điển (so ký hiệu trái trước), rồi gộp cặp đó từ trái sang phải trong mọi từ. Dừng sớm khi không còn cặp nào.",
    "At the start every word is a sequence of characters. Repeat k times: count every pair of neighbouring symbols (times the word's frequency), pick the pair with the highest count, ties going to the lexicographically smallest pair (left symbol first), then merge that pair from left to right in every word. Stop early when no pair is left."),
   ("Dòng 1: n và k (1 ≤ n ≤ 30, 1 ≤ k ≤ 20). Sau đó n dòng: từ (chữ thường a-z) và số lần xuất hiện. Dòng cuối: từ cần tách.", "Line 1: n and k (1 ≤ n ≤ 30, 1 ≤ k ≤ 20). Then n lines: a word (lowercase a-z) and its count. Last line: the word to tokenize."),
   ("Mỗi lần gộp một dòng: hai ký hiệu và số đếm. Dòng cuối: các token của từ cần tách, gộp theo đúng thứ tự đã học.", "One line per merge: the two symbols and the count. Last line: the tokens of the given word, applying the merges in the order learned."),
   [("2 2\nlow 5\nlower 2\nslow", "l o 7\nlo w 7\ns low"), ("1 3\naaaa 1\naaa", "a a 3\naa aa 1\naa a")], ["1 5\na 3\nab", "3 4\nnewest 6\nwidest 3\nlow 5\nlowest"],
   [("Giữ mỗi từ dưới dạng danh sách ký hiệu; hàm gộp dùng chung cho lúc học và lúc tách từ mới.", "Keep each word as a list of symbols; use one merge function for both training and tokenizing."),
    ("Gộp từ trái sang phải: aaaa với cặp a a thành aa aa, còn aaa thành aa a.", "Merge left to right: aaaa with the pair a a becomes aa aa, and aaa becomes aa a.")],
   lambda r: (lambda n: f"{n} {r.randint(2, 8)}\n" + "\n".join("".join(r.choice("abest") for _ in range(r.randint(1, 7))) + f" {r.randint(1, 9)}" for _ in range(n)) + "\n" + "".join(r.choice("abest") for _ in range(r.randint(2, 9))))(r.randint(2, 7)), '''
from collections import Counter

def merge(s, a, b):
    out, i = [], 0
    while i < len(s):
        if i + 1 < len(s) and s[i] == a and s[i + 1] == b:
            out.append(a + b)
            i += 2
        else:
            out.append(s[i])
            i += 1
    return out

n, k = map(int, input().split())
words = []
for _ in range(n):
    w, c = input().split()
    words.append((list(w), int(c)))
target = list(input().strip())
for _ in range(k):
    pairs = Counter()
    for s, c in words:
        for p in zip(s, s[1:]):
            pairs[p] += c
    if not pairs:
        break
    a, b = min(pairs, key=lambda p: (-pairs[p], p))
    print(a, b, pairs[a, b])
    words = [(merge(s, a, b), c) for s, c in words]
    target = merge(target, a, b)
print(*target)
''')

nc("lm_cua_so", "ai_ngu_canh_dai", 2, ("Attention đầy đủ tốn gấp mấy lần cửa sổ trượt", "Full attention against a sliding window"),
   ("Với attention nhân quả đầy đủ, token thứ i nhìn i token (kể cả nó). Với cửa sổ trượt, token i chỉ nhìn w token gần nhất (kể cả nó) và thêm g token đầu tiên của văn bản; token nằm trong cả hai phần chỉ tính một lần. Đếm số cặp token phải tính.",
    "With full causal attention, token i looks at i tokens (itself included). With a sliding window it looks only at the latest w tokens (itself included) plus the first g tokens of the text; a token in both parts counts once. Count the token pairs that must be computed."),
   ("Dòng 1: số câu hỏi q (q ≤ 20). Mỗi dòng sau: n w g (1 ≤ n, w ≤ 10⁹, 0 ≤ g ≤ 10⁹).", "Line 1: the number of queries q (q ≤ 20). Each following line: n w g (1 ≤ n, w ≤ 10⁹, 0 ≤ g ≤ 10⁹)."),
   ("Mỗi câu hỏi một dòng: số cặp của attention đầy đủ và của cửa sổ trượt.", "One line per query: the pairs for full attention and for the sliding window."),
   [("2\n5 2 0\n5 2 1", "15 9\n15 12")], ["3\n1 1 0\n1 1 1\n10 100 100", "2\n1000000000 4096 4\n1000000000 1000000000 0"],
   [("Token i nhìn min(i, w + g) token: khi i > w + g thì hai phần không chạm nhau, còn không thì nó nhìn được tất cả.", "Token i sees min(i, w + g) tokens: when i > w + g the two parts do not touch, otherwise it sees everything."),
    ("n tới 10⁹ nên phải dùng công thức cộng 1 + 2 + … + m, không dùng vòng lặp.", "n goes up to 10⁹, so use the formula for 1 + 2 + … + m instead of a loop.")],
   lambda r: (lambda q: f"{q}\n" + "\n".join(f"{r.randint(1, 10 ** r.randint(1, 9))} {r.randint(1, 10 ** r.randint(1, 5))} {r.choice([0, 1, 4, r.randint(0, 200)])}" for _ in range(q)))(r.randint(1, 5)), '''
for _ in range(int(input())):
    n, w, g = map(int, input().split())
    m = min(n, w + g)
    print(n * (n + 1) // 2, m * (m + 1) // 2 + (n - m) * m)
''')

# ==============================================================================
# NGỮ CẢNH, PROMPT, ĐẦU RA CÓ CẤU TRÚC
# ==============================================================================
nc("lm_dong_goi", "ai_ngu_canh", 2, ("Xếp ngữ cảnh vào ngân sách token", "Pack the context into a token budget"),
   ("Cửa sổ có C token, phải chừa R token cho câu trả lời. Trước hết lấy mọi mục loại system. Tiếp theo lấy các mục doc theo điểm giảm dần (bằng nhau thì mục đứng trước trong input): mục nào vừa thì lấy, không vừa thì bỏ qua và xét mục sau. Cuối cùng lấy các lượt chat từ mới nhất về cũ, dừng hẳn ở lượt đầu tiên không vừa để hội thoại không bị thủng giữa chừng.",
    "The window holds C tokens and R must be kept for the answer. First take every system item. Then take doc items by falling score (ties: earlier in the input first): take an item if it fits, otherwise skip it and look at the next. Finally take chat turns from newest to oldest and stop at the first one that does not fit, so the conversation has no hole in the middle."),
   ("Dòng 1: C R n (n ≤ 50). Sau đó n dòng: tên, loại (system, doc hoặc chat), số token, điểm. Các lượt chat nằm theo thứ tự thời gian.", "Line 1: C R n (n ≤ 50). Then n lines: name, kind (system, doc or chat), tokens, score. Chat turns are in time order."),
   ("Nếu riêng phần system đã vượt ngân sách: OVERFLOW. Ngược lại: dòng 1 là tên các mục được lấy theo thứ tự trong input, dòng 2 là số token còn trống.", "If the system items alone exceed the budget: OVERFLOW. Otherwise line 1 is the names of the chosen items in input order, line 2 the free tokens."),
   [("100 20 6\nrules system 20 0\nd1 doc 40 5\nd2 doc 25 9\nd3 doc 5 1\nc1 chat 20 0\nc2 chat 15 0", "rules d2 d3 c2\n15"), ("50 40 1\nrules system 20 0", "OVERFLOW")],
   ["100 0 3\ns system 10 0\nc1 chat 5 0\nc2 chat 95 0"],
   [("Ngân sách cho đầu vào là C − R.", "The budget for the input is C − R."),
    ("Doc dùng continue khi không vừa, chat dùng break.", "For docs use continue when an item does not fit; for chat use break.")],
   lambda r: (lambda n: f"{r.randint(60, 300)} {r.randint(0, 50)} {n + 1}\nrules system {r.randint(5, 40)} 0\n" + "\n".join(f"x{i} {r.choice(['doc', 'chat'])} {r.randint(3, 60)} {r.randint(1, 9)}" for i in range(n)))(r.randint(1, 10)), '''
C, R, n = map(int, input().split())
items = [input().split() for _ in range(n)]
left = C - R - sum(int(t) for _, kind, t, _ in items if kind == "system")
if left < 0:
    print("OVERFLOW")
else:
    chosen = {i for i, x in enumerate(items) if x[1] == "system"}
    docs = [i for i, x in enumerate(items) if x[1] == "doc"]
    for i in sorted(docs, key=lambda i: -int(items[i][3])):
        size = int(items[i][2])
        if size <= left:
            chosen.add(i)
            left -= size
    for i in reversed(range(n)):
        if items[i][1] == "chat":
            size = int(items[i][2])
            if size > left:
                break
            chosen.add(i)
            left -= size
    print(*(items[i][0] for i in sorted(chosen)))
    print(left)
''')

nc("lm_mau_prompt", "ai_prompt", 1, ("Điền mẫu prompt và bắt biến thiếu", "Fill a prompt template and catch missing variables"),
   ("Prompt chạy thật được lưu thành mẫu có chỗ trống dạng {{ten}}. Điền các biến vào. Nếu mẫu dùng biến chưa có giá trị thì không gửi prompt mà báo lỗi. Giá trị điền vào có chứa {{…}} thì giữ nguyên, không điền tiếp, vì đó là dữ liệu của người dùng.",
    "Production prompts are stored as templates with slots such as {{name}}. Fill in the variables. If the template uses a variable that has no value, do not send the prompt; report an error. If a value itself contains {{…}}, leave it as it is and do not fill it again, because it is user data."),
   ("Dòng 1: số biến m (0 ≤ m ≤ 10). Sau đó m dòng ten=giá trị (dấu = đầu tiên là chỗ ngăn). Dòng cuối: mẫu. Tên biến gồm chữ thường và dấu gạch dưới.", "Line 1: the number of variables m (0 ≤ m ≤ 10). Then m lines name=value (split at the first =). Last line: the template. Names use lowercase letters and underscores."),
   ("Prompt đã điền, hoặc MISSING và tên các biến thiếu theo bảng chữ cái, mỗi tên một lần.", "The filled prompt, or MISSING followed by the missing names in alphabetical order, each once."),
   [("2\nlang=English\ntext=a = b\nTranslate to {{lang}}: {{text}}", "Translate to English: a = b"), ("1\ntext=hi\n{{role}} {{text}} {{tone}} {{role}}", "MISSING role tone")],
   ["1\nq={{secret}}\nAnswer: {{q}}", "0\nNo slots here"],
   [("Đi qua mẫu đúng một lần, từ trái sang phải; phần vừa điền không được đọc lại.", "Walk through the template exactly once, left to right; never re-read what you just filled in."),
    ("re.sub với một hàm làm đúng việc này, còn replace lặp cho từng biến thì không.", "re.sub with a function does exactly this; calling replace for each variable does not.")],
   lambda r: (lambda co: f"{len(co)}\n" + "\n".join(f"{t}={r.choice(['yes', 'a=b', '{{tone}}', 'long text here', 'json'])}" for t in co) + ("\n" if co else "") + " ".join(r.choice(["{{role}}", "{{text}}", "{{tone}}", "Answer", "in", "{{doc}}", "then"]) for _ in range(r.randint(2, 8))))(r.sample(["role", "text", "tone", "doc"], r.randint(0, 4))), '''
import re

values = dict(input().split("=", 1) for _ in range(int(input())))
template = input()
SLOT = re.compile(r"\\{\\{([a-z_]+)\\}\\}")
missing = sorted(set(SLOT.findall(template)) - set(values))
if missing:
    print("MISSING", *missing)
else:
    print(SLOT.sub(lambda m: values[m[1]], template))
''')


def _rang_buoc(r):
    ds = r.sample(["bug", "billing", "refund", "other", "buy", "bill", "rest", "open"], r.randint(2, 5))
    buoc = []
    for _ in range(12):
        t = r.sample(["b", "u", "g", "bi", "ll", "ing", "re", "fund", "o", "ther", "pen", "y", "st", "xx", "bug", "f"], r.randint(3, 6))
        buoc.append(" ".join(f"{x}:{r.randint(1, 99)}" for x in t))
    return " ".join(ds) + f"\n{len(buoc)}\n" + "\n".join(buoc)


nc("lm_rang_buoc", "ai_co_cau", 3, ("Giải mã có ràng buộc", "Constrained decoding"),
   ("Đầu ra phải là đúng một trong các nhãn cho trước. Ở mỗi bước mô hình cho điểm một số token. Bộ giải mã che mọi token làm chuỗi đang viết không còn là phần đầu của nhãn nào, rồi chọn token hợp lệ có điểm cao nhất (bằng nhau thì theo thứ tự từ điển). Token đặc biệt END luôn có điểm 0 và chỉ hợp lệ khi chuỗi đã là một nhãn trọn vẹn.",
    "The output must be exactly one of the given labels. At each step the model scores a few tokens. The decoder masks every token after which the text would no longer be a prefix of any label, then takes the valid token with the highest score (ties: lexicographic order). The special token END always scores 0 and is valid only when the text is already a complete label."),
   ("Dòng 1: các nhãn. Dòng 2: số bước s (s ≤ 30). Sau đó s dòng, mỗi dòng các cặp token:điểm, điểm nguyên dương.", "Line 1: the labels. Line 2: the number of steps s (s ≤ 30). Then s lines of token:score pairs with positive integer scores."),
   ("Mỗi bước một dòng: token được chọn (hoặc END) và số token bị che. Sau END thì dừng. Không còn token hợp lệ thì in STUCK rồi dừng. Hết bước mà chưa gặp END thì in CUT.", "One line per step: the chosen token (or END) and how many tokens were masked. Stop after END. If no token is valid, print STUCK and stop. If the steps run out before END, print CUT."),
   [("bug billing\n4\nHello:90 bi:40 bug:30\nll:50 ng:60\ning:9 s:80\nxx:5", "bi 1\nll 1\ning 1\nEND 1"), ("yes no\n1\nmaybe:9", "STUCK")], ["bill billing\n3\nbill:5\ning:1\nx:4", "no\n1\nn:3"],
   [("Token t hợp lệ khi có nhãn bắt đầu bằng (chuỗi đang có + t).", "Token t is valid when some label starts with (current text + t)."),
    ("Điểm của token luôn dương nên END chỉ thắng khi không còn token nào khác hợp lệ.", "Token scores are always positive, so END wins only when no other token is valid.")],
   _rang_buoc, '''
labels = input().split()
text, done = "", False
for _ in range(int(input())):
    pairs = [x.rsplit(":", 1) for x in input().split()]
    ok = [(-int(s), t) for t, s in pairs if any(x.startswith(text + t) for x in labels)]
    if ok:
        text += min(ok)[1]
        print(min(ok)[1], len(pairs) - len(ok))
    else:
        done = True
        print(f"END {len(pairs)}" if text in labels else "STUCK")
        break
if not done:
    print("CUT")
''')

nc("lm_bo_phieu", "ai_suy_luan", 2, ("Bỏ phiếu và dừng sớm", "Majority vote with early stopping"),
   ("Hỏi mô hình cùng một câu tối đa n lần rồi lấy đáp án xuất hiện nhiều nhất. Mỗi lần hỏi đều tốn tiền, nên dừng ngay khi đáp án đang dẫn đầu chắc chắn thắng: số phiếu của nó lớn hơn hẳn số phiếu của mọi đáp án khác cộng số lần chưa hỏi. Hết n lần mà bằng phiếu thì chọn đáp án xuất hiện sớm nhất.",
    "Ask the model the same question up to n times and take the most common answer. Every call costs money, so stop as soon as the leader is certain to win: its votes strictly exceed the votes of every other answer plus the calls not yet made. If there is a tie after all n calls, take the answer that appeared first."),
   ("Dòng 1: n (1 ≤ n ≤ 100). Sau đó n dòng: đáp án và số token của lần hỏi đó.", "Line 1: n (1 ≤ n ≤ 100). Then n lines: the answer and the tokens used by that call."),
   ("Đáp án, số lần đã hỏi, số token đã dùng, số token tiết kiệm được.", "The answer, the calls made, the tokens used and the tokens saved."),
   [("5\n42 100\n42 120\n41 90\n42 110\n40 80", "42 4 420 80"), ("1\nyes 10", "yes 1 10 0")], ["2\na 5\nb 7", "4\na 1\nb 1\nb 1\na 1", "3\nx 9\nx 9\ny 9"],
   [("Một đáp án chưa từng xuất hiện cũng có thể nhận hết các phiếu còn lại, nên coi nó như đáp án có 0 phiếu.", "An answer nobody has given yet could still take all the remaining votes, so treat it as an answer with 0 votes."),
    ("Đếm phiếu bằng dict: Python giữ thứ tự thêm vào nên max lấy đúng đáp án xuất hiện sớm nhất.", "Count votes in a dict: Python keeps insertion order, so max returns the answer that appeared first.")],
   lambda r: (lambda n: f"{n}\n" + "\n".join(f"{r.choice(['a', 'a', 'b', 'c'])} {r.randint(20, 900)}" for _ in range(n)))(r.randint(1, 12)), '''
n = int(input())
runs = [input().split() for _ in range(n)]
votes, used = {}, 0
for i, (answer, tokens) in enumerate(runs, 1):
    votes[answer] = votes.get(answer, 0) + 1
    used += int(tokens)
    best = max(votes, key=votes.get)
    rival = max((v for a, v in votes.items() if a != best), default=0)
    if votes[best] > rival + n - i:
        break
print(best, i, used, sum(int(t) for _, t in runs) - used)
''')

# ==============================================================================
# RAG VÀ TÌM KIẾM
# ==============================================================================
_KHO = "refund policy days order late ship invoice reset password email error code vpn login price tax staff leave".split()

nc("lm_cat_doan", "ai_rag", 1, ("Cắt tài liệu thành đoạn gối nhau", "Split a document into overlapping chunks"),
   ("Cắt văn bản thành các đoạn tối đa s từ, đoạn sau lặp lại o từ cuối của đoạn trước. Đoạn cuối có thể ngắn hơn, và không tạo thêm đoạn chỉ gồm những từ đã có trong đoạn trước.",
    "Split a text into chunks of at most s words, each chunk repeating the last o words of the previous one. The last chunk may be shorter, and no extra chunk is made that contains only words already in the previous chunk."),
   ("Dòng 1: s và o (0 ≤ o < s ≤ 100). Dòng 2: văn bản, ít nhất một từ.", "Line 1: s and o (0 ≤ o < s ≤ 100). Line 2: the text, at least one word."),
   ("Mỗi đoạn một dòng: vị trí từ đầu tiên (từ 0), dấu hai chấm, rồi nội dung.", "One chunk per line: the position of its first word (from 0), a colon, then the text."),
   [("4 1\nyou can return goods within thirty days", "0: you can return goods\n3: goods within thirty days"), ("5 2\na b c", "0: a b c")], ["1 0\nx y", "3 2\na b c d e", "3 0\na b c d e f"],
   [("Bước nhảy giữa hai đoạn là s − o.", "The step between two chunks is s − o."),
    ("Dừng khi đoạn vừa in đã chạm tới từ cuối cùng.", "Stop once the chunk you just printed reaches the last word.")],
   lambda r: (lambda s: f"{s} {r.randint(0, s - 1)}\n{_tu(r, r.randint(1, 30), _KHO)}")(r.randint(1, 9)), '''
s, o = map(int, input().split())
words = input().split()
start = 0
while True:
    print(f"{start}:", *words[start:start + s])
    if start + s >= len(words):
        break
    start += s - o
''')

nc("lm_cha_con", "ai_rag_nc", 2, ("Tìm bằng đoạn con, đưa vào đoạn cha", "Search small chunks, return their parents"),
   ("Đoạn nhỏ thì tìm trúng hơn, đoạn lớn thì đủ ý để trả lời. Bộ tìm kiếm đã trả về các đoạn con kèm điểm. Điểm của một đoạn cha là điểm lớn nhất trong các đoạn con được tìm thấy của nó. Xét các đoạn cha theo điểm giảm dần (bằng nhau thì theo tên) và lấy từng đoạn nếu còn vừa ngân sách token; đoạn không vừa thì bỏ qua.",
    "Small chunks are easier to match, large ones carry enough context to answer. The search has returned child chunks with scores. A parent's score is the highest score among its children that were found. Go through the parents by falling score (ties: by name) and take each one that still fits in the token budget; skip those that do not."),
   ("Dòng 1: B p h (ngân sách, số đoạn cha, số đoạn con tìm thấy; p, h ≤ 50). Sau đó p dòng: tên cha và số token. Rồi h dòng: tên cha của đoạn con và điểm nguyên.", "Line 1: B p h (budget, number of parents, number of child hits; p, h ≤ 50). Then p lines: parent name and tokens. Then h lines: the parent of a child hit and its integer score."),
   ("Mỗi đoạn cha được lấy một dòng: tên, điểm, số đoạn con đã trúng. Dòng cuối: USED và số token.", "One line per chosen parent: name, score, number of child hits. Last line: USED and the tokens."),
   [("500 3 4\nrefund 300\nship 250\ntax 150\nship 70\nrefund 90\nrefund 40\ntax 60", "refund 90 2\ntax 60 1\nUSED 450")], ["10 1 1\nbig 50\nbig 9", "100 2 0\na 10\nb 20"],
   [("Gộp các đoạn con theo tên cha bằng một dict rồi mới xếp hạng.", "Group the child hits by parent name in a dict, then rank."),
    ("Nhờ gộp, một đoạn cha trúng nhiều lần vẫn chỉ vào prompt một lần.", "Because of the grouping, a parent hit several times enters the prompt only once.")],
   lambda r: (lambda p, h: f"{r.randint(100, 900)} {p} {h}\n" + "\n".join(f"p{i} {r.randint(20, 400)}" for i in range(p)) + "".join(f"\np{r.randrange(p)} {r.randint(1, 99)}" for _ in range(h)))(r.randint(1, 7), r.randint(0, 12)), '''
B, p, h = map(int, input().split())
size = {}
for _ in range(p):
    name, t = input().split()
    size[name] = int(t)
hits = {}
for _ in range(h):
    name, s = input().split()
    hits.setdefault(name, []).append(int(s))
used = 0
for name in sorted(hits, key=lambda x: (-max(hits[x]), x)):
    if used + size[name] <= B:
        used += size[name]
        print(name, max(hits[name]), len(hits[name]))
print("USED", used)
''')


def _ivf(r):
    c, n, q = r.randint(2, 4), r.randint(4, 14), r.randint(2, 5)
    d = [f"{r.randint(0, 40)} {r.randint(0, 40)}" for _ in range(c + n + q)]
    return f"{c} {n} {q} {r.randint(1, c)}\n" + "\n".join(d)


nc("lm_ivf", "ai_vector", 3, ("Chỉ mục IVF và recall", "An IVF index and its recall"),
   ("IVF chia các vectơ vào những cụm: mỗi vectơ thuộc cụm có tâm gần nó nhất. Khi tìm, chỉ mở nprobe cụm có tâm gần câu hỏi nhất rồi so với các vectơ trong đó. Hãy đo recall: bao nhiêu câu hỏi tìm được đúng vectơ gần nhất thật sự. Khoảng cách là bình phương khoảng cách Euclid; bằng nhau thì lấy số thứ tự nhỏ.",
    "IVF puts vectors into clusters: each vector belongs to the cluster with the nearest centre. A search opens only the nprobe clusters whose centres are nearest to the query and compares with the vectors inside. Measure the recall: how many queries find the true nearest vector. Distance is squared Euclidean; ties go to the smaller index."),
   ("Dòng 1: c n q nprobe (nprobe ≤ c ≤ 20, n ≤ 200, q ≤ 50). Tiếp theo c dòng tâm cụm, n dòng vectơ, q dòng câu hỏi, mỗi dòng hai số nguyên.", "Line 1: c n q nprobe (nprobe ≤ c ≤ 20, n ≤ 200, q ≤ 50). Then c lines of centres, n lines of vectors, q lines of queries, two integers each."),
   ("Mỗi câu hỏi một dòng: số thứ tự vectơ IVF tìm được (từ 0, hoặc -1 nếu các cụm mở ra đều rỗng), vectơ gần nhất thật, số vectơ đã so. Dòng cuối: recall dạng đúng/tổng.", "One line per query: the index IVF finds (from 0, or -1 if every opened cluster is empty), the true nearest index, and how many vectors were compared. Last line: recall as found/total."),
   [("2 3 2 1\n0 0\n10 0\n1 0\n4 0\n9 0\n6 0\n0 1", "2 1 1\n0 0 2\n1/2")], ["2 1 1 1\n0 0\n10 10\n1 1\n9 9", "2 3 1 2\n0 0\n10 0\n1 0\n4 0\n9 0\n6 0"],
   [("Viết một hàm trả về các số thứ tự xếp theo khoảng cách; dùng lại cho cả việc gán cụm và chọn cụm.", "Write one function that returns indices sorted by distance, and use it for both assigning and choosing clusters."),
    ("Câu hỏi nằm gần ranh giới hai cụm là chỗ nprobe = 1 hay trượt.", "Queries close to the border between two clusters are where nprobe = 1 tends to miss.")],
   _ivf, '''
c, n, q, probe = map(int, input().split())
read = lambda k: [tuple(map(int, input().split())) for _ in range(k)]
centres, vectors, queries = read(c), read(n), read(q)

def nearest(p, points, among):
    return sorted(among, key=lambda i: ((points[i][0] - p[0]) ** 2 + (points[i][1] - p[1]) ** 2, i))

cluster = [nearest(v, centres, range(c))[0] for v in vectors]
right = 0
for p in queries:
    opened = nearest(p, centres, range(c))[:probe]
    inside = [i for i in range(n) if cluster[i] in opened]
    found = nearest(p, vectors, inside)[0] if inside else -1
    true = nearest(p, vectors, range(n))[0]
    right += found == true
    print(found, true, len(inside))
print(f"{right}/{q}")
''')

nc("lm_bm25", "ai_lai", 3, ("Tự cài BM25", "Build BM25 yourself"),
   ("Chấm điểm từng tài liệu cho câu hỏi bằng BM25 với k1 = 1.2, b = 0.75. Với mỗi từ khác nhau trong câu hỏi: idf = ln(1 + (N − df + 0.5) / (df + 0.5)), và điểm cộng thêm idf · tf · (k1 + 1) / (tf + k1 · (1 − b + b · dài / dài trung bình)). So từ không phân biệt hoa thường.",
    "Score each document for the query with BM25, k1 = 1.2 and b = 0.75. For every distinct query word: idf = ln(1 + (N − df + 0.5) / (df + 0.5)), and the score grows by idf · tf · (k1 + 1) / (tf + k1 · (1 − b + b · length / average length)). Words are compared case-insensitively."),
   ("Dòng 1: N (1 ≤ N ≤ 50). Sau đó N dòng tài liệu, mỗi dòng ít nhất một từ. Dòng cuối: câu hỏi.", "Line 1: N (1 ≤ N ≤ 50). Then N documents, one per line, at least one word each. Last line: the query."),
   ("Các tài liệu có điểm lớn hơn 0: số thứ tự (từ 1) và điểm với 3 chữ số thập phân, điểm cao trước; bằng nhau sau khi làm tròn thì số nhỏ trước. Không có tài liệu nào thì in NONE.", "The documents with a score above 0: number (from 1) and score with 3 decimals, highest first; ties after rounding go to the smaller number. If there are none, print NONE."),
   [("3\nreset your password\nerror E42 on login\npassword rules and password reset steps\npassword reset", "1 1.075\n3 0.989"), ("2\na b\nc d\nx", "NONE")], ["1\nonly one doc\nONE", "2\na a a a\na b c d\na"],
   [("Tính df một lần cho mỗi từ: số tài liệu có chứa từ đó, không phải số lần xuất hiện.", "Compute df once per word: the number of documents that contain it, not the number of occurrences."),
    ("Mẫu số có tf, nên lặp một từ mười lần không làm điểm gấp mười.", "The denominator contains tf, so repeating a word ten times does not multiply the score by ten.")],
   lambda r: (lambda n: f"{n}\n" + "\n".join(_tu(r, r.randint(2, 12), _KHO) for _ in range(n)) + "\n" + _tu(r, r.randint(1, 4), _KHO))(r.randint(2, 8)), '''
import math

N = int(input())
docs = [input().lower().split() for _ in range(N)]
query = dict.fromkeys(input().lower().split())
average = sum(map(len, docs)) / N
df = {w: sum(w in d for d in docs) for w in query}
found = []
for i, d in enumerate(docs, 1):
    score = 0
    for w in query:
        tf = d.count(w)
        idf = math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5))
        score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(d) / average))
    if score > 0:
        found.append((-round(score * 1000), i))
for s, i in sorted(found):
    print(i, f"{-s / 1000:.3f}")
if not found:
    print("NONE")
''')

nc("lm_rrf", "ai_lai", 1, ("Trộn hai bảng xếp hạng bằng RRF", "Merge rankings with RRF"),
   ("BM25 và tìm theo vectơ cho hai thang điểm không so được với nhau. RRF chỉ dùng thứ hạng: mỗi danh sách cộng 1 / (60 + hạng) cho tài liệu, hạng tính từ 1. Trộn các danh sách rồi in k tài liệu đầu.",
    "BM25 and vector search give scores on scales that cannot be compared. RRF uses only ranks: every list adds 1 / (60 + rank) to a document, with ranks from 1. Merge the lists and print the top k documents."),
   ("Dòng 1: m và k (1 ≤ m ≤ 5). Sau đó m dòng, mỗi dòng là một danh sách tên tài liệu, tốt nhất đứng trước, không lặp trong một danh sách.", "Line 1: m and k (1 ≤ m ≤ 5). Then m lines, each a list of document names, best first, without repeats within a list."),
   ("Tối đa k dòng: tên và điểm với 6 chữ số thập phân, điểm cao trước; bằng nhau sau khi làm tròn thì theo tên.", "Up to k lines: name and score with 6 decimals, highest first; ties after rounding are ordered by name."),
   [("2 3\na b c\nb d a", "b 0.032522\na 0.032266\nd 0.016129")], ["1 5\nx", "2 2\na b\nb a", "3 4\na b c d\nd c b a\nc"],
   [("Tài liệu chỉ có trong một danh sách vẫn được tính, danh sách kia cộng 0.", "A document found in only one list still counts; the other list adds 0."),
    ("Dùng dict cộng dồn điểm qua từng danh sách.", "Accumulate scores in a dict, list by list.")],
   lambda r: (lambda m: f"{m} {r.randint(1, 6)}\n" + "\n".join(" ".join(r.sample("abcdefgh", r.randint(1, 7))) for _ in range(m)))(r.randint(1, 4)), '''
m, k = map(int, input().split())
score = {}
for _ in range(m):
    for rank, doc in enumerate(input().split(), 1):
        score[doc] = score.get(doc, 0) + 1 / (60 + rank)
for doc in sorted(score, key=lambda d: (-round(score[d], 6), d))[:k]:
    print(doc, f"{score[doc]:.6f}")
''')

# ==============================================================================
# CÔNG CỤ, MCP, TÁC TỬ
# ==============================================================================


def _tham_so(r):
    truong = ["city string yes", "days int yes", "unit enum:c,f no", "detail bool no", "limit int no"]
    ds = r.sample(truong, r.randint(1, 5))
    goi = []
    for _ in range(r.randint(1, 4)):
        g = []
        for t in ds:
            if r.random() < 0.8:
                g.append(t.split()[0] + "=" + r.choice({"city": ["Hanoi", "Hue"], "days": ["3", "-2", "three", "2.5"], "unit": ["c", "f", "k"], "detail": ["true", "false", "True"], "limit": ["10", "ten"]}[t.split()[0]]))
        if r.random() < 0.3:
            g.append("extra=1")
        goi.append(" ".join(g) or "-")
    return f"{len(ds)} {len(goi)}\n" + "\n".join(ds + goi)


nc("lm_tham_so", "ai_cong_cu", 2, ("Kiểm tra tham số trước khi chạy công cụ", "Validate tool arguments before running the tool"),
   ("Mô hình sinh ra tham số, nên phải kiểm tra như dữ liệu người dùng gõ vào. Schema cho biết mỗi trường có kiểu gì và có bắt buộc không: string nhận mọi giá trị; int là số nguyên có thể có dấu trừ; bool chỉ là true hoặc false; enum:a,b chỉ nhận một trong các giá trị liệt kê. Trường không có trong schema cũng là lỗi. Lỗi phải nói rõ để mô hình tự sửa.",
    "The model generates the arguments, so check them like anything a user types. The schema gives each field a type and says whether it is required: string accepts anything; int is a whole number with an optional minus sign; bool is only true or false; enum:a,b accepts only the listed values. Fields that are not in the schema are errors too. Errors must be clear enough for the model to fix its call."),
   ("Dòng 1: f và c (số trường, số lần gọi). Sau đó f dòng: tên, kiểu, bắt buộc (yes/no). Rồi c dòng: các cặp ten=giá trị cách nhau dấu cách, hoặc dấu - nếu không có tham số.", "Line 1: f and c (fields, calls). Then f lines: name, type, required (yes/no). Then c lines: name=value pairs separated by spaces, or - for no arguments."),
   ("Mỗi lần gọi một dòng: OK, hoặc các lỗi cách nhau dấu phẩy và dấu cách. Trước hết theo thứ tự schema: missing TÊN hoặc bad TÊN; sau đó unknown TÊN theo thứ tự trong lời gọi.", "One line per call: OK, or the errors separated by a comma and a space. First in schema order: missing NAME or bad NAME; then unknown NAME in the order of the call."),
   [("3 3\ncity string yes\ndays int yes\nunit enum:c,f no\ncity=Hue days=3 unit=c\ndays=three unit=k lang=vi\n-", "OK\nmissing city, bad days, bad unit, unknown lang\nmissing city, missing days")],
   ["1 2\nflag bool no\nflag=True\n-", "1 3\nn int yes\nn=-5\nn=-\nn=5.0"],
   [("Trường không bắt buộc mà vắng mặt thì không có lỗi; có mặt mà sai kiểu thì vẫn là lỗi.", "An optional field that is absent is fine; one that is present with the wrong type is still an error."),
    ("Gom tất cả lỗi rồi báo một lần, mô hình sửa được trong một lượt.", "Collect every error and report them together, so the model can fix everything in one turn.")],
   _tham_so, '''
import re

f, c = map(int, input().split())
schema = [input().split() for _ in range(f)]

def fits(kind, v):
    if kind == "int":
        return re.fullmatch(r"-?[0-9]+", v) is not None
    if kind == "bool":
        return v in ("true", "false")
    if kind.startswith("enum:"):
        return v in kind[5:].split(",")
    return True

for _ in range(c):
    line = input()
    args = {} if line == "-" else dict(x.split("=", 1) for x in line.split())
    errors = []
    for name, kind, required in schema:
        if name not in args:
            if required == "yes":
                errors.append(f"missing {name}")
        elif not fits(kind, args[name]):
            errors.append(f"bad {name}")
    known = {name for name, _, _ in schema}
    errors += [f"unknown {name}" for name in args if name not in known]
    print(", ".join(errors) or "OK")
''')

nc("lm_thu_lai", "ai_cong_cu", 2, ("Thử lại khi API chập chờn", "Retry a flaky API"),
   ("Gọi một API tối đa m lần. Mã 200 là xong. Mã 429 và từ 500 đến 599 là lỗi tạm thời: chờ rồi gọi lại. Mọi mã khác là lỗi của mình: dừng ngay, gọi lại cũng vô ích. Sau lần hỏng thứ i chờ min(cap, base · 2^{i−1}) mili giây; nếu máy chủ gửi Retry-After dài hơn thì chờ theo máy chủ. Không chờ sau lần gọi cuối.",
    "Call an API at most m times. 200 means done. 429 and 500 to 599 are temporary: wait and call again. Any other code is our own mistake: stop at once, retrying is pointless. After failure number i wait min(cap, base · 2^{i−1}) milliseconds; if the server sends a longer Retry-After, wait that long instead. Do not wait after the last call."),
   ("Dòng 1: m base cap. Dòng 2: các trả lời của API theo thứ tự, dạng mã hoặc mã:retry_after (mili giây). Có ít nhất m trả lời.", "Line 1: m base cap. Line 2: the API's replies in order, each a code or code:retry_after (milliseconds). There are at least m replies."),
   ("Mỗi lần chờ một dòng: WAIT và số mili giây. Dòng cuối: OK, FAIL kèm mã (lỗi của mình) hoặc GIVEUP kèm mã (hết lượt), rồi số lần gọi và tổng thời gian chờ.", "One line per wait: WAIT and the milliseconds. Last line: OK, FAIL with the code (our mistake) or GIVEUP with the code (out of attempts), then the number of calls and the total wait."),
   [("4 100 1000\n503 429:700 200 200", "WAIT 100\nWAIT 700\nOK 3 800"), ("3 100 1000\n400 200 200", "FAIL 400 1 0"), ("2 100 1000\n500 500", "WAIT 100\nGIVEUP 500 2 100")],
   ["1 100 100\n200", "6 100 300\n500 502 503 504 529 500", "3 100 1000\n429:50 429:60 429"],
   [("Hệ thống thật còn cộng thêm một lượng ngẫu nhiên (jitter) để các máy khách không cùng gọi lại một lúc; bài này bỏ qua để máy chấm so được.", "Real systems also add a random amount (jitter) so clients do not all retry at the same moment; it is left out here so the result can be checked."),
    ("Kiểm tra theo thứ tự: 200, lỗi không thử lại được, hết lượt, rồi mới chờ.", "Check in this order: 200, an error that cannot be retried, out of attempts, and only then wait.")],
   lambda r: (lambda m: f"{m} {r.choice([50, 100, 200])} {r.choice([300, 1000, 5000])}\n" + " ".join(r.choice(["500", "503", "429", "429:900", "529", "429:50", "200", "400", "408"]) if r.random() < 0.5 else r.choice(["503", "500"]) for _ in range(m)))(r.randint(1, 7)), '''
m, base, cap = map(int, input().split())
total = 0
for i, reply in enumerate(input().split()[:m], 1):
    code, _, after = reply.partition(":")
    if code == "200":
        print("OK", i, total)
        break
    if code != "429" and not 500 <= int(code) <= 599:
        print("FAIL", code, i, total)
        break
    if i == m:
        print("GIVEUP", code, i, total)
        break
    wait = max(min(cap, base * 2 ** (i - 1)), int(after or 0))
    total += wait
    print("WAIT", wait)
''')

nc("lm_mcp", "ai_mcp", 2, ("Máy chủ MCP trả lời đúng loại lỗi", "An MCP server that returns the right kind of error"),
   ("Viết phần xử lý của một máy chủ MCP có một công cụ stock_lookup, nhận một mã hàng. Các yêu cầu đã được rút gọn từ JSON-RPC thành một dòng: id, phương thức, rồi tham số. Lời gọi có id là dấu - là thông báo (notification): không bao giờ được trả lời. Phương thức lạ là lỗi giao thức -32601, tên công cụ lạ là lỗi giao thức -32602. Công cụ chạy mà không tìm thấy hàng thì vẫn là kết quả, với isError bằng true, để mô hình đọc và tự sửa.",
    "Write the handler of an MCP server with one tool, stock_lookup, which takes a product code. Requests have been shortened from JSON-RPC to one line: id, method, then parameters. A call whose id is - is a notification and must never be answered. An unknown method is protocol error -32601, an unknown tool name is protocol error -32602. A tool that runs but finds no product still returns a result, with isError set to true, so the model can read it and adjust."),
   ("Dòng 1: s và r (số mặt hàng, số yêu cầu). Sau đó s dòng: mã hàng và số lượng. Rồi r dòng yêu cầu. Phương thức hợp lệ: tools/list, và tools/call theo sau là tên công cụ và mã hàng.", "Line 1: s and r (products, requests). Then s lines: product code and quantity. Then r request lines. Valid methods: tools/list, and tools/call followed by the tool name and a product code."),
   ("Mỗi trả lời một dòng: id error MÃ; hoặc id result stock_lookup cho tools/list; hoặc id result isError=false SỐ units; hoặc id result isError=true unknown product MÃ. Nếu không phải trả lời gì thì in SILENT.", "One line per reply: id error CODE; or id result stock_lookup for tools/list; or id result isError=false N units; or id result isError=true unknown product CODE. If there is nothing to answer at all, print SILENT."),
   [("1 6\nA1 14\n1 tools/list\n2 tools/call stock_lookup A1\n3 tools/call stock_lookup Z9\n4 tools/call delete_all A1\n5 tools/run\n- notifications/cancelled 3", "1 result stock_lookup\n2 result isError=false 14 units\n3 result isError=true unknown product Z9\n4 error -32602\n5 error -32601")],
   ["1 1\nA1 1\n- tools/list", "1 2\nB 0\n7 tools/call stock_lookup B\n- tools/call stock_lookup B"],
   [("Xét id trước: không có id thì bỏ qua, dù phương thức có hợp lệ hay không.", "Look at the id first: without one, ignore the message whether or not the method is valid."),
    ("Số lượng 0 vẫn là hàng có trong kho dữ liệu, đừng nhầm với hàng không tồn tại.", "A quantity of 0 is still a known product; do not confuse it with one that does not exist.")],
   lambda r: (lambda n: f"2 {n}\nA1 {r.randint(0, 50)}\nB2 {r.randint(0, 50)}\n" + "\n".join(f"{r.choice([i, i, i, '-'])} " + r.choice(["tools/list", "tools/call stock_lookup A1", "tools/call stock_lookup B2", "tools/call stock_lookup C3", "tools/call other A1", "resources/none", "tools/call stock_lookup A1"]) for i in range(1, n + 1)))(r.randint(2, 8)), '''
s, r = map(int, input().split())
stock = dict(input().split() for _ in range(s))
silent = True
for _ in range(r):
    ident, method, *params = input().split()
    if ident == "-":
        continue
    silent = False
    if method == "tools/list":
        reply = "result stock_lookup"
    elif method != "tools/call":
        reply = "error -32601"
    elif params[0] != "stock_lookup":
        reply = "error -32602"
    elif params[1] in stock:
        reply = f"result isError=false {stock[params[1]]} units"
    else:
        reply = f"result isError=true unknown product {params[1]}"
    print(ident, reply)
if silent:
    print("SILENT")
''')

nc("lm_vong_lap", "ai_tac_tu", 2, ("Phanh cho vòng lặp tác tử", "Brakes for an agent loop"),
   ("Tác tử lặp: chọn hành động, chạy, đọc kết quả. Vòng lặp cần phanh. Sau mỗi bước, xét theo thứ tự: hành động là finish thì dừng với DONE; tổng token vượt ngân sách B thì BUDGET; cùng hành động, tham số và kết quả đã xuất hiện 3 lần (kể cả bước này, không cần liền nhau) thì LOOP; đã đủ m bước thì STEPS.",
    "An agent repeats: choose an action, run it, read the result. The loop needs brakes. After each step check in this order: the action is finish, stop with DONE; total tokens exceed the budget B, BUDGET; the same action, argument and result have now occurred 3 times (this step included, not necessarily in a row), LOOP; m steps have been taken, STEPS."),
   ("Dòng 1: m B n. Sau đó n dòng (n ≥ m), mỗi dòng: hành động, tham số, kết quả, số token.", "Line 1: m B n. Then n lines (n ≥ m), each: action, argument, result, tokens."),
   ("Lý do dừng, số bước đã chạy, tổng token.", "The reason for stopping, the steps taken and the total tokens."),
   [("5 1000 5\nsearch vpn none 100\nsearch vpn none 100\nread kb1 ok 100\nsearch vpn none 100\nfinish - - 10", "LOOP 4 400"), ("3 1000 3\nsearch a ok 10\nread b ok 10\nfinish - - 10", "DONE 3 30")],
   ["2 50 2\na x y 60\nb x y 1", "2 500 2\na x 1 5\na x 2 5", "3 500 4\npoll j wait 1\npoll j run 1\npoll j ok 1\nfinish - - 1"],
   [("Đếm theo bộ ba (hành động, tham số, kết quả). Hỏi trạng thái một việc ba lần mà kết quả đổi thì không phải là lặp vô ích.", "Count the triple (action, argument, result). Polling a job three times with changing results is not a useless loop."),
    ("Thứ tự xét quyết định đáp án khi nhiều phanh cùng kích hoạt.", "The order of the checks decides the answer when several brakes trigger at once.")],
   lambda r: (lambda m: f"{m} {r.choice([150, 400, 2000])} {m}\n" + "\n".join("finish - - 5" if r.random() < 0.08 else f"{r.choice(['search', 'read'])} {r.choice('ab')} {r.choice(['none', 'ok'])} {r.randint(5, 60)}" for _ in range(m)))(r.randint(2, 12)), '''
from collections import Counter

m, B, n = map(int, input().split())
seen, total = Counter(), 0
for step in range(1, n + 1):
    *what, tokens = input().split()
    total += int(tokens)
    seen[tuple(what)] += 1
    if what[0] == "finish":
        why = "DONE"
    elif total > B:
        why = "BUDGET"
    elif seen[tuple(what)] == 3:
        why = "LOOP"
    elif step == m:
        why = "STEPS"
    else:
        continue
    print(why, step, total)
    break
''')

nc("lm_ky_uc", "ai_bo_nho", 2, ("Chọn ký ức đáng nhớ lại", "Choose which memories to recall"),
   ("Tác tử có nhiều ký ức, prompt chỉ chứa được vài cái. Điểm của một ký ức là tổng của ba phần: độ mới 0.995^h với h là số giờ từ lần dùng gần nhất; độ quan trọng chia 10; và độ liên quan, là số từ khác nhau chung với câu hỏi chia cho số từ khác nhau của câu hỏi.",
    "An agent has many memories and the prompt has room for a few. A memory's score is the sum of three parts: recency 0.995^h where h is the hours since it was last used; importance divided by 10; and relevance, the number of distinct words shared with the query divided by the number of distinct query words."),
   ("Dòng 1: n và k. Dòng 2: câu hỏi. Sau đó n dòng: số giờ h, độ quan trọng (1 đến 10), rồi nội dung. Mọi từ là chữ thường.", "Line 1: n and k. Line 2: the query. Then n lines: hours h, importance (1 to 10), then the text. All words are lowercase."),
   ("k dòng: điểm với 3 chữ số thập phân và nội dung, điểm cao trước; bằng nhau sau khi làm tròn thì ký ức đứng trước trong input.", "k lines: the score with 3 decimals and the text, highest first; ties after rounding go to the memory listed first."),
   [("3 2\nallergy to peanuts\n1000 9 user has a peanuts allergy\n1 2 user said hello\n0 1 weather is nice", "1.573 user has a peanuts allergy\n1.195 user said hello")], ["1 1\na\n0 10 a", "2 2\nx y\n24 5 x\n24 5 y"],
   [("0.995^1000 ≈ 0.007: ký ức cũ gần như mất hết điểm mới, nhưng vẫn được gọi lại nếu quan trọng và liên quan.", "0.995^1000 ≈ 0.007: an old memory loses nearly all its recency, yet is still recalled if it is important and relevant."),
    ("Dùng set cho các từ để từ lặp lại không được tính hai lần.", "Use sets of words so that repeated words do not count twice.")],
   lambda r: (lambda n: f"{n} {r.randint(1, n)}\n{_tu(r, r.randint(1, 4), _KHO)}\n" + "\n".join(f"{r.randint(0, 900)} {r.randint(1, 10)} {_tu(r, r.randint(2, 6), _KHO)}" for _ in range(n)))(r.randint(2, 8)), '''
n, k = map(int, input().split())
query = set(input().split())
found = []
for i in range(n):
    h, importance, *words = input().split()
    score = 0.995 ** int(h) + int(importance) / 10 + len(query & set(words)) / len(query)
    found.append((-round(score * 1000), i, " ".join(words)))
for s, _, text in sorted(found)[:k]:
    print(f"{-s / 1000:.3f}", text)
''')


def _viec(r):
    n = r.randint(2, 8)
    ds = [f"t{i} {r.randint(1, 20)} " + (",".join(f"t{j}" for j in sorted(r.sample(range(i), r.randint(0, min(i, 2))))) or "-") for i in range(n)]
    if r.random() < 0.2:
        ds[0] = f"t0 3 t{n - 1}"
        ds[-1] = f"t{n - 1} 2 t0"
    r.shuffle(ds)
    return f"{n}\n" + "\n".join(ds)


nc("lm_dieu_phoi", "ai_nhieu_tac_tu", 2, ("Supervisor chia việc cho tác tử con", "A supervisor hands out work"),
   ("Supervisor chia một yêu cầu thành các việc; mỗi việc giao cho một tác tử con và có thể phải chờ kết quả của việc khác. Có bao nhiêu tác tử cũng được, việc nào đủ điều kiện thì chạy ngay. Tính thời gian hoàn thành và so với một tác tử làm lần lượt. Nếu các việc chờ nhau thành vòng thì kế hoạch hỏng.",
    "A supervisor splits a request into tasks; each goes to a sub-agent and may have to wait for the results of others. There are as many agents as needed and a task starts as soon as it can. Work out the finishing time and compare it with one agent doing everything in turn. If tasks wait for each other in a cycle, the plan is broken."),
   ("Dòng 1: n (1 ≤ n ≤ 100). Sau đó n dòng: tên việc, thời gian, các việc phải chờ cách nhau dấu phẩy hoặc dấu -.", "Line 1: n (1 ≤ n ≤ 100). Then n lines: task name, duration, and the tasks it waits for separated by commas, or -."),
   ("CYCLE nếu có vòng. Ngược lại: thời gian khi chạy song song, thời gian khi làm lần lượt, rồi số việc chạy cùng lúc nhiều nhất.", "CYCLE if there is one. Otherwise: the time when running in parallel, the time when done in turn, and the largest number of tasks running at once."),
   [("4\nplan 2 -\nweb 10 plan\ndocs 6 plan\nwrite 4 web,docs", "16 22 2"), ("2\na 1 b\nb 1 a", "CYCLE")], ["1\nonly 5 -", "3\na 3 -\nb 3 -\nc 3 -"],
   [("Thời điểm bắt đầu của một việc là lúc việc cuối cùng nó chờ kết thúc.", "A task starts when the last of the tasks it waits for has finished."),
    ("Lặp: tính cho mọi việc đã đủ điều kiện; một lượt không tính thêm được việc nào mà vẫn còn việc thì có vòng.", "Repeat: compute every task that is ready; if a pass adds nothing while tasks remain, there is a cycle.")],
   _viec, '''
n = int(input())
tasks = {}
for _ in range(n):
    name, t, wait = input().split()
    tasks[name] = int(t), [] if wait == "-" else wait.split(",")
start, end = {}, {}
while len(end) < n:
    ready = [x for x in tasks if x not in end and all(w in end for w in tasks[x][1])]
    if not ready:
        break
    for x in ready:
        start[x] = max((end[w] for w in tasks[x][1]), default=0)
        end[x] = start[x] + tasks[x][0]
if len(end) < n:
    print("CYCLE")
else:
    busy = max(sum(start[y] <= start[x] < end[y] for y in tasks) for x in tasks)
    print(max(end.values()), sum(t for t, _ in tasks.values()), busy)
''')


def _sua_tep(r):
    dong_ = [_tu(r, r.randint(2, 4), ["x", "y", "= 1", "= 2", "print", "total", "+= y"]) for _ in range(r.randint(2, 5))]
    sua = []
    for _ in range(r.randint(1, 4)):
        cu = r.choice(dong_) if r.random() < 0.6 else r.choice(["x", "print", "total", "zzz", "= 1"])
        sua.append(f"{cu} => {r.choice(['z = 3', 'return x', 'print', 'y', ''])}".rstrip(" ") if r.random() < 0.9 else f"{cu} => {cu}")
    return f"{len(dong_)} {len(sua)}\n" + "\n".join(dong_ + sua)


nc("lm_sua_tep", "ai_tac_tu_ma", 2, ("Công cụ sửa tệp an toàn cho tác tử viết mã", "A safe file-edit tool for a coding agent"),
   ("Tác tử viết mã sửa tệp bằng cách nêu đoạn cũ và đoạn mới. Đoạn cũ phải xuất hiện đúng một lần trong cả tệp (đếm các lần không chồng lên nhau); nếu không, sửa đó không được áp dụng và công cụ báo số lần tìm thấy để mô hình nêu đoạn dài hơn. Các sửa được xử lý lần lượt trên kết quả của sửa trước.",
    "A coding agent edits a file by giving the old text and the new text. The old text must occur exactly once in the whole file (counting occurrences that do not overlap); otherwise that edit is not applied and the tool reports how many were found, so the model can give a longer snippet. Edits are handled in order, each on the result of the previous one."),
   ("Dòng 1: n và e. Sau đó n dòng của tệp. Rồi e dòng sửa dạng cũ => mới; phần mới có thể rỗng (khi đó dòng kết thúc bằng =>). Đoạn cũ không rỗng và nằm trong một dòng.", "Line 1: n and e. Then the n lines of the file. Then e edits in the form old => new; the new part may be empty (the line then ends with =>). The old text is not empty and lies within one line."),
   ("Mỗi sửa một dòng: OK hoặc ERROR k matches. Sau đó là một dòng --- và nội dung tệp.", "One line per edit: OK or ERROR k matches. Then a line --- and the file."),
   [("3 3\nx = 1\ny = 1\nprint(x)\n= 1 => = 2\ny = 1 => y = 2\nlog(x) => pass", "ERROR 2 matches\nOK\nERROR 0 matches\n---\nx = 1\ny = 2\nprint(x)")], ["1 2\na b\na => c\nc b => done", "1 1\naaa\naa => b"],
   [("Thay bừa chỗ đầu tiên là lỗi khó thấy nhất: chương trình vẫn chạy nhưng sai chỗ.", "Blindly replacing the first match is the hardest bug to see: the program still runs, but the wrong place changed."),
    ("Nối các dòng bằng ký tự xuống dòng rồi dùng count và replace.", "Join the lines with newlines, then use count and replace.")],
   _sua_tep, '''
n, e = map(int, input().split())
text = "\\n".join(input() for _ in range(n))
for _ in range(e):
    old, new = input().split(" =>", 1)
    k = text.count(old)
    if k == 1:
        text = text.replace(old, new[1:])
        print("OK")
    else:
        print(f"ERROR {k} matches")
print("---")
print(text)
''')

# ==============================================================================
# HUẤN LUYỆN VÀ NÉN
# ==============================================================================
nc("lm_lora", "ai_tinh_chinh", 1, ("LoRA huấn luyện bao nhiêu tham số", "How many parameters LoRA trains"),
   ("LoRA giữ nguyên ma trận W cỡ ra × vào và học thêm hai ma trận nhỏ: A cỡ r × vào và B cỡ ra × r. Tính số tham số phải học so với fine-tuning toàn phần của chính các ma trận đó, và bộ nhớ cho trọng số gốc: 2 byte mỗi tham số với FP16, 0.5 byte với 4 bit (QLoRA).",
    "LoRA freezes the matrix W of size out × in and learns two small ones: A of size r × in and B of size out × r. Work out how many parameters are trained compared with full fine-tuning of the same matrices, and the memory for the base weights: 2 bytes per parameter in FP16, 0.5 bytes in 4 bits (QLoRA)."),
   ("Dòng 1: L, r và m (số lớp giống nhau, hạng, số ma trận mỗi lớp). Sau đó m dòng: vào và ra.", "Line 1: L, r and m (identical layers, rank, matrices per layer). Then m lines: in and out."),
   ("Dòng 1: số tham số LoRA, số tham số gốc, tỉ lệ phần trăm với 3 chữ số thập phân. Dòng 2: bộ nhớ FP16 và 4 bit theo MiB, làm tròn lên.", "Line 1: LoRA parameters, base parameters, and the percentage with 3 decimals. Line 2: FP16 and 4-bit memory in MiB, rounded up."),
   [("32 8 2\n4096 4096\n4096 1024", "3407872 671088640 0.508\n1280 320")], ["1 1 1\n1 1", "2 64 1\n128 32"],
   [("Mỗi ma trận thêm r × (vào + ra) tham số.", "Each matrix adds r × (in + out) parameters."),
    ("1 MiB = 1048576 byte. Làm tròn lên bằng số nguyên: (x + m − 1) // m.", "1 MiB = 1048576 bytes. Round up with integers: (x + m − 1) // m.")],
   lambda r: (lambda m: f"{r.choice([1, 12, 28, 32, 48])} {r.choice([4, 8, 16, 32, 64])} {m}\n" + "\n".join(f"{r.choice([768, 2048, 4096, 5120])} {r.choice([768, 1024, 4096, 11008])}" for _ in range(m)))(r.randint(1, 5)), '''
L, r, m = map(int, input().split())
lora = base = 0
for _ in range(m):
    a, b = map(int, input().split())
    lora += L * r * (a + b)
    base += L * a * b
print(lora, base, f"{100 * lora / base:.3f}")
MiB = 1 << 20
print((2 * base + MiB - 1) // MiB, (base + 2 * MiB - 1) // (2 * MiB))
''')

nc("lm_dpo", "ai_can_chinh", 2, ("Tính loss của DPO", "Compute the DPO loss"),
   ("Mỗi cặp có một câu trả lời được chọn và một câu bị loại. Cho log xác suất của cả hai câu theo mô hình đang học và theo mô hình tham chiếu. Biên h = β · [(chọn học − chọn chuẩn) − (loại học − loại chuẩn)], loss của cặp là −ln(sigmoid(h)). Cặp được coi là đúng khi h > 0.",
    "Every pair has a chosen and a rejected answer. You get the log-probability of both under the model being trained and under the reference model. The margin is h = β · [(chosen policy − chosen reference) − (rejected policy − rejected reference)], and the pair's loss is −ln(sigmoid(h)). A pair counts as right when h > 0."),
   ("Dòng 1: n và β. Sau đó n dòng, bốn số nguyên: chọn học, chọn chuẩn, loại học, loại chuẩn.", "Line 1: n and β. Then n lines of four integers: chosen policy, chosen reference, rejected policy, rejected reference."),
   ("Loss trung bình với 4 chữ số thập phân và số cặp đúng dạng đúng/tổng.", "The mean loss with 4 decimals and the right pairs as right/total."),
   [("1 0.1\n-20 -20 -30 -30", "0.6931 0/1"), ("2 0.1\n-10 -20 -30 -30\n-20 -20 -20 -30", "0.8133 1/2")], ["1 1\n-1 -900 -900 -1", "1 0.5\n-900 -1 -1 -900"],
   [("Khi mô hình đang học còn y hệt mô hình tham chiếu, h = 0 và loss = ln 2 ≈ 0.6931.", "While the policy still equals the reference, h = 0 and the loss is ln 2 ≈ 0.6931."),
    ("−ln(sigmoid(h)) = ln(1 + e^{−h}). Với h rất âm hãy dùng −h + ln(1 + e^{h}) để không tràn số.", "−ln(sigmoid(h)) = ln(1 + e^{−h}). For very negative h use −h + ln(1 + e^{h}) so nothing overflows.")],
   lambda r: (lambda n: f"{n} {r.choice([0.1, 0.2, 0.5, 1])}\n" + "\n".join(" ".join(str(-r.randint(5, 90)) for _ in range(4)) for _ in range(n)))(r.randint(1, 8)), '''
import math

n, beta = input().split()
n, beta = int(n), float(beta)
loss = right = 0
for _ in range(n):
    cp, cr, rp, rr = map(int, input().split())
    d = (cp - cr) - (rp - rr)
    h = beta * d
    loss += max(-h, 0) + math.log1p(math.exp(-abs(h)))
    right += d > 0
print(f"{loss / n:.4f}", f"{right}/{n}")
''')

nc("lm_grpo", "ai_can_chinh", 2, ("Điểm lợi thế trong GRPO", "Advantages in GRPO"),
   ("GRPO không cần mô hình ước lượng giá trị: với mỗi câu hỏi, nó sinh một nhóm câu trả lời, chấm từng câu rồi so với chính nhóm đó. Lợi thế = (điểm − trung bình nhóm) / độ lệch chuẩn của nhóm (chia cho số phần tử n). Nhóm mà mọi câu cùng điểm thì lợi thế bằng 0: không học được gì từ nó.",
    "GRPO needs no value model: for each question it generates a group of answers, scores each one and compares it with its own group. Advantage = (score − group mean) / group standard deviation (dividing by the n elements). If every answer in a group has the same score, the advantages are 0: there is nothing to learn from it."),
   ("Dòng 1: số nhóm g. Sau đó g dòng, mỗi dòng các điểm nguyên của một nhóm.", "Line 1: the number of groups g. Then g lines, each with the integer scores of one group."),
   ("Mỗi nhóm một dòng: các lợi thế với 3 chữ số thập phân; số 0 in là 0.000. Dòng cuối: số nhóm có ích (độ lệch chuẩn khác 0).", "One line per group: the advantages with 3 decimals; zero is printed as 0.000. Last line: the number of useful groups (standard deviation not zero)."),
   [("2\n1 0 0 1\n1 1 1", "1.000 -1.000 -1.000 1.000\n0.000 0.000 0.000\n1")], ["1\n5", "1\n0 0 0 4", "2\n1 2 3\n-1 0 1"],
   [("Câu hỏi quá dễ hoặc quá khó cho cả nhóm cùng điểm, nên tốn máy mà không dạy được gì.", "Questions that are far too easy or hard give the whole group one score, so they cost compute and teach nothing."),
    ("Phương sai là trung bình của bình phương độ lệch; lấy căn ra độ lệch chuẩn.", "The variance is the mean of the squared deviations; its square root is the standard deviation.")],
   lambda r: (lambda g: f"{g}\n" + "\n".join(" ".join(str(r.choice([0, 0, 1, 1, 2, 5])) for _ in range(r.randint(1, 6))) for _ in range(g)))(r.randint(1, 5)), '''
import math

useful = 0
for _ in range(int(input())):
    x = list(map(int, input().split()))
    n, total = len(x), sum(x)
    var = n * sum(v * v for v in x) - total * total
    useful += var > 0
    print(*(f"{(n * v - total) / math.sqrt(var):.3f}" if var and n * v != total else "0.000" for v in x))
print(useful)
''')


def _loc(r):
    cau = [_tu(r, r.randint(3, 6), _KHO[:9]) for _ in range(r.randint(2, 4))]
    ds = [r.choice(cau) + r.choice(["", " " + r.choice(_KHO)]) if r.random() < 0.5 else _tu(r, r.randint(3, 6), _KHO) for _ in range(r.randint(2, 8))]
    return f"{len(cau)} {len(ds)} {r.choice([50, 60, 80, 100])}\n" + "\n".join(cau + ds)


nc("lm_loc_du_lieu", "ai_chung_cat", 2, ("Lọc dữ liệu tổng hợp", "Filter synthetic data"),
   ("Mô hình lớn sinh ra dữ liệu để dạy mô hình nhỏ. Trước khi dùng phải lọc: bỏ mẫu quá giống bộ kiểm tra (nếu không điểm thi sẽ giả) và bỏ mẫu quá giống một mẫu đã giữ. Độ giống là Jaccard trên tập từ, không phân biệt hoa thường: số từ chung chia số từ của hợp. Quá giống là từ p phần trăm trở lên.",
    "A large model generates data to teach a small one. Filter it first: drop samples too similar to the test set (otherwise the test score is fake) and samples too similar to one already kept. Similarity is Jaccard on word sets, case-insensitive: shared words divided by the words in the union. Too similar means p percent or more."),
   ("Dòng 1: t n p (số câu kiểm tra, số mẫu, ngưỡng phần trăm). Sau đó t câu kiểm tra, rồi n mẫu, mỗi câu một dòng.", "Line 1: t n p (test sentences, samples, threshold in percent). Then t test sentences and n samples, one per line."),
   ("Mỗi mẫu một dòng: LEAK và số của câu kiểm tra đầu tiên quá giống; hoặc DUP và số của mẫu đã giữ đầu tiên quá giống; hoặc KEEP. Đánh số từ 1. Dòng cuối: số mẫu giữ lại.", "One line per sample: LEAK and the number of the first test sentence that is too similar; or DUP and the number of the first kept sample that is too similar; or KEEP. Count from 1. Last line: the number kept."),
   [("1 4 60\nhow do i reset my password\nHow do I reset my email password\nwhere is my order\nwhere is my order now\nis shipping free", "LEAK 1\nKEEP\nDUP 2\nKEEP\n2")], ["1 1 100\na b\nb a", "1 2 1\nx\na\na"],
   [("So sánh bằng số nguyên: 100 × chung ≥ p × hợp.", "Compare with integers: 100 × shared ≥ p × union."),
    ("Xét rò rỉ trước, trùng lặp sau. Chỉ so với mẫu đã giữ, không so với mẫu đã bỏ.", "Check leaks first, duplicates second. Compare only with kept samples, not dropped ones.")],
   _loc, '''
t, n, p = map(int, input().split())
read = lambda k: [set(input().lower().split()) for _ in range(k)]
tests, samples = read(t), read(n)
close = lambda a, b: 100 * len(a & b) >= p * len(a | b)
kept = []
for i, s in enumerate(samples):
    leak = next((j for j, x in enumerate(tests) if close(s, x)), None)
    dup = next((j for j in kept if close(s, samples[j])), None)
    if leak is not None:
        print("LEAK", leak + 1)
    elif dup is not None:
        print("DUP", dup + 1)
    else:
        print("KEEP")
        kept.append(i)
print(len(kept))
''')


def _moe(r):
    n, e = r.randint(3, 10), r.randint(2, 5)
    return f"{n} {e} {r.randint(1, e)} {r.randint(1, 6)}\n" + "\n".join(" ".join(str(r.randint(-9, 9)) for _ in range(e)) for _ in range(n))


nc("lm_moe", "ai_moe", 3, ("Bộ định tuyến của Mixture of Experts", "The router of a Mixture of Experts"),
   ("Mỗi token được gửi tới k chuyên gia có điểm cao nhất (bằng nhau thì chuyên gia số nhỏ). Mỗi chuyên gia chỉ nhận tối đa C lượt trong một lô; đến lượt vượt quá thì lượt đó bị bỏ, token đi qua nhờ đường tắt. Xử lý token theo thứ tự, và với mỗi token xét chuyên gia điểm cao trước.",
    "Each token is sent to the k experts with the highest scores (ties: smaller expert number). An expert accepts at most C assignments per batch; any beyond that are dropped and the token passes through the residual path. Handle tokens in order and, for each token, its best-scoring expert first."),
   ("Dòng 1: n e k C (số token, số chuyên gia, k ≤ e, sức chứa C). Sau đó n dòng, mỗi dòng e điểm nguyên.", "Line 1: n e k C (tokens, experts, k ≤ e, capacity C). Then n lines of e integer scores."),
   ("Dòng 1: số lượt mỗi chuyên gia nhận. Dòng 2: số lượt bị bỏ. Dòng 3: độ lệch tải = tải muốn gửi lớn nhất chia tải trung bình muốn gửi, 2 chữ số thập phân (tính cả lượt bị bỏ).", "Line 1: assignments accepted by each expert. Line 2: dropped assignments. Line 3: load imbalance = the largest requested load divided by the average requested load, 2 decimals (dropped ones included)."),
   [("4 2 1 2\n5 1\n4 0\n3 2\n0 9", "2 1\n1\n1.50")], ["1 1 1 1\n0", "3 3 2 1\n1 1 1\n1 1 1\n1 1 1"],
   [("Tải trung bình muốn gửi là n · k / e.", "The average requested load is n · k / e."),
    ("Ở đây chuyên gia 1 được 3 token chọn, sức chứa 2, nên một token bị bỏ. Khi huấn luyện, người ta thêm loss cân bằng tải để tránh cảnh này.", "Here expert 1 is chosen by 3 tokens with a capacity of 2, so one is dropped. Training adds a load-balancing loss to avoid this.")],
   _moe, '''
n, e, k, C = map(int, input().split())
wanted, taken = [0] * e, [0] * e
for _ in range(n):
    s = list(map(int, input().split()))
    for x in sorted(range(e), key=lambda i: (-s[i], i))[:k]:
        wanted[x] += 1
        if taken[x] < C:
            taken[x] += 1
print(*taken)
print(sum(wanted) - sum(taken))
print(f"{max(wanted) * e / (n * k):.2f}")
''')

nc("lm_int4", "ai_luong_tu", 2, ("Lượng tử hoá INT4 theo nhóm", "Group-wise INT4 quantization"),
   ("Trọng số được chia thành các nhóm g số liền nhau. Mỗi nhóm có thang riêng s = max|x| / 7. Mỗi trọng số lưu thành số nguyên q = làm tròn(x / s), nửa đơn vị làm tròn ra xa số 0, nên q nằm trong −7 đến 7. Nhóm toàn số 0 thì q = 0. Khi dùng, x được khôi phục thành q · s.",
    "Weights are split into groups of g neighbours. Each group has its own scale s = max|x| / 7. Every weight is stored as the integer q = round(x / s), halves rounding away from zero, so q lies between −7 and 7. In a group of zeros, q = 0. When used, x is restored as q · s."),
   ("Dòng 1: n và g (nhóm cuối có thể ngắn hơn). Dòng 2: n trọng số nguyên (đơn vị phần nghìn).", "Line 1: n and g (the last group may be shorter). Line 2: n integer weights (in thousandths)."),
   ("Mỗi nhóm một dòng: các số q. Dòng cuối: tổng |x − q · s| của mọi trọng số, 2 chữ số thập phân.", "One line per group: the values q. Last line: the sum of |x − q · s| over all weights, 2 decimals."),
   [("4 2\n7 -3 70 5", "7 -3\n7 1\n5.00"), ("4 4\n7 -3 70 5", "1 0 7 1\n11.00")], ["3 2\n0 0 5", "2 2\n14 3"],
   [("Ví dụ 2 cùng dữ liệu nhưng một nhóm: số 70 kéo thang của cả nhóm lên, các số nhỏ mất chi tiết.", "Example 2 has the same data in one group: the 70 stretches the scale for everyone and small numbers lose detail."),
    ("Làm tròn bằng số nguyên cho chắc: q = (2 · 7 · |x| + m) // (2 · m) với m = max|x|, rồi gắn lại dấu.", "Round with integers to be exact: q = (2 · 7 · |x| + m) // (2 · m) with m = max|x|, then restore the sign.")],
   lambda r: (lambda n: f"{n} {r.randint(1, 6)}\n" + " ".join(str(r.randint(-900, 900) if r.random() < 0.2 else r.randint(-60, 60)) for _ in range(n)))(r.randint(1, 14)), '''
n, g = map(int, input().split())
w = list(map(int, input().split()))
error = 0
for i in range(0, n, g):
    group = w[i:i + g]
    m = max(map(abs, group))
    q = [(14 * abs(x) + m) // (2 * m) * (1 if x >= 0 else -1) if m else 0 for x in group]
    print(*q)
    error += sum(abs(7 * x - k * m) for x, k in zip(group, q)) / 7
print(f"{error:.2f}")
''')

# ==============================================================================
# SUY DIỄN VÀ PHỤC VỤ
# ==============================================================================
nc("lm_kv_cache", "ai_suy_dien", 1, ("GPU chứa được bao nhiêu cuộc hội thoại", "How many conversations fit on the GPU"),
   ("KV cache lưu khoá và giá trị của mọi token đã đọc: mỗi token tốn 2 · lớp · số đầu KV · chiều mỗi đầu · byte mỗi số. Bộ nhớ được cấp theo trang, mỗi trang chứa P token, trang cuối của mỗi hội thoại có thể còn trống. Tính số hội thoại chạy cùng lúc được, mỗi hội thoại dài t token.",
    "The KV cache stores the keys and values of every token read: each token costs 2 · layers · KV heads · head dimension · bytes per number. Memory is handed out in pages of P tokens, and the last page of each conversation may be partly empty. Work out how many conversations of t tokens can run at once."),
   ("Dòng 1: lớp, số đầu KV, chiều mỗi đầu, byte mỗi số. Dòng 2: G P t (bộ nhớ dành cho cache tính bằng GiB, số token mỗi trang, độ dài hội thoại).", "Line 1: layers, KV heads, head dimension, bytes per number. Line 2: G P t (memory for the cache in GiB, tokens per page, conversation length)."),
   ("Số byte mỗi token, số trang mỗi hội thoại, số hội thoại chạy cùng lúc.", "Bytes per token, pages per conversation, and conversations at once."),
   [("32 8 128 2\n16 16 1000", "131072 63 130")], ["32 32 128 2\n16 16 1000", "1 1 1 1\n1 1 1", "80 8 128 2\n1 16 100000"],
   [("Tổng số trang = G · 2³⁰ chia (P · số byte mỗi token), làm tròn xuống.", "Total pages = G · 2³⁰ divided by (P · bytes per token), rounded down."),
    ("Giảm số đầu KV từ 32 xuống 8 (GQA) cho phép chạy gấp 4 lần số hội thoại.", "Cutting KV heads from 32 to 8 (GQA) fits 4 times as many conversations.")],
   lambda r: f"{r.choice([12, 28, 32, 80])} {r.choice([1, 4, 8, 32])} {r.choice([64, 128])} {r.choice([1, 2])}\n{r.randint(1, 80)} {r.choice([16, 32, 64, 256])} {r.randint(1, 20000)}", '''
layers, heads, dim, size = map(int, input().split())
G, P, t = map(int, input().split())
per_token = 2 * layers * heads * dim * size
pages = (t + P - 1) // P
print(per_token, pages, G * 2 ** 30 // (P * per_token) // pages)
''')

nc("lm_gop_lo", "ai_suy_dien", 3, ("Continuous batching", "Continuous batching"),
   ("Máy chạy tối đa b yêu cầu cùng lúc, mỗi nhịp mỗi yêu cầu đang chạy sinh một token. Gộp lô tĩnh: lấy b yêu cầu đầu hàng đợi, chờ yêu cầu dài nhất xong mới lấy lô tiếp theo. Gộp lô liên tục: yêu cầu nào xong thì nhịp sau có ngay yêu cầu kế tiếp thế chỗ. Mọi yêu cầu đã có mặt từ đầu.",
    "The machine runs at most b requests at once, and every running request produces one token per tick. Static batching takes the first b requests in the queue and waits for the longest to finish before taking the next batch. Continuous batching gives a finished request's place to the next one on the following tick. All requests are present from the start."),
   ("Dòng 1: n và b. Dòng 2: số token mỗi yêu cầu phải sinh, đều dương.", "Line 1: n and b. Line 2: the tokens each request must generate, all positive."),
   ("Dòng 1: tổng số nhịp của cách tĩnh rồi của cách liên tục. Dòng 2: nhịp hoàn thành của từng yêu cầu khi gộp liên tục.", "Line 1: total ticks for static, then for continuous batching. Line 2: the tick at which each request finishes with continuous batching."),
   [("4 2\n2 10 3 4", "14 10\n2 10 5 9")], ["1 4\n7", "3 1\n1 2 3", "5 5\n1 1 1 1 9"],
   [("Giữ thời điểm rảnh của b chỗ; yêu cầu kế tiếp vào chỗ rảnh sớm nhất.", "Keep the time each of the b slots becomes free; the next request takes the earliest one."),
    ("Heap cho chỗ rảnh sớm nhất trong O(log b).", "A heap returns the earliest free slot in O(log b).")],
   lambda r: (lambda n: f"{n} {r.randint(1, 5)}\n" + " ".join(str(r.choice([r.randint(1, 9), r.randint(1, 60)])) for _ in range(n)))(r.randint(1, 14)), '''
import heapq

n, b = map(int, input().split())
need = list(map(int, input().split()))
static = sum(max(need[i:i + b]) for i in range(0, n, b))
free = [0] * b
done = []
for x in need:
    end = heapq.heappop(free) + x
    heapq.heappush(free, end)
    done.append(end)
print(static, max(done))
print(*done)
''')

nc("lm_do_tre", "ai_phuc_vu", 2, ("Đo TTFT, TPOT và phân vị", "Measure TTFT, TPOT and percentiles"),
   ("TTFT là thời gian từ lúc gửi tới token đầu tiên. TPOT là thời gian trung bình giữa hai token sau đó: (token cuối − token đầu) / (số token − 1), bằng 0 nếu chỉ có một token. Báo cáo bằng phân vị, vì trung bình che mất người dùng gặp lúc chậm nhất. Phân vị p là phần tử thứ ⌈p · n / 100⌉ sau khi xếp tăng dần.",
    "TTFT is the time from sending the request to the first token. TPOT is the average gap between tokens after that: (last token − first token) / (tokens − 1), or 0 if there is only one token. Report percentiles, because an average hides the users who had the slowest experience. Percentile p is element number ⌈p · n / 100⌉ in rising order."),
   ("Dòng 1: n và hạn TTFT (mili giây). Sau đó n dòng: lúc gửi, rồi thời điểm nhận từng token, tăng dần.", "Line 1: n and the TTFT limit (milliseconds). Then n lines: the time sent, then the time each token arrived, in rising order."),
   ("Dòng 1: TTFT p50 p95. Dòng 2: TPOT p50 p95, 1 chữ số thập phân. Dòng 3: số yêu cầu có TTFT không quá hạn, dạng đạt/tổng.", "Line 1: TTFT p50 p95. Line 2: TPOT p50 p95, 1 decimal. Line 3: requests with TTFT within the limit, as met/total."),
   [("3 300\n0 200 220 240\n10 510 540\n20 120", "200 500\n20.0 30.0\n2/3")], ["1 100\n0 100", "2 50\n0 10 20\n0 60 70 90"],
   [("Làm tròn lên bằng số nguyên: (p · n + 99) // 100.", "Round up with integers: (p · n + 99) // 100."),
    ("Xếp TTFT và TPOT riêng: yêu cầu có TTFT tệ nhất chưa chắc có TPOT tệ nhất.", "Sort TTFT and TPOT separately: the request with the worst TTFT need not have the worst TPOT.")],
   lambda r: (lambda n: f"{n} {r.choice([200, 400, 600])}\n" + "\n".join((lambda t: " ".join(map(str, [t] + [t := t + r.randint(80, 900)] + [t := t + 2 * r.randint(4, 40) for _ in range(r.choice([0, 1, 2, 4, 5]))])))(r.randint(0, 99)) for _ in range(n)))(r.randint(1, 9)), '''
n, limit = map(int, input().split())
ttft, tpot = [], []
for _ in range(n):
    sent, *t = map(int, input().split())
    ttft.append(t[0] - sent)
    tpot.append((t[-1] - t[0]) / (len(t) - 1) if len(t) > 1 else 0)
ttft.sort()
tpot.sort()
at = lambda p: (p * n + 99) // 100 - 1
print(ttft[at(50)], ttft[at(95)])
print(f"{tpot[at(50)]:.1f} {tpot[at(95)]:.1f}")
print(f"{sum(x <= limit for x in ttft)}/{n}")
''')

nc("lm_doan_truoc", "ai_phuc_vu", 2, ("Speculative decoding", "Speculative decoding"),
   ("Mô hình nhỏ đoán trước k token, mô hình lớn kiểm tra cả k token trong một lượt chạy. Lượt đó giữ phần đoán đúng liên tiếp từ đầu và luôn cho thêm một token đúng của chính nó. Cho dãy token mô hình lớn sẽ sinh và token mô hình nhỏ đoán ở từng vị trí (khi mọi token trước đó đều đúng). Đầu ra phải giống hệt khi chỉ dùng mô hình lớn, chỉ khác số lượt chạy.",
    "A small model guesses k tokens ahead and the large model checks all k in one pass. That pass keeps the guesses that are right from the start without a break and always adds one correct token of its own. You get the tokens the large model would generate and what the small model guesses at each position (given that everything before is correct). The output must be identical to using the large model alone; only the number of passes differs."),
   ("Dòng 1: k (0 ≤ k ≤ 20). Dòng 2: các token của mô hình lớn. Dòng 3: các token mô hình nhỏ đoán, cùng số lượng.", "Line 1: k (0 ≤ k ≤ 20). Line 2: the large model's tokens. Line 3: the small model's guesses, the same number."),
   ("Mỗi lượt một dòng: các token được thêm. Dòng cuối: số lượt chạy của mô hình lớn và tỉ lệ token đoán được chấp nhận dạng nhận/đoán. Không đoán và không thêm quá cuối dãy.", "One line per pass: the tokens added. Last line: the large model's passes and the accepted guesses as accepted/guessed. Never guess or add beyond the end of the sequence."),
   [("3\nthe cat sat on the mat\nthe cat ran on the mat", "the cat sat\non the mat\n2 5/6")], ["0\na b\na b", "4\na b c\nx y z", "2\na b c d e f\na b c d e f"],
   [("Một lượt: đoán min(k, số token còn lại) token, đếm phần khớp liên tiếp, rồi thêm một token của mô hình lớn nếu còn chỗ.", "One pass: guess min(k, tokens left), count the matching prefix, then add one large-model token if any are left."),
    ("Đoán sai hết thì vẫn tiến được một token, bằng tốc độ khi không dùng cách này.", "Even if every guess is wrong you advance by one token, the same as without speculation.")],
   lambda r: (lambda t: f"{r.randint(0, 5)}\n" + " ".join(t) + "\n" + " ".join(x if r.random() < 0.7 else "no" for x in t))([r.choice("abcdefg") for _ in range(r.randint(1, 16))]), '''
k = int(input())
target, guess = input().split(), input().split()
i = passes = accepted = guessed = 0
while i < len(target):
    g = min(k, len(target) - i)
    ok = 0
    while ok < g and guess[i + ok] == target[i + ok]:
        ok += 1
    step = target[i:i + ok + 1]
    print(*step)
    i += len(step)
    passes += 1
    accepted += ok
    guessed += g
print(passes, f"{accepted}/{guessed}")
''')


def _tien_to(r):
    dau = [_tu(r, 6, "abc") for _ in range(2)]
    ds = [" ".join(r.choice(dau).split()[:r.randint(2, 6)] + _tu(r, r.randint(1, 5), "xyz").split()) for _ in range(r.randint(2, 7))]
    return f"{len(ds)} {r.randint(1, 3)} {r.choice([2, 4, 50])}\n" + "\n".join(ds)


nc("lm_tien_to", "ai_phuc_vu", 3, ("Cache phần đầu prompt theo khối", "Block-level prefix caching"),
   ("Prompt được chia thành các khối B token; phần lẻ ở cuối không được cache. Một khối chỉ dùng lại được khi toàn bộ prompt từ đầu tới hết khối đó giống hệt, nên khoá của khối là cả phần đầu. Khi nhận yêu cầu: đếm số khối đầu tiên liên tiếp đã có trong cache; sau đó lần lượt từ khối đầu, ghi nhận mọi khối của prompt là vừa dùng (thêm nếu chưa có). Cache quá M khối thì bỏ khối lâu nhất chưa dùng.",
    "A prompt is divided into blocks of B tokens; the remainder at the end is not cached. A block can be reused only if the whole prompt from the start through that block is identical, so a block's key is that whole prefix. For each request: count how many leading blocks in a row are in the cache; then, from the first block on, mark every block of the prompt as just used (adding it if missing). When the cache holds more than M blocks, evict the least recently used."),
   ("Dòng 1: n B M. Sau đó n dòng, mỗi dòng là các token của một prompt.", "Line 1: n B M. Then n lines, each with the tokens of one prompt."),
   ("Mỗi yêu cầu một dòng: số token lấy từ cache và số token phải tính. Dòng cuối: tỉ lệ token lấy từ cache theo phần trăm, 1 chữ số thập phân.", "One line per request: tokens taken from the cache and tokens to compute. Last line: the share of tokens from the cache in percent, 1 decimal."),
   [("3 2 10\ns1 s2 s3 s4 hello\ns1 s2 s3 s4 bye now\nhi s1 s2 s3 s4", "0 5\n4 2\n0 5\n25.0")], ["2 3 5\na b\na b", "3 1 1\na b\na b\na"],
   [("Yêu cầu thứ ba chỉ thêm một từ ở đầu mà mất sạch cache: phần cố định của prompt phải đứng trước.", "The third request adds one word at the front and loses the whole cache: put the fixed part of a prompt first."),
    ("OrderedDict với move_to_end và popitem(last=False) là một LRU có sẵn.", "OrderedDict with move_to_end and popitem(last=False) is a ready-made LRU.")],
   _tien_to, '''
from collections import OrderedDict

n, B, M = map(int, input().split())
cache = OrderedDict()
hits = total = 0
for _ in range(n):
    t = input().split()
    keys = [tuple(t[:i]) for i in range(B, len(t) + 1, B)]
    found = 0
    while found < len(keys) and keys[found] in cache:
        found += 1
    for k in keys:
        cache[k] = True
        cache.move_to_end(k)
        if len(cache) > M:
            cache.popitem(last=False)
    print(found * B, len(t) - found * B)
    hits += found * B
    total += len(t)
print(f"{100 * hits / total:.1f}")
''')

nc("lm_anh", "ai_da_phuong_thuc", 1, ("Một ảnh tốn bao nhiêu token", "How many tokens an image costs"),
   ("Một mô hình thị giác thu nhỏ ảnh sao cho cạnh dài không quá L điểm ảnh, giữ tỉ lệ (cạnh kia làm tròn xuống, ít nhất 1); ảnh nhỏ thì giữ nguyên. Sau đó ảnh được cắt thành ô p × p, ô ở mép không đủ vẫn tính là một ô, và mỗi ô là một token. Tính số token và tiền cho nhiều ảnh.",
    "A vision model shrinks an image so its long side is at most L pixels, keeping the aspect ratio (the other side is rounded down, at least 1); small images are left alone. The image is then cut into p × p patches, a partial patch at the edge counts as one, and each patch is one token. Work out the tokens and the price for several images."),
   ("Dòng 1: n L p g (số ảnh, cạnh dài tối đa, cỡ ô, giá một triệu token tính bằng đô la, là số nguyên). Sau đó n dòng: rộng và cao.", "Line 1: n L p g (images, longest side, patch size, price in dollars per million tokens, an integer). Then n lines: width and height."),
   ("Mỗi ảnh một dòng: rộng và cao sau khi thu nhỏ, số token. Dòng cuối: tổng token và số tiền, 6 chữ số thập phân.", "One line per image: the width and height after shrinking and the tokens. Last line: total tokens and the price, 6 decimals."),
   [("2 1568 28 3\n1000 1000\n4000 3000", "1000 1000 1296\n1568 1176 2352\n3648 0.010944")], ["1 100 10 1\n5000 1", "1 1568 28 5\n28 29"],
   [("Số ô theo một cạnh là (cạnh + p − 1) // p.", "Patches along one side: (side + p − 1) // p."),
    ("Cắt ảnh chụp màn hình về đúng vùng cần đọc rẻ hơn gửi cả màn hình, và chữ cũng rõ hơn.", "Cropping a screenshot to the part that matters is cheaper than sending the whole screen, and the text stays sharper.")],
   lambda r: (lambda n: f"{n} {r.choice([768, 1568, 2048])} {r.choice([14, 16, 28, 32])} {r.randint(1, 15)}\n" + "\n".join(f"{r.randint(20, 5000)} {r.randint(20, 5000)}" for _ in range(n)))(r.randint(1, 5)), '''
n, L, p, g = map(int, input().split())
total = 0
for _ in range(n):
    w, h = map(int, input().split())
    side = max(w, h)
    if side > L:
        w, h = max(1, w * L // side), max(1, h * L // side)
    t = ((w + p - 1) // p) * ((h + p - 1) // p)
    total += t
    print(w, h, t)
print(total, f"{total * g / 10 ** 6:.6f}")
''')

nc("lm_ngat_loi", "ai_da_phuong_thuc", 2, ("Biết khi nào người dùng nói xong", "Know when the user has stopped talking"),
   ("Trợ lý giọng nói đọc năng lượng âm thanh theo khung 20 ms. Khung có năng lượng ≥ E là có tiếng. Một lượt nói bắt đầu ở khung có tiếng đầu tiên và kết thúc khi có s khung im lặng liên tiếp; ngắt nghỉ ngắn hơn không làm mất lượt. Lượt có ít hơn m khung có tiếng là tiếng động, bỏ đi. Hết âm thanh thì lượt đang mở cũng kết thúc.",
    "A voice assistant reads audio energy in 20 ms frames. A frame with energy ≥ E contains sound. A turn starts at the first frame with sound and ends after s silent frames in a row; shorter pauses do not end it. A turn with fewer than m sound frames is noise and is dropped. When the audio ends, an open turn ends too."),
   ("Dòng 1: E s m. Dòng 2: năng lượng từng khung.", "Line 1: E s m. Line 2: the energy of each frame."),
   ("Mỗi lượt nói một dòng: lúc bắt đầu, lúc hết khung có tiếng cuối cùng, và lúc máy biết là đã nói xong, đều tính bằng mili giây (lượt bị cắt vì hết âm thanh thì là lúc hết âm thanh). Không có lượt nào thì in SILENCE.", "One line per turn: when it starts, when its last sound frame ends, and when the machine knows it has ended, all in milliseconds (for a turn cut off by the end of the audio, the end of the audio). If there are no turns, print SILENCE."),
   [("10 3 2\n0 20 30 0 15 0 0 0 50 0 0 0", "20 100 160"), ("10 2 1\n1 2 3", "SILENCE")], ["5 1 1\n9 0 9", "5 4 1\n9 0 0 0 9"],
   [("Trong ví dụ 1, lượt đầu có một khung im lặng ở giữa nhưng chưa đủ 3 nên vẫn là một lượt; tiếng 50 chỉ có một khung nên bị bỏ.", "In example 1 the first turn has one silent frame in the middle, fewer than 3, so it is still one turn; the 50 is a single frame and is dropped."),
    ("s lớn thì chắc chắn nhưng trả lời chậm: người dùng luôn phải chờ thêm s · 20 ms.", "A large s is safe but slow: the user always waits an extra s · 20 ms.")],
   lambda r: f"10 {r.randint(1, 4)} {r.randint(1, 3)}\n" + " ".join(str(r.randint(0, 9) if r.random() < 0.55 else r.randint(10, 60)) for _ in range(r.randint(3, 30))), '''
E, s, m = map(int, input().split())
frames = list(map(int, input().split()))
start, quiet, sounds, last, any_turn = None, 0, 0, 0, False
for i, e in enumerate(frames + [0] * s):
    if e >= E:
        if start is None:
            start, sounds = i, 0
        sounds += 1
        last, quiet = i + 1, 0
    elif start is not None:
        quiet += 1
        if quiet == s:
            if sounds >= m:
                any_turn = True
                print(start * 20, last * 20, min(i + 1, len(frames)) * 20)
            start, quiet = None, 0
if not any_turn:
    print("SILENCE")
''')

# ==============================================================================
# ĐÁNH GIÁ, AN TOÀN, VẬN HÀNH
# ==============================================================================


def _hoi_quy(r):
    n = r.randint(2, 12)
    ds = [f"c{i} {r.choice(['core', 'core', 'edge'])} {r.randint(0, 9) > 2:d} {r.randint(0, 9) > 2:d}" for i in range(n)]
    return f"{n} {r.choice([0, 5, 10, 20])}\n" + "\n".join(ds)


nc("lm_hoi_quy", "ai_danh_gia", 1, ("Chặn bản prompt làm hỏng ca cũ", "Block a prompt that breaks old cases"),
   ("Trước khi đổi prompt, chạy cả bản cũ và bản mới trên bộ ca chuẩn. Bản mới được phát hành khi không ca core nào từ đúng thành sai, và tỉ lệ đúng chung không giảm quá t điểm phần trăm so với bản cũ.",
    "Before changing a prompt, run both the old and the new version on the golden set. The new version ships if no core case goes from right to wrong and the overall pass rate does not drop by more than t percentage points."),
   ("Dòng 1: n và t. Sau đó n dòng: tên ca, loại (core hoặc edge), kết quả bản cũ, kết quả bản mới (1 là đúng).", "Line 1: n and t. Then n lines: case name, kind (core or edge), old result, new result (1 means right)."),
   ("Dòng 1: tỉ lệ đúng cũ và mới theo phần trăm, 1 chữ số thập phân. Dòng 2: BROKEN và tên các ca từ đúng thành sai, hoặc BROKEN -. Dòng 3: FIXED và tên các ca từ sai thành đúng, hoặc FIXED -. Dòng 4: SHIP hoặc BLOCK.", "Line 1: old and new pass rates in percent, 1 decimal. Line 2: BROKEN and the cases that went from right to wrong, or BROKEN -. Line 3: FIXED and the cases that went from wrong to right, or FIXED -. Line 4: SHIP or BLOCK."),
   [("4 5\nrefund core 1 1\nvpn core 1 0\ntypo edge 0 1\nslang edge 0 1", "50.0 75.0\nBROKEN vpn\nFIXED typo slang\nBLOCK")], ["1 0\na edge 1 1", "2 50\na edge 1 0\nb core 1 1", "2 49\na edge 1 0\nb core 1 1"],
   [("Trong ví dụ, tỉ lệ chung tăng 25 điểm mà vẫn bị chặn: chỉ nhìn một con số trung bình là không đủ.", "In the example the overall rate rises by 25 points and the change is still blocked: one average is not enough."),
    ("So bằng số nguyên: 100 × (đúng cũ − đúng mới) ≤ t × n.", "Compare with integers: 100 × (old right − new right) ≤ t × n.")],
   _hoi_quy, '''
n, t = map(int, input().split())
cases = [input().split() for _ in range(n)]
old = sum(c[2] == "1" for c in cases)
new = sum(c[3] == "1" for c in cases)
broken = [c for c in cases if c[2] > c[3]]
fixed = [c for c in cases if c[2] < c[3]]
print(f"{100 * old / n:.1f} {100 * new / n:.1f}")
print("BROKEN", *([c[0] for c in broken] or ["-"]))
print("FIXED", *([c[0] for c in fixed] or ["-"]))
ok = not any(c[1] == "core" for c in broken) and 100 * (old - new) <= t * n
print("SHIP" if ok else "BLOCK")
''')

nc("lm_kappa", "ai_danh_gia", 2, ("Giám khảo LLM có đáng tin không", "Can you trust the LLM judge?"),
   ("Trước khi để một mô hình chấm thay người, cho cả hai chấm cùng các câu rồi đo mức đồng ý. Tỉ lệ trùng thô dễ gây nhầm khi hầu hết câu đều đạt, nên dùng kappa của Cohen: κ = (po − pe) / (1 − pe), po là tỉ lệ trùng, pe là tỉ lệ trùng nếu hai bên chấm ngẫu nhiên theo đúng thói quen của mình. Khi pe = 1 thì κ không xác định.",
    "Before letting a model grade in place of people, have both grade the same answers and measure agreement. Raw agreement misleads when most answers pass, so use Cohen's kappa: κ = (po − pe) / (1 − pe), where po is the share of matches and pe the share expected if both graded at random with their own habits. When pe = 1, κ is undefined."),
   ("Dòng 1: nhãn của người. Dòng 2: nhãn của mô hình, cùng số lượng.", "Line 1: the human labels. Line 2: the model's labels, the same number."),
   ("po theo phần trăm với 1 chữ số thập phân, rồi κ với 3 chữ số thập phân hoặc UNDEFINED.", "po in percent with 1 decimal, then κ with 3 decimals or UNDEFINED."),
   [("pass pass pass fail\npass pass fail fail", "75.0 0.500"), ("pass pass\npass pass", "100.0 UNDEFINED")], ["a b c\na b c", "p p p p p p p p p f\np p p p p p p p p p"],
   [("pe = tổng trên từng nhãn của (tỉ lệ người dùng nhãn đó × tỉ lệ mô hình dùng nhãn đó).", "pe = the sum over labels of (share of that label by the human × share by the model)."),
    ("Thử ca cuối: mô hình cho mọi câu đạt, trùng 90% nhưng κ = 0, tức là không hơn đoán mò.", "Try the last case: the model passes everything, agrees 90% of the time, and κ = 0: no better than guessing.")],
   lambda r: (lambda a: " ".join(a) + "\n" + " ".join(x if r.random() < 0.7 else r.choice(["pass", "fail", "skip"]) for x in a))([r.choice(["pass", "pass", "fail", "skip"]) for _ in range(r.randint(3, 20))]), '''
a, b = input().split(), input().split()
n = len(a)
same = sum(x == y for x, y in zip(a, b))
chance = sum(a.count(x) * b.count(x) for x in set(a))
print(f"{100 * same / n:.1f}", end=" ")
if chance == n * n:
    print("UNDEFINED")
elif same * n == chance:
    print("0.000")
else:
    print(f"{(same * n - chance) / (n * n - chance):.3f}")
''')


def _trich(r):
    docs = [_tu(r, r.randint(5, 9), _KHO) for _ in range(3)]
    cau = []
    for _ in range(r.randint(2, 6)):
        d = r.randrange(3)
        w = docs[d].split()
        i = r.randrange(len(w) - 2)
        q = " ".join(w[i:i + r.randint(2, 3)])
        cau.append(r.choice([f"{d + 1}|{q}", f"{d + 1}|{q.upper()}", f"{(d + 1) % 3 + 1}|{q}", "0|", f"7|{q}", f"{d + 1}|{q[1:]}", f"{d + 1}|{q} always"]))
    return f"3 {len(cau)}\n" + "\n".join(docs + cau)


nc("lm_trich_dan", "ai_ao_giac", 2, ("Kiểm tra trích dẫn của câu trả lời", "Verify the citations in an answer"),
   ("Bắt mô hình kèm mỗi ý một câu trích nguyên văn rồi dùng mã kiểm tra lại, không cần mô hình thứ hai. So theo từ, không phân biệt hoa thường và số dấu cách: các từ của câu trích phải nằm liền nhau trong tài liệu, trọn từ. Phân loại: không có trích dẫn; tài liệu không tồn tại; trích đúng; trích có thật nhưng ở tài liệu khác; không có ở đâu cả.",
    "Make the model attach a verbatim quote to every claim, then check it in code, no second model needed. Compare word by word, ignoring case and extra spaces: the quoted words must appear next to each other in the document, as whole words. Classify: no citation; no such document; quote found; quote real but in another document; quote found nowhere."),
   ("Dòng 1: d và c. Sau đó d tài liệu, mỗi tài liệu một dòng (đánh số từ 1). Rồi c ý, mỗi ý dạng số_tài_liệu|câu trích; 0| nghĩa là không có trích dẫn.", "Line 1: d and c. Then d documents, one per line (numbered from 1). Then c claims, each document_number|quote; 0| means no citation."),
   ("Mỗi ý một dòng: UNCITED, NO_DOC, OK, WRONG_DOC k (k là tài liệu đầu tiên có câu trích) hoặc FAKE. Dòng cuối: ANSWER nếu mọi ý đều OK, ngược lại REVIEW.", "One line per claim: UNCITED, NO_DOC, OK, WRONG_DOC k (k is the first document that has the quote) or FAKE. Last line: ANSWER if every claim is OK, otherwise REVIEW."),
   [("2 5\nRefunds are free for 30 days\nShipping takes 5 days\n1|free for  30 DAYS\n2|free for 30 days\n1|free for 3\n0|\n9|free", "OK\nWRONG_DOC 1\nFAKE\nUNCITED\nNO_DOC\nREVIEW")], ["1 1\na b c\n1|b c"],
   [("free for 3 không khớp free for 30: tìm chuỗi con đơn thuần sẽ nhầm chỗ này.", "free for 3 must not match free for 30: a plain substring search gets this wrong."),
    ("Mẹo: nối các từ bằng một dấu cách và thêm dấu cách ở hai đầu cả hai phía, rồi mới tìm chuỗi con.", "Trick: join the words with single spaces, add a space at both ends on both sides, then search for the substring.")],
   _trich, '''
d, c = map(int, input().split())
flat = lambda s: " " + " ".join(s.lower().split()) + " "
docs = [flat(input()) for _ in range(d)]
good = True
for _ in range(c):
    number, quote = input().split("|", 1)
    number, quote = int(number), flat(quote)
    where = next((i for i, x in enumerate(docs, 1) if quote in x), None)
    if number == 0:
        say = "UNCITED"
    elif number > d:
        say = "NO_DOC"
    elif quote in docs[number - 1]:
        say = "OK"
    elif where:
        say = f"WRONG_DOC {where}"
    else:
        say = "FAKE"
    good = good and say == "OK"
    print(say)
print("ANSWER" if good else "REVIEW")
''')


def _the(r):
    s = [r.randint(0, 9) for _ in range(15)]
    t = sum(x if i % 2 else (2 * x - 9 if x > 4 else 2 * x) for i, x in enumerate(s))
    so = "".join(map(str, s)) + str(-t % 10)
    return "-".join(so[i:i + 4] for i in range(0, 16, 4)) if r.random() < 0.5 else so


nc("lm_che_pii", "ai_an_toan", 3, ("Che thông tin cá nhân trước khi gửi", "Mask personal data before sending"),
   ("Trước khi gửi văn bản cho mô hình hay ghi nhật ký, che các từ là dữ liệu cá nhân. Văn bản được tách theo dấu cách. EMAIL: có đúng một dấu @, phần trước không rỗng, phần sau có dấu chấm và không bắt đầu hay kết thúc bằng dấu chấm. CARD: chỉ gồm chữ số và dấu gạch ngang, có 13 đến 19 chữ số và qua phép kiểm Luhn. PHONE: đúng 10 chữ số, bắt đầu bằng 0. Cùng một giá trị luôn nhận cùng một nhãn, để mô hình vẫn hiểu ai là ai.",
    "Before sending text to a model or writing it to a log, mask words that are personal data. The text is split on spaces. EMAIL: exactly one @, a non-empty part before it, and a part after it that contains a dot and neither starts nor ends with one. CARD: only digits and hyphens, 13 to 19 digits, passing the Luhn check. PHONE: exactly 10 digits, starting with 0. The same value always gets the same label, so the model can still tell who is who."),
   ("Một dòng văn bản.", "One line of text."),
   ("Văn bản với mỗi giá trị được thay bằng <LOẠI_số>, số đếm riêng từng loại từ 1 theo thứ tự xuất hiện. Hai thẻ chỉ khác nhau ở dấu gạch ngang là một.", "The text with each value replaced by <KIND_number>, numbered from 1 for each kind in order of appearance. Two cards that differ only in hyphens are the same."),
   [("mail an@shop.vn or 0912345678 card 4111-1111-1111-1111 again an@shop.vn", "mail <EMAIL_1> or <PHONE_1> card <CARD_1> again <EMAIL_1>"), ("order 4111111111111112 is not a card", "order 4111111111111112 is not a card")],
   ["4111111111111111 4111-1111-1111-1111 5555555555554444", "a@b a@b.c @x.y a@@b.c a@.b a@b.", "1912345678 09123456789"],
   [("Luhn: từ phải sang, nhân đôi các chữ số ở vị trí chẵn, quá 9 thì trừ 9; tổng phải chia hết cho 10.", "Luhn: from the right, double every second digit and subtract 9 if above 9; the total must be divisible by 10."),
    ("Phép kiểm Luhn giúp không che nhầm mã đơn hàng dài.", "The Luhn check avoids masking long order numbers by mistake.")],
   lambda r: (lambda k: " ".join(r.choice(k) if r.random() < 0.5 else r.choice(_KHO) for _ in range(r.randint(4, 14))))([_the(r), _the(r), "an@shop.vn", "bo@mail.example.com", "0987654321", "0" + "".join(str(r.randint(0, 9)) for _ in range(9)), "4000123412341234", "x@y"]), '''
def luhn(s):
    total = 0
    for i, c in enumerate(reversed(s)):
        x = int(c) * (1 + i % 2)
        total += x - 9 if x > 9 else x
    return total % 10 == 0

def kind(w):
    if w.count("@") == 1:
        user, host = w.split("@")
        if user and "." in host and host[0] != "." and host[-1] != ".":
            return "EMAIL", w
    digits = w.replace("-", "")
    if digits.isdigit():
        if 13 <= len(digits) <= 19 and luhn(digits):
            return "CARD", digits
        if digits == w and len(w) == 10 and w[0] == "0":
            return "PHONE", w
    return None, w

labels, out = {}, []
for w in input().split():
    k, value = kind(w)
    if k:
        seen = labels.setdefault(k, [])
        if value not in seen:
            seen.append(value)
        w = f"<{k}_{seen.index(value) + 1}>"
    out.append(w)
print(*out)
''')

nc("lm_chan_ro_ri", "ai_an_toan", 2, ("Chặn tác tử bị dụ gửi dữ liệu ra ngoài", "Stop a tricked agent from leaking data"),
   ("Một tác tử nguy hiểm khi có đủ ba thứ trong cùng một phiên: đọc dữ liệu riêng, đọc nội dung lạ (có thể cài lệnh ẩn), và gửi được ra ngoài. Không bộ lọc nào nhận ra mọi câu lệnh ẩn, nên hãy chặn bằng luật. Mỗi công cụ có nhãn: P đọc dữ liệu riêng, U đọc nội dung lạ, X gửi ra ngoài; một công cụ có thể có nhiều nhãn. Một lời gọi bị chặn nếu công cụ có nhãn X và, tính cả nhãn của chính nó, phiên đã có đủ P và U. Lời gọi bị chặn thì không chạy nên không thêm nhãn.",
    "An agent is dangerous when one session has all three: access to private data, untrusted content (which may hide instructions) and a way to send data out. No filter recognises every hidden instruction, so block by rule instead. Every tool has labels: P reads private data, U reads untrusted content, X sends data out; a tool may have several. A call is blocked if its tool has label X and, counting its own labels, the session has both P and U. A blocked call does not run, so it adds no labels."),
   ("Dòng 1: t và c. Sau đó t dòng: tên công cụ và các nhãn viết liền, hoặc dấu -. Rồi c dòng: số phiên và tên công cụ. Công cụ lạ thì bị từ chối.", "Line 1: t and c. Then t lines: tool name and its labels written together, or -. Then c lines: session number and tool name. Unknown tools are refused."),
   ("Mỗi lời gọi một dòng: ALLOW, BLOCK hoặc UNKNOWN. Dòng cuối: số lời gọi bị BLOCK.", "One line per call: ALLOW, BLOCK or UNKNOWN. Last line: the number of BLOCKed calls."),
   [("4 6\ncrm P\nweb U\nmail X\ncalc -\n1 crm\n1 mail\n1 web\n1 mail\n2 web\n2 mail", "ALLOW\nALLOW\nALLOW\nBLOCK\nALLOW\nALLOW\n1")], ["2 3\nfetch UX\ncrm P\n1 fetch\n1 crm\n1 fetch", "1 2\na PUX\n1 a\n1 rm"],
   [("Giữ một tập nhãn riêng cho từng phiên.", "Keep one set of labels per session."),
    ("fetch vừa đọc trang lạ vừa gửi được dữ liệu trong địa chỉ, nên nó mang cả U và X.", "fetch both reads an unknown page and can carry data out in the address, so it has U and X.")],
   lambda r: (lambda c: f"5 {c}\ncrm P\nweb U\nmail X\nfetch UX\ncalc -\n" + "\n".join(f"{r.randint(1, 2)} {r.choice(['crm', 'web', 'mail', 'fetch', 'calc', 'mail', 'shell'])}" for _ in range(c)))(r.randint(3, 12)), '''
t, c = map(int, input().split())
tools = dict(input().split() for _ in range(t))
sessions, blocked = {}, 0
for _ in range(c):
    s, name = input().split()
    if name not in tools:
        print("UNKNOWN")
        continue
    now = sessions.get(s, set()) | set(tools[name])
    if "X" in tools[name] and {"P", "U"} <= now:
        blocked += 1
        print("BLOCK")
    else:
        sessions[s] = now
        print("ALLOW")
print(blocked)
''')


def _vet(r):
    ds, het = ["agent - 0 1000"], [("agent", 0, 1000)]
    for i in range(r.randint(1, 8)):
        cha, a, b = r.choice(het)
        if b - a < 4:
            continue
        x = r.randint(a, b - 2)
        y = r.randint(x + 1, b)
        ten = f"{r.choice(['llm', 'tool', 'db'])}{i}"
        ds.append(f"{ten} {cha} {x} {y}")
        het.append((ten, x, y))
    r.shuffle(ds)
    return f"{len(ds)}\n" + "\n".join(ds)


nc("lm_vet", "ai_quan_sat", 3, ("Tìm chỗ chậm trong vết chạy", "Find the slow step in a trace"),
   ("Vết của một yêu cầu là cây các bước (span), mỗi bước có lúc bắt đầu, lúc kết thúc và bước cha. Bước cha dài chưa chắc là thủ phạm, nó có thể chỉ chờ bước con. Thời gian riêng của một bước là độ dài của nó trừ đi khoảng thời gian có ít nhất một bước con trực tiếp đang chạy; các bước con chạy song song thì phần chồng nhau chỉ trừ một lần.",
    "The trace of a request is a tree of spans, each with a start, an end and a parent. A long parent is not necessarily to blame; it may only be waiting for its children. A span's own time is its length minus the time during which at least one direct child was running; where children run in parallel, the overlap is subtracted once."),
   ("Dòng 1: n (n ≤ 100). Sau đó n dòng theo thứ tự bất kỳ: tên, tên bước cha hoặc dấu -, lúc bắt đầu, lúc kết thúc (mili giây). Bước con nằm trọn trong bước cha.", "Line 1: n (n ≤ 100). Then n lines in any order: name, parent name or -, start, end (milliseconds). Children lie entirely within their parent."),
   ("Mỗi bước một dòng: tên, độ dài, thời gian riêng; xếp theo thời gian riêng giảm dần, bằng nhau thì theo tên.", "One line per span: name, length, own time; sorted by falling own time, ties by name."),
   [("4\nagent - 0 1000\nllm agent 100 400\nsearch agent 300 900\ndb search 320 880", "db 560 560\nllm 300 300\nagent 1000 200\nsearch 600 40")], ["1\nonly - 5 9", "3\na - 0 10\nb a 0 5\nc a 5 10"],
   [("Hợp của các khoảng: xếp theo lúc bắt đầu, giữ mốc xa nhất đã phủ và chỉ cộng phần vượt quá mốc đó.", "Union of intervals: sort by start, remember the furthest point covered, and add only what goes beyond it."),
    ("Trong ví dụ, agent chạy 1000 ms nhưng chỉ có 200 ms là của riêng nó; chỗ cần sửa là db.", "In the example agent takes 1000 ms but only 200 ms is its own; the place to fix is db.")],
   _vet, '''
n = int(input())
spans = {}
for _ in range(n):
    name, parent, a, b = input().split()
    spans[name] = parent, int(a), int(b)
rows = []
for name, (_, a, b) in spans.items():
    covered, reach = 0, a
    for x, y in sorted((x, y) for p, x, y in spans.values() if p == name):
        covered += max(0, y - max(x, reach))
        reach = max(reach, y)
    rows.append((-(b - a - covered), name, b - a))
for own, name, length in sorted(rows):
    print(name, length, -own)
''')

nc("lm_tien", "ai_chi_phi", 1, ("Một câu hỏi tốn bao nhiêu tiền", "What one question costs"),
   ("Tính tiền gọi mô hình khi có cache phần đầu prompt. Giá đầu vào là a, đầu ra là b (đô la mỗi triệu token). Phần đầu cố định dài s token; mỗi lần gọi có thêm u token riêng và sinh o token. Lần gọi đầu ghi cache với giá 1.25 · a, các lần sau đọc cache với giá 0.1 · a. Token riêng luôn tính giá a.",
    "Work out the bill for model calls with a cached prompt prefix. Input costs a and output b (dollars per million tokens). The fixed prefix has s tokens; every call adds u tokens of its own and generates o tokens. The first call writes the cache at 1.25 · a, later ones read it at 0.1 · a. The call's own tokens always cost a."),
   ("Dòng 1: a và b (nguyên). Dòng 2: s u o và số lần gọi c.", "Line 1: a and b (integers). Line 2: s u o and the number of calls c."),
   ("Dòng 1: tổng tiền khi không cache và khi có cache, 4 chữ số thập phân. Dòng 2: số lần gọi ít nhất để cache rẻ hơn hẳn, hoặc NEVER nếu s = 0.", "Line 1: the total without and with the cache, 4 decimals. Line 2: the fewest calls for which the cache is strictly cheaper, or NEVER if s = 0."),
   [("3 15\n10000 500 300 100", "3.6000 0.9345\n2")], ["1 5\n0 100 100 10", "5 25\n2000 0 1 1"],
   [("Phần đầu tốn 1.25 + 0.1 · (c − 1) lần giá thường, so với c lần khi không cache.", "The prefix costs 1.25 + 0.1 · (c − 1) times the normal price, against c times without the cache."),
    ("Giải 1.25 + 0.1 · (c − 1) < c: từ lần gọi thứ hai đã có lời, không phụ thuộc s.", "Solve 1.25 + 0.1 · (c − 1) < c: it pays off from the second call, whatever s is.")],
   lambda r: f"{r.randint(1, 10)} {r.randint(5, 50)}\n{r.choice([0, 1000, 5000, 20000, 100000])} {r.randint(10, 3000)} {r.randint(10, 2000)} {r.choice([1, 2, 10, 1000])}", '''
a, b = map(int, input().split())
s, u, o, c = map(int, input().split())
own = (u * a + o * b) * c
plain = own + s * a * c
cached = 20 * own + s * a * (25 + 2 * (c - 1))
print(f"{plain / 10 ** 6:.4f} {cached / (20 * 10 ** 6):.4f}")
print(2 if s else "NEVER")
''')

nc("lm_xo_token", "ai_chi_phi", 2, ("Giới hạn tốc độ bằng xô token", "Rate limiting with a token bucket"),
   ("Nhà cung cấp mô hình giới hạn số token mỗi giây. Xô chứa tối đa C token và đầy lúc đầu, mỗi giây đổ thêm r token (đổ liên tục theo mili giây, không tràn quá C). Mỗi yêu cầu cần w token: đủ thì trừ và chạy ngay; thiếu thì từ chối và báo phải chờ bao nhiêu mili giây, làm tròn lên; cần nhiều hơn C thì không bao giờ chạy được. Yêu cầu bị từ chối không lấy token nào.",
    "Model providers limit tokens per second. A bucket holds at most C tokens, starts full and gains r tokens per second (continuously, by the millisecond, never above C). A request needs w tokens: if there are enough they are taken and it runs at once; if not, it is refused with the wait in milliseconds, rounded up; if it needs more than C it can never run. A refused request takes no tokens."),
   ("Dòng 1: C r n. Sau đó n dòng: thời điểm (mili giây, không giảm) và w.", "Line 1: C r n. Then n lines: the time (milliseconds, never decreasing) and w."),
   ("Mỗi yêu cầu một dòng: OK, WAIT và số mili giây, hoặc NEVER.", "One line per request: OK, WAIT and the milliseconds, or NEVER."),
   [("100 50 5\n0 80\n0 40\n400 40\n10000 100\n10000 101", "OK\nWAIT 400\nOK\nOK\nNEVER")], ["10 3 2\n0 10\n1 1", "1 1 1\n0 1"],
   [("Để tránh số lẻ, lưu lượng trong xô theo phần nghìn token: mỗi mili giây thêm đúng r đơn vị.", "To avoid fractions, store the bucket in thousandths of a token: each millisecond adds exactly r units."),
    ("Không cần đồng hồ chạy nền: khi có yêu cầu mới tính phần đã đổ thêm từ lần trước.", "No background timer is needed: when a request arrives, work out what has been added since the last one.")],
   lambda r: (lambda C, n: f"{C} {r.randint(1, 200)} {n}\n" + "\n".join((lambda d: [f"{t} {r.randint(1, C + C // 10)}" for t in d])(sorted(r.randint(0, 4000) for _ in range(n)))))(r.choice([50, 100, 500]), r.randint(2, 9)), '''
C, r, n = map(int, input().split())
level, last = C * 1000, 0
for _ in range(n):
    t, w = map(int, input().split())
    level, last = min(C * 1000, level + (t - last) * r), t
    if w > C:
        print("NEVER")
    elif w * 1000 <= level:
        level -= w * 1000
        print("OK")
    else:
        print("WAIT", (w * 1000 - level + r - 1) // r)
''')

nc("lm_cau_dao", "ai_chi_phi", 3, ("Cầu dao và mô hình dự phòng", "Circuit breaker with a fallback model"),
   ("Khi mô hình chính hỏng liên tục, gọi tiếp chỉ bắt người dùng chờ. Cầu dao đóng: gọi mô hình chính; hỏng f lần liên tiếp thì cầu dao mở (một lần thành công đưa bộ đếm về 0). Cầu dao mở: dùng ngay mô hình dự phòng, cho tới khi đủ T giây kể từ lúc mở thì yêu cầu kế tiếp được thử mô hình chính. Thử được thì đóng cầu dao; thử hỏng thì mở lại từ lúc đó. Yêu cầu nào mà mô hình chính hỏng thì cũng được mô hình dự phòng trả lời.",
    "When the main model keeps failing, calling it again only makes users wait. Breaker closed: call the main model; after f failures in a row the breaker opens (one success resets the count). Breaker open: use the fallback at once, until T seconds have passed since it opened, when the next request tries the main model. If the trial works the breaker closes; if it fails the breaker opens again from that moment. Any request the main model fails is answered by the fallback too."),
   ("Dòng 1: f T n. Sau đó n dòng: thời điểm (giây, không giảm) và up hoặc down, tình trạng của mô hình chính lúc đó.", "Line 1: f T n. Then n lines: the time (seconds, never decreasing) and up or down, the state of the main model at that moment."),
   ("Mỗi yêu cầu một dòng: main nếu mô hình chính trả lời; main>backup nếu gọi mô hình chính, hỏng, rồi dùng dự phòng; backup nếu dùng thẳng dự phòng. Dòng cuối: số lần gọi mô hình chính vô ích.", "One line per request: main if the main model answered; main>backup if it was called, failed, and the fallback answered; backup if the fallback was used directly. Last line: the wasted calls to the main model."),
   [("2 30 7\n0 up\n1 down\n2 down\n3 down\n10 up\n32 up\n33 up", "main\nmain>backup\nmain>backup\nbackup\nbackup\nmain\nmain\n2")], ["1 10 4\n0 down\n10 down\n19 up\n20 up", "2 5 4\n0 down\n1 up\n2 down\n3 up"],
   [("Trạng thái cần giữ: số lần hỏng liên tiếp và lúc cầu dao mở (hoặc None).", "State to keep: failures in a row and the time the breaker opened (or None)."),
    ("Lần thử sau khi hết T giây chỉ cần hỏng một lần là mở lại, không đếm đủ f lần.", "The trial after T seconds reopens the breaker with a single failure; it does not need f of them.")],
   lambda r: (lambda n: f"{r.randint(1, 3)} {r.randint(3, 15)} {n}\n" + "\n".join(f"{t} {r.choice(['up', 'down', 'down'])}" for t in sorted(r.randint(0, 60) for _ in range(n))))(r.randint(3, 14)), '''
f, T, n = map(int, input().split())
bad, opened, wasted = 0, None, 0
for _ in range(n):
    t, state = input().split()
    t = int(t)
    if opened is not None and t - opened < T:
        print("backup")
    elif state == "up":
        bad, opened = 0, None
        print("main")
    else:
        bad += 1
        wasted += 1
        if opened is not None or bad >= f:
            opened = t
        print("main>backup")
print(wasted)
''')


def _tro_ly(r):
    d = r.randint(2, 6)
    q = r.randint(2, 5)
    return (f"{d} {q} {r.randint(1, 2)}\n" + "\n".join(f"k{i} {r.choice(['all', 'all', 'staff', 'manager'])} {_tu(r, r.randint(3, 7), _KHO)}" for i in range(d)) + "\n"
            + "\n".join(f"{r.choice(['guest', 'staff', 'manager'])} {r.choice(['k0', 'k1', 'none'])} {_tu(r, r.randint(1, 4), _KHO)}" for _ in range(q)))


nc("lm_tro_ly", "ai_du_an", 3, ("Trợ lý tra cứu có phân quyền và bộ chấm", "A support assistant with access control and evals"),
   ("Ghép các mảnh thành một hệ thống nhỏ. Với mỗi câu hỏi: chỉ xét tài liệu người hỏi được xem (all: mọi người; staff: staff và manager; manager: chỉ manager); điểm của tài liệu là số từ khác nhau chung với câu hỏi; lấy tài liệu điểm cao nhất, bằng nhau thì tài liệu đứng trước; điểm nhỏ hơn m thì trả lời none thay vì đoán. Sau đó chấm: so với tài liệu mong đợi.",
    "Put the pieces together into a small system. For each question: consider only documents the asker may read (all: everyone; staff: staff and manager; manager: manager only); a document's score is the number of distinct words it shares with the question; take the highest, ties going to the earlier document; if the score is below m, answer none instead of guessing. Then grade it against the expected document."),
   ("Dòng 1: d q m. Sau đó d dòng: tên tài liệu, quyền, nội dung. Rồi q dòng: vai (guest, staff hoặc manager), tài liệu mong đợi hoặc none, câu hỏi. Mọi từ là chữ thường.", "Line 1: d q m. Then d lines: document name, access, text. Then q lines: role (guest, staff or manager), expected document or none, question. All words are lowercase."),
   ("Mỗi câu hỏi một dòng: PASS hoặc FAIL, tài liệu được chọn. Dòng cuối: số câu đúng/tổng, rồi số câu trả lời bịa (đáng lẽ none mà vẫn chọn một tài liệu).", "One line per question: PASS or FAIL and the chosen document. Last line: right/total, then the made-up answers (none was expected but a document was chosen)."),
   [("3 4 2\npay manager manager salary table\nleave staff annual leave days\nvpn all fix vpn error\nguest none annual leave days\nstaff leave how many annual leave days\nmanager pay salary table\nguest none vpn price", "PASS none\nPASS leave\nPASS pay\nPASS none\n4/4 0")],
   ["1 1 1\na all x\nguest none x", "2 1 1\na all x y\nb all x y\nguest b x y"],
   [("Lọc quyền trước khi tìm, không phải sau: tài liệu cấm không được chạm tới prompt.", "Filter by access before searching, not after: a forbidden document must never reach the prompt."),
    ("Đổi m để thấy đánh đổi: m lớn thì ít bịa hơn nhưng hay từ chối oan.", "Change m to see the trade-off: a larger m makes fewer things up but refuses good questions more often.")],
   _tro_ly, '''
d, q, m = map(int, input().split())
docs = []
for _ in range(d):
    name, access, *words = input().split()
    docs.append((name, access, set(words)))
MAY_READ = {"guest": ["all"], "staff": ["all", "staff"], "manager": ["all", "staff", "manager"]}
right = made_up = 0
for _ in range(q):
    role, expected, *words = input().split()
    chosen, best = "none", m - 1
    for name, access, text in docs:
        score = len(text & set(words))
        if access in MAY_READ[role] and score > best:
            chosen, best = name, score
    ok = chosen == expected
    right += ok
    made_up += expected == "none" and not ok
    print("PASS" if ok else "FAIL", chosen)
print(f"{right}/{q}", made_up)
''')
