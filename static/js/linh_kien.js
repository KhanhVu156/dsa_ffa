// Linh kiện số cho khung dựng mạch: màn hình, cảm biến, bộ nhớ, thanh ghi dịch, ô LUT của FPGA, thiết bị đầu cuối, máy hiện sóng.
// Mỗi linh kiện đọc điện áp thật ở chân và lái chân qua điện trở ra, theo giao thức trong datasheet. Không đụng tới DOM: worker và Node cũng nạp tệp này, sau bo_mach.js.
globalThis.linhKien = (() => {
  const Z = null, R_RA = 40, TAI = (mA) => mA / 1e3 / 5;       // điện trở ra của chân lái; tải nguồn: mA ở 5 V
  const quet = (a, b, ky, t) => { const u = ky > 0 ? (t / ky) % 1 : 0; return a + (b - a) * (u < 0.5 ? 2 * u : 2 - 2 * u); };
  const hex = (s) => parseInt(String(s).replace(/^x/, ""), 16);

  // ---------- Khung chung của một linh kiện đang chạy ----------
  // ra[i]: null là thả nổi, hoặc [độ dẫn, điện áp, chân tham chiếu]: tham chiếu "V" là chân nguồn, "G" là chân đất
  class May {
    constructor(p) {
      this.p = p; this.k = LK[p.d.kieu]; this.d = p.d; this.t = 0; this.luc = Infinity; this.doi = false; this.nhat = [];
      this.ra = this.k.chan.map(() => Z); this.muc = this.k.chan.map(() => -1); this.lich = []; this.dien = this.k.vcc < 0;
      this.xl = this.dien && this.k.tao?.(this, p.d) || {};     // linh kiện có chân nguồn chỉ khởi động khi có điện
    }
    lai(i, v) {                                               // v: 0, 1 hoặc null (nhả chân)
      const moi = v === null ? Z : v ? (this.k.vcc < 0 ? [1 / R_RA, this.d.vs ?? 3.3, "G"] : [1 / R_RA, 0, "V"]) : [1 / R_RA, 0, "G"], cu = this.ra[i];
      if (cu === moi || cu && moi && cu[1] === moi[1] && cu[2] === moi[2]) return;
      this.ra[i] = moi; this.doi = true;
    }
    ap(i, G, E) { this.ra[i] = [G, E, "G"]; this.doi = true; }
    hen(t, ham) { this.lich.push({ t, ham }); this.luc = Math.min(this.luc, t); }
    xoaHen() { this.lich = []; this.luc = Infinity; }
    ghi(s, t = this.t) { const c = this.nhat.at(-1); if (c && JSON.stringify(c[1]) === JSON.stringify(s)) return; if (c && c[0] === t) c[1] = s; else if (this.nhat.length < 4000) this.nhat.push([t, s]); }
    // Gọi sau mỗi lần giải mạch: tc là lúc mức điện áp vừa đổi (đầu bước tính), V(i) là điện áp chân i so với chân đất
    doc(tc, V) {
      this.V = V;
      const vcc = this.k.vcc < 0 ? this.d.vs ?? 3.3 : V(this.k.vcc);
      if (this.k.vcc >= 0) {
        const co = vcc > (this.dien ? 1.6 : 2);
        if (co !== this.dien) { this.dien = co; this.t = tc; this.ra.fill(Z); this.xoaHen(); if (!co) this.ghi(null); this.doi = true; if (co) { this.muc.fill(-1); this.xl = this.k.tao?.(this, this.d) ?? {}; } }
        if (!co) return;
      }
      const cao = this.d.vih ?? this.k.nguong?.[0] ?? vcc * 0.6, thap = this.d.vil ?? this.k.nguong?.[1] ?? vcc * 0.35;
      for (const i of this.k.vao) {
        const v = V(i), m = v >= cao ? 1 : v <= thap ? 0 : this.muc[i];
        if (m !== this.muc[i] && m >= 0) { const dau = this.muc[i] < 0; this.muc[i] = m; this.t = tc; this.xl.canh?.(i, m, tc, dau); }
      }
    }
    // Làm các việc đã hẹn tới lúc t
    chayHen(t) {
      while (this.luc <= t + 1e-12) {
        const j = this.lich.reduce((a, h, k) => (h.t < this.lich[a].t ? k : a), 0), [h] = this.lich.splice(j, 1);
        this.luc = this.lich.reduce((a, q) => Math.min(a, q.t), Infinity);
        this.t = h.t; h.ham(h.t);
      }
    }
  }

  // ---------- Giao thức dùng chung ----------
  // Thiết bị tớ I2C: so địa chỉ, trả ACK, nhận và gửi byte. x: {dc, bat(doc), nhan(byte), gui(), het()}; bat trả về false thì không đáp
  function toI2c(m, sda, scl, x) {
    let d = 1, c = 1, tt = "", dem = 0, b = 0, doc = 0, ra = 0, ack = 0;
    const keo = (v) => m.lai(sda, v ? null : 0);
    const gui = () => { ra = x.gui() & 255; keo(ra >> 7 & 1); };
    return (i, v) => {
      if (i === sda) {
        if (v === d) return;
        d = v;
        if (!c) return;
        if (!v) { tt = "dc"; dem = b = 0; keo(1); } else { if (tt && tt !== "dc") x.het?.(); tt = ""; keo(1); }
      } else if (i === scl && v !== c) {
        c = v;
        if (!tt) return;
        if (v) { if (tt !== "doc" && dem < 8) b = b << 1 | d; dem++; if (tt === "doc" && dem === 9) ack = !d; return; }
        if (tt !== "doc") {
          if (dem === 8) {
            let ok;
            if (tt === "dc") { doc = b & 1; ok = b >> 1 === x.dc && x.bat?.(doc) !== false; } else ok = x.nhan(b) !== false;
            if (ok) keo(0); else tt = "";
          } else if (dem === 9) { keo(1); dem = b = 0; if (tt === "dc") { tt = doc ? "doc" : "ghi"; if (doc) gui(); } }
        } else if (dem < 8) keo(ra >> (7 - dem) & 1); else if (dem === 8) keo(1); else { dem = 0; if (ack) gui(); else { tt = ""; keo(1); } }
      }
    };
  }
  // Bên nhận UART 8N1: chỉ cần thời điểm các cạnh. nhan(byte, loi khung, lúc bắt đầu)
  function nhanUart(m, i, baud, nhan) {
    const vet = [[-1, 1]];
    let ban = 0;
    const muc = (t) => { for (let k = vet.length; k--;) if (vet[k][0] <= t) return vet[k][1]; return 1; };
    const bat = (t0) => { ban = 1; m.hen(t0 + 9.6 / baud, () => {
      let b = 0;
      for (let k = 0; k < 8; k++) b |= muc(t0 + (k + 1.5) / baud) << k;
      const loi = !muc(t0 + 9.5 / baud);
      ban = 0; nhan(b, loi, t0);
      const ke = vet.find(([t, v]) => t > t0 + 9.5 / baud && !v);
      vet.splice(0, Math.max(0, vet.length - 24));
      if (ke) bat(ke[0]);
    }); };
    return (j, v, t, dau) => { if (j !== i) return; if (dau && v) return; vet.push([t, v]); if (!v && !ban) bat(t); };
  }
  // Bên gửi UART: xếp hàng các byte
  function guiUart(m, i, baud) {
    let ranh = 0;
    return (t, bytes) => { for (const b of bytes) { const t0 = Math.max(t, ranh); m.hen(t0, () => m.lai(i, 0)); for (let k = 0; k < 8; k++) m.hen(t0 + (k + 1) / baud, () => m.lai(i, b >> k & 1)); m.hen(t0 + 9 / baud, () => m.lai(i, 1)); ranh = t0 + 10 / baud; } };
  }
  const byteCua = (s) => [...new TextEncoder().encode(s)];

  // ---------- Danh mục ----------
  const hop = (trai, phai, rong, buoc = 1) => { const c = [...trai.map((t, i) => [t, 0, i * buoc]), ...phai.map((t, i) => [t, rong, i * buoc])].filter(([t]) => t); return { chan: c.map(([t]) => t), vt: c.map(([, x, y]) => [x, y]), rong, cao: Math.max(trai.length, phai.length) * buoc }; };
  const cong = (n, ham) => ({ ...hop(n === 1 ? ["A"] : ["A", "", "B"], n === 1 ? ["Y"] : ["", "Y"], 4), vao: n === 1 ? [0] : [0, 1], vcc: -1, gnd: -1,
    tao: (m) => { const y = n; const tinh = () => m.lai(y, ham(m.muc[0] > 0, m.muc[1] > 0) ? 1 : 0); tinh(); return { canh: tinh }; } });
  const I2C = ["GND", "VCC", "SDA", "SCL"], i2c = (rong, cao) => ({ ...hop(I2C, [], rong), cao, vcc: 1, gnd: 0, vao: [2, 3], keo: [[2, 4700], [3, 4700]] });
  const LK = {
    // Máy hiện sóng: bốn đầu dò 1 MΩ xuống đất chung của mạch
    osc: { ...hop(["CH1", "CH2", "CH3", "CH4"], [], 7), vcc: -1, gnd: -1, vao: [], dauDo: 1e6 },
    // Tai nghe UART gắn vào chân RX của bo, không có hình
    rx: { chan: ["RX", "GND"], vt: [], vcc: -1, gnd: 1, vao: [0], tao: (m, d) => ({ canh: nhanUart(m, 0, d.baud, d.nhan) }) },
    // Thiết bị đầu cuối: hiện các byte tới chân RXD, gửi chữ người dùng gõ ra chân TXD
    vt: { ...hop(["RXD", "TXD"], [], 7), cao: 3, vcc: -1, gnd: -1, vao: [0], nguong: [1.8, 0.9],
      tao: (m, d) => {
        const baud = d.baud ?? 9600, gui = guiUart(m, 1, baud);
        m.lai(1, 1);
        m.thu = [];
        for (const [t, s] of m.p.nhap ?? []) m.hen(t, () => gui(t, byteCua(s)));
        return { canh: nhanUart(m, 0, baud, (b, loi, t) => { if (m.thu.length < 20000) m.thu.push([t, b, +loi]); }) };
      } },
    // LCD 16×2 HD44780 sau mạch chuyển PCF8574: P0 RS, P1 RW, P2 E, P3 đèn nền, P4–P7 dữ liệu
    lcd: { ...i2c(13, 5), tai: 25,
      tao: (m, d) => {
        let cong8 = 0, bon = 0, nua = -1, dc = 0, bat = 0, den = 0, cg = 0;
        const o = new Uint8Array(128).fill(32), rieng = new Uint8Array(64);
        const hien = () => m.ghi({ a: bat ? [0, 64].map((g) => [...o.subarray(g, g + 16)]) : null, den, cg: [...rieng] });
        const lenh = (rs, b) => {
          if (rs) { if (cg >= 0 && cg < 64 && cgDang) { rieng[cg] = b & 31; cg = (cg + 1) & 63; } else { o[dc] = b; dc = (dc + 1) & 127; } }
          else if (b & 128) { dc = b & 127; cgDang = 0; } else if (b & 64) { cg = b & 63; cgDang = 1; } else if (b & 32) bon = !(b & 16); else if (b & 8) bat = b >> 2 & 1; else if (b === 2 || b === 3) { dc = 0; cgDang = 0; } else if (b === 1) { o.fill(32); dc = 0; cgDang = 0; }
          hien();
        };
        let cgDang = 0;
        const nhan = (b) => {
          if (cong8 & 4 && !(b & 4)) { const h = cong8 >> 4, rs = cong8 & 1; if (!bon) lenh(rs, h << 4); else if (nua < 0) nua = h; else { const v = nua << 4 | h; nua = -1; lenh(rs, v); } if (!bon) nua = -1; }
          if ((b >> 3 & 1) !== den) { den = b >> 3 & 1; cong8 = b; hien(); }
          cong8 = b;
        };
        hien();
        return { canh: toI2c(m, 2, 3, { dc: hex(d.dc ?? "x27"), nhan, gui: () => cong8 }) };
      } },
    // OLED 128×64 SSD1306
    oled: { ...i2c(12, 7), tai: 15,
      tao: (m, d) => {
        const o = new Uint8Array(1024);
        let dau = 1, loai = 0, bat = 0, dao = 0, che = 2, cot = 0, trang = 0, c0 = 0, c1 = 127, p0 = 0, p1 = 7, can = 0, ma = 0, ts = [], doi = 0;
        const THEM = { 0x20: 1, 0x21: 2, 0x22: 2, 0x81: 1, 0xa8: 1, 0xd3: 1, 0xd5: 1, 0xd9: 1, 0xda: 1, 0xdb: 1, 0x8d: 1 };
        const hien = () => m.ghi({ a: bat ? Array.from(o, (b) => (dao ? b ^ 255 : b).toString(16).padStart(2, "0")).join("") : null });
        const lenh = (b) => {
          if (can) { ts.push(b); if (--can) return; if (ma === 0x20) che = ts[0] & 3; if (ma === 0x21) [c0, c1, cot] = [ts[0] & 127, ts[1] & 127, ts[0] & 127]; if (ma === 0x22) [p0, p1, trang] = [ts[0] & 7, ts[1] & 7, ts[0] & 7]; return; }
          if (THEM[b]) { ma = b; can = THEM[b]; ts = []; return; }
          if (b < 16) cot = cot & 0x70 | b; else if (b < 32) cot = cot & 15 | (b & 7) << 4; else if (b >= 0xb0 && b < 0xb8) trang = b & 7; else if (b === 0xae || b === 0xaf) { bat = b & 1; doi = 1; } else if (b === 0xa6 || b === 0xa7) { dao = b & 1; doi = 1; }
        };
        const nhan = (b) => {
          if (dau) { loai = b >> 6 & 1; motByte = b >> 7; dau = 0; return; }
          if (!loai) lenh(b);
          else { o[trang * 128 + cot] = b; doi = 1; if (che === 1) { if (trang === p1) { trang = p0; cot = cot === c1 ? c0 : cot + 1; } else trang = trang + 1 & 7; } else if (cot === c1) { cot = c0; if (che === 0) trang = trang === p1 ? p0 : trang + 1 & 7; } else cot = cot + 1 & 127; }
          if (motByte) dau = 1;
        };
        let motByte = 0;
        return { canh: toI2c(m, 2, 3, { dc: hex(d.dc ?? "x3c"), bat: () => { dau = 1; }, nhan, gui: () => (bat ? 0 : 64), het: () => { if (doi) { doi = 0; hien(); } } }) };
      } },
    // Cảm biến gia tốc và con quay MPU-6050: nghiêng qua lại quanh trục X từ a1 tới a2 độ
    mpu: { ...i2c(7, 4), tai: 4,
      tao: (m, d) => {
        const r = new Uint8Array(128); r[0x75] = 0x68; r[0x6b] = 0x40;
        let con = 0, dau = 1;
        const goc = (t) => quet(d.a1 ?? 0, d.a2 ?? 0, d.ky ?? 0, t);
        const ghi16 = (a, v) => { v = Math.max(-32768, Math.min(32767, Math.round(v))); r[a] = v >> 8 & 255; r[a + 1] = v & 255; };
        const doMau = () => {
          if (r[0x6b] & 0x40) return;
          const g = goc(m.t) * Math.PI / 180, ga = 16384 >> (r[0x1c] >> 3 & 3), gy = 131 / 2 ** (r[0x1b] >> 3 & 3), w = (goc(m.t + 5e-4) - goc(Math.max(0, m.t - 5e-4))) / (m.t < 5e-4 ? m.t + 5e-4 : 1e-3);
          ghi16(0x3b, 0); ghi16(0x3d, Math.sin(g) * ga); ghi16(0x3f, Math.cos(g) * ga); ghi16(0x41, (25 - 36.53) * 340); ghi16(0x43, w * gy); ghi16(0x45, 0); ghi16(0x47, 0);
        };
        return { canh: toI2c(m, 2, 3, { dc: 0x68, bat: (doc) => { if (doc) doMau(); else dau = 1; }, nhan: (b) => { if (dau) { con = b & 127; dau = 0; } else { if (con !== 0x75) r[con] = b & 0x80 && con === 0x6b ? 0x40 : b; con = con + 1 & 127; } }, gui: () => { const v = r[con]; con = con + 1 & 127; return v; } }) };
      } },
    // EEPROM 24C02: 256 byte, trang 8 byte, mỗi lần ghi bận 5 ms và không đáp ACK
    eeprom: { ...i2c(6, 4), tai: 1,
      tao: (m) => {
        const o = new Uint8Array(256).fill(255);
        let con = 0, dau = 1, cho = [], ban = 0;
        const hien = () => m.ghi({ n: o.reduce((a, b) => a + (b !== 255), 0), a: [...o.subarray(0, 8)] });
        hien();
        return { canh: toI2c(m, 2, 3, { dc: 0x50, bat: (doc) => { if (m.t < ban) return false; if (!doc) { dau = 1; cho = []; } },
          nhan: (b) => { if (dau) { con = b; dau = 0; } else { cho.push([con, b]); con = con & 0xf8 | con + 1 & 7; } }, gui: () => { const v = o[con]; con = con + 1 & 255; return v; },
          het: () => { if (cho.length) { cho.forEach(([a, b]) => { o[a] = b; }); cho = []; ban = m.t + 5e-3; hien(); } } }) };
      } },
    // DAC 12 bit MCP4725: điện áp ra = mã / 4096 × VCC
    dac: { ...hop(I2C, ["VOUT"], 7), vcc: 1, gnd: 0, vao: [2, 3], keo: [[2, 4700], [3, 4700]], tai: 0.3,
      tao: (m, d) => {
        let b = [], ma = 2048;
        const dat = (v) => { ma = v & 4095; m.ra[4] = [1, ma / 4096, "V*"]; m.doi = true; m.ghi({ ma }); };
        dat(2048);
        return { canh: toI2c(m, 2, 3, { dc: hex(d.dc ?? "x60"), bat: () => { b = []; }, nhan: (v) => { b.push(v); const nhanh = !(b[0] & 0xc0); if (nhanh && b.length === 2) { dat((b[0] & 15) << 8 | b[1]); b = []; } else if (!nhanh && b.length === 3) { dat(b[1] << 4 | b[2] >> 4); b = []; } }, gui: () => ma >> 4 }) };
      } },
    // ADC 10 bit 4 kênh MCP3004, SPI chế độ 0
    adc: { ...hop(["CH0", "CH1", "CH2", "CH3", "VCC", "GND"], ["CLK", "DOUT", "DIN", "CS"], 7), vcc: 4, gnd: 5, vao: [6, 8, 9], tai: 0.5,
      tao: (m) => {
        let chon = 0, dem = -1, lenh = 0, ma = 0;
        return { canh: (i, v) => {
          if (i === 9) { chon = !v; dem = -1; lenh = 0; m.lai(7, null); return; }
          if (i !== 6 || !chon) return;
          if (v) {
            if (dem < 0) { if (m.muc[8]) dem = 0; } else if (dem < 4) { lenh = lenh << 1 | m.muc[8]; dem++; if (dem === 4) { const a = lenh & 3, u = lenh & 8 ? m.V(a) : m.V(a & 2 | a & 1) - m.V((a & 2) + (1 - (a & 1))); ma = Math.max(0, Math.min(1023, Math.floor(u / m.V(4) * 1024))); m.ghi({ kenh: a, ma }); } } else dem++;
          } else if (dem >= 4) { const k = dem - 4; if (k === 0) return; m.lai(7, k === 1 ? 0 : k <= 11 ? ma >> (11 - k) & 1 : 0); }
        } };
      } },
    // Thanh ghi dịch 74HC595
    hc595: { ...hop(["SER", "SRCLK", "RCLK", "OE", "SRCLR", "VCC", "GND", "QH2"], ["QA", "QB", "QC", "QD", "QE", "QF", "QG", "QH"], 7), vcc: 5, gnd: 6, vao: [2, 1, 4, 3, 0], tai: 0.1,
      tao: (m) => {
        let dich = 0, chot = 0;
        const xuat = () => { for (let k = 0; k < 8; k++) m.lai(8 + k, m.muc[3] === 1 ? null : chot >> k & 1); m.lai(7, dich >> 7 & 1); m.ghi({ q: chot }); };
        xuat();
        return { canh: (i, v, t, dau) => { if (dau && i !== 4 && i !== 3) return; if (i === 1 && v && m.muc[4] !== 0) dich = (dich << 1 | (m.muc[0] > 0)) & 255; if (i === 4 && !v) dich = 0; if (i === 2 && v) chot = dich; if (i) xuat(); } };
      } },
    // Servo: xung 0,5–2,5 ms ứng với 0–180°, quay 600° mỗi giây
    servo: { ...hop(["GND", "VCC", "PWM"], [], 6), cao: 4, vcc: 1, gnd: 0, vao: [2], tai: 10,
      tao: (m) => { let len = null, goc = 90, cu = 0; m.ghi({ goc }); return { canh: (i, v, t, dau) => { if (v) { if (!dau) len = t; else len = t; return; } if (len === null) return; const w = t - len; if (w < 4e-4 || w > 2.6e-3) return; const dich = Math.max(0, Math.min(180, (w - 5e-4) * 9e4)), toi = 600 * (t - cu); goc += Math.max(-toi, Math.min(toi, dich - goc)); cu = t; m.ghi({ goc: Math.round(goc * 2) / 2 }); } }; } },
    // Động cơ DC nam châm vĩnh cửu: điện trở nối tiếp sức phản điện động, k·ω; bỏ qua điện cảm. d.R (Ω), d.k (V·s/rad), quán tính cho hằng số thời gian cơ 80 ms
    dc: { ...hop(["+", "-"], [], 6, 4), cao: 5, vcc: -1, gnd: 1, vao: [],
      tao: (m, d) => {
        const R = d.R ?? 5, k = d.k ?? 0.01, J = k * k / R * 0.08, b = k * k / R * 0.05;
        let w = 0, i = 0;
        const dat = (t) => { m.ap(0, 1 / R, k * w); m.ghi({ rpm: Math.round(w * 30 / Math.PI), i }); m.hen(t + 1e-3, dat); };
        dat(0);
        return { chay: (dt, V) => { const e = Math.exp(-dt * (k * k / R + b) / J), u = V(0); i = (u - k * w) / R; const xa = k * u / R / (k * k / R + b); w = xa + (w - xa) * e; } };
      } },
    // LED 7 đoạn âm chung: tám LED có chung cực âm; điện trở hạn dòng do người dùng mắc ngoài
    led7: { ...hop(["A", "B", "C", "D", "E", "F", "G", "DP", "COM"], [], 6), vcc: -1, gnd: -1, vao: [], led: Array.from({ length: 8 }, (_, i) => [i, 8]) },
    // Đo khoảng cách siêu âm HC-SR04: TRIG cao ít nhất 10 µs, ECHO cao trong 2d/343 giây; vật đi từ a1 tới a2 cm rồi về
    sr04: { ...hop(["VCC", "TRIG", "ECHO", "GND"], [], 7), vcc: 0, gnd: 3, vao: [1], nguong: [2, 0.8], tai: 15,
      tao: (m, d) => { let len = null; m.lai(2, 0); return { canh: (i, v, t) => { if (v) { len = t; return; } if (len === null || t - len < 9.9e-6 || m.lich.length) return; const cm = quet(d.a1 ?? 50, d.a2 ?? d.a1 ?? 50, d.ky ?? 0, t); m.hen(t + 4.5e-4, () => m.lai(2, 1)); m.hen(t + 4.5e-4 + (cm > 400 || cm < 2 ? 0.038 : 2 * cm / 34300), () => { m.lai(2, 0); m.ghi({ cm: Math.round(cm * 10) / 10 }); }); len = null; } }; } },
    // Nhiệt độ, độ ẩm DHT22: giữ dây ở 0 ít nhất 1 ms rồi nhả, cảm biến gửi 40 bit
    dht: { ...hop(["VCC", "DATA", "GND"], [], 6), cao: 4, vcc: 0, gnd: 2, vao: [1], keo: [[1, 10000]], tai: 1.5,
      tao: (m, d) => { let xuong = null, ban = 0; return { canh: (i, v, t) => {
        if (t < ban) return;
        if (!v) { xuong = t; return; }
        if (xuong === null || t - xuong < 8e-4) return;
        const nd = Math.round((d.a1 ?? 25) * 10), am = Math.round((d.a2 ?? 60) * 10), b = [am >> 8, am & 255, (Math.abs(nd) >> 8) | (nd < 0 ? 128 : 0), Math.abs(nd) & 255];
        b.push(b.reduce((a, c) => a + c, 0) & 255);
        let u = t + 3e-5; const cho = (muc, s) => { m.hen(u, () => m.lai(1, muc ? null : 0)); u += s; };
        cho(0, 8e-5); cho(1, 8e-5);
        for (const x of b) for (let k = 7; k >= 0; k--) { cho(0, 5e-5); cho(1, x >> k & 1 ? 7e-5 : 2.6e-5); }
        cho(0, 5e-5); cho(1, 1e-5); ban = u; xuong = null;
      } }; } },
    // Encoder quay đều vg vòng mỗi giây, n xung mỗi vòng; A sớm hơn B một phần tư chu kỳ khi quay thuận
    enc: { ...hop(["VCC", "A", "B", "GND"], [], 6), vcc: 0, gnd: 3, vao: [], tai: 1,
      tao: (m, d) => { const f = Math.abs((d.vg ?? 1) * (d.n ?? 20)) * 4, A = [0, 1, 1, 0], B = [0, 0, 1, 1]; let k = 0; m.lai(1, 0); m.lai(2, 0); if (f > 0) { const moi = (t) => { k += (d.vg ?? 1) > 0 ? 1 : 3; m.lai(1, A[k & 3]); m.lai(2, B[k & 3]); m.ghi({ goc: Math.round(((d.vg ?? 1) * t * 360) % 360) }); m.hen(t + 1 / f, moi); }; m.hen(m.t + 1 / f, moi); } return {}; } },
    // Tám LED WS2812: mỗi bit 1,25 µs, xung cao dài là 1; nghỉ quá 50 µs thì hiện màu
    ws: { ...hop(["VCC", "DIN", "GND"], [], 13), cao: 3, vcc: 0, gnd: 2, vao: [1], tai: 8,
      tao: (m) => { let len = null, xuong = 0, bit = []; const hien = () => { const mau = []; for (let k = 0; k + 23 < bit.length && mau.length < 8; k += 24) { const b = [0, 8, 16].map((q) => bit.slice(k + q, k + q + 8).reduce((a, c) => a << 1 | c, 0)); mau.push([b[1], b[0], b[2]]); } if (mau.length) m.ghi({ mau }); bit = []; };
        return { canh: (i, v, t, dau) => { if (dau) return; if (v) { len = t; m.xoaHen(); return; } if (len === null) return; bit.push(+(t - len > 6e-7)); xuong = t; m.hen(xuong + 6e-5, hien); } }; } },
    // Mô-đun GPS: mỗi giây gửi một câu NMEA $GPRMC
    gps: { ...hop(["VCC", "TX", "GND"], [], 7), cao: 4, vcc: 0, gnd: 2, vao: [], tai: 30,
      tao: (m, d) => { const gui = guiUart(m, 1, d.baud ?? 9600); let giay = 0; m.lai(1, 1); const phat = (t) => { const s = String(giay).padStart(2, "0"), c = `GPRMC,0830${s},A,1048.${String(500 + giay * 3).padStart(4, "0")},N,10640.${String(1200 + giay * 5)},E,012.5,084.4,281226,,`, k = byteCua(c).reduce((a, b) => a ^ b, 0).toString(16).toUpperCase().padStart(2, "0"); gui(t, byteCua(`$${c}*${k}\r\n`)); m.ghi({ n: ++giay }); m.hen(t + 1, phat); }; m.hen(m.t + 0.1, phat); return {}; } },
    // Ô logic của FPGA: bảng tra 4 đầu vào (LUT4) và một flip-flop tuỳ chọn, như một logic cell của iCE40
    lut: { ...hop(["I0", "I1", "I2", "I3", "CLK"], ["O"], 7), vcc: -1, gnd: -1, vao: [4, 0, 1, 2, 3],
      tao: (m, d) => { const b = hex(d.lut ?? "x8000"), ff = +(d.ff ?? 0), tra = () => b >>> ((m.muc[0] > 0) | (m.muc[1] > 0) << 1 | (m.muc[2] > 0) << 2 | (m.muc[3] > 0) << 3) & 1; let q = 0; const xuat = () => { const v = ff ? q : tra(); m.lai(5, v); m.ghi({ v }); }; xuat();
        return { canh: (i, v, t, dau) => { if (ff && i === 4 && v && !dau) q = tra(); xuat(); } }; } },
    // Bộ đếm nhị phân 4 bit, xoá đồng bộ mức cao
    dem: { ...hop(["CLK", "RST"], ["Q0", "Q1", "Q2", "Q3"], 6), vcc: -1, gnd: -1, vao: [0, 1],
      tao: (m) => { let n = 0; const xuat = () => { for (let k = 0; k < 4; k++) m.lai(2 + k, n >> k & 1); m.ghi({ n }); }; xuat(); return { canh: (i, v, t, dau) => { if (i || !v || dau) return; n = m.muc[1] > 0 ? 0 : n + 1 & 15; xuat(); } }; } },
    dff: { ...hop(["D", "CLK"], ["Q", "QN"], 5), vcc: -1, gnd: -1, vao: [1, 0],
      tao: (m) => { let q = 0; const xuat = () => { m.lai(2, q); m.lai(3, 1 - q); m.ghi({ v: q }); }; xuat(); return { canh: (i, v, t, dau) => { if (i === 1 && v && !dau) { q = +(m.muc[0] > 0); xuat(); } } }; } },
    and: cong(2, (a, b) => a && b), or: cong(2, (a, b) => a || b), nand: cong(2, (a, b) => !(a && b)), nor: cong(2, (a, b) => !(a || b)), xor: cong(2, (a, b) => a !== b), not: cong(1, (a) => !a),
  };
  // Font 5×7 cho màn hình OLED, từ ký tự 32 tới 126; mỗi ký tự 5 cột, bit 0 ở trên. Lấy từ Adafruit GFX (giấy phép BSD 2 điều khoản, © 2012 Adafruit Industries)
  const FONT = "000000000000005f00000007000700147f147f14242a7f2a12231308646236495620500008070300001c2241000041221c002a1c7f1c2a08083e080800807030000808080808000060600020100804023e5149453e00427f400072494949462141494d331814127f1027454545393c4a49493141211109073649494936464949291e0000140000004034000000081422411414141414004122140802015909063e415d594e7c1211127c7f494949363e414141227f4141413e7f494949417f090909013e414151737f0808087f00417f41002040413f017f081422417f404040407f021c027f7f0408107f3e4141413e7f090909063e4151215e7f09192946264949493203017f01033f4040403f1f2040201f3f4038403f631408146303047804036159494d43007f4141410204081020004141417f04020102044040404040000307080020545478407f284444383844444428384444287f385454541800087e090218a4a49c787f0804047800447d40002040403d007f1028440000417f40007c047804787c080404783844444438fc1824241818242418fc7c08040408485454542404043f44243c4040207c1c2040201c3c4030403c44281028444c9090907c4464544c440008364100000077000000413608000201020402";
    return { LK, tao: (p) => new May(p), FONT, quet };
})();
