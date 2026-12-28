// Ô viết mã điều khiển bo ở khung dựng mạch: MicroPython hoặc Arduino C++, chạy trong worker cùng máy giải mạch, trả về vết để hình phát lại.
const maMach = (() => {
  const KHOA = "nhap-ma-mach-", GIAY = [[0.01, "10 ms"], [0.1, "100 ms"], [1, "1 s"], [2, "2 s"], [5, "5 s"], [10, "10 s"]], HAN = 60000;
  const MAU = {
    py: (c) => `from machine import Pin\nfrom time import sleep\n\nled = Pin(${c}, Pin.OUT)\n\nwhile True:\n    led.value(1)\n    print("LED on")\n    sleep(0.5)\n    led.value(0)\n    print("LED off")\n    sleep(0.5)\n`,
    ino: (c) => `const int LED = ${c};\n\nvoid setup() {\n    Serial.begin(115200);\n    pinMode(LED, OUTPUT);\n}\n\nvoid loop() {\n    digitalWrite(LED, HIGH);\n    Serial.println("LED on");\n    delay(500);\n    digitalWrite(LED, LOW);\n    Serial.println("LED off");\n    delay(500);\n}\n`,
  };
  const CHAN = { uno: "13", bluepill: "PC13", s3: "4", c3: "4", c5: "4" }, NGON = { py: "MicroPython", ino: "Arduino C++" };

  // urlWorker: {py, c}; tep: địa chỉ các tệp máy giải mạch cho worker; vanBan(), bo(): mạch và bo đang có trên lưới; xong(vet): giao kết quả
  function dung({ urlWorker, tep, vanBan, bo, link, xong, mau }) {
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
    const nutChay = nut(T("Chạy mã", "Run code"), chay, "btn-control btn-primary px-8"), nutDung = nut(T("Dừng lại", "Stop"), () => dungLai?.()), nutBo = nut(T("Về chế độ chân đặt tay", "Back to manual pin modes"), () => { xong(null); nutBo.hidden = true; tt.textContent = ""; });
    nutDung.hidden = nutBo.hidden = true;
    const trong = the("p", { className: "dm-nhac", textContent: T("Đặt một bo (Arduino Uno, Blue Pill, ESP32-S3, C3 hoặc C5) lên lưới để viết mã điều khiển nó.", "Place a board (Arduino Uno, Blue Pill, ESP32-S3, C3 or C5) on the grid to write code for it.") });
    const than = the("div", { className: "dm-ma-than" },
      the("div", { className: "min-w-0" }, the("div", { className: "dm-hang" }, oNgon, oGiay), nhanMa, khungMa, the("div", { className: "dm-hang mt-3" }, nutChay, nutDung, nutBo)),
      the("div", { className: "min-w-0" }, tt, the("p", { className: "label", textContent: T("Serial in ra", "Serial output") }), ra, loi, the("p", { className: "dm-nho", textContent: T("Mã chạy trong trình duyệt và chỉ hiểu các lệnh cơ bản: đọc và ghi chân, PWM, ADC, ngắt, hẹn giờ, Serial. Không chạy tệp .bin, .hex, FreeRTOS, HAL, Wi-Fi hay Bluetooth.", "The code runs in your browser and knows the basic commands only: pins, PWM, ADC, interrupts, timers, Serial. It does not run .bin or .hex files, FreeRTOS, HAL, Wi-Fi or Bluetooth.") })));
    o.append(the("h2", { textContent: T("Viết mã điều khiển bo", "Program the board") }), trong, than);
    const veMau = toMau.gan(oMa, () => (nn === "ino" ? "cpp" : "py"));
    phimSoan(oMa, () => nn);
    oMa.addEventListener("input", () => ghi(KHOA + bo() + nn, oMa.value));
    oMa.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!dangChay) chay(); } });
    function datNgon(moi, ma) { nn = moi; ghi(KHOA + "ngon", nn); oMa.value = ma ?? doc(KHOA + bo() + nn) ?? MAU[nn](CHAN[bo()]); if (ma !== undefined) ghi(KHOA + bo() + nn, ma); veMau(); }
    const veNgon = () => nhomNut(oNgon, T("Ngôn ngữ", "Language"), boMach.BO[bo()].ngon.map((k) => [k, NGON[k]]), () => nn, (v) => datNgon(v));
    const veGiay = () => nhomNut(oGiay, T("Chạy trong", "Run for"), luaGiay, () => giay, (v) => { giay = v; });
    function mo({ nn: n, ma, giay: g }) { giay = luaGiay.some(([v]) => v === g) ? g : giay; boCu = bo(); if (!boCu || !boMach.BO[boCu].ngon.includes(n)) return; trong.hidden = true; than.hidden = false; datNgon(n, ma); veNgon(); veGiay(); nutBo.hidden = true; tt.textContent = T("Bấm Chạy mã để xem chương trình điều khiển mạch.", "Press Run code to see the program drive the circuit."); ra.textContent = ""; loi.hidden = true; }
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
    async function chay() {
      if (!oMa.value.trim()) return;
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
          may.postMessage({ ma: oMa.value, cacVao: [], mach: { chu, giay, tuKhong: true, en: document.documentElement.lang === "en", tep, bo: bo() } });
        });
        ra.textContent = vet.ra || T("(không in gì)", "(nothing printed)");
        const khung = mach.gon(giay / vet.t.length, "s");
        tt.textContent = vet.cat === "cham" ? T(`Mạch này tính quá lâu nên dừng ở ${mach.gon(vet.het, "s")}. Chọn thời gian chạy ngắn hơn hoặc giảm tần số PWM.`, `This circuit took too long and stopped at ${mach.gon(vet.het, "s")}. Choose a shorter run or a lower PWM frequency.`)
          : vet.cat === "chu" ? T("Chương trình in quá nhiều nên đã dừng.", "The program printed too much and was stopped.")
            : T(`Xong ${mach.gon(vet.het, "s")}. Hình bên trên đang phát lại; mỗi điểm trên đồ thị là trung bình của ${khung}.`, `Done: ${mach.gon(vet.het, "s")}. The drawing above is replaying it; each graph point averages ${khung}.`);
        if (vanBan() === chu) { xong(vet); nutBo.hidden = false; }
      } catch (e) { tt.textContent = e.message || T("Đã dừng.", "Stopped."); }
      finally { clearTimeout(hen); dungLai = null; dangChay = false; nutChay.disabled = false; nutDung.hidden = true; }
    }
    const phanLink = () => (bo() ? `&c=${encodeURIComponent(nn + ":" + giay + ":" + oMa.value)}` : "");
    const dau = () => {                                         // mã đi kèm liên kết
      const c = (link || []).find((s) => s.startsWith("c="));
      try { const m = c && /^(py|ino):([\d.]+):([^]*)$/.exec(decodeURIComponent(c.slice(2)).slice(0, 20000)); if (m) mo({ nn: m[1], giay: +m[2], ma: m[3] }); } catch {}
    };
    trong.hidden = false; than.hidden = true;
    return { o, doiBo, mo, phanLink, dau };
  }
  return { dung, MAU, CHAN };
})();
