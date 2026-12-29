// Năm bo vi điều khiển cho khung dựng mạch và các bài về vi điều khiển: tên chân, số liệu điện, và lời nhắc khi mạch làm hỏng chân.
// Số liệu lấy từ datasheet của hãng (ghi ở `nguon`); chân được mô hình bằng một nguồn áp nối tiếp điện trở. Tệp này không đụng tới DOM: worker và Node cũng nạp nó.
globalThis.boMach = (() => {
  const day = (tu, den) => Array.from({ length: Math.abs(den - tu) + 1 }, (_, i) => tu + (den > tu ? i : -i));
  const io = (...s) => s.map((n) => "IO" + n);
  // vdd: mức cao của chân; rh, rl: điện trở của chân khi ra 1, ra 0 (Ω); keo: điện trở kéo trong chip (Ω); vil, vih: ngưỡng chắc chắn đọc 0, đọc 1 (V)
  // vMin, vMax: điện áp được đặt vào chân; iNen, iMax: dòng nên giữ dưới và dòng không được vượt của một chân (A) [ra, vào]; tong: tổng dòng mọi chân
  // adc: [số bit, thang đo (V)]; dai: thang đo ứng với bốn mức suy hao ATTEN0–3 của ESP32
  const ESP = { vdd: 3.3, rh: 33, rl: 35, keo: 45e3, keoXuong: 1, vil: 0.825, vih: 2.475, vMin: -0.3, vMax: 3.6, iNen: [0.02, 0.02], iMax: [0.04, 0.028], tre: 1e-6, treAdc: 40e-6 };
  const BO = {
    uno: {
      ten: "Arduino Uno R3", chip: "ATmega328P", ngon: ["ino", "rs", "fw"],
      trai: ["5V", "3V3", "GND", "A0", "A1", "A2", "A3", "A4", "A5"], phai: day(13, 0).map((n) => "D" + n),
      so: (t) => (t[0] === "A" ? 14 : 0) + +t.slice(1),
      vdd: 5, rh: 45, rl: 40, keo: 35e3, keoXuong: 0, vil: 1.5, vih: 3, vMin: -0.5, vMax: 5.5, iNen: [0.02, 0.02], iMax: [0.04, 0.04], tong: 0.2,
      adc: [10, 5], coAdc: /^A/, coPwm: /^D(3|5|6|9|10|11)$/, tre: 4e-6, treAdc: 112e-6, led: ["D13", 1],
      nguon: "ATmega328P 7810D: 28.1, 28.2, 28.9",
    },
    bluepill: {
      ten: "Blue Pill", chip: "STM32F103C8T6", ngon: ["ino", "rs", "fw"],
      trai: ["PB12", "PB13", "PB14", "PB15", "PA8", "PA9", "PA10", "PA11", "PA12", "PA15", "PB3", "PB4", "PB5", "PB6", "PB7", "PB8", "PB9", "5V", "GND", "3V3"],
      phai: ["PB11", "PB10", "PB1", "PB0", ...day(7, 0).map((n) => "PA" + n), "PC15", "PC14", "PC13"],
      so: (t) => "ABC".indexOf(t[1]) * 16 + +t.slice(2),
      vdd: 3.3, rh: 50, rl: 50, keo: 40e3, keoXuong: 1, vil: 1.155, vih: 2.145, vMin: -0.3, vMax: 3.6, iNen: [0.02, 0.02], iMax: [0.025, 0.025], tong: 0.15,
      adc: [12, 3.3], coAdc: /^P(A[0-7]|B[01])$/, coPwm: /^P(A([0-367]|8|9|10|11)|B[016-9])$/, tre: 1e-6, treAdc: 20e-6, led: ["PC13", 0],
      chiu5V: /^P(A(8|9|1\d)|B([346-9]|1\d))$/, yeu: /^PC/, nguon: "ST DS5319 Rev 20: 5, 6, 7, 36, 37, 47",
    },
    s3: {
      ...ESP, ten: "ESP32-S3-DevKitC-1", chip: "ESP32-S3", ngon: ["py", "ino", "rs"],
      trai: ["3V3", ...io(4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14), "5V", "GND"], phai: io(43, 44, 1, 2, 42, 41, 40, 39, 38, 37, 36, 35, 0, 45, 48, 47, 21, 20, 19),
      so: (t) => +t.slice(2), tong: 1.5, adc: [12, 2.9], dai: [0.85, 1.1, 1.6, 2.9], coAdc: /^IO([1-9]|1\d|20)$/, coPwm: /^IO/,
      khoiDong: { IO0: ["cao", 1], IO45: ["thap", -1], IO46: ["", -1], IO3: ["", 0] }, usb: [19, 20], uart: [43, 44], nguon: "Espressif ESP32-S3 v2.2: 2-1, 2-8, 3-1, 3-3, 5-1, 5-4, 5-6",
    },
    c3: {
      ...ESP, ten: "ESP32-C3-DevKitM-1", chip: "ESP32-C3", ngon: ["py", "ino", "rs"],
      trai: ["3V3", ...io(2, 3, 0, 1, 10), "5V", "GND"], phai: io(21, 20, 9, 8, 7, 6, 5, 4, 18, 19),
      so: (t) => +t.slice(2), tong: 1, adc: [12, 2.5], dai: [0.75, 1.05, 1.3, 2.5], coAdc: /^IO[0-5]$/, coPwm: /^IO/,
      khoiDong: { IO9: ["cao", 1], IO8: ["", 0], IO2: ["", 0] }, usb: [18, 19], uart: [21, 20], nguon: "Espressif ESP32-C3 v2.5: 2-1, 2-6, 3-1, 3-3, 5-1, 5-4, 5-6",
    },
    c5: {
      ...ESP, ten: "ESP32-C5-DevKitC-1", chip: "ESP32-C5", ngon: ["py", "ino", "rs"],
      trai: ["3V3", ...io(2, 3, 0, 1, 6, 7, 8, 9, 10, 26, 25), "5V", "GND"], phai: io(11, 12, 24, 23, 27, 4, 5, 28, 14, 13),
      so: (t) => +t.slice(2), adc: [12, 3.3], dai: [1, 1.3, 1.9, 3.3], coAdc: /^IO[1-6]$/, coPwm: /^IO/,
      khoiDong: { IO28: ["cao", 1], IO27: ["", 1], IO26: ["", 0], IO25: ["", 0], IO7: ["", 0], IO2: ["", 0], IO3: ["", 0] }, usb: [13, 14], uart: [11, 12], nguon: "Espressif ESP32-C5 v1.5: 2-1, 2-7, 3-1, 3-3, 5-4, 5-6",
    },
  };
  const RONG = 8, R_NGUON = 0.1, R_RI = 1e8, I_USB = 0.5;     // bề ngang của bo trên lưới; điện trở của chân nguồn; điện trở rò của chân vào; dòng tối đa của cổng USB 2.0
  // Chân mặc định của Serial [TX, RX], I2C [SDA, SCL], SPI [SCK, MISO, MOSI] trong lõi Arduino của từng bo
  // dien: dòng điển hình của riêng con chip theo datasheet (A): chạy, ngủ nhẹ (giữ RAM, thức nhanh), ngủ sâu; ls: điện áp nuôi
  const THEM = {
    uno: { noiTiep: [1, 0], i2c: [18, 19], spi: [13, 12, 11], dien: { chay: 9.2e-3, nhe: 1.9e-3, sau: 66e-6, v: 5 } },
    bluepill: { noiTiep: [9, 10], i2c: [23, 22], spi: [5, 6, 7], dien: { chay: 36e-3, nhe: 14.4e-3, sau: 14e-6, v: 3.3 } },
    s3: { noiTiep: [43, 44], i2c: [8, 9], spi: [12, 13, 11], dien: { chay: 66.2e-3, wifi: 95e-3, nhe: 240e-6, sau: 7e-6, v: 3.3 } },
    c3: { noiTiep: [21, 20], i2c: [8, 9], spi: [4, 5, 6], dien: { chay: 28e-3, wifi: 84e-3, nhe: 130e-6, sau: 5e-6, v: 3.3 } },
    c5: { noiTiep: [11, 12], i2c: [0, 1], spi: [10, 9, 8], dien: { chay: 26e-3, wifi: 100e-3, nhe: 250e-6, sau: 12e-6, v: 3.3 } },
  };
  for (const [k, b] of Object.entries(BO)) {
    Object.assign(b, THEM[k]);
    b.chan = [...b.trai, ...b.phai]; b.gnd = b.chan.indexOf("GND");
    b.vt = [...b.trai.map((_, i) => [0, i]), ...b.phai.map((_, i) => [RONG, i])];
    b.nguonRa = { "5V": 5, "3V3": 3.3 };
  }
  const laIo = (t) => !["5V", "3V3", "GND"].includes(t);
  // Chế độ chân viết bằng chữ: 0, 1, pwm:<phần trăm>:<tần số>, vao, len (kéo lên), xuong (kéo xuống), adc
  const NGHI = { k: "vao", keo: 0, nghi: 1 };
  const tienTo = (s) => { const m = /^(\d+\.?\d*)([kM]?)$/.exec(s ?? ""); return m ? +m[1] * ({ k: 1e3, M: 1e6 }[m[2]] ?? 1) : NaN; };
  function che(s) {
    if (s === undefined) return NGHI;
    s = String(s);
    if (s === "0" || s === "1") return { k: "ra", v: +s };
    if (s === "vao" || s === "len" || s === "xuong") return { k: "vao", keo: { vao: 0, len: 1, xuong: -1 }[s] };
    if (s === "adc") return { k: "adc", keo: 0 };
    const [d, a, b] = s.split(":"), duty = tienTo(a) / 100, f = tienTo(b);
    return d === "pwm" && duty >= 0 && duty <= 1 && f > 0 && f <= 4e7 ? { k: "pwm", duty, f, t0: 0 } : null;
  }
  // Chế độ này có dùng được ở chân này không
  const hopChan = (b, t, s) => { const c = laIo(t) && b.chan.includes(t) && che(s); return !!c && !(c.k === "adc" && !b.coAdc.test(t)) && !(c.k === "pwm" && !b.coPwm.test(t)) && !(c.keo === -1 && !b.keoXuong); };
  const mucPwm = (c, t) => { const u = (t - c.t0) * c.f; return u - Math.floor(u) < c.duty; };
  // Chân TX: c.byte là hàng đợi [lúc bắt đầu, byte], mỗi khung 8N1 dài 10 bit. Rỗi thì ở mức 1
  const khungUart = (c, t) => { for (const [t0, b] of c.byte) { const u = (t - t0) * c.baud; if (u >= 0 && u < 10) return [t0, b, u]; } return null; };
  const mucUart = (c, t) => { const k = khungUart(c, t); if (!k) return 1; const n = Math.floor(k[2]); return n === 0 ? 0 : n > 8 ? 1 : k[1] >> (n - 1) & 1; };
  function canhUart(c, t) {
    t += 1e-12 + t * 1e-12;                       // cùng sai số với các nguồn khác trong mach.js: rộng hơn thì bỏ sót cạnh khi đồng hồ dừng ngay trước nó
    const k = khungUart(c, t);
    if (k) for (let n = Math.floor(k[2]) + 1, m = mucUart(c, t); n < 10; n++) if (mucUart(c, k[0] + (n + 0.5) / c.baud) !== m) return k[0] + n / c.baud;
    let som = Infinity;
    for (const [t0] of c.byte) if (t0 > t) som = Math.min(som, t0);
    return som;
  }
  // Chân thành [độ dẫn, điện áp] so với GND của bo, tại thời điểm t
  function nguon(b, i, c, t) {
    const ten = b.chan[i];
    if (ten in b.nguonRa) return [1 / R_NGUON, b.nguonRa[ten]];
    if (c.k === "ra" || c.k === "pwm" || c.k === "uart") { const cao = c.k === "ra" ? c.v : c.k === "uart" ? mucUart(c, t) : mucPwm(c, t); return c.ho && cao ? [1 / R_RI, b.vdd / 2] : cao ? [1 / b.rh, b.vdd] : [1 / b.rl, 0]; }
    // Chân vào thả nổi: dòng rò kéo về giữa thang nên nó rơi vào vùng không đọc chắc được, giống chân thật bắt nhiễu
    const g = 1 / R_RI, k = c.keo ? 1 / b.keo : 0;
    return [g + k, (g * b.vdd / 2 + (c.keo > 0 ? k * b.vdd : 0)) / (g + k)];
  }
  const maAdc = (b, v, thang = b.adc[1], bit = b.adc[0]) => Math.max(0, Math.min(2 ** bit - 1, Math.floor(v / thang * 2 ** bit)));

  // ---------- Theo dõi: gọi moi() cho từng thời điểm, đọc lại bằng loi() ----------
  const dungChan = (ban, p) => { const dem = new Map(); ban.pt.forEach((q) => q.loai !== "NUT" && q.loai !== "NOI" && q.nut.forEach((n) => dem.set(n, (dem.get(n) ?? 0) + 1))); return p.nut.map((n) => n < 0 || dem.get(n) > 1); };
  const soTheo = (p) => p.nut.map(() => ({ ra: 0, vao: 0, vMax: -Infinity, vMin: Infinity, xam: 0, che: {} }));
  function moi(p, so, V, dong) {                              // V(nút) là điện áp, dong[i] là dòng đi ra khỏi chân i
    const g = V(p.nut[p.bo.gnd]);
    let ra = 0, vao = 0;
    p.nut.forEach((n, i) => {
      const s = so[i], v = V(n) - g, c = p.ch[i];
      if (dong[i] > 0) { if (laIo(p.bo.chan[i])) ra += dong[i]; s.ra = Math.max(s.ra, dong[i]); } else { if (laIo(p.bo.chan[i])) vao -= dong[i]; s.vao = Math.max(s.vao, -dong[i]); }
      s.vMax = Math.max(s.vMax, v); s.vMin = Math.min(s.vMin, v);
      if (!c.nghi) s.che[c.k] = 1;
      if (c.keo) s.keo = 1;
      if (c.k === "vao" && !c.nghi && v > p.bo.vil && v < p.bo.vih) s.xam++;
    });
    so.ra = Math.max(so.ra ?? 0, ra); so.vao = Math.max(so.vao ?? 0, vao); so.n = (so.n ?? 0) + 1;
  }
  // Lời nhắc: [mức, câu]; mức 2 là có thể hỏng chip, mức 1 là chạy sai hoặc không chắc
  function loi(p, so, noi, T, gon) {
    const b = p.bo, ra = [], A = (i) => gon(i, "A"), V = (v) => gon(v, "V"), them = (m, vi, en) => ra.push([m, `${p.ten}: ${T(vi, en)}`]);
    if (!noi[b.gnd]) them(1, "chân GND của bo chưa nối vào mạch, nên các điện áp không có chung mốc 0 V.", "the board's GND pin is not wired, so the voltages share no common 0 V reference.");
    b.chan.forEach((t, i) => {
      const s = so[i];
      if (!noi[i] || i === b.gnd || !s.n && !so.n) return;
      if (t in b.nguonRa) { if (Math.max(s.ra, s.vao) > I_USB) them(2, `chân ${t} phải cấp ${A(Math.max(s.ra, s.vao))}, quá 500 mA của cổng USB 2.0. Có thể ${t} đang bị nối tắt.`, `pin ${t} has to supply ${A(Math.max(s.ra, s.vao))}, more than the 500 mA of a USB 2.0 port. ${t} may be shorted.`); return; }
      const yeu = b.yeu?.test(t), [m1, m2] = yeu ? [0.003, 0.003] : b.iMax, [n1, n2] = yeu ? [0.0005, 0.003] : b.iNen, ft = b.chiu5V?.test(t) && !s.keo, tran = ft ? 5.5 : b.vMax;
      if (s.vMax > tran + 1e-3) them(2, `${t} nhận ${V(s.vMax)}, quá mức ${V(tran)} mà chân này chịu được. Hạ bằng mạch chia áp.`, `${t} sees ${V(s.vMax)}, above the ${V(tran)} this pin accepts. Lower it with a divider.`);
      if (s.vMin < b.vMin - 1e-3) them(2, `${t} nhận ${V(s.vMin)}, thấp hơn mức ${V(b.vMin)} mà chân này chịu được.`, `${t} sees ${V(s.vMin)}, below the ${V(b.vMin)} this pin accepts.`);
      if (s.ra > m1 || s.vao > m2) them(2, `${t} ${s.ra > m1 ? "cấp ra" : "hút vào"} ${A(s.ra > m1 ? s.ra : s.vao)}, quá giới hạn ${A(s.ra > m1 ? m1 : m2)} của một chân. Tăng điện trở, hoặc cho chân điều khiển một transistor.`, `${t} ${s.ra > m1 ? "sources" : "sinks"} ${A(s.ra > m1 ? s.ra : s.vao)}, over the ${A(s.ra > m1 ? m1 : m2)} limit of one pin. Use a larger resistor, or let the pin drive a transistor.`);
      else if (s.ra > n1 || s.vao > n2) them(1, `${t} mang ${A(Math.max(s.ra, s.vao))}. ${yeu ? "Chân này chỉ nên hút dòng dưới 3 mA, không nên cấp dòng." : `Nên giữ dưới ${A(n1)} để điện áp ra còn đúng mức.`}`, `${t} carries ${A(Math.max(s.ra, s.vao))}. ${yeu ? "This pin should only sink less than 3 mA and should not source current." : `Keep it under ${A(n1)} so the output voltage stays valid.`}`);
      if (s.xam > so.n * 0.02) them(1, `${t} có lúc nằm giữa ${V(b.vil)} và ${V(b.vih)} nên đọc không chắc là 0 hay 1. Nếu chân đang thả nổi, thêm điện trở kéo lên hoặc kéo xuống.`, `${t} sits between ${V(b.vil)} and ${V(b.vih)} at times, so it may read 0 or 1. If the pin floats, add a pull-up or pull-down resistor.`);
      if (s.che.adc && s.vMax > (so.thang?.[i] ?? b.adc[1]) * 1.001 && s.vMax <= tran) them(1, `${t} nhận ${V(s.vMax)}, quá thang đo ${V(so.thang?.[i] ?? b.adc[1])} của ADC nên số đọc bị kẹt ở mức cao nhất.`, `${t} sees ${V(s.vMax)}, above the ${V(so.thang?.[i] ?? b.adc[1])} ADC range, so the reading sticks at its maximum.`);
    });
    if (b.tong && Math.max(so.ra, so.vao) > b.tong) them(2, `mọi chân cộng lại mang ${A(Math.max(so.ra, so.vao))}, quá giới hạn ${A(b.tong)} của cả chip.`, `all pins together carry ${A(Math.max(so.ra, so.vao))}, over the chip's ${A(b.tong)} limit.`);
    return ra;
  }
  // Lúc bật nguồn mọi chân còn là chân vào: chân khởi động của ESP32 có bị mạch ngoài kéo sai mức không. giai(p) trả về điện áp từng chân so với GND
  function khoiDong(p, noi, v, T, gon) {
    const b = p.bo, ra = [];
    for (const [t, [can]] of Object.entries(b.khoiDong ?? {})) {
      const i = b.chan.indexOf(t);
      if (!can || !noi[i] || (can === "cao" ? v[i] >= b.vih : v[i] <= b.vil)) continue;
      ra.push([1, `${p.ten}: ` + (t === "IO45" ? T(`lúc bật nguồn ${t} ở ${gon(v[i], "V")}. Chân này phải ở mức 0 khi khởi động, nếu không chip cấp 1,8 V cho bộ nhớ flash 3,3 V.`, `at power-up ${t} is at ${gon(v[i], "V")}. It must be low at boot, otherwise the chip feeds 1.8 V to the 3.3 V flash.`)
        : T(`lúc bật nguồn ${t} ở ${gon(v[i], "V")}. Chân này phải ở mức 1 khi khởi động, nếu không chip vào chế độ nạp và không chạy chương trình.`, `at power-up ${t} is at ${gon(v[i], "V")}. It must be high at boot, otherwise the chip enters download mode and does not run the program.`))]);
    }
    return ra;
  }
  // Chế độ của chân lúc bật nguồn: chân khởi động có điện trở kéo sẵn
  const lucBat = (b) => b.chan.map((t) => ({ k: "vao", keo: b.khoiDong?.[t]?.[1] ?? 0, nghi: 1 }));
  function luuY(b, t, T) {
    const n = +t.slice(2), ra = [];
    if (b.khoiDong?.[t]) ra.push(T("chân khởi động, đừng để mạch ngoài kéo sai mức lúc bật nguồn", "strapping pin: do not let the circuit force its level at power-up"));
    if (b.usb?.includes(n)) ra.push(T("dùng cho USB", "used by USB"));
    if (b.uart?.includes(n) || b === BO.uno && /^D[01]$/.test(t)) ra.push(T("dùng cho Serial", "used by Serial"));
    if (b === BO.s3 && n > 34 && n < 38) ra.push(T("bị bộ nhớ PSRAM 8 đường chiếm trên một số bản", "taken by octal PSRAM on some modules"));
    if (b === BO.c3 && n === 5) ra.push(T("thuộc ADC2, một số phiên bản chip không dùng được", "on ADC2, which does not work on some chip revisions"));
    if (b.yeu?.test(t)) ra.push(T("chỉ hút được 3 mA, không nên cấp dòng", "sinks 3 mA at most and should not source current"));
    if (b === BO.bluepill && laIo(t)) ra.push(b.chiu5V.test(t) ? T("chịu được 5 V khi không bật điện trở kéo", "accepts 5 V while its pull resistor is off") : T("không chịu được 5 V", "does not accept 5 V"));
    return ra;
  }
  return { BO, RONG, laIo, che, hopChan, mucPwm, canhUart, nguon, maAdc, dungChan, soTheo, moi, loi, khoiDong, lucBat, luuY };
})();
