// Nối chương trình của người học với mạch: mỗi lệnh đọc, ghi chân hay chờ đều đẩy đồng hồ ảo của mạch đi tới. Chạy trong worker, sau bo_mach.js và mach.js.
// moMach(yc, xong) trả về các lệnh cho hai bản chay_python.js và chay_c.js; xong(vết) được gọi đúng một lần khi hết thời gian xem.
globalThis.moMach = ({ chu, giay, tuKhong, en, hanMay = 20000 }, xong) => {
  const KHUNG = 1200, MAX_CHU = 100_000, T = (vi, tiengAnh) => (en ? tiengAnh : vi);
  const ban = mach.doc(chu), m = mach.may(ban), p = m.pt.find((q) => q.loai === "VDK"), b = p.bo, so = new Map(), theo = boMach.soTheo(p);
  b.chan.forEach((t, i) => { if (boMach.laIo(t)) so.set(b.so(t), i); });
  p.ch = boMach.lucBat(b);
  const chuyen = [], vet = { chu, giay, t: [], x: [], i: [], ra: "", het: 0, cat: "" }, muc = p.nut.map(() => 0), dungNgat = new Map(), hen = [];
  const thang = theo.thang = p.nut.map(() => b.adc[1]);
  let bit = null, daXong = false, tongX = null, tongI = null, day = 0, o = 0, tx = 0, baud = 115200, dem = 0, trongNgat = false, bat = performance.now();
  const doRong = giay / KHUNG;
  const cat = (n) => { vet.t.push((n + 0.5) * doRong); vet.x.push(tongX.map((v) => v / day)); vet.i.push(tongI.map((v) => v / day)); tongX = tongI = null; day = 0; };
  // Mỗi khung hình là trung bình của mạch trong khoảng của nó, như số đọc trên đồng hồ đo
  const s = m.tung(giay, (t0, t1, x, i) => {
    boMach.moi(p, theo, (j) => m.V(x, j), i.slice(viTri, viTri + p.nut.length));
    while (t1 - t0 > 1e-15 && o < KHUNG) {
      const cuoi = (o + 1) * doRong, d = Math.min(t1, cuoi) - t0;
      if (d > 0) { tongX ??= new Float64Array(x.length); tongI ??= new Array(i.length).fill(0); for (let k = 0; k < x.length; k++) tongX[k] += x[k] * d; for (let k = 0; k < i.length; k++) tongI[k] += i[k] * d; day += d; t0 += d; }
      if (cuoi - t0 < doRong * 1e-9) { if (tongX) cat(o); o++; } else break;
    }
  }, { tuKhong });
  // dòng từng chân của bo nằm sau dòng của mọi linh kiện, theo thứ tự các linh kiện có nhiều chân
  let viTri = m.pt.length;
  for (const q of m.pt) { if (q === p) break; viTri += ["Q", "QP", "RL"].includes(q.loai) ? 1 : q.loai === "VDK" ? q.nut.length : 0; }

  class HetGio extends Error {}
  function ketThuc(catVi = "") {
    if (!daXong) {
      daXong = true;
      if (tongX && day) cat(o);
      vet.het = s.gio(); vet.cat = catVi; vet.che = chuyen; vet.theo = theo;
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
  function toi(t) {
    if (daXong) throw new HetGio("het gio");
    for (;;) {
      const h = hen.length ? hen.reduce((a, c) => (c.t < a.t ? c : a)) : null, den = h && h.t < t ? h.t : t;
      s.toi(den, xetNgat);
      if (dangCho.length && !trongNgat) chayNgat();
      if (s.gio() >= giay - 1e-12) ketThuc();
      if (s.gio() < den - 1e-12) continue;
      if (!h || h.t > t) return;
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
  const xoaHen = (khoa) => { for (let k = hen.length; k--;) if (hen[k].khoa === khoa) hen.splice(k, 1); };
  const pwm = (n, f, duty) => {
    const i = chan(n);
    if (!b.coPwm.test(b.chan[i])) loi(`${b.chan[i]} không có PWM.`, `${b.chan[i]} has no PWM.`);
    if (!(f > 0 && f <= 4e7)) loi("Tần số PWM không hợp lệ.", "Invalid PWM frequency.");
    const cu = p.ch[i];
    dat(i, { k: "pwm", duty: Math.min(1, Math.max(0, duty)), f, t0: cu.k === "pwm" && cu.f === f ? cu.t0 : s.gio() });
    ngu(b.tre);
  };
  return {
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
    baud(v) { if (v > 0) baud = v; },
    // Serial gửi 10 bit một ký tự; bộ đệm 64 ký tự đầy thì chương trình phải chờ
    in(chuIn) {
      vet.ra += chuIn;
      if (vet.ra.length > MAX_CHU) ketThuc("chu");
      tx = Math.max(tx, s.gio()) + chuIn.length * 10 / baud;
      ngu(tx - s.gio() - 640 / baud);
    },
    // chương trình hết lệnh thì mạch chạy tiếp một mình (hẹn giờ và ngắt vẫn chạy) cho tới hết thời gian xem
    het() { toi(giay); },
    daXong: () => daXong, laHet: (e) => e instanceof HetGio,
  };
};
