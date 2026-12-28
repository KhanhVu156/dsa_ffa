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
void bo_baud(int v) { goi_("baud %d", v); }
void bo_in(const char *p, int n) { while (n > 0) { char h[513]; int k = n < 256 ? n : 256; for (int i = 0; i < k; i++) sprintf(h + 2 * i, "%02x", (unsigned char)p[i]); goi_("in %s", h); p += k; n -= k; } }
}
"""


def _js(ma, vao=""):
    """Lấy đúng tệp Arduino.h và cách ghép mã mà chay_c.js dùng trong trình duyệt."""
    nguon = (GOC / "static/js/chay_c.js").read_text(encoding="utf-8")
    dau = nguon[nguon.index("const LENH_ ="):nguon.index("async function dich(")] if "const LENH_ =" in nguon else nguon[nguon.index("const ARDUINO"):nguon.index("async function dich(")]
    bo = (GOC / "static/js/bo_mach.js").read_text(encoding="utf-8")
    p = subprocess.run(["node", "-e", bo + "\n" + dau + "\n" + ma], input=vao, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-800:]
    return p.stdout


def chay(bai):
    """{khoá: (chữ mạch, giây, bo, mã)} -> {khoá: kết quả}"""
    vao = json.dumps({k: [bo, ma] for k, (_, _, bo, ma) in bai.items()})
    ma = json.loads(_js("const v = JSON.parse(require('fs').readFileSync(0, 'utf8')); console.log(JSON.stringify(Object.fromEntries(Object.entries(v).map(([k, [b, m]]) => [k, [chanBo(b, boMach.BO[b]) + ARDUINO, maIno(m)]]))));", vao))

    def mot(k):
        chu, giay, _, _ = bai[k]
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "Arduino.h").write_text(ma[k][0], encoding="utf-8")
            (t / "bai.cpp").write_text(ma[k][1], encoding="utf-8")
            (t / "cau.cpp").write_text(CAU, encoding="utf-8")
            (t / "m.txt").write_text(chu, encoding="utf-8")
            d = subprocess.run(["g++", "-std=c++20", "-O0", "-fwrapv", "-Wall", "-Wno-unused", "-Wno-attributes", "-Wno-ignored-attributes", "-I", str(t), str(t / "bai.cpp"), str(t / "cau.cpp"), "-o", str(t / "a")], capture_output=True, text=True)
            if d.returncode:
                return {"loi": "BIÊN DỊCH\n" + d.stderr[:1500], "ra": "", "nhac": [], "nut": {}, "doi": 0}
            c = subprocess.Popen([str(t / "a")], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            n = subprocess.run(["node", str(GOC / "tests/chay_nhung.js"), str(t / "m.txt"), str(giay), str(t / "kq")], stdin=c.stdout, stdout=c.stdin, stderr=subprocess.PIPE, text=True, timeout=120)
            c.kill()
            c.stdin.close(); c.stdout.close(); c.wait()
            if n.returncode:
                return {"loi": n.stderr[-800:], "ra": "", "nhac": [], "nut": {}, "doi": 0}
            kq = json.loads((t / "kq").read_text(encoding="utf-8"))
            canh = [x for x in d.stderr.splitlines() if "bai.ino" in x and "warning" in x]
            return {**kq, "canh": canh}
    with ThreadPoolExecutor() as e:
        return dict(zip(bai, e.map(mot, bai)))


if __name__ == "__main__":
    from bai_doc.mach import doc
    tat = doc()
    chon = sys.argv[1:] or list(tat)
    for k, r in chay({k: (m["mach"], m["giay"], m["bo"], m["ma"]) for k, m in tat.items() if k in chon}).items():
        print(f"=== {k} het={r.get('het')} doi={r['doi']} nut={ {a: [round(x, 2) for x in b] if b else b for a, b in r['nut'].items()} } {r['loi']} {r.get('cat')}")
        for x in r["nhac"] + r.get("canh", []):
            print("  !", x)
        print("   " + r["ra"][:260].replace("\n", " / "))
