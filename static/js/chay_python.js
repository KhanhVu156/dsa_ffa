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
// Lệnh MicroPython cho mạch: chỉ phần điều khiển chân, giờ và hẹn giờ. Mọi lệnh gọi sang chay_mach.js, đồng hồ là đồng hồ của mạch.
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

    may = types.ModuleType("machine")
    may.Pin, may.PWM, may.ADC, may.Timer = Pin, PWM, ADC, Timer
    may.disable_irq, may.enable_irq = lambda: 0, lambda s=0: None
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
    moi = {"machine": may, "umachine": may, "time": gio, "utime": gio}
    cu, ra, loi = {k: sys.modules.get(k) for k in moi}, sys.stdout, ""
    may.sleep = gio.sleep
    # Python trong trình duyệt tự nó cũng cần mô-đun time thật, nên chỉ thay trong lúc chạy mã
    sys.modules.update(moi)
    sys.stdout = _In()
    try:
        exec(compile(ma, "bai.py", "exec"), {"__name__": "__main__"})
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
