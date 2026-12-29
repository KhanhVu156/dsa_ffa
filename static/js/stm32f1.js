// Ngoại vi của STM32F103C8 (Reference manual RM0008) cho mayArm: RCC, GPIO, AFIO, EXTI, NVIC, SysTick, DWT, USART1–3, TIM1–4, ADC1–2, I2C1–2, SPI1–2, DMA1, FLASH, IWDG, ITM.
// Chưa có: USB, CAN, RTC, CRC chỉ tính từ 32 bit. ng: phía mạch, do chay_firmware.js đưa vào (đặt chân, đọc mức, UART, I2C, SPI). Không đụng tới DOM.
globalThis.stm32f1 = ({ flash, ram, ng, bkpt, khoa, loi }) => {
  const A = 0, B = 16, C = 32, HSI = 8e6, HSE = 8e6;
  let cpu, hz = HSI, hclk = HSI, pclk1 = HSI, pclk2 = HSI, daRa = "";
  // ---------- Lịch sự kiện theo chu kỳ của CPU ----------
  const lich = new Map();
  let tiep = Infinity;
  const tinhTiep = () => { tiep = Infinity; for (const v of lich.values()) if (v[0] < tiep) tiep = v[0]; if (tiep < gioiHan) cpu.nhacDung(); };
  const hen = (khoaHen, sau, ham) => { lich.set(khoaHen, [cpu.ck + Math.max(1, Math.round(sau)), ham]); tinhTiep(); };
  const henLuc = (khoaHen, luc, ham) => { lich.set(khoaHen, [Math.max(cpu.ck + 1, Math.ceil(luc)), ham]); tinhTiep(); };
  const boHen = (khoaHen) => { if (lich.delete(khoaHen)) tinhTiep(); };
  let gioiHan = 0;

  const nhac = (vi, en) => ng.nhac(vi, en);
  const NEN = {};                                                   // thanh ghi chỉ cần nhớ: địa chỉ -> giá trị
  const TEN_APB2 = { 2: "GPIOA", 3: "GPIOB", 4: "GPIOC", 5: "GPIOD", 6: "GPIOE", 0: "AFIO", 9: "ADC1", 10: "ADC2", 11: "TIM1", 12: "SPI1", 14: "USART1" }, TEN_APB1 = { 0: "TIM2", 1: "TIM3", 2: "TIM4", 14: "SPI2", 17: "USART2", 18: "USART3", 21: "I2C1", 22: "I2C2" };

  // ---------- RCC ----------
  const rcc = { CR: 0x83, CFGR: 0, CIR: 0, APB2ENR: 0, APB1ENR: 0, AHBENR: 0x14, BDCR: 0, CSR: 0x0C000000 };
  const flashR = { ACR: 0x30, CR: 0x80, SR: 0, AR: 0, k: 0 };
  function tinhXung() {
    const nguon = rcc.CFGR >> 2 & 3, nhan = Math.min(16, (rcc.CFGR >> 18 & 15) + 2);
    const pll = (rcc.CFGR >> 16 & 1 ? HSE / (rcc.CFGR >> 17 & 1 ? 2 : 1) : HSI / 2) * nhan;
    const h = nguon === 2 ? pll : nguon === 1 ? HSE : HSI, a = rcc.CFGR >> 4 & 15, p = (x) => (x & 4 ? 2 << (x & 3) : 1);
    const moi = h / (a & 8 ? [2, 4, 8, 16, 64, 128, 256, 512][a & 7] : 1);
    if (h > 72e6) nhac(`Tần số hệ thống ${h / 1e6} MHz vượt mức 72 MHz của STM32F103; chip thật có thể chạy sai.`, `The system clock is ${h / 1e6} MHz, above the STM32F103's 72 MHz limit; a real chip may misbehave.`);
    const cho = flashR.ACR & 7, can = h > 48e6 ? 2 : h > 24e6 ? 1 : 0;
    if (cho < can) nhac(`FLASH_ACR.LATENCY đang là ${cho}, cần ${can} chu kỳ chờ ở ${h / 1e6} MHz. Chip thật sẽ đọc sai lệnh và treo.`, `FLASH_ACR.LATENCY is ${cho} but ${h / 1e6} MHz needs ${can} wait states. A real chip would fetch wrong instructions and crash.`);
    if (moi !== hclk) { timCap.forEach((f) => f()); ng.hz(moi); }
    hz = h; hclk = moi; pclk1 = hclk / p(rcc.CFGR >> 8 & 7); pclk2 = hclk / p(rcc.CFGR >> 11 & 7);
    timCap.forEach((f) => f());
  }
  const timCap = [];
  function rccDoc(o) { return [rcc.CR, rcc.CFGR, rcc.CIR, 0, 0, rcc.AHBENR, rcc.APB2ENR, rcc.APB1ENR, rcc.BDCR, rcc.CSR][o >> 2] ?? 0; }
  function rccGhi(o, v) {
    switch (o) {
      case 0: v = v & 0x010D00F9 | 2; v = v & 1 ? v | 2 : v & ~2; if (v & 1 << 16) v |= 1 << 17; if (v & 1 << 24) v |= 1 << 25; rcc.CR = v; break;       // HSERDY, PLLRDY bật ngay
      case 4: { const n = v & 3, san = n === 0 || (n === 1 ? rcc.CR >> 17 & 1 : n === 2 ? rcc.CR >> 25 & 1 : 0); rcc.CFGR = v & ~12 | (san ? n << 2 : rcc.CFGR & 12); tinhXung(); break; }
      case 8: rcc.CIR = v & 0x1F00; break;
      case 12: case 16: datLai(o, v); break;
      case 20: rcc.AHBENR = v; break; case 24: rcc.APB2ENR = v; break; case 28: rcc.APB1ENR = v; break;
      case 32: rcc.BDCR = v & 1 ? v | 2 : v & ~2; break;
      case 36: rcc.CSR = v & 1 << 24 ? 0 : rcc.CSR & 0xFC000000 | (v & 1 ? 3 : 0); break;
    }
  }
  function datLai(o, v) { if (o === 12) { for (let i = 0; i < 5; i++) if (v >> i + 2 & 1) gpio[i]?.lai(); if (v >> 11 & 1) tim[0].lai(); if (v >> 14 & 1) usart[0].lai(); if (v >> 12 & 1) spi[0].lai(); } else { for (let i = 0; i < 3; i++) if (v >> i & 1) tim[i + 1].lai(); if (v >> 17 & 1) usart[1].lai(); if (v >> 18 & 1) usart[2].lai(); if (v >> 14 & 1) spi[1].lai(); if (v >> 21 & 1) i2c[0].lai(); if (v >> 22 & 1) i2c[1].lai(); } }

  // ---------- GPIO, AFIO, EXTI ----------
  const afio = { EVCR: 0, MAPR: 0, EXTICR: [0, 0, 0, 0] }, exti = { IMR: 0, EMR: 0, RTSR: 0, FTSR: 0, PR: 0 };
  const JTAG = new Set([A + 13, A + 14, A + 15, B + 3, B + 4]);
  // chân đang do ngoại vi lái: số chân -> hàm trả về chế độ phía mạch, hoặc null nếu ngoại vi tự đặt lấy
  const chucNang = new Map();
  const gpio = [0, 1, 2, 3, 4].map((so) => {
    const g = { CRL: 0x44444444 | 0, CRH: 0x44444444 | 0, ODR: 0, LCKR: 0 };
    const cheDo = (i) => (i < 8 ? g.CRL >>> i * 4 : g.CRH >>> (i - 8) * 4) & 15;
    const swj = (n) => { const m = afio.MAPR >> 24 & 7; return n === A + 13 || n === A + 14 ? m < 4 : n === B + 4 ? m < 1 : JTAG.has(n) ? m < 2 : false; };
    g.ve = (i) => {
      const n = so * 16 + i, c = cheDo(i), mode = c & 3, cnf = c >> 2, v = g.ODR >> i & 1;
      if (swj(n)) { if (mode) nhac(`${"ABCDE"[so]}`.replace(/^/, "P") + `${i} đang là chân JTAG/SWD sau khi khởi động. Muốn dùng làm chân thường phải đổi SWJ_CFG trong AFIO_MAPR.`, `P${"ABCDE"[so]}${i} is a JTAG/SWD pin after reset. To use it as a normal pin, change SWJ_CFG in AFIO_MAPR.`); return; }
      if (!mode) return ng.dat(n, cnf === 0 ? { k: "adc", keo: 0 } : { k: "vao", keo: cnf === 2 ? (v ? 1 : -1) : 0 });
      if (cnf < 2) return ng.dat(n, { k: "ra", v, ho: cnf });
      const f = chucNang.get(n);
      if (f === undefined) return ng.dat(n, { k: "vao", keo: 0 });
      const m = f?.(); if (m) ng.dat(n, m);
    };
    g.veHet = () => { for (let i = 0; i < 16; i++) g.ve(i); };
    g.cheDo = cheDo;
    g.doc = (o) => { if (o === 8) { let r = 0; for (let i = 0; i < 16; i++) r |= (ng.co(so * 16 + i) ? ng.muc(so * 16 + i) : (cheDo(i) & 3 || cheDo(i) >> 2 === 2) ? g.ODR >> i & 1 : 0) << i; return r; } return o === 0 ? g.CRL : o === 4 ? g.CRH : o === 12 ? g.ODR : o === 24 ? g.LCKR : 0; };
    const ra = (v) => { const doi = g.ODR ^ v; g.ODR = v; for (let i = 0; i < 16; i++) if (doi >> i & 1) g.ve(i); };
    g.ghi = (o, v) => {
      if (o === 0 || o === 4) { const t = o ? "CRH" : "CRL", doi = g[t] ^ v; g[t] = v; for (let i = 0; i < 8; i++) if (doi >>> i * 4 & 15) g.ve(i + (o ? 8 : 0)); }
      else if (o === 12) ra(v & 0xFFFF);
      else if (o === 16) ra((g.ODR & ~(v >>> 16) | v) & 0xFFFF);
      else if (o === 20) ra(g.ODR & ~v & 0xFFFF);
      else if (o === 24) g.LCKR = v;
    };
    g.lai = () => { g.CRL = g.CRH = 0x44444444 | 0; g.ODR = 0; g.veHet(); };
    return g;
  });
  const veChan = (n) => gpio[n >> 4].ve(n & 15);
  const giuChan = (n, f) => { chucNang.set(n, f); veChan(n); };
  const nhaChan = (n) => { if (chucNang.delete(n)) veChan(n); };
  const cheChan = (n) => gpio[n >> 4].cheDo(n & 15);
  const nguonExti = (i) => (afio.EXTICR[i >> 2] >> (i & 3) * 4 & 15) * 16 + i;
  const IRQ_EXTI = (i) => (i < 5 ? 6 + i : i < 10 ? 23 : 40);
  function xetExti() {
    for (const [q, m] of [[6, 1], [7, 2], [8, 4], [9, 8], [10, 16], [23, 0x3E0], [40, 0xFC00]]) cpu.yeuCau(q, +!!(exti.PR & exti.IMR & m));
  }
  const ngheChan = () => { const s = new Set(); for (let i = 0; i < 16; i++) if ((exti.IMR | exti.EMR) >> i & 1 && (exti.RTSR | exti.FTSR) >> i & 1) s.add(nguonExti(i)); tim.forEach((t) => t.nghe(s)); ng.nghe(s); };
  // Một cạnh vừa xảy ra ở chân n, tại chu kỳ luc
  function canh(n, v, luc) {
    const i = n & 15;
    if (nguonExti(i) === n && (v ? exti.RTSR : exti.FTSR) >> i & 1) {
      if (exti.IMR >> i & 1) { exti.PR |= 1 << i; xetExti(); }
      if (exti.EMR >> i & 1) cpu.datSuKien();
    }
    tim.forEach((t) => t.canh(n, v, luc));
  }

  // ---------- DMA1 ----------
  const dma = { ISR: 0, k: Array.from({ length: 7 }, () => ({ CCR: 0, CNDTR: 0, CPAR: 0, CMAR: 0, n0: 0, p: 0, m: 0 })) };
  const xetDma = (i) => cpu.yeuCau(11 + i, +!!((dma.ISR >> i * 4 & 15) & (dma.k[i].CCR & 14)));
  // Ngoại vi xin một lượt chuyển ở kênh i (0 là kênh 1). Trả về true nếu có chuyển
  function dmaChuyen(i) {
    const k = dma.k[i];
    if (!(k.CCR & 1) || !k.CNDTR) return false;
    const cp = 1 << (k.CCR >> 8 & 3), cm = 1 << (k.CCR >> 10 & 3);
    try { if (k.CCR & 16) cpu.ghi(k.p, cp, cpu.doc(k.m, cm)); else cpu.ghi(k.m, cm, cpu.doc(k.p, cp)); } catch (e) { if (!e.loai) throw e; dma.ISR |= 9 << i * 4; k.CCR &= ~1; xetDma(i); return false; }
    if (k.CCR & 64) k.p += cp; if (k.CCR & 128) k.m += cm;
    k.CNDTR--;
    if (k.CNDTR === k.n0 >> 1) dma.ISR |= 5 << i * 4;
    if (!k.CNDTR) { dma.ISR |= 3 << i * 4; if (k.CCR & 32) { k.CNDTR = k.n0; k.p = k.CPAR; k.m = k.CMAR; } }
    xetDma(i);
    return true;
  }
  function dmaDoc(o) { if (o === 0) return dma.ISR; if (o < 8) return 0; const k = dma.k[(o - 8) / 20 | 0]; return k ? [k.CCR, k.CNDTR, k.CPAR, k.CMAR, 0][(o - 8) % 20 >> 2] : 0; }
  function dmaGhi(o, v) {
    if (o === 4) { for (let i = 0; i < 7; i++) { const b = v >>> i * 4 & 15; dma.ISR &= ~((b & 1 ? 15 : b) << i * 4); xetDma(i); } return; }
    if (o < 8) return;
    const i = (o - 8) / 20 | 0, k = dma.k[i];
    if (!k) return;
    switch ((o - 8) % 20 >> 2) {
      case 0: { const moi = v & 1 && !(k.CCR & 1); k.CCR = v; if (moi) { k.n0 = k.CNDTR; k.p = k.CPAR; k.m = k.CMAR; if (v & 0x4000) while (k.CNDTR && dmaChuyen(i)); else xinDma(); } xetDma(i); break; }
      case 1: if (!(k.CCR & 1)) k.CNDTR = k.n0 = v & 0xFFFF; break;
      case 2: k.CPAR = v >>> 0; break; case 3: k.CMAR = v >>> 0; break;
    }
  }
  const xinDma = () => { usart.forEach((u) => u.xin()); spi.forEach((u) => u.xin()); i2c.forEach((u) => u.xin()); };

  // ---------- USART ----------
  const CHAN_U = [() => (afio.MAPR & 4 ? [B + 6, B + 7] : [A + 9, A + 10]), () => [A + 2, A + 3], () => [B + 10, B + 11]];
  const usart = [0, 1, 2].map((so) => {
    const u = { SR: 0xC0, DR: 0, BRR: 0, CR1: 0, CR2: 0, CR3: 0, GTPR: 0, tam: null, dang: false, docSr: false }, irq = 37 + so, dTx = [3, 6, 1][so], dRx = [4, 5, 2][so];
    const baud = () => (so ? pclk1 : pclk2) / (u.BRR || 1), mot = () => hclk / baud() * (u.CR1 >> 12 & 1 ? 11 : 10);
    const xet = () => cpu.yeuCau(irq, +!!(u.SR & u.CR1 & 0xF0 || u.CR1 & 32 && u.SR & 8 || u.CR3 & 1 && u.SR & 14));
    let daMo = "";
    const mo = () => {
      const [tx, rx] = CHAN_U[so](), khoaMo = u.CR1 & 0x2000 && u.BRR ? `${Math.round(baud())} ${u.CR1 & 4 ? rx : -1} ${u.CR1 & 8 && cheChan(tx) >> 3 && cheChan(tx) & 3 ? tx : -1}` : "";
      if (khoaMo === daMo) return; daMo = khoaMo;
      if (khoaMo) { const [bd, r, t] = khoaMo.split(" ").map(Number); if (t >= 0) chucNang.set(t, null); ng.uMo(so, bd, r, t); }
    };
    u.mo = mo;
    const phat = () => {
      if (u.tam === null) { u.dang = false; u.SR |= 0x40; xet(); return; }
      const v = u.tam; u.tam = null; u.dang = true; u.SR |= 0x80; u.SR &= ~0x40;
      mo(); ng.uGui(so, v & 255); hen("utx" + so, mot(), phat);
      xet(); u.xin();
    };
    let dangXin = false;
    u.xin = () => { if (dangXin) return; dangXin = true; while (u.CR3 & 128 && u.CR1 & 0x2008 && u.SR & 0x80 && dmaChuyen(dTx)); dangXin = false; };
    u.nhan = (v) => {                                             // một byte vừa tới chân RX
      if (!(u.CR1 & 4) || !(u.CR1 & 0x2000)) return;
      if (u.SR & 32) u.SR |= 8; else { u.DR = v; u.SR |= 32; }
      if (u.CR3 & 64 && u.SR & 32) dmaChuyen(dRx);
      hen("uri" + so, mot(), () => { u.SR |= 16; xet(); });       // đường truyền rỗi một khung: cờ IDLE
      xet();
    };
    u.sanSang = () => (u.CR1 & 0x2004) === 0x2004 && !(u.SR & 32);
    u.motKhung = mot;
    u.doc = (o) => {
      if (o === 0) { u.docSr = true; return u.SR; }
      if (o === 4) { u.SR &= ~32; if (u.docSr) u.SR &= ~0x1F; u.docSr = false; xet(); return u.DR; }
      return [0, 0, u.BRR, u.CR1, u.CR2, u.CR3, u.GTPR][o >> 2] ?? 0;
    };
    u.ghi = (o, v) => {
      switch (o) {
        case 0: u.SR &= v | ~0x360; break;                          // xoá bằng cách ghi 0: CTS, LBD, TC, RXNE
        case 4: if ((u.CR1 & 0x2008) !== 0x2008) return; u.tam = v & 511; u.SR &= ~0xC0; if (!u.dang) phat(); break;
        case 8: u.BRR = v & 0xFFFF; mo(); break;
        case 12: u.CR1 = v; if (!(v & 0x2000)) { u.SR = 0xC0; u.dang = false; u.tam = null; boHen("utx" + so); } mo(); break;
        case 16: u.CR2 = v; break; case 20: u.CR3 = v; break; case 24: u.GTPR = v; break;
      }
      xet(); u.xin();
    };
    u.lai = () => { Object.assign(u, { SR: 0xC0, BRR: 0, CR1: 0, CR2: 0, CR3: 0, tam: null, dang: false }); boHen("utx" + so); boHen("uri" + so); daMo = ""; };
    return u;
  });

  // ---------- TIM ----------
  const CHAN_T = [
    () => ((afio.MAPR >> 6 & 3) === 3 ? [-1, -1, -1, -1] : [A + 8, A + 9, A + 10, A + 11]),
    () => { const r = afio.MAPR >> 8 & 3; return [r & 1 ? A + 15 : A, r & 1 ? B + 3 : A + 1, r & 2 ? B + 10 : A + 2, r & 2 ? B + 11 : A + 3]; },
    () => { const r = afio.MAPR >> 10 & 3; return r === 3 ? [C + 6, C + 7, C + 8, C + 9] : r === 2 ? [B + 4, B + 5, B, B + 1] : [A + 6, A + 7, B, B + 1]; },
    () => [B + 6, B + 7, B + 8, B + 9]];
  const tim = [0, 1, 2, 3].map((so) => {
    const t = { CR1: 0, CR2: 0, SMCR: 0, DIER: 0, SR: 0, CCMR: 0, CCER: 0, PSC: 0, ARR: 0xFFFF, RCR: 0, CCR: [0, 0, 0, 0], BDTR: 0, DCR: 0 };
    let psc = 0, arr = 0xFFFF, goc = 0, dem = 0, lap = 0, chan = [], hclkCu = HSI, huong = 0;
    const xungTim = () => (so ? (pclk1 === hclk ? pclk1 : pclk1 * 2) : (pclk2 === hclk ? pclk2 : pclk2 * 2)), buoc = () => (psc + 1) * hclk / xungTim();
    const chay = () => t.CR1 & 1 && !(t.SMCR & 7 && (t.SMCR & 7) < 4), enc = () => (t.SMCR & 7) >= 1 && (t.SMCR & 7) <= 3;
    const giua = () => t.CR1 >> 5 & 3;
    const xet = () => { const c = t.SR & t.DIER; if (so) cpu.yeuCau(27 + so, +!!(c & 0x5F)); else { cpu.yeuCau(25, +!!(c & 1)); cpu.yeuCau(27, +!!(c & 0x1E)); } };
    const cc = (i) => (t.CCMR >>> i * 8) & 255;
    const napBong = () => { if (psc !== t.PSC || arr !== t.ARR) { psc = t.PSC; arr = t.ARR; ve(); } };
    // đưa bộ đếm tới chu kỳ hiện tại: đặt cờ tràn và cờ so sánh đã đi qua
    function capNhat() {
      if (!chay()) return;
      const b = buoc(), d = Math.floor((cpu.ck - goc) / b);
      if (d <= 0) return;
      goc += d * b;
      const mo = arr + 1, tong = dem + d, cu = dem;
      if (!arr) return;
      for (let i = 0; i < 4; i++) if (!(cc(i) & 3) && t.CCR[i] <= arr) { const x = t.CCR[i]; if (tong >= mo ? x > cu || x <= tong - mo || tong >= 2 * mo : x > cu && x <= tong) t.SR |= 2 << i; }
      if (tong >= mo) {
        dem = tong % mo;
        lap -= Math.floor(tong / mo);
        if (lap < 0) { lap = t.RCR & 255; tran(); }
      } else dem = tong;
    }
    function tran() {
      if (!(t.CR1 & 2)) { t.SR |= 1; if (t.DIER & 256) dmaChuyen([4, 1, 2, 6][so]); if ((t.CR2 >> 4 & 7) === 2) adc.forEach((a) => a.kich(so)); }
      napBong();
      if (t.CR1 & 8) { t.CR1 &= ~1; ve(); }
    }
    // hẹn sự kiện kế tiếp chỉ khi có người chờ (ngắt, DMA, TRGO, một nhịp)
    function henTiep() {
      boHen("tim" + so);
      if (!chay() || !arr) return;
      const b = buoc(); let gan = Infinity;
      if (t.DIER & 0x101 && !(t.CR1 & 2) || t.CR1 & 8 || (t.CR2 >> 4 & 7) === 2) gan = arr + 1 - dem;
      for (let i = 0; i < 4; i++) if (t.DIER >> i + 1 & 1 && t.CCR[i] <= arr) { const d = t.CCR[i] - dem; gan = Math.min(gan, d > 0 ? d : d + arr + 1); }
      if (gan < Infinity) henLuc("tim" + so, goc + gan * b, () => { capNhat(); xet(); henTiep(); });
    }
    // chế độ phía mạch của kênh i
    function raKenh(i, dao) {
      const m = cc(i) >> 4 & 7, bat = !!(t.CR1 & 1), f = xungTim() / (psc + 1) / (arr + 1) / (giua() ? 2 : 1), cuc = t.CCER >> i * 4 + (dao ? 3 : 1) & 1;
      let d = Math.min(1, t.CCR[i] / (arr + (giua() ? 0 : 1)));
      if (m === 3) return bat && f > 0 ? { k: "pwm", duty: 0.5, f: f / 2, t0: ng.gio() } : { k: "ra", v: cuc, ho: 0 };
      if (m === 4 || m === 5) d = m - 4; else if (m === 7) d = 1 - d; else if (m !== 6) d = 0;
      if (cuc) d = 1 - d; if (dao) d = 1 - d;
      if (m === 4 || m === 5 || !bat || d <= 0 || d >= 1 || !(f < 4e7)) return { k: "ra", v: +(d >= 0.5), ho: 0 };
      // PWM2 hoặc đảo cực: xung cao nằm cuối chu kỳ
      const lech = (m === 7) !== !!cuc ? (1 - d) / f : 0;
      return { k: "pwm", duty: d, f, t0: ng.gio() - dem / (arr + 1) / f + lech };
    }
    function ve() {
      const moi = [], cap = CHAN_T[so](), chinh = so || t.BDTR & 0x8000;
      for (let i = 0; i < 4; i++) {
        if (cap[i] >= 0 && t.CCER >> i * 4 & 1 && !(cc(i) & 3) && chinh) moi.push([cap[i], () => raKenh(i, false)]);
        if (!so && i < 3 && t.CCER >> i * 4 + 2 & 1 && chinh) moi.push([B + 13 + i, () => raKenh(i, true)]);
      }
      for (const n of chan) if (!moi.some(([m]) => m === n)) nhaChan(n);
      chan = moi.map(([n]) => n);
      for (const [n, f] of moi) giuChan(n, f);
    }
    t.ve = ve;
    timCap.push(() => { capNhat(); hclkCu = hclk; if (chay()) { goc = cpu.ck; ve(); henTiep(); } });
    t.nghe = (s) => { if (enc()) s.add(CHAN_T[so]()[0]).add(CHAN_T[so]()[1]); for (let i = 0; i < 4; i++) if (t.CCER >> i * 4 & 1 && cc(i) & 3) { const k = (cc(i) & 3) === 2 ? i ^ 1 : i, n = CHAN_T[so]()[k]; if (n >= 0) s.add(n); } };
    t.canh = (n, v, luc) => {
      const cap = CHAN_T[so](), k = cap.indexOf(n);
      if (k < 0) return;
      if (enc() && t.CR1 & 1 && k < 2) {
        const che = t.SMCR & 7;
        if (che === 3 || che === 2 && k === 0 || che === 1 && k === 1) {
          const m0 = (k ? ng.muc(cap[0]) : v) ^ (t.CCER >> 1 & 1), m1 = (k ? v : ng.muc(cap[1])) ^ (t.CCER >> 5 & 1), len = k ? m1 === m0 : m0 !== m1;
          huong = len ? 0 : 1; dem = len ? (dem >= arr ? 0 : dem + 1) : dem ? dem - 1 : arr;
        }
      }
      for (let i = 0; i < 4; i++) {
        const s = cc(i) & 3;
        if (!s || !(t.CCER >> i * 4 & 1) || (s === 2 ? i ^ 1 : i) !== k || v !== (t.CCER >> i * 4 + 1 & 1 ? 0 : 1)) continue;
        capNhat();
        const lui = chay() ? Math.max(0, Math.round((cpu.ck - luc) / buoc())) : 0;
        t.CCR[i] = ((dem - lui) % (arr + 1) + arr + 1) % (arr + 1);
        if (t.SR >> i + 1 & 1) t.SR |= 0x200 << i; t.SR |= 2 << i;
      }
      if ((t.SMCR & 7) === 4 && (t.SMCR >> 4 & 7) === 5 + k && v) { capNhat(); dem = 0; goc = cpu.ck; t.SR |= 65; henTiep(); }        // xoá bộ đếm theo cạnh (đo PWM)
      xet();
    };
    t.doc = (o) => {
      switch (o) {
        case 0: capNhat(); return t.CR1 & ~16 | (enc() ? huong << 4 : 0); case 4: return t.CR2; case 8: return t.SMCR; case 12: return t.DIER;
        case 16: capNhat(); xet(); henTiep(); return t.SR; case 24: return t.CCMR & 0xFFFF; case 28: return t.CCMR >>> 16; case 32: return t.CCER;
        case 36: capNhat(); if (giua()) { const p = arr || 1; return dem > p ? 2 * p - dem : dem; } return dem;
        case 40: return t.PSC; case 44: return t.ARR; case 48: return t.RCR; case 68: return t.BDTR; case 72: return t.DCR;
      }
      if (o >= 52 && o < 68) { const i = o - 52 >> 2; if (cc(i) & 3) { t.SR &= ~(2 << i); xet(); } return t.CCR[i]; }
      return 0;
    };
    t.ghi = (o, v) => {
      capNhat();
      switch (o) {
        case 0: { const moi = v & 1 && !(t.CR1 & 1); t.CR1 = v & 0x3FF; if (moi) goc = cpu.ck; ve(); break; }
        case 4: t.CR2 = v; break; case 8: t.SMCR = v; ngheChan(); break; case 12: t.DIER = v; break;
        case 16: t.SR &= v; break;
        case 20: if (v & 1) { dem = 0; goc = cpu.ck; lap = t.RCR & 255; psc = t.PSC; arr = t.ARR; if (!(t.CR1 & 4)) t.SR |= 1; if ((t.CR2 >> 4 & 7) === 0) adc.forEach((a) => a.kich(so)); ve(); } t.SR |= v & 0x5E; break;
        case 24: t.CCMR = t.CCMR & 0xFFFF0000 | v & 0xFFFF; ve(); ngheChan(); break; case 28: t.CCMR = t.CCMR & 0xFFFF | v << 16; ve(); ngheChan(); break;
        case 32: t.CCER = v; ve(); ngheChan(); break; case 36: dem = Math.min(v & 0xFFFF, 0xFFFF); goc = cpu.ck; break;
        case 40: t.PSC = v & 0xFFFF; if (!(t.CR1 & 1)) break; break;
        case 44: t.ARR = v & 0xFFFF; if (!(t.CR1 & 128)) { arr = t.ARR; ve(); } break;
        case 48: t.RCR = v & 255; break; case 68: t.BDTR = v; ve(); break; case 72: t.DCR = v; break;
        default: if (o >= 52 && o < 68) { const i = o - 52 >> 2; if (t.CCR[i] !== (v & 0xFFFF)) { t.CCR[i] = v & 0xFFFF; if (chan.length) ve(); } }
      }
      xet(); henTiep();
    };
    t.lai = () => { boHen("tim" + so); Object.assign(t, { CR1: 0, CR2: 0, SMCR: 0, DIER: 0, SR: 0, CCMR: 0, CCER: 0, PSC: 0, ARR: 0xFFFF, RCR: 0, CCR: [0, 0, 0, 0], BDTR: 0 }); psc = 0; arr = 0xFFFF; dem = 0; ve(); };
    return t;
  });

  // ---------- ADC ----------
  const adc = [0, 1].map((so) => {
    const a = { SR: 0, CR1: 0, CR2: 0, SMPR1: 0, SMPR2: 0, SQR1: 0, SQR2: 0, SQR3: 0, JSQR: 0, DR: 0, JOFR: [0, 0, 0, 0], HTR: 0xFFF, LTR: 0, JDR: [0, 0, 0, 0] }, MAU = [1.5, 7.5, 13.5, 28.5, 41.5, 55.5, 71.5, 239.5];
    let vong = 0, dang = false;
    const xet = () => cpu.yeuCau(18, +!!adc.some((x) => x.SR & 2 && x.CR1 & 32 || x.SR & 4 && x.CR1 & 128));
    const nhip = (k) => { const s = (k > 9 ? a.SMPR1 >> (k - 10) * 3 : a.SMPR2 >> k * 3) & 7, f = pclk2 / ((rcc.CFGR >> 14 & 3) * 2 + 2); if (f > 14e6) nhac(`Xung ADC ${f / 1e6} MHz vượt mức 14 MHz. Tăng bộ chia ADCPRE trong RCC_CFGR.`, `The ADC clock is ${f / 1e6} MHz, above the 14 MHz limit. Raise the ADCPRE divider in RCC_CFGR.`); return (MAU[s] + 12.5) * hclk / f; };
    const kenh = (i) => (i < 6 ? a.SQR3 >> i * 5 : i < 12 ? a.SQR2 >> (i - 6) * 5 : a.SQR1 >> (i - 12) * 5) & 31, soKenh = () => (a.CR1 & 256 ? (a.SQR1 >> 20 & 15) + 1 : 1);
    const doVon = (k) => (k === 16 ? 1.43 : k === 17 ? 1.2 : ng.von(k < 8 ? A + k : k < 10 ? B + k - 8 : C + k - 10));
    const giaTri = (k) => { const v = Math.max(0, Math.min(4095, Math.round(doVon(k) / 3.3 * 4095))); return a.CR2 & 2048 ? v << 4 : v; };
    const mot = () => {
      const k = kenh(vong);
      hen("adc" + so, nhip(k), () => {
        if (!(a.CR2 & 1)) { dang = false; return; }
        a.DR = giaTri(k); vong++;
        const het = vong >= soKenh();
        if (a.CR2 & 256 && !so) { a.SR |= 2; dmaChuyen(0); a.SR &= ~2; if (het) a.SR |= 2; } else if (het || !(a.CR1 & 256)) a.SR |= 2;
        xet();
        if (het) vong = 0;
        if (!het || a.CR2 & 2) mot(); else dang = false;
      });
    };
    const batDau = () => { if (!(a.CR2 & 1)) return; a.SR |= 16; vong = 0; dang = true; mot(); };
    a.kich = (t) => { if (a.CR2 >> 20 & 1 && !dang && ((a.CR2 >> 17 & 7) === 4 && t === 2)) batDau(); };                 // TIM3_TRGO
    a.doc = (o) => {
      if (o === 76) { a.SR &= ~2; xet(); return so ? a.DR : a.DR; }
      if (o === 0) return a.SR; if (o >= 20 && o < 36) return a.JOFR[o - 20 >> 2]; if (o >= 60 && o < 76) { a.SR &= ~4; return a.JDR[o - 60 >> 2]; }
      return { 4: a.CR1, 8: a.CR2, 12: a.SMPR1, 16: a.SMPR2, 36: a.HTR, 40: a.LTR, 44: a.SQR1, 48: a.SQR2, 52: a.SQR3, 56: a.JSQR }[o] ?? 0;
    };
    a.ghi = (o, v) => {
      switch (o) {
        case 0: a.SR &= v; xet(); return; case 4: a.CR1 = v; xet(); return;
        case 8: {
          const cu = a.CR2; a.CR2 = v & ~0x60000C;                    // CAL, RSTCAL xong ngay
          if (v & 1 && cu & 1 && !((v ^ cu) & ~0x40000F) && !(v & 0x40000C)) batDau();       // ghi ADON lần hai
          else if (v & 1 << 22 && (v >> 17 & 7) === 7 && v >> 20 & 1) batDau();
          if (v & 1 << 21 && v >> 15 & 1) { const n = (a.JSQR >> 20 & 3) + 1; hen("adj" + so, nhip(0) * n, () => { for (let i = 0; i < n; i++) a.JDR[i] = giaTri(a.JSQR >> (4 - n + i) * 5 & 31); a.SR |= 12; xet(); }); }
          if (!(v & 1)) { boHen("adc" + so); dang = false; }
          return;
        }
        case 12: a.SMPR1 = v; return; case 16: a.SMPR2 = v; return; case 36: a.HTR = v; return; case 40: a.LTR = v; return;
        case 44: a.SQR1 = v; return; case 48: a.SQR2 = v; return; case 52: a.SQR3 = v; return; case 56: a.JSQR = v; return;
      }
    };
    return a;
  });

  // ---------- SPI ----------
  const CHAN_S = [() => (afio.MAPR & 1 ? [B + 3, B + 4, B + 5] : [A + 5, A + 6, A + 7]), () => [B + 13, B + 14, B + 15]];
  const spi = [0, 1].map((so) => {
    const u = { CR1: 0, CR2: 0, SR: 2, DR: 0, CRCPR: 7 }, dRx = so ? 3 : 1, dTx = so ? 4 : 2;
    let tam = null, dang = false, daMo = "";
    const xet = () => cpu.yeuCau(35 + so, +!!(u.SR & 1 && u.CR2 & 64 || u.SR & 2 && u.CR2 & 128 || u.SR & 0x70 && u.CR2 & 32));
    const dao = (v, n) => { let r = 0; for (let i = 0; i < n; i++) r = r << 1 | v >> i & 1; return r; };
    const xong = () => { if (!dang && tam !== null) gui(); };
    function gui() {
      const v0 = tam, n = u.CR1 & 2048 ? 16 : 8, f = (so ? pclk1 : pclk2) / (2 << (u.CR1 >> 3 & 7)), [ck, mi, mo] = CHAN_S[so](), khoaMo = `${ck} ${f} ${u.CR1 & 3}`;
      tam = null; dang = true; u.SR = u.SR & ~2 | 0x82;
      for (const c of [ck, mo]) if ((cheChan(c) & 11) < 9) nhac("Chân SCK hoặc MOSI chưa đặt ở chế độ ra của ngoại vi (alternate function), nên SPI không ra tới mạch.", "SCK or MOSI is not configured as an alternate-function output, so SPI never reaches the circuit.");
      if (khoaMo !== daMo) { daMo = khoaMo; [ck, mo].forEach((c) => chucNang.set(c, null)); ng.sMo(ck, mi, mo, f, u.CR1 >> 1 & 1 ? 2 | u.CR1 & 1 : u.CR1 & 1); }
      let v = u.CR1 & 128 ? dao(v0, n) : v0, r = n === 16 ? ng.sGui(v >> 8 & 255) << 8 | ng.sGui(v & 255) : ng.sGui(v & 255);
      if (u.CR1 & 128) r = dao(r, n);
      henLuc("spi" + so, ng.ck(), () => { dang = false; if (u.SR & 1) u.SR |= 64; else { u.DR = r; u.SR |= 1; } if (u.CR2 & 1) dmaChuyen(dRx); if (tam !== null) gui(); else u.SR &= ~0x80; xet(); u.xin(); });
      xet();
    }
    let dangXin = false;
    u.xin = () => { if (dangXin) return; dangXin = true; while (u.CR2 & 2 && u.CR1 & 64 && u.SR & 2 && tam === null && dmaChuyen(dTx)); dangXin = false; };
    u.doc = (o) => { if (o === 12) { u.SR &= ~0x41; xet(); return u.DR; } return { 0: u.CR1, 4: u.CR2, 8: u.SR, 16: u.CRCPR }[o] ?? 0; };
    u.ghi = (o, v) => {
      if (o === 0) { u.CR1 = v; if ((v & 0x44) === 0x44 && v & 0x200 && !(v & 0x100)) u.SR |= 32; } else if (o === 4) u.CR2 = v & 0xE7;
      else if (o === 12 && u.CR1 & 64) { tam = v & (u.CR1 & 2048 ? 0xFFFF : 255); u.SR &= ~2; xong(); }
      xet(); u.xin();
    };
    u.veBus = () => { daMo = ""; };
    u.lai = () => { Object.assign(u, { CR1: 0, CR2: 0, SR: 2, DR: 0 }); tam = null; dang = false; boHen("spi" + so); daMo = ""; };
    return u;
  });

  // ---------- I2C (chủ) ----------
  const CHAN_I = [() => (afio.MAPR & 2 ? [B + 9, B + 8] : [B + 7, B + 6]), () => [B + 11, B + 10]];
  const i2c = [0, 1].map((so) => {
    const u = { CR1: 0, CR2: 0, OAR1: 0, OAR2: 0, DR: 0, SR1: 0, SR2: 0, CCR: 0, TRISE: 2 }, irqE = 31 + so * 2, dTx = so ? 3 : 5, dRx = so ? 4 : 6;
    let daMo = "", che = "", tam = null, dang = false, trongDich = null, docSr1 = false, choDung = false, soByte = 0, phaiBat = false;
    // che: "" rỗi, "sb" đã phát START, "gui" phát dữ liệu, "nhan" nhận dữ liệu
    const xet = () => { cpu.yeuCau(irqE, +!!(u.CR2 & 512 && (u.SR1 & 0x1F || u.CR2 & 1024 && u.SR1 & 0xC0))); cpu.yeuCau(irqE + 1, +!!(u.CR2 & 256 && u.SR1 & 0xFF00)); };
    const sau = (ham) => henLuc("i2c" + so, ng.ck(), () => { ham(); xet(); u.xin(); });
    const mo = () => {
      const [sda, scl] = CHAN_I[so](), f = pclk1 / (u.CCR & 0x8000 ? (u.CCR & 0x4000 ? 25 : 3) * (u.CCR & 0xFFF || 1) : 2 * (u.CCR & 0xFFF || 1)), khoaMo = `${sda} ${Math.round(f)}`;
      for (const c of [sda, scl]) if (cheChan(c) >> 2 !== 3 || !(cheChan(c) & 3)) nhac("Chân SDA, SCL của I2C phải đặt ở chế độ alternate function open-drain.", "I2C SDA and SCL must be configured as alternate-function open-drain.");
      if (khoaMo !== daMo) { daMo = khoaMo; [sda, scl].forEach((c) => chucNang.set(c, null)); ng.iMo(sda, scl, f); }
    };
    const dungBus = () => { choDung = false; u.CR1 &= ~512; ng.iDung(); che = ""; u.SR2 = 0; dang = false; if (phaiBat) batDau(); };
    const batDau = () => { phaiBat = false; mo(); u.CR1 &= ~256; che = "sb"; u.SR2 = 3; dang = false; u.SR1 &= ~0x84; hen("i2c" + so, hclk * 5e-6, () => { u.SR1 |= 1; xet(); }); };
    function gui(v) {
      dang = true; u.SR1 |= 0x80; u.SR1 &= ~4;
      const nack = ng.iGhi(v);
      sau(() => { dang = false; if (nack) { u.SR1 |= 1024; u.SR1 &= ~0x80; } else if (tam !== null) { const x = tam; tam = null; gui(x); } else u.SR1 |= 0x84; if (!dang) { if (choDung) dungBus(); else if (phaiBat) batDau(); } });
    }
    function nhan() {
      if (che !== "nhan" || dang) return;
      dang = true; soByte++;
      const v = ng.iDoc8(), pos = u.CR1 & 2048 && soByte === 1;
      sau(() => {
        const ack = pos ? 1 : u.CR1 >> 10 & 1;
        ng.iAck(ack); dang = false;
        if (u.SR1 & 64) { trongDich = v; u.SR1 |= 4; } else { u.DR = v; u.SR1 |= 64; if (u.CR2 & 2048) dmaChuyen(dRx); }
        if (!ack) { che = "xong"; if (choDung) dungBus(); else if (phaiBat) batDau(); }
        else if (choDung) dungBus();
        else if (trongDich === null) nhan();
      });
    }
    let dangXin = false;
    u.xin = () => { if (dangXin) return; dangXin = true; while (u.CR2 & 2048 && che === "gui" && u.SR1 & 0x80 && !(u.SR1 & 2) && tam === null && dmaChuyen(dTx)); dangXin = false; };
    u.doc = (o) => {
      switch (o) {
        case 20: docSr1 = true; return u.SR1;
        case 24: { const v = u.SR2; if (docSr1 && u.SR1 & 2) { u.SR1 &= ~2; docSr1 = false; if (che === "gui") u.SR1 |= 0x80; if (che === "nhan") { soByte = 0; nhan(); } if (che === "gui" && choDung) dungBus(); xet(); u.xin(); } return v; }
        case 16: { const v = u.DR; u.SR1 &= ~0x44; if (trongDich !== null) { u.DR = trongDich; trongDich = null; u.SR1 |= 64; if (che === "nhan") nhan(); } xet(); return v; }
      }
      return { 0: u.CR1, 4: u.CR2, 8: u.OAR1, 12: u.OAR2, 28: u.CCR, 32: u.TRISE }[o] ?? 0;
    };
    u.ghi = (o, v) => {
      switch (o) {
        case 0: {
          if (v & 0x8000) { u.lai(); u.CR1 = 0x8000; return; }
          u.CR1 = v & 0xFFFF;
          if (!(v & 1)) { u.SR1 = 0; u.SR2 = 0; if (che && che !== "") { ng.iDung(); che = ""; } break; }
          if (v & 512) { if (che === "" || che === "sb") u.CR1 &= ~512; else { choDung = true; if (!dang && !(che === "nhan" && u.SR1 & 2) && !(che === "nhan" && trongDich === null && !(u.SR1 & 64))) { if (che === "nhan" && trongDich !== null) { choDung = false; ng.iAck(0); } dungBus(); } } }
          if (v & 256) { if (dang || choDung) phaiBat = true; else if (che !== "sb") batDau(); }
          break;
        }
        case 4: u.CR2 = v; break; case 8: u.OAR1 = v; break; case 12: u.OAR2 = v; break; case 28: u.CCR = v; daMo = ""; break; case 32: u.TRISE = v; break;
        case 16:
          v &= 255;
          if (u.SR1 & 1) {                                              // địa chỉ
            u.SR1 &= ~1; const r = ng.iBat(v);
            sau(() => { if (r === 1) { u.SR1 |= 1024; che = "gui"; } else if (r) { u.SR1 |= 512; nhac("Bus I2C không lên mức cao được: thiếu điện trở kéo lên ở SDA hoặc SCL.", "The I2C bus never goes high: pull-up resistors are missing on SDA or SCL."); che = "sb"; } else { u.SR1 |= 2; che = v & 1 ? "nhan" : "gui"; u.SR2 = 3 | (v & 1 ? 0 : 4); } });
          } else if (che === "gui") { u.SR1 &= ~4; if (dang) { tam = v; u.SR1 &= ~0x80; } else gui(v); }
          break;
        case 20: u.SR1 &= v | ~0xDF00; if (!(u.SR1 & 1024) && choDung) dungBus(); break;
      }
      xet(); u.xin();
    };
    u.lai = () => { boHen("i2c" + so); if (che && che !== "sb") ng.iDung(); Object.assign(u, { CR1: 0, CR2: 0, DR: 0, SR1: 0, SR2: 0, CCR: 0, TRISE: 2 }); che = daMo = ""; tam = trongDich = null; dang = choDung = phaiBat = false; };
    return u;
  });

  // ---------- Lõi: SysTick, NVIC, SCB, DWT ----------
  const st = { CTRL: 0, LOAD: 0, goc: 0, dem: 0 };
  let demer = 0, dwtCtrl = 0x40000000, dwtGoc = 0;
  const stBuoc = () => (st.CTRL & 4 ? 1 : 8);
  const stVal = () => { if (!(st.CTRL & 1)) return st.dem; const n = st.LOAD + 1, d = Math.floor((cpu.ck - st.goc) / stBuoc()); return st.LOAD ? ((st.dem - d) % n + n) % n : 0; };
  function stHen() {
    boHen("systick");
    if (!(st.CTRL & 1) || !st.LOAD) return;
    const v = stVal() || st.LOAD + 1;
    hen("systick", v * stBuoc(), () => { st.dem = 0; st.goc = cpu.ck; st.CTRL |= 0x10000; if (st.CTRL & 2) cpu.datTreo(15); stHen(); });
  }
  function loiDoc(a, n) {
    const w = (a & ~3) >>> 0;
    let v = 0;
    if (w === 0xE000E010) { v = st.CTRL; st.CTRL &= ~0x10000; if (n !== 4) return v >>> (a & 3) * 8; return v; }
    if (w === 0xE000E014) v = st.LOAD; else if (w === 0xE000E018) v = stVal(); else if (w === 0xE000E01C) v = 0x40000000 | 8999;
    else if (w >= 0xE000E100 && w < 0xE000E400) { const o = w - 0xE000E100, m = o >> 7, g = [cpu.bat, cpu.bat, cpu.treo, cpu.treo, cpu.dangChay][m]; if (g) for (let i = 0; i < 32; i++) v |= (g[16 + (o & 127) * 8 + i] ?? 0) << i; }
    else if (w >= 0xE000E400 && w < 0xE000E500) for (let i = 0; i < 4; i++) v |= (cpu.uu[16 + w - 0xE000E400 + i] ?? 0) << i * 8;
    else if (w >= 0xE000ED18 && w < 0xE000ED24) for (let i = 0; i < 4; i++) v |= cpu.uu[4 + w - 0xE000ED18 + i] << i * 8;
    else {
      const h = cpu.he;
      v = { 0xE000ED00: 0x411FC231, 0xE000ED04: cpu.ipsr | (cpu.treo[15] ? 1 << 26 : 0) | (cpu.treo[14] ? 1 << 28 : 0) | choNgat() << 12, 0xE000ED08: h.vtor, 0xE000ED0C: 0xFA050000 | h.nhom << 8, 0xE000ED10: h.scr, 0xE000ED14: h.ccr, 0xE000ED24: h.shcsr, 0xE000ED28: h.cfsr, 0xE000ED2C: h.hfsr, 0xE000ED34: h.bfar, 0xE000ED38: h.bfar,
        0xE000EDFC: demer, 0xE0001000: dwtCtrl, 0xE0001004: dwtCtrl & 1 ? cpu.ck - dwtGoc : dwtGoc, 0xE0042000: 0x20036410, 0xE0000E00: 1, 0xE0000E80: 0x10001 }[w] ?? NEN[w] ?? 0;
      if (w < 0xE0000100) v = 1;                                      // cổng ITM luôn sẵn sàng
    }
    v |= 0;
    return n === 4 ? v : v >>> (a & 3) * 8 & (n === 2 ? 0xFFFF : 255);
  }
  const choNgat = () => { for (let i = 2; i < 76; i++) if (cpu.treo[i] && cpu.bat[i]) return i; return 0; };
  function loiGhi(a, n, v) {
    if (a >= 0xE000E400 && a < 0xE000E500) { for (let i = 0; i < n; i++) if (16 + a - 0xE000E400 + i < 76) cpu.uu[16 + a - 0xE000E400 + i] = v >>> i * 8 & 0xF0; return cpu.xetLai(); }
    if (a >= 0xE000ED18 && a < 0xE000ED24) { for (let i = 0; i < n; i++) cpu.uu[4 + a - 0xE000ED18 + i] = v >>> i * 8 & 0xF0; return cpu.xetLai(); }
    if (a >= 0xE000E100 && a < 0xE000E300) {
      const o = a - 0xE000E100, m = o >> 7;
      for (let i = 0; i < 32; i++) if (v >>> i & 1) { const k = 16 + (o & 127) * 8 + i; if (k < 76) { if (m < 2) cpu.bat[k] = m ? 0 : 1; else cpu.treo[k] = m === 2 ? 1 : 0; } }
      return cpu.xetLai();
    }
    if (a < 0xE0000100) { ng.in(n === 1 ? String.fromCharCode(v & 255) : n === 4 ? [0, 8, 16, 24].map((s) => v >>> s & 255).filter(Boolean).map((c) => String.fromCharCode(c)).join("") : String.fromCharCode(v & 255, v >> 8 & 255)); return; }
    const h = cpu.he;
    switch (a) {
      case 0xE000E010: { const d = stVal(); st.dem = d; st.goc = cpu.ck; st.CTRL = v & 7; stHen(); return; }
      case 0xE000E014: st.LOAD = v & 0xFFFFFF; stHen(); return;
      case 0xE000E018: st.dem = 0; st.goc = cpu.ck; st.CTRL &= ~0x10000; stHen(); return;
      case 0xE000ED04: if (v & 1 << 28) cpu.datTreo(14); if (v & 1 << 27) cpu.datTreo(14, 0); if (v & 1 << 26) cpu.datTreo(15); if (v & 1 << 25) cpu.datTreo(15, 0); if (v >>> 31) cpu.datTreo(2); return;
      case 0xE000ED08: h.vtor = v & 0x3FFFFF80; return;
      case 0xE000ED0C: if (v >>> 16 !== 0x5FA) return; h.nhom = v >> 8 & 7; if (v & 5) khoiDongLai(1 << 28); else cpu.xetLai(); return;
      case 0xE000ED10: h.scr = v; return; case 0xE000ED14: h.ccr = v; return;
      case 0xE000ED24: h.shcsr = v; cpu.bat[4] = v >> 16 & 1; cpu.bat[5] = v >> 17 & 1; cpu.bat[6] = v >> 18 & 1; return;
      case 0xE000ED28: h.cfsr &= ~v; return; case 0xE000ED2C: h.hfsr &= ~v; return;
      case 0xE000EDFC: demer = v; return; case 0xE0001000: if ((v ^ dwtCtrl) & 1) dwtGoc = v & 1 ? cpu.ck - dwtGoc : cpu.ck - dwtGoc; dwtCtrl = v; return;
      case 0xE0001004: dwtGoc = dwtCtrl & 1 ? cpu.ck - (v >>> 0) : v >>> 0; return;
      case 0xE000EF00: if ((v & 255) < 60) cpu.datTreo(16 + (v & 255)); return;
    }
    NEN[a] = v;
  }

  // ---------- Watchdog độc lập ----------
  const wd = { PR: 0, RLR: 0xFFF, chay: false, mo: false };
  const wdHen = () => { if (wd.chay) hen("iwdg", (wd.RLR + 1) * (4 << wd.PR) / 40e3 * hclk, () => { nhac("Watchdog IWDG hết giờ vì chương trình không ghi 0xAAAA vào IWDG_KR kịp, nên chip khởi động lại.", "The IWDG watchdog expired because the program did not write 0xAAAA to IWDG_KR in time, so the chip reset."); khoiDongLai(1 << 29); }); };
  let CRC = 0xFFFFFFFF;
  let soLanLai = 0;
  function khoiDongLai(co) {
    soLanLai++; lich.clear();
    [...gpio, ...usart, ...tim, ...spi, ...i2c].forEach((x) => x.lai());
    Object.assign(rcc, { CR: 0x83, CFGR: 0, APB2ENR: 0, APB1ENR: 0, AHBENR: 0x14, CSR: rcc.CSR | co | 1 << 26 });
    Object.assign(exti, { IMR: 0, EMR: 0, RTSR: 0, FTSR: 0, PR: 0 }); afio.MAPR = 0; afio.EXTICR.fill(0); st.CTRL = 0; wd.chay = false; wd.PR = 0; wd.RLR = 0xFFF; flashR.ACR = 0x30;
    dma.ISR = 0; dma.k.forEach((k) => { k.CCR = 0; }); adc.forEach((a) => { a.CR2 = a.SR = a.CR1 = 0; });
    tinhXung(); cpu.khoiDong(0x08000000); cpu.nhacDung();
  }

  // ---------- Bản đồ địa chỉ ----------
  const VUNG = new Map([[0x40021000, ["", rccDoc, rccGhi]], [0x40020000, ["", dmaDoc, dmaGhi]],
    [0x40010000, ["2.0", (o) => (o === 0 ? afio.EVCR : o === 4 ? afio.MAPR & ~0x7000000 : afio.EXTICR[o - 8 >> 2] ?? 0), (o, v) => { if (o === 0) afio.EVCR = v; else if (o === 4) { afio.MAPR = v; tim.forEach((t) => t.ve()); usart.forEach((u) => u.mo()); [A + 13, A + 14, A + 15, B + 3, B + 4].forEach(veChan); } else if (o < 24) afio.EXTICR[o - 8 >> 2] = v; ngheChan(); }]],
    [0x40010400, ["", (o) => [exti.IMR, exti.EMR, exti.RTSR, exti.FTSR, 0, exti.PR][o >> 2] ?? 0, (o, v) => { const t = ["IMR", "EMR", "RTSR", "FTSR"][o >> 2]; if (t) exti[t] = v; else if (o === 16) exti.PR |= v & exti.IMR; else if (o === 20) exti.PR &= ~v; ngheChan(); xetExti(); }]],
    [0x40022000, ["", (o) => ({ 0: flashR.ACR, 12: flashR.SR, 16: flashR.CR, 28: 0x03FFFFFC, 32: 0xFFFFFFFF }[o] ?? 0), (o, v) => {
      if (o === 0) { flashR.ACR = v & 0x1F | (v & 16 ? 32 : 0); cpu.cho = flashR.ACR & 7; tinhXung(); }
      else if (o === 4) { if (v >>> 0 === 0x45670123) flashR.k = 1; else if (v >>> 0 === 0xCDEF89AB && flashR.k === 1) { flashR.CR &= ~0x80; flashR.k = 0; } }
      else if (o === 12) flashR.SR &= ~v;
      else if (o === 16) { if (flashR.CR & 0x80 && !(v & 0x80)) return; flashR.CR = v & ~64; if (v & 64) { if (v & 2) { const d = flashR.AR - 0x08000000 & ~1023; if (d >= 0 && d < flash.length) flash.fill(255, d, d + 1024); } if (v & 4) flash.fill(255); cpu.xoaKho(); cpu.ck += hclk * 0.02; flashR.SR |= 32; } }
      else if (o === 20) flashR.AR = v >>> 0;
    }]],
    [0x40003000, ["", (o) => (o === 4 ? wd.PR : o === 8 ? wd.RLR : 0), (o, v) => { v &= 0xFFFF; if (o === 0) { if (v === 0x5555) wd.mo = true; if (v === 0xCCCC) { wd.chay = true; wdHen(); } if (v === 0xAAAA) wdHen(); } else if (wd.mo && o === 4) wd.PR = v & 7; else if (wd.mo && o === 8) wd.RLR = v & 0xFFF; }]],
    [0x40023000, ["", (o) => (o === 0 ? CRC : NEN[0x40023000 + o] ?? 0), (o, v) => { if (o === 8 && v & 1) CRC = 0xFFFFFFFF; else if (o === 0) { let c = CRC ^ v; for (let i = 0; i < 32; i++) c = c & 0x80000000 ? c << 1 ^ 0x04C11DB7 : c << 1; CRC = c >>> 0; } }]],
    [0x40002800, ["", (o) => (o === 4 ? 0x20 | 8 : NEN[0x40002800 + o] ?? 0), (o, v) => { NEN[0x40002800 + o] = v; }]]]);
  gpio.forEach((g, i) => VUNG.set(0x40010800 + i * 0x400, ["2." + (i + 2), g.doc, g.ghi]));
  const them = (ds, dc) => ds.forEach((x, i) => VUNG.set(dc[i][0], [dc[i][1], x.doc, x.ghi]));
  them(usart, [[0x40013800, "2.14"], [0x40004400, "1.17"], [0x40004800, "1.18"]]); them(tim, [[0x40012C00, "2.11"], [0x40000000, "1.0"], [0x40000400, "1.1"], [0x40000800, "1.2"]]);
  them(adc, [[0x40012400, "2.9"], [0x40012800, "2.10"]]); them(spi, [[0x40013000, "2.12"], [0x40003800, "1.14"]]); them(i2c, [[0x40005400, "1.21"], [0x40005800, "1.22"]]);
  const coXung = (k) => { const [b, i] = k.split("."); if ((b === "2" ? rcc.APB2ENR : rcc.APB1ENR) >> +i & 1) return true; const ten = (b === "2" ? TEN_APB2 : TEN_APB1)[i]; nhac(`${ten} chưa được cấp xung (RCC_APB${b}ENR), nên lệnh đọc và ghi thanh ghi của nó không có tác dụng.`, `${ten} has no clock (RCC_APB${b}ENR), so reads and writes of its registers have no effect.`); return false; };

  const bus = {
    flash, ram, bkpt, khoa, loi,
    doc(a, n) {
      if (a >= 0xE0000000) return loiDoc(a, n);
      if (a >= 0x1FFFF7E0 && a < 0x1FFFF7F4) { const v = { 0x1FFFF7E0: 0xFFFF0040, 0x1FFFF7E8: 0x0670FF50, 0x1FFFF7EC: 0x48774654, 0x1FFFF7F0: 0x67253532 }[a & ~3] ?? 0; return n === 4 ? v | 0 : v >>> (a & 3) * 8 & (n === 2 ? 0xFFFF : 255); }
      const g = (a & ~0x3FF) >>> 0, v = VUNG.get(g), w = a & 0x3FC;
      const x = v ? (v[0] && !coXung(v[0]) ? 0 : v[1](w)) : NEN[a & ~3] ?? 0;
      return n === 4 ? x | 0 : x >>> (a & 3) * 8 & (n === 2 ? 0xFFFF : 255);
    },
    ghi(a, n, v) {
      if (a >= 0xE0000000) return loiGhi(a, n, v);
      const g = (a & ~0x3FF) >>> 0, x = VUNG.get(g);
      if (n === 1) { v &= 255; v = a & 3 ? v * 0x01010101 : v; } else if (n === 2) { v &= 0xFFFF; if (a & 2) v |= v << 16; }        // cầu APB lặp dữ liệu ra cả từ
      if (!x) { NEN[a & ~3] = v; return; }
      if (x[0] && !coXung(x[0])) return;
      x[2](a & 0x3FC, v);
    },
    ghiFlash(o, n, v) { if (!(flashR.CR & 1) || n !== 2) return false; const cu = flash[o] | flash[o + 1] << 8; if (cu !== 0xFFFF && v & 0xFFFF) { flashR.SR |= 4; return true; } flash[o] = v; flash[o + 1] = v >> 8; cpu.ck += hclk * 5e-5; flashR.SR |= 32; return true; },
  };
  cpu = mayArm(bus);
  return {
    cpu, usart, canh, khoiDong() { cpu.khoiDong(0x08000000); },
    get hz() { return hclk; }, get tiep() { return tiep; }, get lich() { return lich.size; }, get soLanLai() { return soLanLai; },
    // Chạy tới chu kỳ den, xử lý mọi sự kiện tới hạn trên đường đi; dừng sớm nếu dungSom() đúng
    chay(den, dungSom) {
      while (cpu.ck < den && !cpu.daDung && !dungSom?.()) {
        gioiHan = Math.min(den, tiep);
        cpu.chay(gioiHan);
        if (cpu.ngu && cpu.ck < gioiHan) cpu.ck = gioiHan;             // đang ngủ: nhảy thẳng tới sự kiện sau
        for (const [k, [luc, ham]] of [...lich]) if (luc <= cpu.ck && lich.get(k)?.[1] === ham) { lich.delete(k); ham(); }
        tinhTiep();
      }
    },
  };
};
