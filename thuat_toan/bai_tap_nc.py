"""
BÀI TẬP CHO NGƯỜI MỚI, KHOA HỌC MÁY TÍNH VÀ AN NINH MẠNG

Cùng khuôn và cùng cách chấm với bai_tap_tt.py; mỗi bài gắn với một bài học trong mon.MUC.
Đề, input, output, gợi ý viết thành cặp (tiếng Việt, tiếng Anh). Bài nhúng nằm ở bai_tap_nhung.py.
"""

import base64
import json

from .bai_tap import BAI_TAP, _so
from .bai_tap_tt import _tt
from .dich import them


def nc(khoa, bai, muc, ten, de, vao, ra, mau, khac, goi_y, sinh, loi_giai, c=None):
    """khac: các input đặc biệt; c: lời giải mẫu bằng C, chỉ bài nhúng có."""
    _tt(khoa, bai, muc, them(*ten), them(*de), them(*vao), them(*ra), mau, khac, [them(*g) for g in goi_y], sinh, loi_giai, dau="")
    if c:
        BAI_TAP[khoa]["c"] = c.strip("\n")


# ==============================================================================
# BẮT ĐẦU TỪ CON SỐ 0
# ==============================================================================
nc("cn_dong_ho", "cb_phep_tinh", 1, ("Đổi giây ra giờ phút giây", "Seconds to hours, minutes, seconds"),
   ("Đồng hồ bấm giờ chỉ đếm số giây. Hãy viết lại theo dạng giờ:phút:giây, phút và giây luôn có hai chữ số.",
    "A stopwatch only counts seconds. Rewrite the time as hours:minutes:seconds, with two digits for minutes and seconds."),
   ("Một số nguyên s (0 ≤ s ≤ 10⁶).", "One integer s (0 ≤ s ≤ 10⁶)."),
   ("Thời gian dạng giờ:phút:giây. Giờ không thêm số 0 ở đầu.", "The time as hours:minutes:seconds. Do not pad the hours."),
   [("3661", "1:01:01"), ("59", "0:00:59")], ["0", "3600", "86399", "1000000"],
   [("Số giờ là phần nguyên của s chia 3600.", "The hours are the integer part of s divided by 3600."),
    ("Phần dư của phép chia đó lại chia 60 ra phút, còn dư là giây.", "Divide the remainder by 60 to get the minutes; what is left is the seconds.")],
   lambda r: str(r.randint(0, 10 ** r.randint(2, 6))), '''
s = int(input())
print(f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}")
''')

nc("cn_ky_tu", "cb_chuoi", 1, ("Đếm các loại ký tự trong mật khẩu", "Count the kinds of characters in a password"),
   ("Trang đăng ký muốn cho người dùng thấy mật khẩu của họ có gì. Đếm chữ hoa, chữ thường, chữ số và các ký tự còn lại.",
    "A sign-up page shows what a password is made of. Count the uppercase letters, lowercase letters, digits and all other characters."),
   ("Một dòng không có dấu cách, dài 1 đến 50 ký tự ASCII.", "One line without spaces, 1 to 50 ASCII characters."),
   ("Bốn số trên một dòng: chữ hoa, chữ thường, chữ số, ký tự khác.", "Four numbers on one line: uppercase, lowercase, digits, others."),
   [("Ha-Noi2026!", "2 3 4 2")], ["abc", "ABC", "2026", "!@#", "aB3$"],
   [("Đi qua từng ký tự và hỏi nó thuộc loại nào.", "Go through the characters and ask which kind each one is."),
    ("Python có isupper(), islower() và isdigit().", "Python has isupper(), islower() and isdigit().")],
   lambda r: "".join(r.choice("ABCXYZabcxyz0123456789!@#$%-_") for _ in range(r.randint(1, 30))), '''
s = input()
hoa = sum(c.isupper() for c in s)
thuong = sum(c.islower() for c in s)
so = sum(c.isdigit() for c in s)
print(hoa, thuong, so, len(s) - hoa - thuong - so)
''')

nc("cn_tien_dien", "cb_if", 1, ("Tiền điện bậc thang", "Tiered electricity bill"),
   ("Bảng giá ví dụ: 50 số đầu 1800 đồng một số, 50 số tiếp theo 1900 đồng, 100 số tiếp theo 2200 đồng, từ số 201 trở đi 2600 đồng. Tính tiền phải trả.",
    "Example price list: the first 50 kWh cost 1800 each, the next 50 cost 1900, the next 100 cost 2200, and everything from kWh 201 costs 2600. Work out the bill."),
   ("Số điện đã dùng n (0 ≤ n ≤ 5000).", "The kWh used, n (0 ≤ n ≤ 5000)."), ("Số tiền.", "The amount to pay."),
   [("120", "229000")], ["0", "50", "51", "100", "101", "200", "201"],
   [("Mỗi bậc chỉ tính tiền cho phần nằm trong bậc đó.", "Each tier charges only for the part that falls inside it."),
    ("Phần nằm trong bậc là min(số còn lại, độ rộng của bậc).", "The part inside a tier is min(what is left, width of the tier).")],
   lambda r: str(r.randint(0, r.choice((60, 250, 5000)))), '''
n = int(input())
tien = 0
for rong, gia in ((50, 1800), (50, 1900), (100, 2200), (n, 2600)):
    dung = min(n, rong)
    tien += dung * gia
    n -= dung
print(tien)
''')

nc("cn_doan_so", "cb_while", 1, ("Máy đoán số", "The number-guessing machine"),
   ("Bạn nghĩ một số từ 1 đến n. Máy luôn đoán số ở giữa đoạn còn lại (làm tròn xuống), bạn trả lời lớn hơn, nhỏ hơn hay đúng. In các số máy đã đoán.",
    "You think of a number from 1 to n. The computer always guesses the middle of the remaining range, rounded down, and you answer higher, lower or correct. Print the guesses."),
   ("Hai số n và x (1 ≤ x ≤ n ≤ 10⁹).", "Two integers n and x (1 ≤ x ≤ n ≤ 10⁹)."), ("Các số đã đoán theo thứ tự, số cuối cùng là x.", "The guesses in order; the last one is x."),
   [("10 7", "5 8 6 7")], ["1 1", "2 2", "1000000000 1", "1000000000 1000000000"],
   [("Giữ hai biến: đầu và cuối của đoạn còn có thể chứa x.", "Keep two variables: the start and end of the range that can still hold x."),
    ("Đoán nhỏ quá thì đầu = giữa + 1; đoán lớn quá thì cuối = giữa - 1.", "If the guess is too small, start = middle + 1; if it is too large, end = middle - 1.")],
   lambda r: (lambda n: f"{n} {r.randint(1, n)}")(r.randint(1, 10 ** r.randint(1, 9))), '''
n, x = map(int, input().split())
dau, cuoi = 1, n
doan = []
while not doan or doan[-1] != x:
    giua = (dau + cuoi) // 2
    doan.append(giua)
    if giua < x:
        dau = giua + 1
    else:
        cuoi = giua - 1
print(*doan)
''')

nc("cn_fizzbuzz", "cb_for", 1, ("Đếm số theo luật", "Counting with rules"),
   ("Đếm từ 1 đến n. Số chia hết cho 3 thì in Fizz, chia hết cho 5 thì in Buzz, chia hết cho cả hai thì in FizzBuzz, còn lại in chính số đó. Đây là câu hỏi mở đầu quen thuộc khi phỏng vấn.",
    "Count from 1 to n. Print Fizz for multiples of 3, Buzz for multiples of 5, FizzBuzz for multiples of both, and the number itself otherwise. It is a well-known opening interview question."),
   ("Số nguyên n (1 ≤ n ≤ 100).", "An integer n (1 ≤ n ≤ 100)."), ("n dòng.", "n lines."),
   [("5", "1\n2\nFizz\n4\nBuzz")], ["1", "15", "30"],
   [("Nên hỏi điều kiện chia hết cho cả hai trước.", "Test for divisibility by both first."), ("Hoặc ghép chữ: thêm Fizz, rồi thêm Buzz, xâu rỗng thì in số.", "Or build a string: add Fizz, then add Buzz, and print the number if it is still empty.")],
   lambda r: str(r.randint(1, 60)), '''
for i in range(1, int(input()) + 1):
    print("Fizz" * (i % 3 == 0) + "Buzz" * (i % 5 == 0) or i)
''')

nc("cn_dem_tu", "cb_tu_dien", 2, ("Từ nào được nhắc nhiều nhất?", "Which words come up most?"),
   ("Đếm số lần xuất hiện của từng từ, không phân biệt hoa thường, rồi xếp từ nhiều tới ít. Hai từ bằng nhau thì theo thứ tự bảng chữ cái.",
    "Count how often each word appears, ignoring case, and sort from most to least frequent. Words with equal counts go in alphabetical order."),
   ("Một dòng gồm 1 đến 100 từ chỉ có chữ cái không dấu, cách nhau bởi dấu cách.", "One line of 1 to 100 words made of plain letters, separated by spaces."),
   ("Mỗi dòng một từ viết thường và số lần của nó.", "One lowercase word and its count per line."),
   [("the cat and the dog and The bird", "the 3\nand 2\nbird 1\ncat 1\ndog 1")], ["a", "b a B A", "x x x"],
   [("Từ điển: khoá là từ, giá trị là số lần.", "Use a dictionary: the key is the word, the value is the count."),
    ("Sắp xếp theo cặp (âm số lần, từ).", "Sort by the pair (minus the count, word).")],
   lambda r: " ".join(r.choice("led pin Led bus Bus clock data DATA code byte".split()) for _ in range(r.randint(1, 30))), '''
dem = {}
for tu in input().lower().split():
    dem[tu] = dem.get(tu, 0) + 1
for tu in sorted(dem, key=lambda t: (-dem[t], t)):
    print(tu, dem[tu])
''')

nc("cn_vao_ban", "cb_ngoai_le", 2, ("Cộng một tệp số có dòng hỏng", "Sum a file with broken lines"),
   ("Tệp nhập tay thường có dòng gõ sai. Cộng các dòng là số nguyên, đếm các dòng không phải số nguyên, và chương trình không được dừng giữa chừng.",
    "Hand-typed files often contain bad lines. Add up the lines that are integers, count the lines that are not, and never stop half-way."),
   ("Dòng đầu là n (1 ≤ n ≤ 50), sau đó là n dòng không rỗng. Số nguyên hợp lệ gồm các chữ số, có thể có dấu - ở đầu.", "The first line is n (1 ≤ n ≤ 50), followed by n non-empty lines. A valid integer is made of digits with an optional leading minus sign."),
   ("Tổng các số hợp lệ và số dòng hỏng.", "The sum of the valid numbers and the number of bad lines."),
   [("5\n10\nabc\n-3\n4.5\n7", "14 2")], ["1\nx", "1\n0", "3\n-\n--5\n12a"],
   [("Thử đổi bằng int() trong khối try.", "Try the conversion with int() inside a try block."), ("Khối except ValueError tăng số dòng hỏng rồi đi tiếp.", "In except ValueError, add one to the bad-line count and carry on.")],
   lambda r: (lambda n: f"{n}\n" + "\n".join(r.choice((str(r.randint(-999, 999)), str(r.randint(0, 99)), r.choice(("n/a", "3,5", "12a", "-", "O7")))) for _ in range(n)))(r.randint(1, 12)), '''
tong = hong = 0
for _ in range(int(input())):
    try:
        tong += int(input())
    except ValueError:
        hong += 1
print(tong, hong)
''')

nc("cn_so_chi_tieu", "cb_du_an", 2, ("Sổ chi tiêu theo lệnh", "Expense book with commands"),
   ("Viết phần lõi của một ứng dụng ghi chi tiêu. ADD nhóm tiền: ghi một khoản, các khoản được đánh số từ 1. DEL i: xoá khoản số i (nếu còn). SUM nhóm: in tổng của nhóm đó. SUM ALL: in tổng mọi khoản.",
    "Write the core of an expense tracker. ADD group amount records an item; items are numbered from 1. DEL i removes item i if it still exists. SUM group prints the total of that group. SUM ALL prints the total of everything."),
   ("Dòng đầu là n (1 ≤ n ≤ 100), sau đó là n lệnh. Tên nhóm chỉ có chữ thường.", "The first line is n (1 ≤ n ≤ 100), followed by n commands. Group names are lowercase."),
   ("Mỗi lệnh SUM một dòng.", "One line per SUM command."),
   [("6\nADD food 30\nADD bus 7\nADD food 25\nSUM food\nDEL 1\nSUM ALL", "55\n32")], ["1\nSUM ALL", "4\nADD a 5\nDEL 1\nDEL 1\nSUM a", "2\nDEL 9\nSUM x"],
   [("Từ điển từ số thứ tự tới (nhóm, tiền) làm cho việc xoá rất dễ.", "A dictionary from item number to (group, amount) makes deleting easy."), ("Số thứ tự không được dùng lại sau khi xoá.", "Do not reuse a number after its item is deleted.")],
   lambda r: (lambda n: f"{n + 1}\n" + "\n".join(r.choice((f"ADD {r.choice('food bus book'.split())} {r.randint(1, 99)}",) * 3 + (f"DEL {r.randint(1, 8)}", f"SUM {r.choice('food bus book ALL'.split())}")) for _ in range(n)) + "\nSUM ALL")(r.randint(3, 20)), '''
khoan, so = {}, 0
for _ in range(int(input())):
    lenh, *t = input().split()
    if lenh == "ADD":
        so += 1
        khoan[so] = (t[0], int(t[1]))
    elif lenh == "DEL":
        khoan.pop(int(t[0]), None)
    else:
        print(sum(tien for nhom, tien in khoan.values() if t[0] in ("ALL", nhom)))
''')


# ==============================================================================
# KHOA HỌC MÁY TÍNH VÀ PHỎNG VẤN
# ==============================================================================
def _goi_y_tu(r):
    tu = r.sample("car card care cat dog door do dot data date main map make".split(), r.randint(2, 10))
    hoi = [r.choice(tu)[:r.randint(1, 3)] for _ in range(3)] + ["z"]
    return f"{len(tu)}\n" + "\n".join(tu) + f"\n{len(hoi)}\n" + "\n".join(hoi)


def _cung_huong(r, n, m):
    cap = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
    return r.sample(cap, min(m, len(cap)))


def _do_thi_huong(r):
    n = r.randint(2, 9)
    c = _cung_huong(r, n, r.randint(1, 2 * n))
    return f"{n} {len(c)}\n" + "\n".join(f"{u} {v}" for u, v in c)


def _thu_gom(r):
    n = r.randint(2, 9)
    c = _cung_huong(r, n, r.randint(0, 2 * n))
    goc = r.sample(range(1, n + 1), r.randint(1, 2))
    return f"{n} {len(c)} {len(goc)}\n" + " ".join(map(str, goc)) + "".join(f"\n{u} {v}" for u, v in c)


def _raft(r):
    n, k = r.choice((3, 5, 7)), r.randint(1, 10)
    ky = sorted(r.randint(1, 4) for _ in range(k))
    khop = [k] + [r.randint(0, k) for _ in range(n - 1)]
    return f"{n} {k} {r.choice((ky[-1], ky[-1], 5))} {r.randint(0, min(sorted(khop)[n // 2], 3))}\n" + " ".join(map(str, ky)) + "\n" + " ".join(map(str, khop))


def _thang_tu(r):
    tu = sorted({a + b + c for a in "bcd" for b in "aou" for c in "gt" if r.random() < 0.65} | {"bat"})
    return f"{len(tu)}\n" + " ".join(tu) + "\nbat " + r.choice([t for t in tu if t != "bat"] or ["bat"])


def _luong(r):
    n = r.randint(2, 7)
    c = _cung_huong(r, n, r.randint(1, 3 * n))
    return f"{n} {len(c)}\n" + "\n".join(f"{u} {v} {r.randint(1, 20)}" for u, v in c)


def _phien_ban(r):
    def mot():
        s = ".".join(str(r.choice((0, 1, 2, 9, 10))) for _ in range(3))
        return s + ("-" + r.choice(("alpha", "alpha.1", "alpha.beta", "beta", "beta.2", "beta.11", "rc.1")) if r.random() < 0.5 else "")
    ds = list({mot() for _ in range(r.randint(1, 10))})
    return f"{len(ds)}\n" + "\n".join(sorted(ds, key=lambda _: r.random()))


def _vong_bam(r):
    may = r.sample(range(0, 1000), r.randint(2, 7))
    khoa = r.sample(range(0, 1000), r.randint(1, 15))
    return f"{len(may)} {len(khoa)} {r.randint(1, len(may))}\n{' '.join(map(str, may))}\n{' '.join(map(str, khoa))}"


nc("cp_lru", "pv_mo_rong", 2, ("Bộ đệm LRU", "LRU cache"),
   ("Bộ đệm chỉ chứa được c khoá. Khi đầy mà phải thêm khoá mới, bỏ khoá lâu nhất chưa được dùng. GET k in giá trị hoặc -1; PUT k v ghi giá trị. Cả hai lệnh đều tính là một lần dùng (GET trượt thì không).",
    "A cache holds at most c keys. When it is full and a new key arrives, drop the key that has gone unused the longest. GET k prints the value or -1; PUT k v stores a value. Both count as a use, except a GET that misses."),
   ("Dòng đầu: c và n (1 ≤ c ≤ 100, 1 ≤ n ≤ 500). Sau đó n lệnh; khoá và giá trị là số nguyên không âm.", "First line: c and n (1 ≤ c ≤ 100, 1 ≤ n ≤ 500). Then n commands; keys and values are non-negative integers."),
   ("Mỗi lệnh GET một dòng.", "One line per GET."),
   [("2 6\nPUT 1 10\nPUT 2 20\nGET 1\nPUT 3 30\nGET 2\nGET 3", "10\n-1\n30")], ["1 4\nPUT 1 1\nPUT 1 2\nGET 1\nGET 9", "2 5\nPUT 1 1\nPUT 2 2\nPUT 1 5\nPUT 3 3\nGET 2"],
   [("Từ điển của Python nhớ thứ tự thêm vào: xoá rồi thêm lại sẽ đưa khoá xuống cuối.", "A Python dictionary remembers insertion order: delete and re-insert moves a key to the end."),
    ("Trong C++ hãy dùng bảng băm trỏ tới nút của danh sách liên kết đôi, mỗi lệnh tốn O(1).", "In C++, use a hash table pointing at nodes of a doubly linked list, so every command is O(1).")],
   lambda r: (lambda n: f"{r.randint(1, 4)} {n + 1}\n" + "\n".join(r.choice((f"PUT {r.randint(1, 6)} {r.randint(0, 99)}", f"GET {r.randint(1, 6)}")) for _ in range(n)) + "\nGET 1")(r.randint(4, 30)), '''
c, n = map(int, input().split())
nho = {}
for _ in range(n):
    lenh, k, *v = input().split()
    if lenh == "GET":
        if k in nho:
            nho[k] = nho.pop(k)
        print(nho.get(k, -1))
    else:
        nho.pop(k, None)
        if len(nho) == c:
            del nho[next(iter(nho))]
        nho[k] = v[0]
''')

nc("cp_goi_y_tu", "pv_trie", 2, ("Gợi ý khi gõ", "Autocomplete"),
   ("Ô tìm kiếm có một từ điển. Với mỗi phần đầu đã gõ, cho biết có bao nhiêu từ bắt đầu bằng nó và từ đứng đầu theo bảng chữ cái.",
    "A search box has a dictionary. For each typed prefix, tell how many words start with it and which of them comes first alphabetically."),
   ("Số từ n, n từ khác nhau mỗi từ một dòng; số câu hỏi q, q phần đầu mỗi phần một dòng (n, q ≤ 1000, chỉ chữ thường).", "The number of words n, then n distinct words, one per line; the number of queries q, then q prefixes, one per line (n, q ≤ 1000, lowercase only)."),
   ("Mỗi câu hỏi một dòng: số từ và từ đầu tiên, hoặc 0 - nếu không có.", "One line per query: the count and the first word, or 0 - if there is none."),
   [("4\ncar\ncard\ncat\ndog\n3\nca\ndo\nx", "3 car\n1 dog\n0 -")], ["1\na\n2\na\nab"],
   [("Trong trie, mỗi nút giữ số từ đi qua nó và từ nhỏ nhất đi qua nó.", "In a trie, let every node keep the number of words passing through it and the smallest of them."),
    ("Hoặc sắp xếp từ điển rồi tìm nhị phân: các từ chung phần đầu nằm liền nhau.", "Or sort the dictionary and use binary search: words with a common prefix are neighbours.")],
   _goi_y_tu, '''
goc = {}
for _ in range(int(input())):
    tu = input()
    nut = goc
    for chu in tu:
        nut = nut.setdefault(chu, {"dem": 0, "nho": tu})
        nut["dem"] += 1
        nut["nho"] = min(nut["nho"], tu)
for _ in range(int(input())):
    nut = goc
    for chu in input():
        nut = nut.get(chu, {})
    print(nut.get("dem", 0), nut.get("nho", "-"))
''')

nc("cp_huffman", "pv_thong_tin", 2, ("Nén được bao nhiêu bit?", "How many bits after compression?"),
   ("Mã Huffman cho ký tự hay gặp mã ngắn. Tính tổng số bit của một xâu sau khi mã hoá, không kể bảng mã. Nếu xâu chỉ có một loại ký tự, mỗi ký tự tốn 1 bit.",
    "Huffman coding gives frequent characters short codes. Compute the total bits of a string after encoding, not counting the code table. If the string has only one kind of character, each one costs 1 bit."),
   ("Một dòng không có dấu cách, 1 đến 1000 ký tự.", "One line without spaces, 1 to 1000 characters."), ("Số bit trước khi nén (8 bit mỗi ký tự) và sau khi nén.", "The bits before compression (8 per character) and after."),
   [("aaaabbc", "56 10")], ["z", "zzzz", "abcd", "abababab"],
   [("Ghép hai nhóm ít gặp nhất, lặp lại tới khi còn một nhóm.", "Merge the two least frequent groups, and repeat until one group is left."), ("Tổng số bit bằng tổng trọng số của mọi lần ghép, không cần dựng cây.", "The total equals the sum of the weights of all merges, so no tree is needed.")],
   lambda r: "".join(r.choice("aaaaabbbccdefg"[:r.randint(5, 14)]) for _ in range(r.randint(1, 40))), '''
import heapq
s = input()
q = [s.count(x) for x in set(s)]
heapq.heapify(q)
bit = len(s) if len(q) == 1 else 0
while len(q) > 1:
    x = heapq.heappop(q) + heapq.heappop(q)
    bit += x
    heapq.heappush(q, x)
print(8 * len(s), bit)
''')

nc("cp_utf8", "pv_unicode", 2, ("Mã hoá UTF-8 bằng tay", "Encode UTF-8 by hand"),
   ("UTF-8 dùng 1 byte cho mã tới 7F, 2 byte tới 7FF, 3 byte tới FFFF, 4 byte tới 10FFFF. Byte đầu cho biết độ dài, các byte sau có dạng 10xxxxxx. Hãy tự tính các byte.",
    "UTF-8 uses 1 byte for code points up to 7F, 2 up to 7FF, 3 up to FFFF and 4 up to 10FFFF. The first byte tells the length and the following bytes look like 10xxxxxx. Work out the bytes yourself."),
   ("Các mã Unicode viết hệ 16, cách nhau bởi dấu cách (không có mã D800–DFFF).", "Unicode code points in hexadecimal, separated by spaces (none in D800–DFFF)."),
   ("Mỗi mã một dòng: các byte viết hệ 16, hai chữ số hoa.", "One line per code point: its bytes as two uppercase hexadecimal digits each."),
   [("41 1EC7 1F600", "41\nE1 BB 87\nF0 9F 98 80")], ["0 7F 80 7FF 800 FFFF 10000 10FFFF"],
   [("Cắt mã thành từng nhóm 6 bit từ bên phải.", "Cut the code point into groups of 6 bits from the right."), ("Byte đầu của dạng 3 byte là 1110xxxx, tức 0xE0 cộng phần bit còn lại.", "The first byte of the 3-byte form is 1110xxxx: 0xE0 plus the remaining bits.")],
   lambda r: " ".join(f"{x:X}" for x in (r.randint(0, r.choice((0x7F, 0x7FF, 0xD7FF, 0x10FFFF))) for _ in range(r.randint(1, 6))) if not 0xD800 <= x <= 0xDFFF) or "41", '''
for x in input().split():
    x = int(x, 16)
    if x < 0x80:
        b = [x]
    else:
        n = 2 if x < 0x800 else 3 if x < 0x10000 else 4
        b = [0x80 | x >> 6 * i & 0x3F for i in range(n - 1)]
        b.append((0xF00 >> n & 0xFF) | x >> 6 * (n - 1))
    print(*(f"{y:02X}" for y in reversed(b)))
''')

nc("cp_lap_dai", "pv_xau", 3, ("Đoạn lặp lại dài nhất", "Longest repeated piece"),
   ("Tìm đoạn dài nhất xuất hiện ít nhất hai lần trong một chuỗi gen (hai lần có thể chồng lên nhau). Nhiều đoạn cùng dài thì lấy đoạn nhỏ nhất theo bảng chữ cái.",
    "Find the longest piece that occurs at least twice in a gene string; the two occurrences may overlap. If several are equally long, take the alphabetically smallest."),
   ("Một dòng gồm 1 đến 2000 chữ thường.", "One line of 1 to 2000 lowercase letters."), ("Đoạn tìm được, hoặc NONE.", "The piece found, or NONE."),
   [("banana", "ana")], ["a", "abc", "aaaa", "abcabd"],
   [("Sắp xếp mọi hậu tố của chuỗi.", "Sort all suffixes of the string."), ("Hai lần xuất hiện của đoạn dài nhất là phần đầu chung của hai hậu tố đứng cạnh nhau.", "The two occurrences of the longest piece are the common prefix of two neighbouring suffixes.")],
   lambda r: "".join(r.choice("acgt"[:r.randint(2, 4)]) for _ in range(r.randint(1, 25))), '''
from os.path import commonprefix
s = input()
hau_to = sorted(s[i:] for i in range(len(s)))
tot = ""
for a, b in zip(hau_to, hau_to[1:]):
    chung = commonprefix([a, b])
    if len(chung) > len(tot):
        tot = chung
print(tot or "NONE")
''')

nc("cp_scc", "pv_scc", 3, ("Nhóm trang web trỏ vòng về nhau", "Web pages that link back to each other"),
   ("Mỗi liên kết là một cung có hướng. Hai trang cùng nhóm khi đi được từ trang này sang trang kia và ngược lại. Đếm số nhóm và cỡ của nhóm lớn nhất.",
    "Each link is a directed edge. Two pages are in the same group when you can travel from either one to the other. Count the groups and give the size of the largest."),
   ("Dòng đầu: n và m (n ≤ 1000, m ≤ 5000). Sau đó m dòng u v: trang u trỏ tới trang v.", "First line: n and m (n ≤ 1000, m ≤ 5000). Then m lines u v: page u links to page v."),
   ("Số nhóm và cỡ nhóm lớn nhất.", "The number of groups and the size of the largest."),
   [("5 5\n1 2\n2 3\n3 1\n3 4\n4 5", "3 3")], ["2 1\n1 2", "2 2\n1 2\n2 1"],
   [("Kosaraju: duyệt sâu một lần để lấy thứ tự kết thúc.", "Kosaraju: run depth-first search once to get the finishing order."), ("Duyệt lần hai trên đồ thị đảo chiều, theo thứ tự kết thúc muộn nhất trước.", "Search the reversed graph, taking the latest finished vertex first.")],
   _do_thi_huong, '''
n, m = map(int, input().split())
di, ve = [[] for _ in range(n + 1)], [[] for _ in range(n + 1)]
for _ in range(m):
    u, v = map(int, input().split())
    di[u].append(v)
    ve[v].append(u)

def duyet(goc, ke, qua):
    qua.add(goc)
    xep, xong = [(goc, iter(ke[goc]))], []
    while xep:
        u, con = xep[-1]
        v = next((x for x in con if x not in qua), None)
        if v is None:
            xong.append(u)
            xep.pop()
        else:
            qua.add(v)
            xep.append((v, iter(ke[v])))
    return xong

thu_tu, qua = [], set()
for u in range(1, n + 1):
    if u not in qua:
        thu_tu += duyet(u, di, qua)
qua = set()
nhom = [len(duyet(u, ve, qua)) for u in reversed(thu_tu) if u not in qua]
print(len(nhom), max(nhom))
''')

nc("cp_bao_loi", "pv_bao_loi", 3, ("Hàng rào ngắn nhất quanh vườn", "The shortest fence around a garden"),
   ("Căng một sợi dây quanh mọi cây trong vườn. In số góc của hàng rào và hai lần diện tích bên trong (luôn là số nguyên). Cây nằm giữa cạnh không tính là góc.",
    "Stretch a rope around all the trees in a garden. Print the number of corners of the fence and twice the area inside (always an integer). A tree in the middle of a side is not a corner."),
   ("Số cây n (3 ≤ n ≤ 1000), sau đó n dòng x y nguyên, các cây khác nhau và không cùng nằm trên một đường thẳng.", "The number of trees n (3 ≤ n ≤ 1000), then n lines of integers x y. The trees are distinct and not all on one line."),
   ("Số góc và hai lần diện tích.", "The number of corners and twice the area."),
   [("6\n0 0\n4 0\n4 3\n0 3\n2 1\n2 0", "4 24")], ["3\n0 0\n1 0\n0 1", "5\n0 0\n2 0\n4 0\n4 4\n2 2"],
   [("Sắp xếp các điểm theo x rồi y, dựng nửa dưới và nửa trên riêng.", "Sort the points by x then y, and build the lower and upper halves separately."), ("Bỏ điểm giữa khi tích có hướng của hai cạnh ≤ 0.", "Remove the middle point when the cross product of the two sides is ≤ 0.")],
   lambda r: (lambda d: f"{len(d)}\n" + "\n".join(f"{x} {y}" for x, y in sorted(d, key=lambda _: r.random())))({(0, 0), (r.randint(1, 9), 0), (0, r.randint(1, 9))} | {(r.randint(-9, 9), r.randint(-9, 9)) for _ in range(r.randint(0, 12))}), '''
def lech(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def nua(diem):
    kq = []
    for p in diem:
        while len(kq) > 1 and lech(kq[-2], kq[-1], p) <= 0:
            kq.pop()
        kq.append(p)
    return kq[:-1]

d = sorted(tuple(map(int, input().split())) for _ in range(int(input())))
rao = nua(d) + nua(d[::-1])
print(len(rao), sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(rao, rao[1:] + rao[:1])))
''')

nc("cp_crt", "pv_so_hoc", 2, ("Đếm quân bằng số dư", "Counting soldiers by remainders"),
   ("Xếp quân thành hàng 3 thì dư 2, hàng 5 dư 3, hàng 7 dư 2: có ít nhất bao nhiêu người? Giải cho các hàng bất kỳ, đôi một nguyên tố cùng nhau.",
    "Lined up in threes, 2 soldiers are left over; in fives, 3; in sevens, 2. What is the smallest possible number? Solve it for any row sizes that are pairwise coprime."),
   ("Số cách xếp k (1 ≤ k ≤ 6), sau đó k dòng m a: xếp hàng m thì dư a. Tích các m không quá 10¹².", "The number of arrangements k (1 ≤ k ≤ 6), then k lines m a: rows of m leave a over. The product of all m is at most 10¹²."),
   ("Số nguyên không âm nhỏ nhất thoả mọi điều kiện.", "The smallest non-negative integer that satisfies everything."),
   [("3\n3 2\n5 3\n7 2", "23")], ["1\n10 7", "2\n999983 5\n1000003 5", "2\n4 0\n9 0"],
   [("Giữ x đúng với các hàng đã xét và bước nhảy M bằng tích của chúng.", "Keep an x that satisfies the rows so far, and a step M equal to their product."), ("Cần t sao cho x + M·t ≡ a (mod m): dùng nghịch đảo của M theo mod m.", "You need t with x + M·t ≡ a (mod m): use the inverse of M modulo m.")],
   lambda r: (lambda ms: f"{len(ms)}\n" + "\n".join(f"{m} {r.randint(0, m - 1)}" for m in ms))(r.sample((4, 9, 5, 7, 11, 13, 17, 101), r.randint(1, 5))), '''
x, M = 0, 1
for _ in range(int(input())):
    m, a = map(int, input().split())
    x += M * ((a - x) * pow(M, -1, m) % m)
    M *= m
print(x)
''')

nc("cp_thu_gom", "pv_gc", 3, ("Rác mà đếm tham chiếu bỏ sót", "Garbage that reference counting misses"),
   ("Các đối tượng trỏ tới nhau, một số được biến gốc giữ. Thu gom kiểu đánh dấu và quét dọn mọi đối tượng không tới được từ gốc. Đếm tham chiếu chỉ dọn được đối tượng khi không còn ai trỏ tới, nên các vòng khép kín bị rò. In cả hai danh sách.",
    "Objects point at each other and some are held by root variables. Mark and sweep frees everything unreachable from the roots. Reference counting frees an object only when nothing points at it, so closed loops leak. Print both lists."),
   ("Dòng đầu: n, m, g (n ≤ 100). Dòng hai: g đối tượng gốc. Sau đó m dòng u v: u trỏ tới v.", "First line: n, m, g (n ≤ 100). Second line: the g root objects. Then m lines u v: u points at v."),
   ("Dòng 1: các đối tượng là rác, tăng dần. Dòng 2: các đối tượng mà đếm tham chiếu để rò, tăng dần. Danh sách rỗng thì in 0.", "Line 1: the garbage objects in increasing order. Line 2: the ones reference counting leaks, in increasing order. Print 0 for an empty list."),
   [("6 5 1\n1\n1 2\n3 4\n4 3\n4 5\n6 2", "3 4 5 6\n3 4 5")], ["1 0 1\n1", "3 2 1\n1\n2 3\n3 2"],
   [("Phần một là duyệt đồ thị từ các gốc.", "The first part is a graph search from the roots."), ("Phần hai: lặp lại việc xoá đối tượng không phải gốc có số tham chiếu bằng 0 và trừ số đếm của các đối tượng nó trỏ tới.", "For the second, repeatedly delete non-root objects with a count of 0, lowering the counts of what they point at.")],
   _thu_gom, '''
n, m, g = map(int, input().split())
goc = set(map(int, input().split()))
ke = [[] for _ in range(n + 1)]
dem = [0] * (n + 1)
for _ in range(m):
    u, v = map(int, input().split())
    ke[u].append(v)
    dem[v] += 1
song, cho = set(goc), list(goc)
while cho:
    for v in ke[cho.pop()]:
        if v not in song:
            song.add(v)
            cho.append(v)
rac = [u for u in range(1, n + 1) if u not in song]
xoa = [u for u in rac if dem[u] == 0]
for u in xoa:
    for v in ke[u]:
        dem[v] -= 1
        if dem[v] == 0 and v not in goc:
            xoa.append(v)
print(*rac or [0])
print(*[u for u in rac if u not in xoa] or [0])
''')

nc("cp_raft", "pv_dong_thuan", 3, ("Raft: chốt được tới bản ghi nào?", "Raft: how far can the leader commit?"),
   ("Trong Raft, trưởng nhóm chốt bản ghi N khi đa số máy đã có N và bản ghi N thuộc nhiệm kỳ hiện tại. Chốt N thì mọi bản ghi trước N cũng được chốt. Tính chỉ số chốt mới.",
    "In Raft, the leader commits entry N when a majority of servers hold N and entry N belongs to the current term. Committing N also commits everything before it. Find the new commit index."),
   ("Dòng đầu: số máy n (lẻ), số bản ghi k, nhiệm kỳ hiện tại T, chỉ số đã chốt C. Dòng hai: nhiệm kỳ của k bản ghi. Dòng ba: n số, chỉ số bản ghi cuối mà mỗi máy đã có (0 là chưa có gì).",
    "First line: servers n (odd), entries k, current term T, commit index C. Second line: the terms of the k entries. Third line: n numbers, the last entry each server holds (0 for none)."),
   ("Chỉ số chốt mới.", "The new commit index."),
   [("5 4 3 1\n1 1 3 3\n4 3 3 1 0", "3"), ("3 2 3 0\n1 2\n2 2 0", "0")], ["3 1 1 0\n1\n1 0 0", "3 3 2 1\n1 1 2\n3 3 3"],
   [("Sắp xếp các chỉ số giảm dần: phần tử giữa là chỗ xa nhất mà đa số đã có.", "Sort the indexes in decreasing order: the middle one is the furthest entry a majority holds."), ("Từ đó lùi về tới khi gặp bản ghi đúng nhiệm kỳ, nhưng không lùi qua C.", "Walk back from there to an entry of the current term, but not past C.")],
   _raft, '''
n, k, T, C = map(int, input().split())
ky = [0] + list(map(int, input().split()))
khop = sorted(map(int, input().split()))
N = khop[n // 2]
while N > C and ky[N] != T:
    N -= 1
print(max(N, C))
''')

nc("cp_thang_tu", "pv_do_thi", 2, ("Đổi từ từng chữ một", "Change a word one letter at a time"),
   ("Mỗi bước được đổi đúng một chữ và từ mới phải có trong từ điển. Tìm số bước ít nhất để đi từ từ đầu tới từ cuối.",
    "Each step changes exactly one letter, and the new word must be in the dictionary. Find the fewest steps from the first word to the last."),
   ("Số từ n (n ≤ 500), dòng gồm n từ khác nhau cùng độ dài, dòng cuối gồm từ đầu và từ cuối (đều có trong từ điển).", "The number of words n (n ≤ 500), a line of n distinct words of equal length, and a last line with the start and end words (both in the dictionary)."),
   ("Số bước, hoặc -1 nếu không đi được.", "The number of steps, or -1 if it is impossible."),
   [("5\nbat bag dag dog bug\nbat dog", "3")], ["1\nbat\nbat bat", "2\nbat dog\nbat dog"],
   [("Mỗi từ là một đỉnh; hai từ khác nhau đúng một chữ thì có cạnh.", "Each word is a vertex; two words that differ in exactly one letter share an edge."), ("Duyệt theo chiều rộng cho số bước ít nhất.", "Breadth-first search gives the fewest steps.")],
   _thang_tu, '''
input()
con = set(input().split())
dau, cuoi = input().split()
lop, buoc = {dau}, 0
while lop and cuoi not in lop:
    con -= lop
    lop = {t for t in con if any(sum(x != y for x, y in zip(t, s)) == 1 for s in lop)}
    buoc += 1
print(buoc if lop else -1)
''')

nc("cp_luong_max", "pv_quy_hoach_tt", 3, ("Băng thông tối đa giữa hai trung tâm", "Maximum bandwidth between two data centres"),
   ("Mạng gồm các đường truyền một chiều có băng thông giới hạn. Dữ liệu được chia ra nhiều đường. Tính tốc độ lớn nhất gửi được từ máy 1 tới máy n.",
    "A network is made of one-way links with limited bandwidth. Data may be split over many paths. Find the highest rate that can be sent from node 1 to node n."),
   ("Dòng đầu: n và m (2 ≤ n ≤ 50, m ≤ 500). Sau đó m dòng u v c: đường từ u tới v có băng thông c.", "First line: n and m (2 ≤ n ≤ 50, m ≤ 500). Then m lines u v c: a link from u to v with bandwidth c."),
   ("Tốc độ lớn nhất.", "The highest rate."),
   [("4 5\n1 2 10\n1 3 5\n2 3 15\n2 4 5\n3 4 10", "15")], ["2 1\n2 1 5", "3 2\n1 2 4\n2 3 9"],
   [("Tìm một đường còn chỗ, đẩy thêm dữ liệu, lặp lại tới khi hết đường.", "Find a path with spare capacity, push more data along it, and repeat until none is left."), ("Khi đẩy x qua u → v, cộng x vào chiều ngược v → u để sau này rút lại được.", "When you push x over u → v, add x to the reverse direction v → u so it can be undone later.")],
   _luong, '''
n, m = map(int, input().split())
con = [[0] * (n + 1) for _ in range(n + 1)]
for _ in range(m):
    u, v, c = map(int, input().split())
    con[u][v] += c
tong = 0
while True:
    cha, hang = {1: 0}, [1]
    for u in hang:
        for v in range(1, n + 1):
            if con[u][v] and v not in cha:
                cha[v] = u
                hang.append(v)
    if n not in cha:
        break
    duong, v = [], n
    while cha[v]:
        duong.append((cha[v], v))
        v = cha[v]
    x = min(con[u][v] for u, v in duong)
    for u, v in duong:
        con[u][v] -= x
        con[v][u] += x
    tong += x
print(tong)
''')

nc("cp_tram_sac", "pv_qhd", 2, ("Chọn trạm sạc quanh hồ", "Charging stations around a lake"),
   ("Các vị trí nằm vòng quanh hồ, mỗi vị trí có một mức lợi nhuận. Không được chọn hai vị trí kề nhau, và vị trí đầu kề vị trí cuối. Tính lợi nhuận lớn nhất.",
    "Sites lie in a circle around a lake, each with a profit. Two neighbouring sites cannot both be chosen, and the first is a neighbour of the last. Find the largest profit."),
   ("Số vị trí n (1 ≤ n ≤ 1000), dòng sau là n số nguyên không âm.", "The number of sites n (1 ≤ n ≤ 1000), then a line of n non-negative integers."), ("Lợi nhuận lớn nhất.", "The largest profit."),
   [("5\n8 4 2 9 7", "17")], ["1\n5", "2\n3 7", "3\n1 1 1"],
   [("Trên đường thẳng: tốt nhất tới i = max(tốt nhất tới i-1, tốt nhất tới i-2 cộng a[i]).", "On a line: best up to i = max(best up to i-1, best up to i-2 plus a[i])."), ("Vòng tròn: giải hai lần, một lần bỏ vị trí đầu, một lần bỏ vị trí cuối.", "For the circle, solve twice: once without the first site and once without the last.")],
   lambda r: (lambda n: f"{n}\n{_so(r, n, 0, 30)}")(r.randint(1, 14)), '''
def thang(a):
    truoc = nay = 0
    for x in a:
        truoc, nay = nay, max(nay, truoc + x)
    return nay

n = int(input())
a = list(map(int, input().split()))
print(a[0] if n == 1 else max(thang(a[1:]), thang(a[:-1])))
''')

nc("cp_tach_tu", "pv_bien_dich", 2, ("Bước đầu của trình biên dịch: tách từ", "The first step of a compiler: the lexer"),
   ("Tách một dòng mã thành các từ tố. NUM: dãy chữ số. ID: chữ cái hoặc _ rồi tới chữ cái, chữ số, _. KW: if, else, while, return. OP: ưu tiên ==, !=, <=, >=, &&, || rồi mới tới một ký tự khác.",
    "Split a line of code into tokens. NUM: a run of digits. ID: a letter or _ followed by letters, digits or _. KW: if, else, while, return. OP: prefer ==, !=, <=, >=, && and ||, then any single other character."),
   ("Một dòng mã, có thể có dấu cách.", "One line of code, possibly with spaces."), ("Mỗi từ tố một dòng: loại và nội dung.", "One token per line: its kind and its text."),
   [("if(x1>=10)y=y+1;", "KW if\nOP (\nID x1\nOP >=\nNUM 10\nOP )\nID y\nOP =\nID y\nOP +\nNUM 1\nOP ;")], ["a===b", "iffy = whiles", "12ab"],
   [("Ở mỗi vị trí, luôn lấy từ tố dài nhất có thể.", "At every position, take the longest token possible."), ("Đọc xong một tên mới kiểm tra nó có phải từ khoá.", "Check for a keyword only after reading the whole name.")],
   lambda r: "".join(r.choice(["x", "tong", "_t1", "if", "else", "while ", "return ", "7", "42", "==", "!=", "<=", ">=", "&&", "||", "=", "+", "*", "(", ")", ";", " ", " ", "<"]) for _ in range(r.randint(2, 18))) + ";", '''
import re
khuon = r"(?P<NUM>\\d+)|(?P<ID>[A-Za-z_]\\w*)|(?P<OP>[=!<>]=|&&|\\|\\||\\S)"
for m in re.finditer(khuon, input()):
    loai = m.lastgroup
    if m[0] in ("if", "else", "while", "return"):
        loai = "KW"
    print(loai, m[0])
''')

nc("cp_vong_bam", "pv_bang_bam", 2, ("Băm nhất quán: bớt một máy chủ", "Consistent hashing: remove one server"),
   ("Máy chủ và khoá đều nằm trên một vòng tròn vị trí 0 đến 999. Khoá thuộc về máy đầu tiên gặp khi đi theo chiều tăng (tính cả đúng vị trí), hết vòng thì quay lại đầu. Đếm số khoá của từng máy và số khoá phải chuyển khi một máy hỏng.",
    "Servers and keys sit on a circle of positions 0 to 999. A key belongs to the first server met going upwards, including its own position, wrapping round at the end. Count the keys of each server, and the keys that move when one server fails."),
   ("Dòng đầu: số máy n (2 ≤ n ≤ 100), số khoá k, máy bị hỏng h (đánh số từ 1). Dòng hai: vị trí n máy, khác nhau. Dòng ba: vị trí k khoá.", "First line: servers n (2 ≤ n ≤ 100), keys k, and the failed server h (numbered from 1). Second line: the n distinct server positions. Third line: the k key positions."),
   ("Dòng 1: số khoá của từng máy theo thứ tự nhập. Dòng 2: số khoá phải chuyển và máy nhận chúng.", "Line 1: the keys per server, in input order. Line 2: how many keys move and which server receives them."),
   [("3 5 2\n100 400 800\n50 150 400 401 900", "2 2 1\n2 3")], ["2 1 1\n0 999\n0", "2 2 2\n500 100\n600 50"],
   [("Sắp xếp vị trí máy rồi tìm nhị phân; vượt quá máy cuối thì về máy đầu.", "Sort the server positions and use binary search; past the last server, wrap to the first."), ("Chỉ khoá của máy hỏng phải chuyển, tất cả sang máy kế tiếp trên vòng.", "Only the failed server's keys move, all of them to the next server on the circle.")],
   _vong_bam, '''
from bisect import bisect_left
n, k, h = map(int, input().split())
vi_tri = list(map(int, input().split()))
vong = sorted(vi_tri)
dem = [0] * n
for x in map(int, input().split()):
    dem[vi_tri.index(vong[bisect_left(vong, x) % n])] += 1
print(*dem)
sau = vong[(vong.index(vi_tri[h - 1]) + 1) % n]
print(dem[h - 1], vi_tri.index(sau) + 1)
''')

nc("cp_bloom", "pv_ngau_nhien", 2, ("Bộ lọc Bloom trả lời nhầm", "When a Bloom filter gets it wrong"),
   ("Bộ lọc có m bit và k hàm băm (a·x + b) mod m. Thêm số x thì bật k bit; hỏi x thì trả lời có khi cả k bit đều bật. Bộ lọc không bao giờ báo thiếu nhưng có thể báo nhầm.",
    "A filter has m bits and k hash functions (a·x + b) mod m. Adding x sets k bits; asking for x answers yes when all k bits are set. A filter never misses a stored number but may raise a false alarm."),
   ("Dòng đầu: m, k. Sau đó k dòng a b. Tiếp theo một dòng các số đã thêm và một dòng các số cần hỏi.", "First line: m, k. Then k lines a b. Then a line of added numbers and a line of numbers to query."),
   ("Mỗi số cần hỏi một dòng: NO, YES, hoặc FALSE nếu bộ lọc báo có mà số đó chưa từng được thêm.", "One line per query: NO, YES, or FALSE if the filter says yes for a number that was never added."),
   [("10 2\n1 0\n3 1\n2 5\n2 7 6 12", "YES\nFALSE\nNO\nFALSE")], ["1 1\n1 0\n5\n5 6"],
   [("Một số nguyên lớn làm mảng bit cũng được, hoặc dùng tập hợp các vị trí đã bật.", "One big integer can be the bit array, or use a set of the positions that are on."), ("Nhớ thêm danh sách thật để biết khi nào báo nhầm; bộ lọc thật thì không có danh sách này.", "Keep the real list as well, to know when an answer is false; a real filter has no such list.")],
   lambda r: (lambda m, k: f"{m} {k}\n" + "\n".join(f"{r.randint(1, 20)} {r.randint(0, 20)}" for _ in range(k)) + f"\n{_so(r, r.randint(1, 5), 0, 60)}\n{_so(r, r.randint(3, 10), 0, 60)}")(r.randint(8, 24), r.randint(1, 3)), '''
m, k = map(int, input().split())
bam = [tuple(map(int, input().split())) for _ in range(k)]
co = set(map(int, input().split()))

def cac_bit(x):
    return {(a * x + b) % m for a, b in bam}

bat = set().union(*map(cac_bit, co))
for x in map(int, input().split()):
    print("NO" if not cac_bit(x) <= bat else "YES" if x in co else "FALSE")
''')

nc("cp_semver", "pv_devops", 3, ("Sắp xếp số phiên bản", "Sort version numbers"),
   ("Theo Semantic Versioning: so ba số đầu theo giá trị. Bản có phần sau dấu - là bản thử, đứng trước bản chính thức. Phần đó tách theo dấu chấm và so từng mảnh: số so theo giá trị, chữ so theo bảng chữ cái, số đứng trước chữ, hết mảnh trước thì đứng trước.",
    "Following Semantic Versioning: compare the first three numbers by value. A part after - marks a pre-release, which comes before the release. Split that part at the dots and compare piece by piece: numbers by value, words alphabetically, numbers before words, and the shorter one first if it runs out."),
   ("Số phiên bản n (n ≤ 200), sau đó mỗi dòng một phiên bản, không trùng nhau.", "The number of versions n (n ≤ 200), then one version per line, all different."), ("Các phiên bản từ cũ tới mới.", "The versions from oldest to newest."),
   [("5\n1.10.0\n1.2.0\n1.10.0-rc.1\n1.10.0-beta.11\n1.10.0-beta.2", "1.2.0\n1.10.0-beta.2\n1.10.0-beta.11\n1.10.0-rc.1\n1.10.0")], ["7\n1.0.0\n1.0.0-rc.1\n1.0.0-beta\n1.0.0-alpha.beta\n1.0.0-alpha.1\n1.0.0-alpha\n1.0.0-beta.2", "1\n0.0.0"],
   [("Viết một hàm biến phiên bản thành bộ giá trị so sánh được.", "Write a function that turns a version into a tuple that compares correctly."), ("Mỗi mảnh thành (0, số, rỗng) hoặc (1, 0, chữ) để không bao giờ so số với chữ.", "Turn each piece into (0, number, empty) or (1, 0, word) so a number is never compared with a word.")],
   _phien_ban, '''
def khoa(v):
    chinh, _, thu = v.partition("-")
    manh = [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in thu.split(".") if p]
    return [int(x) for x in chinh.split(".")], not thu, manh

print(*sorted((input() for _ in range(int(input()))), key=khoa), sep="\\n")
''')


# ==============================================================================
# AN NINH MẠNG: đọc dữ liệu, tính toán và phòng thủ
# ==============================================================================
def _cvss(r):
    return "CVSS:3.1/" + "/".join(f"{k}:{r.choice(v)}" for k, v in (("AV", "NNALP"), ("AC", "LH"), ("PR", "NLH"), ("UI", "NR"), ("S", "UC"), ("C", "HLN"), ("I", "HLN"), ("A", "HLN")))


def _b64(x):
    return base64.urlsafe_b64encode(json.dumps(x, separators=(",", ":")).encode()).rstrip(b"=").decode()


def _the(alg, than, chu_ky="c2ln"):
    return f"{_b64({'alg': alg, 'typ': 'JWT'})}.{_b64(than)}.{chu_ky}"


def _jwt(r):
    now = 1_700_000_000 + r.randint(0, 9999)
    alg = r.choice(("HS256", "HS256", "HS256", "none", "RS256"))
    return f"{now} HS256\n" + _the(alg, {"sub": r.choice(("an", "binh", "chi", "user_07")), "exp": now + r.choice((-60, 0, 1, 3600))}, "" if alg == "none" else "c2ln")


def _ip(r):
    return ".".join(str(r.choice((10, 172, 192, 168, 0, 1, 16, r.randint(0, 255)))) for _ in range(4))


def _cidr(r, dai=(0, 8, 16, 24, 28, 32)):
    d = r.choice(dai)
    x = int.from_bytes(bytes(map(int, _ip(r).split("."))), "big") >> (32 - d) << (32 - d)
    return ".".join(map(str, x.to_bytes(4, "big"))) + f"/{d}"


def _tuyen(r):
    mang = list({_cidr(r) for _ in range(r.randint(1, 6))})
    hoi = [_ip(r) for _ in range(3)] + [r.choice(mang).split("/")[0]]
    return f"{len(mang)}\n" + "\n".join(sorted(mang)) + f"\n{len(hoi)}\n" + "\n".join(hoi)


def _nhat_ky(r):
    t, d = 0, []
    for _ in range(r.randint(4, 30)):
        t += r.randint(0, 9)
        d.append(f"{t} 10.0.0.{r.randint(1, 4)} {r.choice(('FAIL', 'FAIL', 'FAIL', 'OK'))}")
    return f"{len(d)} {r.randint(2, 4)} {r.randint(5, 30)}\n" + "\n".join(d)


def _duong(r):
    return "/".join(r.choice(("img", "a.txt", "..", ".", "", "%2e%2e", "%252e%252e", "docs", "%41", "..%2f..", "%00")[:r.choice((4, 9, 11))]) for _ in range(r.randint(1, 5)))


def _luat(r):
    d = []
    for _ in range(r.randint(2, 6)):
        a = r.choice((1, 22, 80, 443, 8000))
        d.append(f"{r.choice(('ALLOW', 'DENY'))} {r.choice(('tcp', 'udp', 'any'))} {r.choice(('0.0.0.0/0', '10.0.0.0/8', '10.1.0.0/16', '10.1.2.0/24', '192.168.0.0/16'))} {a} {r.choice((a, a, 443, 65535)) if a <= 443 else 65535}")
    return f"{len(d)}\n" + "\n".join(d)


def _iam(r):
    hanh, tai = ("s3:GetObject", "s3:PutObject", "s3:DeleteObject", "ec2:StopInstances"), ("logs/app.txt", "logs/db/1.txt", "web/index.html")
    luat = [f"{r.choice(('Allow', 'Allow', 'Deny'))} {r.choice(('*', 's3:*', 's3:Get*', '*Object', *hanh))} {r.choice(('*', 'logs/*', '*.txt', *tai))}" for _ in range(r.randint(1, 5))]
    hoi = [f"{r.choice(hanh)} {r.choice(tai)}" for _ in range(4)]
    return f"{len(luat)}\n" + "\n".join(luat) + f"\n{len(hoi)}\n" + "\n".join(hoi)


def _gao(r):
    t, d = 0, []
    for _ in range(r.randint(3, 25)):
        t += r.choice((0, 10, 100, 250, 1000, 5000))
        d.append(t)
    return f"{r.randint(1, 5)} {r.randint(1, 10)} {len(d)}\n" + " ".join(map(str, d))


def _hai_ban_ma(r):
    cau = ("open the door", "meet at noon", "send the report", "backup is done", "server is down")
    a, b = r.choice(cau), r.choice(cau)
    n = min(len(a), len(b))
    khoa = r.randbytes(n)
    return f"{bytes(x ^ k for x, k in zip(a.encode(), khoa)).hex()}\n{bytes(x ^ k for x, k in zip(b.encode(), khoa)).hex()}\n{a[:n]}"


def _dem_pkcs(r):
    k, n = r.choice((8, 16)), r.randint(0, 20)
    dem = k - n % k
    d = bytearray(r.randbytes(n) + bytes([dem]) * dem)
    if r.random() < 0.5:
        d[-r.randint(1, min(len(d), 4))] = r.choice((0, 1, 2, k + 1, 200))
    if r.random() < 0.1:
        d.pop()
    return f"{k}\n{d.hex()}"


def _dh(r):
    p = r.choice((23, 47, 1019, 2147483647, 2305843009213693951))
    return f"{p} {r.choice((2, 5))} {r.randint(2, p - 2)}\n{r.choice((0, 1, p - 1, p, *(r.randint(2, p - 2) for _ in range(6))))}"


def _ten_mien(r):
    """Gói có tên nằm từ byte 0, rồi vài tên trỏ ngược về trước; đôi khi có vòng trỏ."""
    nhan = [r.choice(("www", "mail", "example", "com", "test", "ns1", "org")) for _ in range(3)]
    d, moc = bytearray(), []
    for x in nhan:
        moc.append(len(d))
        d += bytes([len(x)]) + x.encode()
    d.append(0)
    dau = r.choice(moc)
    if r.random() < 0.75:
        dau = len(d)
        d += bytes([3]) + r.choice((b"api", b"ftp", b"dev")) + bytes([0xC0, r.choice((*moc, *moc, dau))])
    if r.random() < 0.1:
        d = d[:-1]
    return f"{dau}\n{d.hex()}"


def _goi_ip(r):
    d = bytearray(b"\x45\x00" + r.randbytes(8) + b"\0\0" + r.randbytes(8))
    x = sum(int.from_bytes(d[i:i + 2], "big") for i in range(0, 20, 2))
    while x >> 16:
        x = (x & 0xFFFF) + (x >> 16)
    d[10:12] = (x ^ 0xFFFF).to_bytes(2, "big")
    if r.random() < 0.5:
        d[r.randint(1, 19)] ^= 1 << r.randint(0, 7)
    return d.hex()


def _merkle(r):
    n = r.randint(1, 9)
    return f"{n} {r.randint(1, n)}\n{_so(r, n, 0, 999)}"


def _gia_mao(r):
    that = r.sample(("example.com", "mybank.com", "school.edu", "northwind.com"), 2)
    gia = []
    for _ in range(4):
        s = r.choice(that)
        i = r.randrange(len(s) - 4)
        gia.append(r.choice((s, s.replace("l", "1").replace("o", "0", 1), s.replace("m", "rn", 1), s[:i] + s[i + 1:], s[:i] + s[i + 1] + s[i] + s[i + 2:], "shop.net")))
    return f"2\n{that[0]}\n{that[1]}\n4\n" + "\n".join(gia)


nc("an_cvss", "ce_cvss", 3, ("Máy tính điểm CVSS 3.1", "A CVSS 3.1 calculator"),
   ("Tính điểm cơ bản của lỗ hổng từ chuỗi CVSS 3.1. ISS = 1 − (1−C)(1−I)(1−A). S:U: Impact = 6,42·ISS; S:C: Impact = 7,52(ISS−0,029) − 3,25(ISS−0,02)¹⁵. Exploitability = 8,22·AV·AC·PR·UI. Impact ≤ 0 thì điểm 0; nếu không, điểm = Roundup(min(Impact + Exploitability, 10)), riêng S:C nhân tổng với 1,08 trước khi lấy min.",
    "Compute the base score of a vulnerability from its CVSS 3.1 vector. ISS = 1 − (1−C)(1−I)(1−A). S:U: Impact = 6.42·ISS; S:C: Impact = 7.52(ISS−0.029) − 3.25(ISS−0.02)¹⁵. Exploitability = 8.22·AV·AC·PR·UI. If Impact ≤ 0 the score is 0; otherwise it is Roundup(min(Impact + Exploitability, 10)), with the sum multiplied by 1.08 first when S:C."),
   ("Chuỗi có đủ 8 mục. Hệ số: AV N 0,85 · A 0,62 · L 0,55 · P 0,2; AC L 0,77 · H 0,44; PR N 0,85 · L 0,62 (S:C là 0,68) · H 0,27 (S:C là 0,5); UI N 0,85 · R 0,62; C, I, A: H 0,56 · L 0,22 · N 0.",
    "A vector with all 8 metrics. Weights: AV N 0.85 · A 0.62 · L 0.55 · P 0.2; AC L 0.77 · H 0.44; PR N 0.85 · L 0.62 (0.68 when S:C) · H 0.27 (0.5 when S:C); UI N 0.85 · R 0.62; C, I, A: H 0.56 · L 0.22 · N 0."),
   ("Điểm với một chữ số thập phân và mức: NONE (0), LOW (tới 3.9), MEDIUM (tới 6.9), HIGH (tới 8.9), CRITICAL.", "The score with one decimal and the rating: NONE (0), LOW (to 3.9), MEDIUM (to 6.9), HIGH (to 8.9), CRITICAL."),
   [("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", "9.8 CRITICAL"), ("CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N", "6.1 MEDIUM")],
   ["CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H", "CVSS:3.1/AV:P/AC:H/PR:H/UI:R/S:U/C:N/I:N/A:N", "CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H", "CVSS:3.1/AV:P/AC:H/PR:H/UI:R/S:C/C:L/I:N/A:N"],
   [("Roundup làm tròn lên một chữ số thập phân, nên 4,02 thành 4,1.", "Roundup rounds up to one decimal place, so 4.02 becomes 4.1."), ("Sai số dấu phẩy động làm 4,000000001 thành 4,1. Đổi sang số nguyên round(x·100000) rồi mới làm tròn lên.", "Floating-point error would turn 4.000000001 into 4.1. Convert to the integer round(x·100000) first, then round up.")],
   _cvss, '''
m = dict(x.split(":") for x in input().split("/")[1:])
doi = m["S"] == "C"
AV = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}[m["AV"]]
AC = {"L": 0.77, "H": 0.44}[m["AC"]]
PR = {"N": 0.85, "L": 0.68 if doi else 0.62, "H": 0.5 if doi else 0.27}[m["PR"]]
UI = {"N": 0.85, "R": 0.62}[m["UI"]]
C, I, A = ({"H": 0.56, "L": 0.22, "N": 0}[m[k]] for k in "CIA")
iss = 1 - (1 - C) * (1 - I) * (1 - A)
tac_dong = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15 if doi else 6.42 * iss
diem = 0
if tac_dong > 0:
    x = min((tac_dong + 8.22 * AV * AC * PR * UI) * (1.08 if doi else 1), 10)
    n = round(x * 100000)
    diem = -(-n // 10000) / 10
muc = next(t for t, tran in (("NONE", 0), ("LOW", 3.9), ("MEDIUM", 6.9), ("HIGH", 8.9), ("CRITICAL", 10)) if diem <= tran)
print(f"{diem:.1f}", muc)
''')

nc("an_otp", "hk_phien", 2, ("Mã OTP được cắt ra thế nào?", "Where do the OTP digits come from?"),
   ("RFC 4226 cắt mã dùng một lần từ 20 byte HMAC-SHA1: 4 bit cuối của byte cuối là vị trí bắt đầu, lấy 4 byte từ đó, xoá bit cao nhất, rồi lấy d chữ số cuối của số thập phân.",
    "RFC 4226 cuts a one-time code out of 20 bytes of HMAC-SHA1: the low 4 bits of the last byte give a position, take 4 bytes from there, clear the top bit, and keep the last d decimal digits."),
   ("Dòng đầu: 40 chữ số hệ 16. Dòng hai: d (6 đến 8).", "First line: 40 hexadecimal digits. Second line: d (6 to 8)."), ("Mã OTP đủ d chữ số, giữ các số 0 ở đầu.", "The code with all d digits, keeping leading zeros."),
   [("1f8698690e02ca16618550ef7f19da8e945b555a\n6", "872921")], ["cc93cf18508d94934c64b65d8ba7667fb7cde4b0\n6", "00000000000000000000000000000000000000f0\n8", "ff" * 20 + "\n8"],
   [("Bốn byte ghép theo thứ tự byte cao trước.", "The four bytes combine with the high byte first."), ("Xoá bit cao nhất bằng phép và với 0x7FFFFFFF để kết quả không bao giờ âm.", "Clear the top bit with a bitwise and with 0x7FFFFFFF, so the result is never negative.")],
   lambda r: f"{r.randbytes(20).hex()}\n{r.randint(6, 8)}", '''
b = bytes.fromhex(input())
d = int(input())
o = b[-1] & 15
x = int.from_bytes(b[o:o + 4], "big") & 0x7FFFFFFF
print(str(x % 10 ** d).zfill(d))
''')

nc("an_jwt", "ce_ma_phien", 2, ("Soát phần khai báo của JWT", "Check the claims of a JWT"),
   ("Một JWT gồm ba phần base64url cách nhau bởi dấu chấm. Hãy từ chối thẻ có thuật toán khác thuật toán máy chủ quy định (kể cả none), rồi từ chối thẻ hết hạn. Máy chủ thật còn phải kiểm tra chữ ký bằng khoá trước khi tin bất cứ mục nào.",
    "A JWT has three base64url parts separated by dots. Reject a token whose algorithm differs from the one the server expects, including none, then reject expired tokens. A real server must also verify the signature with its key before trusting any claim."),
   ("Dòng đầu: thời điểm hiện tại và thuật toán máy chủ quy định. Dòng hai: thẻ JWT, phần thân có sub và exp.", "First line: the current time and the algorithm the server expects. Second line: the JWT; its payload has sub and exp."),
   ("BAD ALG, EXPIRED (khi hiện tại ≥ exp), hoặc OK và sub.", "BAD ALG, EXPIRED (when now ≥ exp), or OK and the sub."),
   [("1700000000 HS256\n" + _the("HS256", {"sub": "an", "exp": 1700003600}), "OK an")], ["1700000000 HS256\n" + _the("none", {"sub": "admin", "exp": 1700003600}, ""), "1700000000 HS256\n" + _the("HS256", {"sub": "an", "exp": 1700000000})],
   [("base64url bỏ dấu = ở cuối: thêm lại cho đủ bội số của 4 rồi mới giải mã.", "base64url drops the trailing = signs: add them back up to a multiple of 4 before decoding."), ("Đừng dùng thuật toán ghi trong thẻ để chọn cách kiểm tra: kẻ tấn công viết được nó.", "Never let the algorithm named in the token choose how to verify it: an attacker can write that field.")],
   _jwt, '''
import base64
import json

def giai(phan):
    return json.loads(base64.urlsafe_b64decode(phan + "=" * (-len(phan) % 4)))

nay, alg = input().split()
dau, than, _ = input().split(".")
dau, than = giai(dau), giai(than)
if dau["alg"] != alg:
    print("BAD ALG")
elif int(nay) >= than["exp"]:
    print("EXPIRED")
else:
    print("OK", than["sub"])
''')

nc("an_tuyen", "hk_mang_con", 2, ("Bộ định tuyến chọn mạng nào?", "Which network does the router pick?"),
   ("Một địa chỉ có thể nằm trong nhiều mạng. Bộ định tuyến chọn mạng có phần đầu dài nhất. Tìm mạng đó cho từng địa chỉ.",
    "An address can belong to several networks. A router picks the one with the longest prefix. Find it for each address."),
   ("Số mạng n, n dòng dạng a.b.c.d/p không trùng nhau; số địa chỉ q, q địa chỉ (n, q ≤ 200).", "The number of networks n, then n distinct lines a.b.c.d/p; the number of addresses q, then q addresses (n, q ≤ 200)."), ("Mỗi địa chỉ một dòng: mạng được chọn, hoặc -.", "One line per address: the chosen network, or -."),
   [("3\n10.0.0.0/8\n10.1.0.0/16\n192.168.1.0/28\n3\n10.1.2.3\n10.9.9.9\n192.168.1.16", "10.1.0.0/16\n10.0.0.0/8\n-")], ["1\n0.0.0.0/0\n1\n255.255.255.255", "1\n1.2.3.4/32\n2\n1.2.3.4\n1.2.3.5"],
   [("Đổi địa chỉ thành số 32 bit.", "Turn the address into a 32-bit number."), ("Hai địa chỉ cùng mạng /p khi dịch phải 32 - p bit cho cùng kết quả.", "Two addresses share a /p network when shifting both right by 32 - p bits gives the same value.")],
   _tuyen, '''
def so(ip):
    a, b, c, d = map(int, ip.split("."))
    return a << 24 | b << 16 | c << 8 | d

mang = []
for _ in range(int(input())):
    ten = input()
    ip, p = ten.split("/")
    mang.append((int(p), so(ip), ten))
mang.sort(reverse=True)
for _ in range(int(input())):
    x = so(input())
    print(next((ten for p, m, ten in mang if x >> 32 - p == m >> 32 - p), "-"))
''')

nc("an_do_mk", "hk_nhat_ky", 2, ("Chặn địa chỉ đang dò mật khẩu", "Block addresses that guess passwords"),
   ("Đọc nhật ký đăng nhập theo thời gian. Một địa chỉ bị chặn khi có k lần FAIL trong w giây (lần đầu và lần cuối cách nhau dưới w). Đăng nhập OK thì đếm lại từ đầu. Địa chỉ đã chặn thì bỏ qua các dòng sau.",
    "Read a login log in time order. Block an address once it has k FAILs within w seconds (first and last less than w apart). An OK login resets the count. Ignore later lines from a blocked address."),
   ("Dòng đầu: số dòng n, k, w (n ≤ 1000, k ≥ 2). Sau đó n dòng: giây, địa chỉ, FAIL hoặc OK.", "First line: number of lines n, k, w (n ≤ 1000, k ≥ 2). Then n lines: second, address, FAIL or OK."),
   ("Mỗi lần chặn một dòng: giây và địa chỉ. Không có thì in NONE.", "One line per block: the second and the address. Print NONE if there are none."),
   [("6 3 10\n0 10.0.0.5 FAIL\n2 10.0.0.7 FAIL\n4 10.0.0.5 FAIL\n9 10.0.0.5 FAIL\n10 10.0.0.7 OK\n11 10.0.0.7 FAIL", "9 10.0.0.5")], ["3 3 10\n0 10.0.0.1 FAIL\n5 10.0.0.1 FAIL\n10 10.0.0.1 FAIL", "4 2 5\n0 a FAIL\n1 a OK\n2 a FAIL\n3 a FAIL"],
   [("Mỗi địa chỉ một hàng đợi các lần FAIL gần đây.", "Keep a queue of recent FAILs for each address."), ("Thêm lần mới rồi bỏ ở đầu hàng các lần đã cũ từ w giây trở lên.", "Add the new one, then drop from the front everything w seconds old or more.")],
   _nhat_ky, '''
n, k, w = map(int, input().split())
sai, chan = {}, []
for _ in range(n):
    t, ip, kq = input().split()
    if any(ip == x for _, x in chan):
        continue
    sai[ip] = [] if kq == "OK" else [x for x in sai.get(ip, []) if int(t) - x < w] + [int(t)]
    if len(sai[ip]) >= k:
        chan.append((t, ip))
for t, ip in chan:
    print(t, ip)
if not chan:
    print("NONE")
''')

nc("an_duong_dan", "hk_duong_dan", 3, ("Người gác cổng thư mục", "The directory gatekeeper"),
   ("Máy chủ tệp nhận một đường dẫn đã mã hoá phần trăm. Giải mã đúng một lần. Từ chối nếu kết quả còn chứa % theo sau là hai chữ số hệ 16 (mã hoá hai lần), chứa byte 0, hoặc có lúc đi ra ngoài thư mục gốc. Nếu ổn, in đường dẫn gọn.",
    "A file server receives a percent-encoded path. Decode it exactly once. Refuse it if the result still contains % followed by two hexadecimal digits (double encoding), contains a zero byte, or at any point leaves the root folder. Otherwise print the tidy path."),
   ("Một dòng không có dấu cách.", "One line without spaces."), ("DENY, hoặc đường dẫn bắt đầu bằng / không còn mục rỗng, . hay ..", "DENY, or a path starting with / with no empty, . or .. parts."),
   [("docs/../img/%61.txt", "/img/a.txt"), ("img/..%2f..%2fetc", "DENY")], ["%252e%252e/x", "a/../../a", "..", "./a//b/.", "a.txt%00.png"],
   [("Thứ tự rất quan trọng: giải mã trước, tách theo dấu / sau.", "Order matters: decode first, split at / second."), ("Dùng ngăn xếp: gặp .. thì bỏ một mục, ngăn xếp rỗng mà gặp .. là đã ra ngoài gốc.", "Use a stack: .. removes one item, and .. on an empty stack means the path left the root.")],
   _duong, '''
import re
s = re.sub("%([0-9a-fA-F]{2})", lambda m: chr(int(m[1], 16)), input())
hong = "\\0" in s or re.search("%[0-9a-fA-F]{2}", s)
xep = []
for p in s.split("/"):
    if p == "..":
        if xep:
            xep.pop()
        else:
            hong = True
    elif p not in ("", "."):
        xep.append(p)
print("DENY" if hong else "/" + "/".join(xep))
''')

nc("an_entropy", "ce_yara", 2, ("Tệp này có bị nén hay mã hoá không?", "Is this file packed or encrypted?"),
   ("Entropy Shannon đo độ hỗn loạn của các byte: H = −Σ p·log₂p. Mã độc thường được nén hoặc mã hoá nên có đoạn entropy cao. Tính H của từng khối 16 byte và đánh dấu khối có H ≥ 3,5.",
    "Shannon entropy measures how mixed up bytes are: H = −Σ p·log₂p. Malware is often packed or encrypted, so it has high-entropy sections. Compute H for every 16-byte block and flag blocks with H ≥ 3.5."),
   ("Một dòng hệ 16, số byte là bội của 16 (tối đa 1024 byte).", "One line of hexadecimal, the number of bytes being a multiple of 16 (at most 1024 bytes)."), ("Mỗi khối một dòng: H với 3 chữ số thập phân, thêm HIGH nếu khối bị đánh dấu.", "One line per block: H with 3 decimals, plus HIGH if flagged."),
   [("00000000000000001111111111111111" + "000102030405060708090a0b0c0d0e0f", "1.000\n4.000 HIGH")], ["00" * 16, "00112233445566778899aabbccddee00"],
   [("p là số lần xuất hiện của một giá trị byte chia cho 16.", "p is the number of times a byte value occurs, divided by 16."), ("Khối 16 byte có entropy lớn nhất là 4 bit: mọi byte khác nhau.", "A 16-byte block has at most 4 bits of entropy: every byte different.")],
   lambda r: "".join(bytes(r.randrange(r.choice((1, 3, 256))) for _ in range(16)).hex() for _ in range(r.randint(1, 5))), '''
from math import log2
b = bytes.fromhex(input())
for i in range(0, len(b), 16):
    khoi = b[i:i + 16]
    h = sum(khoi.count(x) / 16 * log2(16 / khoi.count(x)) for x in set(khoi))
    print(f"{h:.3f}" + " HIGH" * (h >= 3.5))
''')

nc("an_luat_thua", "hk_tuong_lua", 3, ("Luật tường lửa không bao giờ chạy tới", "Firewall rules that never fire"),
   ("Tường lửa dùng luật khớp đầu tiên. Một luật bị che khi có một luật đứng trước bao trọn nó: cùng giao thức hoặc any, mạng chứa mạng, khoảng cổng chứa khoảng cổng. Tìm các luật bị che, dù hành động giống hay khác.",
    "A firewall uses the first matching rule. A rule is shadowed when a single earlier rule covers it completely: same protocol or any, a network containing its network, and a port range containing its port range. Find the shadowed rules, whether or not the action is the same."),
   ("Số luật n (n ≤ 200), sau đó mỗi dòng: ALLOW hoặc DENY, tcp/udp/any, mạng a.b.c.d/p, cổng đầu, cổng cuối.", "The number of rules n (n ≤ 200), then per line: ALLOW or DENY, tcp/udp/any, network a.b.c.d/p, first port, last port."),
   ("Mỗi luật bị che một dòng: số của nó và số của luật đầu tiên che nó. Không có thì in NONE.", "One line per shadowed rule: its number and the number of the first rule that covers it. Print NONE if there are none."),
   [("4\nDENY tcp 10.0.0.0/8 1 1024\nALLOW tcp 10.1.0.0/16 443 443\nALLOW udp 10.1.0.0/16 53 53\nALLOW tcp 10.1.0.0/16 443 8443", "2 1")], ["2\nALLOW any 0.0.0.0/0 1 65535\nDENY tcp 1.2.3.0/24 22 22", "1\nDENY any 0.0.0.0/0 1 65535"],
   [("Mạng /p chứa mạng /q khi p ≤ q và p bit đầu giống nhau.", "Network /p contains network /q when p ≤ q and the first p bits agree."), ("Luật cho phép bị một luật cấm che thường là lỗi cấu hình; luật cấm bị luật cho phép che còn nguy hiểm hơn.", "An allow rule shadowed by a deny is usually a mistake; a deny shadowed by an allow is worse.")],
   _luat, '''
luat = []
for _ in range(int(input())):
    _, gt, mang, a, b = input().split()
    ip, p = mang.split("/")
    bit = "".join(f"{int(x):08b}" for x in ip.split("."))[:int(p)]
    luat.append((gt, bit, int(a), int(b)))
co = False
for i, (gt, bit, a, b) in enumerate(luat):
    for j, (g, m, x, y) in enumerate(luat[:i]):
        if g in (gt, "any") and bit.startswith(m) and x <= a and b <= y:
            print(i + 1, j + 1)
            co = True
            break
if not co:
    print("NONE")
''')

nc("an_iam", "ce_iam", 3, ("Ai được làm gì trên đám mây?", "Who may do what in the cloud?"),
   ("Chính sách gồm các câu Allow hoặc Deny với mẫu hành động và mẫu tài nguyên, dấu * thay cho một đoạn bất kỳ (kể cả rỗng). Có câu Deny khớp thì cấm; nếu không, có câu Allow khớp thì cho; còn lại mặc định là cấm.",
    "A policy is a list of Allow or Deny statements with an action pattern and a resource pattern, where * stands for any text, even none. A matching Deny forbids; otherwise a matching Allow permits; everything else is denied by default."),
   ("Số câu n, n dòng: loại, mẫu hành động, mẫu tài nguyên; số yêu cầu q, q dòng: hành động, tài nguyên (n, q ≤ 100).", "The number of statements n, then n lines: effect, action pattern, resource pattern; the number of requests q, then q lines: action, resource (n, q ≤ 100)."),
   ("Mỗi yêu cầu một dòng: ALLOW, DENY (bị cấm rõ ràng) hoặc DEFAULT (không câu nào khớp).", "One line per request: ALLOW, DENY (explicitly forbidden) or DEFAULT (no statement matches)."),
   [("2\nAllow s3:* logs/*\nDeny s3:Delete* *\n3\ns3:GetObject logs/a.txt\ns3:DeleteObject logs/a.txt\nec2:Stop logs/a.txt", "ALLOW\nDENY\nDEFAULT")], ["1\nAllow * *\n1\na b", "1\nAllow a*a *\n3\na x\naa x\naba x"],
   [("So mẫu có dấu *: tách theo *, đoạn đầu phải ở đầu, đoạn cuối phải ở cuối, các đoạn giữa tìm lần lượt.", "To match a pattern with *: split at *, the first piece must be at the start, the last at the end, and the middle ones are found in order."), ("Xét hết mọi câu trước khi kết luận, vì Deny có thể nằm sau Allow.", "Look at every statement before deciding, since a Deny may come after an Allow.")],
   _iam, '''
import re

def khop(mau, s):
    return re.fullmatch(".*".join(map(re.escape, mau.split("*"))), s)

luat = [input().split() for _ in range(int(input()))]
for _ in range(int(input())):
    viec, tai = input().split()
    co = {loai for loai, a, b in luat if khop(a, viec) and khop(b, tai)}
    print("DENY" if "Deny" in co else "ALLOW" if "Allow" in co else "DEFAULT")
''')

nc("an_gao", "ce_syn", 2, ("Giới hạn tốc độ bằng thùng thẻ", "Rate limiting with a token bucket"),
   ("Thùng chứa tối đa c thẻ, lúc đầu đầy, mỗi giây rót đều r thẻ. Một yêu cầu đi qua khi thùng có ít nhất 1 thẻ và lấy đi 1 thẻ; nếu không thì bị từ chối. Đây là cách máy chủ chịu được dồn dập ngắn mà không bị làm ngập.",
    "A bucket holds at most c tokens, starts full and is refilled evenly at r tokens per second. A request passes if the bucket has at least 1 token, and takes it; otherwise it is refused. This lets a server absorb short bursts without being flooded."),
   ("Dòng đầu: c, r, n (c, r ≤ 1000, n ≤ 1000). Dòng hai: thời điểm của n yêu cầu, tính bằng mili giây, không giảm.", "First line: c, r, n (c, r ≤ 1000, n ≤ 1000). Second line: the times of the n requests in milliseconds, non-decreasing."),
   ("Một xâu n ký tự: 1 là cho qua, 0 là từ chối.", "A string of n characters: 1 for passed, 0 for refused."),
   [("2 1 6\n0 0 0 500 1000 1100", "110010")], ["1 1 3\n0 999 1000", "3 10 5\n0 100 200 300 400"],
   [("Không cần rót từng mili giây: khi có yêu cầu, cộng phần rót của khoảng thời gian đã qua.", "No need to refill every millisecond: on each request, add what flowed in since the last one."), ("Đếm bằng phần nghìn thẻ để chỉ dùng số nguyên: r thẻ mỗi giây là r phần nghìn thẻ mỗi mili giây.", "Count in thousandths of a token to stay with integers: r tokens per second is r thousandths per millisecond.")],
   _gao, '''
c, r, n = map(int, input().split())
the, truoc, ra = c * 1000, 0, ""
for t in map(int, input().split()):
    the = min(c * 1000, the + (t - truoc) * r)
    truoc = t
    ra += "1" if the >= 1000 else "0"
    if the >= 1000:
        the -= 1000
print(ra)
''')

nc("an_trung_khoa", "hk_wep", 2, ("Dùng lại dòng khoá thì lộ gì?", "What leaks when a keystream is reused?"),
   ("Mã dòng cộng XOR bản rõ với dòng khoá. Nếu hai tin dùng chung một dòng khoá, biết một tin là đọc được tin kia. Hãy chứng minh điều đó, để thấy vì sao mỗi tin phải có số dùng một lần (nonce) riêng.",
    "A stream cipher XORs the plaintext with a keystream. If two messages share a keystream, knowing one reveals the other. Demonstrate it, and see why every message needs its own nonce."),
   ("Dòng 1, 2: hai bản mã cùng độ dài, hệ 16. Dòng 3: bản rõ của tin thứ nhất, chỉ có chữ thường và dấu cách.", "Lines 1 and 2: two ciphertexts of equal length in hexadecimal. Line 3: the plaintext of the first message, lowercase letters and spaces only."), ("Bản rõ của tin thứ hai.", "The plaintext of the second message."),
   [("734144\n744f57\ncat", "dog")], ["00\n01\na"],
   [("Bản mã 1 XOR bản rõ 1 cho dòng khoá.", "Ciphertext 1 XOR plaintext 1 gives the keystream."), ("Đừng xoá dấu cách ở đầu hay cuối khi đọc dòng 3.", "Do not strip spaces from line 3 when reading it.")],
   _hai_ban_ma, '''
a, b = bytes.fromhex(input()), bytes.fromhex(input())
print(bytes(x ^ y ^ z for x, y, z in zip(a, b, input().encode())).decode())
''')

nc("an_pkcs7", "ce_ecb", 2, ("Kiểm tra phần đệm PKCS#7", "Validate PKCS#7 padding"),
   ("Mã khối cần dữ liệu chia hết cho k byte. PKCS#7 luôn thêm n byte có giá trị n (1 ≤ n ≤ k). Khi giải mã phải kiểm tra mọi byte đệm, và máy chủ thật chỉ nên trả một thông báo lỗi chung để không lộ thông tin.",
    "A block cipher needs data in multiples of k bytes. PKCS#7 always adds n bytes of value n (1 ≤ n ≤ k). When decrypting, every padding byte must be checked, and a real server should return one generic error so nothing leaks."),
   ("Dòng đầu: k (1 ≤ k ≤ 255). Dòng hai: dữ liệu hệ 16, không rỗng.", "First line: k (1 ≤ k ≤ 255). Second line: the data in hexadecimal, not empty."), ("INVALID, hoặc số byte dữ liệu thật và dữ liệu đó ở hệ 16 chữ thường (- nếu rỗng).", "INVALID, or the number of real bytes and those bytes in lowercase hexadecimal (- if empty)."),
   [("8\n68656c6c6f030303", "5 68656c6c6f"), ("8\n68656c6c6f030203", "INVALID")], ["8\n0808080808080808", "8\n6162636465666700", "8\n616263", "4\n05050505"],
   [("Độ dài phải là bội của k trước đã.", "First, the length must be a multiple of k."), ("n là giá trị byte cuối; n bằng 0 hoặc lớn hơn k là sai.", "n is the value of the last byte; 0 or more than k is wrong.")],
   _dem_pkcs, '''
k = int(input())
b = bytes.fromhex(input())
n = b[-1]
if len(b) % k or not 1 <= n <= k or b[-n:] != bytes([n]) * n:
    print("INVALID")
else:
    print(len(b) - n, b[:-n].hex() or "-")
''')

nc("an_dh", "ce_dh", 2, ("Diffie–Hellman có kiểm tra", "Diffie–Hellman with checks"),
   ("Bạn có số nguyên tố p, phần tử sinh g và khoá bí mật a. Gửi đi A = g^a mod p, nhận về B, khoá chung là B^a mod p. Trước khi dùng B phải kiểm tra 1 < B < p − 1, vì các giá trị ngoài khoảng đó làm khoá chung đoán được.",
    "You have a prime p, a generator g and a secret a. You send A = g^a mod p, receive B, and the shared key is B^a mod p. Check that 1 < B < p − 1 before using it, because values outside that range make the shared key predictable."),
   ("Dòng đầu: p, g, a (p < 2⁶³). Dòng hai: B.", "First line: p, g, a (p < 2⁶³). Second line: B."), ("A và khoá chung, hoặc A và REJECT.", "A and the shared key, or A and REJECT."),
   [("23 5 6\n19", "8 2")], ["23 5 6\n1", "23 5 6\n22", "23 5 15\n8"],
   [("Đừng tính g^a rồi mới chia: số sẽ có hàng tỉ tỉ chữ số.", "Do not compute g^a first and divide afterwards: it would have an astronomical number of digits."), ("Bình phương liên tiếp và lấy dư sau mỗi phép nhân; Python có pow(g, a, p). Trong C cần kiểu 128 bit cho tích.", "Square repeatedly and reduce after every multiplication; Python has pow(g, a, p). In C the product needs a 128-bit type.")],
   _dh, '''
p, g, a = map(int, input().split())
B = int(input())
print(pow(g, a, p), pow(B, a, p) if 1 < B < p - 1 else "REJECT")
''')

nc("an_dns", "hk_dns", 3, ("Đọc tên miền trong gói DNS", "Read a domain name from a DNS packet"),
   ("Tên miền trong gói DNS gồm các nhãn, trước mỗi nhãn là một byte độ dài (tối đa 63), kết thúc bằng byte 0. Byte từ C0 trở lên là con trỏ: 14 bit thấp của hai byte cho biết đọc tiếp từ đâu. Gói xấu có thể trỏ vòng tròn hoặc ra ngoài gói để làm treo bộ đọc; con trỏ chỉ được trỏ về trước chính nó.",
    "A domain name in a DNS packet is a list of labels, each preceded by a length byte (at most 63), ending in a zero byte. A byte of C0 or more starts a pointer: the low 14 bits of the two bytes say where to continue. A hostile packet may point in circles or outside the packet to hang the parser; a pointer may only point to somewhere before itself."),
   ("Dòng đầu: vị trí bắt đầu. Dòng hai: gói ở hệ 16 (tối đa 512 byte). Nhãn chỉ có chữ thường và chữ số.", "First line: the start position. Second line: the packet in hexadecimal (at most 512 bytes). Labels hold only lowercase letters and digits."), ("Tên miền, hoặc INVALID nếu nhãn hay con trỏ sai, hoặc đọc quá cuối gói.", "The domain name, or INVALID if a label or pointer is wrong or the packet ends too early."),
   [("13\n076578616d706c6503636f6d0003777777c000", "www.example.com"), ("0\n0161c000", "INVALID")], ["0\n0161", "0\nc000", "0\n016100", "2\n0161c005016200"],
   [("Trước mỗi lần đọc phải kiểm tra vị trí còn nằm trong gói.", "Before every read, check that the position is still inside the packet."), ("Đi qua một nhãn rồi trỏ về trước vẫn có thể lặp mãi: giới hạn mỗi con trỏ chỉ được dùng một lần.", "Even backward pointers can loop after passing a label: allow each pointer to be used only once.")],
   _ten_mien, '''
i = int(input())
d = bytes.fromhex(input())
nhan, qua = [], set()
try:
    while d[i]:
        n = d[i]
        if n >= 0xC0:
            toi = (n & 0x3F) << 8 | d[i + 1]
            if toi >= i or i in qua:
                raise IndexError
            qua.add(i)
            i = toi
        else:
            if n > 63 or i + n >= len(d):
                raise IndexError
            nhan.append(d[i + 1:i + 1 + n].decode())
            i += n + 1
    print(".".join(nhan))
except IndexError:
    print("INVALID")
''')

nc("an_kiem_ip", "hk_goi_ip", 2, ("Tổng kiểm tra của header IPv4", "The IPv4 header checksum"),
   ("Header IPv4 chia thành các từ 16 bit. Tổng kiểm tra là phần bù của tổng bù một: cộng hết các từ (coi ô tổng kiểm tra là 0), phần tràn quá 16 bit cộng ngược trở lại, rồi đảo mọi bit.",
    "An IPv4 header is a list of 16-bit words. The checksum is the complement of their ones' complement sum: add all words with the checksum field taken as 0, add any overflow beyond 16 bits back in, then flip every bit."),
   ("Header 20 byte ở hệ 16. Tổng kiểm tra nằm ở byte 10 và 11.", "A 20-byte header in hexadecimal. The checksum is in bytes 10 and 11."), ("OK nếu ô tổng kiểm tra đúng; nếu sai, BAD và giá trị đúng (4 chữ số hệ 16 thường).", "OK if the checksum field is right; otherwise BAD and the right value (4 lowercase hexadecimal digits)."),
   [("45000073000040004011b861c0a80001c0a800c7", "OK"), ("45000073000040004011b862c0a80001c0a800c7", "BAD b861")], ["4500" + "00" * 18, "ff" * 20],
   [("Cộng ngược phần tràn: x = (x & 0xFFFF) + (x >> 16), lặp tới khi hết tràn.", "Fold the overflow: x = (x & 0xFFFF) + (x >> 16), until nothing overflows."), ("Tổng này phát hiện lỗi đường truyền, không chống được người cố tình sửa.", "This sum catches transmission errors; it does not stop someone who edits on purpose.")],
   _goi_ip, '''
b = bytearray.fromhex(input())
cu = b[10:12].hex()
b[10:12] = b"\\0\\0"
x = sum(b[i] << 8 | b[i + 1] for i in range(0, 20, 2))
while x >> 16:
    x = (x & 0xFFFF) + (x >> 16)
moi = f"{x ^ 0xFFFF:04x}"
print("OK" if cu == moi else "BAD " + moi)
''')

nc("an_merkle", "hk_toan_ven", 3, ("Chứng minh một tệp không bị sửa", "Prove one file is unchanged"),
   ("Cây Merkle ghép từng cặp giá trị băm cho tới khi còn một gốc; tầng lẻ thì nhân đôi phần tử cuối. Muốn chứng minh lá i thuộc cây, chỉ cần gửi các nút anh em trên đường lên gốc. Bài này dùng hàm băm đồ chơi h(a, b) = (31·a + 17·b + 7) mod 1000003; ngoài thực tế phải dùng SHA-256.",
    "A Merkle tree combines hashes in pairs until one root is left; an odd level repeats its last element. To prove that leaf i is in the tree, you only send the siblings on the way up. This exercise uses the toy hash h(a, b) = (31·a + 17·b + 7) mod 1000003; real systems need SHA-256."),
   ("Dòng đầu: n và i (1 ≤ i ≤ n ≤ 1000). Dòng hai: giá trị băm của n lá.", "First line: n and i (1 ≤ i ≤ n ≤ 1000). Second line: the hashes of the n leaves."), ("Dòng 1: gốc. Dòng 2: các nút anh em của lá i từ dưới lên, mỗi nút kèm L (nằm bên trái) hoặc R, hoặc - nếu n = 1.", "Line 1: the root. Line 2: the siblings of leaf i from bottom to top, each with L (on the left) or R, or - if n = 1."),
   [("3 3\n1 2 3", "4806\n3R 72L")], ["1 1\n42", "2 2\n5 6", "5 5\n1 1 1 1 1"],
   [("Đánh số từ 0: anh em của nút i là i ^ 1, cha là i // 2.", "Counting from 0, the sibling of node i is i ^ 1 and its parent is i // 2."), ("Bằng chứng dài khoảng log₂ n, nên một triệu tệp chỉ cần 20 giá trị.", "The proof has about log₂ n values, so a million files need only 20.")],
   _merkle, '''
n, i = map(int, input().split())
t = list(map(int, input().split()))
i -= 1
chung = []
while len(t) > 1:
    if len(t) % 2:
        t.append(t[-1])
    chung.append(f"{t[i ^ 1]}{'L' if i % 2 else 'R'}")
    t = [(31 * a + 17 * b + 7) % 1000003 for a, b in zip(t[::2], t[1::2])]
    i //= 2
print(t[0])
print(*chung or "-")
''')

nc("an_ten_gia", "hk_lua_dao", 3, ("Tên miền trông giống tên thật", "Domains that look like the real one"),
   ("Lọc các tên miền đáng ngờ trong thư. Một tên bị cảnh báo khi không trùng tên thật nhưng: giống hệt sau khi đổi 0 thành o, 1 thành l, rn thành m; hoặc chỉ cách tên thật một lần thêm, bớt, thay một chữ hay đổi chỗ hai chữ kề nhau.",
    "Filter suspicious domains in mail. Warn when a name is not a real one but either becomes identical after changing 0 to o, 1 to l and rn to m, or is one edit away from a real name: one letter added, removed or replaced, or two neighbours swapped."),
   ("Số tên thật n, n tên; số tên cần xét q, q tên (n, q ≤ 100).", "The number of real names n, then n names; the number of names to check q, then q names (n, q ≤ 100)."), ("Mỗi tên cần xét một dòng: OK, WARN và tên thật đầu tiên bị giả, hoặc UNKNOWN.", "One line per name: OK, WARN and the first real name it imitates, or UNKNOWN."),
   [("2\nexample.com\nmybank.com\n5\nmybank.com\nexarnple.com\nexmaple.com\nmybanks.com\nshop.net", "OK\nWARN example.com\nWARN example.com\nWARN mybank.com\nUNKNOWN")], ["1\nlol.com\n3\n1o1.com\nl0l.com\nloll.com"],
   [("Đổi cả hai tên về dạng chuẩn rồi so.", "Bring both names to the same normal form before comparing."), ("Với khoảng cách 1 không cần quy hoạch động: bỏ phần đầu chung và phần cuối chung rồi xem phần còn lại.", "For distance 1 there is no need for dynamic programming: strip the common start and end and look at what is left.")],
   _gia_mao, '''
def chuan(s):
    return s.replace("0", "o").replace("1", "l").replace("rn", "m")

def gan(a, b):
    while a and b and a[0] == b[0]:
        a, b = a[1:], b[1:]
    while a and b and a[-1] == b[-1]:
        a, b = a[:-1], b[:-1]
    return max(len(a), len(b)) == 1 or len(a) == 2 and a == b[::-1]

that = [input() for _ in range(int(input()))]
for _ in range(int(input())):
    s = input()
    gia = [t for t in that if chuan(t) == chuan(s) or gan(s, t)]
    print("OK" if s in that else "WARN " + gia[0] if gia else "UNKNOWN")
''')

nc("an_co_tcp", "ce_kieu_quet", 1, ("Đọc cờ TCP trong nhật ký", "Read TCP flags from a log"),
   ("Nhật ký tường lửa ghi byte cờ của TCP. Từ bit thấp tới bit cao là FIN, SYN, RST, PSH, ACK, URG. In tên các cờ và đánh dấu tổ hợp không bao giờ xuất hiện trong kết nối bình thường: không có cờ nào, SYN cùng FIN, SYN cùng RST, hoặc FIN không kèm ACK.",
    "A firewall log records the TCP flags byte. From the lowest bit up: FIN, SYN, RST, PSH, ACK, URG. Print the flag names and mark combinations that never occur in a normal connection: no flags at all, SYN with FIN, SYN with RST, or FIN without ACK."),
   ("Các byte hệ 16 cách nhau bởi dấu cách, giá trị 00 đến 3f.", "Bytes in hexadecimal separated by spaces, values 00 to 3f."), ("Mỗi byte một dòng: các cờ theo thứ tự trên (- nếu không có), thêm ODD nếu bất thường.", "One line per byte: the flags in the order above (- if none), plus ODD if abnormal."),
   [("02 12 29 00", "SYN\nSYN ACK\nFIN PSH URG ODD\n- ODD")], ["11 04 14 18 03 06 01 3f"],
   [("Bit thứ i được bật khi (x >> i) & 1 bằng 1.", "Bit i is on when (x >> i) & 1 equals 1."), ("Viết các điều kiện bất thường bằng mặt nạ bit, ví dụ x & 3 == 3 là SYN cùng FIN.", "Write the odd cases as bit masks: x & 3 == 3 means SYN with FIN.")],
   lambda r: " ".join(f"{r.choice((2, 18, 16, 24, 17, 4, r.randrange(64))):02x}" for _ in range(r.randint(1, 8))), '''
for x in input().split():
    x = int(x, 16)
    co = [t for i, t in enumerate("FIN SYN RST PSH ACK URG".split()) if x >> i & 1]
    la = not co or x & 3 == 3 or x & 6 == 6 or x & 17 == 1
    print(" ".join(co or "-") + " ODD" * la)
''')

nc("an_quyen_tep", "hk_quyen", 2, ("Soát quyền tệp nguy hiểm", "Audit dangerous file modes"),
   ("Đổi quyền từ bốn chữ số hệ 8 sang dạng chữ như lệnh ls. Chữ số đầu gồm setuid (4), setgid (2), sticky (1): chúng thay chữ x của chủ, nhóm, người khác bằng s, s, t; nếu chỗ đó không có quyền x thì viết hoa S, S, T.",
    "Turn four octal digits into the letters ls shows. The first digit holds setuid (4), setgid (2) and sticky (1): they replace the x of owner, group and others with s, s, t, written in capitals S, S, T when that x is off."),
   ("Các quyền, mỗi quyền bốn chữ số hệ 8, cách nhau bởi dấu cách.", "Modes of four octal digits each, separated by spaces."), ("Mỗi quyền một dòng: chín chữ, thêm SUID nếu có setuid, thêm WORLD nếu người khác ghi được mà không có sticky.", "One line per mode: nine letters, plus SUID if setuid is on, plus WORLD if others can write and sticky is off."),
   [("0755 4755 0666 1777", "rwxr-xr-x\nrwsr-xr-x SUID\nrw-rw-rw- WORLD\nrwxrwxrwt")], ["0000 7777 7000 2070 4644 1666"],
   [("Đi qua ba chữ số sau, mỗi chữ số cho ba ký tự r, w, x.", "Walk through the last three digits; each gives three characters r, w, x."), ("Tệp có setuid chạy bằng quyền của chủ tệp, nên phải soát hết những tệp này của root.", "A setuid file runs with its owner's rights, so every such file owned by root needs a review.")],
   lambda r: " ".join(f"{r.choice((0, 0, 1, 2, 4, 6))}{r.randrange(8)}{r.randrange(8)}{r.randrange(8)}" for _ in range(r.randint(1, 6))), '''
for q in input().split():
    dau, *ba = map(int, q)
    ra = ""
    for i, x in enumerate(ba):
        chu = "sst"[i]
        ra += ("r" if x & 4 else "-") + ("w" if x & 2 else "-")
        if dau & 4 >> i:
            ra += chu if x & 1 else chu.upper()
        else:
            ra += "x" if x & 1 else "-"
    print(ra + " SUID" * (dau >> 2) + " WORLD" * (ba[2] & 2 and not dau & 1))
''')

nc("an_thoat_html", "hk_xss", 1, ("Đưa lời bình luận lên trang một cách an toàn", "Show a comment safely on a page"),
   ("Trước khi chèn chữ người dùng gõ vào HTML phải đổi năm ký tự: & thành &amp;, < thành &lt;, > thành &gt;, \" thành &quot;, ' thành &#x27;. Nhờ vậy trình duyệt hiện chúng thay vì chạy chúng.",
    "Before putting user text into HTML, five characters must change: & to &amp;, < to &lt;, > to &gt;, \" to &quot; and ' to &#x27;. The browser then displays them instead of running them."),
   ("Một dòng.", "One line."), ("Dòng đó sau khi đổi.", "The line after the change."),
   [("<b>Tom & 'Jerry'</b>", "&lt;b&gt;Tom &amp; &#x27;Jerry&#x27;&lt;/b&gt;")], ["&lt;", "\"", "plain text"],
   [("Đổi & trước tiên, nếu không các dấu & vừa thêm sẽ bị đổi lần nữa.", "Change & first, or the & signs you just added get changed again."), ("Cách này đủ cho nội dung và thuộc tính có dấu nháy, không đủ khi chèn vào thẻ script hay địa chỉ URL.", "This is enough for content and quoted attributes, but not inside a script tag or a URL.")],
   lambda r: "".join(r.choice(("<", ">", "&", "'", '"', "a", "b", " x ", "&amp;", "img", "=")) for _ in range(r.randint(1, 20))) + ".", '''
s = input()
for a, b in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ('"', "&quot;"), ("'", "&#x27;")):
    s = s.replace(a, b)
print(s)
''')
