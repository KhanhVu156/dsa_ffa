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
#include <initializer_list>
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
LENH_(uMo) void bo_u_mo(int, int, int, int);
LENH_(uGui) void bo_u_gui(int, int);
LENH_(uCo) int bo_u_co(int);
LENH_(uDoc) int bo_u_doc(int);
LENH_(uNhin) int bo_u_nhin(int);
LENH_(uXong) void bo_u_xong(int);
LENH_(iMo) void bo_i_mo(int, int, double);
LENH_(iTocDo) void bo_i_toc_do(double);
LENH_(iBat) int bo_i_bat(int);
LENH_(iGhi) int bo_i_ghi(int);
LENH_(iDoc) int bo_i_doc(int);
LENH_(iDung) void bo_i_dung();
LENH_(sMo) void bo_s_mo(int, int, int, double, int);
LENH_(sGui) int bo_s_gui(int);
LENH_(servo) void bo_servo(int, double);
LENH_(xung) double bo_xung(int, int, double);
LENH_(wsByte) void bo_ws_byte(int, int);
LENH_(wsXong) void bo_ws_xong(int);
LENH_(dht) int bo_dht(int);
LENH_(dhtByte) int bo_dht_byte(int);
LENH_(nguDien) int bo_ngu_dien(int, double);
LENH_(in) void bo_in(const char *, int);
LENH_(nguSau) void bo_ngu_sau(double, double, int);
LENH_(batLai) void bo_bat_lai();
LENH_(lyDo) int bo_ly_do();
LENH_(mang) int bo_mang(const char *, int, char *, int);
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
using std::min; using std::max; using std::isnan; using std::isinf;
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

struct Print {
  virtual size_t write(uint8_t c) = 0;
  virtual size_t ghi_(const char *p, size_t n) { for (size_t i = 0; i < n; i++) write((uint8_t)p[i]); return n; }
  size_t write(int c) { return write((uint8_t)c); }
  size_t write(const char *s) { return ghi_(s, strlen(s)); }
  size_t write(const uint8_t *p, size_t n) { return ghi_((const char *)p, n); }
  size_t print(const String &s) { return ghi_(s.data(), s.size()); }
  template <class T> size_t print(const T &v) { return print(String(v)); }
  template <class T> size_t print(const T &v, int co) { return print(String(v, co)); }
  size_t println() { return print(String("\\n")); }
  template <class T> size_t println(const T &v) { return print(String(v) + String("\\n")); }
  template <class T> size_t println(const T &v, int co) { return print(String(v, co) + String("\\n")); }
  template <class... A> int printf(const char *f, A... a) { char b[512]; snprintf(b, sizeof b, f, a...); return ghi_(b, strlen(b)); }
};
#define SERIAL_8N1 0
// Cổng 0 là Serial: in ra bảng của trang, và ra chân TX nếu chân đó có dây. Các cổng khác chỉ đi qua chân.
struct Stream : Print {
  int id_, rx_, tx_;
  unsigned long han_ = 1000;
  Stream(int id, int rx = -1, int tx = -1) : id_(id), rx_(rx), tx_(tx) {}
  void begin(long b, int = 0, int rx = -1, int tx = -1) { bo_u_mo(id_, b, rx < 0 ? rx_ : rx, tx < 0 ? tx_ : tx); }
  void end() {}
  void flush() { bo_u_xong(id_); }
  int available() { return bo_u_co(id_); }
  int read() { return bo_u_doc(id_); }
  int peek() { return bo_u_nhin(id_); }
  operator bool() { return true; }
  using Print::write;
  size_t write(uint8_t c) override { if (id_) bo_u_gui(id_, c); else bo_in((const char *)&c, 1); return 1; }
  size_t ghi_(const char *p, size_t n) override { if (!id_) bo_in(p, n); else for (size_t i = 0; i < n; i++) bo_u_gui(id_, (uint8_t)p[i]); return n; }
  void setTimeout(unsigned long ms) { han_ = ms; }
  int cho_() { unsigned long t = millis(); while (!available()) if (millis() - t >= han_) return -1; else bo_ngu(1e-4); return read(); }
  size_t readBytes(char *p, size_t n) { size_t k = 0; for (int c; k < n && (c = cho_()) >= 0;) p[k++] = c; return k; }
  size_t readBytesUntil(char het, char *p, size_t n) { size_t k = 0; for (int c; k < n && (c = cho_()) >= 0 && c != het;) p[k++] = c; return k; }
  String readStringUntil(char het) { String s; for (int c; (c = cho_()) >= 0 && c != het;) s.push_back(c); return s; }
  String readString() { String s; for (int c; (c = cho_()) >= 0;) s.push_back(c); return s; }
  double so_(bool thuc) {
    int c; String s;
    while ((c = peek()) != '-' && (c < '0' || c > '9')) if (cho_() < 0) return 0;
    while (((c = peek()) >= '0' && c <= '9') || (c == '-' && s.empty()) || (thuc && c == '.')) { s.push_back(read()); if (peek() < 0) bo_ngu(3e-3); }
    return atof(s.c_str());
  }
  long parseInt() { return (long)so_(false); }
  float parseFloat() { return so_(true); }
};
typedef Stream HardwareSerial;
inline Stream Serial(0);
#if defined(ARDUINO_ARCH_STM32)
inline Stream Serial1(0), Serial2(2, 3, 2);
#elif defined(ARDUINO_ARCH_ESP32)
inline Stream Serial1(1);
#endif
inline unsigned long pulseIn(int p, int v, unsigned long us = 1000000UL) { return (unsigned long)(bo_xung(p, v, us / 1e6) * 1e6 + 0.5); }
#define MSBFIRST 1
#define LSBFIRST 0
inline void shiftOut(int d, int ck, int thuTu, uint8_t v) {
  for (int i = 0; i < 8; i++) { bo_ghi(d, v >> (thuTu ? 7 - i : i) & 1); bo_ghi(ck, 1); bo_ghi(ck, 0); }
}
inline uint8_t shiftIn(int d, int ck, int thuTu) {
  uint8_t v = 0;
  for (int i = 0; i < 8; i++) { bo_ghi(ck, 1); v |= bo_doc(d) << (thuTu ? 7 - i : i); bo_ghi(ck, 0); }
  return v;
}
#ifdef ARDUINO_ARCH_ESP32
#define ESP_SLEEP_WAKEUP_UNDEFINED 0
#define ESP_SLEEP_WAKEUP_EXT0 2
#define ESP_SLEEP_WAKEUP_EXT1 3
#define ESP_SLEEP_WAKEUP_TIMER 4
#define ESP_SLEEP_WAKEUP_GPIO 7
#define ESP_GPIO_WAKEUP_GPIO_LOW 0
#define ESP_GPIO_WAKEUP_GPIO_HIGH 1
#define ESP_EXT1_WAKEUP_ANY_LOW 0
#define ESP_EXT1_WAKEUP_ANY_HIGH 1
typedef int esp_sleep_wakeup_cause_t;
typedef int gpio_num_t;
// Vùng nhớ RTC giữ được qua ngủ sâu: chay() chép nó sang lần chạy sau
#define RTC_DATA_ATTR __attribute__((section("rtc_data"), used))
extern "C" {
extern uint8_t __start_rtc_data[] __attribute__((weak)), __stop_rtc_data[] __attribute__((weak));
__attribute__((export_name("rtcDau"), used)) uint8_t *rtc_dau_() { return __start_rtc_data; }
__attribute__((export_name("rtcCuoi"), used)) uint8_t *rtc_cuoi_() { return __stop_rtc_data; }
}
inline double thuc_ = -1, matThuc_ = 0; inline int mucThuc_ = 0, kieuThuc_ = 7, viSao_ = bo_ly_do() == 1 ? 4 : bo_ly_do() == 2 ? 7 : 0;
inline int esp_deep_sleep_enable_gpio_wakeup(uint64_t mat, int muc) { matThuc_ = mat; mucThuc_ = muc; return 0; }
inline int esp_sleep_enable_ext0_wakeup(gpio_num_t p, int muc) { return esp_deep_sleep_enable_gpio_wakeup(1ULL << p, muc); }
inline int esp_sleep_enable_ext1_wakeup(uint64_t mat, int muc) { return esp_deep_sleep_enable_gpio_wakeup(mat, muc); }
[[noreturn]] inline void esp_deep_sleep_start() { bo_u_xong(0); bo_ngu_sau(thuc_, matThuc_, mucThuc_); abort(); }
[[noreturn]] inline void esp_deep_sleep(uint64_t us) { thuc_ = us / 1e6; esp_deep_sleep_start(); }
[[noreturn]] inline void esp_restart() { bo_u_xong(0); bo_bat_lai(); abort(); }
struct EspClass { void restart() { esp_restart(); } void deepSleep(uint64_t us) { esp_deep_sleep(us); } uint32_t getFreeHeap() { return 280000; } };
inline EspClass ESP;
inline std::string mang_(std::initializer_list<std::string> a) { std::string v, r(8192, 0); for (auto &s : a) { if (&s != a.begin()) v += '\\x1f'; v += s; } r.resize(bo_mang(v.data(), v.size(), r.data(), r.size())); return r; }
inline int esp_sleep_enable_timer_wakeup(uint64_t us) { thuc_ = us / 1e6; return 0; }
inline int esp_light_sleep_start() { bo_u_xong(0); viSao_ = bo_ngu_dien(1, thuc_) ? ESP_SLEEP_WAKEUP_GPIO : ESP_SLEEP_WAKEUP_TIMER; return 0; }
inline int esp_sleep_get_wakeup_cause() { return viSao_; }
#endif
void setup();
void loop();
`;
const HO = { uno: "AVR", bluepill: "STM32", s3: "ESP32", c3: "ESP32", c5: "ESP32" };
// Tên chân của từng bo và các hằng của nó
const chanBo = (ma, b) => `#include <cstdint>\n#define ARDUINO 10819\n#define ARDUINO_ARCH_${HO[ma]}\n`
  + b.chan.filter((t) => boMach.laIo(t) && /^(P|A)/.test(t)).map((t) => `static const uint8_t ${t} = ${b.so(t)};\n`).join("")
  + `static const uint8_t SDA = ${b.i2c[0]}, SCL = ${b.i2c[1]}, SCK = ${b.spi[0]}, MISO = ${b.spi[1]}, MOSI = ${b.spi[2]};\n`
  + (b.led ? `#define LED_BUILTIN ${b.so(b.led[0])}\n` : "");
// Các thư viện hay dùng, viết gọn trên những lệnh I2C, SPI, xung ở trên: cùng tên lớp và tên hàm với bản thật, chỉ có phần cơ bản
const thuVien = () => ({
  "Wire.h": `#pragma once
#include "Arduino.h"
struct TwoWire : Print {
  uint8_t gui_[128], nhan_[128]; int nGui_ = 0, nNhan_ = 0, doc_ = 0, dc_ = 0;
  bool begin(int sda = -1, int scl = -1, uint32_t f = 0) { bo_i_mo(sda, scl, f); return true; }
  void setClock(uint32_t f) { bo_i_toc_do(f); }
  void beginTransmission(int a) { dc_ = a; nGui_ = 0; }
  using Print::write;
  size_t write(uint8_t c) override { if (nGui_ >= 128) return 0; gui_[nGui_++] = c; return 1; }
  uint8_t endTransmission(bool dung = true) {
    int k = bo_i_bat(dc_ << 1);
    if (k == 2) return 4;
    if (k) { bo_i_dung(); return 2; }
    for (int i = 0; i < nGui_; i++) if (bo_i_ghi(gui_[i])) { bo_i_dung(); return 3; }
    if (dung) bo_i_dung();
    return 0;
  }
  uint8_t requestFrom(int a, int n, int dung = 1) {
    nNhan_ = doc_ = 0;
    int k = bo_i_bat(a << 1 | 1);
    if (k) { if (k == 1) bo_i_dung(); return 0; }
    for (n = n < 128 ? n : 128; nNhan_ < n; nNhan_++) nhan_[nNhan_] = bo_i_doc(nNhan_ < n - 1);
    if (dung) bo_i_dung();
    return n;
  }
  int available() { return nNhan_ - doc_; }
  int read() { return doc_ < nNhan_ ? nhan_[doc_++] : -1; }
  int peek() { return doc_ < nNhan_ ? nhan_[doc_] : -1; }
  void end() {}
};
inline TwoWire Wire;
`,
  "SPI.h": `#pragma once
#include "Arduino.h"
#define SPI_MODE0 0
#define SPI_MODE1 1
#define SPI_MODE2 2
#define SPI_MODE3 3
struct SPISettings { uint32_t f = 1000000; int thuTu = MSBFIRST, che = 0; SPISettings() {} SPISettings(uint32_t f, int t, int c) : f(f), thuTu(t), che(c) {} };
struct SPIClass {
  int ck_ = -1, vao_ = -1, ra_ = -1; SPISettings s_;
  void begin(int ck = -1, int vao = -1, int ra = -1, int = -1) { ck_ = ck; vao_ = vao; ra_ = ra; bo_s_mo(ck, vao, ra, s_.f, 0); }
  void beginTransaction(const SPISettings &s) { s_ = s; bo_s_mo(ck_, vao_, ra_, s.f, s.che); }
  void endTransaction() {}
  void end() {}
  uint8_t dao_(uint8_t v) { uint8_t r = 0; for (int i = 0; i < 8; i++) r |= (v >> i & 1) << (7 - i); return r; }
  uint8_t transfer(uint8_t v) { return s_.thuTu ? bo_s_gui(v) : dao_(bo_s_gui(dao_(v))); }
  uint16_t transfer16(uint16_t v) { uint16_t a = transfer(v >> 8); return a << 8 | transfer(v & 255); }
  void transfer(void *p, size_t n) { for (size_t i = 0; i < n; i++) ((uint8_t *)p)[i] = transfer(((uint8_t *)p)[i]); }
};
inline SPIClass SPI;
`,
  "Servo.h": `#pragma once
#include "Arduino.h"
struct Servo {
  int p_ = -1, us_ = 1500, a_ = 544, b_ = 2400;
  int attach(int p, int a = 544, int b = 2400) { p_ = p; a_ = a; b_ = b; writeMicroseconds(us_); return 1; }
  void detach() { bo_ghi(p_, 0); p_ = -1; }
  bool attached() { return p_ >= 0; }
  void writeMicroseconds(int us) { us_ = us; if (p_ >= 0) bo_servo(p_, us); }
  void write(int g) { g = constrain(g, 0, 180); writeMicroseconds(map(g, 0, 180, a_, b_)); }
  int read() { return map(us_, a_, b_, 0, 180); }
};
`,
  "LiquidCrystal_I2C.h": `#pragma once
#include "Wire.h"
struct LiquidCrystal_I2C : Print {
  int dc_, den_ = 8, hien_ = 4;
  LiquidCrystal_I2C(int dc, int, int) : dc_(dc) {}
  void nua_(int v) {
    Wire.beginTransmission(dc_); Wire.write((uint8_t)(v | den_ | 4)); Wire.write((uint8_t)(v | den_)); Wire.endTransmission();
  }
  void gui_(int v, int rs) { nua_((v & 0xF0) | rs); nua_((v << 4 & 0xF0) | rs); }
  void init() { Wire.begin(); delay(50); for (int i = 0; i < 3; i++) { nua_(0x30); delay(5); } nua_(0x20); gui_(0x28, 0); gui_(0x0C, 0); clear(); gui_(0x06, 0); }
  void begin(int = 16, int = 2) { init(); }
  void clear() { gui_(1, 0); delay(2); }
  void home() { gui_(2, 0); delay(2); }
  void setCursor(int c, int d) { gui_(0x80 | (c + (d ? 0x40 : 0)), 0); }
  void backlight() { den_ = 8; dau_(); }
  void noBacklight() { den_ = 0; dau_(); }
  void dau_() { Wire.beginTransmission(dc_); Wire.write((uint8_t)den_); Wire.endTransmission(); }
  void display() { gui_(0x0C, 0); }
  void noDisplay() { gui_(0x08, 0); }
  void createChar(int k, const uint8_t *m) { gui_(0x40 | (k & 7) << 3, 0); for (int i = 0; i < 8; i++) gui_(m[i], 1); gui_(0x80, 0); }
  using Print::write;
  size_t write(uint8_t c) override { gui_(c, 1); return 1; }
};
`,
  "Adafruit_GFX.h": `#pragma once
#include "Arduino.h"
`,
  "Adafruit_SSD1306.h": `#pragma once
#include "Wire.h"
#define SSD1306_SWITCHCAPVCC 2
#define SSD1306_WHITE 1
#define SSD1306_BLACK 0
#define SSD1306_INVERSE 2
#define WHITE 1
#define BLACK 0
inline const char *FONT_ = "${linhKien.FONT}";
struct Adafruit_SSD1306 : Print {
  uint8_t o_[1024] = {}; int dc_ = 0x3C, x_ = 0, y_ = 0, co_ = 1, mau_ = 1;
  Adafruit_SSD1306(int = 128, int = 64, TwoWire * = &Wire, int = -1) {}
  void lenh_(std::initializer_list<int> ds) { Wire.beginTransmission(dc_); Wire.write((uint8_t)0); for (int v : ds) Wire.write((uint8_t)v); Wire.endTransmission(); }
  bool begin(int = 2, int dc = 0x3C) {
    dc_ = dc; Wire.begin(); Wire.setClock(400000);
    Wire.beginTransmission(dc_); if (Wire.endTransmission()) return false;
    lenh_({0xAE, 0xD5, 0x80, 0xA8, 63, 0xD3, 0, 0x40, 0x8D, 0x14, 0x20, 0, 0xA1, 0xC8, 0xDA, 0x12, 0x81, 0xCF, 0xD9, 0xF1, 0xDB, 0x40, 0xA4, 0xA6, 0xAF});
    return true;
  }
  void clearDisplay() { memset(o_, 0, 1024); }
  void invertDisplay(bool d) { lenh_({d ? 0xA7 : 0xA6}); }
  void display() {
    lenh_({0x21, 0, 127, 0x22, 0, 7});
    for (int i = 0; i < 1024; i += 64) { Wire.beginTransmission(dc_); Wire.write((uint8_t)0x40); for (int k = 0; k < 64; k++) Wire.write(o_[i + k]); Wire.endTransmission(); }
  }
  void drawPixel(int x, int y, int m) { if (x < 0 || y < 0 || x > 127 || y > 63) return; uint8_t &b = o_[x + y / 8 * 128], h = 1 << (y & 7); m == 1 ? b |= h : m ? b ^= h : b &= ~h; }
  void drawLine(int x0, int y0, int x1, int y1, int m) { int dx = abs(x1 - x0), dy = -abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, e = dx + dy; for (;;) { drawPixel(x0, y0, m); if (x0 == x1 && y0 == y1) break; int e2 = 2 * e; if (e2 >= dy) { e += dy; x0 += sx; } if (e2 <= dx) { e += dx; y0 += sy; } } }
  void drawFastHLine(int x, int y, int w, int m) { while (w-- > 0) drawPixel(x++, y, m); }
  void drawFastVLine(int x, int y, int h, int m) { while (h-- > 0) drawPixel(x, y++, m); }
  void drawRect(int x, int y, int w, int h, int m) { drawFastHLine(x, y, w, m); drawFastHLine(x, y + h - 1, w, m); drawFastVLine(x, y, h, m); drawFastVLine(x + w - 1, y, h, m); }
  void fillRect(int x, int y, int w, int h, int m) { while (h-- > 0) drawFastHLine(x, y++, w, m); }
  void drawCircle(int x, int y, int r, int m) { for (int a = 0; a <= r; a++) { int b = (int)(sqrt((double)(r * r - a * a)) + 0.5); for (int i : {-1, 1}) for (int j : {-1, 1}) { drawPixel(x + i * a, y + j * b, m); drawPixel(x + i * b, y + j * a, m); } } }
  void setCursor(int x, int y) { x_ = x; y_ = y; }
  void setTextSize(int c) { co_ = c; }
  void setTextColor(int m, int = 0) { mau_ = m; }
  using Print::write;
  size_t write(uint8_t c) override {
    if (c == 10) { x_ = 0; y_ += 8 * co_; return 1; }
    if (c < 32 || c > 126) return 1;
    if (x_ + 6 * co_ > 128) { x_ = 0; y_ += 8 * co_; }
    for (int i = 0; i < 5; i++) { int k = (c - 32) * 10 + i * 2; char h[3] = {FONT_[k], FONT_[k + 1], 0}; int b = strtol(h, 0, 16); for (int j = 0; j < 8; j++) if (b >> j & 1) fillRect(x_ + i * co_, y_ + j * co_, co_, co_, mau_); }
    x_ += 6 * co_;
    return 1;
  }
};
`,
  "DHT.h": `#pragma once
#include "Arduino.h"
#define DHT22 22
#define AM2302 22
struct DHT {
  int p_; double luc_ = -10; bool ok_ = false;
  DHT(int p, int) : p_(p) {}
  void begin() { bo_che(p_, 2); }
  bool read() { double t = bo_gio(); if (t - luc_ < 2) return ok_; luc_ = t; return ok_ = bo_dht(p_); }
  float readHumidity() { return read() ? (bo_dht_byte(0) << 8 | bo_dht_byte(1)) / 10.0f : NAN; }
  float readTemperature(bool f = false) { if (!read()) return NAN; int b = bo_dht_byte(2); float c = ((b & 127) << 8 | bo_dht_byte(3)) / (b & 128 ? -10.0f : 10.0f); return f ? c * 1.8f + 32 : c; }
};
`,
  "Adafruit_NeoPixel.h": `#pragma once
#include "Arduino.h"
#define NEO_GRB 0
#define NEO_KHZ800 0
struct Adafruit_NeoPixel {
  int n_, p_, sang_ = 256; uint32_t m_[256] = {};
  Adafruit_NeoPixel(int n, int p, int = 0) : n_(n < 256 ? n : 256), p_(p) {}
  void begin() { bo_ghi(p_, 0); bo_che(p_, 1); }
  static uint32_t Color(uint8_t r, uint8_t g, uint8_t b) { return (uint32_t)r << 16 | (uint32_t)g << 8 | b; }
  void setPixelColor(int i, uint32_t m) { if (i >= 0 && i < n_) m_[i] = m; }
  void setPixelColor(int i, int r, int g, int b) { setPixelColor(i, Color(r, g, b)); }
  void setBrightness(int b) { sang_ = b + 1; }
  void clear() { memset(m_, 0, sizeof m_); }
  void fill(uint32_t m = 0) { for (int i = 0; i < n_; i++) m_[i] = m; }
  int numPixels() { return n_; }
  void show() { for (int i = 0; i < n_; i++) for (int d : {8, 16, 0}) bo_ws_byte(p_, (m_[i] >> d & 255) * sang_ >> 8); bo_ws_xong(p_); }
};
`,
  "SoftwareSerial.h": `#pragma once
#include "Arduino.h"
inline int cong_mem_ = 10;
struct SoftwareSerial : Stream { SoftwareSerial(int rx, int tx) : Stream(cong_mem_++, rx, tx) {} bool listen() { return true; } };
`,
  "WiFi.h": `#pragma once
#include "Arduino.h"
#ifndef ARDUINO_ARCH_ESP32
#error "WiFi.h needs an ESP32 board"
#endif
struct IPAddress : String { using String::String; IPAddress() {} IPAddress(const String &s) : String(s) {} String toString() const { return *this; } };
enum wl_status_t { WL_IDLE_STATUS = 0, WL_NO_SSID_AVAIL = 1, WL_SCAN_COMPLETED = 2, WL_CONNECTED = 3, WL_CONNECT_FAILED = 4, WL_CONNECTION_LOST = 5, WL_DISCONNECTED = 6 };
enum wifi_mode_t { WIFI_OFF = 0, WIFI_STA = 1, WIFI_AP = 2, WIFI_AP_STA = 3 };
enum wifi_auth_mode_t { WIFI_AUTH_OPEN = 0, WIFI_AUTH_WEP = 1, WIFI_AUTH_WPA_PSK = 2, WIFI_AUTH_WPA2_PSK = 3 };
inline std::string truong_(const std::string &s, int k, char c = '\\x1f') { size_t a = 0; while (k-- > 0) { a = s.find(c, a); if (a == s.npos) return ""; a++; } size_t b = s.find(c, a); return s.substr(a, b == s.npos ? b : b - a); }
struct WiFiClass {
  std::string quet_;
  wl_status_t begin(const char *t, const char *m = "") { mang_({"noi", t, m ? m : ""}); return WL_DISCONNECTED; }
  wl_status_t status() { return (wl_status_t)atoi(mang_({"trang"}).c_str()); }
  bool isConnected() { return status() == WL_CONNECTED; }
  bool mode(wifi_mode_t m) { mang_({m == WIFI_OFF ? "tat" : "bat"}); return true; }
  bool disconnect(bool = false, bool = false) { mang_({"tat"}); return true; }
  void setSleep(bool) {} void setAutoReconnect(bool) {} void setHostname(const char *) {}
  IPAddress localIP() { return String(mang_({"ip"}).c_str()); }
  String SSID() { return mang_({"ten"}).c_str(); }
  int RSSI() { return atoi(mang_({"song"}).c_str()); }
  String macAddress() { return "02:FF:A0:00:00:01"; }
  int scanNetworks() { quet_ = mang_({"quet"}); return quet_.empty() ? 0 : 1 + std::count(quet_.begin(), quet_.end(), '\\x1f'); }
  String SSID(int i) { return truong_(truong_(quet_, i), 0, '\\x1e').c_str(); }
  int RSSI(int i) { return atoi(truong_(truong_(quet_, i), 1, '\\x1e').c_str()); }
  wifi_auth_mode_t encryptionType(int i) { return (wifi_auth_mode_t)atoi(truong_(truong_(quet_, i), 2, '\\x1e').c_str()); }
};
inline WiFiClass WiFi;
struct WiFiClient {};
`,
  "WiFiClientSecure.h": `#pragma once
#include "WiFi.h"
struct WiFiClientSecure : WiFiClient { void setInsecure() {} void setCACert(const char *) {} };
typedef WiFiClientSecure NetworkClientSecure;
`,
  "HTTPClient.h": `#pragma once
#include "WiFi.h"
#define HTTP_CODE_OK 200
#define HTTP_CODE_CREATED 201
struct HTTPClient {
  std::string url_, kq_;
  bool begin(String u) { url_ = u.c_str(); return true; }
  bool begin(WiFiClient &, String u) { return begin(u); }
  void addHeader(const String &, const String &) {} void setTimeout(int) {} void setConnectTimeout(int) {}
  int gui_(const char *c, const String &t) { std::string r = mang_({"http", c, url_, t.c_str()}); size_t k = r.find('\\x1f'); kq_ = k == r.npos ? "" : r.substr(k + 1); return atoi(r.c_str()); }
  int GET() { return gui_("GET", ""); }
  int POST(const String &t) { return gui_("POST", t); }
  int PUT(const String &t) { return gui_("PUT", t); }
  int sendRequest(const char *c, const String &t = "") { return gui_(c, t); }
  String getString() { return kq_.c_str(); }
  int getSize() { return kq_.size(); }
  static String errorToString(int m) { return m == -1 ? "connection refused" : m < 0 ? "error" : ""; }
  void end() {}
};
`,
  "PubSubClient.h": `#pragma once
#include "WiFi.h"
#include <functional>
struct PubSubClient {
  std::string may_; int tt_ = -1; std::function<void(char *, uint8_t *, unsigned)> ham_;
  PubSubClient() {} PubSubClient(WiFiClient &) {}
  PubSubClient &setServer(const char *m, uint16_t) { may_ = m; return *this; }
  PubSubClient &setCallback(std::function<void(char *, uint8_t *, unsigned)> h) { ham_ = h; return *this; }
  void setClient(WiFiClient &) {} bool setBufferSize(uint16_t) { return true; } void setKeepAlive(uint16_t) {}
  bool connect(const char *id, const char * = nullptr, const char * = nullptr) { tt_ = atoi(mang_({"mqtt", may_, id}).c_str()); return tt_ == 0; }
  bool connected() { return !mang_({"con"}).empty(); }
  int state() { return connected() ? 0 : tt_ == 0 ? -3 : tt_; }
  bool subscribe(const char *c, uint8_t = 0) { return !mang_({"nghe", c}).empty(); }
  bool publish(const char *c, const char *t, bool giu = false) { return !mang_({"gui", c, t, giu ? "1" : ""}).empty(); }
  bool loop() {
    if (!connected()) return false;
    std::string r = mang_({"lay"}); size_t k = r.find('\\x1f');
    if (k != r.npos && ham_) { std::string c = r.substr(0, k), t = r.substr(k + 1); ham_(c.data(), (uint8_t *)t.data(), t.size()); }
    return true;
  }
  void disconnect() { mang_({"roi"}); }
};
`,
  "LowPower.h": `#pragma once
#include "Arduino.h"
enum period_t { SLEEP_15MS, SLEEP_30MS, SLEEP_60MS, SLEEP_120MS, SLEEP_250MS, SLEEP_500MS, SLEEP_1S, SLEEP_2S, SLEEP_4S, SLEEP_8S, SLEEP_FOREVER };
enum adc_t { ADC_OFF, ADC_ON };
enum bod_t { BOD_OFF, BOD_ON };
struct LowPowerClass {
  void powerDown(period_t g, adc_t = ADC_OFF, bod_t = BOD_OFF) { static const double S[] = {0.016, 0.032, 0.064, 0.125, 0.25, 0.5, 1, 2, 4, 8, -1}; bo_u_xong(0); bo_ngu_dien(2, S[g]); }
};
inline LowPowerClass LowPower;
`,
  "STM32LowPower.h": `#pragma once
#include "Arduino.h"
struct STM32LowPower {
  void begin() {}
  void idle(uint32_t ms = 0) { bo_ngu_dien(1, ms ? ms / 1e3 : -1); }
  void sleep(uint32_t ms = 0) { idle(ms); }
  void deepSleep(uint32_t ms = 0) { bo_u_xong(0); bo_ngu_dien(2, ms ? ms / 1e3 : -1); }
};
inline STM32LowPower LowPower;
`,
});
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

class KhoiDongLai { constructor(giu) { this.giu = giu; } }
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
    nguSau: (g, mat, muc) => { bo.nguSau(g, mat, muc); throw new KhoiDongLai(true); }, batLai: () => { bo.batLai(); throw new KhoiDongLai(false); },
    mang: (p, n, ra, max) => { const kq = new TextEncoder().encode(bo.mang(new TextDecoder().decode(new Uint8Array(nho.buffer, p, n)))).subarray(0, max); new Uint8Array(nho.buffer).set(kq, ra); return kq.length; },
    in: (p, n) => bo.in(chu.decode(new Uint8Array(nho.buffer, p, n), { stream: true })),
    ngat: (n, kieu, ham) => bo.ngat(n, kieu, () => bang.get(ham)()),
    tat: (n, sau) => bo.hen("tone" + n, sau, 0, sau > 0 ? () => bo.ghi(n, 0) : null),
  };
  let rtc = null;
  for (;;) {                                         // ngủ sâu hay khởi động lại của ESP32: tạo lại chương trình từ đầu; ngủ sâu thì vùng RTC còn nguyên
    let xuat;
    try {
      xuat = new WebAssembly.Instance(mo, { bo: lenh ?? {}, wasi_snapshot_preview1: new Proxy(wasi, { get: (o, t) => o[t] ?? (() => 52) }) }).exports;
      nho = xuat.memory;
      bang = xuat.__indirect_function_table;
      if (rtc) new Uint8Array(nho.buffer).set(rtc, xuat.rtcDau());
      xuat._start();
    } catch (e) {
      if (e instanceof KhoiDongLai) { rtc = e.giu && xuat.rtcDau?.() ? new Uint8Array(nho.buffer).slice(xuat.rtcDau(), xuat.rtcCuoi()) : null; continue; }
      if (bo?.laHet(e)) return { ra, loi };
      if (!(e instanceof Thoat)) loi += e.message;
      else if (e.ma) loi += `exit code ${e.ma}`;
    }
    break;
  }
  return { ra, loi };
}

let nho = {};
onmessage = async ({ data: { ma, cacVao, nn, mach: yc } }) => {
  if (yc) {                                          // chương trình Arduino điều khiển mạch: yc.tep là các tệp máy giải mạch, nạp một lần
    for (const t of yc.tep) await import(t);
    const tenBo = yc.bo, khoa = tenBo + ma, { mo, loi } = khoa === nho.khoa ? nho.kq : await dich("ino", maIno(ma), { "Arduino.h": chanBo(tenBo, boMach.BO[tenBo]) + ARDUINO, ...thuVien() });
    if (mo) nho = { khoa, kq: { mo, loi } };             // chạy lại đúng mã cũ (vừa gõ thêm vào đầu cuối) thì khỏi biên dịch
    postMessage({ dich: true, loi });
    if (!mo) return;
    try { const kq = chay(mo, "", moMach(yc, (vet) => postMessage({ vet }))); postMessage({ xong: true, loi: kq.loi + (kq.loi && kq.ra) }); } catch (e) { postMessage({ xong: true, loi: e.message }); }
    return;
  }
  const { mo, loi } = await dich(nn, ma);
  postMessage({ dich: true, loi });
  if (mo) cacVao.forEach((vao, i) => postMessage({ i, ...chay(mo, vao) }));
};
