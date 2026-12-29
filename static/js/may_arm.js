// Lõi ARM Cortex-M3 (tập lệnh Thumb-2, ARMv7-M): chạy đúng từng lệnh máy của firmware STM32F103. Không đụng tới DOM; ngoại vi nằm ở stm32f1.js.
// Số chu kỳ theo bảng của TRM Cortex-M3 (DDI 0337), cộng số chu kỳ chờ flash khi nhảy; lõi thật có tầng tìm nạp trước nên lệch vài phần trăm.
// bus: {flash, ram: Uint8Array; doc(địa chỉ, cỡ), ghi(địa chỉ, cỡ, giá trị): vùng ngoại vi; bkpt(số, R): trả về true nếu đã xử lý (semihosting)}
globalThis.mayArm = (bus) => {
  const { flash, ram } = bus, F = flash.length, M = ram.length, FD = new DataView(flash.buffer, flash.byteOffset, F), RD = new DataView(ram.buffer, ram.byteOffset, M);
  const R = new Int32Array(16), kho = new Array(F >> 1), khoIt = new Array(F >> 1), dai = new Uint8Array(F >> 1);
  let pc = 0, ck = 0, nf = 0, zf = 0, cf = 0, vf = 0, qf = 0, it = 0, cx = 0;
  let spKhac = 0, ngan = 0;                    // ngu: 1 WFI, 2 WFE, 3 lệnh nhảy tại chỗ. ngan 1: đang dùng PSP; spKhac: con trỏ ngăn xếp kia
  let ipsr = 0, control = 0, primask = 0, faultmask = 0, basepri = 0, docQuyen = false, canXet = false, ngu = 0, bienCo = false, cho = 0, dung = false;
  const SO_NGAT = 76, treo = new Uint8Array(SO_NGAT), bat = new Uint8Array(SO_NGAT), dangChay = new Uint8Array(SO_NGAT), uu = new Uint8Array(SO_NGAT), muc = new Uint8Array(SO_NGAT);
  const he = { vtor: 0, nhom: 0, ccr: 0x200, shcsr: 0, cfsr: 0, hfsr: 0, mmfar: 0, bfar: 0 };
  bat[2] = bat[3] = bat[11] = bat[14] = bat[15] = 1;

  // ---------- Bộ nhớ ----------
  class LoiMay extends Error { constructor(loai, dc) { super(loai); this.loai = loai; this.dc = dc >>> 0; } }
  const hong = (loai, dc) => { throw new LoiMay(loai, dc); };
  const ngoai = (a) => (a >= 0x40000000 && a < 0x44000000) || a >= 0xE0000000;
  // vùng bit-band: mỗi từ ứng với một bit
  const bb = (a) => (a >= 0x22000000 && a < 0x22000000 + M * 32) || (a >= 0x42000000 && a < 0x44000000);
  const dcBb = (a) => { const g = a & 0xF0000000, o = a & 0x01FFFFFF; return [(g + (o >>> 5 & ~3)) >>> 0, o >>> 2 & 31]; };
  function doc(a, n) {
    a >>>= 0;
    let o = a - 0x20000000;
    if (o >= 0 && o + n <= M) return n === 4 ? RD.getInt32(o, true) : n === 2 ? RD.getUint16(o, true) : ram[o];
    o = a >= 0x08000000 ? a - 0x08000000 : a;
    if (o + n <= F) return n === 4 ? FD.getInt32(o, true) : n === 2 ? FD.getUint16(o, true) : flash[o];
    if (bb(a)) { const [w, b] = dcBb(a); return doc(w, 4) >>> b & 1; }
    if (a >= 0x1FFFF000 && a < 0x1FFFF810 || ngoai(a)) { if (a & n - 1) hong("lech", a); return bus.doc(a, n); }
    return hong("bus", a);
  }
  function ghi(a, n, v) {
    a >>>= 0;
    const o = a - 0x20000000;
    if (o >= 0 && o + n <= M) { if (n === 4) RD.setInt32(o, v, true); else if (n === 2) RD.setInt16(o, v, true); else ram[o] = v; return; }
    if (bb(a)) { const [w, b] = dcBb(a), cu = doc(w, 4); ghi(w, 4, v & 1 ? cu | 1 << b : cu & ~(1 << b)); return; }
    if (ngoai(a)) { if (a & n - 1) hong("lech", a); bus.ghi(a, n, v); return; }
    if (a >= 0x08000000 && a < 0x08000000 + F && bus.ghiFlash?.(a - 0x08000000, n, v)) { xoaKho(); return; }
    hong("bus", a);
  }
  const d32 = (a) => { const o = (a >>> 0) - 0x20000000; return o >= 0 && o + 4 <= M ? RD.getInt32(o, true) : doc(a, 4); };
  const g32 = (a, v) => { const o = (a >>> 0) - 0x20000000; if (o >= 0 && o + 4 <= M) RD.setInt32(o, v, true); else ghi(a, 4, v); };
  const canh4 = (a) => (a & 3 ? hong("lech", a) : a);              // LDM, LDRD, LDREX bắt buộc địa chỉ chia hết cho 4
  const xoaKho = () => { kho.fill(undefined); khoIt.fill(undefined); };

  // ---------- Cờ và phép tính ----------
  const nz = (r) => { nf = r >>> 31; zf = r === 0 ? 1 : 0; return r; };
  const cong = (a, b, c) => { const r = a + b + c | 0; cf = (a >>> 0) + (b >>> 0) + c > 0xFFFFFFFF ? 1 : 0; vf = ((a ^ r) & (b ^ r)) >>> 31; nf = r >>> 31; zf = r === 0 ? 1 : 0; return r; };
  const dk = (c) => { switch (c >> 1) { case 0: c = c & 1 ^ zf; return c === 1; case 1: return (c & 1 ^ cf) === 1; case 2: return (c & 1 ^ nf) === 1; case 3: return (c & 1 ^ vf) === 1; case 4: return (c & 1 ^ (cf & (zf ^ 1))) === 1; case 5: return (c & 1 ^ +(nf === vf)) === 1; case 6: return (c & 1 ^ +(nf === vf && !zf)) === 1; default: return true; } };
  // dịch bit; đặt cx là bit nhớ ra
  const lsl = (v, n) => { if (!n) { cx = cf; return v; } if (n < 32) { cx = v >>> 32 - n & 1; return v << n; } cx = n === 32 ? v & 1 : 0; return 0; };
  const lsr = (v, n) => { if (!n) { cx = cf; return v; } if (n < 32) { cx = v >>> n - 1 & 1; return v >>> n | 0; } cx = n === 32 ? v >>> 31 : 0; return 0; };
  const asr = (v, n) => { if (!n) { cx = cf; return v; } if (n < 32) { cx = v >>> n - 1 & 1; return v >> n; } cx = v >>> 31; return v >> 31; };
  const ror = (v, n) => { if (!n) { cx = cf; return v; } n &= 31; const r = n ? v >>> n | v << 32 - n : v; cx = r >>> 31; return r; };
  const rrx = (v) => { cx = v & 1; return v >>> 1 | cf << 31; };
  const DICH = [lsl, lsr, asr, ror];
  // toán hạng thanh ghi có dịch cố định
  function dichReg(m, loai, n) {
    if (loai === 0 && n === 0) return () => { cx = cf; return R[m]; };
    if (loai === 0) return () => { const v = R[m]; cx = v >>> 32 - n & 1; return v << n; };
    if (loai === 1) { n ||= 32; return () => lsr(R[m], n); }
    if (loai === 2) { n ||= 32; return () => asr(R[m], n); }
    return n ? () => ror(R[m], n) : () => rrx(R[m]);
  }
  // hằng 12 bit của Thumb-2: [giá trị, bit nhớ hoặc -1 nếu giữ nguyên]
  function hang12(i12) {
    const b = i12 & 255;
    if (i12 >> 10 === 0) return [[b, b << 16 | b, (b << 24 | b << 8) | 0, (b * 0x01010101) | 0][i12 >> 8 & 3], -1];
    const n = i12 >> 7, v = 128 | i12 & 127, r = v >>> n | (n ? v << 32 - n : 0);
    return [r | 0, r >>> 31];
  }

  // ---------- Nhảy và ngắt ----------
  const PHAT_NHAY = () => { ck += 1 + cho; };
  const nhay = (a) => { pc = a >>> 0; ck += 1 + cho; };
  function nhayBx(a) {
    if (ipsr && a >>> 28 === 15) return traVe(a);
    if (!(a & 1)) { pc = a >>> 0; hong("khongThumb", a); }
    pc = (a & ~1) >>> 0; ck += 1 + cho;
  }
  const doiNgan = (moi) => { if (moi !== ngan) { const t = R[13]; R[13] = spKhac; spKhac = t; ngan = moi; } };
  const xpsr = () => (nf << 31 | zf << 30 | cf << 29 | vf << 28 | qf << 27 | (it & 3) << 25 | 1 << 24 | (it >> 2) << 10 | ipsr) | 0;
  const uuNhom = (u) => (he.nhom >= 7 ? 0 : u >> he.nhom + 1 << he.nhom + 1);        // phần được quyền chen ngang của mức ưu tiên
  const mucUu = (n) => (n === 2 ? -2 : n === 3 ? -1 : uuNhom(uu[n]));
  function uuHienTai() {
    let u = 256;
    for (let n = 2; n < SO_NGAT; n++) if (dangChay[n]) u = Math.min(u, mucUu(n));
    if (basepri) u = Math.min(u, uuNhom(basepri));
    if (primask) u = Math.min(u, 0);
    if (faultmask) u = Math.min(u, -1);
    return u;
  }
  // ngắt đang chờ đáng chạy nhất, hoặc 0
  function chonNgat() {
    let tot = 0, u = 999;
    for (let n = 2; n < SO_NGAT; n++) if (treo[n] && bat[n]) { const v = n < 4 ? n - 4 : uu[n]; if (v < u) { u = v; tot = n; } }
    return tot;
  }
  function vao(n, dcVe) {
    const f = R[13] & (he.ccr & 0x200 ? 4 : 0), sp = R[13] - 32 - f | 0;
    const khung = [R[0], R[1], R[2], R[3], R[12], R[14], dcVe | 0, xpsr() | (f ? 512 : 0)];
    try { for (let i = 0; i < 8; i++) g32(sp + 4 * i, khung[i]); } catch (e) { if (!(e instanceof LoiMay)) throw e; if (n !== 3) { he.cfsr |= 1 << 12; return loi({ loai: "ngan", dc: sp }, true); } dung = true; bus.khoa?.("ngan", sp >>> 0, dcVe >>> 0); return; }
    R[13] = sp;
    R[14] = ipsr ? -15 : ngan ? -3 : -7;
    doiNgan(0); ipsr = n; it = 0; dangChay[n] = 1; treo[n] = 0; docQuyen = false; bienCo = true;
    const v = doc(he.vtor + 4 * n, 4);
    if (!(v & 1)) { pc = v >>> 0; if (n === 3) { dung = true; bus.khoa?.("vecto", v >>> 0, dcVe >>> 0); return; } he.hfsr |= 2; return vao(3, dcVe); }
    pc = (v & ~1) >>> 0; ck += 12; canXet = true;
    bus.vaoNgat?.(n);
  }
  function traVe(x) {
    const n = ipsr;
    dangChay[n] = 0; if (n !== 2) faultmask = 0;
    if (muc[n]) treo[n] = 1;                                       // ngoại vi còn giữ yêu cầu thì vào lại
    doiNgan((x & 15) === 13 ? 1 : 0);
    const sp = R[13], k = [];
    for (let i = 0; i < 8; i++) k.push(d32(sp + 4 * i));
    [R[0], R[1], R[2], R[3], R[12], R[14]] = k;
    const p = k[7];
    R[13] = sp + 32 + (p & 512 ? 4 : 0) | 0;
    pc = (k[6] & ~1) >>> 0;
    nf = p >>> 31; zf = p >>> 30 & 1; cf = p >>> 29 & 1; vf = p >>> 28 & 1; qf = p >>> 27 & 1; it = p >>> 25 & 3 | (p >>> 10 & 63) << 2; ipsr = p & 511;
    control = control & 1 | (ngan ? 2 : 0); docQuyen = false; bienCo = true; canXet = true; ck += 10;
    if (he.scr & 2 && !ipsr) ngu = 1;                              // SLEEPONEXIT
  }
  // lỗi phần cứng: vào đúng ngắt lỗi nếu chương trình đã bật, không thì HardFault
  function loi(e, lap) {
    const CF = { bus: 1 << 9 | 1 << 15, lech: 1 << 24, khongLenh: 1 << 16, khongThumb: 1 << 17, chia0: 1 << 25, khongCo: 1 << 19, lenhBus: 1 << 8, ngan: 1 << 12 }[e.loai] ?? 0;
    he.cfsr |= CF; if (e.loai === "bus") he.bfar = e.dc | 0;
    bus.loi?.(e.loai, e.dc, pc);
    let n = e.loai === "bus" || e.loai === "lenhBus" || e.loai === "ngan" ? 5 : 6;
    if (!bat[n] || mucUu(n) >= uuHienTai()) { n = 3; he.hfsr |= 1 << 30; }
    if (n === 3 && uuHienTai() <= -1 || lap && dangChay[3]) { dung = true; bus.khoa?.(e.loai, e.dc, pc); return; }
    vao(n, pc);
  }

  // ---------- Giải mã ----------
  const la = (n, a) => (n === 15 ? a + 4 | 0 : null);              // thanh ghi 15 đọc ra là địa chỉ lệnh + 4
  const datPc = (v) => nhay(v & ~1);

  function dich16(h, a, S) {
    const d = h & 7, n = h >> 3 & 7, m = h >> 6 & 7, i5 = h >> 6 & 31, i8 = h & 255, D = h >> 8 & 7;
    switch (h >> 12) {
      case 0: case 1: {
        const k = h >> 11 & 3;
        if (k === 3) {
          const tru = h >> 9 & 1, hangSo = h >> 10 & 1;
          if (hangSo) return S ? (tru ? () => { R[d] = cong(R[n], ~m, 1); } : () => { R[d] = cong(R[n], m, 0); }) : tru ? () => { R[d] = R[n] - m; } : () => { R[d] = R[n] + m; };
          return S ? (tru ? () => { R[d] = cong(R[n], ~R[m], 1); } : () => { R[d] = cong(R[n], R[m], 0); }) : tru ? () => { R[d] = R[n] - R[m]; } : () => { R[d] = R[n] + R[m]; };
        }
        if (k === 0) return i5 === 0 ? (S ? () => { R[d] = nz(R[n]); } : () => { R[d] = R[n]; }) : S ? () => { const v = R[n]; cf = v >>> 32 - i5 & 1; R[d] = nz(v << i5); } : () => { R[d] = R[n] << i5; };
        const f = k === 1 ? lsr : asr, s = i5 || 32;
        return S ? () => { const r = f(R[n], s); cf = cx; R[d] = nz(r); } : () => { R[d] = f(R[n], s); };
      }
      case 2: case 3:
        switch (h >> 11 & 3) {
          case 0: return S ? () => { R[D] = i8; nf = 0; zf = i8 ? 0 : 1; } : () => { R[D] = i8; };
          case 1: return () => { cong(R[D], ~i8, 1); };
          case 2: return S ? () => { R[D] = cong(R[D], i8, 0); } : () => { R[D] += i8; };
          default: return S ? () => { R[D] = cong(R[D], ~i8, 1); } : () => { R[D] -= i8; };
        }
      case 4: {
        if (h & 0x800) { const dc = (a + 4 & ~3) + i8 * 4; return () => { R[D] = d32(dc); ck++; }; }
        if (h & 0x400) {
          const Rm = h >> 3 & 15, Rd = h & 7 | h >> 4 & 8, vm = la(Rm, a);
          switch (h >> 8 & 3) {
            case 0: { const vd = la(Rd, a); return Rd === 15 ? () => datPc(vd + (vm ?? R[Rm])) : vm === null ? () => { R[Rd] += R[Rm]; } : () => { R[Rd] += vm; }; }
            case 1: return () => { cong(R[Rd], ~(vm ?? R[Rm]), 1); };
            case 2: return Rd === 15 ? () => datPc(vm ?? R[Rm]) : vm === null ? () => { R[Rd] = R[Rm]; } : () => { R[Rd] = vm; };
            default: return h & 0x80 ? () => { const x = R[Rm]; R[14] = a + 2 | 1; nhayBx(x); } : () => nhayBx(R[Rm]);
          }
        }
        const lg = (f) => (S ? () => { R[d] = nz(f(R[d], R[n])); } : () => { R[d] = f(R[d], R[n]); });
        const dg = (f) => (S ? () => { const r = f(R[d], R[n] & 255); cf = cx; R[d] = nz(r); } : () => { R[d] = f(R[d], R[n] & 255); });
        switch (h >> 6 & 15) {
          case 0: return lg((x, y) => x & y); case 1: return lg((x, y) => x ^ y);
          case 2: return dg(lsl); case 3: return dg(lsr); case 4: return dg(asr);
          case 5: return S ? () => { R[d] = cong(R[d], R[n], cf); } : () => { R[d] = R[d] + R[n] + cf; };
          case 6: return S ? () => { R[d] = cong(R[d], ~R[n], cf); } : () => { R[d] = R[d] - R[n] - 1 + cf; };
          case 7: return dg(ror);
          case 8: return () => { nz(R[d] & R[n]); };
          case 9: return S ? () => { R[d] = cong(0, ~R[n], 1); } : () => { R[d] = -R[n]; };
          case 10: return () => { cong(R[d], ~R[n], 1); }; case 11: return () => { cong(R[d], R[n], 0); };
          case 12: return lg((x, y) => x | y); case 13: return lg(Math.imul); case 14: return lg((x, y) => x & ~y); default: return lg((x, y) => ~y);
        }
      }
      case 5: switch (h >> 9 & 7) {
        case 0: return () => { g32(R[n] + R[m], R[d]); ck++; }; case 1: return () => { ghi(R[n] + R[m], 2, R[d]); ck++; }; case 2: return () => { ghi(R[n] + R[m], 1, R[d]); ck++; };
        case 3: return () => { R[d] = doc(R[n] + R[m], 1) << 24 >> 24; ck++; }; case 4: return () => { R[d] = d32(R[n] + R[m]); ck++; };
        case 5: return () => { R[d] = doc(R[n] + R[m], 2); ck++; }; case 6: return () => { R[d] = doc(R[n] + R[m], 1); ck++; }; default: return () => { R[d] = doc(R[n] + R[m], 2) << 16 >> 16; ck++; };
      }
      case 6: { const o = i5 * 4; return h & 0x800 ? () => { R[d] = d32(R[n] + o); ck++; } : () => { g32(R[n] + o, R[d]); ck++; }; }
      case 7: return h & 0x800 ? () => { R[d] = doc(R[n] + i5, 1); ck++; } : () => { ghi(R[n] + i5, 1, R[d]); ck++; };
      case 8: { const o = i5 * 2; return h & 0x800 ? () => { R[d] = doc(R[n] + o, 2); ck++; } : () => { ghi(R[n] + o, 2, R[d]); ck++; }; }
      case 9: { const o = i8 * 4; return h & 0x800 ? () => { R[D] = d32(R[13] + o); ck++; } : () => { g32(R[13] + o, R[D]); ck++; }; }
      case 10: { const o = i8 * 4, g = (a + 4 & ~3) + o; return h & 0x800 ? () => { R[D] = R[13] + o; } : () => { R[D] = g; }; }
      case 11: return khac16(h, a, d, n);
      case 12: {
        const ds = []; for (let i = 0; i < 8; i++) if (h >> i & 1) ds.push(i);
        const ghiLai = !(h & 0x800) || !ds.includes(D), t = ds.length * 4;
        return h & 0x800 ? () => { const g = canh4(R[D]); ds.forEach((r, i) => { R[r] = d32(g + 4 * i); }); if (ghiLai) R[D] = g + t; ck += ds.length; }
          : () => { const g = canh4(R[D]); ds.forEach((r, i) => g32(g + 4 * i, R[r])); R[D] = g + t; ck += ds.length; };
      }
      case 13: {
        const c = h >> 8 & 15;
        if (c === 14) return () => hong("khongLenh", a);
        if (c === 15) return () => { treo[11] = 1; canXet = true; };
        const den = a + 4 + (i8 << 24 >> 23) >>> 0;
        switch (c) {                                               // hai điều kiện hay gặp nhất viết riêng cho nhanh
          case 0: return () => { if (zf) { pc = den; PHAT_NHAY(); } };
          case 1: return () => { if (!zf) { pc = den; PHAT_NHAY(); } };
          default: return () => { if (dk(c)) { pc = den; PHAT_NHAY(); } };
        }
      }
      default: { const den = a + 4 + (h << 21 >> 20) >>> 0; if (den === a) return () => { pc = den; ngu = 3; }; return () => { pc = den; PHAT_NHAY(); }; }
    }
  }
  function khac16(h, a, d, n) {
    const ds = []; for (let i = 0; i < 8; i++) if (h >> i & 1) ds.push(i);
    switch (h >> 8 & 15) {
      case 0: { const o = (h & 127) * 4 * (h & 128 ? -1 : 1); return () => { R[13] += o; }; }
      case 1: case 3: case 9: case 11: { const den = a + 4 + (h >> 3 & 31 | h >> 4 & 32) * 2, k = h >> 11 & 1; return () => { if ((R[d] === 0) !== !!k) { pc = den; PHAT_NHAY(); } }; }
      case 2: return [() => { R[d] = R[n] << 16 >> 16; }, () => { R[d] = R[n] << 24 >> 24; }, () => { R[d] = R[n] & 0xFFFF; }, () => { R[d] = R[n] & 255; }][h >> 6 & 3];
      case 4: case 5: { if (h & 0x100) ds.push(14); const t = ds.length * 4; return () => { const g = R[13] - t | 0; for (let i = 0; i < ds.length; i++) g32(g + 4 * i, R[ds[i]]); R[13] = g; ck += ds.length; }; }
      case 6: if ((h & 0xFFE8) === 0xB660) { const tat = h >> 4 & 1; return () => { if (h & 2) primask = tat; if (h & 1) faultmask = tat; canXet = true; }; } break;
      case 10: {
        const k = h >> 6 & 3;
        if (k === 0) return () => { const v = R[n]; R[d] = v << 24 | (v & 0xFF00) << 8 | v >>> 8 & 0xFF00 | v >>> 24; };
        if (k === 1) return () => { const v = R[n]; R[d] = (v & 0x00FF00FF) << 8 | v >>> 8 & 0x00FF00FF; };
        if (k === 3) return () => { const v = R[n]; R[d] = (v << 8 | v >>> 8 & 255) << 16 >> 16; };
        break;
      }
      case 12: case 13: {
        const p = h & 0x100, t = ds.length * 4 + (p ? 4 : 0);
        return () => { const g = R[13]; for (let i = 0; i < ds.length; i++) R[ds[i]] = d32(g + 4 * i); ck += ds.length; if (p) { const x = d32(g + t - 4); R[13] = g + t; ck++; nhayBx(x); } else R[13] = g + t; };
      }
      case 14: { const so = h & 255; return () => { if (!bus.bkpt?.(so, R)) { dung = true; bus.khoa?.("bkpt", so, a); } }; }
      case 15:
        if (h & 15) { const v = h & 255; return () => { it = v; }; }
        switch (h >> 4 & 15) {
          case 2: return () => { if (bienCo) bienCo = false; else ngu = 2; };          // WFE
          case 3: return () => { ngu = 1; canXet = true; };                              // WFI
          case 4: return () => { bienCo = true; };                                       // SEV
          default: return () => {};
        }
    }
    return () => hong("khongLenh", a);
  }

  // Phép tính dữ liệu 32 bit. b: hàm trả về toán hạng hai và đặt cx
  function tinh(op, S, n, d, b, a) {
    const A = n === 15 ? null : n, x = () => R[n], logic = (f) => {
      if (d === 15) return () => { const r = f(x(), b()); cf = cx; nz(r); };
      return S ? () => { const r = f(x(), b()); cf = cx; R[d] = nz(r); } : () => { R[d] = f(x(), b()); };
    };
    const so = (f, g) => (d === 15 ? () => { f(x(), b()); } : S ? () => { R[d] = f(x(), b()); } : () => { R[d] = g(x(), b()); });
    switch (op) {
      case 0: return logic((p, q) => p & q); case 1: return logic((p, q) => p & ~q);
      case 2: if (A === null) return S ? () => { const r = b(); cf = cx; R[d] = nz(r); } : () => { R[d] = b(); }; return logic((p, q) => p | q);
      case 3: if (A === null) return S ? () => { const r = ~b(); cf = cx; R[d] = nz(r); } : () => { R[d] = ~b(); }; return logic((p, q) => p | ~q);
      case 4: return logic((p, q) => p ^ q);
      case 8: return so((p, q) => cong(p, q, 0), (p, q) => p + q | 0);
      case 10: return so((p, q) => cong(p, q, cf), (p, q) => p + q + cf | 0);
      case 11: return so((p, q) => cong(p, ~q, cf), (p, q) => p - q - 1 + cf | 0);
      case 13: return so((p, q) => cong(p, ~q, 1), (p, q) => p - q | 0);
      case 14: return so((p, q) => cong(~p, q, 1), (p, q) => q - p | 0);
    }
    return () => hong("khongLenh", a);
  }
  const chiaKhong = () => { if (he.ccr & 16) hong("chia0", pc); return 0; };
  const chuKyChia = (x) => { ck += Math.max(1, Math.min(11, 1 + (32 - Math.clz32(Math.abs(x)) >> 2))); };

  function dich32(h, k, a) {
    const n = h & 15, d = k >> 8 & 15, t = k >> 12 & 15, m = k & 15, xau = () => hong("khongLenh", a);
    if (h >> 11 === 0x1D) {
      if (h & 0x400) return () => hong("khongCo", a);                                 // đồng xử lý: Cortex-M3 không có FPU
      if (h & 0x200) {                                                                  // phép tính với thanh ghi có dịch
        const n5 = k >> 10 & 28 | k >> 6 & 3, b = dichReg(m, k >> 4 & 3, n5);
        return tinh(h >> 5 & 15, h >> 4 & 1, n, d, b, a);
      }
      if (!(h & 0x40)) {                                                                // LDM, STM
        const ds = []; for (let i = 0; i < 16; i++) if (k >> i & 1) ds.push(i);
        const tai = h >> 4 & 1, W = h >> 5 & 1, lui = (h >> 7 & 3) === 2, s = ds.length * 4, coPc = tai && ds.includes(15), wb = W && !(tai && ds.includes(n));
        if (tai) return () => {
          const g = canh4(R[n]) - (lui ? s : 0) | 0, moi = lui ? g : g + s; let x = 0;
          for (let i = 0; i < ds.length; i++) { const v = d32(g + 4 * i); if (ds[i] === 15) x = v; else R[ds[i]] = v; }
          if (wb) R[n] = moi;
          ck += ds.length; if (coPc) nhayBx(x);
        };
        return () => { const g = canh4(R[n]) - (lui ? s : 0) | 0; for (let i = 0; i < ds.length; i++) g32(g + 4 * i, R[ds[i]]); if (W) R[n] = lui ? g : g + s; ck += ds.length; };
      }
      const P = h >> 8 & 1, U = h >> 7 & 1, W = h >> 5 & 1, L = h >> 4 & 1, i8 = (k & 255) * 4;
      if (!P && !W) {                                                                   // độc quyền và bảng nhảy
        if (!U) return L ? () => { R[t] = d32(canh4(R[n] + i8 | 0)); docQuyen = true; ck++; } : () => { const dc = canh4(R[n] + i8 | 0); if (docQuyen) { g32(dc, R[t]); R[d] = 0; } else R[d] = 1; docQuyen = false; ck++; };
        const op = k >> 4 & 15;
        if (op === 0 || op === 1) return () => { const g = (n === 15 ? a + 4 : R[n]) + (op ? R[m] * 2 : R[m]) | 0; ck += 1; nhay(a + 4 + 2 * doc(g, op ? 2 : 1)); };
        if (op === 4 || op === 5) { const c = op === 4 ? 1 : 2; return L ? () => { R[t] = doc(R[n], c); docQuyen = true; ck++; } : () => { if (docQuyen) { ghi(R[n], c, R[t]); R[m] = 0; } else R[m] = 1; docQuyen = false; ck++; }; }
        return xau;
      }
      const o = U ? i8 : -i8, t2 = d;                                                   // LDRD, STRD
      return L ? () => { const g = n === 15 ? a + 4 & ~3 : R[n], dc = canh4(P ? g + o | 0 : g), x = d32(dc), y = d32(dc + 4); if (W) R[n] = g + o; R[t] = x; R[t2] = y; ck += 2; }
        : () => { const g = R[n], dc = canh4(P ? g + o | 0 : g); g32(dc, R[t]); g32(dc + 4, R[t2]); if (W) R[n] = g + o; ck += 2; };
    }
    if (h >> 11 === 0x1E) {
      if (k & 0x8000) return nhay32(h, k, a, n, d);
      const i12 = h << 1 & 0x800 | k >> 4 & 0x700 | k & 255;
      if (!(h & 0x200)) { const [v, c] = hang12(i12); return tinh(h >> 5 & 15, h >> 4 & 1, n, d, c < 0 ? () => { cx = cf; return v; } : () => { cx = c; return v; }, a); }
      const v16 = n << 12 | i12, lsb = k >> 10 & 28 | k >> 6 & 3, w = k & 31;
      switch (h >> 4 & 31) {
        case 0: return n === 15 ? () => { R[d] = (a + 4 & ~3) + i12; } : () => { R[d] = R[n] + i12; };
        case 10: return n === 15 ? () => { R[d] = (a + 4 & ~3) - i12; } : () => { R[d] = R[n] - i12; };
        case 4: return () => { R[d] = v16; }; case 12: return () => { R[d] = R[d] & 0xFFFF | v16 << 16; };
        case 16: case 18: case 24: case 26: {                                           // SSAT, USAT
          const b = dichReg(n, h >> 4 & 2, lsb), kd = h >> 7 & 1, lon = kd ? 2 ** w - 1 : 2 ** w - 1, nho = kd ? 0 : -(2 ** w);
          return () => { const x = b(); if (x > lon) { R[d] = lon; qf = 1; } else if (x < nho) { R[d] = nho; qf = 1; } else R[d] = x; };
        }
        case 20: return () => { R[d] = R[n] << 31 - lsb - w >> 31 - w; };                // SBFX
        case 28: return () => { R[d] = R[n] << 31 - lsb - w >>> 31 - w; };               // UBFX
        case 22: { const rong = w - lsb + 1, mat = (rong >= 32 ? -1 : (1 << rong) - 1) << lsb; return n === 15 ? () => { R[d] &= ~mat; } : () => { R[d] = R[d] & ~mat | R[n] << lsb & mat; }; }
      }
      return xau;
    }
    // h >> 11 === 0x1F
    const nhom = h >> 4 & 127;
    if (!(nhom & 0x60)) return boNho(h, k, a, n, t, m);
    if ((nhom & 0x70) === 0x20) {                                                       // dịch theo thanh ghi, mở rộng dấu, đảo byte
      if (!(k & 0x80)) { const f = DICH[h >> 5 & 3], S = h >> 4 & 1; return S ? () => { const r = f(R[n], R[m] & 255); cf = cx; R[d] = nz(r); } : () => { R[d] = f(R[n], R[m] & 255); }; }
      if (!(h & 0x80)) {
        const q = (k >> 4 & 3) * 8, op = h >> 4 & 7, quay = q ? () => R[m] >>> q | R[m] << 32 - q : () => R[m];
        const f = [() => quay() << 16 >> 16, () => quay() & 0xFFFF, null, null, () => quay() << 24 >> 24, () => quay() & 255][op];
        return f ? (n === 15 ? () => { R[d] = f(); } : () => { R[d] = R[n] + f(); }) : xau;
      }
      if ((h & 0x70) === 0x10) return [() => { const v = R[m]; R[d] = v << 24 | (v & 0xFF00) << 8 | v >>> 8 & 0xFF00 | v >>> 24; }, () => { const v = R[m]; R[d] = (v & 0x00FF00FF) << 8 | v >>> 8 & 0x00FF00FF; }, () => { let v = R[m], r = 0; for (let i = 0; i < 32; i++) { r = r << 1 | v & 1; v >>>= 1; } R[d] = r; }, () => { const v = R[m]; R[d] = (v << 8 | v >>> 8 & 255) << 16 >> 16; }][k >> 4 & 3];
      if ((h & 0x70) === 0x30) return () => { R[d] = Math.clz32(R[m]); };
      return xau;
    }
    if ((nhom & 0x78) === 0x30) {                                                       // MUL, MLA, MLS
      if (h & 0x70 || (k >> 4 & 15) > 1) return xau;
      if (k & 16) return () => { R[d] = R[t] - Math.imul(R[n], R[m]); ck++; };
      return t === 15 ? () => { R[d] = Math.imul(R[n], R[m]); } : () => { R[d] = Math.imul(R[n], R[m]) + R[t]; ck++; };
    }
    // SMULL, UMULL, SMLAL, UMLAL: nhân từng nửa 16 bit để không phải dùng BigInt
    const dai64 = (kd, them) => () => {
      const x = R[n], y = R[m], xl = x & 0xFFFF, xh = x >>> 16, yl = y & 0xFFFF, yh = y >>> 16;
      const ll = xl * yl, g = xh * yl + Math.floor(ll / 65536), g2 = xl * yh + (g % 65536), lo = g2 % 65536 * 65536 + (ll & 0xFFFF);
      let hi = xh * yh + Math.floor(g / 65536) + Math.floor(g2 / 65536);
      if (kd) { if (x < 0) hi -= y >>> 0; if (y < 0) hi -= x >>> 0; }
      if (them) { const t2 = lo + (R[t] >>> 0); hi += (R[d] >>> 0) + (t2 >= 4294967296 ? 1 : 0); R[t] = t2; } else R[t] = lo;
      R[d] = hi; ck += them ? 4 : 3;
    };
    switch (h >> 4 & 7) {
      case 0: return dai64(true, false); case 2: return dai64(false, false); case 4: return dai64(true, true); case 6: return dai64(false, true);
      case 1: return () => { const y = R[m]; R[d] = y ? R[n] / y : chiaKhong(); chuKyChia(R[n]); };
      case 3: return () => { const y = R[m] >>> 0; R[d] = y ? (R[n] >>> 0) / y : chiaKhong(); chuKyChia(R[n] >>> 0); };
    }
    return xau;
  }
  // Đọc, ghi một ô nhớ, dạng 32 bit
  function boNho(h, k, a, n, t, m) {
    const co = 1 << (h >> 5 & 3), L = h >> 4 & 1, dau = h >> 8 & 1, U = h >> 7 & 1, i12 = k & 0xFFF, i8 = k & 255;
    if (co === 8) return () => hong("khongLenh", a);
    let dc;
    if (n === 15) { const g = (a + 4 & ~3) + (U ? i12 : -i12); dc = () => g; }
    else if (U) dc = () => R[n] + i12;
    else if (!(k & 0x800)) { const s = k >> 4 & 3; dc = () => R[n] + (R[m] << s); }
    else {
      const P = k >> 10 & 1, o = k & 0x200 ? i8 : -i8, W = k >> 8 & 1;
      dc = !W ? () => R[n] + o : null;
      if (W) {                                                                          // có ghi lại địa chỉ
        if (!L) return () => { const g = R[n]; ghi(P ? g + o : g, co, R[t]); R[n] = g + o; ck++; };
        return () => { const g = R[n]; let v = doc(P ? g + o : g, co); if (dau) v = co === 1 ? v << 24 >> 24 : v << 16 >> 16; R[n] = g + o; ck++; if (t === 15) nhayBx(v); else R[t] = v; };
      }
    }
    if (!L) return co === 4 ? () => { g32(dc(), R[t]); ck++; } : () => { ghi(dc(), co, R[t]); ck++; };
    if (t === 15) return co === 4 ? () => { const v = d32(dc()); ck++; nhayBx(v); } : () => {};   // co < 4: PLD, gợi ý nạp trước
    if (co === 4) return () => { R[t] = d32(dc()); ck++; };
    return dau ? (co === 1 ? () => { R[t] = doc(dc(), 1) << 24 >> 24; ck++; } : () => { R[t] = doc(dc(), 2) << 16 >> 16; ck++; }) : () => { R[t] = doc(dc(), co); ck++; };
  }
  function nhay32(h, k, a, n, d) {
    const s = h >> 10 & 1, j1 = k >> 13 & 1, j2 = k >> 11 & 1;
    if (k & 0x1000 || k & 0x4000) {                                                     // B.W, BL
      const o = (s ? -1 << 24 : 0) | (j1 ^ s ^ 1) << 23 | (j2 ^ s ^ 1) << 22 | (h & 0x3FF) << 12 | (k & 0x7FF) << 1, den = a + 4 + o >>> 0;
      if (k & 0x4000 && !(k & 0x1000)) return () => hong("khongLenh", a);              // BLX nhãn: Cortex-M không có chế độ ARM
      return k & 0x4000 ? () => { R[14] = a + 4 | 1; pc = den; PHAT_NHAY(); } : () => { pc = den; PHAT_NHAY(); };
    }
    const c = h >> 6 & 15;
    if (c < 14) { const den = a + 4 + ((s ? -1 << 20 : 0) | j2 << 19 | j1 << 18 | (h & 63) << 12 | (k & 0x7FF) << 1) >>> 0; return () => { if (dk(c)) { pc = den; PHAT_NHAY(); } }; }
    const sys = k & 255;
    switch (h >> 4 & 127) {
      case 0x38: case 0x39: return () => {                                              // MSR
        const v = R[n];
        switch (sys) {
          case 0: case 1: case 2: case 3: nf = v >>> 31; zf = v >>> 30 & 1; cf = v >>> 29 & 1; vf = v >>> 28 & 1; qf = v >>> 27 & 1; break;
          case 8: if (ngan) spKhac = v & ~3; else R[13] = v & ~3; break;
          case 9: if (ngan) R[13] = v & ~3; else spKhac = v & ~3; break;
          case 16: primask = v & 1; break; case 17: basepri = v & 0xF0; break;
          case 18: { const x = v & 0xF0; if (x && (!basepri || x < basepri)) basepri = x; break; }
          case 19: faultmask = v & 1; break;
          case 20: control = v & 3; if (!ipsr) doiNgan(v >> 1 & 1); break;
        }
        canXet = true; ck++;
      };
      case 0x3E: case 0x3F: return () => {                                              // MRS
        R[d] = sys < 8 ? (sys & 1 ? ipsr : 0) | (sys & 4 ? 0 : (nf << 31 | zf << 30 | cf << 29 | vf << 28 | qf << 27))
          : sys === 8 ? (ngan ? spKhac : R[13]) : sys === 9 ? (ngan ? R[13] : spKhac) : sys === 16 ? primask : sys === 17 || sys === 18 ? basepri : sys === 19 ? faultmask : sys === 20 ? control & 1 | (ngan ? 2 : 0) : 0;
        ck++;
      };
      case 0x3B: return (k >> 4 & 15) === 2 ? () => { docQuyen = false; } : () => { ck += 2; canXet = true; };   // CLREX, DSB, DMB, ISB
      case 0x3A: { const g = k & 255; return g === 2 ? () => { if (bienCo) bienCo = false; else ngu = 2; } : g === 3 ? () => { ngu = 1; canXet = true; } : g === 4 ? () => { bienCo = true; } : () => {}; }
    }
    return () => hong("khongLenh", a);
  }

  const la32 = (h) => h >> 11 >= 0x1D;
  function lay(a, coIt) {                                          // lệnh ở địa chỉ a: [hàm, số byte]
    if (a >= 0x20000000 + M || (a >= 0x08000000 + F && a < 0x20000000) || (a >= F && a < 0x08000000)) hong("lenhBus", a);
    const h = doc(a, 2);
    return la32(h) ? [dich32(h, doc(a + 2, 2), a), 4] : [dich16(h, a, !coIt), 2];
  }

  // ---------- Vòng chạy ----------
  // Chạy tới khi bộ đếm chu kỳ đạt den, hoặc chương trình ngủ, hoặc có người gọi nhacDung()
  let den = 0;
  function chay(toi) {
    den = toi;
    while (ck < den && !dung) {
      if (canXet) {
        canXet = false;
        const n = chonNgat();
        if (n) { if (ngu < 3) ngu = 0; const u = n < 4 ? n - 4 : uuNhom(uu[n]); if (u < uuHienTai()) { ngu = 0; vao(n, pc); } }
      }
      if (ngu) { if (ngu === 2 && bienCo) { bienCo = false; ngu = 0; } else return; }
      const dau = pc;
      try {
        while (ck < den) {
          const o = pc >= 0x08000000 ? pc - 0x08000000 : pc, i = o >> 1;
          let f;
          if (o < F) {
            f = it ? khoIt[i] : kho[i];
            if (f === undefined) { const [g, l] = lay(pc, it); f = g; dai[i] = l; if (it) khoIt[i] = g; else kho[i] = g; }
            lenhDau = pc; pc += dai[i];
          } else { lenhDau = pc; const [g, l] = lay(pc, it); f = g; pc += l; }
          ck++;
          if (it === 0) f();
          else { const c = it >> 4; it = it & 7 ? it & 0xE0 | it << 1 & 0x1F : 0; if (dk(c)) f(); }
          if (canXet || ngu || dung) break;
        }
      } catch (e) {
        if (!(e instanceof LoiMay)) throw e;
        pc = e.loai === "khongThumb" ? pc : lenhDau; it = 0;
        loi(e);
      }
    }
  }
  let lenhDau = 0;
  function khoiDong(goc = he.vtor) {
    [treo, dangChay, uu, muc].forEach((x) => x.fill(0)); bat.fill(0); bat[2] = bat[3] = bat[11] = bat[14] = bat[15] = 1;
    Object.assign(he, { vtor: goc, nhom: 0, ccr: 0x200, shcsr: 0, cfsr: 0, hfsr: 0, scr: 0 });
    R.fill(0); it = ipsr = control = primask = faultmask = basepri = ngan = ngu = 0; dung = docQuyen = bienCo = false;
    R[13] = doc(goc, 4) & ~3; R[14] = -1; spKhac = 0; pc = (doc(goc + 4, 4) & ~1) >>> 0; canXet = true;
  }
  return {
    R, chay, khoiDong, doc, ghi, he, uu, bat, treo, dangChay, xoaKho,
    datTreo(n, v = 1) { treo[n] = v; if (v) { canXet = true; if (he.scr & 16) bienCo = true; } },
    // yêu cầu ngắt theo mức của ngoại vi (n: số ngắt ngoài, 0 là IRQ0)
    yeuCau(irq, v) { const n = irq + 16; if (muc[n] === v) return; muc[n] = v; if (v) { treo[n] = 1; canXet = true; if (he.scr & 16) bienCo = true; } },
    datSuKien() { bienCo = true; }, xetLai() { canXet = true; }, nhacDung() { den = ck; }, dungHan() { dung = true; },
    get pc() { return pc; }, get ck() { return ck; }, set ck(v) { ck = v; }, get ngu() { return ngu; }, get daDung() { return dung; }, get ipsr() { return ipsr; }, set cho(v) { cho = v; }, get lenh() { return lenhDau; },
  };
};
