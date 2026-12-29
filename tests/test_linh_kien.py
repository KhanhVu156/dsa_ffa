"""Linh kiện số, bus, máy hiện sóng và thiết bị đầu cuối của khung dựng mạch: chạy thật các mạch mẫu cùng mã của chúng và so với số liệu biết trước."""
import json
import re
import shutil

import nhung
import pytest

from app import JS_DUNG_MACH, JS_GIAI_MACH
from test_mach_ic import can_node, node

_DUNG = tuple(f"static/js/{t}.js" for t in JS_DUNG_MACH)
_GIAI = tuple(f"static/js/{t}.js" for t in JS_GIAI_MACH)
pytestmark = can_node


@pytest.fixture(scope="module")
def mau():
    """{tên tiếng Anh: (kết quả chạy, mạch, {nn, giay, ma})}"""
    ds = json.loads(node("en", *_DUNG, them="console.log(JSON.stringify(machMau))"))
    nhap = {n: x.get("nhap", {}) for n, _, x in ds}
    goi = {k: {n: (m, x["giay"], re.search(r"bo=(\w+)", m)[1], x["ma"]) for n, m, x in ds if x.get("nn") == k} for k in ("ino", "py", "rs")}
    kq = {**nhung.chay(goi["ino"], nhap), **nhung.chay_py(goi["py"], nhap), **(nhung.chay_rs(goi["rs"], nhap) if shutil.which("rustc") else {})}
    assert len(kq) in (19, 25)
    for n, r in kq.items():
        assert not r["loi"] and not r["nhac"] and not r["cat"] and not r.get("canh"), (n, r["loi"], r["nhac"], r["cat"], r.get("canh"))
    return lambda chu: next(r for n, r in kq.items() if chu in n)


def test_man_hinh_va_cam_bien(mau):
    r = mau("LCD")
    assert "27.5 64.0" in r["ra"] and ["".join(map(chr, d)).rstrip() for d in r["lk"]["U2"]["a"]] == ["Hello, FFA!", "27.5 C  64.0 %"]
    r = mau("OLED")
    assert "['0x3c', '0x68']" in r["ra"]
    goc = [float(x) for x in re.findall(r"^-?\d+\.\d$", r["ra"], re.M)]
    assert goc[0] == pytest.approx(-59.8, abs=0.3) and all(6 < b - a < 9 for a, b in zip(goc, goc[1:]))      # 60 độ mỗi giây, đọc mỗi 100 ms cộng thời gian vẽ
    assert bytes.fromhex(r["lk"]["U2"]["a"]).count(0) < 1000
    cm = [float(x) for x in re.findall(r"([\d.]+) cm", mau("HC-SR04")["ra"])]
    assert cm[0] == pytest.approx(10, abs=0.2) and 57 < max(cm) < 60.5
    assert mau("HC-SR04")["lk"]["U3"]["goc"] == pytest.approx((cm[-1] - 10) * 3.6, abs=8)


def test_bus_va_bo_nho(mau):
    r = mau("EEPROM")
    assert 4900 < int(re.search(r"write cycle: (\d+)", r["ra"])[1]) < 5300 and "FFA 2026" in r["ra"] and r["lk"]["U2"]["n"] == 8
    assert set(mau("MCP3004")["ra"].split("\n")) == {"716 2.31 V", ""}                 # con chạy ở 30 % tính từ 3,3 V: 0,7 × 1024
    assert mau("74HC595")["lk"]["U2"]["q"] in (0x5B, 0x4F)
    mau_led = mau("WS2812")["lk"]["U2"]["mau"]
    assert len(mau_led) == 8 and all(sum(m) == 255 for m in mau_led)
    assert mau("GPS")["ra"].startswith("083000  10.80083 N  106.66867 E\n083001") and "bad" not in mau("GPS")["ra"]


def test_uart_dau_cuoi_va_dong_co(mau):
    r = mau("terminal")
    chu = bytes(b for _, b, loi in r["vt"]["VT1"] if not loi).decode()
    assert chu == r["ra"] == "Type on or off\nLED ON\nLED OFF\n"
    t = [x[0] for x in r["vt"]["VT1"]]
    assert t[1] - t[0] == pytest.approx(10 / 9600, rel=0.01)
    assert re.findall(r"(\d+) rpm", mau("encoder")["ra"]) == ["90"] * 9
    assert "period 1000 us: worst delay 4" in mau("jitter")["ra"]                       # tác vụ dài 4 ms không nhường nên tác vụ 1 ms trễ
    assert 5000 < mau("DC motor")["lk"]["M2"]["rpm"] < 8600


def test_ngu_sau_khoi_dong_lai_va_giu_rtc(mau):
    r = mau("deep sleep")
    assert re.findall(r"wake (\d)", r["ra"]) == list("12345")
    assert [k for _, k in r["dien"]] == ["chay", "sau"] * 5


def test_ngu_sau_cpp_va_mang_ao(mau):
    """RTC_DATA_ATTR sống qua ngủ sâu còn biến thường thì không; HTTP và MQTT trong mạng ảo chạy ở cả C++ lẫn MicroPython."""
    r = mau("RTC variable")
    assert r["ra"].split("\n") == ["wake 1, normal 1, power on", *(f"wake {k}, normal 1, timer" for k in range(2, 6)), ""] and [k for _, k in r["dien"]] == ["chay", "sau"] * 5
    ra = mau("reading over Wi-Fi")["ra"]
    assert ra == '192.168.1.42\nPOST 201 {"id":1}\nGET 200 [{"temperature":27.5}]\n'
    r = mau("LED over MQTT")
    assert r["ra"].startswith("ffa/led/set = on\nffa/led/set = off\nffa/led/set = on\n") and [k for _, k in r["dien"]] == ["chay", "wifi"]
    ra = mau("MicroPython with Wi-Fi")["ra"]
    assert ra.startswith("192.168.1.42\n200 24") and "b'ffa/led/set' b'on'\nb'ffa/led/set' b'off'\n" in ra


def test_mach_khong_co_ma():
    """Bộ đếm và LUT của FPGA theo từng xung nhịp; bộ trộn cho ra đúng tần số hiệu, hai nhánh lệch pha 90 độ."""
    ra = json.loads(node("en", *_DUNG, them="""
const lay = (chu) => { const [, m, x] = machMau.find(([t]) => t.includes(chu)); return [mach.may(mach.doc(m)).vetChay(x.giay, {}), x.giay]; };
const [f, T1] = lay("FPGA"), s = f.song[0], [d, T2] = lay("SDR"), q = d.song[0];
const o = (t) => mayDo.layMau(s.t, s.v[0], t, t + 1e-9, 1)[0] > 1.6 ? 1 : 0;
const suon = (i) => mayDo.batSuon(q.t, q.v[i], T2 / 2, 0, 1);
console.log(JSON.stringify({ dem: f.lk.U1.slice(0, 18).map(([t, x]) => x.n), o: Array.from({ length: 16 }, (_, k) => o((k + 0.5) * 1e-3)), clk: mayDo.doKenh(s.t, s.v[1], 0, T1), pha: suon(1) - suon(0),
  dinh: [0, 2].map((i) => { const a = mayDo.pho(mayDo.layMau(q.t, q.v[i], 0, T2, 4096)); let k = 1; a.forEach((v, j) => { if (j && v > a[k]) k = j; }); return k / T2; }) }));"""))
    assert ra["dem"] == [*range(16), 0, 1]
    # LUT 0x7E00 là 1 khi bộ đếm từ 9 tới 14; flip-flop làm trễ một nhịp
    assert ra["o"] == [1 if 9 <= k - 1 <= 14 else 0 for k in range(16)]
    assert ra["clk"]["f"] == pytest.approx(1000, rel=1e-3) and ra["clk"]["duty"] == pytest.approx(0.5, abs=0.01)
    assert ra["dinh"] == [1000, 11000] and abs(abs(ra["pha"]) * 1000 % 1 - 0.25) % 0.5 < 0.05


def test_ghi_dich_noi_tiep_va_cong_logic():
    """Flip-flop nối tiếp cùng xung nhịp dịch đúng một nấc mỗi sườn; cổng XOR và NOT trả lời ngay trong bước."""
    ra = json.loads(node("vi", *_DUNG, them="""
const c = "V V1 0,1 0,9 vuong cao=3.3 thap=0 f=1k duty=0.5\\nGND 0,9\\nV V2 2,0 2,9 vuong cao=3.3 thap=0 f=125 duty=0.5\\nGND 2,9\\nLK A 10,0 kieu=dff\\nLK B 20,0 kieu=dff\\nLK X 30,0 kieu=xor\\nLK N 40,0 kieu=not\\nLK O 50,0 kieu=osc\\nNOI ck 0,1\\nNOI ck 10,1\\nNOI ck 20,1\\nNOI d 2,0\\nNOI d 10,0\\nNOI a 15,0\\nNOI a 20,0\\nNOI a 30,0\\nNOI a 50,0\\nNOI b 25,0\\nNOI b 30,2\\nNOI b 50,1\\nNOI x 34,1\\nNOI x 40,0\\nNOI x 50,2\\nNOI n 44,0\\nNOI n 50,3";
const s = mach.may(mach.doc(c)).vetChay(0.016, {}).song[0], bit = (k, t) => +(mayDo.layMau(s.t, s.v[k], t, t + 1e-9, 1)[0] > 1.6);
console.log(JSON.stringify([0, 1, 2, 3].map((k) => Array.from({ length: 14 }, (_, i) => bit(k, (i + 0.25) * 1e-3)))));"""))
    a, b, x, n = ra
    assert b[1:] == a[:-1] and 0 < sum(a) < 14
    assert x == [p ^ q for p, q in zip(a, b)] and n == [1 - v for v in x]


_CHAY = """
const chay = (chu, giay, ma, nhap = {}) => { let v, loi = ""; const h = moMach({ chu, giay, tuKhong: true, nhap }, (r) => { v = r; }); try { ma(h); h.het(); } catch (e) { if (!h.laHet(e)) loi = e.message; } return { v, loi }; };
"""


def test_loi_hay_gap():
    """Sai tốc độ UART thì đầu cuối nhận sai; sai địa chỉ I2C thì không có ACK; thiếu điện trở kéo lên thì bus kẹt; chân không nối thì Serial vẫn chạy."""
    ra = json.loads(node("vi", *_GIAI, them=_CHAY + """
const VT = (b) => `VDK U1 8,3 bo=uno\\nW 8,5 6,5\\nGND G1 6,5\\nLK VT1 28,15 kieu=vt baud=${b}\\nW 16,15 28,15\\nW 16,16 28,16`;
const uart = (b) => chay(VT(b), 0.2, (h) => { h.uMo(0, 9600, -1, -1); h.in("Hello 123"); }).v.vt.VT1;
const LCD = (dc) => `VDK U1 8,3 bo=bluepill\\nW 8,21 6,21\\nGND G1 6,21\\nNOI V 8,22\\nNOI D 8,17\\nNOI C 8,16\\nLK U2 26,3 kieu=oled dc=${dc}\\nGND 26,3\\nNOI V 26,4\\nNOI D 26,5\\nNOI C 26,6`;
let k = []; for (const dc of ["x3c", "x3d"]) chay(LCD(dc), 0.05, (h) => { h.iMo(-1, -1, 1e5); k.push(h.iBat(0x3c << 1)); h.iDung(); });
chay("VDK U1 8,3 bo=bluepill\\nW 8,21 6,21\\nGND G1 6,21", 0.05, (h) => { h.iMo(-1, -1, 1e5); k.push(h.iBat(0x3c << 1)); });
let nhan = []; const n = chay(VT(9600), 0.5, (h) => { h.uMo(0, 9600, -1, -1); h.ngu(0.3); while (h.uCo(0)) nhan.push(h.uDoc(0)); }, { VT1: [[0.1, "ab"]], usb: [[0.2, "c"]] });
const spi = chay("VDK U1 8,3 bo=uno\\nW 8,5 6,5\\nGND G1 6,5\\nW 16,4 18,4 18,5 16,5", 0.01, (h) => { h.sMo(-1, -1, -1, 1e6, 0); nhan.push(h.sGui(0xA5)); h.sMo(-1, -1, -1, 1e6, 3); nhan.push(h.sGui(0x3C)); });
console.log(JSON.stringify({ dung: uart(9600), sai: uart(19200), k, nhan, loi: [n.loi, spi.loi] }));"""))
    assert bytes(b for _, b, _ in ra["dung"]) == b"Hello 123" and not any(x[2] for x in ra["dung"])
    assert bytes(b for _, b, _ in ra["sai"]) != b"Hello 123"
    assert ra["k"] == [0, 1, 2] and ra["loi"] == ["", ""]
    assert ra["nhan"] == [97, 98, 99, 0xA5, 0x3C]                                        # SPI nối MOSI vào MISO thì nhận lại đúng byte đã gửi, ở cả hai chế độ


def test_do_kenh_va_pho():
    ra = json.loads(node("vi", *_DUNG, them="""
const t = Array.from({ length: 20001 }, (_, i) => i * 1e-6), sin = t.map((u) => 1 + 2 * Math.sin(2 * Math.PI * 500 * u)), a = mayDo.pho(mayDo.layMau(t, sin, 0, 0.02, 4096));
const v = [0, 0], q = [0, 0]; for (let k = 0; k < 10; k++) { q.push(k + 0.25, k + 0.25, k + 1, k + 1); v.push(0, 5, 5, 0); }
console.log(JSON.stringify({ sin: mayDo.doKenh(t, sin, 0, 0.02), pho: a[10], vuong: mayDo.doKenh(q, v, 0, 10), suon: mayDo.batSuon(q, v, 2.5, 2.5, 1) }));"""))
    s, v = ra["sin"], ra["vuong"]
    assert (s["pp"], s["tb"], s["rms"], s["f"]) == pytest.approx((4, 1, 3 ** 0.5, 500), rel=1e-3) and ra["pho"] == pytest.approx(2, rel=1e-3)
    assert (v["duty"], v["tb"], v["f"]) == pytest.approx((0.75, 3.75, 1), rel=1e-6) and ra["suon"] == 3.25


@pytest.mark.parametrize("lang", ["vi", "en"])
def test_moi_linh_kien_dat_va_ve_duoc(lang):
    """Mọi linh kiện trên thanh công cụ: đặt với giá trị ban đầu thì đọc lại được, có hình, và mạch chỉ có nó vẫn giải được."""
    ra = json.loads(node(lang, *_DUNG, them="""
console.log(JSON.stringify(Object.fromEntries(Object.entries(dungMach.MAY).map(([k, c]) => { const vb = dungMach.chu({ loai: c.loai, ten: "A1", diem: c.hai ? [[4, 4], [8, 4]] : [[4, 4]], d: { ...c.d } });
  const ds = dungMach.doc(vb), b = mach.doc(vb + "\\nGND G9 4,4"); mach.may(b).ghiVet(1e-4, {}).s.toi(1e-4); return [k, [c.ten, machVe.soDo(b, "x").length]]; }))));"""))
    assert len(ra) == 55 and all(ten and dai > 300 for ten, dai in ra.values()), ra


@pytest.mark.skipif(not shutil.which("rustc"), reason="máy không có rustc")
def test_mau_rust(mau):
    """Mẫu Rust cho cùng số đo với mẫu Arduino, MicroPython trên cùng mạch."""
    r = mau("Rust, Uno")
    assert bytes(b for _, b, loi in r["vt"]["VT1"] if not loi).decode() == "Type on, off or toggle\nLED ON\nunknown command\nLED OFF\n"
    goc = [float(x) for x in mau("MPU6050 driver")["ra"].split()]
    assert goc[0] == pytest.approx(-60, abs=0.5) and all(5.5 < b - a < 6.5 for a, b in zip(goc, goc[1:]))
    assert set(mau("MCP3004 ADC")["ra"].split("\n")) == {"716 2.31 V", ""}
    assert mau("NMEA sentences")["ra"].startswith("10.80083 106.66867\n")
    assert re.findall(r"(\d+) rpm", mau("atomics")["ra"]) == ["90"] * 9
    assert len(mau("rainbow")["lk"]["U2"]["mau"]) == 8
