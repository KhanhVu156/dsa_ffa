// Nối chương trình của người học với mạch: mỗi lệnh đọc, ghi chân hay chờ đều đẩy đồng hồ ảo của mạch đi tới. Chạy trong worker, sau bo_mach.js và mach.js.
// moMach(yc, xong) trả về các lệnh cho hai bản chay_python.js và chay_c.js; xong(vết) được gọi đúng một lần khi hết thời gian xem.
globalThis.moMach = ({ chu, giay, tuKhong, en, hanMay = 20000, nhap = {} }, xong) => {
  const MAX_CHU = 100_000, T = (vi, tiengAnh) => (en ? tiengAnh : vi);
  const ban = mach.doc(chu);
  ban.pt.forEach((q) => { if (q.loai === "LK") q.nhap = nhap[q.ten]; });
  const m = mach.may(ban), p = m.pt.find((q) => q.loai === "VDK"), b = p.bo, so = new Map(), theo = boMach.soTheo(p);
  b.chan.forEach((t, i) => { if (boMach.laIo(t)) so.set(b.so(t), i); });
  p.ch = boMach.lucBat(b);
  const chuyen = [], muc = p.nut.map(() => 0), dungNgat = new Map(), hen = [], noi = boMach.dungChan(ban, p), cong = new Map();
  const thang = theo.thang = p.nut.map(() => b.adc[1]), dien = [[0, "chay"]];
  let rong = 0, bit = null, daXong = false, tx = 0, baud = 115200, dem = 0, trongNgat = false, bat = performance.now();
  // dòng từng chân của bo nằm sau dòng của mọi linh kiện, theo thứ tự các linh kiện có nhiều chân
  const viTri = m.pt.slice(0, m.pt.indexOf(p)).reduce((s, q) => s + mach.dongPhu(q), m.pt.length);
  const { s, vet } = m.ghiVet(giay, { tuKhong, them: (t0, t1, x, i) => boMach.moi(p, theo, (j) => m.V(x, j), i.slice(viTri, viTri + p.nut.length)) });
  Object.assign(vet, { chu, ra: "", het: 0, cat: "" });

  class HetGio extends Error {}
  function ketThuc(catVi = "") {
    if (!daXong) {
      daXong = true;
      s.ket(); vet.dien = dien; vet.cat = catVi; vet.che = chuyen; vet.theo = theo;
      xong(vet);
    }
    throw new HetGio("het gio");
  }
  const ap = (i) => s.V(p.nut[i]) - s.V(p.nut[b.gnd]);
  const docMuc = (i) => { const v = ap(i); return v >= b.vih ? 1 : v <= b.vil ? 0 : muc[i]; };       // giữa hai ngưỡng: giữ mức cũ
  const dangCho = [];
  function xetNgat() {
    p.nut.forEach((_, i) => { const moi = docMuc(i), n = dungNgat.get(i); if (moi !== muc[i]) { muc[i] = moi; if (n && n.kieu & (moi ? 1 : 2)) dangCho.push(n.ham); } });
    if (++dem % 256 === 0 && performance.now() - bat > hanMay) ketThuc("cham");
    return dangCho.length > 0 && !trongNgat;
  }
  function chayNgat() { trongNgat = true; try { while (dangCho.length) dangCho.shift()(); } finally { trongNgat = false; } }
  // dung(): dừng sớm khi điều kiện này đúng (dùng cho pulseIn); trả về true nếu đã dừng sớm
  function toi(t, dung) {
    if (daXong) throw new HetGio("het gio");
    let som = false;
    for (;;) {
      const h = hen.length ? hen.reduce((a, c) => (c.t < a.t ? c : a)) : null, den = h && h.t < t ? h.t : t;
      s.toi(den, () => { const n = xetNgat(); som = !!dung?.(); return n || som; }, !!dung || dungNgat.size > 0);
      if (som) return true;
      if (dangCho.length && !trongNgat) chayNgat();
      if (s.gio() >= giay - 1e-12) ketThuc();
      if (s.gio() < den - 1e-12) continue;
      if (!h || h.t > t) return false;
      if (h.ky) h.t += h.ky; else hen.splice(hen.indexOf(h), 1);
      if (trongNgat) dangCho.push(h.ham); else { trongNgat = true; try { h.ham(); } finally { trongNgat = false; } }
    }
  }
  const ngu = (giayCho) => toi(s.gio() + Math.max(0, giayCho));
  const loi = (vi, tiengAnh) => { throw new Error(T(vi, tiengAnh)); };
  const chan = (n) => so.get(n) ?? loi(`Bo ${b.ten} không đưa chân số ${n} ra hàng chân.`, `${b.ten} has no pin number ${n} on its headers.`);
  function dat(i, c) {
    const cu = p.ch[i];
    if (cu.k === c.k && cu.v === c.v && cu.keo === c.keo && !cu.nghi === !c.nghi && cu.duty === c.duty && cu.f === c.f && cu.ho === c.ho) return;
    p.ch[i] = c;
    if (chuyen.length < 20000) chuyen.push([s.gio(), i, c.k === "ra" ? String(c.v) : c.k === "pwm" ? `pwm:${+(c.duty * 100).toPrecision(3)}:${+c.f.toPrecision(4)}` : c.k === "adc" ? "adc" : { 0: "vao", 1: "len", "-1": "xuong" }[c.keo]]);
    s.doi();
  }
  for (const [t, chuGo] of nhap.usb ?? []) hen.push({ khoa: "usb" + t, t, ky: 0, ham: () => { const c = cong.get(0); if (c) for (const v of new TextEncoder().encode(chuGo)) if (c.nhan.length < 256) c.nhan.push(v); } });
  const xoaHen = (khoa) => { for (let k = hen.length; k--;) if (hen[k].khoa === khoa) hen.splice(k, 1); };
  const pwm = (n, f, duty, moiChan) => {
    const i = chan(n);
    if (!moiChan && !b.coPwm.test(b.chan[i])) loi(`${b.chan[i]} không có PWM.`, `${b.chan[i]} has no PWM.`);
    if (!(f > 0 && f <= 4e7)) loi("Tần số PWM không hợp lệ.", "Invalid PWM frequency.");
    const cu = p.ch[i];
    dat(i, { k: "pwm", duty: Math.min(1, Math.max(0, duty)), f, t0: cu.k === "pwm" && cu.f === f ? cu.t0 : s.gio() });
    ngu(b.tre);
  };
  // ---------- UART, I2C, SPI ----------
  // Đổi mức một chân đang do ngoại vi lái; không ghi vào nhật ký chế độ vì bus đổi hàng nghìn lần mỗi giây
  const lai = (i, v) => { if (p.ch[i].k === "ra" && p.ch[i].v === v && !p.ch[i].ho) return; p.ch[i] = { k: "ra", v, ho: 0 }; s.doi(); };
  const hoLai = (i, v) => { const c = p.ch[i], giu = c.keo ?? c.keoCu ?? 0; if (v ? c.k === "vao" : c.k === "ra") return; p.ch[i] = v ? { k: "vao", keo: giu, nghi: 1 } : { k: "ra", v: 0, keoCu: giu }; s.doi(); };
  const nhanBus = (i, ten) => { if (chuyen.length < 20000) chuyen.push([s.gio(), i, ten]); };
  const moUart = (id, bd, rx, tx_) => {
    if (!(bd > 0)) loi("Tốc độ UART không hợp lệ.", "Invalid UART baud rate.");
    const c = cong.get(id) ?? { nhan: [] }, ir = rx < 0 ? undefined : chan(rx), it = tx_ < 0 ? undefined : chan(tx_);
    c.baud = bd;
    // chỉ lái chân TX khi có dây nối vào nó, để Serial in ra bảng vẫn chạy nhanh như cũ
    if (it !== undefined && noi[it]) { c.tx = p.ch[it] = { k: "uart", baud: bd, byte: [], v: 1 }; c.itx = it; c.xong = s.gio(); s.doi(); nhanBus(it, "uart"); }
    if (ir !== undefined && noi[ir] && c.irx !== ir) {
      dat(ir, { k: "vao", keo: 0 }); c.irx = ir;
      // bắt đầu nhận ở tốc độ nào thì giữ tốc độ đó; begin lại với tốc độ khác thì chỉ người nghe mới có hiệu lực
      const lan = c.lan = (c.lan ?? 0) + 1;
      s.gan({ kieu: "rx", baud: bd, vih: b.vih, vil: b.vil, nhan: (byte_) => { if (c.lan === lan && c.nhan.length < 256) c.nhan.push(byte_); } }, [p.nut[ir], p.nut[b.gnd]]);
    }
    cong.set(id, c);
    return c;
  };
  const guiUart = (id, byte_) => {
    const c = cong.get(id);
    if (!c?.tx || p.ch[c.itx] !== c.tx) return;
    const cho = c.tx.byte, nay = s.gio();
    while (cho.length && cho[0][0] + 10 / c.baud <= nay) cho.shift();
    const luc = Math.max(nay, c.xong);
    if (cho.length > 64) toi(cho[0][0] + 10 / c.baud);          // bộ đệm phát 64 byte đầy thì chương trình phải chờ
    cho.push([luc, byte_]); c.xong = luc + 10 / c.baud; s.doi();
  };
  let day = null, bus = null, dongDht = [];
  const q4 = (k) => toi(s.gio() + k / (4 * day.f));
  const canDay = () => day ?? loi("Chưa mở I2C. Gọi Wire.begin() trước.", "I2C is not open. Call Wire.begin() first.");
  const bitI2c = (v) => { hoLai(day.sda, v); q4(1); hoLai(day.scl, 1); q4(2); const d = docMuc(day.sda); hoLai(day.scl, 0); q4(1); return d; };
  const ghiI2c = (v) => { canDay(); for (let k = 7; k >= 0; k--) bitI2c(v >> k & 1); return bitI2c(1); };
  const doiXung = (i, v, han) => { const het = s.gio() + han; if (docMuc(i) === v) return s.gio(); return toi(het, () => docMuc(i) === v) ? s.gio() : -1; };
  return {
    // Cổng 0 là Serial của bo. Byte gõ ở ô Serial của trang đi vào cổng 0 qua USB
    uMo(id, bd, rx, tx_) { moUart(id, bd, id === 0 && rx < 0 ? b.noiTiep[1] : rx, id === 0 && tx_ < 0 ? b.noiTiep[0] : tx_); if (id === 0) baud = bd; ngu(b.tre); },
    uGui(id, v) { guiUart(id, v & 255); },
    // hỏi mà chưa có gì thì lần sau tốn thêm chút giờ ảo (tới 100 µs, chừng một byte ở 115200), để vòng lặp chờ dữ liệu không phải tính hàng triệu lượt
    uCo(id) { const n = cong.get(id)?.nhan.length ?? 0; rong = n ? 0 : Math.min(1e-4, rong * 2 + b.tre); ngu(b.tre + rong); return cong.get(id)?.nhan.length ?? 0; },
    uDoc(id) { const c = cong.get(id); return c?.nhan.length ? c.nhan.shift() : -1; },
    uNhin(id) { return cong.get(id)?.nhan[0] ?? -1; },
    uXong(id) { const c = cong.get(id); if (c?.tx && c.xong > s.gio()) toi(c.xong); },
    // I2C viết theo từng byte: mở bus, START + địa chỉ, ghi, đọc, STOP
    iMo(sda, scl, f) {
      const [a, c] = [sda < 0 ? b.i2c[0] : sda, scl < 0 ? b.i2c[1] : scl].map(chan);
      day = { sda: a, scl: c, f: f > 0 ? f : 1e5 };
      for (const i of [a, c]) { p.ch[i] = { k: "vao", keo: b === boMach.BO.bluepill ? 0 : 1, nghi: 1 }; nhanBus(i, "i2c"); }
      s.doi(); ngu(b.tre * 2);
    },
    iTocDo(f) { if (f > 0) canDay().f = f; },
    iBat(byte_) { canDay(); hoLai(day.sda, 1); q4(1); hoLai(day.scl, 1); q4(2); if (!docMuc(day.sda) || !docMuc(day.scl)) return 2; hoLai(day.sda, 0); q4(2); hoLai(day.scl, 0); q4(1); return ghiI2c(byte_); },
    iGhi: (v) => ghiI2c(v),
    iDoc(ack) { canDay(); let v = 0; for (let k = 0; k < 8; k++) v = v << 1 | bitI2c(1); bitI2c(ack ? 0 : 1); hoLai(day.sda, 1); return v; },
    iDung() { canDay(); hoLai(day.sda, 0); q4(1); hoLai(day.scl, 1); q4(2); hoLai(day.sda, 1); q4(2); },
    sMo(sck, miso, mosi, f, che) {
      const [ck, vao, ra] = [sck < 0 ? b.spi[0] : sck, miso < 0 ? b.spi[1] : miso, mosi < 0 ? b.spi[2] : mosi].map(chan);
      bus = { ck, vao, ra, f: f > 0 ? Math.min(f, 2e7) : 1e6, cpol: che >> 1 & 1, cpha: che & 1 };
      dat(ck, { k: "ra", v: bus.cpol }); dat(ra, { k: "ra", v: 0 }); dat(vao, { k: "vao", keo: 0 });
      ngu(b.tre);
    },
    sGui(v) {
      if (!bus) loi("Chưa mở SPI. Gọi SPI.begin() trước.", "SPI is not open. Call SPI.begin() first.");
      const nua = () => toi(s.gio() + 0.5 / bus.f);
      let vao = 0;
      for (let k = 7; k >= 0; k--) {
        if (!bus.cpha) lai(bus.ra, v >> k & 1);
        nua(); lai(bus.ck, 1 - bus.cpol);
        if (bus.cpha) lai(bus.ra, v >> k & 1); else { toi(s.gio() + 1e-9); vao = vao << 1 | docMuc(bus.vao); }
        nua(); lai(bus.ck, bus.cpol);
        if (bus.cpha) { toi(s.gio() + 1e-9); vao = vao << 1 | docMuc(bus.vao); }
      }
      return vao;
    },
    servo(n, us) { pwm(n, 50, us / 2e4, 1); },
    // Chờ một xung ở mức v, trả về độ dài (giây); quá hạn thì trả về 0
    xung(n, v, han) {
      const i = chan(n), het = s.gio() + han;
      toi(s.gio() + 1e-9);
      if (docMuc(i) === v && doiXung(i, 1 - v, han) < 0) return 0;
      const a = doiXung(i, v, Math.max(0, het - s.gio()));
      if (a < 0) return 0;
      const c = doiXung(i, 1 - v, Math.max(0, het - s.gio()));
      return c < 0 ? 0 : c - a;
    },
    // WS2812: 24 bit một LED, bit cao trước; xung cao 0,8 µs là 1, 0,4 µs là 0
    wsByte(n, v) { const i = chan(n); for (let k = 7; k >= 0; k--) { lai(i, 1); toi(s.gio() + (v >> k & 1 ? 8e-7 : 4e-7)); lai(i, 0); toi(s.gio() + (v >> k & 1 ? 4.5e-7 : 8.5e-7)); } },
    wsXong(n) { lai(chan(n), 0); toi(s.gio() + 8e-5); },
    // DHT22: trả về 1 nếu đọc đủ 40 bit và đúng tổng kiểm tra; dhtByte(k) lấy từng byte
    dht(n) {
      const i = chan(n), b_ = [];
      p.ch[i] = { k: "ra", v: 0 }; s.doi(); toi(s.gio() + 1.2e-3);
      p.ch[i] = { k: "vao", keo: 1, nghi: 1 }; s.doi(); toi(s.gio() + 5e-6);
      if (doiXung(i, 0, 2e-4) < 0 || doiXung(i, 1, 2e-4) < 0 || doiXung(i, 0, 2e-4) < 0) return 0;
      for (let k = 0; k < 40; k++) { const a = doiXung(i, 1, 2e-4), c = a < 0 ? -1 : doiXung(i, 0, 2e-4); if (c < 0) return 0; b_.push(+(c - a > 5e-5)); }
      dongDht = [0, 8, 16, 24, 32].map((k) => b_.slice(k, k + 8).reduce((x, y) => x << 1 | y, 0));
      return +((dongDht[0] + dongDht[1] + dongDht[2] + dongDht[3] & 255) === dongDht[4]);
    },
    dhtByte: (k) => dongDht[k] ?? 0,
    // Ngủ tiết kiệm điện: che 1 là ngủ nhẹ, 2 là ngủ sâu; giayNgu < 0 là chờ tới khi có ngắt. Trả về 1 nếu ngắt đánh thức
    nguDien(che, giayNgu) {
      dien.push([s.gio(), che === 2 ? "sau" : "nhe"]);
      let thuc = false;
      const cu = trongNgat; trongNgat = true;
      thuc = toi(giayNgu < 0 ? giay : s.gio() + giayNgu, () => dangCho.length > 0);
      trongNgat = cu;
      dien.push([s.gio(), "chay"]);
      if (dangCho.length && !trongNgat) chayNgat();
      return +thuc;
    },
    // kieu: 0 vào, 1 ra, 2 kéo lên, 3 kéo xuống, 4 ra cực hở
    che(n, kieu) {
      const i = chan(n), cu = p.ch[i];
      if (kieu === 3 && !b.keoXuong) loi(`${b.chip} không có điện trở kéo xuống trong chip.`, `${b.chip} has no internal pull-down.`);
      dat(i, kieu === 1 || kieu === 4 ? { k: "ra", v: cu.k === "ra" ? cu.v : cu.cho ?? 0, ho: +(kieu === 4) } : { k: "vao", keo: { 0: 0, 2: 1, 3: -1 }[kieu] });
      ngu(b.tre);
    },
    ghi(n, v) { const i = chan(n), cu = p.ch[i]; v = +!!v; if (cu.k === "ra") dat(i, { k: "ra", v, ho: cu.ho }); else if (cu.k === "pwm") dat(i, { k: "ra", v, ho: 0 }); else cu.nghi ? p.ch[i] = { ...cu, cho: v } : cu.cho = v; ngu(b.tre); },
    doc(n) { const i = chan(n); ngu(b.tre); return p.ch[i].k === "ra" && !p.ch[i].ho ? p.ch[i].v : docMuc(i); },
    adc(n) {
      const i = chan(n);
      if (!b.coAdc.test(b.chan[i])) loi(`${b.chan[i]} không có ADC.`, `${b.chan[i]} has no ADC.`);
      if (p.ch[i].k !== "adc") dat(i, { k: "adc", keo: 0 });
      ngu(b.treAdc);
      return boMach.maAdc(b, ap(i), thang[i], bit ?? b.adc[0]);
    },
    adcVon: (n) => thang[chan(n)],
    adcDai(n, muc_) { thang[chan(n)] = b.dai?.[muc_] ?? b.adc[1]; },
    adcBit(n) { if (n >= 1 && n <= 16) bit = n; },
    coPwm: (n) => +b.coPwm.test(b.chan[chan(n)]),
    pwm, ngu, gio: () => { ngu(b.tre); return s.gio(); },
    vong: () => ngu(b.tre),
    // kieu: 1 cạnh lên, 2 cạnh xuống, 3 cả hai
    ngat(n, kieu, ham) { const i = chan(n); muc[i] = docMuc(i); if (kieu) dungNgat.set(i, { kieu, ham }); else dungNgat.delete(i); },
    hen(khoa, sau, ky, ham) { xoaHen(khoa); if (ham) hen.push({ khoa, t: s.gio() + sau, ky: ky ? sau : 0, ham }); },
    // Serial gửi 10 bit một ký tự; bộ đệm 64 ký tự đầy thì chương trình phải chờ
    in(chuIn) {
      vet.ra += chuIn;
      if (vet.ra.length > MAX_CHU) ketThuc("chu");
      tx = Math.max(tx, s.gio()) + chuIn.length * 10 / baud;
      if (cong.get(0)?.tx) for (const v of new TextEncoder().encode(chuIn)) guiUart(0, v);
      ngu(tx - s.gio() - 640 / baud);
    },
    // chương trình hết lệnh thì mạch chạy tiếp một mình (hẹn giờ và ngắt vẫn chạy) cho tới hết thời gian xem
    het() { toi(giay); },
    font: linhKien.FONT,
    daXong: () => daXong, laHet: (e) => e instanceof HetGio,
  };
};
