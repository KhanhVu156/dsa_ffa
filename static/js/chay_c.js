// Dịch và chạy mã C/C++ của người học ngay trong trình duyệt (Clang bản WebAssembly trong Web Worker), không gửi lên máy chủ.
// Chương trình đã dịch chỉ thấy các hàm WASI viết dưới đây: đọc input, ghi output, giờ, số ngẫu nhiên; không có tệp và mạng.
const GOC = "https://cdn.jsdelivr.net/npm/@yowasp/clang@22.0.0-git20695-13/gen/bundle.js";
const MAX_RA = 200_000;
const co = ["-O1", "-I.", "-Wl,--max-memory=268435456", "-Wl,-z,stack-size=8388608", "-lc-printscan-long-double"];
const LENH = {
  c: ["clang", "bai.c", "-std=c17", "-lm", ...co],
  cpp: ["clang++", "bai.cpp", "-std=c++20", "-fno-exceptions", ...co],
  ino: ["clang++", "bai.cpp", "-std=c++20", "-fno-exceptions", "-Wno-c++11-narrowing", "-Wl,--export-table", ...co],
};
// Clang này không kèm <bits/stdc++.h> của GCC
const STDCPP = `algorithm array bit bitset cassert cctype climits cmath cstdint cstdio cstdlib cstring deque functional iomanip iostream
iterator limits list map memory numeric optional queue random set sstream stack string string_view tuple unordered_map unordered_set utility vector`
  .split(/\s+/).map((t) => `#include <${t}>\n`).join("")
  + "namespace std { template <class T> T __gcd(T a, T b) { return gcd(a, b); } template <class T> int __lg(T n) { return bit_width((make_unsigned_t<T>)n) - 1; } }\n";

const bo = import(GOC);
bo.then(() => postMessage({ san: true }), (e) => postMessage({ hong: String(e) }));

// Các lệnh Arduino hay dùng, viết trên những hàm của chay_mach.js. Chân đánh số như bo thật; int ở đây dài 32 bit (trên Uno thật là 16 bit).
const ARDUINO = `#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <algorithm>
#include <string>
#define LENH_(ten) extern "C" __attribute__((import_module("bo"), import_name(#ten)))
LENH_(che) void bo_che(int, int);
LENH_(ghi) void bo_ghi(int, int);
LENH_(doc) int bo_doc(int);
LENH_(adc) int bo_adc(int);
LENH_(adcVon) double bo_adc_von(int);
LENH_(adcDai) void bo_adc_dai(int, int);
LENH_(adcBit) void bo_adc_bit(int);
LENH_(coPwm) int bo_co_pwm(int);
LENH_(pwm) void bo_pwm(int, double, double);
LENH_(ngu) void bo_ngu(double);
LENH_(gio) double bo_gio();
LENH_(vong) void bo_vong();
LENH_(ngat) void bo_ngat(int, int, void (*)());
LENH_(tat) void bo_tat(int, double);
LENH_(baud) void bo_baud(int);
LENH_(in) void bo_in(const char *, int);
#undef LENH_
#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define INPUT_PULLDOWN 3
#define RISING 1
#define FALLING 2
#define CHANGE 3
#define PI 3.1415926535897932384626433832795
#define DEC 10
#define HEX 16
#define OCT 8
#define BIN 2
#define F(s) (s)
#define PROGMEM
#define IRAM_ATTR
#define ARDUINO_ISR_ATTR
typedef uint8_t byte;
typedef bool boolean;
typedef unsigned int word;
using std::min; using std::max;
template <class A, class B> auto min(A a, B b) { return a < b ? a : b; }
template <class A, class B> auto max(A a, B b) { return a > b ? a : b; }
template <class T, class A, class B> T constrain(T x, A a, B b) { return x < a ? (T)a : x > b ? (T)b : x; }
template <class T> auto sq(T x) { return x * x; }
inline long map(long x, long a, long b, long c, long d) { return (x - a) * (d - c) / (b - a) + c; }
#define bitRead(x, n) (((x) >> (n)) & 1)
#define bitSet(x, n) ((x) |= (1UL << (n)))
#define bitClear(x, n) ((x) &= ~(1UL << (n)))
#define bitWrite(x, n, v) ((v) ? bitSet(x, n) : bitClear(x, n))
inline void randomSeed(unsigned long s) { srand(s); }
inline long random(long n) { return n > 0 ? rand() % n : 0; }
inline long random(long a, long b) { return a + random(b - a); }
inline void pinMode(int p, int m) { bo_che(p, m); }
inline void digitalWrite(int p, int v) { bo_ghi(p, v); }
inline int digitalRead(int p) { return bo_doc(p); }
inline void delay(unsigned long ms) { bo_ngu(ms / 1e3); }
inline void delayMicroseconds(unsigned int us) { bo_ngu(us / 1e6); }
inline unsigned long millis() { return (unsigned long)(bo_gio() * 1e3 + 1e-6); }
inline unsigned long micros() { return (unsigned long)(bo_gio() * 1e6 + 1e-3); }
inline void yield() { bo_vong(); }
inline void noInterrupts() {}
inline void interrupts() {}
inline void tone(int p, unsigned int f) { bo_tat(p, 0); bo_pwm(p, f, 0.5); }
inline void tone(int p, unsigned int f, unsigned long ms) { bo_pwm(p, f, 0.5); bo_tat(p, ms / 1e3); }
inline void noTone(int p) { bo_tat(p, 0); bo_ghi(p, 0); }
inline int digitalPinToInterrupt(int p) {
#ifdef ARDUINO_ARCH_AVR
  return p == 2 ? 0 : p == 3 ? 1 : -1;
#else
  return p;
#endif
}
inline int chan_ngat_(int n) {
#ifdef ARDUINO_ARCH_AVR
  if (n != 0 && n != 1) { printf("attachInterrupt: Uno: D2, D3\\n"); exit(1); }
  return n + 2;
#else
  return n;
#endif
}
inline void attachInterrupt(int n, void (*f)(), int kieu) { bo_ngat(chan_ngat_(n), kieu, f); }
inline void detachInterrupt(int n) { bo_ngat(chan_ngat_(n), 0, nullptr); }
inline int pwm_bit_ = 8;
#ifdef ARDUINO_ARCH_AVR
inline int analogRead(int p) { return bo_adc(p < 6 ? p + 14 : p); }
inline void analogReference(int) {}
inline void analogWrite(int p, int v) {
  if (v <= 0 || v >= 255 || !bo_co_pwm(p)) { bo_ghi(p, v >= 128); bo_che(p, 1); }
  else bo_pwm(p, p == 5 || p == 6 ? 976.5625 : 490.1961, v / 255.0);
}
#else
inline double pwm_f_ = 1000;
inline int analogRead(int p) { return bo_adc(p); }
inline void analogReadResolution(int n) { bo_adc_bit(n); }
inline void analogWriteResolution(int n) { pwm_bit_ = n; }
inline void analogWriteFrequency(double f) { pwm_f_ = f; }
inline void analogWrite(int p, int v) { bo_pwm(p, pwm_f_, (double)v / ((1 << pwm_bit_) - 1)); }
#endif
#ifdef ARDUINO_ARCH_ESP32
enum adc_attenuation_t { ADC_0db, ADC_2_5db, ADC_6db, ADC_11db };
inline void analogSetPinAttenuation(int p, adc_attenuation_t a) { bo_adc_dai(p, a); }
inline uint32_t analogReadMilliVolts(int p) { bo_adc_bit(12); return (uint32_t)(bo_adc(p) * bo_adc_von(p) / 4.095); }
inline double ledc_f_[64]; inline int ledc_bit_[64];
inline bool ledcAttach(int p, double f, int bit) { ledc_f_[p & 63] = f; ledc_bit_[p & 63] = bit; bo_pwm(p, f, 0); return true; }
inline bool ledcWrite(int p, uint32_t v) { if (!ledc_f_[p & 63]) return false; bo_pwm(p, ledc_f_[p & 63], (double)v / (1u << ledc_bit_[p & 63])); return true; }
#endif

inline std::string so_chu_(long long v, int co, bool am) {
  if (co == 10) return std::to_string(v);
  unsigned long long u = am ? (uint32_t)v : v;
  std::string s;
  do s.insert(s.begin(), "0123456789ABCDEF"[u % co]); while (u /= co);
  return s;
}
class String : public std::string {
 public:
  String() {}
  String(const char *s) : std::string(s ? s : "") {}
  String(const std::string &s) : std::string(s) {}
  explicit String(char c) : std::string(1, c) {}
  explicit String(int v, int co = 10) : std::string(so_chu_(v, co, v < 0)) {}
  explicit String(unsigned v, int co = 10) : std::string(so_chu_(v, co, false)) {}
  explicit String(long v, int co = 10) : std::string(so_chu_(v, co, v < 0)) {}
  explicit String(unsigned long v, int co = 10) : std::string(so_chu_(v, co, false)) {}
  explicit String(unsigned char v, int co = 10) : std::string(so_chu_(v, co, false)) {}
  explicit String(double v, int le = 2) { char b[48]; snprintf(b, sizeof b, "%.*f", le, v); assign(b); }
  int toInt() const { return atoi(c_str()); }
  float toFloat() const { return atof(c_str()); }
  int indexOf(const String &s) const { auto k = find(s); return k == npos ? -1 : (int)k; }
  String substring(int a, int b = 1 << 30) const { return a < (int)size() ? String(substr(a, b - a)) : String(); }
  char charAt(int i) const { return i < (int)size() ? (*this)[i] : 0; }
  bool equals(const String &s) const { return *this == s; }
  template <class T> String &operator+=(const T &v) { append(String(v)); return *this; }
};
inline String operator+(const String &a, const String &b) { String r(a); r.append(b); return r; }
template <class T> String operator+(const String &a, const T &b) { return a + String(b); }
template <class T> String operator+(const T &a, const String &b) { return String(a) + b; }

struct Serial_ {
  void begin(long b, int = 0) { bo_baud(b); }
  void end() {}
  void flush() {}
  int available() { return 0; }
  int read() { return -1; }
  operator bool() { return true; }
  size_t write(uint8_t c) { bo_in((const char *)&c, 1); return 1; }
  size_t print(const String &s) { bo_in(s.data(), s.size()); return s.size(); }
  template <class T> size_t print(const T &v) { return print(String(v)); }
  template <class T> size_t print(const T &v, int co) { return print(String(v, co)); }
  size_t println() { return print(String("\\n")); }
  template <class T> size_t println(const T &v) { return print(String(v) + String("\\n")); }
  template <class T> size_t println(const T &v, int co) { return print(String(v, co) + String("\\n")); }
  template <class... A> int printf(const char *f, A... a) { char b[512]; int n = snprintf(b, sizeof b, f, a...); bo_in(b, strlen(b)); return n; }
};
inline Serial_ Serial;
#define Serial1 Serial
void setup();
void loop();
`;
const HO = { uno: "AVR", bluepill: "STM32", s3: "ESP32", c3: "ESP32", c5: "ESP32" };
// Tên chân của từng bo và các hằng của nó
const chanBo = (ma, b) => `#include <cstdint>\n#define ARDUINO 10819\n#define ARDUINO_ARCH_${HO[ma]}\n`
  + b.chan.filter((t) => boMach.laIo(t) && /^(P|A)/.test(t)).map((t) => `static const uint8_t ${t} = ${b.so(t)};\n`).join("")
  + (b.led ? `#define LED_BUILTIN ${b.so(b.led[0])}\n` : "");
// Như Arduino IDE: tự khai báo trước các hàm, vì người học hay gọi hàm viết ở phía dưới
function maIno(ma) {
  const dong = ma.split("\n"), ham = [];
  let dau = -1, sau = 0;
  dong.forEach((d, i) => {
    const m = !sau && /^\s*((?:static\s+|inline\s+|const\s+|unsigned\s+|void\s+)*[A-Za-z_][\w:<>]*[\s*&]+[A-Za-z_]\w*\s*\([^;{}=]*\))\s*(\{.*)?$/.exec(d);
    if (m && !/^\s*(return|else|if|while|for|switch|do|struct|class|enum|typedef|using|template)\b/.test(d) && (m[2] || /^\s*\{/.test(dong[i + 1] ?? ""))) { if (dau < 0) dau = i; ham.push(m[1] + ";"); }
    const sach = d.replace(/"(\\.|[^"\\])*"|'(\\.|[^'\\])*'|\/\/.*/g, "");
    sau += (sach.match(/\{/g) ?? []).length - (sach.match(/\}/g) ?? []).length;
  });
  if (dau < 0) dau = dong.length;
  return `#include "Arduino.h"\n#line 1 "bai.ino"\n${dong.slice(0, dau).join("\n")}\n${ham.join(" ")}\n#line ${dau + 1} "bai.ino"\n${dong.slice(dau).join("\n")}\nint main() { setup(); for (;;) { loop(); bo_vong(); } }\n`;
}

async function dich(nn, ma, them = {}) {
  const { runClang } = await bo, chu = new TextDecoder();
  let loi = "";
  const ghi = (b) => { if (b) loi += chu.decode(b, { stream: true }); };
  const [lenh, tep, ...doiSo] = LENH[nn];
  try {
    const ra = await runClang([lenh, tep, ...doiSo, "-o", "bai.wasm"], { [tep]: ma, bits: { "stdc++.h": STDCPP }, ...them }, { stdout: ghi, stderr: ghi });
    return { mo: await WebAssembly.compile(ra["bai.wasm"]) };
  } catch (e) {
    return { loi: loi || String(e) };
  }
}

class Thoat { constructor(ma) { this.ma = ma; } }

function chay(mo, vao, bo) {
  const doc = new TextEncoder().encode(vao + "\n"), chu = new TextDecoder();
  let nho, bang, daDoc = 0, daGhi = 0, ra = "", loi = "";
  const dv = () => new DataView(nho.buffer);
  const wasi = {
    fd_read(fd, iov, n, kq) {
      if (fd) return 8;
      let tong = 0;
      for (; n--; iov += 8) {
        const p = doc.subarray(daDoc, daDoc + dv().getUint32(iov + 4, true));
        new Uint8Array(nho.buffer).set(p, dv().getUint32(iov, true));
        daDoc += p.length;
        tong += p.length;
      }
      dv().setUint32(kq, tong, true);
      return 0;
    },
    fd_write(fd, iov, n, kq) {
      if (fd !== 1 && fd !== 2) return 8;
      let tong = 0;
      for (; n--; iov += 8) {
        const p = new Uint8Array(nho.buffer, dv().getUint32(iov, true), dv().getUint32(iov + 4, true));
        if (fd === 1) ra += chu.decode(p, { stream: true }); else loi += new TextDecoder().decode(p);
        tong += p.length;
      }
      daGhi += tong;
      if (daGhi > MAX_RA) throw new Error("output > " + MAX_RA);
      dv().setUint32(kq, tong, true);
      return 0;
    },
    fd_fdstat_get(fd, kq) {
      if (fd > 2) return 8;
      new Uint8Array(nho.buffer).fill(0, kq, kq + 24);
      dv().setUint8(kq, 2);                      // thiết bị ký tự: libc đẩy output ra sau mỗi dòng
      return 0;
    },
    environ_sizes_get(a, b) { dv().setUint32(a, 0, true); dv().setUint32(b, 0, true); return 0; },
    environ_get: () => 0,
    clock_time_get(_, __, kq) { dv().setBigUint64(kq, BigInt(Math.round((performance.timeOrigin + performance.now()) * 1e6)), true); return 0; },
    random_get(p, n) { for (let i = 0; i < n; i += 65536) crypto.getRandomValues(new Uint8Array(nho.buffer, p + i, Math.min(65536, n - i))); return 0; },
    proc_exit(ma) { throw new Thoat(ma); },
    fd_prestat_get: () => 8,
  };
  const lenh = bo && {
    ...bo,
    in: (p, n) => bo.in(chu.decode(new Uint8Array(nho.buffer, p, n), { stream: true })),
    ngat: (n, kieu, ham) => bo.ngat(n, kieu, () => bang.get(ham)()),
    tat: (n, sau) => bo.hen("tone" + n, sau, 0, sau > 0 ? () => bo.ghi(n, 0) : null),
  };
  try {
    const { exports } = new WebAssembly.Instance(mo, { bo: lenh ?? {}, wasi_snapshot_preview1: new Proxy(wasi, { get: (o, t) => o[t] ?? (() => 52) }) });
    nho = exports.memory;
    bang = exports.__indirect_function_table;
    exports._start();
  } catch (e) {
    if (bo?.laHet(e)) return { ra, loi };
    if (!(e instanceof Thoat)) loi += e.message;
    else if (e.ma) loi += `exit code ${e.ma}`;
  }
  return { ra, loi };
}

onmessage = async ({ data: { ma, cacVao, nn, mach: yc } }) => {
  if (yc) {                                          // chương trình Arduino điều khiển mạch: yc.tep là các tệp máy giải mạch, nạp một lần
    for (const t of yc.tep) await import(t);
    const tenBo = yc.bo, { mo, loi } = await dich("ino", maIno(ma), { "Arduino.h": chanBo(tenBo, boMach.BO[tenBo]) + ARDUINO });
    postMessage({ dich: true, loi });
    if (!mo) return;
    try { const kq = chay(mo, "", moMach(yc, (vet) => postMessage({ vet }))); postMessage({ xong: true, loi: kq.loi + (kq.loi && kq.ra) }); } catch (e) { postMessage({ xong: true, loi: e.message }); }
    return;
  }
  const { mo, loi } = await dich(nn, ma);
  postMessage({ dich: true, loi });
  if (mo) cacVao.forEach((vao, i) => postMessage({ i, ...chay(mo, vao) }));
};
