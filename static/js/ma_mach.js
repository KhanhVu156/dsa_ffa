// Ô viết mã điều khiển bo ở khung dựng mạch: MicroPython, Arduino C++, Rust hoặc tệp firmware đã biên dịch, chạy trong worker cùng máy giải mạch, trả về vết để hình phát lại.
const maMach = (() => {
  const KHOA = "nhap-ma-mach-", GIAY = [[0.01, "10 ms"], [0.1, "100 ms"], [1, "1 s"], [2, "2 s"], [5, "5 s"], [10, "10 s"]], HAN = 60000;
  const MAU = {
    py: (c) => `from machine import Pin\nfrom time import sleep\n\nled = Pin(${c}, Pin.OUT)\n\nwhile True:\n    led.value(1)\n    print("LED on")\n    sleep(0.5)\n    led.value(0)\n    print("LED off")\n    sleep(0.5)\n`,
    rs: (c) => `use bo::prelude::*;\n\nfn main() -> ! {\n    let mut led = Output::new(${{ 13: "D13", 4: "GPIO4" }[c] ?? c}, Level::Low);\n    let mut delay = Delay::new();\n\n    loop {\n        led.set_high();\n        println!("LED on");\n        delay.delay_ms(500);\n        led.set_low();\n        println!("LED off");\n        delay.delay_ms(500);\n    }\n}\n`,
    ino: (c) => `const int LED = ${c};\n\nvoid setup() {\n    Serial.begin(115200);\n    pinMode(LED, OUTPUT);\n}\n\nvoid loop() {\n    digitalWrite(LED, HIGH);\n    Serial.println("LED on");\n    delay(500);\n    digitalWrite(LED, LOW);\n    Serial.println("LED off");\n    delay(500);\n}\n`,
  };
  const CHAN = { uno: "13", bluepill: "PC13", s3: "4", c3: "4", c5: "4" }, NGON = { py: "MicroPython", ino: "Arduino C++", rs: "Rust", fw: "Firmware" }, MAY = { py: "py", ino: "c", rs: "rs", fw: "fw" };
  // Firmware dựng sẵn ở static/firmware/: <tên>.hex cùng mã nguồn; dựng lại bằng firmware/dung.sh
  const FW = {
    uno: [["uno_arduino", "ino", T("Lõi Arduino chính thức: millis() và Serial", "Official Arduino core: millis() and Serial")], ["uno_thanh_ghi", "c", T("Thanh ghi ATmega328P: ngắt Timer1, ADC, USART", "ATmega328P registers: Timer1 interrupt, ADC, USART")]],
    bluepill: [["bp_thanh_ghi", "c", T("Thanh ghi STM32, không dùng thư viện", "STM32 registers, no library")], ["bp_hal", "c", T("HAL của ST: 72 MHz, ngắt nút, PWM, printf", "ST HAL: 72 MHz, button interrupt, PWM, printf")], ["bp_freertos", "c", T("FreeRTOS: hai tác vụ, hàng đợi, mutex", "FreeRTOS: two tasks, a queue, a mutex")], ["bp_do_toc_do", "c", T("Đo số chu kỳ bằng DWT", "Benchmark with the DWT counter")], ["bp_loi", "c", T("HardFault và watchdog", "HardFault and watchdog")], ["bp_rust", "rs", T("Rust: stm32f1xx-hal", "Rust: stm32f1xx-hal")], ["bp_rust_ngat", "rs", T("Rust: ngắt ngoài và critical_section", "Rust: external interrupt and critical_section")], ["bp_rtic", "rs", T("Rust với RTIC 2: tác vụ theo ngắt", "Rust with RTIC 2: interrupt-driven tasks")], ["bp_embassy", "rs", T("Rust bất đồng bộ: Embassy", "Async Rust: Embassy")]],
  };
  const GHI_CHU = {
    ma: T("Mã chạy trong trình duyệt và chỉ hiểu các lệnh cơ bản: đọc và ghi chân, PWM, ADC, ngắt, hẹn giờ, UART, I2C, SPI, ngủ. Có sẵn Wire, SPI, Servo, LiquidCrystal_I2C, Adafruit_SSD1306, DHT, Adafruit_NeoPixel, SoftwareSerial, LowPower và các mô-đun MicroPython tương ứng. Đồng hồ là đồng hồ của mạch: thời gian tính toán của chip không được tính, nên không dùng để đo tốc độ mã. Muốn chạy FreeRTOS, HAL hay đo số chu kỳ thật thì chọn Firmware (Uno và Blue Pill). Bo ESP32 có Wi-Fi ảo: mạng FFA-Lab (mật khẩu hocnhung123), máy chủ http://api.ffa.test (/time, /weather, /readings) và broker MQTT mqtt.ffa.test; không có gói tin nào ra Internet. Không có Bluetooth.", "The code runs in your browser and knows the basic commands only: pins, PWM, ADC, interrupts, timers, UART, I2C, SPI, sleep. Wire, SPI, Servo, LiquidCrystal_I2C, Adafruit_SSD1306, DHT, Adafruit_NeoPixel, SoftwareSerial, LowPower and the matching MicroPython modules are included. Time is circuit time: computation on the chip takes none, so do not benchmark code here. For FreeRTOS, HAL or real cycle counts choose Firmware (Uno and Blue Pill). ESP32 boards have virtual Wi-Fi: network FFA-Lab (password hocnhung123), server http://api.ffa.test (/time, /weather, /readings) and MQTT broker mqtt.ffa.test; no packet reaches the Internet. There is no Bluetooth."),
    fw: T("Trang chạy từng lệnh máy trong tệp, đúng như chip đọc từ flash, và đếm chu kỳ. ATmega328P do thư viện avr8js mô phỏng; Cortex-M3 và ngoại vi STM32F103 (GPIO, EXTI, TIM1–4, USART, I2C, SPI, ADC, DMA, SysTick, watchdog) do trang này tự viết. Số chu kỳ của Cortex-M3 là gần đúng: chip thật có thể lệch vài phần trăm vì bộ đệm nạp lệnh và tranh chấp bus. Trình duyệt không biên dịch được C hay Rust thành mã máy ARM và AVR: hãy biên dịch bằng Arduino IDE, PlatformIO, STM32CubeIDE hoặc cargo trên máy của bạn rồi mở tệp .hex, .elf hoặc .bin ở đây. Tệp không rời khỏi trình duyệt. Chưa có USB, CAN và RTC của STM32, và chưa chạy được firmware ESP32.", "The page executes every machine instruction in the file, as the chip reads it from flash, and counts cycles. The avr8js library emulates the ATmega328P; the Cortex-M3 and the STM32F103 peripherals (GPIO, EXTI, TIM1–4, USART, I2C, SPI, ADC, DMA, SysTick, watchdog) are this site's own code. Cortex-M3 cycle counts are close, not exact: a real chip can differ by a few percent because of prefetch and bus contention. A browser cannot compile C or Rust to ARM or AVR machine code: build with Arduino IDE, PlatformIO, STM32CubeIDE or cargo on your computer, then open the .hex, .elf or .bin file here. The file never leaves your browser. The STM32's USB, CAN and RTC are missing, and ESP32 firmware does not run yet."),
  };

  // urlWorker: {py, c, rs, fw, fwKem: các tệp đi kèm worker firmware, fwKho: thư mục firmware dựng sẵn}; tep: địa chỉ các tệp máy giải mạch cho worker; vanBan(), bo(): mạch và bo đang có trên lưới; xong(vet): giao kết quả
  function dung({ urlWorker, tep, vanBan, bo, link, xong, mau, nhap: nhapVao, go, xoaGo }) {
    const luaGiay = mau && !GIAY.some(([v]) => v === mau.giay) ? [...GIAY, [mau.giay, mach.gon(mau.giay, "s")]].sort((a, b) => a[0] - b[0]) : GIAY;
    const nhap = {};                                             // mạch nhúng trong bài học: bản nháp chỉ sống trong trang
    const doc = (k) => { if (mau) return nhap[k] ?? null; try { return localStorage.getItem(k); } catch { return null; } }, ghi = (k, v) => { if (mau) nhap[k] = v; else try { localStorage.setItem(k, v); } catch {} };
    const the = (ten, tt = {}, ...con) => { const e = Object.assign(document.createElement(ten), tt); e.append(...con); return e; };
    const nut = (chu, ham, lop = "btn-control") => { const b = the("button", { type: "button", className: lop, textContent: chu }); b.addEventListener("click", ham); return b; };
    const o = the("section", { className: "card dm-ma" });
    let nn = "", fw = null, boCu, giay = 5, may = null, loaiMay = "", dungLai = null, dangChay = false;
    const oNgon = the("div", { className: "mach-chon" }), oGiay = the("div", { className: "mach-chon" });
    const nhomNut = (o_, ten, ds, hienTai, dat) => { o_.replaceChildren(the("span", { textContent: ten }), the("span", { className: "mach-o" }, ...ds.map(([v, s]) => { const b = nut(s, () => { const tu = o_.querySelector("[aria-pressed=true]")?.getBoundingClientRect(); dat(v); nhomNut(o_, ten, ds, hienTai, dat); const moi = o_.querySelector("[aria-pressed=true]"); if (tu && moi) truotO(moi, tu); moi?.focus(); }, ""); b.setAttribute("aria-pressed", v === hienTai()); return b; }))); };
    const nhanMa = the("label", { className: "label", htmlFor: "dm-ma", textContent: T("Mã của bạn", "Your code") });
    const oMa = the("textarea", { id: "dm-ma", className: "field", rows: 18, spellcheck: false, autocomplete: "off" });
    oMa.setAttribute("autocapitalize", "off");
    const khungMa = the("div", {}, oMa), ghiChu = the("p", { className: "dm-nho" }), oFw = the("div", {}), hangFw = the("div", { className: "dm-fw", hidden: true }), tt = the("p", { className: "dm-tt" }), ra = the("pre", { className: "ma-khoi max-h-72 min-h-24", tabIndex: 0 }), loi = the("pre", { className: "ma-khoi dm-loi max-h-72", tabIndex: 0, hidden: true });
    tt.setAttribute("role", "status");
    const nutChay = nut(T("Chạy mã", "Run code"), () => chay(), "btn-control btn-primary px-8"), nutDung = nut(T("Dừng lại", "Stop"), () => dungLai?.()), nutBo = nut(T("Về chế độ chân đặt tay", "Back to manual pin modes"), () => { xong(null); nutBo.hidden = true; tt.textContent = ""; });
    nutDung.hidden = nutBo.hidden = true;
    // gõ vào Serial qua cổng USB của bo; mạch có thiết bị đầu cuối thì gõ ở đó, nó đi qua dây thật
    const oGo = the("input", { className: "field font-mono", autocomplete: "off", spellcheck: false, maxLength: 200, placeholder: T("Gõ để gửi vào Serial", "Type to send to Serial") }), daGo = the("p", { className: "dm-nho" }), oDien = the("div", {});
    oGo.setAttribute("aria-label", T("Chữ gửi vào Serial", "Text to send to Serial"));
    const fGo = the("form", { className: "md-hang mt-3" }, oGo, the("button", { className: "btn-control min-h-9 px-4 py-1.5", textContent: T("Gửi", "Send") }));
    fGo.addEventListener("submit", (e) => { e.preventDefault(); if (dangChay) return; const s = oGo.value + "\n"; oGo.value = ""; go("usb", s); });
    const ghiGo = () => { const ds = nhapVao.usb ?? []; daGo.replaceChildren(); if (ds.length) daGo.append(T("Đã gõ: ", "Typed: ") + ds.map(([t, s]) => `${JSON.stringify(s)} @ ${mach.gon(t, "s")}`).join(", ") + " ", nut(T("Xoá các lần gõ", "Clear typed text"), () => xoaGo("usb"), "underline")); };
    // Điện năng của riêng con chip theo thời gian chạy và ngủ
    function ghiDien(vet) {
      oDien.replaceChildren();
      if (vet?.mang?.length) oDien.append(the("p", { className: "label", textContent: T("Nhật ký mạng ảo", "Virtual network log") }), the("pre", { className: "ma-khoi max-h-72", tabIndex: 0, textContent: vet.mang.map(([t, c]) => `${t.toFixed(3)} s  ${c}`).join("\n") }));
      if (!vet?.dien || vet.dien.length < 2) return;
      const D = boMach.BO[bo()].dien, tong = { chay: 0, wifi: 0, nhe: 0, sau: 0 };
      vet.dien.forEach(([t, k], i) => { tong[k] += Math.max(0, (vet.dien[i + 1]?.[0] ?? vet.het) - t); });
      const tb = (tong.chay * D.chay + tong.wifi * (D.wifi ?? 0) + tong.nhe * D.nhe + tong.sau * D.sau) / vet.het, ngay = 1 / tb / 24, TEN = { chay: T("Chạy", "Active"), wifi: T("Bật Wi-Fi, đang thu", "Wi-Fi on, receiving"), nhe: T("Ngủ nhẹ", "Light sleep"), sau: T("Ngủ sâu", "Deep sleep") };
      const b = the("table", { className: "tbl" });
      b.innerHTML = `<caption>${T("Điện tiêu thụ của riêng con chip", "Current used by the chip alone")}</caption><thead><tr>${[T("Chế độ", "Mode"), T("Thời gian", "Time"), T("Dòng điển hình", "Typical current")].map((s) => `<th>${s}</th>`).join("")}</tr></thead><tbody>${Object.entries(tong).filter(([, t]) => t > 0).map(([k, t]) => `<tr><td>${TEN[k]}</td><td class="font-mono">${mach.gon(t, "s")}</td><td class="font-mono">${mach.gon(D[k], "A")}</td></tr>`).join("")}</tbody>`;
      oDien.append(the("div", { className: "mach-bang dm-do mt-4" }, b), the("p", { className: "text-sm mt-2", textContent: T(`Trung bình ${mach.gon(tb, "A")}. Pin 1000 mAh nuôi được chừng ${mach.gon(ngay, "")} ngày, chưa kể mạch ngoài, bộ ổn áp và pin tự xả.`, `Average ${mach.gon(tb, "A")}. A 1000 mAh battery lasts about ${mach.gon(ngay, "")} days, before external parts, the regulator and self-discharge.`) }));
    }
    const trong = the("p", { className: "dm-nhac", textContent: T("Đặt một bo (Arduino Uno, Blue Pill, ESP32-S3, C3 hoặc C5) lên lưới để viết mã điều khiển nó.", "Place a board (Arduino Uno, Blue Pill, ESP32-S3, C3 or C5) on the grid to write code for it.") });
    const than = the("div", { className: "dm-ma-than" },
      the("div", { className: "min-w-0" }, the("div", { className: "dm-hang" }, oNgon, oGiay), hangFw, nhanMa, khungMa, the("div", { className: "dm-hang mt-3" }, nutChay, nutDung, nutBo)),
      the("div", { className: "min-w-0" }, tt, the("p", { className: "label", textContent: T("Serial in ra", "Serial output") }), ra, fGo, daGo, loi, oFw, oDien, ghiChu));
    o.append(the("h2", { textContent: T("Viết mã điều khiển bo", "Program the board") }), trong, than);
    const veMau = toMau.gan(oMa, () => (nn === "fw" ? { rs: "rs", ino: "cpp" }[fw?.duoi] ?? "c" : nn === "ino" ? "cpp" : nn));
    phimSoan(oMa, () => nn);   // ô chỉ đọc khi xem mã nguồn của firmware
    oMa.addEventListener("input", () => nn !== "fw" && ghi(KHOA + bo() + nn, oMa.value));
    oMa.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!dangChay) chay(); } });
    function datNgon(moi, ma) {
      nn = moi; ghi(KHOA + "ngon", nn);
      const laFw = nn === "fw", k = KHOA + bo() + nn;
      hangFw.hidden = !laFw; oMa.readOnly = laFw; oFw.replaceChildren(); ghiChu.textContent = laFw ? GHI_CHU.fw : GHI_CHU.ma;
      if (laFw) { const ten = ma ?? doc(k), b = FW[bo()]; return void datFw((b.find(([t]) => t === ten) ?? b[0])[0]); }
      nhanMa.textContent = T("Mã của bạn", "Your code");
      oMa.value = ma ?? doc(k) ?? MAU[nn](CHAN[bo()]); if (ma !== undefined) ghi(k, ma); veMau();
    }
    // Firmware: chọn bản dựng sẵn (xem được mã nguồn) hoặc mở tệp trong máy
    let tepMinh = null;                                          // tệp người học vừa mở: {bo, ten, buf, co}
    const tepFw = the("input", { type: "file", accept: ".hex,.ihex,.elf,.axf,.bin,.out", className: "sr-only", id: "dm-fw-tep", tabIndex: -1 });
    tepFw.setAttribute("aria-label", T("Tệp firmware", "Firmware file"));
    const nutTep = nut(T("Mở tệp .hex, .elf, .bin", "Open a .hex, .elf or .bin file"), () => tepFw.click()), taiFw = the("a", { className: "underline", textContent: T("Tải tệp .hex", "Download the .hex file") });
    tepFw.addEventListener("change", async () => {
      const f = tepFw.files[0]; tepFw.value = "";
      if (!f) return;
      if (f.size > 8e6) { tt.textContent = T("Tệp quá lớn (tối đa 8 MB).", "The file is too large (8 MB at most)."); return; }
      const bo_ = bo(), buf = await f.arrayBuffer();
      if (bo() !== bo_ || nn !== "fw") return;
      tepMinh = { bo: bo_, ten: f.name, buf, co: f.size }; datFw("*");
    });
    function veFw(ten) {
      const chon = the("select", { className: "field", id: "dm-fw" }), cua = tepMinh?.bo === bo() ? [new Option(tepMinh.ten, "*")] : [];
      chon.replaceChildren(...cua, ...FW[bo()].map(([t, , s]) => new Option(s, t))); chon.value = ten;
      chon.addEventListener("change", () => datFw(chon.value));
      hangFw.replaceChildren(the("label", { className: "label", htmlFor: "dm-fw", textContent: "Firmware" }), chon, the("div", { className: "dm-hang mt-3" }, nutTep, tepFw, taiFw));
      if (chon.isConnected) globalThis.tuVeChon?.(chon);
    }
    async function datFw(ten) {
      const lai = hangFw.contains(document.activeElement);
      veFw(ten);
      if (lai) hangFw.querySelector("button")?.focus();
      taiFw.hidden = ten === "*";
      if (ten === "*") {
        fw = { ...tepMinh, duoi: "c" }; nhanMa.textContent = tepMinh.ten;
        oMa.value = T(`Tệp từ máy của bạn, ${(fw.co / 1024).toFixed(1)} KB. Bấm Chạy mã để nạp vào chip.`, `A file from your computer, ${(fw.co / 1024).toFixed(1)} KB. Press Run code to flash it.`); return veMau();
      }
      const [, duoi] = FW[bo()].find(([t]) => t === ten), moi = fw = { ten, duoi };
      ghi(KHOA + bo() + "fw", ten); taiFw.href = `${urlWorker.fwKho}${ten}.hex`; taiFw.download = `${ten}.hex`;
      nhanMa.textContent = T("Mã nguồn của firmware (chỉ đọc)", "Firmware source (read only)"); oMa.value = ""; veMau();
      try {
        const r = await fetch(`${urlWorker.fwKho}${ten}.${duoi}`);
        if (!r.ok) throw 0;
        const chu = await r.text();
        if (fw === moi && nn === "fw") { oMa.value = chu; oMa.scrollTop = 0; veMau(); }
      } catch { if (fw === moi) nhanMa.textContent = T("Không tải được mã nguồn. Kiểm tra mạng rồi chọn lại.", "Could not load the source. Check your connection and choose again."); }
    }
    function ghiFw(vet) {
      oFw.replaceChildren();
      const f = vet?.fw;
      if (!f) return;
      const so = (v) => Math.round(v).toLocaleString("en-US").replaceAll(",", T(".", ","));
      oFw.append(the("p", { className: "text-sm mt-3", textContent: T(`CPU đã chạy ${so(f.ck)} chu kỳ ở ${mach.gon(f.hz, "Hz")}; tệp chiếm ${so(f.co)} byte flash.${f.lai ? ` Chip khởi động lại ${f.lai} lần.` : ""}`, `The CPU ran ${so(f.ck)} cycles at ${mach.gon(f.hz, "Hz")}; the file takes ${so(f.co)} bytes of flash.${f.lai ? ` The chip was reset ${f.lai} time(s).` : ""}`) }));
      if (f.nhac.length) oFw.append(the("ul", { className: "dm-fw-nhac" }, ...f.nhac.map((s) => the("li", { textContent: s }))));
    }
    const veNgon = () => nhomNut(oNgon, T("Ngôn ngữ", "Language"), boMach.BO[bo()].ngon.map((k) => [k, NGON[k]]), () => nn, (v) => datNgon(v));
    const veGiay = () => nhomNut(oGiay, T("Chạy trong", "Run for"), luaGiay, () => giay, (v) => { giay = v; });
    function mo({ nn: n, ma, giay: g }) { giay = luaGiay.some(([v]) => v === g) ? g : giay; boCu = bo(); if (!boCu || !boMach.BO[boCu].ngon.includes(n)) return; trong.hidden = true; than.hidden = false; datNgon(n, ma); veNgon(); veGiay(); nutBo.hidden = true; tt.textContent = T("Bấm Chạy mã để xem chương trình điều khiển mạch.", "Press Run code to see the program drive the circuit."); ra.textContent = ""; loi.hidden = true; ghiGo(); ghiDien(null); ghiFw(null); }
    function doiBo() {
      const b = bo();
      if (nutBo.hidden === false && !dangChay) { nutBo.hidden = true; tt.textContent = T("Mạch vừa đổi, hãy chạy lại mã.", "The circuit changed. Run the code again."); }
      if (b === boCu) return;
      boCu = b; trong.hidden = !!b; than.hidden = !b;
      if (!b) return;
      const ds = boMach.BO[b].ngon, cu = doc(KHOA + "ngon");
      datNgon(ds.includes(cu) ? cu : ds[0]); veNgon(); veGiay();
    }
    const tat = () => { may?.terminate(); may = null; };
    async function moMay() {
      const can = MAY[nn];
      if (may && loaiMay === can) return;
      tat(); loaiMay = can;
      const m = may = new Worker(urlWorker[can], can === "c" ? { type: "module" } : {}), hong = () => new Error(T("Không tải được trình chạy mã. Kiểm tra mạng rồi thử lại.", "Could not load the code runner. Check your connection and try again."));
      await new Promise((ok, nem) => { dungLai = () => nem(new Error("")); m.onmessage = ({ data }) => (data.san ? ok() : nem(hong())); m.onerror = () => nem(hong()); });
    }
    async function chay(tu = 0) {
      if (dangChay || !(nn === "fw" ? fw : oMa.value.trim())) return;
      const chu = vanBan(), ban = mach.doc(chu);
      dangChay = true; oFw.replaceChildren(); nutChay.disabled = true; nutDung.hidden = false; nutBo.hidden = true; ra.textContent = loi.textContent = ""; loi.hidden = true;
      const baoLoi = (s) => { loi.textContent = s; loi.hidden = !s; };
      tt.textContent = may && loaiMay === MAY[nn] ? T("Đang chạy…", "Running…") : T("Đang tải trình chạy mã, lần đầu mất vài giây…", "Loading the code runner, a few seconds the first time…");
      let vet = null, hen;
      try {
        if (!ban.pt.some((p) => p.loai === "GND")) throw new Error(T("Mạch cần một ký hiệu đất nối với chân GND của bo.", "The circuit needs a ground symbol wired to the board's GND."));
        const tepMay = nn !== "fw" ? null : fw.buf ?? await fetch(`${urlWorker.fwKho}${fw.ten}.hex`).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject())).catch(() => { throw new Error(T("Không tải được firmware. Kiểm tra mạng rồi thử lại.", "Could not load the firmware. Check your connection and try again.")); });
        await moMay();
        tt.textContent = nn === "rs" ? T("Đang gửi mã tới play.rust-lang.org để biên dịch…", "Sending the code to play.rust-lang.org to compile…") : nn === "ino" ? T("Đang biên dịch…", "Compiling…") : T("Đang chạy…", "Running…");
        await new Promise((ok, nem) => {
          const dat = (ms, s) => { clearTimeout(hen); hen = setTimeout(() => { tat(); if (vet) ok(); else nem(new Error(s)); }, ms); };
          const lau = T("Chương trình chạy quá lâu. Vòng lặp vô hạn cần có lệnh chờ hoặc lệnh đọc chân, vì đồng hồ của mạch chỉ đi khi mã gọi các lệnh đó.", "The program ran too long. An endless loop needs a delay or a pin read, because circuit time only moves when the code calls one.");
          dungLai = () => { tat(); nem(new Error("")); };
          may.onerror = () => { tat(); nem(new Error(T("Trình chạy mã bị dừng đột ngột.", "The code runner stopped unexpectedly."))); };
          may.onmessage = ({ data }) => {
            if (data.hong) { baoLoi(data.hong); return nem(new Error(T("Không dịch được qua Rust Playground. Kiểm tra mạng rồi thử lại.", "Could not compile on the Rust Playground. Check your connection and try again."))); }
            if (data.dich) { if (data.loi) baoLoi(data.loi); if (data.loi && /error[:[]/.test(data.loi)) nem(new Error(T("Mã chưa biên dịch được.", "The code did not compile."))); else { tt.textContent = T("Đang chạy…", "Running…"); dat(HAN, lau); } }
            else if (data.vet) { vet = data.vet; dat(3000, ""); }                 // đã có kết quả: chờ chương trình thoát hẳn, không thoát thì tắt máy
            else if (data.xong) { if (data.loi) { baoLoi(data.loi); if (!vet) return nem(new Error(T("Chương trình dừng vì lỗi.", "The program stopped with an error."))); } ok(); }
          };
          dat(nn === "py" ? HAN : 90000, lau);
          may.postMessage({ ma: oMa.value, cacVao: [], tep: tepMay, mach: { chu, giay, tuKhong: true, en: document.documentElement.lang === "en", tep: nn === "fw" ? [...tep, ...urlWorker.fwKem] : tep, bo: bo(), nhap: nhapVao } });
        });
        ra.textContent = vet.ra || T("(không in gì)", "(nothing printed)");
        ghiGo(); ghiDien(vet); ghiFw(vet);
        const khung = mach.gon(giay / vet.t.length, "s");
        tt.textContent = vet.cat === "cham" ? T(`Mạch này tính quá lâu nên dừng ở ${mach.gon(vet.het, "s")}. Chọn thời gian chạy ngắn hơn hoặc giảm tần số PWM.`, `This circuit took too long and stopped at ${mach.gon(vet.het, "s")}. Choose a shorter run or a lower PWM frequency.`)
          : vet.cat === "chu" ? T("Chương trình in quá nhiều nên đã dừng.", "The program printed too much and was stopped.")
            : T(`Xong ${mach.gon(vet.het, "s")}. Hình bên trên đang phát lại; mỗi điểm trên đồ thị là trung bình của ${khung}.`, `Done: ${mach.gon(vet.het, "s")}. The drawing above is replaying it; each graph point averages ${khung}.`);
        if (vanBan() === chu) { xong(vet, typeof tu === "number" ? tu : 0); nutBo.hidden = false; }
      } catch (e) { tt.textContent = e.message || T("Đã dừng.", "Stopped."); }
      finally { clearTimeout(hen); dungLai = null; dangChay = false; nutChay.disabled = false; nutDung.hidden = true; }
    }
    const phanLink = () => (bo() ? `&c=${encodeURIComponent(nn + ":" + giay + ":" + (nn === "fw" ? (fw.buf ? FW[bo()][0][0] : fw.ten) : oMa.value))}` : "");
    const dau = () => {                                         // mã đi kèm liên kết
      const c = (link || []).find((s) => s.startsWith("c="));
      try { const m = c && /^(py|ino|rs|fw):([\d.]+):([^]*)$/.exec(decodeURIComponent(c.slice(2)).slice(0, 20000)); if (m) mo({ nn: m[1], giay: +m[2], ma: m[3] }); } catch {}
    };
    trong.hidden = false; than.hidden = true;
    return { o, doiBo, mo, phanLink, dau, chay };
  }
  return { dung, MAU, CHAN };
})();
