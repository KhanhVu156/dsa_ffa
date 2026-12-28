// Ô viết mã điều khiển bo ở khung dựng mạch: MicroPython hoặc Arduino C++, chạy trong worker cùng máy giải mạch, trả về vết để hình phát lại.
const maMach = (() => {
  const KHOA = "nhap-ma-mach-", GIAY = [[0.01, "10 ms"], [0.1, "100 ms"], [1, "1 s"], [2, "2 s"], [5, "5 s"], [10, "10 s"]], HAN = 60000;
  const MAU = {
    py: (c) => `from machine import Pin\nfrom time import sleep\n\nled = Pin(${c}, Pin.OUT)\n\nwhile True:\n    led.value(1)\n    print("LED on")\n    sleep(0.5)\n    led.value(0)\n    print("LED off")\n    sleep(0.5)\n`,
    ino: (c) => `const int LED = ${c};\n\nvoid setup() {\n    Serial.begin(115200);\n    pinMode(LED, OUTPUT);\n}\n\nvoid loop() {\n    digitalWrite(LED, HIGH);\n    Serial.println("LED on");\n    delay(500);\n    digitalWrite(LED, LOW);\n    Serial.println("LED off");\n    delay(500);\n}\n`,
  };
  const CHAN = { uno: "13", bluepill: "PC13", s3: "4", c3: "4", c5: "4" }, NGON = { py: "MicroPython", ino: "Arduino C++" };

  // urlWorker: {py, c}; tep: địa chỉ các tệp máy giải mạch cho worker; vanBan(), bo(): mạch và bo đang có trên lưới; xong(vet): giao kết quả
  function dung({ urlWorker, tep, vanBan, bo, link, xong, mau, nhap: nhapVao, go, xoaGo }) {
    const luaGiay = mau && !GIAY.some(([v]) => v === mau.giay) ? [...GIAY, [mau.giay, mach.gon(mau.giay, "s")]].sort((a, b) => a[0] - b[0]) : GIAY;
    const nhap = {};                                             // mạch nhúng trong bài học: bản nháp chỉ sống trong trang
    const doc = (k) => { if (mau) return nhap[k] ?? null; try { return localStorage.getItem(k); } catch { return null; } }, ghi = (k, v) => { if (mau) nhap[k] = v; else try { localStorage.setItem(k, v); } catch {} };
    const the = (ten, tt = {}, ...con) => { const e = Object.assign(document.createElement(ten), tt); e.append(...con); return e; };
    const nut = (chu, ham, lop = "btn-control") => { const b = the("button", { type: "button", className: lop, textContent: chu }); b.addEventListener("click", ham); return b; };
    const o = the("section", { className: "card dm-ma" });
    let nn = "", boCu, giay = 5, may = null, loaiMay = "", dungLai = null, dangChay = false;
    const oNgon = the("div", { className: "mach-chon" }), oGiay = the("div", { className: "mach-chon" });
    const nhomNut = (o_, ten, ds, hienTai, dat) => { o_.replaceChildren(the("span", { textContent: ten }), the("span", { className: "mach-o" }, ...ds.map(([v, s]) => { const b = nut(s, () => { const tu = o_.querySelector("[aria-pressed=true]")?.getBoundingClientRect(); dat(v); nhomNut(o_, ten, ds, hienTai, dat); const moi = o_.querySelector("[aria-pressed=true]"); if (tu && moi) truotO(moi, tu); moi?.focus(); }, ""); b.setAttribute("aria-pressed", v === hienTai()); return b; }))); };
    const nhanMa = the("label", { className: "label", htmlFor: "dm-ma", textContent: T("Mã của bạn", "Your code") });
    const oMa = the("textarea", { id: "dm-ma", className: "field", rows: 18, spellcheck: false, autocomplete: "off" });
    oMa.setAttribute("autocapitalize", "off");
    const khungMa = the("div", {}, oMa), tt = the("p", { className: "dm-tt" }), ra = the("pre", { className: "ma-khoi max-h-72 min-h-24", tabIndex: 0 }), loi = the("pre", { className: "ma-khoi dm-loi max-h-72", tabIndex: 0, hidden: true });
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
      if (!vet?.dien || vet.dien.length < 2) return;
      const D = boMach.BO[bo()].dien, tong = { chay: 0, nhe: 0, sau: 0 };
      vet.dien.forEach(([t, k], i) => { tong[k] += Math.max(0, (vet.dien[i + 1]?.[0] ?? vet.het) - t); });
      const tb = (tong.chay * D.chay + tong.nhe * D.nhe + tong.sau * D.sau) / vet.het, ngay = 1 / tb / 24, TEN = { chay: T("Chạy", "Active"), nhe: T("Ngủ nhẹ", "Light sleep"), sau: T("Ngủ sâu", "Deep sleep") };
      const b = the("table", { className: "tbl" });
      b.innerHTML = `<caption>${T("Điện tiêu thụ của riêng con chip", "Current used by the chip alone")}</caption><thead><tr>${[T("Chế độ", "Mode"), T("Thời gian", "Time"), T("Dòng điển hình", "Typical current")].map((s) => `<th>${s}</th>`).join("")}</tr></thead><tbody>${Object.entries(tong).filter(([, t]) => t > 0).map(([k, t]) => `<tr><td>${TEN[k]}</td><td class="font-mono">${mach.gon(t, "s")}</td><td class="font-mono">${mach.gon(D[k], "A")}</td></tr>`).join("")}</tbody>`;
      oDien.append(the("div", { className: "mach-bang dm-do mt-4" }, b), the("p", { className: "text-sm mt-2", textContent: T(`Trung bình ${mach.gon(tb, "A")}. Pin 1000 mAh nuôi được chừng ${mach.gon(ngay, "")} ngày, chưa kể mạch ngoài, bộ ổn áp và pin tự xả.`, `Average ${mach.gon(tb, "A")}. A 1000 mAh battery lasts about ${mach.gon(ngay, "")} days, before external parts, the regulator and self-discharge.`) }));
    }
    const trong = the("p", { className: "dm-nhac", textContent: T("Đặt một bo (Arduino Uno, Blue Pill, ESP32-S3, C3 hoặc C5) lên lưới để viết mã điều khiển nó.", "Place a board (Arduino Uno, Blue Pill, ESP32-S3, C3 or C5) on the grid to write code for it.") });
    const than = the("div", { className: "dm-ma-than" },
      the("div", { className: "min-w-0" }, the("div", { className: "dm-hang" }, oNgon, oGiay), nhanMa, khungMa, the("div", { className: "dm-hang mt-3" }, nutChay, nutDung, nutBo)),
      the("div", { className: "min-w-0" }, tt, the("p", { className: "label", textContent: T("Serial in ra", "Serial output") }), ra, fGo, daGo, loi, oDien, the("p", { className: "dm-nho", textContent: T("Mã chạy trong trình duyệt và chỉ hiểu các lệnh cơ bản: đọc và ghi chân, PWM, ADC, ngắt, hẹn giờ, UART, I2C, SPI, ngủ. Có sẵn Wire, SPI, Servo, LiquidCrystal_I2C, Adafruit_SSD1306, DHT, Adafruit_NeoPixel, SoftwareSerial, LowPower và các mô-đun MicroPython tương ứng. Đồng hồ là đồng hồ của mạch: thời gian tính toán của chip không được tính, nên không dùng để đo tốc độ mã. Không chạy tệp .bin, .hex, FreeRTOS, HAL, Wi-Fi hay Bluetooth.", "The code runs in your browser and knows the basic commands only: pins, PWM, ADC, interrupts, timers, UART, I2C, SPI, sleep. Wire, SPI, Servo, LiquidCrystal_I2C, Adafruit_SSD1306, DHT, Adafruit_NeoPixel, SoftwareSerial, LowPower and the matching MicroPython modules are included. Time is circuit time: computation on the chip takes none, so do not benchmark code here. It does not run .bin or .hex files, FreeRTOS, HAL, Wi-Fi or Bluetooth.") })));
    o.append(the("h2", { textContent: T("Viết mã điều khiển bo", "Program the board") }), trong, than);
    const veMau = toMau.gan(oMa, () => (nn === "ino" ? "cpp" : "py"));
    phimSoan(oMa, () => nn);
    oMa.addEventListener("input", () => ghi(KHOA + bo() + nn, oMa.value));
    oMa.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!dangChay) chay(); } });
    function datNgon(moi, ma) { nn = moi; ghi(KHOA + "ngon", nn); oMa.value = ma ?? doc(KHOA + bo() + nn) ?? MAU[nn](CHAN[bo()]); if (ma !== undefined) ghi(KHOA + bo() + nn, ma); veMau(); }
    const veNgon = () => nhomNut(oNgon, T("Ngôn ngữ", "Language"), boMach.BO[bo()].ngon.map((k) => [k, NGON[k]]), () => nn, (v) => datNgon(v));
    const veGiay = () => nhomNut(oGiay, T("Chạy trong", "Run for"), luaGiay, () => giay, (v) => { giay = v; });
    function mo({ nn: n, ma, giay: g }) { giay = luaGiay.some(([v]) => v === g) ? g : giay; boCu = bo(); if (!boCu || !boMach.BO[boCu].ngon.includes(n)) return; trong.hidden = true; than.hidden = false; datNgon(n, ma); veNgon(); veGiay(); nutBo.hidden = true; tt.textContent = T("Bấm Chạy mã để xem chương trình điều khiển mạch.", "Press Run code to see the program drive the circuit."); ra.textContent = ""; loi.hidden = true; ghiGo(); ghiDien(null); }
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
      const can = nn === "ino" ? "c" : "py";
      if (may && loaiMay === can) return;
      tat(); loaiMay = can;
      const m = may = new Worker(urlWorker[can], can === "c" ? { type: "module" } : {}), hong = () => new Error(T("Không tải được trình chạy mã. Kiểm tra mạng rồi thử lại.", "Could not load the code runner. Check your connection and try again."));
      await new Promise((ok, nem) => { dungLai = () => nem(new Error("")); m.onmessage = ({ data }) => (data.san ? ok() : nem(hong())); m.onerror = () => nem(hong()); });
    }
    async function chay(tu = 0) {
      if (!oMa.value.trim() || dangChay) return;
      const chu = vanBan(), ban = mach.doc(chu);
      dangChay = true; nutChay.disabled = true; nutDung.hidden = false; nutBo.hidden = true; ra.textContent = loi.textContent = ""; loi.hidden = true;
      const baoLoi = (s) => { loi.textContent = s; loi.hidden = !s; };
      tt.textContent = may && loaiMay === (nn === "ino" ? "c" : "py") ? T("Đang chạy…", "Running…") : T("Đang tải trình chạy mã, lần đầu mất vài giây…", "Loading the code runner, a few seconds the first time…");
      let vet = null, hen;
      try {
        if (!ban.pt.some((p) => p.loai === "GND")) throw new Error(T("Mạch cần một ký hiệu đất nối với chân GND của bo.", "The circuit needs a ground symbol wired to the board's GND."));
        await moMay();
        tt.textContent = nn === "ino" ? T("Đang biên dịch…", "Compiling…") : T("Đang chạy…", "Running…");
        await new Promise((ok, nem) => {
          const dat = (ms, s) => { clearTimeout(hen); hen = setTimeout(() => { tat(); if (vet) ok(); else nem(new Error(s)); }, ms); };
          const lau = T("Chương trình chạy quá lâu. Vòng lặp vô hạn cần có lệnh chờ hoặc lệnh đọc chân, vì đồng hồ của mạch chỉ đi khi mã gọi các lệnh đó.", "The program ran too long. An endless loop needs a delay or a pin read, because circuit time only moves when the code calls one.");
          dungLai = () => { tat(); nem(new Error("")); };
          may.onerror = () => { tat(); nem(new Error(T("Trình chạy mã bị dừng đột ngột.", "The code runner stopped unexpectedly."))); };
          may.onmessage = ({ data }) => {
            if (data.dich) { if (data.loi) baoLoi(data.loi); if (data.loi && /error:/.test(data.loi)) nem(new Error(T("Mã chưa biên dịch được.", "The code did not compile."))); else { tt.textContent = T("Đang chạy…", "Running…"); dat(HAN, lau); } }
            else if (data.vet) { vet = data.vet; dat(3000, ""); }                 // đã có kết quả: chờ chương trình thoát hẳn, không thoát thì tắt máy
            else if (data.xong) { if (data.loi) { baoLoi(data.loi); if (!vet) return nem(new Error(T("Chương trình dừng vì lỗi.", "The program stopped with an error."))); } ok(); }
          };
          dat(nn === "ino" ? 90000 : HAN, lau);
          may.postMessage({ ma: oMa.value, cacVao: [], mach: { chu, giay, tuKhong: true, en: document.documentElement.lang === "en", tep, bo: bo(), nhap: nhapVao } });
        });
        ra.textContent = vet.ra || T("(không in gì)", "(nothing printed)");
        ghiGo(); ghiDien(vet);
        const khung = mach.gon(giay / vet.t.length, "s");
        tt.textContent = vet.cat === "cham" ? T(`Mạch này tính quá lâu nên dừng ở ${mach.gon(vet.het, "s")}. Chọn thời gian chạy ngắn hơn hoặc giảm tần số PWM.`, `This circuit took too long and stopped at ${mach.gon(vet.het, "s")}. Choose a shorter run or a lower PWM frequency.`)
          : vet.cat === "chu" ? T("Chương trình in quá nhiều nên đã dừng.", "The program printed too much and was stopped.")
            : T(`Xong ${mach.gon(vet.het, "s")}. Hình bên trên đang phát lại; mỗi điểm trên đồ thị là trung bình của ${khung}.`, `Done: ${mach.gon(vet.het, "s")}. The drawing above is replaying it; each graph point averages ${khung}.`);
        if (vanBan() === chu) { xong(vet, typeof tu === "number" ? tu : 0); nutBo.hidden = false; }
      } catch (e) { tt.textContent = e.message || T("Đã dừng.", "Stopped."); }
      finally { clearTimeout(hen); dungLai = null; dangChay = false; nutChay.disabled = false; nutDung.hidden = true; }
    }
    const phanLink = () => (bo() ? `&c=${encodeURIComponent(nn + ":" + giay + ":" + oMa.value)}` : "");
    const dau = () => {                                         // mã đi kèm liên kết
      const c = (link || []).find((s) => s.startsWith("c="));
      try { const m = c && /^(py|ino):([\d.]+):([^]*)$/.exec(decodeURIComponent(c.slice(2)).slice(0, 20000)); if (m) mo({ nn: m[1], giay: +m[2], ma: m[3] }); } catch {}
    };
    trong.hidden = false; than.hidden = true;
    return { o, doiBo, mo, phanLink, dau, chay };
  }
  return { dung, MAU, CHAN };
})();
