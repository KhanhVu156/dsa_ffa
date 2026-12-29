// Dịch và chạy Rust của người học. Khác Python và C++, mã được gửi tới Rust Playground (play.rust-lang.org, do Dự án Rust vận hành) vì chưa có rustc bản web đủ tin cậy.
// Chấm bài: một lần gửi chạy mọi input, chương trình tự gọi lại chính nó cho từng input. Điều khiển mạch: Playground dịch ra WebAssembly dạng chữ, chạy ngay trong worker này.
const MAY_CHU = "https://play.rust-lang.org", WABT = "https://cdn.jsdelivr.net/npm/wabt@1.0.39/index.js", MAX_RA = 200_000;
postMessage({ san: true });

const chuoi = (s) => { let r = "#"; while (s.includes('"' + r)) r += "#"; return `r${r}"${s}"${r}`; };
// Nối vào cuối mã nên số dòng trong thông báo lỗi vẫn đúng. Hàm chạy trước main: tiến trình cha chạy lại chính tệp này cho từng input rồi in các kết quả, mỗi trường kèm độ dài
const KHUNG = (cacVao) => `
#[cfg(target_os = "linux")]
#[allow(warnings, clippy::all)]
mod __cham {
    use std::{env, io::{Read, Write}, process::{Command, Stdio}, thread, time::{Duration, Instant}};
    #[used]
    #[unsafe(link_section = ".init_array")]
    static CHAY: extern "C" fn() = chay;
    fn doc(mut o: impl Read + Send + 'static) -> thread::JoinHandle<Vec<u8>> {
        thread::spawn(move || { let mut b = Vec::new(); let _ = o.by_ref().take(${MAX_RA}).read_to_end(&mut b); b })
    }
    extern "C" fn chay() {
        if env::var_os("BAI_CON").is_some() { return; }
        let vao: [&str; ${cacVao.length}] = [${cacVao.map((v) => chuoi(v + "\n")).join(", ")}];
        let mut ra = std::io::stdout();
        for v in vao {
            let mut c = Command::new(env::current_exe().unwrap()).env("BAI_CON", "1").stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap();
            let (o, e, mut i) = (doc(c.stdout.take().unwrap()), doc(c.stderr.take().unwrap()), c.stdin.take().unwrap());
            thread::spawn(move || { let _ = i.write_all(v.as_bytes()); });
            let bat = Instant::now();
            let ma = loop {
                if let Some(s) = c.try_wait().unwrap() { break s.code().unwrap_or(-1); }
                if bat.elapsed() > Duration::from_secs(4) { let _ = c.kill(); let _ = c.wait(); break -2; }
                thread::sleep(Duration::from_millis(1));
            };
            let (o, e) = (o.join().unwrap(), e.join().unwrap());
            let _ = write!(ra, "{} {} {}\\n", ma, o.len(), e.len());
            let _ = ra.write_all(&o); let _ = ra.write_all(&e); let _ = ra.write_all(b"\\n");
            if ma == -2 { break; }          // hết giờ: các input sau cũng khó xong trong hạn của máy chủ
        }
        std::process::exit(0);
    }
}
`;

async function goi(duong, than) {
  let r;
  for (let lan = 0; ; lan++) {
    r = await fetch(MAY_CHU + duong, { method: "POST", headers: { "Content-Type": "application/json" }, credentials: "omit", referrerPolicy: "no-referrer", body: JSON.stringify({ channel: "stable", edition: "2024", tests: false, backtrace: false, ...than }) });
    if (r.status !== 429 && r.status < 500 || lan === 2) break;
    await new Promise((x) => setTimeout(x, 1500 * (lan + 1)));     // máy chủ đang bận
  }
  if (!r.ok) throw new Error(`play.rust-lang.org: HTTP ${r.status}`);
  return r.json();
}
// Bỏ các dòng của cargo và đường dẫn; giữ cảnh báo và lỗi của rustc
const sachLoi = (s) => s.replace(/^\s*(Compiling|Finished|Running|Blocking) .*\n?/gm, "").replaceAll("src/main.rs", "bai.rs").replace(/^(error: could not compile|warning: `playground`).*\n?/gm, "").trim();

function tachKetQua(chu) {
  const b = new TextEncoder().encode(chu), d = new TextDecoder(), ra = [];
  for (let i = 0; i < b.length;) {
    const h = b.indexOf(10, i), [ma, n, m] = d.decode(b.subarray(i, h)).split(" ").map(Number);
    if (!(n >= 0 && m >= 0)) break;
    const o = d.decode(b.subarray(h + 1, h + 1 + n)), e = d.decode(b.subarray(h + 1 + n, h + 1 + n + m)).replaceAll("src/main.rs", "bai.rs").replace(/\nnote: run with `RUST_BACKTRACE=1`.*\n?/, "").trim();
    ra.push({ ra: o, loi: ma === -2 ? "time limit: 4 s" : ma ? e || `exit code ${ma}` : "", canhBao: e });
    i = h + n + m + 2;
  }
  return ra;
}

// ---------- Điều khiển mạch ----------
// Mô-đun bo: tên và cách gọi theo esp-hal 1.x và embedded-hal 1.0, viết trên các hàm của chay_mach.js
const BO = (ten, b) => `
#[allow(warnings)]
pub mod bo {
    #[link(wasm_import_module = "bo")]
    unsafe extern "C" {
        fn che(n: i32, k: i32); fn ghi(n: i32, v: i32); fn doc(n: i32) -> i32; fn adc(n: i32) -> i32; fn adcVon(n: i32) -> f64;
        fn pwm(n: i32, f: f64, d: f64); fn ngu(s: f64); fn gio() -> f64;
        #[link_name = "in"] fn in_(p: *const u8, n: usize);
        fn ngat(n: i32, k: i32, f: extern "C" fn());
        fn uMo(id: i32, bd: i32, rx: i32, tx: i32); fn uGui(id: i32, v: i32); fn uCo(id: i32) -> i32; fn uDoc(id: i32) -> i32; fn uXong(id: i32);
        fn iMo(sda: i32, scl: i32, f: f64); fn iBat(v: i32) -> i32; fn iGhi(v: i32) -> i32; fn iDoc(a: i32) -> i32; fn iDung();
        fn sMo(k: i32, i: i32, o: i32, f: f64, c: i32); fn sGui(v: i32) -> i32;
        fn servo(n: i32, us: f64); fn xung(n: i32, v: i32, h: f64) -> f64; fn wsByte(n: i32, v: i32); fn wsXong(n: i32); fn dht(n: i32) -> i32; fn dhtByte(k: i32) -> i32;
        fn nguDien(c: i32, s: f64) -> i32;
    }
    #[unsafe(no_mangle)] pub extern "C" fn bo_dau() { std::panic::set_hook(Box::new(|e| write(&format!("{}\\n", e)))); }
    #[unsafe(no_mangle)] pub extern "C" fn bo_goi(f: extern "C" fn()) { f() }
    pub fn write(s: &str) { unsafe { in_(s.as_ptr(), s.len()) } }
    /// Các trait của embedded-hal 1.0 mà thư viện linh kiện dùng.
    pub mod embedded_hal {
        pub mod digital {
            pub trait ErrorType { type Error: core::fmt::Debug; }
            pub trait OutputPin: ErrorType { fn set_low(&mut self) -> Result<(), Self::Error>; fn set_high(&mut self) -> Result<(), Self::Error>; }
            pub trait StatefulOutputPin: OutputPin { fn is_set_high(&mut self) -> Result<bool, Self::Error>; fn is_set_low(&mut self) -> Result<bool, Self::Error>; fn toggle(&mut self) -> Result<(), Self::Error> { if self.is_set_low()? { self.set_high() } else { self.set_low() } } }
            pub trait InputPin: ErrorType { fn is_high(&mut self) -> Result<bool, Self::Error>; fn is_low(&mut self) -> Result<bool, Self::Error>; }
        }
        pub mod delay { pub trait DelayNs { fn delay_ns(&mut self, ns: u32); fn delay_us(&mut self, us: u32) { for _ in 0..us { self.delay_ns(1000) } } fn delay_ms(&mut self, ms: u32) { for _ in 0..ms { self.delay_us(1000) } } } }
        pub mod pwm { pub trait ErrorType { type Error: core::fmt::Debug; } pub trait SetDutyCycle: ErrorType { fn max_duty_cycle(&self) -> u16; fn set_duty_cycle(&mut self, duty: u16) -> Result<(), Self::Error>; fn set_duty_cycle_percent(&mut self, p: u8) -> Result<(), Self::Error> { let d = p as u32 * self.max_duty_cycle() as u32 / 100; self.set_duty_cycle(d as u16) } } }
        pub mod i2c { pub trait ErrorType { type Error: core::fmt::Debug; } pub trait I2c: ErrorType { fn write(&mut self, address: u8, bytes: &[u8]) -> Result<(), Self::Error>; fn read(&mut self, address: u8, buffer: &mut [u8]) -> Result<(), Self::Error>; fn write_read(&mut self, address: u8, bytes: &[u8], buffer: &mut [u8]) -> Result<(), Self::Error>; } }
        pub mod spi { pub trait ErrorType { type Error: core::fmt::Debug; } pub trait SpiBus: ErrorType { fn transfer_in_place(&mut self, words: &mut [u8]) -> Result<(), Self::Error>; fn write(&mut self, words: &[u8]) -> Result<(), Self::Error>; } }
    }
    use embedded_hal as eh;
    type Khong = core::convert::Infallible;
    /// Số chân như in trên bo ${ten}.
    pub trait Pin { fn number(self) -> i32; }
    impl Pin for i32 { fn number(self) -> i32 { self } }
    pub mod pins { ${b.chan.filter((t) => !["5V", "3V3", "GND"].includes(t)).map((t) => `pub const ${/^IO/.test(t) ? "GP" + t : t}: i32 = ${b.so(t)};`).join(" ")} }
    #[derive(Clone, Copy, PartialEq, Eq, Debug)] pub enum Level { Low, High }
    impl From<bool> for Level { fn from(b: bool) -> Self { if b { Level::High } else { Level::Low } } }
    #[derive(Clone, Copy, PartialEq, Eq, Debug)] pub enum Pull { None, Up, Down }
    #[derive(Clone, Copy, PartialEq, Eq, Debug)] pub enum Event { RisingEdge = 1, FallingEdge = 2, AnyEdge = 3 }
    pub struct Output { n: i32, v: bool }
    impl Output {
        pub fn new(pin: impl Pin, level: Level) -> Self { let n = pin.number(); let v = level == Level::High; unsafe { ghi(n, v as i32); che(n, 1); } Output { n, v } }
        pub fn new_open_drain(pin: impl Pin, level: Level) -> Self { let n = pin.number(); let v = level == Level::High; unsafe { ghi(n, v as i32); che(n, 4); } Output { n, v } }
        pub fn set_level(&mut self, l: Level) { self.v = l == Level::High; unsafe { ghi(self.n, self.v as i32) } }
        pub fn set_high(&mut self) { self.set_level(Level::High) }
        pub fn set_low(&mut self) { self.set_level(Level::Low) }
        pub fn toggle(&mut self) { self.set_level((!self.v).into()) }
        pub fn is_set_high(&self) -> bool { self.v }
        pub fn is_set_low(&self) -> bool { !self.v }
    }
    impl eh::digital::ErrorType for Output { type Error = Khong; }
    impl eh::digital::OutputPin for Output { fn set_low(&mut self) -> Result<(), Khong> { Output::set_low(self); Ok(()) } fn set_high(&mut self) -> Result<(), Khong> { Output::set_high(self); Ok(()) } }
    impl eh::digital::StatefulOutputPin for Output { fn is_set_high(&mut self) -> Result<bool, Khong> { Ok(self.v) } fn is_set_low(&mut self) -> Result<bool, Khong> { Ok(!self.v) } }
    pub struct Input { n: i32 }
    impl Input {
        pub fn new(pin: impl Pin, pull: Pull) -> Self { let n = pin.number(); unsafe { che(n, match pull { Pull::None => 0, Pull::Up => 2, Pull::Down => 3 }) } Input { n } }
        pub fn is_high(&self) -> bool { unsafe { doc(self.n) != 0 } }
        pub fn is_low(&self) -> bool { !self.is_high() }
        pub fn level(&self) -> Level { self.is_high().into() }
        /// Gọi f mỗi khi chân có cạnh đã chọn.
        pub fn listen(&mut self, e: Event, f: extern "C" fn()) { unsafe { ngat(self.n, e as i32, f) } }
        pub fn unlisten(&mut self) { extern "C" fn k() {} unsafe { ngat(self.n, 0, k) } }
        /// Chờ một xung ở mức đã cho, trả về số micro giây, None nếu quá hạn.
        pub fn pulse_us(&self, l: Level, timeout_us: u32) -> Option<u32> { let t = unsafe { xung(self.n, (l == Level::High) as i32, timeout_us as f64 * 1e-6) }; if t > 0.0 { Some((t * 1e6).round() as u32) } else { None } }
    }
    impl eh::digital::ErrorType for Input { type Error = Khong; }
    impl eh::digital::InputPin for Input { fn is_high(&mut self) -> Result<bool, Khong> { Ok(Input::is_high(self)) } fn is_low(&mut self) -> Result<bool, Khong> { Ok(Input::is_low(self)) } }
    pub struct Adc { n: i32 }
    impl Adc { pub fn new(pin: impl Pin) -> Self { Adc { n: pin.number() } } pub fn read(&mut self) -> u16 { unsafe { adc(self.n) as u16 } } pub const MAX: u16 = ${2 ** b.adc[0] - 1}; pub fn read_millivolts(&mut self) -> u32 { (self.read() as f64 / Self::MAX as f64 * unsafe { adcVon(self.n) } * 1000.0).round() as u32 } }
    pub struct Pwm { n: i32, f: f64 }
    impl Pwm { pub fn new(pin: impl Pin, freq_hz: u32) -> Self { let n = pin.number(); let f = freq_hz as f64; unsafe { che(n, 1); pwm(n, f, 0.0) } Pwm { n, f } } pub fn set_frequency(&mut self, hz: u32, percent: u8) { self.f = hz as f64; unsafe { pwm(self.n, self.f, percent as f64 / 100.0) } } }
    impl eh::pwm::ErrorType for Pwm { type Error = Khong; }
    impl eh::pwm::SetDutyCycle for Pwm { fn max_duty_cycle(&self) -> u16 { 10000 } fn set_duty_cycle(&mut self, d: u16) -> Result<(), Khong> { unsafe { pwm(self.n, self.f, d as f64 / 10000.0) } Ok(()) } }
    pub struct Servo { n: i32 }
    impl Servo { pub fn new(pin: impl Pin) -> Self { let n = pin.number(); unsafe { che(n, 1) } Servo { n } } pub fn set_angle(&mut self, deg: u8) { unsafe { servo(self.n, 500.0 + deg.min(180) as f64 * 2000.0 / 180.0) } } }
    #[derive(Clone, Copy, Default)] pub struct Delay;
    impl Delay { pub fn new() -> Self { Delay } }
    impl eh::delay::DelayNs for Delay { fn delay_ns(&mut self, t: u32) { unsafe { ngu(t as f64 * 1e-9) } } fn delay_us(&mut self, t: u32) { unsafe { ngu(t as f64 * 1e-6) } } fn delay_ms(&mut self, t: u32) { unsafe { ngu(t as f64 * 1e-3) } } }
    pub fn delay_ms(t: u32) { unsafe { ngu(t as f64 * 1e-3) } }
    pub fn delay_us(t: u32) { unsafe { ngu(t as f64 * 1e-6) } }
    pub fn micros() -> u64 { unsafe { (gio() * 1e6) as u64 } }
    pub fn millis() -> u64 { micros() / 1000 }
    pub fn light_sleep_ms(t: u32) { unsafe { nguDien(1, t as f64 * 1e-3); } }
    /// Ngủ nhẹ tới khi có ngắt.
    pub fn wait_for_interrupt() { unsafe { nguDien(1, -1.0); } }
    #[derive(Clone, Copy, PartialEq, Eq, Debug)] pub enum I2cError { AddressNack, DataNack, Bus }
    pub struct I2c;
    impl I2c {
        pub fn new(sda: impl Pin, scl: impl Pin, freq_hz: u32) -> Self { unsafe { iMo(sda.number(), scl.number(), freq_hz as f64) } I2c }
        fn bat(&mut self, a: u8, r: i32) -> Result<(), I2cError> { match unsafe { iBat((a as i32) << 1 | r) } { 0 => Ok(()), 1 => { unsafe { iDung() } Err(I2cError::AddressNack) } _ => Err(I2cError::Bus) } }
        fn ghi(&mut self, b: &[u8]) -> Result<(), I2cError> { for &x in b { if unsafe { iGhi(x as i32) } != 0 { unsafe { iDung() } return Err(I2cError::DataNack); } } Ok(()) }
    }
    impl eh::i2c::ErrorType for I2c { type Error = I2cError; }
    impl eh::i2c::I2c for I2c {
        fn write(&mut self, a: u8, b: &[u8]) -> Result<(), I2cError> { self.bat(a, 0)?; self.ghi(b)?; unsafe { iDung() } Ok(()) }
        fn read(&mut self, a: u8, b: &mut [u8]) -> Result<(), I2cError> { self.bat(a, 1)?; let n = b.len(); for (i, x) in b.iter_mut().enumerate() { *x = unsafe { iDoc((i + 1 < n) as i32) } as u8 } unsafe { iDung() } Ok(()) }
        fn write_read(&mut self, a: u8, w: &[u8], b: &mut [u8]) -> Result<(), I2cError> { self.bat(a, 0)?; self.ghi(w)?; eh::i2c::I2c::read(self, a, b) }
    }
    pub struct Spi;
    impl Spi { pub fn new(sck: impl Pin, miso: impl Pin, mosi: impl Pin, freq_hz: u32, mode: u8) -> Self { unsafe { sMo(sck.number(), miso.number(), mosi.number(), freq_hz as f64, mode as i32) } Spi } }
    impl eh::spi::ErrorType for Spi { type Error = Khong; }
    impl eh::spi::SpiBus for Spi { fn transfer_in_place(&mut self, w: &mut [u8]) -> Result<(), Khong> { for x in w { *x = unsafe { sGui(*x as i32) } as u8 } Ok(()) } fn write(&mut self, w: &[u8]) -> Result<(), Khong> { for &x in w { unsafe { sGui(x as i32); } } Ok(()) } }
    pub struct Uart { id: i32 }
    impl Uart {
        /// id 0 là cổng Serial của bo (dùng chân mặc định khi rx, tx là -1).
        pub fn new(id: u8, baud: u32, rx: i32, tx: i32) -> Self { let id = id as i32; unsafe { uMo(id, baud as i32, rx, tx) } Uart { id } }
        pub fn write(&mut self, b: &[u8]) { for &x in b { unsafe { uGui(self.id, x as i32) } } }
        pub fn read_ready(&self) -> bool { unsafe { uCo(self.id) > 0 } }
        pub fn read_byte(&mut self) -> Option<u8> { if self.read_ready() { Some(unsafe { uDoc(self.id) } as u8) } else { None } }
        pub fn flush(&mut self) { unsafe { uXong(self.id) } }
    }
    impl core::fmt::Write for Uart { fn write_str(&mut self, s: &str) -> core::fmt::Result { self.write(s.as_bytes()); Ok(()) } }
    /// Gửi màu ra dải WS2812: mỗi LED là [đỏ, lục, lam].
    pub fn ws2812_write(pin: impl Pin, leds: &[[u8; 3]]) { let n = pin.number(); unsafe { che(n, 1); for [r, g, b] in leds { for v in [g, r, b] { wsByte(n, *v as i32) } } wsXong(n) } }
    /// Đọc DHT22: (nhiệt độ °C, độ ẩm %).
    pub fn dht22_read(pin: impl Pin) -> Option<(f32, f32)> { unsafe { if dht(pin.number()) == 0 { return None; } let b: Vec<i32> = (0..4).map(|k| dhtByte(k)).collect(); let t = ((b[2] & 0x7F) << 8 | b[3]) as f32 / 10.0; Some((if b[2] & 0x80 != 0 { -t } else { t }, (b[0] << 8 | b[1]) as f32 / 10.0)) } }
    pub mod prelude { pub use super::{*, pins::*, embedded_hal::{delay::DelayNs, digital::{InputPin, OutputPin, StatefulOutputPin}, i2c::I2c as _, pwm::SetDutyCycle, spi::SpiBus}}; }
}
`;

// println! của std không in ra đâu cả trên wasm32: thay bằng bản in ra Serial. Chèn vào cùng dòng với lệnh đầu tiên nên số dòng không đổi
const IN = '#[allow(unused_macros)] macro_rules! println { () => { bo::write("\\n") }; ($($a:tt)*) => { bo::write(&(format!($($a)*) + "\\n")) }; } #[allow(unused_macros)] macro_rules! print { ($($a:tt)*) => { bo::write(&format!($($a)*)) }; } ';
const chenIn = (ma) => ma.replace(/^(?:\s*(?:#!\[[^\]]*\]|\/\/.*))*\s*/, (d) => d + IN);

async function thanhMay(wat) {
  if (!globalThis.WabtModule) importScripts(WABT);
  // wabt chưa đọc được tên dạng $"…": đổi thành $q0, $q1…, bỏ (@name …) (chuỗi thường được nhảy qua)
  const ten = new Map();
  wat = wat.replace(/\(@name "(?:[^"\\]|\\.)*"\)|\$?"(?:[^"\\]|\\.)*"/g, (s) => (s[0] === "(" ? "" : s[0] !== "$" ? s : ten.get(s) ?? (ten.set(s, "$q" + ten.size), ten.get(s))));
  const w = await WabtModule(), t = w.parseWat("bai.wat", wat, { annotations: true, bulk_memory: true, sign_extension: true, mutable_globals: true, sat_float_to_int: true, multi_value: true, reference_types: true, simd: true });
  try { return await WebAssembly.compile(t.toBinary({ write_debug_names: false }).buffer); } finally { t.destroy(); }
}
function chayMach(mo, bo) {
  const chu = new TextDecoder();
  let x, loi = "", cuoi = "";
  const nhap = { ...bo, in: (p, n) => bo.in(cuoi = chu.decode(new Uint8Array(x.memory.buffer, p, n)).replaceAll("src/main.rs", "bai.rs")), ngat: (n, k, f) => bo.ngat(n, k, () => x.bo_goi(f)) };
  try {
    x = new WebAssembly.Instance(mo, { bo: nhap }).exports;
    x.bo_dau();
    try { x.main(0, 0); } catch (e) {
      if (!(e instanceof WebAssembly.RuntimeError)) throw e;
      loi = /panicked/.test(cuoi) ? cuoi.trim() : e.message;       // panic: bo dừng chương trình, mạch vẫn chạy tiếp
    }
    bo.het();
  } catch (e) { if (!bo.laHet(e)) loi = e.message; }
  return loi;
}

let nho = {};
async function lam({ ma, cacVao, mach: yc }) {
  if (!yc) {
    const kq = await goi("/execute", { mode: "debug", crateType: "bin", code: ma + KHUNG(cacVao) });
    const ra = kq.stdout ? tachKetQua(kq.stdout) : [], loi = sachLoi(kq.stderr);
    if (!ra.length && !kq.success) return postMessage({ dich: true, loi: loi || kq.exitDetail || "error" });
    postMessage({ dich: true, loi: "" });
    cacVao.forEach((_, i) => postMessage({ i, ...(ra[i] ?? { ra: "", loi: kq.exitDetail || "time limit" }) }));
    return;
  }
  if (!globalThis.moMach) importScripts(...yc.tep);
  const khoa = yc.bo + ma;
  if (nho.khoa !== khoa) {
    const kq = await goi("/compile", { mode: "release", crateType: "bin", target: "wasm", assemblyFlavor: "att", demangleAssembly: "mangle", processAssembly: "raw", code: chenIn(ma) + BO(boMach.BO[yc.bo].ten, boMach.BO[yc.bo]) });
    const loi = sachLoi(kq.stderr);
    if (!kq.success) return postMessage({ dich: true, loi });
    nho = { khoa, loi, mo: await thanhMay(kq.code) };
  }
  postMessage({ dich: true, loi: nho.loi });
  const loi = chayMach(nho.mo, moMach(yc, (vet) => postMessage({ vet })));
  postMessage({ xong: true, loi });
}
if (typeof onmessage !== "undefined") onmessage = ({ data }) => lam(data).catch((e) => postMessage({ hong: String(e.message ?? e), dich: true, loi: `error: ${e.message ?? e}` }));
