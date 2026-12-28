"""
BÀI TẬP LẬP TRÌNH NHÚNG: thanh ghi, truyền thông, cảm biến, DSP, SDR, FPGA, RTOS, tiết kiệm điện, đo thời gian thực

Mỗi bài có hai lời giải mẫu, Python và C; tests/test_bai_tap_nc.py dịch bản C bằng gcc rồi so mọi test với bản Python.
Trang làm bài mở sẵn ngôn ngữ C cho các bài này. Khuôn bài: hàm nc trong bai_tap_nc.py.
"""

import math

from .bai_tap import _so
from .bai_tap_nc import nc


# ---------- Sinh dữ liệu ----------
def _crc8(d):
    c = 0
    for x in d:
        c ^= x
        for _ in range(8):
            c = c >> 1 ^ 0x8C if c & 1 else c >> 1
    return c


def _crc16(d):
    c = 0xFFFF
    for x in d:
        c ^= x
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return c


def _byte(d):
    return " ".join(f"{x:02X}" for x in d)


def _thanh_ghi(r):
    lenh = []
    for _ in range(r.randint(1, 10)):
        l = r.choice(("SET", "CLR", "TOG", "FLD"))
        if l == "FLD":
            rong = r.randint(1, 8)
            lenh.append(f"FLD {r.randint(0, 32 - rong)} {rong} {r.randrange(1 << rong)}")
        else:
            lenh.append(f"{l} {r.randrange(32)}")
    return f"{r.getrandbits(32):08X} {len(lenh)}\n" + "\n".join(lenh)


def _ds18b20(r):
    t = r.randint(-55 * 16, 125 * 16) & 0xFFFF
    d = bytes([t & 255, t >> 8, 0x4B, 0x46, 0x7F, 0xFF, r.randrange(256), 0x10])
    d = bytearray(d + bytes([_crc8(d)]))
    if r.random() < 0.3:
        d[r.randrange(9)] ^= 1 << r.randrange(8)
    return _byte(d)


def _modbus(r):
    d = bytes([r.randint(1, 247), r.choice((3, 4, 6)), *r.randbytes(4)])
    d += _crc16(d).to_bytes(2, "little")
    if r.random() < 0.4:
        d = bytearray(d)
        d[r.randrange(8)] ^= 1 << r.randrange(8)
    return _byte(d)


def _khung(r):
    d = b""
    for _ in range(r.randint(1, 4)):
        than = bytes(r.choice((r.randrange(256), 0xAA, 0x55)) for _ in range(r.randint(1, 5)))
        d += r.choice((b"", b"\xaa", b"\x13", b"\xaa\xaa")) + b"\xaa\x55" + bytes([len(than)]) + than + bytes([(sum(than) + len(than) + (r.random() < 0.25)) & 255])
    return _byte(d)


def _intel_hex(r):
    n = r.randint(0, 16)
    d = bytes([n, *r.randbytes(2), 0]) + r.randbytes(n)
    d = bytearray(d + bytes([-sum(d) & 255]))
    if r.random() < 0.35:
        d[r.randrange(1, len(d))] ^= 1 << r.randrange(8)
    return ":" + d.hex().upper()


def _nut(r):
    s = ""
    for _ in range(r.randint(2, 6)):
        s += r.choice("01") * r.randint(3, 9) + "".join(r.choice("01") for _ in range(r.randint(0, 4)))
    return f"{r.randint(2, 4)}\n{s}"


def _vong(r):
    lenh = [r.choice((f"W {r.randint(0, 255)}", f"W {r.randint(0, 255)}", "R")) for _ in range(r.randint(3, 25))]
    return f"{r.choice((2, 4, 8))} {len(lenh) + 1}\n" + "\n".join(lenh) + "\nR"


def _tin(r, n, k):
    pha = r.random() * 6.28
    return [round(100 * math.cos(2 * math.pi * k * i / n + pha)) + r.randint(-8, 8) for i in range(n)]


def _goertzel(r):
    n = r.choice((16, 32, 40))
    k = sorted(r.sample(range(1, n // 2), r.randint(2, 5)))
    return f"{n} {len(k)}\n{' '.join(map(str, k))}\n{' '.join(map(str, _tin(r, n, r.choice(k))))}"


def _iq(r):
    """Tín hiệu 2-FSK: tần số lệch dương là bit 1; pha chạy liên tục, thêm chút nhiễu."""
    sps, bit, pha, mau = r.choice((4, 5, 8)), [r.randint(0, 1) for _ in range(8 * r.randint(1, 2))], r.random() * 6, []
    for b in bit:
        for _ in range(sps):
            pha += (0.5 if b else -0.5)
            mau.append(f"{round(100 * math.cos(pha)) + r.randint(-5, 5)} {round(100 * math.sin(pha)) + r.randint(-5, 5)}")
    return f"{sps} {len(bit)}\n" + "\n".join(mau)


def _con_tro_gray(r):
    a = r.randint(2, 5)
    d = []
    for _ in range(5):
        x, n = r.randrange(2 << a), r.choice((0, 1 << a, r.randint(0, 1 << a)))
        y = (x + n) % (2 << a)
        d.append(f"{y ^ y >> 1:X} {x ^ x >> 1:X}")
    return f"{a} {len(d)}\n" + "\n".join(d)


def _nvic(r):
    n = r.randint(1, 7)
    return f"{n}\n" + "\n".join(f"{r.randint(0, 20)} {r.randint(0, 3)} {r.randint(1, 9)}" for _ in range(n))


def _rm(r):
    n = r.randint(1, 5)
    ky = sorted(r.sample((5, 8, 10, 12, 20, 25, 40, 50, 100), n))
    return f"{n}\n" + "\n".join(f"{r.randint(1, max(1, t // r.choice((2, 3, 4))))} {t}" for t in ky)


def _khoa_chung(r):
    n = r.randint(2, 6)
    vung = [f"{r.randint(1, n)} {r.choice('ABC')} {r.randint(1, 20)}" for _ in range(r.randint(1, 8))]
    return f"{n} {len(vung)}\n" + "\n".join(vung)


def _nhoi(r):
    ra, truoc, dem = "", "", 0
    for b in "".join(r.choice("01") * r.randint(1, 7) for _ in range(r.randint(2, 8))):
        dem = dem + 1 if b == truoc else 1
        ra, truoc = ra + b, b
        if dem == 5:
            truoc, dem = str(1 - int(b)), 1
            ra += truoc
    if r.random() < 0.25:
        ra += "000000"
    return ra


def _mqtt(r):
    return "\n".join([str(5)] + [r.choice((f"ENC {r.randrange(128 ** r.randint(1, 4))}", "DEC " + " ".join(f"{x:02X}" for x in [r.randint(128, 255) for _ in range(r.randint(0, 4))] + [r.randint(1, 127)]))) for _ in range(5)])


def _pha_ab(r):
    vong, i, s = ("00", "01", "11", "10"), r.randrange(4), []
    huong = r.choice((1, -1))
    for _ in range(r.randint(3, 30)):
        s.append(vong[i % 4])
        huong = -huong if r.random() < 0.15 else huong
        i += r.choices((huong, 0, 2), (10, 3, 0.5))[0]
    return " ".join(s)


def _nmea(r):
    d = [f"{r.randint(0, 89):02d}{r.randint(0, 599999) / 10000:07.4f}", r.choice("NS"), f"{r.randint(0, 179):03d}{r.randint(0, 599999) / 10000:07.4f}", r.choice("EW")]
    s = ",".join(["GPGLL", *d, f"{r.randint(0, 235959):06d}", "A"])
    x = 0
    for c in s:
        x ^= ord(c)
    return f"${s}*{x ^ (r.random() < 0.3):02X}"


def _i2c(r):
    """Mẫu SCL/SDA của một phiên: START, địa chỉ, vài byte, STOP; đường nhàn rỗi ở mức cao."""
    scl, sda = "1" * r.randint(1, 3), "1"
    sda = "1" * len(scl)

    def them(c, d):
        nonlocal scl, sda
        scl, sda = scl + c, sda + d
    them("1", "0")
    them("0", "0")
    for _ in range(r.randint(1, 4)):
        x, dap = r.randrange(256), r.choice((0, 0, 0, 1))
        for b in [x >> i & 1 for i in range(7, -1, -1)] + [dap]:
            them("0", str(b))
            for _ in range(r.randint(1, 2)):
                them("1", str(b))
            them("0", str(b))
    them("0", "0")
    them("1", "0")
    them("1", "1")
    return f"{scl}\n{sda}"


def _nec(r):
    a, c = r.randrange(256), r.randrange(256)
    x = a | (a ^ 255) << 8 | c << 16 | (c ^ 255) << 24
    if r.random() < 0.3:
        x ^= 1 << r.randrange(32)
    return " ".join(str((1687 if x >> i & 1 else 562) + r.randint(-80, 80)) for i in range(32))


def _do_tre(r):
    n = r.randint(1, 20)
    d = []
    for _ in range(n):
        a = r.choice((r.getrandbits(32), 2 ** 32 - r.randint(1, 500)))
        d.append(f"{a} {(a + r.randint(100, 3000)) % 2 ** 32}")
    return f"{n} {r.choice((8, 16, 72, 168))} {r.randint(5, 40)}\n" + "\n".join(d)


# ==============================================================================
# THANH GHI, KIỂU DỮ LIỆU, BỘ NHỚ
# ==============================================================================
nc("mc_thanh_ghi", "nh_c_bit", 1, ("Bật, tắt, đảo bit và ghi trường bit", "Set, clear, toggle and write bit fields"),
   ("Mọi ngoại vi được điều khiển bằng thanh ghi 32 bit. SET n bật bit n, CLR n tắt, TOG n đảo. FLD vị_trí độ_rộng giá_trị thay một trường gồm nhiều bit và không được động tới các bit khác.",
    "Every peripheral is driven through 32-bit registers. SET n turns bit n on, CLR n turns it off, TOG n flips it. FLD position width value replaces a field of several bits and must leave all other bits alone."),
   ("Dòng đầu: giá trị ban đầu (hệ 16) và số lệnh n (n ≤ 100). Sau đó n lệnh; độ rộng từ 1 đến 8.", "First line: the initial value (hexadecimal) and the number of commands n (n ≤ 100). Then n commands; widths are 1 to 8."), ("Giá trị thanh ghi sau cùng, 8 chữ số hệ 16 hoa.", "The final register value as 8 uppercase hexadecimal digits."),
   [("0000000F 3\nSET 31\nCLR 0\nFLD 8 4 10", "80000A0E")], ["FFFFFFFF 1\nFLD 24 8 0", "00000000 2\nTOG 31\nTOG 0"],
   [("Ghi một trường gồm hai bước: xoá trường bằng mặt nạ đảo, rồi OR giá trị đã dịch.", "Writing a field takes two steps: clear it with an inverted mask, then OR in the shifted value."), ("Trong C hãy viết 1UL << 31, vì 1 << 31 tràn kiểu int có dấu.", "In C, write 1UL << 31, because 1 << 31 overflows a signed int.")],
   _thanh_ghi, '''
x, n = input().split()
x = int(x, 16)
for _ in range(int(n)):
    lenh, *t = input().split()
    a = int(t[0])
    if lenh == "SET":
        x |= 1 << a
    elif lenh == "CLR":
        x &= ~(1 << a)
    elif lenh == "TOG":
        x ^= 1 << a
    else:
        mat_na = (1 << int(t[1])) - 1
        x = x & ~(mat_na << a) | int(t[2]) << a
print(f"{x:08X}")
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  unsigned x, n, a, w, v;
  char op[4];
  scanf("%x %u", &x, &n);
  while (n--) {
    scanf("%3s %u", op, &a);
    if (op[0] == 'S') x |= 1U << a;
    else if (op[0] == 'C') x &= ~(1U << a);
    else if (op[0] == 'T') x ^= 1U << a;
    else {
      scanf("%u %u", &w, &v);
      uint32_t mask = (1U << w) - 1;
      x = (x & ~(mask << a)) | (v << a);
    }
  }
  printf("%08X\\n", x);
}
''')

nc("mc_gia_toc", "nh_imu", 1, ("Ghép hai byte của cảm biến gia tốc", "Join two bytes from an accelerometer"),
   ("MPU6050 gửi mỗi trục bằng hai byte, byte cao trước, dạng bù hai 16 bit. Ở thang ±2 g, 16384 ứng với 1 g. Đổi ra giá trị thô và mili-g (bỏ phần lẻ về phía 0).",
    "The MPU6050 sends each axis as two bytes, high byte first, in 16-bit two's complement. At ±2 g full scale, 16384 is 1 g. Give the raw value and milli-g, dropping the fraction towards zero."),
   ("Một dòng gồm các byte hệ 16, số byte chẵn (tối đa 60).", "One line of bytes in hexadecimal, an even count (at most 60)."), ("Mỗi trục một dòng: giá trị thô và mili-g.", "One line per axis: the raw value and milli-g."),
   [("40 00 C0 00 FF F0", "16384 1000\n-16384 -1000\n-16 0")], ["80 00 7F FF 00 00"],
   [("Giá trị ≥ 32768 là số âm: trừ đi 65536. Trong C chỉ cần ép về int16_t.", "A value of 32768 or more is negative: subtract 65536. In C, casting to int16_t does it."), ("Nhân 1000 trước rồi mới chia; phép nhân cần kiểu 32 bit.", "Multiply by 1000 before dividing; the product needs 32 bits.")],
   lambda r: _byte(r.randbytes(2 * r.randint(1, 6))), '''
b = [int(x, 16) for x in input().split()]
for cao, thap in zip(b[::2], b[1::2]):
    x = cao << 8 | thap
    if x >= 32768:
        x -= 65536
    print(x, int(x * 1000 / 16384))
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  unsigned hi, lo;
  while (scanf("%x %x", &hi, &lo) == 2) {
    int16_t x = (int16_t)(hi << 8 | lo);
    printf("%d %ld\\n", x, (long)x * 1000 / 16384);
  }
}
''')

nc("mc_struct", "nh_c_struct", 2, ("Struct chiếm bao nhiêu byte?", "How many bytes does a struct take?"),
   ("Trình biên dịch chèn byte đệm để mỗi thành viên nằm ở địa chỉ chia hết cho cỡ của nó, và cỡ cả struct chia hết cho thành viên lớn nhất. Tính vị trí từng thành viên, cỡ struct và cỡ nhỏ nhất nếu xếp lại từ lớn tới nhỏ.",
    "The compiler inserts padding so that each member sits at an address divisible by its size, and the whole size is divisible by the largest member. Find each offset, the size of the struct, and its size when the members are reordered from largest to smallest."),
   ("Một dòng gồm 1 đến 20 kiểu: u8, u16, u32 hoặc u64.", "One line of 1 to 20 types: u8, u16, u32 or u64."), ("Dòng 1: vị trí các thành viên. Dòng 2: cỡ hiện tại và cỡ sau khi xếp lại.", "Line 1: the offsets of the members. Line 2: the current size and the size after reordering."),
   [("u8 u32 u8 u16", "0 4 8 10\n12 8")], ["u8", "u8 u64 u8", "u16 u8"],
   [("Làm tròn vị trí lên bội của cỡ: (vị_trí + cỡ - 1) / cỡ * cỡ.", "Round the offset up to a multiple of the size: (offset + size - 1) / size * size."), ("Dùng offsetof và sizeof trong C để kiểm lại kết quả tay.", "Use offsetof and sizeof in C to check your work.")],
   lambda r: " ".join(r.choice(("u8", "u8", "u16", "u32", "u64")) for _ in range(r.randint(1, 9))), '''
def xep(co):
    o, vi_tri = 0, []
    for c in co:
        o = (o + c - 1) // c * c
        vi_tri.append(o)
        o += c
    lon = max(co)
    return vi_tri, (o + lon - 1) // lon * lon

co = [int(x[1:]) // 8 for x in input().split()]
vi_tri, tong = xep(co)
print(*vi_tri)
print(tong, xep(sorted(co, reverse=True))[1])
''', '''
#include <stdio.h>

int main(void) {
  int bits, pos = 0, big = 1, sum = 0;
  while (scanf(" u%d", &bits) == 1) {
    int s = bits / 8;
    pos = (pos + s - 1) / s * s;
    printf("%d ", pos);
    pos += s;
    sum += s;
    if (s > big) big = s;
  }
  printf("\\n%d %d\\n", (pos + big - 1) / big * big, (sum + big - 1) / big * big);
}
''')

nc("mc_intel_hex", "nh_hex", 2, ("Kiểm tra một dòng tệp HEX", "Check one line of a HEX file"),
   ("Mỗi dòng Intel HEX gồm dấu hai chấm, số byte dữ liệu, địa chỉ 16 bit, loại, dữ liệu và một byte kiểm tra. Tổng mọi byte, kể cả byte kiểm tra, phải chia hết cho 256. Mạch nạp từ chối dòng sai trước khi ghi Flash.",
    "An Intel HEX line has a colon, the data count, a 16-bit address, a type, the data and a check byte. All bytes, check byte included, must add up to a multiple of 256. A programmer rejects a bad line before writing Flash."),
   ("Một dòng Intel HEX đủ độ dài.", "One Intel HEX line of the right length."), ("Số byte dữ liệu, địa chỉ hệ 10 và loại; hoặc BAD và byte kiểm tra đúng (hai chữ số hệ 16 hoa).", "The data count, the address in decimal and the type; or BAD and the right check byte (two uppercase hexadecimal digits)."),
   [(":10010000214601360121470136007EFE09D2190140", "16 256 0"), (":0300300002337A1F", "BAD 1E")], [":00000001FF", ":020000040800F2"],
   [("Cứ hai chữ số hệ 16 là một byte.", "Every two hexadecimal digits are one byte."), ("Byte kiểm tra là số đối của tổng các byte trước nó, lấy 8 bit thấp.", "The check byte is the negative of the sum of the bytes before it, keeping the low 8 bits.")],
   _intel_hex, '''
b = bytes.fromhex(input()[1:])
if sum(b) % 256:
    print(f"BAD {-sum(b[:-1]) & 255:02X}")
else:
    print(b[0], b[1] << 8 | b[2], b[3])
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  unsigned v, n = 0;
  uint8_t b[300], sum = 0;
  scanf(" :");
  while (n < sizeof b && scanf("%2x", &v) == 1) {
    b[n++] = v;
    sum += v;
  }
  if (sum) printf("BAD %02X\\n", (uint8_t)(b[n - 1] - sum));
  else printf("%u %u %u\\n", b[0], b[1] << 8 | b[2], b[3]);
}
''')

nc("mc_vong_dem", "nh_ring", 2, ("Bộ đệm vòng giữa ngắt và vòng lặp chính", "A ring buffer between an interrupt and the main loop"),
   ("Ngắt UART ghi vào bộ đệm vòng N ô (N là luỹ thừa của 2, tối đa 128), vòng lặp chính đọc ra. W x: ghi byte x, nếu đầy thì bỏ byte mới và đếm một lần mất. R: đọc một byte. Hai con đếm ghi và đọc cứ tăng mãi, chỉ lấy phần dư khi truy cập, nên dùng được đủ N ô.",
    "A UART interrupt writes into a ring buffer of N slots (N a power of two, at most 128) and the main loop reads from it. W x writes byte x; when full, the new byte is dropped and counted as lost. R reads a byte. The write and read counters keep growing and are only masked on access, so all N slots are usable."),
   ("Dòng đầu: N và số lệnh n (n ≤ 500). Sau đó n lệnh.", "First line: N and the number of commands n (n ≤ 500). Then n commands."), ("Mỗi lệnh R một dòng: byte đọc được hoặc EMPTY. Dòng cuối: LOST và số byte đã mất.", "One line per R: the byte or EMPTY. Last line: LOST and the number of bytes lost."),
   [("2 6\nW 10\nW 20\nW 30\nR\nR\nR", "10\n20\nEMPTY\nLOST 1")], ["1 3\nR\nW 5\nR"],
   [("Số byte đang chứa là ghi - đọc; trong C, hiệu của hai số không dấu vẫn đúng khi con đếm tràn.", "The number of stored bytes is write - read; in C the difference of two unsigned counters stays right after they wrap."), ("Vị trí thật là chỉ số & (N - 1), nhanh hơn phép chia.", "The real position is index & (N - 1), which is faster than a division.")],
   _vong, '''
N, n = map(int, input().split())
o = [0] * N
ghi = doc = mat = 0
for _ in range(n):
    lenh, *x = input().split()
    if lenh == "W":
        if ghi - doc == N:
            mat += 1
        else:
            o[ghi & N - 1] = int(x[0])
            ghi += 1
    elif ghi == doc:
        print("EMPTY")
    else:
        print(o[doc & N - 1])
        doc += 1
print("LOST", mat)
''', '''
#include <stdint.h>
#include <stdio.h>

static uint8_t buf[256];
static uint8_t head, tail;

int main(void) {
  int size, n, x, lost = 0;
  char op;
  scanf("%d %d", &size, &n);
  while (n--) {
    scanf(" %c", &op);
    if (op == 'W') {
      scanf("%d", &x);
      if ((uint8_t)(head - tail) == size) lost++;
      else buf[head++ & (size - 1)] = x;
    } else if (head == tail) puts("EMPTY");
    else printf("%d\\n", buf[tail++ & (size - 1)]);
  }
  printf("LOST %d\\n", lost);
}
''')

nc("mc_doi", "nh_8051_gpio", 2, ("Chống dội phím", "Debounce a button"),
   ("Nút bấm kêu lạch cạch vài mili giây trước khi ổn định. Mỗi mili giây đọc chân một lần. Trạng thái chỉ đổi khi N mẫu liên tiếp giống nhau và khác trạng thái hiện tại. Ghi lại thời điểm của mỗi lần đổi.",
    "A button chatters for a few milliseconds before it settles. The pin is read once per millisecond. The state changes only after N samples in a row agree with each other and differ from the current state. Record the time of each change."),
   ("Dòng đầu: N (1 ≤ N ≤ 20). Dòng hai: các mẫu 0 và 1, mẫu đầu là mili giây 0 (tối đa 1000 mẫu). Trạng thái ban đầu là 0.", "First line: N (1 ≤ N ≤ 20). Second line: the samples 0 and 1, the first being millisecond 0 (at most 1000). The initial state is 0."), ("Mỗi lần đổi một dòng: mili giây và trạng thái mới. Không đổi lần nào thì in NONE.", "One line per change: the millisecond and the new state. Print NONE if nothing changes."),
   [("3\n0010110111111000", "9 1\n15 0")], ["1\n0101", "4\n01110111", "2\n11"],
   [("Đếm số mẫu liên tiếp khác trạng thái hiện tại; gặp mẫu giống trạng thái thì đếm lại từ 0.", "Count consecutive samples that differ from the state; a sample equal to the state resets the count."), ("Cách này không cần chờ bằng delay nên không làm đứng chương trình.", "This needs no delay, so the program never blocks.")],
   _nut, '''
N, mau = int(input()), input()
tt, dem, co = "0", 0, False
for i, x in enumerate(mau):
    dem = dem + 1 if x != tt else 0
    if dem == N:
        tt, dem, co = x, 0, True
        print(i, x)
if not co:
    print("NONE")
''', '''
#include <stdio.h>

int main(void) {
  int need, count = 0, state = 0, changes = 0;
  char c;
  scanf("%d ", &need);
  for (int ms = 0; scanf("%c", &c) == 1 && (c == '0' || c == '1'); ms++) {
    if (c - '0' == state) { count = 0; continue; }
    if (++count == need) {
      state = !state;
      count = 0;
      changes++;
      printf("%d %d\\n", ms, state);
    }
  }
  if (!changes) puts("NONE");
}
''')

nc("mc_timer", "nh_8051_timer", 2, ("Chọn PSC và ARR cho timer", "Choose PSC and ARR for a timer"),
   ("Timer 16 bit của STM32 tạo ngắt với tần số f = fclk / ((PSC + 1)(ARR + 1)), PSC và ARR từ 0 đến 65535. Tìm PSC nhỏ nhất cho đúng tần số cần có: PSC nhỏ thì bước đếm mịn nhất.",
    "An STM32 16-bit timer interrupts at f = fclk / ((PSC + 1)(ARR + 1)), with PSC and ARR from 0 to 65535. Find the smallest PSC that gives exactly the wanted frequency: a small PSC keeps the finest steps."),
   ("Hai số nguyên fclk và f tính bằng Hz (1 ≤ f ≤ fclk ≤ 200000000).", "Two integers fclk and f in Hz (1 ≤ f ≤ fclk ≤ 200000000)."), ("PSC và ARR, hoặc NO nếu không có cặp nào đúng tuyệt đối.", "PSC and ARR, or NO if no pair is exact."),
   [("72000000 1000", "1 35999"), ("72000000 7", "NO")], ["72000000 1", "16000000 16000000", "8000000 122", "200000000 1"],
   [("fclk phải chia hết cho f; gọi thương là q thì (PSC + 1)(ARR + 1) = q.", "fclk must be divisible by f; with quotient q, (PSC + 1)(ARR + 1) = q."), ("Bắt đầu thử từ ước nhỏ nhất có thể: q / 65536 làm tròn lên.", "Start trying at the smallest possible divisor: q / 65536 rounded up.")],
   lambda r: f"{r.choice((8000000, 16000000, 72000000, 84000000, 168000000))} {r.choice((1, 2, 5, 7, 10, 50, 60, 100, 440, 1000, 38000, 1000000, r.randint(1, 5000)))}", '''
fclk, f = map(int, input().split())
q = fclk // f
kq = "NO"
if fclk % f == 0:
    for p in range(max(1, (q + 65535) // 65536), 65537):
        if q % p == 0:
            kq = f"{p - 1} {q // p - 1}"
            break
print(kq)
''', '''
#include <stdio.h>

int main(void) {
  unsigned long clk, f;
  scanf("%lu %lu", &clk, &f);
  if (clk % f == 0) {
    unsigned long q = clk / f;
    for (unsigned long p = (q + 65535) / 65536; p <= 65536; p++)
      if (q % p == 0) {
        printf("%lu %lu\\n", p - 1, q / p - 1);
        return 0;
      }
  }
  puts("NO");
}
''')

nc("mc_baud", "nh_stm_uart", 2, ("Sai số tốc độ baud", "Baud rate error"),
   ("Bộ chia của UART trên STM32 là số nguyên BRR = fck / baud, làm tròn tới gần nhất (nửa thì lên). Tốc độ thật vì thế lệch một chút. Hai đầu lệch nhau quá khoảng 2% là bắt đầu nhận sai. Tính BRR, sai số và kết luận.",
    "The STM32 UART divider is the integer BRR = fck / baud rounded to the nearest, halves up. The real rate is therefore slightly off. Beyond about 2% mismatch, reception starts to fail. Compute BRR, the error and the verdict."),
   ("Hai số nguyên fck và baud (fck ≤ 200000000, fck ≥ 8·baud).", "Two integers fck and baud (fck ≤ 200000000, fck ≥ 8·baud)."), ("BRR, độ lớn của sai số tính theo phần trăm với 2 chữ số thập phân, và OK (sai số ≤ 2%) hoặc BAD.", "BRR, the size of the error in percent with 2 decimals, and OK (error ≤ 2%) or BAD."),
   [("72000000 115200", "625 0.00 OK"), ("1000000 115200", "9 3.55 BAD")], ["8000000 115200", "16000000 921600", "1000000 9600"],
   [("Làm tròn bằng số nguyên: (fck + baud / 2) / baud.", "Round with integers: (fck + baud / 2) / baud."), ("Tốc độ thật là fck / BRR; sai số là |thật / mong muốn - 1|.", "The real rate is fck / BRR; the error is |real / wanted - 1|.")],
   lambda r: f"{r.choice((1000000, 2000000, 8000000, 11059200, 16000000, 72000000))} {r.choice((1200, 9600, 19200, 38400, 57600, 115200))}", '''
fck, baud = map(int, input().split())
brr = (fck + baud // 2) // baud
sai = abs(fck - brr * baud) * 100 / (brr * baud)
print(brr, f"{sai:.2f}", "OK" if sai <= 2 else "BAD")
''', '''
#include <math.h>
#include <stdio.h>

int main(void) {
  long clk, baud;
  scanf("%ld %ld", &clk, &baud);
  long brr = (clk + baud / 2) / baud;
  double real = (double)brr * baud, err = fabs(clk - real) * 100 / real;
  printf("%ld %.2f %s\\n", brr, err, err <= 2 ? "OK" : "BAD");
}
''')


# ==============================================================================
# CẢM BIẾN VÀ TRUYỀN THÔNG
# ==============================================================================
nc("mc_ds18b20", "nh_cam_bien_so", 2, ("Đọc DS18B20 và kiểm CRC-8", "Read a DS18B20 and check its CRC-8"),
   ("DS18B20 trả về 9 byte: nhiệt độ (byte thấp trước, bù hai, mỗi đơn vị 1/16 °C), sáu byte khác và byte cuối là CRC-8. CRC này bắt đầu từ 0, đẩy từng byte từ bit thấp, mỗi lần dịch phải mà bit rơi ra là 1 thì XOR 8C.",
    "A DS18B20 returns 9 bytes: the temperature (low byte first, two's complement, 1/16 °C per unit), six more bytes and a CRC-8. This CRC starts at 0 and takes each byte low bit first; on every right shift, XOR with 8C if the bit that falls out is 1."),
   ("9 byte hệ 16.", "9 bytes in hexadecimal."), ("Nhiệt độ với 4 chữ số thập phân, hoặc CRC ERROR.", "The temperature with 4 decimals, or CRC ERROR."),
   [("50 05 4B 46 7F FF 0C 10 1C", "85.0000"), ("50 05 4B 46 7F FF 0C 10 1D", "CRC ERROR")], ["00 00 00 00 00 00 00 00 00"],
   [("Tính CRC của cả 9 byte: đúng thì kết quả bằng 0.", "Run the CRC over all 9 bytes: a good frame gives 0."), ("85 °C cũng là giá trị lúc vừa cấp nguồn: đọc ra đúng 85 thì có thể cảm biến chưa kịp đo.", "85 °C is also the power-on value: reading exactly 85 may mean the sensor has not measured yet.")],
   _ds18b20, '''
b = [int(x, 16) for x in input().split()]
crc = 0
for x in b:
    crc ^= x
    for _ in range(8):
        crc = crc >> 1 ^ 0x8C if crc & 1 else crc >> 1
t = b[1] << 8 | b[0]
if t >= 32768:
    t -= 65536
print("CRC ERROR" if crc else f"{t / 16:.4f}")
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  unsigned v;
  uint8_t b[9], crc = 0;
  for (int i = 0; i < 9; i++) {
    scanf("%x", &v);
    b[i] = v;
    crc ^= b[i];
    for (int k = 0; k < 8; k++) crc = crc & 1 ? crc >> 1 ^ 0x8C : crc >> 1;
  }
  if (crc) puts("CRC ERROR");
  else printf("%.4f\\n", (int16_t)(b[1] << 8 | b[0]) / 16.0);
}
''')

nc("mc_modbus", "nh_uart", 2, ("Khung Modbus RTU trên RS-485", "A Modbus RTU frame on RS-485"),
   ("Khung Modbus RTU kết thúc bằng CRC-16: bắt đầu từ FFFF, đa thức đảo A001, gửi byte thấp trước. Kiểm tra khung nhận được; nếu sai, cho biết hai byte CRC đáng lẽ phải có.",
    "A Modbus RTU frame ends with a CRC-16: start at FFFF, reflected polynomial A001, low byte sent first. Check a received frame; if it is wrong, give the two CRC bytes it should have had."),
   ("Các byte hệ 16 của khung, từ 4 đến 256 byte.", "The bytes of the frame in hexadecimal, 4 to 256 of them."), ("Địa chỉ trạm và mã chức năng ở hệ 10; hoặc BAD và hai byte CRC đúng theo thứ tự gửi.", "The station address and function code in decimal; or BAD and the two right CRC bytes in sending order."),
   [("01 03 00 00 00 0A C5 CD", "1 3"), ("01 03 00 00 00 0A CD C5", "BAD C5 CD")], ["FF 00 00 00"],
   [("Mỗi byte: XOR vào 8 bit thấp, rồi 8 lần dịch phải.", "For each byte: XOR it into the low 8 bits, then shift right 8 times."), ("Khung thật dùng khoảng lặng 3,5 ký tự để đánh dấu chỗ kết thúc.", "Real frames use a silence of 3.5 characters to mark the end.")],
   _modbus, '''
b = [int(x, 16) for x in input().split()]
c = 0xFFFF
for x in b[:-2]:
    c ^= x
    for _ in range(8):
        c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
if b[-2:] == [c & 255, c >> 8]:
    print(b[0], b[1])
else:
    print(f"BAD {c & 255:02X} {c >> 8:02X}")
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  unsigned v;
  int n = 0;
  uint8_t b[256];
  uint16_t crc = 0xFFFF;
  while (n < 256 && scanf("%x", &v) == 1) b[n++] = v;
  for (int i = 0; i < n - 2; i++) {
    crc ^= b[i];
    for (int k = 0; k < 8; k++) crc = crc & 1 ? crc >> 1 ^ 0xA001 : crc >> 1;
  }
  if (b[n - 2] == (crc & 255) && b[n - 1] == crc >> 8) printf("%d %d\\n", b[0], b[1]);
  else printf("BAD %02X %02X\\n", crc & 255, crc >> 8);
}
''')

nc("mc_khung", "nh_c_fsm", 3, ("Máy trạng thái tách gói tin UART", "A state machine that parses UART packets"),
   ("Gói tin gồm AA 55, độ dài n (1 đến 32), n byte dữ liệu và byte kiểm tra bằng tổng của n và dữ liệu (8 bit thấp). Byte tới lần lượt và có thể có rác xen giữa. Chờ AA; sau AA mà gặp AA nữa thì vẫn chờ 55, gặp byte khác thì quay lại chờ AA. Độ dài sai hoặc kiểm tra sai thì đếm một lỗi rồi chờ AA ở byte tiếp theo.",
    "A packet is AA 55, a length n (1 to 32), n data bytes and a check byte equal to the sum of n and the data (low 8 bits). Bytes arrive one by one, with junk in between. Wait for AA; after AA, another AA keeps waiting for 55 and anything else goes back to waiting for AA. A bad length or check byte counts as one error, and the search for AA resumes with the next byte."),
   ("Một dòng gồm các byte hệ 16 (tối đa 500).", "One line of bytes in hexadecimal (at most 500)."), ("Mỗi gói đúng một dòng gồm các byte dữ liệu. Dòng cuối: ERR và số lỗi.", "One line of data bytes per good packet. Last line: ERR and the error count."),
   [("13 AA 55 02 10 20 32 AA AA 55 01 07 09", "10 20\nERR 1")], ["AA 55 00 AA 55 01 05 06", "AA 55 03 01"],
   [("Bốn trạng thái là đủ: chờ AA, chờ 55, chờ độ dài, nhận dữ liệu và byte kiểm tra.", "Four states are enough: wait for AA, wait for 55, wait for the length, receive data and check byte."), ("Hàm xử lý một byte không bao giờ chờ, nên gọi được ngay trong ngắt.", "A function that handles one byte never waits, so it can be called from an interrupt.")],
   _khung, '''
tt, loi = 0, 0
for x in input().split():
    x = int(x, 16)
    if tt == 0:
        tt = x == 0xAA
    elif tt == 1:
        tt = 2 if x == 0x55 else x == 0xAA
    elif tt == 2:
        n, d, tt = x, [], 3
        if not 1 <= n <= 32:
            loi, tt = loi + 1, 0
    elif len(d) < n:
        d.append(x)
    else:
        tt = 0
        if (n + sum(d)) % 256 == x:
            print(*(f"{y:02X}" for y in d))
        else:
            loi += 1
print("ERR", loi)
''', '''
#include <stdint.h>
#include <stdio.h>

static enum { WAIT_AA, WAIT_55, WAIT_LEN, DATA } state;
static uint8_t len, count, sum, buf[32];
static int errors;

static void on_byte(uint8_t x) {
  switch (state) {
    case WAIT_AA: if (x == 0xAA) state = WAIT_55; break;
    case WAIT_55: state = x == 0x55 ? WAIT_LEN : x == 0xAA ? WAIT_55 : WAIT_AA; break;
    case WAIT_LEN:
      len = sum = x;
      count = 0;
      if (x >= 1 && x <= 32) state = DATA;
      else { errors++; state = WAIT_AA; }
      break;
    case DATA:
      if (count < len) { buf[count++] = x; sum += x; break; }
      state = WAIT_AA;
      if (sum != x) { errors++; break; }
      for (int i = 0; i < len; i++) printf("%02X ", buf[i]);
      puts("");
  }
}

int main(void) {
  unsigned v;
  while (scanf("%x", &v) == 1) on_byte(v);
  printf("ERR %d\\n", errors);
}
''')

nc("mc_cobs", "nh_truyen_thong", 3, ("COBS: gói tin không chứa số 0", "COBS: packets without zeros"),
   ("COBS biến dữ liệu bất kỳ thành chuỗi không có byte 0, để byte 0 đánh dấu hết gói. Cắt dữ liệu tại mỗi byte 0; mỗi khối ghi trước một byte mã bằng độ dài khối + 1, tối đa 254 byte dữ liệu mỗi khối (mã FF, sau nó không có số 0 ngầm). Hãy giải mã.",
    "COBS turns any data into a sequence without zero bytes, so a zero can mark the end of a packet. The data is cut at every zero; each block is preceded by a code equal to its length + 1, with at most 254 data bytes per block (code FF, which implies no zero after it). Decode it."),
   ("Các byte hệ 16 đã mã hoá, không kèm byte 0 kết thúc (1 đến 600 byte).", "The encoded bytes in hexadecimal, without the final zero (1 to 600 bytes)."), ("Dữ liệu gốc, - nếu rỗng, hoặc ERROR nếu có byte 0 hay khối bị cụt.", "The original data, - if empty, or ERROR if there is a zero byte or a truncated block."),
   [("03 11 22 02 33", "11 22 00 33"), ("05 11", "ERROR")], ["01", "01 01", "02 00", "FF " + _byte(range(1, 255)), "FF " + _byte(range(1, 255)) + " 02 FF"],
   [("Đọc mã c, chép c - 1 byte, rồi thêm số 0 nếu c khác FF và chưa hết dữ liệu.", "Read a code c, copy c - 1 bytes, then add a zero if c is not FF and there is more data."), ("Chi phí thêm luôn nhỏ: cứ 254 byte mới tốn thêm một byte.", "The overhead is always small: one byte for every 254.")],
   lambda r: _byte(x for _ in range(r.randint(1, 5)) for x in (lambda n: [n + 1 + (r.random() < 0.04), *(r.randint(1, 255) for _ in range(n))])(r.randint(0, 6))), '''
b = [int(x, 16) for x in input().split()]
ra, i, hong = [], 0, 0 in b
while i < len(b) and not hong:
    c = b[i]
    ra += b[i + 1:i + c]
    i += c
    if i > len(b):
        hong = True
    elif c < 255 and i < len(b):
        ra.append(0)
print("ERROR" if hong else " ".join(f"{x:02X}" for x in ra) or "-")
''', '''
#include <stdint.h>
#include <stdio.h>

static int cobs_decode(const uint8_t *in, int n, uint8_t *out) {
  int i = 0, k = 0;
  while (i < n) {
    int c = in[i++];
    if (c == 0 || i + c - 1 > n) return -1;
    for (int j = 1; j < c; j++) {
      if (in[i] == 0) return -1;
      out[k++] = in[i++];
    }
    if (c < 255 && i < n) out[k++] = 0;
  }
  return k;
}

int main(void) {
  static uint8_t in[700], out[700];
  unsigned v;
  int n = 0;
  while (n < 700 && scanf("%x", &v) == 1) in[n++] = v;
  n = cobs_decode(in, n, out);
  if (n <= 0) puts(n ? "ERROR" : "-");
  for (int i = 0; i < n; i++) printf("%02X ", out[i]);
}
''')

nc("mc_i2c", "nh_i2c", 3, ("Bộ giải mã I2C trong máy phân tích logic", "The I2C decoder of a logic analyser"),
   ("Từ mẫu của SCL và SDA, dựng lại phiên truyền. SDA xuống khi SCL đang cao là START, SDA lên khi SCL đang cao là STOP. Mỗi sườn lên của SCL đọc một bit; đủ 8 bit là một byte (bit cao trước), bit thứ 9 là 0 thì ACK, 1 thì NACK.",
    "Rebuild a transfer from samples of SCL and SDA. SDA falling while SCL stays high is a START; SDA rising while SCL stays high is a STOP. Each rising edge of SCL reads one bit; 8 bits make a byte, high bit first, and the ninth is ACK if 0 or NACK if 1."),
   ("Dòng 1: mẫu của SCL. Dòng 2: mẫu của SDA, cùng độ dài (tối đa 2000).", "Line 1: the samples of SCL. Line 2: the samples of SDA, of equal length (at most 2000)."), ("Mỗi sự kiện một dòng: START, STOP, hoặc byte hệ 16 kèm ACK hay NACK.", "One event per line: START, STOP, or a hexadecimal byte with ACK or NACK."),
   [("110" + "010" * 9 + "011\n100" + "111000111" + "000" * 6 + "001", "START\nA0 ACK\nSTOP")], ["11\n10"],
   [("So mẫu hiện tại với mẫu ngay trước: SCL vừa lên, hay SCL giữ cao mà SDA đổi.", "Compare each sample with the previous one: did SCL just rise, or did SDA change while SCL stayed high?"), ("START và STOP đều đưa bộ đếm bit về 0.", "Both START and STOP reset the bit counter to 0.")],
   _i2c, '''
scl, sda = input(), input()
dem = x = 0
for i in range(1, len(scl)):
    if scl[i - 1:i + 1] == "11" and sda[i] != sda[i - 1]:
        print("START" if sda[i] == "0" else "STOP")
        dem = x = 0
    elif scl[i - 1:i + 1] == "01":
        if dem == 8:
            print(f"{x:02X}", "NACK" if sda[i] == "1" else "ACK")
            dem = x = 0
        else:
            x = x << 1 | int(sda[i])
            dem += 1
''', '''
#include <stdio.h>

int main(void) {
  static char c[2100], d[2100];
  int bits = 0, x = 0;
  scanf("%2099s %2099s", c, d);
  for (int i = 1; c[i]; i++) {
    int bit = d[i] == '1';
    if (c[i - 1] == '1' && c[i] == '1' && d[i] != d[i - 1]) {
      puts(bit ? "STOP" : "START");
      bits = x = 0;
    } else if (c[i - 1] == '0' && c[i] == '1') {
      if (bits == 8) {
        printf("%02X %s\\n", x, bit ? "NACK" : "ACK");
        bits = x = 0;
      } else {
        x = x << 1 | bit;
        bits++;
      }
    }
  }
}
''')

nc("mc_can_nhoi", "nh_can", 2, ("Gỡ bit nhồi trên bus CAN", "Remove stuffed bits on a CAN bus"),
   ("CAN không có dây xung nhịp, nên cứ sau 5 bit giống nhau, bên gửi chèn 1 bit ngược lại để bên nhận chỉnh nhịp. Bit chèn cũng được tính khi đếm dãy tiếp theo. Gặp 6 bit giống nhau liên tiếp là lỗi nhồi bit.",
    "CAN has no clock wire, so after 5 equal bits the sender inserts one opposite bit to keep the receiver in step. The inserted bit also counts towards the next run. Six equal bits in a row are a stuff error."),
   ("Một dòng gồm các bit nhận được (1 đến 1000).", "One line with the received bits (1 to 1000)."), ("Các bit thật và số bit đã gỡ, hoặc ERROR.", "The real bits and how many were removed, or ERROR."),
   [("0000010111110", "00000011111 2"), ("1000000", "ERROR")], ["1", "00000", "000001111101", "0000011111000001"],
   [("Đếm độ dài dãy bit giống nhau hiện tại.", "Track the length of the current run of equal bits."), ("Vừa đủ 5 thì bit kế tiếp là bit nhồi: phải khác bit trước, và dãy mới bắt đầu từ nó với độ dài 1.", "Right after a run of 5, the next bit is stuffed: it must differ, and a new run of length 1 starts with it.")],
   _nhoi, '''
ra, truoc, dem, go = "", "", 0, 0
for b in input():
    if dem == 5:
        if b == truoc:
            ra = None
            break
        go += 1
        dem = 1
    else:
        ra += b
        dem = dem + 1 if b == truoc else 1
    truoc = b
print("ERROR" if ra is None else f"{ra} {go}")
''', '''
#include <stdio.h>

int main(void) {
  static char in[1100], out[1100];
  int run = 0, removed = 0, n = 0;
  char prev = 0;
  scanf("%1099s", in);
  for (char *p = in; *p; p++) {
    if (run == 5) {
      if (*p == prev) { puts("ERROR"); return 0; }
      removed++;
      run = 1;
    } else {
      out[n++] = *p;
      run = *p == prev ? run + 1 : 1;
    }
    prev = *p;
  }
  printf("%s %d\\n", out, removed);
}
''')

nc("mc_mqtt", "nh_iot_mqtt", 2, ("Ô độ dài của gói MQTT", "The length field of an MQTT packet"),
   ("MQTT ghi độ dài phần còn lại bằng 1 đến 4 byte: mỗi byte mang 7 bit, nhóm thấp trước, bit cao nhất bằng 1 nghĩa là còn byte nữa. ENC: đổi số thành byte. DEC: đổi byte thành số, các byte thừa phía sau bị bỏ qua; byte thứ tư còn đặt bit cao nhất, hoặc hết byte mà chưa xong, là lỗi.",
    "MQTT stores the remaining length in 1 to 4 bytes: each carries 7 bits, lowest group first, and a top bit of 1 means more bytes follow. ENC turns a number into bytes. DEC turns bytes into a number and ignores extra bytes after it; a fourth byte with its top bit set, or running out of bytes, is an error."),
   ("Số lệnh n, sau đó n dòng: ENC số (0 đến 268435455) hoặc DEC các byte hệ 16.", "The number of commands n, then n lines: ENC number (0 to 268435455) or DEC bytes in hexadecimal."), ("Mỗi lệnh một dòng: các byte, số, hoặc ERROR.", "One line per command: the bytes, the number, or ERROR."),
   [("4\nENC 321\nDEC C1 02\nENC 0\nDEC FF FF FF FF 01", "C1 02\n321\n00\nERROR")], ["5\nENC 127\nENC 128\nENC 268435455\nDEC FF FF FF 7F\nDEC 80"],
   [("Mã hoá: lấy phần dư khi chia 128, còn thương khác 0 thì bật bit cao nhất.", "To encode, take the remainder modulo 128 and set the top bit while the quotient is not 0."), ("Giới hạn 4 byte bảo vệ bộ đọc khỏi gói cố tình dài vô tận.", "The limit of 4 bytes protects the parser from a deliberately endless field.")],
   _mqtt, '''
for _ in range(int(input())):
    lenh, *t = input().split()
    if lenh == "ENC":
        x, ra = int(t[0]), []
        while True:
            x, b = divmod(x, 128)
            ra.append(f"{b | (128 if x else 0):02X}")
            if not x:
                break
        print(*ra)
    else:
        x = 0
        for i, b in enumerate(t[:4]):
            b = int(b, 16)
            x |= (b & 127) << 7 * i
            if b < 128:
                print(x)
                break
        else:
            print("ERROR")
''', '''
#include <stdio.h>
#include <stdlib.h>

int main(void) {
  char line[200];
  int n = atoi(fgets(line, sizeof line, stdin));
  while (n-- && fgets(line, sizeof line, stdin)) {
    char *p = line + 4;
    if (line[0] == 'E') {
      unsigned long x = strtoul(p, 0, 10);
      do {
        unsigned b = x & 127;
        x >>= 7;
        printf("%02X ", b | (x ? 128 : 0));
      } while (x);
      puts("");
    } else {
      unsigned long x = 0;
      int i, ok = 0;
      for (i = 0; i < 4 && !ok; i++) {
        char *end;
        unsigned long b = strtoul(p, &end, 16);
        if (end == p) break;
        p = end;
        x |= (b & 127) << 7 * i;
        ok = b < 128;
      }
      if (ok) printf("%lu\\n", x);
      else puts("ERROR");
    }
  }
}
''')

nc("mc_nmea", "nh_python_nhung", 2, ("Đọc toạ độ từ mô-đun GPS", "Read a position from a GPS module"),
   ("Mô-đun GPS gửi câu NMEA. Hai chữ số hệ 16 sau dấu * là XOR của mọi ký tự giữa $ và *. Toạ độ viết dạng độ liền phút: 4807.0380 là 48° 07,0380′. Đổi ra phần triệu độ bằng số nguyên, vì nhiều vi điều khiển không có bộ tính số thực.",
    "A GPS module sends NMEA sentences. The two hexadecimal digits after * are the XOR of every character between $ and *. Coordinates glue degrees to minutes: 4807.0380 is 48° 07.0380′. Convert to millionths of a degree using integers, since many microcontrollers have no floating-point unit."),
   ("Một câu GPGLL: vĩ độ ddmm.mmmm, N hoặc S, kinh độ dddmm.mmmm, E hoặc W, giờ, trạng thái.", "One GPGLL sentence: latitude ddmm.mmmm, N or S, longitude dddmm.mmmm, E or W, time, status."), ("Vĩ độ và kinh độ tính bằng phần triệu độ, làm tròn gần nhất (nửa thì lên, xét theo độ lớn), S và W mang dấu âm; hoặc BAD.", "Latitude and longitude in millionths of a degree, rounded to nearest (halves up in size), negative for S and W; or BAD."),
   [("$GPGLL,4807.0380,N,01131.0000,E,123519,A*25", "48117300 11516667")], ["$GPGLL,0000.0000,N,00000.0000,E,000000,A*00"],
   [("Bỏ dấu chấm: phần phút thành số nguyên m tính bằng phần vạn phút.", "Drop the dot: the minutes become an integer m in ten-thousandths of a minute."), ("Phần triệu độ của phút là m × 10⁶ / (60 × 10⁴) = m × 10 / 6.", "In millionths of a degree the minutes give m × 10⁶ / (60 × 10⁴) = m × 10 / 6.")],
   _nmea, '''
def doi(s, huong):
    so, le = s.split(".")
    do, phut = int(so[:-2]), int(so[-2:] + le)
    x = do * 10 ** 6 + (phut * 10 + 3) // 6
    return -x if huong in "SW" else x

s, tong = input()[1:].split("*")
x = 0
for c in s:
    x ^= ord(c)
o = s.split(",")
print("BAD" if x != int(tong, 16) else f"{doi(o[1], o[2])} {doi(o[3], o[4])}")
''', '''
#include <stdio.h>

static long convert(const char *s, char side) {
  long v = 0;
  for (; *s; s++)
    if (*s != '.') v = v * 10 + (*s - '0');
  long deg = v / 1000000, min = v % 1000000;
  long x = deg * 1000000 + (min * 10 + 3) / 6;
  return side == 'S' || side == 'W' ? -x : x;
}

int main(void) {
  char line[100], lat[16], lon[16], ns, ew;
  unsigned want, sum = 0;
  scanf(" $%99s", line);
  char *p = line;
  while (*p && *p != '*') sum ^= (unsigned char)*p++;
  sscanf(p, "*%x", &want);
  sscanf(line, "GPGLL,%15[^,],%c,%15[^,],%c", lat, &ns, lon, &ew);
  if (sum != want) puts("BAD");
  else printf("%ld %ld\\n", convert(lat, ns), convert(lon, ew));
}
''')

nc("mc_nec", "nh_hong_ngoai", 2, ("Giải mã điều khiển hồng ngoại NEC", "Decode an NEC infrared remote"),
   ("Mã NEC gửi 32 bit, bit thấp trước: địa chỉ, địa chỉ đảo, lệnh, lệnh đảo. Khoảng nghỉ sau mỗi xung cho biết bit: khoảng 562 µs là 0, khoảng 1687 µs là 1. Khoảng nghỉ đo được lệch vài chục µs. Hãy đọc lệnh và kiểm tra các byte đảo.",
    "The NEC code sends 32 bits, low bit first: address, inverted address, command, inverted command. The gap after each pulse tells the bit: about 562 µs is 0 and about 1687 µs is 1. Measured gaps are off by some tens of µs. Read the command and check the inverted bytes."),
   ("32 khoảng nghỉ tính bằng µs.", "32 gaps in µs."), ("Địa chỉ và lệnh ở hệ 16 hoa hai chữ số, hoặc ERROR (byte đảo sai, hoặc có khoảng nghỉ lệch quá 200 µs so với cả hai mức).", "The address and command as two uppercase hexadecimal digits each, or ERROR (wrong inverted byte, or a gap more than 200 µs away from both levels)."),
   [("560 570 560 550 560 560 570 560 1690 1680 1690 1690 1680 1690 1690 1690 560 1690 560 560 560 560 560 560 1690 560 1690 1690 1690 1690 1690 1690", "00 02")],
   [" ".join(["562"] * 32), " ".join(["562"] * 8 + ["1687"] * 8 + ["562"] * 7 + ["1000"] + ["1687"] * 8)],
   [("Ghép bit thứ i vào vị trí i của một số 32 bit không dấu.", "Put bit i at position i of an unsigned 32-bit number."), ("Một byte và bản đảo của nó XOR lại luôn bằng FF.", "A byte XOR its inverse is always FF.")],
   _nec, '''
x, hong = 0, False
for i, t in enumerate(map(int, input().split())):
    if abs(t - 1687) <= 200:
        x |= 1 << i
    elif abs(t - 562) > 200:
        hong = True
a, na, c, nc = x.to_bytes(4, "little")
print("ERROR" if hong or a ^ na != 255 or c ^ nc != 255 else f"{a:02X} {c:02X}")
''', '''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
  uint32_t x = 0;
  int t, bad = 0;
  for (int i = 0; i < 32; i++) {
    scanf("%d", &t);
    if (abs(t - 1687) <= 200) x |= (uint32_t)1 << i;
    else if (abs(t - 562) > 200) bad = 1;
  }
  uint8_t a = x, na = x >> 8, c = x >> 16, nc = x >> 24;
  if (bad || (a ^ na) != 0xFF || (c ^ nc) != 0xFF) puts("ERROR");
  else printf("%02X %02X\\n", a, c);
}
''')

nc("mc_encoder", "nh_dong_co", 2, ("Đếm xung encoder hai pha", "Count a quadrature encoder"),
   ("Encoder có hai pha A, B lệch nhau một phần tư chu kỳ. Đi theo thứ tự 00 → 01 → 11 → 10 → 00 là quay thuận (+1 mỗi bước), ngược lại là −1. Đứng yên thì 0. Nhảy chéo (cả hai pha cùng đổi) là lỡ một bước: đếm lỗi và không cộng.",
    "An encoder has two phases A and B a quarter of a cycle apart. The order 00 → 01 → 11 → 10 → 00 is forward (+1 per step), the reverse is −1. No change gives 0. A diagonal jump, with both phases changing, means a missed step: count an error and add nothing."),
   ("Các trạng thái AB cách nhau bởi dấu cách (tối đa 1000).", "The AB states separated by spaces (at most 1000)."), ("Vị trí cuối và số lỗi.", "The final position and the number of errors."),
   [("00 01 11 10 00 10", "3 0"), ("00 11 10", "1 1")], ["00", "00 10 11 01 00"],
   [("Lập bảng 16 ô: chỉ số là (trạng thái cũ << 2) | trạng thái mới.", "Build a table of 16 entries indexed by (old state << 2) | new state."), ("Bảng tra chạy trong thời gian cố định, rất hợp để đặt trong ngắt.", "A lookup table takes constant time, which suits an interrupt.")],
   _pha_ab, '''
thu_tu = ("00", "01", "11", "10")
s = input().split()
vi_tri = loi = 0
for a, b in zip(s, s[1:]):
    d = (thu_tu.index(b) - thu_tu.index(a)) % 4
    vi_tri += (0, 1, 0, -1)[d]
    loi += d == 2
print(vi_tri, loi)
''', '''
#include <stdint.h>
#include <stdio.h>

static const int8_t step[16] = {0, 1, -1, 9, -1, 0, 9, 1, 1, 9, 0, -1, 9, -1, 1, 0};

int main(void) {
  char s[3];
  int old = -1, pos = 0, err = 0;
  while (scanf("%2s", s) == 1) {
    int now = (s[0] - '0') << 1 | (s[1] - '0');
    int d = old < 0 ? 0 : step[old << 2 | now];
    if (d == 9) err++;
    else pos += d;
    old = now;
  }
  printf("%d %d\\n", pos, err);
}
''')


# ==============================================================================
# XỬ LÝ TÍN HIỆU, SDR, FPGA
# ==============================================================================
nc("mc_trung_vi", "nh_loc", 1, ("Lọc gai nhiễu bằng trung vị", "Remove spikes with a median filter"),
   ("Cảm biến khoảng cách đôi khi trả về một giá trị vọt lên. Trung bình trượt kéo cả các mẫu bên cạnh lệch theo, còn trung vị bỏ hẳn gai nhiễu. In cả hai để so, với cửa sổ k mẫu gần nhất.",
    "A distance sensor sometimes returns a wild value. A moving average drags its neighbours along, while a median drops the spike. Print both for comparison, over the last k samples."),
   ("Dòng đầu: k (lẻ, 1 đến 15) và n (k ≤ n ≤ 500). Dòng hai: n số nguyên không âm (tối đa 100000).", "First line: k (odd, 1 to 15) and n (k ≤ n ≤ 500). Second line: n non-negative integers (at most 100000)."), ("Từ mẫu thứ k trở đi, mỗi mẫu một dòng: trung vị và trung bình (bỏ phần lẻ).", "From sample k onwards, one line per sample: the median and the average without its fraction."),
   [("3 6\n10 11 999 12 10 11", "11 340\n12 340\n12 340\n11 11")], ["1 2\n5 7", "3 3\n0 0 1"],
   [("Sắp xếp một bản sao của cửa sổ rồi lấy phần tử giữa.", "Sort a copy of the window and take the middle element."), ("Tổng của cửa sổ cập nhật được bằng cách cộng mẫu mới và trừ mẫu cũ.", "The window sum can be updated by adding the new sample and subtracting the old one.")],
   lambda r: (lambda k, n: f"{k} {n}\n" + " ".join(str(r.choice((9999, 0)) if r.random() < 0.15 else r.randint(95, 110)) for _ in range(n)))(r.choice((1, 3, 5)), r.randint(5, 14)), '''
k, n = map(int, input().split())
a = list(map(int, input().split()))
for i in range(k, n + 1):
    cua_so = sorted(a[i - k:i])
    print(cua_so[k // 2], sum(cua_so) // k)
''', '''
#include <stdio.h>

int main(void) {
  int k, n, a[500];
  long sum = 0;
  scanf("%d %d", &k, &n);
  for (int i = 0; i < n; i++) {
    scanf("%d", &a[i]);
    sum += a[i];
    if (i >= k) sum -= a[i - k];
    if (i < k - 1) continue;
    int w[15], m = 0;
    for (int j = i - k + 1; j <= i; j++) {
      int p = m++;
      for (; p && w[p - 1] > a[j]; p--) w[p] = w[p - 1];
      w[p] = a[j];
    }
    printf("%d %ld\\n", w[k / 2], sum / k);
  }
}
''')

nc("mc_q15", "nh_so_thuc", 2, ("Số học Q15 có bão hoà", "Saturating Q15 arithmetic"),
   ("Q15 dùng số nguyên 16 bit để biểu diễn khoảng −1 đến gần 1: giá trị thật là x / 32768. Tràn số làm âm thanh nổ lụp bụp, nên phép tính DSP bão hoà: vượt quá thì giữ ở −32768 hoặc 32767. ADD a b; MUL a b với làm tròn (a·b + 16384) >> 15.",
    "Q15 uses 16-bit integers for the range −1 to just under 1: the real value is x / 32768. Overflow makes audio crackle, so DSP arithmetic saturates: anything outside is held at −32768 or 32767. ADD a b; MUL a b with rounding (a·b + 16384) >> 15."),
   ("Số lệnh n (n ≤ 200), sau đó n lệnh với a, b từ −32768 đến 32767.", "The number of commands n (n ≤ 200), then n commands with a, b from −32768 to 32767."), ("Mỗi lệnh một dòng: kết quả và SAT nếu đã bão hoà.", "One line per command: the result, plus SAT if it was saturated."),
   [("4\nADD 30000 10000\nMUL 16384 16384\nMUL -32768 -32768\nMUL -3 16384", "32767 SAT\n8192\n32767 SAT\n-1")], ["2\nADD -32768 -1\nADD 32767 0"],
   [("Tính trong 32 bit rồi mới cắt về 16 bit.", "Compute in 32 bits, then clip to 16 bits."), ("Chỉ có một phép nhân bị tràn: −1 × −1.", "Only one multiplication can overflow: −1 × −1.")],
   lambda r: "\n".join(["6"] + [f"{r.choice(('ADD', 'MUL'))} {r.choice((-32768, 32767, 16384, r.randint(-32768, 32767)))} {r.choice((-32768, r.randint(-32768, 32767), r.randint(-9, 9)))}" for _ in range(6)]), '''
for _ in range(int(input())):
    lenh, a, b = input().split()
    a, b = int(a), int(b)
    x = a + b if lenh == "ADD" else (a * b + 16384) >> 15
    y = max(-32768, min(32767, x))
    print(str(y) + " SAT" * (x != y))
''', '''
#include <stdint.h>
#include <stdio.h>

static int16_t sat16(int32_t x) { return x > 32767 ? 32767 : x < -32768 ? -32768 : x; }

int main(void) {
  int n, a, b;
  char op[4];
  scanf("%d", &n);
  while (n--) {
    scanf("%3s %d %d", op, &a, &b);
    int32_t x = op[0] == 'A' ? a + b : (a * b + 16384) >> 15;
    printf("%d%s\\n", sat16(x), x == sat16(x) ? "" : " SAT");
  }
}
''')

nc("mc_fir", "nh_simd", 2, ("Bộ lọc FIR số nguyên", "An integer FIR filter"),
   ("Bộ lọc FIR nhân các mẫu gần nhất với các hệ số Q15 rồi cộng lại: y[n] = Σ h[k]·x[n−k]. Tích luỹ trong thanh ghi rộng, cuối cùng mới làm tròn (+16384), dịch phải 15 và bão hoà về 16 bit. Mẫu trước thời điểm 0 bằng 0.",
    "A FIR filter multiplies the latest samples by Q15 coefficients and adds them up: y[n] = Σ h[k]·x[n−k]. Accumulate in a wide register, and only at the end round (+16384), shift right by 15 and saturate to 16 bits. Samples before time 0 are 0."),
   ("Dòng 1: số hệ số K và số mẫu N (K ≤ 64, N ≤ 500). Dòng 2: K hệ số. Dòng 3: N mẫu. Mọi số nằm trong 16 bit có dấu.", "Line 1: the number of coefficients K and samples N (K ≤ 64, N ≤ 500). Line 2: the K coefficients. Line 3: the N samples. All are signed 16-bit."), ("N giá trị đầu ra trên một dòng.", "The N outputs on one line."),
   [("2 4\n16384 16384\n100 200 300 400", "50 150 250 350")], ["1 2\n32767\n-32768 32767", "3 3\n32767 32767 32767\n32767 32767 32767"],
   [("Hệ số 16384 là 0,5, nên ví dụ trên là trung bình của hai mẫu liền nhau.", "A coefficient of 16384 is 0.5, so the example averages two neighbouring samples."), ("64 tích 32 bit cộng lại có thể vượt 32 bit: dùng bộ tích luỹ 64 bit.", "Sixty-four 32-bit products can exceed 32 bits: use a 64-bit accumulator.")],
   lambda r: (lambda k, n: f"{k} {n}\n{_so(r, k, -32768 // k * 2 if k > 1 else -32768, 32767)}\n{_so(r, n, -32768, 32767)}")(r.randint(1, 6), r.randint(1, 12)), '''
K, N = map(int, input().split())
h = list(map(int, input().split()))
x = list(map(int, input().split()))
ra = []
for n in range(N):
    s = sum(h[k] * x[n - k] for k in range(min(K, n + 1)))
    ra.append(max(-32768, min(32767, (s + 16384) >> 15)))
print(*ra)
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  static int16_t h[64], x[500];
  int K, N;
  scanf("%d %d", &K, &N);
  for (int i = 0; i < K; i++) scanf("%hd", &h[i]);
  for (int i = 0; i < N; i++) scanf("%hd", &x[i]);
  for (int n = 0; n < N; n++) {
    int64_t acc = 16384;
    for (int k = 0; k < K && k <= n; k++) acc += (int32_t)h[k] * x[n - k];
    acc >>= 15;
    printf("%d ", (int)(acc > 32767 ? 32767 : acc < -32768 ? -32768 : acc));
  }
}
''')

nc("mc_goertzel", "nh_simd", 3, ("Goertzel: nghe xem có nốt nào", "Goertzel: which tone is playing?"),
   ("Nhận phím điện thoại hay tiếng còi báo cháy không cần FFT đầy đủ. Thuật toán Goertzel đo một tần số bằng một phép nhân mỗi mẫu: s = x + 2cos(2πk/N)·s₁ − s₂, công suất = s₁² + s₂² − 2cos(2πk/N)·s₁·s₂ sau N mẫu. Tìm tần số mạnh nhất trong danh sách.",
    "Detecting a phone key or a smoke alarm does not need a full FFT. Goertzel's algorithm measures one frequency with one multiplication per sample: s = x + 2cos(2πk/N)·s₁ − s₂, and the power after N samples is s₁² + s₂² − 2cos(2πk/N)·s₁·s₂. Find the strongest frequency in the list."),
   ("Dòng 1: N (tối đa 256) và số tần số m. Dòng 2: các chỉ số k (0 < k < N/2). Dòng 3: N mẫu nguyên. Luôn có một tần số mạnh hơn hẳn.", "Line 1: N (at most 256) and the number of frequencies m. Line 2: the indexes k (0 < k < N/2). Line 3: N integer samples. One frequency is always clearly the strongest."), ("Chỉ số k mạnh nhất.", "The strongest index k."),
   [("8 3\n1 2 3\n0 100 0 -100 0 100 0 -100", "2")], ["4 1\n1\n0 0 0 0"],
   [("Hai biến s₁, s₂ là toàn bộ trạng thái cần nhớ, không cần giữ các mẫu.", "The two variables s₁ and s₂ are the whole state; the samples need not be stored."), ("Chỉ số k ứng với tần số k·fs/N; muốn phân biệt hai tần số gần nhau thì tăng N.", "Index k means frequency k·fs/N; raise N to separate close tones.")],
   _goertzel, '''
from math import cos, pi
N, _ = map(int, input().split())
cac_k = list(map(int, input().split()))
x = list(map(int, input().split()))

def cong_suat(k):
    c, s1, s2 = 2 * cos(2 * pi * k / N), 0, 0
    for v in x:
        s1, s2 = v + c * s1 - s2, s1
    return s1 * s1 + s2 * s2 - c * s1 * s2

print(max(cac_k, key=cong_suat))
''', '''
#include <math.h>
#include <stdio.h>

int main(void) {
  int N, m, k[256], x[256], best = 0;
  double top = -1;
  scanf("%d %d", &N, &m);
  for (int i = 0; i < m; i++) scanf("%d", &k[i]);
  for (int i = 0; i < N; i++) scanf("%d", &x[i]);
  for (int i = 0; i < m; i++) {
    double c = 2 * cos(2 * acos(-1) * k[i] / N), s1 = 0, s2 = 0;
    for (int n = 0; n < N; n++) {
      double s = x[n] + c * s1 - s2;
      s2 = s1;
      s1 = s;
    }
    double p = s1 * s1 + s2 * s2 - c * s1 * s2;
    if (p > top) { top = p; best = k[i]; }
  }
  printf("%d\\n", best);
}
''')

nc("mc_nco", "nh_tuong_tu_ra", 2, ("NCO: tạo tần số bằng bộ cộng", "NCO: make a frequency with an adder"),
   ("Bộ dao động điều khiển số (trong DDS, SDR và FPGA) là một thanh ghi pha 32 bit, mỗi nhịp cộng thêm M rồi để tràn tự nhiên. M = f·2³²/fs làm tròn gần nhất (nửa thì lên). Tám bit cao của pha là chỉ số vào bảng sin 256 mẫu.",
    "A numerically controlled oscillator, found in DDS, SDR and FPGA designs, is a 32-bit phase register that adds M on every tick and simply wraps. M = f·2³²/fs rounded to the nearest, halves up. The top eight bits of the phase index a 256-entry sine table."),
   ("Ba số nguyên: fs, f (f < fs/2, fs ≤ 10⁹) và số nhịp n (1 ≤ n ≤ 50).", "Three integers: fs, f (f < fs/2, fs ≤ 10⁹) and the number of ticks n (1 ≤ n ≤ 50)."), ("Dòng 1: M. Dòng 2: chỉ số bảng ở n nhịp đầu, bắt đầu từ pha 0.", "Line 1: M. Line 2: the table index on the first n ticks, starting from phase 0."),
   [("48000 6000 9", "536870912\n0 32 64 96 128 160 192 224 0")], ["100000000 1 3", "44100 440 50", "1000 0 2"],
   [("Phép nhân f·2³² cần 64 bit.", "The product f·2³² needs 64 bits."), ("Trong C, uint32_t tự lấy phần dư theo 2³² khi tràn. Độ phân giải tần số là fs/2³².", "In C, uint32_t wraps modulo 2³² by itself. The frequency resolution is fs/2³².")],
   lambda r: (lambda fs: f"{fs} {r.randint(0, fs // 2 - 1)} {r.randint(3, 20)}")(r.choice((8000, 44100, 48000, 1000000, 100000000))), '''
fs, f, n = map(int, input().split())
M = ((f << 32) + fs // 2) // fs
print(M)
print(*((i * M & 0xFFFFFFFF) >> 24 for i in range(n)))
''', '''
#include <inttypes.h>
#include <stdio.h>

int main(void) {
  uint64_t fs, f;
  int n;
  scanf("%" SCNu64 " %" SCNu64 " %d", &fs, &f, &n);
  uint32_t step = ((f << 32) + fs / 2) / fs, phase = 0;
  printf("%" PRIu32 "\\n", step);
  while (n--) {
    printf("%u ", (unsigned)(phase >> 24));
    phase += step;
  }
}
''')

nc("mc_fsk", "nh_y_giao_thuc", 3, ("SDR: giải điều chế 2-FSK từ mẫu I/Q", "SDR: demodulate 2-FSK from I/Q samples"),
   ("Máy thu vô tuyến bằng phần mềm nhận các cặp I, Q: một điểm quay quanh gốc toạ độ. Tần số lệch dương làm điểm quay ngược chiều kim đồng hồ (bit 1), lệch âm quay chiều kia (bit 0). Dấu của I₀·Q₁ − Q₀·I₁ cho biết chiều quay giữa hai mẫu liền nhau. Mỗi bit dài s mẫu; cộng các giá trị đó trong từng bit rồi lấy dấu.",
    "A software-defined radio receives pairs I, Q: a point turning around the origin. A positive frequency offset turns it counter-clockwise (bit 1), a negative one clockwise (bit 0). The sign of I₀·Q₁ − Q₀·I₁ gives the direction between two neighbouring samples. Each bit lasts s samples; add those values inside each bit and take the sign."),
   ("Dòng đầu: s (4 đến 64) và số bit n (bội của 8, tối đa 64). Sau đó s·n dòng I Q, số nguyên trong khoảng ±127.", "First line: s (4 to 64) and the number of bits n (a multiple of 8, at most 64). Then s·n lines I Q, integers within ±127."), ("Dòng 1: n bit. Dòng 2: các byte hệ 16 hoa, bit cao trước.", "Line 1: the n bits. Line 2: the bytes in uppercase hexadecimal, high bit first."),
   [("4 8\n" + "\n".join(["100 0", "0 100", "-100 0", "0 -100"] + ["-100 0", "0 100", "100 0", "0 -100"] * 7), "10000000\n80")], [],
   [("Trong mỗi bit có s mẫu nên có s - 1 cặp liền nhau nằm trọn bên trong.", "Each bit has s samples, so s - 1 neighbouring pairs lie fully inside it."), ("Đây chính là phần ảo của z₁ nhân liên hợp của z₀; cộng cả bit lại giúp chống nhiễu.", "This is the imaginary part of z₁ times the conjugate of z₀; summing over a bit fights noise.")],
   _iq, '''
s, n = map(int, input().split())
z = [tuple(map(int, input().split())) for _ in range(s * n)]
bit = ""
for b in range(n):
    d = z[b * s:(b + 1) * s]
    tong = sum(i0 * q1 - q0 * i1 for (i0, q0), (i1, q1) in zip(d, d[1:]))
    bit += "1" if tong > 0 else "0"
print(bit)
print(*(f"{int(bit[i:i + 8], 2):02X}" for i in range(0, n, 8)))
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  int s, n;
  uint8_t bytes[8] = {0};
  scanf("%d %d", &s, &n);
  for (int b = 0; b < n; b++) {
    int32_t i0, q0, i1, q1, sum = 0;
    scanf("%d %d", &i0, &q0);
    for (int k = 1; k < s; k++) {
      scanf("%d %d", &i1, &q1);
      sum += i0 * q1 - q0 * i1;
      i0 = i1;
      q0 = q1;
    }
    putchar(sum > 0 ? '1' : '0');
    bytes[b / 8] = bytes[b / 8] << 1 | (sum > 0);
  }
  puts("");
  for (int i = 0; i < n / 8; i++) printf("%02X ", bytes[i]);
}
''')

nc("mc_lut", "nh_mo_phong_mach", 2, ("FPGA: nạp một LUT4", "FPGA: program a LUT4"),
   ("Ô logic của FPGA là bảng tra 16 bit: bốn đầu vào D C B A ghép thành số từ 0 đến 15 (D là bit cao) và đầu ra là bit đó của INIT. Với biểu thức logic cho trước, tính INIT, rồi cho biết những đầu vào nào thật sự ảnh hưởng tới đầu ra.",
    "The logic cell of an FPGA is a 16-bit lookup table: the four inputs D C B A form a number from 0 to 15 (D is the high bit) and the output is that bit of INIT. Given a logic expression, find INIT, and say which inputs really affect the output."),
   ("Một dòng ở dạng hậu tố (Ba Lan ngược), các phần cách nhau bởi dấu cách: A B C D là đầu vào, 0 1 là hằng, ~ là đảo, & | ^ là phép hai ngôi (tối đa 60 phần).", "One line in postfix (reverse Polish) form, parts separated by spaces: A B C D are inputs, 0 1 are constants, ~ is NOT, and & | ^ take two operands (at most 60 parts)."), ("INIT bằng 4 chữ số hệ 16 hoa và các đầu vào có ảnh hưởng theo thứ tự ABCD (- nếu không có).", "INIT as 4 uppercase hexadecimal digits, and the inputs that matter in ABCD order (- if none)."),
   [("A B & C |", "F8F8 ABC"), ("A A ^", "0000 -")], ["A", "D ~", "A B C D ^ ^ ^", "1", "A B & A B ~ & |"],
   [("Cả bảng tính được một lần: thay A bằng AAAA, B bằng CCCC, C bằng F0F0, D bằng FF00 rồi làm phép bit trên 16 bit.", "The whole table can be computed at once: use AAAA for A, CCCC for B, F0F0 for C and FF00 for D, then apply 16-bit logic."), ("Đầu vào có ảnh hưởng khi đảo nó làm đổi đầu ra ở ít nhất một dòng của bảng.", "An input matters if flipping it changes the output in at least one row.")],
   lambda r: (lambda f: f(f, r.randint(1, 3)))(lambda f, s: r.choice("AABBCCDD01"[:r.choice((8, 10))]) if s == 0 else f"{f(f, s - 1)} ~" if r.random() < 0.2 else f"{f(f, s - 1)} {f(f, r.randrange(s))} {r.choice('&|^')}"), '''
gia_tri = {"A": 0xAAAA, "B": 0xCCCC, "C": 0xF0F0, "D": 0xFF00, "0": 0, "1": 0xFFFF}
xep = []
for p in input().split():
    if p in gia_tri:
        xep.append(gia_tri[p])
    elif p == "~":
        xep.append(xep.pop() ^ 0xFFFF)
    else:
        b, a = xep.pop(), xep.pop()
        xep.append(a & b if p == "&" else a | b if p == "|" else a ^ b)
x = xep[0]
co = [t for i, t in enumerate("ABCD") if any((x >> n ^ x >> (n ^ 1 << i)) & 1 for n in range(16))]
print(f"{x:04X}", "".join(co) or "-")
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  static const uint16_t in[4] = {0xAAAA, 0xCCCC, 0xF0F0, 0xFF00};
  uint16_t st[64];
  int n = 0, any = 0;
  char c;
  while (scanf(" %c", &c) == 1) {
    if (c >= 'A' && c <= 'D') st[n++] = in[c - 'A'];
    else if (c == '0' || c == '1') st[n++] = c == '1' ? 0xFFFF : 0;
    else if (c == '~') st[n - 1] = ~st[n - 1];
    else {
      n--;
      if (c == '&') st[n - 1] &= st[n];
      else if (c == '|') st[n - 1] |= st[n];
      else st[n - 1] ^= st[n];
    }
  }
  printf("%04X ", st[0]);
  for (int i = 0; i < 4; i++) {
    uint16_t low = ~in[i];
    if (((st[0] >> (1 << i)) ^ st[0]) & low) { putchar('A' + i); any = 1; }
  }
  puts(any ? "" : "-");
}
''')

nc("mc_lfsr", "nh_kiem_thu", 2, ("LFSR: dãy bit giả ngẫu nhiên để thử đường truyền", "LFSR: a pseudo-random bit stream for link tests"),
   ("FPGA thử đường truyền tốc độ cao bằng dãy bit từ thanh ghi dịch hồi tiếp tuyến tính. Bản 16 bit: bit mới = b0 ⊕ b2 ⊕ b3 ⊕ b5, dịch phải một, bit mới vào b15; bit phát ra là b0 trước khi dịch. So dãy nhận được với dãy sinh tại chỗ để đếm lỗi.",
    "FPGAs test high-speed links with bits from a linear-feedback shift register. The 16-bit version: new bit = b0 ⊕ b2 ⊕ b3 ⊕ b5, shift right by one, and the new bit enters b15; the bit sent is b0 before the shift. Compare the received bits with locally generated ones to count errors."),
   ("Dòng 1: trạng thái ban đầu, 4 chữ số hệ 16, khác 0. Dòng 2: các bit nhận được (tối đa 1000).", "Line 1: the initial state, 4 hexadecimal digits, not 0. Line 2: the received bits (at most 1000)."), ("Số bit lỗi và trạng thái cuối (4 chữ số hệ 16 hoa).", "The number of wrong bits and the final state (4 uppercase hexadecimal digits)."),
   [("ACE1\n1000", "0 2ACE")], ["0001\n1", "FFFF\n" + "0" * 40],
   [("Trạng thái 0 sẽ kẹt mãi ở 0, nên không được dùng làm giá trị ban đầu.", "State 0 would stay 0 forever, so it is not a valid start."), ("Bộ hồi tiếp này đi qua đủ 65535 trạng thái khác 0 rồi mới lặp lại.", "These taps visit all 65535 non-zero states before repeating.")],
   lambda r: (lambda x, n: f"{x:04X}\n" + "".join(str(r.choice((0, 1))) for _ in range(n)))(r.randint(1, 65535), r.randint(1, 40)), '''
x = int(input(), 16)
loi = 0
for b in input():
    loi += int(b) != x & 1
    moi = (x ^ x >> 2 ^ x >> 3 ^ x >> 5) & 1
    x = x >> 1 | moi << 15
print(loi, f"{x:04X}")
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  unsigned seed;
  char c;
  int err = 0;
  scanf("%x", &seed);
  uint16_t x = seed;
  while (scanf(" %c", &c) == 1) {
    err += (c - '0') != (x & 1);
    uint16_t bit = (x ^ x >> 2 ^ x >> 3 ^ x >> 5) & 1;
    x = x >> 1 | bit << 15;
  }
  printf("%d %04X\\n", err, x);
}
''')

nc("mc_fifo_gray", "nh_clock", 3, ("FIFO hai miền xung nhịp và mã Gray", "A two-clock FIFO and Gray code"),
   ("FIFO nối hai miền xung nhịp truyền con trỏ bằng mã Gray, vì mỗi bước chỉ đổi một bit nên bên kia không bao giờ đọc phải giá trị lộn xộn. FIFO có 2^a ô, con trỏ dài a + 1 bit. Từ hai con trỏ Gray, tính số ô đang chứa và trạng thái.",
    "A FIFO that joins two clock domains passes its pointers in Gray code: only one bit changes per step, so the other side never reads a jumbled value. The FIFO has 2^a slots and its pointers have a + 1 bits. From the two Gray pointers, find how many slots are used and the status."),
   ("Dòng đầu: a (1 đến 10) và số dòng n (n ≤ 100). Sau đó n dòng: con trỏ ghi và con trỏ đọc, mã Gray viết hệ 16. Số ô chứa luôn từ 0 đến 2^a.", "First line: a (1 to 10) and the number of lines n (n ≤ 100). Then n lines: the write and read pointers, Gray code in hexadecimal. The fill is always 0 to 2^a."), ("Mỗi dòng: số ô đang chứa, thêm EMPTY hoặc FULL.", "Per line: the slots used, plus EMPTY or FULL."),
   [("2 3\n3 0\n6 0\n5 5", "2\n4 FULL\n0 EMPTY")], ["3 1\n0 C"],
   [("Gray sang nhị phân: b = g, rồi XOR với g dịch phải 1, 2, 3… bit.", "Gray to binary: b = g, then XOR with g shifted right by 1, 2, 3… bits."), ("Số ô chứa là (ghi - đọc) mod 2^(a+1). Bit thừa của con trỏ giúp phân biệt đầy với rỗng.", "The fill is (write - read) mod 2^(a+1). The extra pointer bit tells full from empty.")],
   _con_tro_gray, '''
def nhi_phan(g):
    b = 0
    while g:
        b ^= g
        g >>= 1
    return b

a, n = map(int, input().split())
for _ in range(n):
    ghi, doc = (nhi_phan(int(x, 16)) for x in input().split())
    co = (ghi - doc) % (2 << a)
    print(str(co) + " EMPTY" * (co == 0) + " FULL" * (co == 1 << a))
''', '''
#include <stdio.h>

static unsigned to_binary(unsigned g) {
  for (unsigned s = g >> 1; s; s >>= 1) g ^= s;
  return g;
}

int main(void) {
  unsigned a, n, w, r;
  scanf("%u %u", &a, &n);
  while (n--) {
    scanf("%x %x", &w, &r);
    unsigned used = (to_binary(w) - to_binary(r)) & ((2u << a) - 1);
    printf("%u%s\\n", used, used == 0 ? " EMPTY" : used == 1u << a ? " FULL" : "");
  }
}
''')


# ==============================================================================
# THỜI GIAN THỰC, RTOS, TIẾT KIỆM ĐIỆN, ĐO ĐẠC
# ==============================================================================
nc("mc_nvic", "nh_arm_ngat", 3, ("Ngắt chen ngang nhau trên Cortex-M", "Preempting interrupts on a Cortex-M"),
   ("Ngắt có số ưu tiên nhỏ hơn được chen ngang ngắt đang chạy; cùng ưu tiên thì phải chờ. Khi chọn trong các ngắt đang chờ, lấy ưu tiên nhỏ nhất, bằng nhau thì lấy số thứ tự nhỏ hơn. Ngắt bị chen sẽ chạy tiếp ngay khi các ngắt chen xong. Tính lúc bắt đầu và kết thúc của từng ngắt.",
    "An interrupt with a smaller priority number may preempt the running one; equal priorities must wait. Among pending interrupts take the smallest priority number, then the smallest index. A preempted interrupt resumes as soon as the ones above it finish. Find when each interrupt starts and ends."),
   ("Số ngắt n (n ≤ 20), sau đó mỗi dòng: thời điểm tới, ưu tiên, thời gian chạy (µs). Ngắt đánh số từ 1, mỗi ngắt tới một lần.", "The number of interrupts n (n ≤ 20), then per line: arrival time, priority, run time (µs). They are numbered from 1 and each arrives once."), ("Mỗi ngắt một dòng: lúc bắt đầu và lúc kết thúc.", "One line per interrupt: start and end time."),
   [("3\n0 2 10\n3 1 4\n4 1 2", "0 16\n3 7\n7 9")], ["1\n5 0 1", "2\n0 1 3\n0 1 3", "2\n0 1 3\n3 0 2"],
   [("Mô phỏng từng µs: các ngắt đang dở xếp thành ngăn xếp, đỉnh là ngắt đang chạy.", "Simulate every µs: unfinished interrupts form a stack whose top is running."), ("Trước mỗi µs, nếu có ngắt chờ ưu tiên hơn hẳn đỉnh ngăn xếp thì đẩy nó lên.", "Before each µs, push the best pending interrupt if it is strictly more urgent than the top.")],
   _nvic, '''
n = int(input())
ngat = [tuple(map(int, input().split())) for _ in range(n)]
con = [d for _, _, d in ngat]
dau, cuoi, xep, t = [None] * n, [0] * n, [], 0
while any(con):
    cho = min(((p, i) for i, (den, p, _) in enumerate(ngat) if den <= t and dau[i] is None), default=None)
    if cho and (not xep or cho[0] < ngat[xep[-1]][1]):
        xep.append(cho[1])
        dau[cho[1]] = t
    t += 1
    if xep:
        con[xep[-1]] -= 1
        if not con[xep[-1]]:
            cuoi[xep.pop()] = t
for a, b in zip(dau, cuoi):
    print(a, b)
''', '''
#include <stdio.h>

int main(void) {
  int n, at[20], prio[20], left[20], start[20], end[20], stack[20], top = 0, done = 0;
  scanf("%d", &n);
  for (int i = 0; i < n; i++) {
    scanf("%d %d %d", &at[i], &prio[i], &left[i]);
    start[i] = -1;
  }
  for (int t = 0; done < n; t++) {
    int best = -1;
    for (int i = 0; i < n; i++)
      if (at[i] <= t && start[i] < 0 && (best < 0 || prio[i] < prio[best])) best = i;
    if (best >= 0 && (!top || prio[best] < prio[stack[top - 1]])) {
      stack[top++] = best;
      start[best] = t;
    }
    if (top && --left[stack[top - 1]] == 0) {
      end[stack[--top]] = t + 1;
      done++;
    }
  }
  for (int i = 0; i < n; i++) printf("%d %d\\n", start[i], end[i]);
}
''')

nc("mc_rm", "nh_rtos_la_gi", 3, ("Hệ thống có kịp hạn không?", "Will every deadline be met?"),
   ("Các tác vụ chạy theo chu kỳ, chu kỳ ngắn hơn thì ưu tiên cao hơn (rate monotonic), hạn chót bằng chu kỳ. Thời gian đáp ứng xấu nhất là nghiệm nhỏ nhất của R = C + Σ ⌈R / Tⱼ⌉·Cⱼ trên các tác vụ j ưu tiên hơn. Tính R cho từng tác vụ.",
    "Tasks run periodically, and shorter periods have higher priority (rate monotonic); each deadline equals the period. The worst response time is the smallest solution of R = C + Σ ⌈R / Tⱼ⌉·Cⱼ over the higher-priority tasks j. Find R for every task."),
   ("Số tác vụ n (n ≤ 20), sau đó mỗi dòng: thời gian chạy C và chu kỳ T, theo thứ tự T tăng dần, các T khác nhau.", "The number of tasks n (n ≤ 20), then per line: run time C and period T, in increasing order of T, all T distinct."), ("Mỗi tác vụ một dòng: R, hoặc MISS nếu R vượt chu kỳ.", "One line per task: R, or MISS if R exceeds the period."),
   [("3\n1 4\n2 6\n3 13", "1\n3\n10")], ["2\n2 4\n4 8", "2\n3 4\n2 8", "1\n5 4"],
   [("Bắt đầu với R = C, thay vào vế phải, lặp tới khi không đổi nữa hoặc vượt T.", "Start with R = C, put it into the right-hand side, and repeat until it stops changing or exceeds T."), ("Tổng C/T dưới 100% chưa đủ để kết luận là kịp; phép tính này mới cho câu trả lời chắc chắn.", "A total C/T below 100% does not prove the deadlines are met; this calculation does.")],
   _rm, '''
viec = [tuple(map(int, input().split())) for _ in range(int(input()))]
for i, (C, T) in enumerate(viec):
    R, cu = C, 0
    while cu != R <= T:
        cu, R = R, C + sum(-(-R // t) * c for c, t in viec[:i])
    print(R if R <= T else "MISS")
''', '''
#include <stdio.h>

int main(void) {
  int n, C[20], T[20];
  scanf("%d", &n);
  for (int i = 0; i < n; i++) {
    scanf("%d %d", &C[i], &T[i]);
    int R = C[i], old = 0;
    while (R != old && R <= T[i]) {
      old = R;
      R = C[i];
      for (int j = 0; j < i; j++) R += (old + T[j] - 1) / T[j] * C[j];
    }
    if (R <= T[i]) printf("%d\\n", R);
    else puts("MISS");
  }
}
''')

nc("mc_chan", "nh_rtos_dao_uu_tien", 3, ("Tác vụ gấp phải chờ mutex bao lâu?", "How long can an urgent task wait for a mutex?"),
   ("Với giao thức trần ưu tiên, một tác vụ chỉ bị chặn tối đa một lần, bởi một vùng găng của tác vụ ưu tiên thấp hơn. Trần của một mutex là ưu tiên cao nhất trong các tác vụ dùng nó. Tác vụ i có thể bị chặn bởi vùng găng của tác vụ thấp hơn nếu trần của mutex đó bằng hoặc cao hơn i. Tính thời gian chặn dài nhất.",
    "Under the priority ceiling protocol, a task is blocked at most once, by one critical section of a lower-priority task. The ceiling of a mutex is the highest priority among the tasks that use it. Task i can be blocked by a lower task's critical section when the ceiling of its mutex is at or above i. Find the longest blocking time."),
   ("Dòng đầu: số tác vụ n (1 là ưu tiên cao nhất, n ≤ 20) và số vùng găng m (m ≤ 100). Sau đó mỗi dòng: tác vụ, tên mutex (một chữ hoa), độ dài.", "First line: the number of tasks n (1 is the highest priority, n ≤ 20) and critical sections m (m ≤ 100). Then per line: task, mutex name (one capital letter), length."), ("n số trên một dòng: thời gian chặn dài nhất của từng tác vụ.", "n numbers on one line: the longest blocking time of each task."),
   [("3 4\n1 A 2\n3 A 5\n2 B 1\n3 B 9", "5 9 0")], ["2 1\n2 A 7", "1 1\n1 A 4"],
   [("Tính trần của từng mutex trước.", "Find the ceiling of every mutex first."), ("Tác vụ không dùng mutex nào vẫn có thể bị chặn, vì tác vụ thấp hơn được nâng ưu tiên lên trên nó.", "Even a task that uses no mutex can be blocked, because a lower task gets raised above it.")],
   _khoa_chung, '''
n, m = map(int, input().split())
vung = []
for _ in range(m):
    i, ten, dai = input().split()
    vung.append((int(i), ten, int(dai)))
tran = {ten: min(i for i, x, _ in vung if x == ten) for _, ten, _ in vung}
print(*(max((dai for j, ten, dai in vung if j > i >= tran[ten]), default=0) for i in range(1, n + 1)))
''', '''
#include <stdio.h>

int main(void) {
  int n, m, task[100], len[100], ceil[26];
  char name[100];
  scanf("%d %d", &n, &m);
  for (int k = 0; k < 26; k++) ceil[k] = n + 1;
  for (int k = 0; k < m; k++) {
    scanf("%d %c %d", &task[k], &name[k], &len[k]);
    if (task[k] < ceil[name[k] - 'A']) ceil[name[k] - 'A'] = task[k];
  }
  for (int i = 1; i <= n; i++) {
    int worst = 0;
    for (int k = 0; k < m; k++)
      if (task[k] > i && ceil[name[k] - 'A'] <= i && len[k] > worst) worst = len[k];
    printf("%d ", worst);
  }
}
''')

nc("mc_pin", "nh_iot_kien_truc", 2, ("Pin dùng được bao nhiêu ngày?", "How many days will the battery last?"),
   ("Nút cảm biến ngủ gần như suốt, lâu lâu thức dậy đo và gửi. Dòng trung bình là tổng điện tích của một chu kỳ chia cho chu kỳ. Tính số ngày chạy được và phần trăm điện tích tiêu lúc ngủ, để biết nên tối ưu chỗ nào.",
    "A sensor node sleeps almost all the time and wakes now and then to measure and send. The average current is the charge used in one period divided by the period. Find the number of days it runs and the share of charge used while asleep, to know what to optimise."),
   ("Năm số nguyên: dung lượng pin (mAh), dòng lúc thức (µA), thời gian thức (ms), chu kỳ (ms, lớn hơn thời gian thức), dòng lúc ngủ (µA, từ 1 trở lên).", "Five integers: battery capacity (mAh), active current (µA), active time (ms), period (ms, longer than the active time), sleep current (µA, at least 1)."), ("Số ngày trọn và phần trăm của lúc ngủ, cả hai bỏ phần lẻ.", "Whole days and the sleep percentage, both without their fractions."),
   [("1000 20000 100 60000 5", "1087 13")], ["220 15000 50 1000 2", "3000 80000 2000 3600000 10", "1 1 1 2 1"],
   [("Điện tích một chu kỳ = dòng thức × thời gian thức + dòng ngủ × thời gian ngủ.", "Charge per period = active current × active time + sleep current × sleep time."), ("Giữ số nguyên: số ngày = mAh × 1000 × chu kỳ / (điện tích × 24). Cần kiểu 64 bit.", "Stay with integers: days = mAh × 1000 × period / (charge × 24). It needs 64 bits.")],
   lambda r: (lambda t: f"{r.choice((220, 1000, 2600))} {r.randint(5, 200) * 1000} {t} {t * r.randint(5, 5000)} {r.randint(1, 60)}")(r.randint(1, 500)), '''
mah, thuc, t, ky, ngu = map(int, input().split())
q_ngu = ngu * (ky - t)
q = thuc * t + q_ngu
print(mah * 1000 * ky // (q * 24), q_ngu * 100 // q)
''', '''
#include <stdio.h>

int main(void) {
  long long mah, active, t, period, sleep;
  scanf("%lld %lld %lld %lld %lld", &mah, &active, &t, &period, &sleep);
  long long qs = sleep * (period - t), q = active * t + qs;
  printf("%lld %lld\\n", mah * 1000 * period / (q * 24), qs * 100 / q);
}
''')

nc("mc_do_tre", "nh_debug_ky_thuat", 3, ("Đo thời gian chạy bằng bộ đếm chu kỳ", "Benchmark with the cycle counter"),
   ("Trên Cortex-M, đọc DWT->CYCCNT trước và sau một đoạn mã để biết nó tốn bao nhiêu chu kỳ. Bộ đếm 32 bit tràn về 0 sau mỗi 2³² chu kỳ. Từ n lần đo, tính nhỏ nhất, lớn nhất, độ rung (lớn nhất − nhỏ nhất), bách phân vị 90 và số lần trễ hạn.",
    "On a Cortex-M, reading DWT->CYCCNT before and after a piece of code tells how many cycles it took. The 32-bit counter wraps to 0 every 2³² cycles. From n measurements, find the minimum, maximum, jitter (maximum − minimum), 90th percentile and the number of missed deadlines."),
   ("Dòng đầu: n (n ≤ 200), tần số lõi F (MHz), hạn D (µs). Sau đó n dòng: giá trị bộ đếm trước và sau; mỗi lần đo ngắn hơn 2³² chu kỳ.", "First line: n (n ≤ 200), core clock F (MHz), deadline D (µs). Then n lines: the counter before and after; every measurement is shorter than 2³² cycles."), ("Nhỏ nhất, lớn nhất, độ rung, bách phân vị 90 (phần tử thứ ⌈0,9·n⌉ sau khi sắp xếp), tính bằng chu kỳ; và số lần chạy lâu hơn D µs.", "Minimum, maximum, jitter, 90th percentile (element ⌈0.9·n⌉ after sorting), in cycles; and how many runs took longer than D µs."),
   [("3 100 10\n1000 1500\n4294967290 994\n0 1001", "500 1001 501 1001 1")], ["1 8 1\n5 5"],
   [("Trong C, phép trừ hai số uint32_t cho đúng kết quả dù bộ đếm đã tràn một lần.", "In C, subtracting two uint32_t values is right even if the counter wrapped once."), ("Đổi hạn ra chu kỳ (D × F) thay vì đổi chu kỳ ra µs, để khỏi dùng số thực.", "Convert the deadline to cycles (D × F) instead of cycles to µs, to avoid floating point.")],
   _do_tre, '''
n, F, D = map(int, input().split())
do = []
for _ in range(n):
    a, b = map(int, input().split())
    do.append((b - a) % 2 ** 32)
do.sort()
p90 = do[(9 * n + 9) // 10 - 1]
print(do[0], do[-1], do[-1] - do[0], p90, sum(x > D * F for x in do))
''', '''
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

static int cmp(const void *a, const void *b) {
  uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
  return (x > y) - (x < y);
}

int main(void) {
  uint32_t n, f, d, a, b, t[200];
  int late = 0;
  scanf("%" SCNu32 " %" SCNu32 " %" SCNu32, &n, &f, &d);
  for (uint32_t i = 0; i < n; i++) {
    scanf("%" SCNu32 " %" SCNu32, &a, &b);
    t[i] = b - a;
    late += t[i] > d * f;
  }
  qsort(t, n, sizeof t[0], cmp);
  printf("%" PRIu32 " %" PRIu32 " %" PRIu32 " %" PRIu32 " %d\\n", t[0], t[n - 1], t[n - 1] - t[0], t[(9 * n + 9) / 10 - 1], late);
}
''')

nc("mc_pid", "nh_dong_co", 3, ("PID số nguyên có chống bão hoà tích phân", "An integer PID with anti-windup"),
   ("Bộ điều khiển động cơ chạy mỗi mili giây: e = đặt − đo, u = (Kp·e + Ki·S + Kd·(e − e trước)) >> 8 rồi giới hạn trong 0 đến 255. S chỉ cộng thêm e khi đầu ra không bị giới hạn, nếu không S phình to và động cơ vọt lố rất lâu.",
    "A motor controller runs every millisecond: e = setpoint − measured, u = (Kp·e + Ki·S + Kd·(e − previous e)) >> 8, then clamp to 0 to 255. S adds e only when the output was not clamped; otherwise S grows huge and the motor overshoots for a long time."),
   ("Dòng 1: Kp, Ki, Kd (0 đến 2000), giá trị đặt, số mẫu n (n ≤ 200). Dòng 2: n giá trị đo (0 đến 4095). Ban đầu S = 0 và e trước = 0.", "Line 1: Kp, Ki, Kd (0 to 2000), the setpoint, and the number of samples n (n ≤ 200). Line 2: n measured values (0 to 4095). Initially S = 0 and the previous e = 0."), ("n đầu ra trên một dòng, rồi S ở dòng sau.", "The n outputs on one line, then S on the next."),
   [("256 128 0 100 4\n0 50 90 110", "100 100 85 70\n150")], ["256 128 0 1000 3\n0 0 900", "100 0 200 50 3\n10 60 40"],
   [("Trong một mẫu: tính u với S cũ, giới hạn, rồi mới quyết định có cộng e vào S.", "Within a sample: compute u with the old S, clamp it, then decide whether to add e to S."), (">> trên số âm là làm tròn xuống ở mọi trình biên dịch thông dụng, giống Python.", ">> on a negative number rounds down with every common compiler, just like Python.")],
   lambda r: (lambda n: f"{r.randint(50, 1000)} {r.randint(0, 60)} {r.randint(0, 500)} {r.randint(50, 400)} {n}\n{_so(r, n, 0, 420)}")(r.randint(2, 12)), '''
Kp, Ki, Kd, dat, n = map(int, input().split())
S = truoc = 0
ra = []
for do in map(int, input().split()):
    e = dat - do
    tho = (Kp * e + Ki * S + Kd * (e - truoc)) >> 8
    u = max(0, min(255, tho))
    if u == tho:
        S += e
    truoc = e
    ra.append(u)
print(*ra)
print(S)
''', '''
#include <stdint.h>
#include <stdio.h>

int main(void) {
  int kp, ki, kd, set, n, x;
  int32_t sum = 0, prev = 0;
  scanf("%d %d %d %d %d", &kp, &ki, &kd, &set, &n);
  while (n--) {
    scanf("%d", &x);
    int32_t e = set - x;
    int64_t raw = ((int64_t)kp * e + (int64_t)ki * sum + (int64_t)kd * (e - prev)) >> 8;
    int u = raw < 0 ? 0 : raw > 255 ? 255 : (int)raw;
    if (u == raw) sum += e;
    prev = e;
    printf("%d ", u);
  }
  printf("\\n%d\\n", sum);
}
''')
