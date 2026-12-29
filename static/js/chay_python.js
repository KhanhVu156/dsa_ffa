// Chạy mã Python của người học ngay trong trình duyệt (Pyodide trong Web Worker), không gửi lên máy chủ.
// Trang có thể dừng vòng lặp vô hạn bằng terminate(). app.py đặt CSP riêng cho tệp này, chỉ mở thêm CDN dưới đây.
const GOC = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
const KHUNG = `
import io, json, sys, traceback

class _Ra(io.StringIO):
    han = 200_000
    def write(self, s):
        if self.tell() > self.han:
            raise RuntimeError(f"output > {self.han}")
        return super().write(s)

def _nhap(loi_nhac=""):
    d = sys.stdin.readline()
    if not d:
        raise EOFError("EOF when reading a line")
    return d.rstrip("\\n")

def _chay(ma, vao, tep, khung=None):
    cu, ra, loi = (sys.stdin, sys.stdout), _Ra(), ""
    if khung:
        ra.han = 5_000_000                # khung in dữ liệu mô phỏng; nó tự giới hạn phần người học in ra
    sys.stdin, sys.stdout = io.StringIO(vao + "\\n"), ra
    try:
        exec(compile(khung or ma, "bai.py", "exec"), {"__name__": "__main__", "input": _nhap, "TEP": json.loads(tep), "MA": ma})
    except SystemExit:
        pass
    except BaseException as e:
        # có khung chấm (SQL, Git, Dockerfile) thì vết lỗi chỉ vào mã của khung, người học chỉ cần câu báo lỗi
        loi = str(e) or type(e).__name__ if khung else "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next))
    finally:
        sys.stdin, sys.stdout = cu
    return [ra.getvalue(), loi]
`;
// Lệnh MicroPython cho mạch: chân, PWM, ADC, giờ, hẹn giờ, I2C, SPI, UART, ngủ, và ba thư viện dht, neopixel, ssd1306. Mọi lệnh gọi sang chay_mach.js, đồng hồ là đồng hồ của mạch.
const KHUNG_MACH = `
import sys, types, traceback
from pyodide.ffi import create_proxy, JsException

def _chay_mach(ma, bo):
    giu, dem = [], [0]
    def goi(ham, *a):
        try:
            return ham(*a)
        except JsException as e:
            if bo.daXong():
                raise _HetGio() from None
            raise ValueError(str(e).removeprefix("Error: ")) from None
    class _HetGio(BaseException):
        pass
    def boc(ham, *a):
        def f(*_):
            ham(*a)
        px = create_proxy(f)
        giu.append(px)
        return px

    class Pin:
        IN, OUT, OPEN_DRAIN, PULL_DOWN, PULL_UP, IRQ_RISING, IRQ_FALLING = 1, 3, 7, 1, 2, 1, 2
        def __init__(self, id, mode=-1, pull=-1, *, value=None):
            self._n = id._n if isinstance(id, Pin) else id
            if type(self._n) is not int:
                raise ValueError("invalid pin")
            self.init(mode, pull, value=value)
        def init(self, mode=-1, pull=-1, *, value=None):
            if value is not None:
                goi(bo.ghi, self._n, 1 if value else 0)
            if mode == Pin.IN or mode == -1 and pull not in (-1, None):
                goi(bo.che, self._n, {Pin.PULL_UP: 2, Pin.PULL_DOWN: 3}.get(pull, 0))
            elif mode in (Pin.OUT, Pin.OPEN_DRAIN):
                goi(bo.che, self._n, 1 if mode == Pin.OUT else 4)
        def value(self, v=None):
            if v is None:
                return goi(bo.doc, self._n)
            goi(bo.ghi, self._n, 1 if v else 0)
        __call__ = value
        def on(self): self.value(1)
        def off(self): self.value(0)
        def toggle(self): self.value(not self.value())
        def irq(self, handler=None, trigger=3, **_):
            goi(bo.ngat, self._n, trigger if handler else 0, boc(handler, self) if handler else None)
        def __repr__(self): return f"Pin({self._n})"

    class PWM:
        def __init__(self, dest, freq=5000, duty=None, duty_u16=None, duty_ns=None):
            self._n = dest._n if isinstance(dest, Pin) else dest
            self._f, self._d = freq, 0.5
            self.init(duty=duty, duty_u16=duty_u16, duty_ns=duty_ns)
        def init(self, freq=None, duty=None, duty_u16=None, duty_ns=None):
            if freq is not None: self._f = freq
            if duty is not None: self._d = duty / 1023
            if duty_u16 is not None: self._d = duty_u16 / 65535
            if duty_ns is not None: self._d = duty_ns * 1e-9 * self._f
            goi(bo.pwm, self._n, self._f, self._d)
        def freq(self, f=None):
            if f is None: return self._f
            self.init(freq=f)
        def duty(self, d=None):
            if d is None: return round(self._d * 1023)
            self.init(duty=d)
        def duty_u16(self, d=None):
            if d is None: return round(self._d * 65535)
            self.init(duty_u16=d)
        def duty_ns(self, d=None):
            if d is None: return round(self._d / self._f * 1e9)
            self.init(duty_ns=d)
        def deinit(self):
            goi(bo.che, self._n, 0)

    class ADC:
        ATTN_0DB, ATTN_2_5DB, ATTN_6DB, ATTN_11DB, WIDTH_12BIT = 0, 1, 2, 3, 3
        def __init__(self, pin, *, atten=0):
            self._n = pin._n if isinstance(pin, Pin) else pin
            self.atten(atten)
            self.read()
        def atten(self, a): goi(bo.adcDai, self._n, a)
        def width(self, w): pass
        def read(self): return goi(bo.adc, self._n)
        def read_u16(self): return self.read() * 65535 // 4095
        def read_uv(self): return round(self.read() / 4095 * goi(bo.adcVon, self._n) * 1e6)

    class Timer:
        ONE_SHOT, PERIODIC = 0, 1
        def __init__(self, id=-1, **k):
            dem[0] += 1
            self._k = f"py{dem[0]}"
            if k: self.init(**k)
        def init(self, *, mode=1, period=-1, freq=None, callback=None):
            goi(bo.hen, self._k, 1 / freq if freq else max(period, 1) / 1000, mode, boc(callback, self) if callback else None)
        def deinit(self): goi(bo.hen, self._k, 0, 0, None)

    so_chan = lambda p, macdinh=-1: macdinh if p is None else p._n if isinstance(p, Pin) else p

    class I2C:
        def __init__(self, id=0, *, scl=None, sda=None, freq=400000, timeout=0):
            goi(bo.iMo, so_chan(sda), so_chan(scl), freq)
        def _mo(self, a, doc=0):
            k = goi(bo.iBat, a << 1 | doc)
            if k:
                if k == 1: goi(bo.iDung)
                raise OSError(116 if k == 2 else 19, "ETIMEDOUT" if k == 2 else "ENODEV")
        def scan(self):
            ra = []
            for a in range(8, 120):
                try: self._mo(a)
                except OSError as e:
                    if e.errno == 116: break
                    continue
                goi(bo.iDung)
                ra.append(a)
            return ra
        def writeto(self, a, b, stop=True):
            self._mo(a)
            n = 0
            for v in bytes(b):
                if goi(bo.iGhi, v): break
                n += 1
            if stop: goi(bo.iDung)
            return n
        def readfrom(self, a, n, stop=True):
            self._mo(a, 1)
            ra = bytes(goi(bo.iDoc, 1 if k < n - 1 else 0) for k in range(n))
            if stop: goi(bo.iDung)
            return ra
        def readfrom_into(self, a, b, stop=True): b[:] = self.readfrom(a, len(b), stop)
        def readfrom_mem(self, a, m, n, *, addrsize=8):
            self.writeto(a, m.to_bytes(addrsize // 8, "big"), False)
            return self.readfrom(a, n)
        def writeto_mem(self, a, m, b, *, addrsize=8): self.writeto(a, m.to_bytes(addrsize // 8, "big") + bytes(b))

    class SPI:
        MSB, LSB = 0, 1
        def __init__(self, id=1, baudrate=1000000, *, polarity=0, phase=0, bits=8, firstbit=0, sck=None, mosi=None, miso=None):
            goi(bo.sMo, so_chan(sck), so_chan(miso), so_chan(mosi), baudrate, polarity << 1 | phase)
        def write_readinto(self, a, b): b[:] = bytes([goi(bo.sGui, v) for v in bytes(a)])
        def write(self, b):
            for v in bytes(b): goi(bo.sGui, v)
        def read(self, n, w=0): return bytes([goi(bo.sGui, w) for _ in range(n)])
        def readinto(self, b, w=0): b[:] = self.read(len(b), w)
        def deinit(self): pass

    class UART:
        def __init__(self, id=1, baudrate=115200, *, tx=None, rx=None, **k):
            self._i, self._tx, self._rx = id + 20, tx, rx
            self.init(baudrate)
        def init(self, baudrate=115200, **k): goi(bo.uMo, self._i, baudrate, so_chan(self._rx), so_chan(self._tx))
        def any(self): return goi(bo.uCo, self._i)
        def read(self, n=None):
            n = self.any() if n is None else min(n, self.any())
            return bytes([goi(bo.uDoc, self._i) for _ in range(n)]) or None
        def readline(self):
            ra = b""
            while self.any():
                ra += self.read(1)
                if ra.endswith(b"\\n"): break
            return ra or None
        def write(self, b):
            b = b.encode() if isinstance(b, str) else bytes(b)
            for v in b: goi(bo.uGui, self._i, v)
            return len(b)
        def flush(self): goi(bo.uXong, self._i)

    class _NguSau(BaseException):
        pass
    rtc = [b""]
    class RTC:
        def memory(self, b=None):
            if b is None: return rtc[0]
            rtc[0] = b.encode() if isinstance(b, str) else bytes(b)
    ly_do = [1]
    def deepsleep(ms=None):
        goi(bo.nguSau, -1.0 if ms is None else ms / 1e3)
        ly_do[0] = 4
        raise _NguSau()
    def time_pulse_us(p, v, timeout_us=1000000):
        return int(goi(bo.xung, so_chan(p), v, timeout_us / 1e6) * 1e6 + 0.5) or -1

    class NeoPixel:
        def __init__(self, pin, n, bpp=3, timing=1): self._p, self.n, self._m = so_chan(pin), n, [(0, 0, 0)] * n
        def __setitem__(self, i, m): self._m[i] = tuple(m)
        def __getitem__(self, i): return self._m[i]
        def __len__(self): return self.n
        def fill(self, m): self._m = [tuple(m)] * self.n
        def write(self):
            for r, g, b in self._m:
                for v in (g, r, b): goi(bo.wsByte, self._p, v)
            goi(bo.wsXong, self._p)

    class DHT22:
        def __init__(self, pin): self._p = so_chan(pin)
        def measure(self):
            if not goi(bo.dht, self._p): raise OSError(110, "ETIMEDOUT")
            b = [goi(bo.dhtByte, k) for k in range(4)]
            self._h, self._t = (b[0] << 8 | b[1]) / 10, ((b[2] & 127) << 8 | b[3]) / (-10 if b[2] & 128 else 10)
        def temperature(self): return self._t
        def humidity(self): return self._h

    class SSD1306_I2C:
        def __init__(self, width, height, i2c, addr=0x3C, external_vcc=False):
            self.width, self.height, self._i, self._a, self._o = width, height, i2c, addr, bytearray(1024)
            i2c.writeto(addr, b"\\x00" + bytes([0xAE, 0xD5, 0x80, 0xA8, 63, 0xD3, 0, 0x40, 0x8D, 0x14, 0x20, 0, 0xA1, 0xC8, 0xDA, 0x12, 0x81, 0xCF, 0xD9, 0xF1, 0xDB, 0x40, 0xA4, 0xA6, 0xAF]))
        def fill(self, c): self._o[:] = (b"\\xff" if c else b"\\x00") * 1024
        def pixel(self, x, y, c=1):
            if 0 <= x < 128 and 0 <= y < 64:
                if c: self._o[x + (y >> 3) * 128] |= 1 << (y & 7)
                else: self._o[x + (y >> 3) * 128] &= ~(1 << (y & 7))
        def text(self, s, x, y, c=1):                # chữ rộng 6 điểm; bản thật rộng 8
            f = str(bo.font)
            for ch in str(s):
                k = (ord(ch) - 32) * 10
                if 0 <= k < len(f):
                    for i in range(5):
                        b = int(f[k + 2 * i:k + 2 * i + 2], 16)
                        for j in range(8):
                            if b >> j & 1: self.pixel(x + i, y + j, c)
                x += 6
        def fill_rect(self, x, y, w, h, c):
            for i in range(x, x + w):
                for j in range(y, y + h): self.pixel(i, j, c)
        def hline(self, x, y, w, c): self.fill_rect(x, y, w, 1, c)
        def vline(self, x, y, h, c): self.fill_rect(x, y, 1, h, c)
        def rect(self, x, y, w, h, c):
            self.hline(x, y, w, c); self.hline(x, y + h - 1, w, c); self.vline(x, y, h, c); self.vline(x + w - 1, y, h, c)
        def line(self, x0, y0, x1, y1, c):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for k in range(n + 1): self.pixel(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n), c)
        def show(self):
            self._i.writeto(self._a, bytes([0, 0x21, 0, 127, 0x22, 0, 7]))
            self._i.writeto(self._a, b"\\x40" + bytes(self._o))

    def mo_dun(ten, **k):
        m = types.ModuleType(ten)
        m.__dict__.update(k)
        return m
    may = types.ModuleType("machine")
    may.I2C = may.SoftI2C = I2C
    may.SPI = may.SoftSPI = SPI
    may.UART, may.RTC, may.deepsleep, may.time_pulse_us = UART, RTC, deepsleep, time_pulse_us
    may.lightsleep = lambda ms=None: goi(bo.nguDien, 1, -1 if ms is None else ms / 1e3)
    may.reset_cause, may.PWRON_RESET, may.DEEPSLEEP_RESET = lambda: ly_do[0], 1, 4
    may.Pin, may.PWM, may.ADC, may.Timer = Pin, PWM, ADC, Timer
    may.disable_irq, may.enable_irq = lambda: 0, lambda s=0: None
    def mang(*a): return goi(bo.mang, chr(31).join(x.decode() if isinstance(x, (bytes, bytearray)) else str(x) for x in a))
    class WLAN:
        def __init__(self, k=0): self._bat = False
        def active(self, v=None):
            if v is not None: self._bat = bool(v); mang("bat" if v else "tat")
            return self._bat
        def connect(self, ten, mk=""):
            if not self._bat: raise OSError("Wifi Internal State Error")
            mang("noi", ten, mk)
        def disconnect(self): mang("tat")
        def isconnected(self): return mang("trang") == "3"
        def status(self, k=None): return int(mang("song")) if k == "rssi" else {"3": 1010, "1": 201, "4": 202}.get(mang("trang"), 1001)
        def ifconfig(self): ip = mang("ip"); return (ip, "255.255.255.0", "192.168.1.1", "192.168.1.1")
        def scan(self): return [(t.encode(), bytes(6), 1, int(r), int(m), False) for t, r, m in (x.split(chr(30)) for x in mang("quet").split(chr(31)))]
    class Response:
        def __init__(self, ma, chu): self.status_code, self.text, self.content = ma, chu, chu.encode()
        def json(self): import json; return json.loads(self.text)
        def close(self): pass
    def yeu_cau(cach, url, data=None, json=None, headers=None, **_):
        if json is not None:
            import json as j; data = j.dumps(json)
        ma, _, chu = mang("http", cach, url, data or "").partition(chr(31))
        if int(ma) < 0: raise OSError(-2 if "ffa.test" not in url else 118)
        return Response(int(ma), chu)
    class MQTTClient:
        def __init__(self, client_id, server, port=0, user=None, password=None, keepalive=0, ssl=None): self._id, self._may, self.cb = client_id, server, None
        def set_callback(self, f): self.cb = f
        def connect(self, clean_session=True):
            if mang("mqtt", self._may, self._id) != "0": raise OSError(113, "EHOSTUNREACH")
        def _co(self):
            if not mang("con"): raise OSError(128, "ENOTCONN")
        def subscribe(self, t, qos=0): self._co(); mang("nghe", t)
        def publish(self, t, m, retain=False, qos=0): self._co(); mang("gui", t, m, "1" if retain else "")
        def check_msg(self):
            self._co()
            r = mang("lay")
            if r and self.cb: t, _, m = r.partition(chr(31)); self.cb(t.encode(), m.encode())
            return bool(r)
        def wait_msg(self):
            while not self.check_msg(): goi(bo.ngu, 0.001)
        def ping(self): self._co()
        def disconnect(self): mang("roi")
    yc = mo_dun("requests", request=yeu_cau, **{c.lower(): (lambda url, _c=c, **k: yeu_cau(_c, url, **k)) for c in ("GET", "POST", "PUT", "DELETE")})
    umqtt = mo_dun("umqtt"); umqtt.simple = mo_dun("umqtt.simple", MQTTClient=MQTTClient); umqtt.__path__ = []
    gio = types.ModuleType("time")
    gio.sleep = lambda s: goi(bo.ngu, s)
    gio.sleep_ms = lambda s: goi(bo.ngu, s / 1e3)
    gio.sleep_us = lambda s: goi(bo.ngu, s / 1e6)
    gio.time = lambda: int(goi(bo.gio))
    gio.ticks_ms = lambda: int(goi(bo.gio) * 1e3 + 1e-6)
    gio.ticks_us = lambda: int(goi(bo.gio) * 1e6 + 1e-3)
    gio.ticks_add = lambda a, b: a + b
    gio.ticks_diff = lambda a, b: a - b
    class _In:
        def write(self, s):
            if s: goi(getattr(bo, "in"), s)
            return len(s)
        def flush(self): pass
    moi = {"machine": may, "umachine": may, "time": gio, "utime": gio, "neopixel": mo_dun("neopixel", NeoPixel=NeoPixel), "dht": mo_dun("dht", DHT22=DHT22),
           "ssd1306": mo_dun("ssd1306", SSD1306_I2C=SSD1306_I2C), "network": mo_dun("network", WLAN=WLAN, STA_IF=0, AP_IF=1, STAT_GOT_IP=1010), "requests": yc, "urequests": yc, "umqtt": umqtt, "umqtt.simple": umqtt.simple,
           "micropython": mo_dun("micropython", const=lambda x: x)}
    cu, ra, loi = {k: sys.modules.get(k) for k in moi}, sys.stdout, ""
    may.sleep = gio.sleep
    # Python trong trình duyệt tự nó cũng cần mô-đun time thật, nên chỉ thay trong lúc chạy mã
    sys.modules.update(moi)
    sys.stdout = _In()
    try:
        ma = compile(ma, "bai.py", "exec")
        while True:                       # ngủ sâu rồi thức là khởi động lại: chạy lại từ đầu với biến mới, chỉ RTC.memory() còn
            try:
                exec(ma, {"__name__": "__main__"})
                break
            except _NguSau:
                pass
        goi(bo.het)
    except (_HetGio, SystemExit):
        pass
    except BaseException as e:
        loi = "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next))
    finally:
        sys.stdout = ra
        for k, v in cu.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
        for px in giu: px.destroy()
    return loi
`;
let may = null;
const san = (async () => {
  importScripts(GOC + "pyodide.js");
  const py = await loadPyodide({ indexURL: GOC });
  if (location.hash === "#sqlite3") await py.loadPackage("sqlite3");   // không có sẵn trong lõi Pyodide
  py.runPython(KHUNG);
  may = py;
  return py.globals.get("_chay");
})();
san.then(() => postMessage({ san: true }), (e) => postMessage({ hong: String(e) }));
onmessage = async ({ data: { ma, cacVao, tep = {}, khung, mach: yc } }) => {
  const chay = await san;
  if (yc) {                                          // chương trình điều khiển mạch: yc.tep là các tệp máy giải mạch, nạp một lần
    if (!self.moMach) { importScripts(...yc.tep); may.runPython(KHUNG_MACH); }
    let bo;
    try { bo = moMach(yc, (vet) => postMessage({ vet })); } catch (e) { return postMessage({ xong: true, loi: e.message }); }
    const f = may.globals.get("_chay_mach"), loi = f(ma, bo);
    f.destroy();
    return postMessage({ xong: true, loi });
  }
  cacVao.forEach((vao, i) => {
    const kq = chay(ma, vao, JSON.stringify(tep), khung), [ra, loi] = kq.toJs();
    kq.destroy();
    postMessage({ i, ra, loi });
  });
};
