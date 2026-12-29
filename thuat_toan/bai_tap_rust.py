"""
BÀI TẬP RUST

Đề và bộ sinh dữ liệu cùng khuôn với bai_tap_nc.py; lời giải Python chỉ dùng để tính output mẫu.
Mã Rust nằm ở thuat_toan/bai_tap_rs/: <khoá>.rs là lời giải, <khoá>.dau.rs là mã nạp sẵn vào ô soạn.
Bài có loi_dich là bài sửa lỗi: mã nạp sẵn cố ý không biên dịch được, với đúng mã lỗi đó.
"""

from pathlib import Path

from .bai_tap import BAI_TAP, _so
from .bai_tap_nc import nc

MA_RS = Path(__file__).parent / "bai_tap_rs"
SUA = (" Mã trong ô soạn chưa biên dịch được: đọc thông báo lỗi {} rồi sửa.", " The code in the editor does not compile yet: read error {} and fix it.")


def rs(khoa, bai, muc, ten, de, vao, ra, mau, khac, goi_y, sinh, loi_giai, loi_dich=None):
    if loi_dich:
        de = tuple(d + s.format(loi_dich) for d, s in zip(de, SUA))
    nc(khoa, bai, muc, ten, de, vao, ra, mau, khac, goi_y, sinh, loi_giai)
    BAI_TAP[khoa] |= {"rs_dau": (MA_RS / f"{khoa}.dau.rs").read_text("utf-8"), "loi_dich": loi_dich}


def _dong(r, a, b, f):
    """n dòng lệnh ngẫu nhiên, dòng đầu là n."""
    n = r.randint(a, b)
    return f"{n}\n" + "\n".join(f() for _ in range(n))


TEN = ("an", "binh", "chi", "dung", "giang", "hoa")
TU = ("rust", "borrow", "Zürich", "日本語", "crate", "naïve", "smörgås", "ok", "🦀crab", "Ωmega", "match", "Привет")

# ==============================================================================
# RUST CƠ BẢN
# ==============================================================================
rs("rs_tran_so", "ru_bien", 1, ("Bốn cách cộng hai số u8", "Four ways to add two u8 values"),
   ("Kiểu u8 chỉ chứa 0 đến 255. Với mỗi cặp số, in kết quả của wrapping_add, saturating_add và checked_add. Khi checked_add trả về None thì in none.",
    "A u8 holds only 0 to 255. For each pair, print the results of wrapping_add, saturating_add and checked_add. When checked_add returns None, print none."),
   ("Dòng đầu là n (n ≤ 50). Mỗi dòng sau có hai số từ 0 đến 255.", "The first line is n (n ≤ 50). Each following line has two numbers from 0 to 255."),
   ("Mỗi cặp một dòng gồm ba giá trị.", "One line of three values per pair."),
   [("2\n200 100\n7 8", "44 255 none\n15 15 15")], ["1\n255 1", "1\n0 0", "2\n255 255\n128 127"],
   [("Đọc số bằng parse::<u8>() để cả hai biến đều là u8.", "Read the numbers with parse::<u8>() so both variables are u8."),
    ("checked_add trả về Option<u8>: dùng match, hoặc map_or để đổi None thành chữ.", "checked_add returns Option<u8>: use match, or map_or to turn None into text.")],
   lambda r: _dong(r, 1, 8, lambda: f"{r.randint(0, 255)} {r.randint(0, 255)}"), '''
for _ in range(int(input())):
    a, b = map(int, input().split())
    s = a + b
    print(s % 256, min(s, 255), s if s < 256 else "none")
''')

rs("rs_collatz", "ru_dieu_khien", 1, ("Dãy Collatz", "The Collatz sequence"),
   ("Từ số n: nếu chẵn thì chia 2, nếu lẻ thì nhân 3 cộng 1, dừng khi bằng 1. Đếm số bước và tìm số lớn nhất gặp trên đường đi. Có n nhỏ mà số lớn nhất vượt quá u32, nên hãy chọn kiểu cho đúng.",
    "Start from n: halve it if even, otherwise multiply by 3 and add 1, and stop at 1. Count the steps and find the largest number on the way. Some small n reach values beyond u32, so choose the type with care."),
   ("Một số nguyên n (1 ≤ n ≤ 10⁶).", "One integer n (1 ≤ n ≤ 10⁶)."), ("Số bước và số lớn nhất.", "The number of steps and the largest number."),
   [("6", "8 16")], ["1", "27", "113383", "999999"],
   [("Dùng while và một biến đếm khai báo bằng let mut.", "Use while and a counter declared with let mut."),
    ("if trong Rust là biểu thức: n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };", "In Rust, if is an expression: n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };")],
   lambda r: str(r.randint(1, 10 ** r.randint(1, 6))), '''
n = int(input())
buoc, lon = 0, n
while n != 1:
    n = n // 2 if n % 2 == 0 else 3 * n + 1
    buoc += 1
    lon = max(lon, n)
print(buoc, lon)
''')

rs("rs_so_huu", "ru_so_huu", 1, ("Giá trị đã bị chuyển đi", "The value was moved"),
   ("In tổng số chữ cái của mọi từ, rồi in từ dài nhất (nếu nhiều từ dài bằng nhau thì lấy từ đứng trước).", "Print the total number of letters in all words, then the longest word (the first one if there is a tie)."),
   ("Một dòng gồm 1 đến 50 từ không dấu.", "One line of 1 to 50 plain words."), ("Dòng 1: tổng số chữ cái. Dòng 2: từ dài nhất.", "Line 1: the total number of letters. Line 2: the longest word."),
   [("the crab owns a shell", "17\nshell")], ["a", "aa bb", "one three seven"],
   [("Gọi total(words) chuyển quyền sở hữu vào hàm, sau đó words không dùng được nữa.", "Calling total(words) moves ownership into the function, so words cannot be used afterwards."),
    ("Hàm chỉ cần đọc thì nhận &[String] và người gọi truyền &words. Không cần clone().", "A function that only reads should take &[String], and the caller passes &words. No clone() needed.")],
   lambda r: " ".join("".join(r.choice("abcdeorstu") for _ in range(r.randint(1, 9))) for _ in range(r.randint(1, 9))), '''
tu = input().split()
print(sum(map(len, tu)))
print(max(tu, key=len))
''', "E0382")

rs("rs_muon", "ru_muon", 1, ("Vừa đọc vừa sửa một Vec", "Reading and changing a Vec at once"),
   ("Cho một dãy số. Lặp k lần: thêm vào cuối dãy tổng của phần tử đầu và phần tử cuối.", "You have a list of numbers. Repeat k times: append the sum of the first and the last element."),
   ("Dòng 1: n và k (1 ≤ n ≤ 50, 0 ≤ k ≤ 50). Dòng 2: n số nguyên, trị tuyệt đối không quá 10⁶.", "Line 1: n and k (1 ≤ n ≤ 50, 0 ≤ k ≤ 50). Line 2: n integers with absolute value up to 10⁶."), ("Dãy sau cùng trên một dòng.", "The final list on one line."),
   [("3 2\n5 1 2", "5 1 2 7 12")], ["1 0\n9", "1 5\n1", "2 3\n-4 4"],
   [("Khi còn giữ tham chiếu tới một phần tử thì không được push, vì push có thể dời cả vùng nhớ.", "While a reference to an element is alive you cannot push, because push may move the whole buffer."),
    ("Số nguyên có trait Copy: chép giá trị ra bằng let last = *v.last().unwrap(); là tham chiếu kết thúc ngay.", "Integers are Copy: with let last = *v.last().unwrap(); you copy the value out and the reference ends at once.")],
   lambda r: (lambda n: f"{n} {r.randint(0, 9)}\n{_so(r, n, -50, 50)}")(r.randint(1, 8)), '''
n, k = map(int, input().split())
v = list(map(int, input().split()))
for _ in range(k):
    v.append(v[0] + v[-1])
print(*v)
''', "E0502")

rs("rs_cua_so", "ru_muon", 2, ("Đoạn k phần tử có tổng lớn nhất", "The window of k elements with the largest sum"),
   ("Tìm đoạn gồm k số đứng liền nhau có tổng lớn nhất. Hàm của bạn nhận &[i64] và trả về một lát cắt &[i64] trỏ vào chính dãy đó, không chép số nào.",
    "Find the k consecutive numbers with the largest sum. Your function takes &[i64] and returns a slice &[i64] into that same list, copying nothing."),
   ("Dòng 1: n và k (1 ≤ k ≤ n ≤ 10⁵). Dòng 2: n số nguyên, trị tuyệt đối không quá 10⁶.", "Line 1: n and k (1 ≤ k ≤ n ≤ 10⁵). Line 2: n integers with absolute value up to 10⁶."),
   ("Dòng 1: tổng lớn nhất. Dòng 2: k số của đoạn đó; nếu có nhiều đoạn thì lấy đoạn bắt đầu sớm nhất.", "Line 1: the largest sum. Line 2: the k numbers; if several windows tie, take the one that starts first."),
   [("6 2\n1 5 -2 4 4 0", "8\n4 4")], ["1 1\n-7", "4 4\n1 2 3 4", "4 2\n3 3 3 3"],
   [("Giữ tổng của đoạn hiện tại. Trượt một bước thì cộng số mới vào và trừ số vừa ra.", "Keep the sum of the current window. Sliding one step adds the new number and subtracts the one that left."),
    ("Nhớ chỉ số bắt đầu tốt nhất rồi trả về &v[start..start + k].", "Remember the best start index, then return &v[start..start + k].")],
   lambda r: (lambda n: f"{n} {r.randint(1, n)}\n{_so(r, n, -20, 20)}")(r.randint(1, 12)), '''
n, k = map(int, input().split())
v = list(map(int, input().split()))
tong = nhat = sum(v[:k])
dau = 0
for i in range(k, n):
    tong += v[i] - v[i - k]
    if tong > nhat:
        nhat, dau = tong, i - k + 1
print(nhat)
print(*v[dau:dau + k])
''')

rs("rs_utf8", "ru_chuoi", 1, ("Byte hay ký tự?", "Bytes or characters?"),
   ("Với mỗi từ, in số byte, số ký tự (char) và từ viết ngược theo từng char. Một char chiếm 1 đến 4 byte trong UTF-8, nên s.len() không phải số ký tự.",
    "For each word, print the number of bytes, the number of chars, and the word reversed char by char. A char takes 1 to 4 bytes in UTF-8, so s.len() is not the number of characters."),
   ("Một dòng gồm 1 đến 20 từ UTF-8.", "One line of 1 to 20 UTF-8 words."), ("Mỗi từ một dòng.", "One line per word."),
   [("Zürich 日本語 ok", "7 6 hcirüZ\n9 3 語本日\n2 2 ko")], ["a", "🦀crab", "Привет Ωmega"],
   [("len() đếm byte, chars().count() đếm char.", "len() counts bytes, chars().count() counts chars."), ("s.chars().rev().collect::<String>() ghép các char thành chuỗi mới.", "s.chars().rev().collect::<String>() joins the chars into a new string.")],
   lambda r: " ".join(r.choice(TU) for _ in range(r.randint(1, 7))), '''
for tu in input().split():
    print(len(tu.encode()), len(tu), tu[::-1])
''')

rs("rs_kho", "ru_struct", 1, ("Struct quản lý kho hàng", "A struct that runs a stockroom"),
   ("Viết struct Stock có các phương thức in, out và total. IN tên số thêm hàng. OUT tên số lấy hàng ra; không đủ hàng thì in SHORT kèm số còn thiếu và giữ nguyên kho. Cuối cùng in tổng số hàng còn lại.",
    "Write a Stock struct with methods to add, take and total. IN name count adds goods. OUT name count takes goods; if there are too few, print SHORT and how many are missing, and leave the stock unchanged. At the end print the total number of goods left."),
   ("Dòng 1: n (n ≤ 200). Sau đó n lệnh, số lượng từ 1 đến 10⁶.", "Line 1: n (n ≤ 200). Then n commands with counts from 1 to 10⁶."), ("Các dòng SHORT theo thứ tự, rồi tổng.", "The SHORT lines in order, then the total."),
   [("4\nIN bolt 10\nOUT bolt 4\nOUT nut 3\nIN nut 1", "SHORT 3\n7")], ["1\nOUT bolt 1", "2\nIN nut 5\nOUT nut 5"],
   [("Phương thức sửa dữ liệu nhận &mut self, phương thức chỉ đọc nhận &self.", "A method that changes data takes &mut self; one that only reads takes &self."),
    ("Để take trả về Result<(), u64> với Err chứa số còn thiếu; phần in nằm trong main.", "Let take return Result<(), u64> with the missing count in Err; keep the printing in main.")],
   lambda r: _dong(r, 2, 10, lambda: f"{r.choice(('IN', 'OUT'))} {r.choice(('bolt', 'nut', 'gear'))} {r.randint(1, 20)}"), '''
kho = {}
for _ in range(int(input())):
    lenh, ten, so = input().split()
    con, so = kho.get(ten, 0), int(so)
    if lenh == "IN":
        kho[ten] = con + so
    elif con < so:
        print("SHORT", so - con)
    else:
        kho[ten] = con - so
print(sum(kho.values()))
''')

rs("rs_robot", "ru_enum", 1, ("Robot nghe lệnh bằng enum", "A robot driven by an enum"),
   ("Robot bắt đầu ở (0, 0), nhìn về hướng bắc. F n tiến n ô, L quay trái, R quay phải, J x y nhảy tới (x, y). Đổi mỗi dòng thành một giá trị của enum Command rồi xử lý bằng match.",
    "The robot starts at (0, 0) facing north. F n moves n cells forward, L turns left, R turns right, J x y jumps to (x, y). Turn each line into a value of the enum Command and handle it with match."),
   ("Dòng 1: số lệnh n (n ≤ 100). Sau đó n lệnh, các số có trị tuyệt đối không quá 1000.", "Line 1: the number of commands n (n ≤ 100). Then n commands; numbers have absolute value up to 1000."), ("x, y và hướng (N, E, S, W).", "x, y and the direction (N, E, S, W)."),
   [("4\nF 3\nR\nF 2\nL", "2 3 N")], ["1\nJ -5 7", "4\nL\nL\nL\nF 1"],
   [("Mỗi biến thể mang dữ liệu riêng: Forward(i32), Left, Right, Jump { x: i32, y: i32 }.", "Each variant carries its own data: Forward(i32), Left, Right, Jump { x: i32, y: i32 }."),
    ("match phải xét đủ mọi biến thể; quên một cái là trình biên dịch báo E0004.", "match must cover every variant; forget one and the compiler reports E0004.")],
   lambda r: _dong(r, 2, 10, lambda: r.choice((f"F {r.randint(1, 9)}", f"F {r.randint(1, 9)}", "L", "R", f"J {r.randint(-9, 9)} {r.randint(-9, 9)}"))), '''
x = y = h = 0
for _ in range(int(input())):
    lenh, *t = input().split()
    t = list(map(int, t))
    if lenh == "F":
        dx, dy = ((0, 1), (1, 0), (0, -1), (-1, 0))[h]
        x, y = x + dx * t[0], y + dy * t[0]
    elif lenh == "J":
        x, y = t
    else:
        h = (h + (1 if lenh == "R" else 3)) % 4
print(x, y, "NESW"[h])
''')

rs("rs_option", "ru_enum", 2, ("Tìm sếp của sếp bằng Option", "Finding the boss's boss with Option"),
   ("Mỗi người có nhiều nhất một quản lý trực tiếp. Với từng câu hỏi, in tên quản lý của quản lý người đó, hoặc none nếu không có. Hãy nối các bước bằng and_then hoặc toán tử ?, đừng gọi unwrap.",
    "Everyone has at most one direct manager. For each question, print the manager of that person's manager, or none. Chain the steps with and_then or the ? operator and do not call unwrap."),
   ("Dòng 1: n và q (n, q ≤ 100). Sau đó n dòng: tên người và tên quản lý. Cuối cùng là q dòng, mỗi dòng một tên.", "Line 1: n and q (n, q ≤ 100). Then n lines: a person and their manager. Then q lines with one name each."), ("q dòng.", "q lines."),
   [("2 3\nan binh\nbinh chi\nan\nbinh\nhoa", "chi\nnone\nnone")], ["0 1\nan", "1 1\nan chi\nan"],
   [("Một hàm trả về Option<&str> dùng được ?: let m = bosses.get(name)?; bosses.get(m).copied()", "A function that returns Option<&str> can use ?: let m = bosses.get(name)?; bosses.get(m).copied()"),
    ("unwrap_or(\"none\") đổi Option thành chữ để in.", "unwrap_or(\"none\") turns the Option into text to print.")],
   lambda r: (lambda d, q: f"{len(d)} {len(q)}\n" + "\n".join(d + q))([f"{a} {r.choice(TEN[i + 1:])}" for i, a in enumerate(TEN[:-1]) if r.random() < 0.8], [r.choice(TEN) for _ in range(r.randint(1, 6))]), '''
n, q = map(int, input().split())
sep = dict(input().split() for _ in range(n))
for _ in range(q):
    print(sep.get(sep.get(input().strip()), "none"))
''')

# ==============================================================================
# RUST NÂNG CAO
# ==============================================================================
def _cau_hinh(r):
    d = [f"{r.choice(('port', 'baud', 'retry', 'gain'))}={r.randint(-99, 9999)}" for _ in range(r.randint(1, 7))]
    if r.random() < 0.7:
        i = r.randrange(len(d))
        d[i] = r.choice((d[i].replace("=", ""), d[i].split("=")[0] + "=" + r.choice(("fast", "1x", "", "99999999999")), "=" + d[i].split("=")[1]))
    return f"{len(d)}\n" + "\n".join(d)


rs("rs_cau_hinh", "ru_loi", 2, ("Đọc cấu hình và báo lỗi rõ ràng", "Read a config and report errors clearly"),
   ("Mỗi dòng cấu hình có dạng khoá=số, số thuộc kiểu i32. In tổng các số. Gặp dòng hỏng đầu tiên thì chỉ in lỗi của dòng đó: missing = khi thiếu dấu bằng, empty key khi khoá rỗng, bad number khi phần sau không phải số i32 hợp lệ (thử theo đúng thứ tự đó).",
    "Each config line has the form key=number, with an i32 number. Print the sum of the numbers. At the first bad line print only its error: missing = when there is no equals sign, empty key when the key is empty, bad number when the rest is not a valid i32 (check in that order)."),
   ("Dòng 1: n (n ≤ 100). Sau đó n dòng không có dấu cách.", "Line 1: n (n ≤ 100). Then n lines without spaces."), ("sum và tổng, hoặc line, số thứ tự dòng (từ 1), dấu hai chấm và lỗi.", "sum and the total, or line, the line number (from 1), a colon and the error."),
   [("2\nport=80\nbaud=9600", "sum 9680"), ("2\nport=80\nbaud=fast", "line 2: bad number")], ["1\nport80", "1\n=5", "2\na=2147483647\nb=1", "1\na=2147483648"],
   [("Viết enum ConfigError và để hàm đọc một dòng trả về Result<i32, ConfigError>.", "Write an enum ConfigError and let the function that reads one line return Result<i32, ConfigError>."),
    ("split_once('=').ok_or(ConfigError::MissingEquals)? dừng sớm khi lỗi. Tổng cần kiểu i64.", "split_once('=').ok_or(ConfigError::MissingEquals)? returns early on error. The sum needs i64.")],
   _cau_hinh, r'''
import re
n, tong, loi = int(input()), 0, ""
for i in range(1, n + 1):
    khoa, bang, so = input().strip().partition("=")
    if not bang:
        loi = "missing ="
    elif not khoa:
        loi = "empty key"
    elif not re.fullmatch(r"[+-]?[0-9]+", so) or not -2**31 <= int(so) < 2**31:
        loi = "bad number"
    if loi:
        print(f"line {i}: {loi}")
        break
    tong += int(so)
else:
    print("sum", tong)
''')

rs("rs_nhat_ky", "ru_bo_suu_tap", 1, ("Gom nhật ký theo người dùng", "Group a log by user"),
   ("Mỗi dòng nhật ký có tên và số mili giây xử lý. Với từng người, in số lần, tổng thời gian và lần lâu nhất, theo thứ tự bảng chữ cái.", "Each log line has a name and a time in milliseconds. For each user print the number of requests, the total time and the longest one, in alphabetical order."),
   ("Dòng 1: n (1 ≤ n ≤ 1000). Sau đó n dòng: tên và số từ 0 đến 10⁶.", "Line 1: n (1 ≤ n ≤ 1000). Then n lines: a name and a number from 0 to 10⁶."), ("Mỗi người một dòng.", "One line per user."),
   [("4\nbinh 30\nan 5\nbinh 12\nan 9", "an 2 14 9\nbinh 2 42 30")], ["1\nan 0", "3\nan 1\nan 1\nan 1"],
   [("map.entry(name).or_default() trả về &mut tới giá trị, tạo mới nếu chưa có.", "map.entry(name).or_default() returns a &mut to the value and creates it when missing."), ("BTreeMap duyệt theo thứ tự khoá, nên không cần sắp xếp.", "BTreeMap iterates in key order, so no sorting is needed.")],
   lambda r: _dong(r, 2, 12, lambda: f"{r.choice(TEN)} {r.randint(0, 500)}"), '''
kho = {}
for _ in range(int(input())):
    ten, ms = input().split()
    kho.setdefault(ten, []).append(int(ms))
for ten in sorted(kho):
    print(ten, len(kho[ten]), sum(kho[ten]), max(kho[ten]))
''')

rs("rs_hinh", "ru_trait", 2, ("Nhiều hình trong một Vec nhờ trait", "Many shapes in one Vec through a trait"),
   ("Có ba loại hình: rect a b, square a và tri a b (tam giác vuông có hai cạnh góc vuông a, b). Viết trait Shape có hàm twice_area và name, cất mọi hình vào Vec<Box<dyn Shape>>. In hai lần tổng diện tích và tên hình lớn nhất (hình đứng trước nếu bằng nhau).",
    "There are three kinds of shape: rect a b, square a, and tri a b (a right triangle with legs a and b). Write a trait Shape with twice_area and name, and keep all shapes in a Vec<Box<dyn Shape>>. Print twice the total area and the name of the largest shape (the first one on a tie)."),
   ("Dòng 1: n (1 ≤ n ≤ 100). Sau đó n hình, cạnh từ 1 đến 10⁴.", "Line 1: n (1 ≤ n ≤ 100). Then n shapes with sides from 1 to 10⁴."), ("Hai giá trị trên một dòng.", "Two values on one line."),
   [("3\nrect 2 3\nsquare 2\ntri 6 5", "50 tri")], ["1\nsquare 1", "2\ntri 2 2\nrect 1 2"],
   [("Dùng số nguyên: hai lần diện tích tam giác vuông là a × b.", "Stay with integers: twice the area of a right triangle is a × b."), ("max_by_key lấy phần tử cuối khi bằng nhau. Muốn lấy phần tử đầu thì duyệt ngược bằng rev().", "max_by_key keeps the last element on a tie. To keep the first, iterate backwards with rev().")],
   lambda r: _dong(r, 1, 8, lambda: r.choice((f"rect {r.randint(1, 9)} {r.randint(1, 9)}", f"square {r.randint(1, 9)}", f"tri {r.randint(1, 12)} {r.randint(1, 12)}"))), '''
hinh = []
for _ in range(int(input())):
    ten, *c = input().split()
    a, b = int(c[0]), int(c[-1])
    hinh.append((a * b * (1 if ten == "tri" else 2), ten))
print(sum(s for s, _ in hinh), max(hinh, key=lambda x: x[0])[1])
''')


def _min_stack(r):
    chu = r.random() < 0.5
    return f"{'str' if chu else 'int'} " + _dong(r, 3, 12, lambda: r.choice(("POP", "MIN", "PUSH", "PUSH")).replace("PUSH", f"PUSH {r.choice(TEN) if chu else r.randint(-20, 20)}"))


rs("rs_min_stack", "ru_trait", 2, ("Ngăn xếp generic biết phần tử nhỏ nhất", "A generic stack that knows its minimum"),
   ("Viết MinStack<T> một lần rồi dùng cho cả số lẫn chuỗi. PUSH x đẩy vào, POP lấy ra và in, MIN in phần tử nhỏ nhất mà không lấy ra. Ngăn xếp rỗng thì in empty. MIN phải chạy trong O(1).",
    "Write MinStack<T> once and use it for both numbers and strings. PUSH x pushes, POP removes and prints, MIN prints the smallest element without removing it. Print empty when the stack is empty. MIN must run in O(1)."),
   ("Dòng 1: int hoặc str, rồi số lệnh n (n ≤ 1000). Sau đó n lệnh.", "Line 1: int or str, then the number of commands n (n ≤ 1000). Then n commands."), ("Kết quả của mỗi lệnh POP và MIN trên một dòng.", "The result of each POP and MIN on its own line."),
   [("int 5\nPUSH 9\nPUSH 10\nMIN\nPOP\nPOP", "9\n10\n9"), ("str 3\nPUSH hoa\nPUSH an\nMIN", "an")], ["int 2\nPOP\nMIN", "int 5\nPUSH 1\nPUSH 1\nPOP\nMIN\nPOP"],
   [("Cất từng cặp (giá trị, nhỏ nhất từ đáy tới đây).", "Store pairs of (value, minimum from the bottom up to here)."), ("Ràng buộc cần có: T: Ord + Clone. Hàm chạy lệnh cần thêm FromStr và Display.", "The bounds you need: T: Ord + Clone. The function that runs commands also needs FromStr and Display.")],
   _min_stack, '''
loai, n = input().split()
v = []
for _ in range(int(n)):
    lenh, *x = input().split()
    if lenh == "PUSH":
        v.append(int(x[0]) if loai == "int" else x[0])
    elif not v:
        print("empty")
    else:
        print(v.pop() if lenh == "POP" else min(v))
''')

rs("rs_vong_doi", "ru_vong_doi", 2, ("Hàm trả về tham chiếu nào?", "Which reference does it return?"),
   ("Với mỗi cặp từ, in từ dài hơn; bằng nhau thì in từ thứ nhất. Cuối cùng in từ dài nhất trong mọi kết quả (từ đứng trước nếu bằng nhau). Mọi hàm đều trả về tham chiếu, không tạo String mới.",
    "For each pair of words print the longer one, or the first if they are equally long. Finally print the longest of all results (the earliest on a tie). Every function returns a reference; no new String is made."),
   ("Dòng 1: n (1 ≤ n ≤ 100). Sau đó n dòng, mỗi dòng hai từ không dấu.", "Line 1: n (1 ≤ n ≤ 100). Then n lines of two plain words."), ("n dòng, rồi dòng cuối là từ dài nhất.", "n lines, then a final line with the longest word."),
   [("2\nlife time\nbox reference", "life\nreference\nreference")], ["1\na b", "2\nab cd\nef gh"],
   [("Kết quả có thể đến từ a hoặc b, nên trình biên dịch cần biết nó sống bao lâu. Dấu nháy 'a nói rằng nó sống không lâu hơn cả hai.", "The result may come from a or b, so the compiler must know how long it lives. The 'a mark says it lives no longer than both."),
    ("fn longer<'a>(a: &'a str, b: &'a str) -> &'a str. Vòng đời chỉ mô tả, không làm giá trị sống lâu thêm.", "fn longer<'a>(a: &'a str, b: &'a str) -> &'a str. A lifetime only describes; it never makes a value live longer.")],
   lambda r: _dong(r, 1, 6, lambda: " ".join("".join(r.choice("abcdefgh") for _ in range(r.randint(1, 7))) for _ in "ab")), '''
kq = []
for _ in range(int(input())):
    a, b = input().split()
    kq.append(max(a, b, key=len))
print(*kq, max(kq, key=len), sep="\\n")
''', "E0106")

rs("rs_lap", "ru_lap", 1, ("Thống kê bằng chuỗi iterator", "Statistics with an iterator chain"),
   ("Cho một dãy số nguyên. In tổng bình phương các số lẻ, số lượng số âm, và khoảng cách lớn nhất giữa hai số đứng cạnh nhau (0 nếu chỉ có một số). Thử viết không dùng vòng lặp for nào.",
    "You have a list of integers. Print the sum of squares of the odd numbers, the count of negative numbers, and the largest gap between two neighbours (0 if there is one number). Try to write it without any for loop."),
   ("Dòng 1: n (1 ≤ n ≤ 1000). Dòng 2: n số, trị tuyệt đối không quá 10⁶.", "Line 1: n (1 ≤ n ≤ 1000). Line 2: n numbers with absolute value up to 10⁶."), ("Ba số trên một dòng.", "Three numbers on one line."),
   [("5\n1 -3 4 10 7", "59 1 7")], ["1\n0", "3\n-1 -1 -1", "2\n-1000000 1000000"],
   [("Trong Rust, -3 % 2 là -1. So với 0, đừng so với 1.", "In Rust, -3 % 2 is -1. Compare with 0, not with 1."), ("v.windows(2) cho từng cặp cạnh nhau; max() trả về Option vì có thể không có cặp nào.", "v.windows(2) yields each neighbouring pair; max() returns an Option because there may be none.")],
   lambda r: (lambda n: f"{n}\n{_so(r, n, -30, 30)}")(r.randint(1, 10)), '''
input()
v = list(map(int, input().split()))
print(sum(x * x for x in v if x % 2), sum(x < 0 for x in v), max((abs(a - b) for a, b in zip(v, v[1:])), default=0))
''')

rs("rs_iterator", "ru_lap", 2, ("Tự viết một Iterator", "Write your own Iterator"),
   ("Dãy số bắt đầu bằng a, b; mỗi số sau là tổng của hai số trước. Cài đặt trait Iterator cho struct của bạn, rồi chỉ dùng các hàm có sẵn của Iterator để in tổng các số chẵn không vượt quá m và số lượng số không vượt quá m.",
    "A sequence starts with a and b; every later number is the sum of the previous two. Implement the Iterator trait for your struct, then use only the built-in Iterator methods to print the sum of the even numbers not above m, and how many numbers are not above m."),
   ("Ba số a, b, m (1 ≤ a ≤ b ≤ 1000, 1 ≤ m ≤ 10¹⁵).", "Three numbers a, b, m (1 ≤ a ≤ b ≤ 1000, 1 ≤ m ≤ 10¹⁵)."), ("Hai số trên một dòng.", "Two numbers on one line."),
   [("1 2 20", "10 6")], ["5 5 1", "1 1 1000000000000000", "2 4 4"],
   [("Chỉ cần viết next(). Mọi hàm khác như take_while, filter, sum đều có sẵn.", "You only write next(). Every other method, such as take_while, filter and sum, comes for free."), ("Dãy vô hạn không sao, vì iterator chỉ tính khi được hỏi. take_while dừng nó lại.", "An infinite sequence is fine because iterators compute only on demand. take_while stops it.")],
   lambda r: (lambda a: f"{a} {r.randint(a, 60)} {r.randint(1, 10 ** r.randint(1, 15))}")(r.randint(1, 40)), '''
a, b, m = map(int, input().split())
day = []
while a <= m:
    day.append(a)
    a, b = b, a + b
print(sum(x for x in day if x % 2 == 0), len(day))
''')

rs("rs_cay", "ru_con_tro", 2, ("Cây tìm kiếm nhị phân với Option<Box>", "A binary search tree with Option<Box>"),
   ("Chèn lần lượt các số vào cây tìm kiếm nhị phân, bỏ qua số đã có. In các số theo thứ tự tăng, rồi in chiều cao của cây (cây một nút cao 1).", "Insert the numbers one by one into a binary search tree, skipping duplicates. Print the numbers in increasing order, then the height of the tree (a single node has height 1)."),
   ("Dòng 1: n (1 ≤ n ≤ 500). Dòng 2: n số nguyên, trị tuyệt đối không quá 10⁹.", "Line 1: n (1 ≤ n ≤ 500). Line 2: n integers with absolute value up to 10⁹."), ("Hai dòng.", "Two lines."),
   [("5\n5 2 8 2 9", "2 5 8 9\n3")], ["1\n0", "4\n1 2 3 4", "3\n7 7 7"],
   [("Kiểu của nhánh là Option<Box<Node>>. Không có Box thì kích thước của Node là vô hạn (E0072).", "A branch has type Option<Box<Node>>. Without Box, Node would have infinite size (E0072)."), ("Chèn bằng vòng lặp: giữ let mut cur = &mut root; và while let Some(node) = cur, rồi đi xuống nhánh trái hoặc phải.", "Insert with a loop: keep let mut cur = &mut root; and while let Some(node) = cur, then go down left or right.")],
   lambda r: (lambda n: f"{n}\n{_so(r, n, -40, 40)}")(r.randint(1, 12)), '''
input()
v = list(dict.fromkeys(map(int, input().split())))

def cao(v):
    return 1 + max(cao([x for x in v if x < v[0]]), cao([x for x in v if x > v[0]])) if v else 0

print(*sorted(v))
print(cao(v))
''')


def _vi_chung(r):
    co, d = [], []
    for _ in range(r.randint(3, 12)):
        k = r.random()
        chua = [t for t in TEN if t not in co]
        if chua and (not co or k < 0.3):
            co.append(chua[0])
            d.append(f"NEW {chua[0]} {r.randint(0, 50)}")
        elif chua and k < 0.55:
            d.append(f"SHARE {r.choice(co)} {chua[0]}")
            co.append(chua[0])
        elif k < 0.7:
            co.remove(t := r.choice(co))
            d.append("DROP " + t)
        else:
            d.append(f"PAY {r.choice(co)} {r.randint(1, 40)}")
    return f"{len(d)}\n" + "\n".join(d)


rs("rs_vi_chung", "ru_con_tro", 3, ("Ví dùng chung với Rc<RefCell>", "A shared wallet with Rc<RefCell>"),
   ("NEW a x tạo ví có x đồng cho a. SHARE a b cho người mới b dùng chung ví của a. PAY a x trừ x đồng nếu đủ, không đủ thì in NO. DROP a: a thôi dùng ví; nếu không còn ai dùng thì ví bị huỷ, in FREE và số tiền còn lại. Cuối cùng in từng người theo bảng chữ cái: tên, số tiền trong ví, số người đang dùng ví đó.",
    "NEW a x creates a wallet with x coins for a. SHARE a b lets the new person b use a's wallet. PAY a x takes x coins if there are enough, otherwise prints NO. DROP a: a stops using the wallet; if nobody uses it any more it is destroyed, so print FREE and the coins left. At the end print each person in alphabetical order: name, coins in the wallet, number of people using it."),
   ("Dòng 1: n (n ≤ 100). Sau đó n lệnh hợp lệ, số tiền không quá 10⁶.", "Line 1: n (n ≤ 100). Then n valid commands with amounts up to 10⁶."), ("Các dòng NO và FREE theo thứ tự, rồi danh sách người.", "The NO and FREE lines in order, then the list of people."),
   [("5\nNEW an 50\nSHARE an binh\nPAY binh 20\nDROP an\nPAY binh 40", "NO\nbinh 30 1")], ["2\nNEW an 5\nDROP an", "4\nNEW an 5\nSHARE an binh\nSHARE binh chi\nPAY chi 5"],
   [("Rc::clone chỉ tăng bộ đếm, không chép ví. Rc::strong_count cho số người đang dùng.", "Rc::clone only raises a counter; it does not copy the wallet. Rc::strong_count gives the number of users."), ("Cài đặt trait Drop cho Wallet để in FREE: Rust tự gọi nó đúng lúc người dùng cuối cùng rời đi.", "Implement Drop for Wallet to print FREE: Rust calls it exactly when the last user leaves.")],
   _vi_chung, '''
vi = {}
for _ in range(int(input())):
    lenh, a, *t = input().split()
    if lenh == "NEW":
        vi[a] = [int(t[0])]
    elif lenh == "SHARE":
        vi[t[0]] = vi[a]
    elif lenh == "DROP":
        w = vi.pop(a)
        if not any(x is w for x in vi.values()):
            print("FREE", w[0])
    elif vi[a][0] >= int(t[0]):
        vi[a][0] -= int(t[0])
    else:
        print("NO")
for a in sorted(vi):
    print(a, vi[a][0], sum(x is vi[a] for x in vi.values()))
''')

rs("rs_luong", "ru_song_song", 2, ("Chia việc cho nhiều luồng", "Split the work between threads"),
   ("Cắt dãy số thành các khúc c phần tử (khúc cuối có thể ngắn hơn). Mỗi luồng tính tổng một khúc. In tổng từng khúc theo thứ tự, rồi tổng chung.",
    "Cut the list into chunks of c elements (the last one may be shorter). Each thread sums one chunk. Print the chunk sums in order, then the grand total."),
   ("Dòng 1: n và c (1 ≤ c ≤ n ≤ 1000, tối đa 16 khúc). Dòng 2: n số nguyên, trị tuyệt đối không quá 10⁶.", "Line 1: n and c (1 ≤ c ≤ n ≤ 1000, at most 16 chunks). Line 2: n integers with absolute value up to 10⁶."), ("Hai dòng.", "Two lines."),
   [("5 2\n1 2 3 4 5", "3 7 5\n15")], ["1 1\n-9", "4 4\n1 2 3 4"],
   [("thread::spawn đòi closure sống tới 'static, vì luồng có thể chạy lâu hơn hàm gọi nó. Tham chiếu tới v không thoả.", "thread::spawn needs a 'static closure because the thread may outlive the function that started it. A reference to v does not qualify."),
    ("thread::scope chờ mọi luồng xong trước khi thoát, nên luồng bên trong được mượn v: thread::scope(|s| { ... s.spawn(...) ... }).", "thread::scope waits for every thread before it returns, so threads inside may borrow v: thread::scope(|s| { ... s.spawn(...) ... }).")],
   lambda r: (lambda n: f"{n} {r.randint((n + 7) // 8, n)}\n{_so(r, n, -50, 50)}")(r.randint(1, 14)), '''
n, c = map(int, input().split())
v = list(map(int, input().split()))
print(*(sum(v[i:i + c]) for i in range(0, n, c)))
print(sum(v))
''', "E0597")

rs("rs_executor", "ru_async", 3, ("Tự viết executor cho async", "Write your own async executor"),
   ("Mỗi tác vụ là một Future cần được poll k lần mới xong (lần thứ k trả về Ready). Executor xếp các tác vụ vào hàng đợi, lấy tác vụ đầu hàng ra poll; nếu còn Pending thì đưa xuống cuối hàng. In tên và số thứ tự của lần poll làm tác vụ đó xong.",
    "Each task is a Future that must be polled k times (the k-th poll returns Ready). The executor keeps the tasks in a queue, takes the first and polls it; if it is still Pending it goes to the back. Print the name of each task and the number of the poll that finished it."),
   ("Dòng 1: n (1 ≤ n ≤ 20). Sau đó n dòng: tên và k (1 ≤ k ≤ 50).", "Line 1: n (1 ≤ n ≤ 20). Then n lines: a name and k (1 ≤ k ≤ 50)."), ("n dòng theo thứ tự hoàn thành.", "n lines in the order of completion."),
   [("3\nadc 3\nled 1\nuart 2", "led 2\nuart 5\nadc 6")], ["1\nadc 1", "2\nadc 1\nled 50"],
   [("Cất các tác vụ trong VecDeque<(String, Pin<Box<dyn Future<Output = ()>>>)>.", "Keep the tasks in a VecDeque<(String, Pin<Box<dyn Future<Output = ()>>>)>."), ("Executor poll liên tục không cần đánh thức: Context::from_waker(Waker::noop()).", "An executor that polls all the time needs no waking: Context::from_waker(Waker::noop()).")],
   lambda r: (lambda t: f"{len(t)}\n" + "\n".join(f"{x} {r.randint(1, 6)}" for x in t))(r.sample(("adc", "led", "uart", "spi", "wifi", "log"), r.randint(1, 6))), '''
hang = [[t, int(k)] for t, k in (input().split() for _ in range(int(input())))]
dem = 0
while hang:
    t = hang.pop(0)
    dem += 1
    t[1] -= 1
    if t[1]:
        hang.append(t)
    else:
        print(t[0], dem)
''')

rs("rs_module", "ru_module", 1, ("Trường riêng tư của module", "The private field of a module"),
   ("Module thermostat giữ nhiệt độ đặt trong khoảng 5 đến 30 độ. Lệnh UP n và DOWN n thay đổi nhiệt độ đặt; vượt khoảng thì dừng ở biên. In nhiệt độ sau mỗi lệnh. Sửa main, giữ trường target ở chế độ riêng tư.",
    "The module thermostat keeps a target temperature between 5 and 30 degrees. UP n and DOWN n change the target; it stops at the limits. Print the target after each command. Fix main and keep the field target private."),
   ("Dòng 1: nhiệt độ ban đầu (5 đến 30) và số lệnh n (n ≤ 100). Sau đó n lệnh, số từ 1 đến 50.", "Line 1: the initial temperature (5 to 30) and the number of commands n (n ≤ 100). Then n commands with numbers from 1 to 50."), ("n số, mỗi số một dòng.", "n numbers, one per line."),
   [("20 3\nUP 4\nUP 50\nDOWN 3", "24\n30\n27")], ["5 1\nDOWN 1", "30 2\nDOWN 50\nUP 1"],
   [("Trường không có pub thì mã ngoài module không đọc và không ghi được, nhờ vậy không ai đặt được 90 độ.", "Code outside the module can neither read nor write a field without pub, so nobody can set 90 degrees."), ("Thêm vào module một phương thức pub fn target(&self) -> i32 và gọi nó.", "Add a method pub fn target(&self) -> i32 to the module and call it.")],
   lambda r: f"{r.randint(5, 30)} " + _dong(r, 1, 8, lambda: f"{r.choice(('UP', 'DOWN'))} {r.randint(1, 15)}"), '''
t, n = map(int, input().split())
for _ in range(n):
    lenh, so = input().split()
    t = max(5, min(30, t + int(so) * (1 if lenh == "UP" else -1)))
    print(t)
''', "E0616")

rs("rs_hai_nua", "ru_unsafe", 2, ("Hai tham chiếu ghi vào hai nửa", "Two mutable references to two halves"),
   ("Cắt dãy tại vị trí k thành nửa trái và nửa phải. Với mỗi vị trí mà cả hai nửa đều có, đổi chỗ hai phần tử nếu phần tử bên trái lớn hơn. In dãy sau cùng.", "Cut the list at position k into a left and a right half. At every position that exists in both halves, swap the two elements if the left one is larger. Print the final list."),
   ("Dòng 1: n và k (1 ≤ k < n ≤ 1000). Dòng 2: n số nguyên.", "Line 1: n and k (1 ≤ k < n ≤ 1000). Line 2: n integers."), ("Dãy trên một dòng.", "The list on one line."),
   [("5 2\n9 1 4 5 6", "4 1 9 5 6")], ["2 1\n2 1", "3 2\n5 5 1"],
   [("Trình biên dịch không biết v[..k] và v[k..] rời nhau, nên từ chối hai lần mượn &mut.", "The compiler does not know that v[..k] and v[k..] are disjoint, so it rejects the two &mut borrows."), ("split_at_mut(k) trả về cả hai nửa. Bên trong nó dùng unsafe, còn người gọi thì không cần.", "split_at_mut(k) returns both halves. It uses unsafe inside, so the caller does not have to.")],
   lambda r: (lambda n: f"{n} {r.randint(1, n - 1)}\n{_so(r, n, -20, 20)}")(r.randint(2, 12)), '''
n, k = map(int, input().split())
v = list(map(int, input().split()))
for i in range(min(k, n - k)):
    if v[i] > v[k + i]:
        v[i], v[k + i] = v[k + i], v[i]
print(*v)
''', "E0499")

rs("rs_dem_nho", "ru_thuat_toan", 1, ("Đếm số nhỏ hơn bằng partition_point", "Count smaller numbers with partition_point"),
   ("Với mỗi câu hỏi x, in có bao nhiêu số trong dãy nhỏ hơn x và bao nhiêu số bằng x. Sắp xếp một lần, mỗi câu hỏi trả lời trong O(log n).", "For each query x, print how many numbers in the list are smaller than x and how many equal x. Sort once and answer each query in O(log n)."),
   ("Dòng 1: n và q (n, q ≤ 10⁵). Dòng 2: n số. Dòng 3: q câu hỏi. Các số có trị tuyệt đối không quá 10⁹.", "Line 1: n and q (n, q ≤ 10⁵). Line 2: n numbers. Line 3: q queries. All have absolute value up to 10⁹."), ("q dòng, mỗi dòng hai số.", "q lines of two numbers."),
   [("5 3\n4 1 4 7 2\n4 5 0", "2 2\n4 0\n0 0")], ["1 1\n3\n3", "3 2\n2 2 2\n2 3"],
   [("v.partition_point(|&y| y < x) trả về vị trí đầu tiên không thoả điều kiện, tức số lượng số nhỏ hơn x.", "v.partition_point(|&y| y < x) returns the first position that fails the test, which is the count of numbers smaller than x."), ("Gom output vào một String rồi in một lần. println! hàng trăm nghìn lần rất chậm.", "Collect the output in one String and print once. Hundreds of thousands of println! calls are slow.")],
   lambda r: (lambda n, q: f"{n} {q}\n{_so(r, n, -9, 9)}\n{_so(r, q, -10, 10)}")(r.randint(1, 12), r.randint(1, 6)), '''
from bisect import bisect_left, bisect_right
input()
v = sorted(map(int, input().split()))
for x in map(int, input().split()):
    i = bisect_left(v, x)
    print(i, bisect_right(v, x) - i)
''')


def _duong(r):
    n = r.randint(2, 8)
    d = [f"{r.randint(1, n)} {r.randint(1, n)} {r.randint(1, 20)}" for _ in range(r.randint(1, 2 * n))]
    return f"{n} {len(d)}\n" + "\n".join(d)


rs("rs_dijkstra", "ru_thuat_toan", 2, ("Dijkstra với BinaryHeap", "Dijkstra with BinaryHeap"),
   ("Đường một chiều nối các trạm, mỗi đường có số phút đi. In thời gian ngắn nhất từ trạm 1 tới từng trạm, -1 nếu không tới được.", "One-way roads connect the stations, each with a travel time in minutes. Print the shortest time from station 1 to every station, or -1 if it cannot be reached."),
   ("Dòng 1: n và m (n, m ≤ 10⁵). Sau đó m dòng u, v, w (1 ≤ w ≤ 10⁹).", "Line 1: n and m (n, m ≤ 10⁵). Then m lines u, v, w (1 ≤ w ≤ 10⁹)."), ("n số trên một dòng.", "n numbers on one line."),
   [("4 4\n1 2 5\n1 3 1\n3 2 2\n2 1 1", "0 3 1 -1")], ["2 1\n1 1 3", "2 2\n1 2 1000000000\n1 2 7"],
   [("BinaryHeap lấy ra phần tử lớn nhất. Bọc bằng Reverse((dist, node)) để lấy phần tử nhỏ nhất.", "BinaryHeap pops the largest element. Wrap it as Reverse((dist, node)) to pop the smallest."), ("Khi lấy ra một cặp cũ (dist lớn hơn giá trị đã biết) thì bỏ qua. Dùng u64 cho tổng.", "Skip a stale pair (dist larger than the known value) when you pop it. Use u64 for the totals.")],
   _duong, '''
import heapq
n, m = map(int, input().split())
ke = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v, w = map(int, input().split())
    ke[u].append((v, w))
xa = [-1] * (n + 1)
hang = [(0, 1)]
while hang:
    d, u = heapq.heappop(hang)
    if xa[u] < 0:
        xa[u] = d
        for v, w in ke[u]:
            heapq.heappush(hang, (d + w, v))
print(*xa[1:])
''')

# ==============================================================================
# RUST NHÚNG
# ==============================================================================
rs("rs_no_std", "nh_ru_no_std", 2, ("Định dạng chữ không cần heap", "Format text without a heap"),
   ("Trên vi điều khiển không có String. Viết LineBuf giữ mảng [u8; 16] và cài đặt core::fmt::Write cho nó, để write! dùng được. Chữ vừa thì in nguyên; quá 16 byte thì giữ 16 byte đầu và thêm dấu + ở cuối dòng.",
    "There is no String on a bare microcontroller. Write LineBuf around an array [u8; 16] and implement core::fmt::Write for it so write! works. Print text that fits as it is; if it is longer than 16 bytes keep the first 16 and add a + at the end of the line."),
   ("Dòng 1: n (n ≤ 50). Sau đó n dòng: tên cảm biến (ASCII) và một số i32.", "Line 1: n (n ≤ 50). Then n lines: a sensor name (ASCII) and an i32 number."), ("Mỗi dòng là chuỗi tên=số sau khi cắt.", "Each line is the text name=number after cutting."),
   [("2\ntemp 25\npressure_hpa 101325", "temp=25\npressure_hpa=101+")], ["1\nabcdefghijklmn 1", "1\nabcdefghijklmno 1"],
   [("fmt::Write chỉ đòi một hàm: fn write_str(&mut self, s: &str) -> fmt::Result.", "fmt::Write needs just one function: fn write_str(&mut self, s: &str) -> fmt::Result."), ("write! có thể gọi write_str nhiều lần cho một dòng, nên phải nhớ độ dài đã ghi. Hết chỗ thì chép phần vừa rồi trả về Err(fmt::Error).", "write! may call write_str several times per line, so remember the length written so far. When full, copy what fits and return Err(fmt::Error).")],
   lambda r: _dong(r, 1, 6, lambda: f"{r.choice(('temp', 'humidity', 'pressure_hpa', 'battery_mv', 'co2', 'acceleration_x'))} {r.randint(-10 ** r.randint(1, 9), 10 ** r.randint(1, 9))}"), '''
for _ in range(int(input())):
    ten, so = input().split()
    s = f"{ten}={int(so)}"
    print(s if len(s) <= 16 else s[:16] + "+")
''')

rs("rs_modify", "nh_ru_pac", 1, ("Thanh ghi kiểu PAC: read, write, modify", "PAC-style registers: read, write, modify"),
   ("Thanh ghi MODER dành 2 bit cho mỗi chân: input 0, output 1, alternate 2, analog 3. Viết kiểu Reg có read, write và modify nhận closure. MODE chân kiểu chỉ đổi 2 bit của chân đó. RESET ghi lại giá trị khởi động ABFFFFFF.",
    "The MODER register keeps 2 bits per pin: input 0, output 1, alternate 2, analog 3. Write a type Reg with read, write, and a modify that takes a closure. MODE pin kind changes only the 2 bits of that pin. RESET writes back the start-up value ABFFFFFF."),
   ("Dòng 1: số lệnh n (n ≤ 100). Sau đó n lệnh, chân từ 0 đến 15. Thanh ghi bắt đầu bằng ABFFFFFF.", "Line 1: the number of commands n (n ≤ 100). Then n commands with pins 0 to 15. The register starts as ABFFFFFF."), ("Giá trị thanh ghi sau mỗi lệnh, 8 chữ số hệ 16 hoa.", "The register after each command as 8 uppercase hexadecimal digits."),
   [("2\nMODE 5 output\nMODE 0 input", "ABFFF7FF\nABFFF7FC")], ["1\nMODE 15 analog", "2\nMODE 15 input\nRESET"],
   [("fn modify(&mut self, f: impl FnOnce(u32) -> u32) đọc, gọi f, rồi ghi.", "fn modify(&mut self, f: impl FnOnce(u32) -> u32) reads, calls f, then writes."), ("Xoá 2 bit bằng & !(0b11 << (2 * pin)) rồi mới OR giá trị mới. Trong Rust, ! là đảo bit.", "Clear the 2 bits with & !(0b11 << (2 * pin)) before you OR in the new value. In Rust, ! flips the bits.")],
   lambda r: _dong(r, 1, 8, lambda: "RESET" if r.random() < 0.1 else f"MODE {r.randint(0, 15)} {r.choice(('input', 'output', 'alternate', 'analog'))}"), '''
x = 0xABFFFFFF
for _ in range(int(input())):
    lenh, *t = input().split()
    if lenh == "RESET":
        x = 0xABFFFFFF
    else:
        c = 2 * int(t[0])
        x = x & ~(3 << c) | ("input", "output", "alternate", "analog").index(t[1]) << c
    print(f"{x:08X}")
''')

rs("rs_trang_thai", "nh_ru_pac", 2, ("Chân sai chế độ thì không biên dịch được", "A pin in the wrong mode does not compile"),
   ("Pin<Input> chỉ có is_high, Pin<Output> chỉ có set_high và set_low. Với từng chân: đọc mức, đổi nó sang output rồi ghi mức ngược lại. In số chân và mức sau cùng, HIGH hoặc LOW.",
    "Pin<Input> has only is_high; Pin<Output> has only set_high and set_low. For each pin: read the level, turn the pin into an output, then drive the opposite level. Print the pin number and its final level, HIGH or LOW."),
   ("Dòng 1: n (1 ≤ n ≤ 16). Dòng 2: n mức 0 hoặc 1 của chân 0, 1, 2…", "Line 1: n (1 ≤ n ≤ 16). Line 2: n levels, 0 or 1, for pins 0, 1, 2…"), ("n dòng.", "n lines."),
   [("3\n1 0 1", "0 LOW\n1 HIGH\n2 LOW")], ["1\n0", "1\n1"],
   [("Mỗi chế độ là một kiểu riêng, nên gọi set_high trên Pin<Input> bị chặn ngay lúc biên dịch.", "Each mode is a separate type, so calling set_high on a Pin<Input> is stopped at compile time."), ("into_output(self) nhận cả chân và trả về chân kiểu mới: let mut out = pin.into_output();", "into_output(self) takes the pin and returns one of the new type: let mut out = pin.into_output();")],
   lambda r: (lambda n: f"{n}\n{_so(r, n, 0, 1)}")(r.randint(3, 12)), '''
input()
for i, x in enumerate(input().split()):
    print(i, "LOW" if x == "1" else "HIGH")
''', "E0599")


def _tmp(r):
    return f"{r.choice(('48', '48', '48', '49', '4B'))} " + _dong(r, 1, 6, lambda: f"{r.choice(('48', '48', '48', '49'))} {r.randint(0, 255):02X} {r.randint(0, 15) * 16:02X}")


rs("rs_driver", "nh_ru_hal", 2, ("Driver chạy trên mọi bus I2C", "A driver for any I2C bus"),
   ("Viết driver Tmp102<B: Bus> đọc nhiệt độ qua trait Bus, để cùng một driver chạy trên chip thật và trên bus giả trong bài kiểm tra. Thanh ghi 0 trả hai byte; 12 bit cao là số bù hai, mỗi đơn vị 0,0625 °C. Sai địa chỉ thì bus trả lỗi.",
    "Write a driver Tmp102<B: Bus> that reads the temperature through the trait Bus, so the same driver runs on a real chip and on a fake bus in tests. Register 0 returns two bytes; the top 12 bits are a two's complement number in units of 0.0625 °C. A wrong address makes the bus return an error."),
   ("Dòng 1: địa chỉ của cảm biến trên bus (hệ 16) và số lần đọc n (n ≤ 50). Mỗi dòng sau: địa chỉ driver dùng, byte cao, byte thấp (hệ 16).", "Line 1: the sensor's address on the bus (hexadecimal) and the number of readings n (n ≤ 50). Each following line: the address the driver uses, the high byte and the low byte (hexadecimal)."),
   ("Nhiệt độ với 4 chữ số thập phân, hoặc NACK.", "The temperature with 4 decimals, or NACK."),
   [("48 3\n48 19 00\n48 E7 00\n49 19 00", "25.0000\n-25.0000\nNACK")], ["48 2\n48 7F F0\n48 80 00", "48 1\n48 FF F0"],
   [("i16::from_be_bytes([hi, lo]) >> 4 giữ dấu, vì >> trên số có dấu là dịch số học.", "i16::from_be_bytes([hi, lo]) >> 4 keeps the sign, because >> on a signed number is an arithmetic shift."), ("Hàm read trả về Result<f32, B::Error> và dùng ? để chuyển lỗi của bus lên trên.", "read returns Result<f32, B::Error> and uses ? to pass the bus error up.")],
   _tmp, '''
that, n = input().split()
for _ in range(int(n)):
    dc, cao, thap = input().split()
    if dc != that:
        print("NACK")
        continue
    x = int(cao + thap, 16) >> 4
    print(f"{(x - 4096 if x >= 2048 else x) * 0.0625:.4f}")
''')

rs("rs_vong_dem", "nh_ru_ngat", 2, ("Hàng đợi giữa ngắt và vòng lặp chính", "A queue between an interrupt and the main loop"),
   ("Ngắt UART đẩy byte vào hàng đợi, vòng lặp chính lấy ra. Viết Queue<const N: usize> bằng mảng cố định và hai chỉ số head, tail; hàng đợi N ô chứa được N − 1 phần tử. RX x là ngắt: hàng đầy thì bỏ byte và đếm. GET lấy một byte và in, rỗng thì in none.",
    "A UART interrupt pushes bytes into a queue and the main loop takes them out. Write Queue<const N: usize> with a fixed array and two indices, head and tail; a queue of N slots holds N − 1 elements. RX x is the interrupt: when the queue is full, drop the byte and count it. GET takes one byte and prints it, or prints none when empty."),
   ("Dòng 1: số lệnh n (n ≤ 200). Sau đó n lệnh; N = 8.", "Line 1: the number of commands n (n ≤ 200). Then n commands; N = 8."), ("Kết quả của mỗi GET, rồi lost và số byte bị bỏ.", "The result of each GET, then lost and the number of dropped bytes."),
   [("4\nGET\nRX 65\nRX 66\nGET", "none\n65\nlost 0")], ["9\n" + "\n".join(f"RX {i}" for i in range(9)), "1\nGET"],
   [("Đầy khi (tail + 1) % N == head, rỗng khi tail == head. Chừa một ô trống để phân biệt hai trường hợp.", "Full when (tail + 1) % N == head, empty when tail == head. One slot stays free to tell the two apart."), ("Chỉ ngắt ghi tail và chỉ vòng lặp chính ghi head. Trên chip thật hai chỉ số là AtomicUsize với Acquire và Release.", "Only the interrupt writes tail and only the main loop writes head. On a real chip both are AtomicUsize with Acquire and Release.")],
   lambda r: _dong(r, 6, 24, lambda: f"RX {r.randint(0, 255)}" if r.random() < 0.72 else "GET"), '''
hang, mat = [], 0
for _ in range(int(input())):
    lenh, *x = input().split()
    if lenh == "GET":
        print(hang.pop(0) if hang else "none")
    elif len(hang) == 7:
        mat += 1
    else:
        hang.append(int(x[0]))
print("lost", mat)
''')


def _rtic(r):
    t = sorted(r.sample(range(30), r.randint(2, 6)))
    return f"{len(t)}\n" + "\n".join(f"{chr(65 + i)} {x} {r.randint(1, 3)} {r.randint(1, 8)}" for i, x in enumerate(t))


rs("rs_uu_tien", "nh_ru_rtic", 3, ("Tác vụ ưu tiên cao chen ngang", "High-priority tasks preempt"),
   ("RTIC cho tác vụ ưu tiên cao hơn chen ngang ngay khi nó được kích hoạt. Tác vụ cùng ưu tiên chờ tới lượt theo thứ tự kích hoạt. Tính lúc mỗi tác vụ chạy xong trên một nhân CPU.",
    "RTIC lets a higher-priority task preempt as soon as it is triggered. Tasks of equal priority wait in the order they were triggered. Work out when each task finishes on one CPU core."),
   ("Dòng 1: n (1 ≤ n ≤ 50). Sau đó n dòng: tên, lúc kích hoạt, ưu tiên (số lớn chạy trước), số µs cần chạy. Lúc kích hoạt tăng dần và khác nhau, không quá 10⁴; số µs từ 1 đến 100.", "Line 1: n (1 ≤ n ≤ 50). Then n lines: name, trigger time, priority (larger runs first), µs of work. Trigger times are distinct and increasing, up to 10⁴; work is 1 to 100 µs."),
   ("Tên và lúc xong, theo thứ tự chạy xong.", "Name and finish time, in order of completion."),
   [("3\nA 0 1 10\nB 3 2 4\nC 5 3 1", "C 6\nB 8\nA 15")], ["1\nA 5 1 1", "2\nA 0 1 5\nB 1 1 5", "2\nA 0 1 2\nB 2 3 1"],
   [("Đi từng µs: trong các tác vụ đã kích hoạt và chưa xong, chọn ưu tiên cao nhất, rồi tới lúc kích hoạt sớm nhất.", "Go µs by µs: among the triggered, unfinished tasks choose the highest priority, then the earliest trigger."), ("Khoá so sánh có thể là tuple (priority, Reverse(trigger)) với max_by_key.", "The comparison key can be the tuple (priority, Reverse(trigger)) with max_by_key.")],
   _rtic, '''
viec = []
for _ in range(int(input())):
    ten, *so = input().split()
    viec.append([ten, *map(int, so)])
t = 0
while viec:
    san = [v for v in viec if v[1] <= t]
    t += 1
    if san:
        v = max(san, key=lambda v: (v[2], -v[1]))
        v[3] -= 1
        if v[3] == 0:
            print(v[0], t)
            viec.remove(v)
''')


def _nut(r):
    t, d = r.randint(0, 500), []
    for _ in range(r.randint(1, 7)):
        d.append(f"{t} {(k := r.choice((40, 90, 200, 400, 900, 1500)) + r.randint(0, 30))}")
        t += k + r.choice((60, 150, 280, 600, 1200)) + r.randint(0, 15)
    return f"{len(d)}\n" + "\n".join(d)


rs("rs_nut_nhan", "nh_ru_async", 2, ("Nhấn ngắn, nhấn đúp, nhấn giữ", "Short, double and long presses"),
   ("Với Embassy, tác vụ đọc nút là một hàm async chờ cạnh lên, cạnh xuống và hạn giờ. Ở đây bạn viết phần quyết định. Giữ từ 500 ms trở lên là LONG. Nhấn ngắn mà lần nhấn kế tiếp cũng ngắn và bắt đầu trong vòng 300 ms sau khi thả thì hai lần gộp thành DOUBLE. Còn lại là SHORT.",
    "With Embassy, the button task is an async function that waits for the rising edge, the falling edge and a deadline. Here you write the decision part. Holding for 500 ms or more is LONG. A short press whose next press is also short and starts within 300 ms after the release joins it as DOUBLE. Anything else is SHORT."),
   ("Dòng 1: n (1 ≤ n ≤ 100). Sau đó n dòng: lúc nhấn và thời gian giữ, tính bằng ms; các lần nhấn theo thứ tự và không chồng nhau.", "Line 1: n (1 ≤ n ≤ 100). Then n lines: press time and hold time in ms; presses are in order and never overlap."), ("Mỗi sự kiện một dòng.", "One event per line."),
   [("4\n0 80\n200 90\n1000 700\n3000 50", "DOUBLE\nLONG\nSHORT")], ["3\n0 50\n100 50\n200 50", "2\n0 50\n350 50", "2\n0 50\n351 50", "2\n0 50\n100 500"],
   [("Duyệt danh sách bằng peekable() và dùng next_if để chỉ lấy lần nhấn sau khi nó thoả điều kiện.", "Walk the list with peekable() and use next_if to take the next press only when it qualifies."), ("Lần nhấn đã gộp vào DOUBLE thì không được tính lại.", "A press that was joined into a DOUBLE must not be counted again.")],
   _nut, '''
nhan = [tuple(map(int, input().split())) for _ in range(int(input()))]
i = 0
while i < len(nhan):
    t, giu = nhan[i]
    i += 1
    if giu >= 500:
        print("LONG")
    elif i < len(nhan) and nhan[i][1] < 500 and nhan[i][0] - (t + giu) <= 300:
        print("DOUBLE")
        i += 1
    else:
        print("SHORT")
''')

rs("rs_ket_noi_lai", "nh_ru_esp", 1, ("Kết nối lại Wi-Fi, chờ lâu dần", "Reconnect to Wi-Fi with growing delays"),
   ("ESP32 mất Wi-Fi thì thử lại. Lần thử thứ nhất ngay lập tức; sau mỗi lần hỏng chờ 500 ms, rồi 1000, 2000, 4000, và từ đó luôn chờ 8000 ms. Dừng khi thành công hoặc khi đã hỏng 10 lần.",
    "An ESP32 that loses Wi-Fi tries again. The first attempt is immediate; after each failure it waits 500 ms, then 1000, 2000, 4000, and from then on always 8000 ms. It stops on success or after 10 failures."),
   ("Một chuỗi gồm các ký tự x (hỏng) và o (được), dài 10 ký tự, là kết quả của từng lần thử.", "A string of 10 characters, x (failed) or o (worked), with the result of each attempt."), ("ONLINE và tổng số ms đã chờ, hoặc GIVE UP và tổng số ms đã chờ giữa các lần thử.", "ONLINE and the total ms waited, or GIVE UP and the total ms waited between attempts."),
   [("xxoxxxxxxx", "ONLINE 1500"), ("xxxxxxxxxx", "GIVE UP 47500")], ["oooooooooo", "xxxxxxxxxo", "xxxxxooooo"],
   [("Lần hỏng thứ 10 không chờ thêm, vì không còn lần thử nào sau nó.", "After the 10th failure there is no more waiting, because no attempt follows."), ("Dùng Duration: delay = (delay * 2).min(MAX). Kiểu Duration tránh nhầm đơn vị giữa mili giây và giây.", "Use Duration: delay = (delay * 2).min(MAX). The Duration type stops you from mixing up milliseconds and seconds.")],
   lambda r: (lambda k: "x" * k + "".join(r.choice("xo") for _ in range(10 - k)))(r.randint(0, 9)), '''
s = input().strip()
tong, cho = 0, 500
for i, c in enumerate(s):
    if c == "o":
        print("ONLINE", tong)
        break
    if i < 9:
        tong += cho
        cho = min(cho * 2, 8000)
else:
    print("GIVE UP", tong)
''')


def _varint(r):
    def ma(x):
        ra = []
        while x > 127:
            ra.append(x & 127 | 128)
            x >>= 7
        return ra + [x]
    b = [y for _ in range(r.randint(1, 5)) for y in ma(r.randrange(2 ** r.choice((6, 14, 20, 32))))]
    k = r.random()
    if k < 0.2:
        b += [0x80 | r.randint(0, 127)] * r.randint(1, 3)
    elif k < 0.35:
        b += [0xFF] * 4 + [r.randint(0x10, 0x7F)]
    return bytes(b).hex(" ").upper()


rs("rs_varint", "nh_ru_go_loi", 2, ("Giải mã số nguyên dài thay đổi", "Decode variable-length integers"),
   ("Để tiết kiệm băng thông, postcard gửi số nguyên u32 dạng varint: mỗi byte mang 7 bit, byte thấp đi trước, bit cao nhất bằng 1 nghĩa là còn byte nữa. Giải mã cả luồng. Hết dữ liệu giữa chừng là TRUNCATED; quá 32 bit hoặc dài hơn 5 byte là OVERFLOW; gặp lỗi thì dừng.",
    "To save bandwidth, postcard sends u32 integers as varints: each byte carries 7 bits, low byte first, and a top bit of 1 means more bytes follow. Decode the whole stream. Running out of data in the middle is TRUNCATED; more than 32 bits or more than 5 bytes is OVERFLOW; stop at the first error."),
   ("Một dòng gồm 1 đến 100 byte hệ 16.", "One line of 1 to 100 bytes in hexadecimal."), ("Mỗi số một dòng, rồi tên lỗi nếu có.", "One number per line, then the name of the error if there is one."),
   [("05 AC 02", "5\n300"), ("7F 80", "127\nTRUNCATED")], ["00", "FF FF FF FF 0F", "FF FF FF FF 10", "80 80 80 80 80 00"],
   [("Hàm decode nhận &mut impl Iterator<Item = u8> và trả về Result<Option<u32>, Error>, None nghĩa là hết luồng đúng chỗ.", "Let decode take &mut impl Iterator<Item = u8> and return Result<Option<u32>, Error>, where None means the stream ended cleanly."), ("Byte thứ 5 chỉ được mang 4 bit và không có bit tiếp: giá trị của nó phải nhỏ hơn 16.", "The fifth byte may carry only 4 bits and no continuation bit: its value must be below 16.")],
   _varint, '''
b = bytes.fromhex(input())
i = 0
while i < len(b):
    x = 0
    for k in range(5):
        if i == len(b):
            print("TRUNCATED")
            break
        c = b[i]
        i += 1
        if k == 4 and c > 15:
            print("OVERFLOW")
            i = len(b)
            break
        x |= (c & 127) << 7 * k
        if c < 128:
            print(x)
            break
''')


def _goi_c(r):
    ten = r.choice(("temp", "door", "pump", "humidity", "abcdefgh"))[:8]
    b = ten.encode() + b"\0" * (8 - len(ten)) if r.random() < 0.7 else (ten.encode() + b"\0" + bytes(r.randint(65, 90) for _ in range(8)))[:8]
    return (b + r.randrange(2 ** 16).to_bytes(2, "little") + bytes(2) + r.randrange(2 ** 32).to_bytes(4, "little")).hex().upper()


rs("rs_repr_c", "nh_ru_ffi", 2, ("Đọc struct do mã C gửi sang", "Read a struct sent by C code"),
   ("Mã C gửi struct { char name[8]; uint16_t id; int32_t value; } từ một chip little-endian. Trình biên dịch C chèn 2 byte đệm trước value, nên gói dài 16 byte. Tên kết thúc ở byte 0 đầu tiên; nếu không có byte 0 nào thì in BAD NAME.",
    "C code sends struct { char name[8]; uint16_t id; int32_t value; } from a little-endian chip. The C compiler puts 2 padding bytes before value, so the packet has 16 bytes. The name ends at the first 0 byte; if there is no 0 byte, print BAD NAME."),
   ("32 chữ số hệ 16. Phần tên là chữ ASCII.", "32 hexadecimal digits. The name is ASCII text."), ("Tên, id và value, hoặc BAD NAME.", "The name, id and value, or BAD NAME."),
   [("74656D7000000000010000009CFFFFFF", "temp 1 -100")], ["6162636465666768FFFF0000FFFFFF7F", "6100000000000000FFFF000000000080", "6162636465666700FFFF0000FFFFFF7F"],
   [("CStr::from_bytes_until_nul trả về Err khi không có byte 0, nên không bao giờ đọc quá mảng như strlen.", "CStr::from_bytes_until_nul returns Err when there is no 0 byte, so it never reads past the array the way strlen does."), ("Bỏ qua byte 10 và 11, rồi dùng i32::from_le_bytes cho 4 byte cuối.", "Skip bytes 10 and 11, then use i32::from_le_bytes on the last 4 bytes.")],
   _goi_c, r'''
import struct
ten, ma, so = struct.unpack("<8sHxxi", bytes.fromhex(input()))
print("BAD NAME" if 0 not in ten else f"{ten.split(bytes(1))[0].decode()} {ma} {so}")
''')

# Lời giải Rust của mọi bài, kể cả bài ở các tệp khác
for _t in sorted(MA_RS.glob("*.rs")):
    if not _t.name.endswith(".dau.rs"):
        BAI_TAP[_t.stem]["rs"] = _t.read_text("utf-8").strip("\n")
