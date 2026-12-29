"""Biên dịch và chạy các chương trình trong bai_doc/mach.txt bằng g++ và Node, cùng máy giải mạch mà trang web dùng.
Chạy tay: python tests/nhung.py [khoá bài ...] in ra Serial và lời nhắc của từng mạch."""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).parents[1]
sys.path.insert(0, str(GOC))
CAU = r"""
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <unistd.h>
static std::string chu_;
static double goi_(const char *f, ...) {
  char b[700]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a);
  fputs(b, stdout); fputc('\n', stdout); fflush(stdout);
  while (fgets(b, sizeof b, stdin)) {
    if (b[0] == 'c') { ((void (*)())strtoull(b + 2, 0, 10))(); fputs("x\n", stdout); fflush(stdout); }
    else if (b[0] == 'r') return atof(b + 2);
    else break;
  }
  _Exit(0);
}
extern "C" {
void bo_che(int a, int b) { goi_("che %d %d", a, b); }
void bo_ghi(int a, int b) { goi_("ghi %d %d", a, b); }
int bo_doc(int a) { return goi_("doc %d", a); }
int bo_adc(int a) { return goi_("adc %d", a); }
double bo_adc_von(int a) { return goi_("adcVon %d", a); }
void bo_adc_dai(int a, int b) { goi_("adcDai %d %d", a, b); }
void bo_adc_bit(int a) { goi_("adcBit %d", a); }
int bo_co_pwm(int a) { return goi_("coPwm %d", a); }
void bo_pwm(int a, double f, double d) { goi_("pwm %d %.17g %.17g", a, f, d); }
void bo_ngu(double s) { goi_("ngu %.17g", s); }
double bo_gio() { return goi_("gio"); }
void bo_vong() { goi_("vong"); }
void bo_ngat(int n, int k, void (*f)()) { goi_("ngat %d %d %llu", n, k, (unsigned long long)f); }
void bo_tat(int n, double s) { goi_("tat %d %.17g", n, s); }
void bo_u_mo(int a, int b, int c, int d) { goi_("uMo %d %d %d %d", a, b, c, d); }
void bo_u_gui(int a, int b) { goi_("uGui %d %d", a, b); }
int bo_u_co(int a) { return goi_("uCo %d", a); }
int bo_u_doc(int a) { return goi_("uDoc %d", a); }
int bo_u_nhin(int a) { return goi_("uNhin %d", a); }
void bo_u_xong(int a) { goi_("uXong %d", a); }
void bo_i_mo(int a, int b, double f) { goi_("iMo %d %d %.17g", a, b, f); }
void bo_i_toc_do(double f) { goi_("iTocDo %.17g", f); }
int bo_i_bat(int a) { return goi_("iBat %d", a); }
int bo_i_ghi(int a) { return goi_("iGhi %d", a); }
int bo_i_doc(int a) { return goi_("iDoc %d", a); }
void bo_i_dung() { goi_("iDung"); }
void bo_s_mo(int a, int b, int c, double f, int d) { goi_("sMo %d %d %d %.17g %d", a, b, c, f, d); }
int bo_s_gui(int a) { return goi_("sGui %d", a); }
void bo_servo(int a, double b) { goi_("servo %d %.17g", a, b); }
double bo_xung(int a, int b, double c) { return goi_("xung %d %d %.17g", a, b, c); }
void bo_ws_byte(int a, int b) { goi_("wsByte %d %d", a, b); }
void bo_ws_xong(int a) { goi_("wsXong %d", a); }
int bo_dht(int a) { return goi_("dht %d", a); }
int bo_dht_byte(int a) { return goi_("dhtByte %d", a); }
int bo_ngu_dien(int a, double b) { return goi_("nguDien %d %.17g", a, b); }
extern unsigned char __start_rtc_data[] __attribute__((weak)), __stop_rtc_data[] __attribute__((weak));
static std::string hex_(const void *p, size_t n) { std::string r; char h[3]; for (size_t i = 0; i < n; i++) { sprintf(h, "%02x", ((const unsigned char *)p)[i]); r += h; } return r; }
static size_t tuHex_(const char *s, void *ra, size_t max) { size_t n = 0; for (unsigned v; n < max && sscanf(s + 2 * n, "%2x", &v) == 1; n++) ((unsigned char *)ra)[n] = v; return n; }
__attribute__((constructor(101))) static void moRtc_() { if (const char *r = getenv("RTC_")) tuHex_(r, __start_rtc_data, __stop_rtc_data - __start_rtc_data); }
void bo_ngu_sau(double g, double m, int v) { goi_("nguSau %.17g %.17g %d", g, m, v); setenv("RTC_", hex_(__start_rtc_data, __stop_rtc_data - __start_rtc_data).c_str(), 1); execl("/proc/self/exe", "a", (char *)0); }
void bo_bat_lai() { goi_("batLai"); unsetenv("RTC_"); execl("/proc/self/exe", "a", (char *)0); }
int bo_ly_do() { return goi_("lyDo"); }
int bo_mang(const char *p, int n, char *ra, int max) { std::string h = "mang " + hex_(p, n) + "\n"; fputs(h.c_str(), stdout); fflush(stdout); char b[700]; if (!fgets(b, sizeof b, stdin) || b[0] != 's') _Exit(0); chu_ = b + 2; while (chu_.back() != '\n' && fgets(b, sizeof b, stdin)) chu_ += b; return tuHex_(chu_.c_str(), ra, max); }
void bo_in(const char *p, int n) { while (n > 0) { char h[513]; int k = n < 256 ? n : 256; for (int i = 0; i < k; i++) sprintf(h + 2 * i, "%02x", (unsigned char)p[i]); goi_("in %s", h); p += k; n -= k; } }
}
"""


def _js(ma, vao=""):
    """Lấy đúng tệp Arduino.h và cách ghép mã mà chay_c.js dùng trong trình duyệt."""
    nguon = (GOC / "static/js/chay_c.js").read_text(encoding="utf-8")
    dau = nguon[nguon.index("const LENH_ ="):nguon.index("async function dich(")] if "const LENH_ =" in nguon else nguon[nguon.index("const ARDUINO"):nguon.index("async function dich(")]
    bo = "\n".join((GOC / f"static/js/{t}.js").read_text(encoding="utf-8") for t in ("bo_mach", "linh_kien"))
    p = subprocess.run(["node", "-e", bo + "\n" + dau + "\n" + ma], input=vao, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-800:]
    return p.stdout


def chay(bai, nhap=None):
    """{khoá: (chữ mạch, giây, bo, mã)} -> {khoá: kết quả}; nhap: {khoá: {cổng: [[giây, chữ gõ vào]]}}"""
    vao = json.dumps({k: [bo, ma] for k, (_, _, bo, ma) in bai.items()})
    ma = json.loads(_js("const v = JSON.parse(require('fs').readFileSync(0, 'utf8')); console.log(JSON.stringify(Object.fromEntries(Object.entries(v).map(([k, [b, m]]) => [k, [chanBo(b, boMach.BO[b]) + ARDUINO, maIno(m), thuVien()]]))));", vao))

    def mot(k):
        chu, giay, _, _ = bai[k]
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "Arduino.h").write_text(ma[k][0], encoding="utf-8")
            for ten, chu_ in ma[k][2].items():
                (t / ten).write_text(chu_, encoding="utf-8")
            (t / "bai.cpp").write_text(ma[k][1], encoding="utf-8")
            (t / "cau.cpp").write_text(CAU, encoding="utf-8")
            (t / "m.txt").write_text(chu, encoding="utf-8")
            d = subprocess.run(["g++", "-std=c++20", "-O0", "-fwrapv", "-Wall", "-Wno-unused", "-Wno-attributes", "-Wno-ignored-attributes", "-I", str(t), str(t / "bai.cpp"), str(t / "cau.cpp"), "-o", str(t / "a")], capture_output=True, text=True)
            if d.returncode:
                return {"loi": "BIÊN DỊCH\n" + d.stderr[:1500], "ra": "", "nhac": [], "nut": {}, "doi": 0, "canh": [], "cat": 0}
            (t / "nhap.json").write_text(json.dumps((nhap or {}).get(k, {})), encoding="utf-8")
            c = subprocess.Popen([str(t / "a")], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            n = subprocess.run(["node", str(GOC / "tests/chay_nhung.js"), str(t / "m.txt"), str(giay), str(t / "kq"), str(t / "nhap.json")], stdin=c.stdout, stdout=c.stdin, stderr=subprocess.PIPE, text=True, timeout=120)
            c.kill()
            c.stdin.close(); c.stdout.close(); c.wait()
            if n.returncode:
                return {"loi": n.stderr[-800:], "ra": "", "nhac": [], "nut": {}, "doi": 0, "canh": [], "cat": 0}
            kq = json.loads((t / "kq").read_text(encoding="utf-8"))
            canh = [x for x in d.stderr.splitlines() if "bai.ino" in x and "warning" in x]
            return {**kq, "canh": canh}
    with ThreadPoolExecutor() as e:
        return dict(zip(bai, e.map(mot, bai)))


CHAY_PY = r"""
import sys, types
ffi = types.ModuleType("pyodide.ffi")
class JsException(Exception): pass
class Px:
    def __init__(s, f): s.f = f
    def __call__(s, *a): return s.f(*a)
    def destroy(s): pass
ffi.JsException, ffi.create_proxy = JsException, Px
sys.modules["pyodide"], sys.modules["pyodide.ffi"] = types.ModuleType("pyodide"), ffi
vao, ra, ham = sys.stdin.buffer, sys.stdout.buffer, []
def goi(ten, *a):
    ra.write((" ".join([ten, *(repr(x) if isinstance(x, float) else str(x) for x in a)]) + "\n").encode()); ra.flush()
    while d := vao.readline().decode().split():
        if d[0] == "c": ham[int(d[1])](); ra.write(b"x\n"); ra.flush()
        elif d[0] == "s": return bytes.fromhex(d[1] if len(d) > 1 else "").decode()
        elif d[0] == "r": x = float(d[1]); return int(x) if x == int(x) else x
        else: break
    Bo.het_ = True
    raise JsException("Error: het gio")
class Bo:
    het_ = False
    font = "00" * 5 * 95
    def daXong(s): return Bo.het_
    def __getattr__(s, ten):
        def f(*a):
            if ten in ("in", "mang"): return goi(ten, a[0].encode().hex())
            if ten in ("ngat", "hen"):
                ham.append(a[-1]); return goi(ten, *a[:-1], len(ham) - 1 if a[-1] else -1)
            return goi(ten, *a)
        return f
ns = {}
exec(open(sys.argv[1], encoding="utf-8").read(), ns)
loi = ns["_chay_mach"](open(sys.argv[2], encoding="utf-8").read(), Bo())
if loi: sys.stderr.write(loi)
"""


def chay_py(bai, nhap=None):
    """Như chay() cho mã MicroPython: chạy khung của chay_python.js bằng CPython, nối với Node qua ống."""
    khung = (GOC / "static/js/chay_python.js").read_text(encoding="utf-8").split("const KHUNG_MACH = `", 1)[1].split("`;", 1)[0].replace("\\\\", "\\")

    def mot(k):
        chu, giay, _, ma = bai[k]
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            for ten, s in (("k.py", khung), ("m.py", ma), ("c.py", CHAY_PY), ("m.txt", chu), ("nhap.json", json.dumps((nhap or {}).get(k, {})))):
                (t / ten).write_text(s, encoding="utf-8")
            c = subprocess.Popen([sys.executable, str(t / "c.py"), str(t / "k.py"), str(t / "m.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            n = subprocess.run(["node", str(GOC / "tests/chay_nhung.js"), str(t / "m.txt"), str(giay), str(t / "kq"), str(t / "nhap.json")], stdin=c.stdout, stdout=c.stdin, stderr=subprocess.PIPE, text=True, timeout=120)
            c.stdin.close(); loi = c.stderr.read().decode(); c.stdout.close(); c.wait(timeout=20)
            assert not n.returncode, n.stderr[-800:]
            kq = json.loads((t / "kq").read_text(encoding="utf-8"))
            return {**kq, "loi": kq["loi"] or loi}
    with ThreadPoolExecutor(6) as e:
        return dict(zip(bai, e.map(mot, bai)))


def chay_rs(bai, nhap=None):
    """Như chay() cho mã Rust: dịch bằng rustc trong máy, cùng mô-đun bo mà chay_rust.js nối vào mã khi gửi tới Rust Playground."""
    js = """for (const t of ["bo_mach", "chay_rust"]) vm.runInThisContext(fs.readFileSync("static/js/" + t + ".js", "utf8"), t);
console.log(JSON.stringify(Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(0, "utf8"))).map(([k, [b, ma]]) => [k, vm.runInThisContext("chenIn")(ma) + vm.runInThisContext("BO")(boMach.BO[b].ten, boMach.BO[b])]))));"""
    p = subprocess.run(["node", "-e", "const fs = require('fs'), vm = require('vm'); globalThis.postMessage = () => {};" + js], input=json.dumps({k: [b, ma] for k, (_, _, b, ma) in bai.items()}), capture_output=True, text=True, cwd=GOC)
    assert p.returncode == 0, p.stderr[-800:]
    ma = json.loads(p.stdout)

    def mot(k):
        chu, giay, *_ = bai[k]
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            for ten, s in (("main.rs", ma[k]), ("m.txt", chu), ("nhap.json", json.dumps((nhap or {}).get(k, {})))):
                (t / ten).write_text(s, encoding="utf-8")
            d = subprocess.run(["rustc", "--edition", "2024", "-O", "--target", "wasm32-unknown-unknown", "-o", str(t / "a.wasm"), str(t / "main.rs")], capture_output=True, text=True, timeout=120)
            if d.returncode:
                return {"loi": "BIÊN DỊCH\n" + d.stderr[:1500], "ra": "", "nhac": [], "nut": {}, "doi": 0, "canh": [], "cat": 0}
            n = subprocess.run(["node", str(GOC / "tests/chay_nhung.js"), str(t / "m.txt"), str(giay), str(t / "kq"), str(t / "nhap.json"), str(t / "a.wasm")], capture_output=True, text=True, timeout=120)
            assert not n.returncode, n.stderr[-800:]
            return {**json.loads((t / "kq").read_text(encoding="utf-8")), "canh": [x for x in d.stderr.splitlines() if x.startswith("warning")]}
    with ThreadPoolExecutor(6) as e:
        return dict(zip(bai, e.map(mot, bai)))


def chay_fw(bai):
    """Như chay() cho tệp firmware dựng sẵn ở static/firmware/."""
    def mot(k):
        chu, giay, bo, ten = bai[k]
        js = """const fs = require("fs"), vm = require("vm"); globalThis.postMessage = () => {};
for (const t of ["bo_mach", "linh_kien", "mach", "chay_mach", "may_arm", "stm32f1", "chay_firmware"]) vm.runInThisContext(fs.readFileSync("static/js/" + t + ".js", "utf8"), t);
const y = JSON.parse(fs.readFileSync(0, "utf8")); let v = null;
chayFirmware({ chu: y.chu, giay: y.giay, bo: y.bo, tuKhong: true, hanMay: 9e4, en: true }, Uint8Array.from(fs.readFileSync("static/firmware/" + y.ten + ".hex")).buffer, (x) => { v = x; }).then((loi) => console.log(JSON.stringify({ loi, ra: v?.ra ?? "", doi: v?.che.length ?? 0, nhac: v?.fw.nhac ?? [], canh: "", cat: v?.cat })));"""
        p = subprocess.run(["node", "-e", js], input=json.dumps({"chu": chu, "giay": giay, "bo": bo, "ten": ten}), capture_output=True, text=True, cwd=GOC, timeout=120)
        assert p.returncode == 0, p.stderr[-800:]
        return json.loads(p.stdout)
    with ThreadPoolExecutor(4) as e:
        return dict(zip(bai, e.map(mot, bai)))


if __name__ == "__main__":
    from bai_doc.mach import doc
    tat = doc()
    chon = sys.argv[1:] or list(tat)
    ds = {nn: {k: (m["mach"], m["giay"], m["bo"], m["ma"]) for k, m in tat.items() if k in chon and m["nn"] == nn} for nn in ("ino", "rs")}
    for k, r in {**chay(ds["ino"]), **chay_rs(ds["rs"])}.items():
        print(f"=== {k} het={r.get('het')} doi={r['doi']} nut={ {a: [round(x, 2) for x in b] if b else b for a, b in r['nut'].items()} } {r['loi']} {r.get('cat')}")
        for x in r["nhac"] + r.get("canh", []):
            print("  !", x)
        print("   " + r["ra"][:260].replace("\n", " / "))
