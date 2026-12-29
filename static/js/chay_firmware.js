// Chạy tệp firmware thật (.hex, .elf, .bin) trên mạch đang dựng: ATmega328P bằng thư viện avr8js (MIT, của Wokwi), STM32F103C8 bằng stm32f1.js.
// CPU đi trước từng đoạn ngắn, mạch đuổi theo tới đúng giờ của CPU trước mỗi lần chân đổi mức hoặc được đọc. Mọi thứ chạy trong worker này, tệp không gửi đi đâu.
const AVR8 = "https://cdn.jsdelivr.net/npm/avr8js@0.21.2/+esm";
postMessage({ san: true });

const loiTep = (vi, en) => Object.assign(new Error(en), { vi, en });
// Đọc tệp firmware thành [[địa chỉ, Uint8Array]]; nền là địa chỉ đặt tệp .bin
function docTep(b, nen) {
  const u8 = new Uint8Array(b), dv = new DataView(u8.buffer, u8.byteOffset, u8.length);
  if (dv.byteLength > 52 && dv.getUint32(0) === 0x7F454C46) {
    if (u8[4] !== 1 || u8[5] !== 1) throw loiTep("Tệp ELF này không phải của vi điều khiển 32 bit hay 8 bit.", "This ELF file is not for an 8-bit or 32-bit microcontroller.");
    const may = dv.getUint16(18, true), ph = dv.getUint32(28, true), co = dv.getUint16(42, true), n = dv.getUint16(44, true), ra = [];
    for (let i = 0; i < n; i++) { const p = ph + i * co; if (dv.getUint32(p, true) === 1 && dv.getUint32(p + 16, true)) ra.push([dv.getUint32(p + 12, true), u8.slice(dv.getUint32(p + 4, true), dv.getUint32(p + 4, true) + dv.getUint32(p + 16, true))]); }
    return { may: { 40: "bluepill", 83: "uno" }[may] ?? "khac", doan: ra };
  }
  if (u8[0] === 58 || u8[0] === 13 || u8[0] === 10) {                          // Intel HEX bắt đầu bằng dấu ":"
    const ra = []; let cao = 0, so = 0;
    for (const dong of new TextDecoder().decode(u8).split(/\s+/)) {
      if (!dong) continue; so++;
      const x = dong[0] === ":" && /^(?:[\da-f]{2})+$/i.test(dong.slice(1)) ? dong.slice(1).match(/../g).map((h) => parseInt(h, 16)) : [];
      if (x.length < 5 || x.length !== x[0] + 5 || x.reduce((a, c) => a + c, 0) & 255) throw loiTep(`Dòng ${so} của tệp .hex sai định dạng hoặc sai tổng kiểm tra.`, `Line ${so} of the .hex file is malformed or has a bad checksum.`);
      const o = x[1] << 8 | x[2], d = x.slice(4, 4 + x[0]);
      if (x[3] === 0) ra.push([cao + o, Uint8Array.from(d)]); else if (x[3] === 1) break; else if (x[3] === 2) cao = (d[0] << 8 | d[1]) * 16; else if (x[3] === 4) cao = (d[0] << 8 | d[1]) * 65536;
    }
    return { may: ra.length && ra[0][0] >= 0x08000000 ? "bluepill" : "", doan: ra };
  }
  return { may: "", doan: [[nen, u8]] };
}
function napFlash(tep, bo, co, nen) {
  const { may, doan } = docTep(tep, nen), flash = new Uint8Array(co).fill(255);
  if (may && may !== bo) throw loiTep("Tệp này dịch cho loại chip khác với bo đang đặt trên mạch.", "This file was built for a different chip than the board on the circuit.");
  let n = 0;
  for (const [dc, d] of doan) { const o = dc >= nen ? dc - nen : dc; if (o < 0 || o + d.length > co) throw loiTep(`Tệp ghi ra ngoài bộ nhớ flash ${co / 1024} KB của chip (địa chỉ 0x${dc.toString(16)}).`, `The file writes outside the chip's ${co / 1024} KB of flash (address 0x${dc.toString(16)}).`); flash.set(d, o); n += d.length; }
  if (!n) throw loiTep("Tệp không có mã máy nào.", "The file holds no machine code.");
  return [flash, n];
}

// Phần chung: nối giờ của CPU với giờ của mạch. cpu: {ck(), datCk(v)}
function noiMach(m, bo, cpu, hz0) {
  const t = m.tho, nhac = [], daNhac = new Set(), rx = new Map();
  let hz = hz0, tg = t.gio(), ckg = cpu.ck();
  const gio = () => tg + (cpu.ck() - ckg) / hz, ckTai = () => ckg + (t.gio() - tg) * hz;
  const dongBo = (dung) => { const g = gio(); if (g > t.gio()) t.toi(g, dung); };
  const chan = (n) => t.chan(n);
  let sachI2c = "";
  return {
    t, nhac: Object.assign((vi, en) => { if (!daNhac.has(en) && nhac.length < 30) { daNhac.add(en); nhac.push([vi, en]); } }, { ds: nhac }), gio, ckTai, dongBo,
    hz(h) { const g = gio(); tg = g; ckg = cpu.ck(); hz = h; }, get tanSo() { return hz; },
    co: (n) => chan(n) !== undefined,
    dat(n, c) { const i = chan(n); if (i === undefined) return; dongBo(); t.dat(i, c); },
    // đọc liên tiếp trong 1 µs thì không cần giải lại mạch
    muc(n) { const i = chan(n); if (i === undefined) return 0; if (gio() - t.gio() > 1e-6 || gio() < t.gio()) dongBo(); return t.muc(i); },
    von(n) { const i = chan(n); if (i === undefined) return 0; dongBo(); return t.ap(i); },
    uMo(id, bd, r, tx) { dongBo(); t.uart(id, bd, r >= 0 && chan(r) !== undefined ? r : -1, tx >= 0 && chan(tx) !== undefined ? tx : -1); rx.set(id, { ke: 0, khung: 10 / bd }); },
    uGui(id, v) { dongBo(); t.uGui(id, v); },
    // byte đang chờ ở cổng id nếu đã tới lượt nó (chữ gõ qua USB tới cả cụm nên phải giãn ra theo baud)
    uDoc(id, san) { const c = t.cong.get(id), r = rx.get(id); if (!c?.nhan.length || !r || t.gio() < r.ke || !san) return -1; r.ke = t.gio() + r.khung; return c.nhan.shift(); },
    coByte: () => [...rx.keys()].some((id) => t.cong.get(id)?.nhan.length),
    iMo(sda, scl, f) { dongBo(); const k = `${sda} ${scl} ${f}`; if (k !== sachI2c) { sachI2c = k; m.iMo(sda, scl, f); } }, iBat: (v) => (dongBo(), m.iBat(v)), iGhi: (v) => m.iGhi(v), iDoc: (a) => m.iDoc(a), iDoc8: () => t.iDoc8(), iAck: (a) => t.iAck(a), iDung: () => (dongBo(), m.iDung()),
    sMo(ck, mi, mo, f, che) { dongBo(); m.sMo(ck, mi, mo, f, che); }, sGui: (v) => (dongBo(), m.sGui(v)),
    in: (s) => t.in(s),
  };
}
const giaiMa = () => { const d = new TextDecoder(); return (v) => d.decode(Uint8Array.of(v), { stream: true }); };

function chayStm32(tep, m, bo, sauKhi) {
  const [flash, co] = napFlash(tep, "bluepill", 131072, 0x08000000);
  let may, khoa = null;
  const cpu = { ck: () => may?.cpu.ck ?? 0 }, ng = noiMach(m, bo, cpu, 8e6), chu = giaiMa(), nghe = new Set();
  if (co > 65536) ng.nhac("Tệp lớn hơn 64 KB flash ghi trong datasheet của STM32F103C8.", "The file is larger than the 64 KB of flash the STM32F103C8 datasheet guarantees.");
  let coCanh = false;
  const uGui = ng.uGui;
  Object.assign(ng, {
    ck: () => Math.max(may.cpu.ck, ng.ckTai()), uGui(id, v) { if (id === 0) ng.in(chu(v)); uGui(id, v); },
    nghe(ds) { for (const n of nghe) if (!ds.has(n)) { nghe.delete(n); if (ng.co(n)) ng.t.nghe(ng.t.chan(n), null); } for (const n of ds) if (!nghe.has(n) && ng.co(n)) { nghe.add(n); const i = ng.t.chan(n); ng.t.nghe(i, () => { coCanh = true; may.canh(n, ng.t.muc(i), ng.ckTai()); }); } },
  });
  const TEN = { bus: ["truy cập địa chỉ không có thật", "access to an invalid address"], lech: ["truy cập địa chỉ không chia hết", "unaligned access"], khongLenh: ["gặp lệnh không hợp lệ", "undefined instruction"], khongThumb: ["nhảy tới địa chỉ chẵn (Cortex-M chỉ chạy Thumb)", "jump to an even address (Cortex-M runs Thumb only)"], chia0: ["chia cho 0", "divide by zero"], khongCo: ["dùng lệnh dấu phẩy động mà Cortex-M3 không có", "floating-point instruction the Cortex-M3 does not have"], lenhBus: ["chạy ra ngoài bộ nhớ", "execution outside memory"], ngan: ["tràn ngăn xếp", "stack overflow"] }, x = (v) => "0x" + (v >>> 0).toString(16).padStart(8, "0");
  may = stm32f1({
    flash, ram: new Uint8Array(20480), ng,
    loi: (loai, dc, pc) => { const [vi, en] = TEN[loai] ?? [loai, loai]; ng.nhac(`Lỗi phần cứng tại PC ${x(pc)}: ${vi} (${x(dc)}). Chip nhảy vào HardFault_Handler.`, `Hardware fault at PC ${x(pc)}: ${en} (${x(dc)}). The chip enters HardFault_Handler.`); },
    khoa: (loai, dc, pc) => { khoa = [loai, dc, pc]; if (loai === "bkpt") ng.nhac(`Chương trình dừng ở lệnh BKPT ${dc}, địa chỉ ${x(pc)}.`, `The program stopped at BKPT ${dc}, address ${x(pc)}.`); else ng.nhac(`CPU bị khoá (lockup) tại ${x(pc)} vì gặp lỗi ngay trong lúc xử lý lỗi.`, `The CPU locked up at ${x(pc)}: a fault occurred while handling a fault.`); },
    // semihosting: in chữ qua lệnh BKPT 0xAB
    bkpt(so, R) {
      if (so !== 0xAB) return false;
      const d = (a, n = 4) => may.cpu.doc(a, n);
      if (R[0] === 4) { let s = ""; for (let a = R[1], c; (c = d(a++, 1)) && s.length < 1000;) s += String.fromCharCode(c); ng.in(s); } else if (R[0] === 3) ng.in(String.fromCharCode(d(R[1], 1)));
      else if (R[0] === 5) { const b = []; for (let i = 0; i < Math.min(d(R[1] + 8), 2000); i++) b.push(d(d(R[1] + 4) + i, 1)); ng.in(new TextDecoder().decode(Uint8Array.from(b))); R[0] = 0; } else if (R[0] === 1) R[0] = 1; else if (R[0] === 24 || R[0] === 32) return false; else R[0] = -1;
      return true;
    },
  });
  may.khoiDong();
  sauKhi(() => ({ ck: may.cpu.ck, hz: may.hz, nhac: ng.nhac.ds, lai: may.soLanLai, co }));
  for (;;) {
    // đang nghe chân hoặc cổng nối tiếp thì đi từng đoạn ngắn, để ngắt tới muộn nhất 10 µs
    const buoc = nghe.size || ng.t.cong.size ? 1e-5 : 2e-4;
    may.chay(may.cpu.ck + buoc * ng.tanSo);
    if (may.cpu.daDung) ng.t.toi(ng.t.giay);
    ng.dongBo();
    if (may.cpu.ngu && !ng.coByte()) {                              // CPU ngủ: cho mạch chạy tới sự kiện kế tiếp hoặc tới khi có cạnh
      const den = Math.min(ng.t.giay, ng.gio() + (may.tiep - may.cpu.ck) / ng.tanSo);
      coCanh = false;
      if (den > ng.t.gio()) { ng.t.toi(den, () => coCanh || ng.coByte()); may.cpu.ck = Math.max(may.cpu.ck, Math.floor(ng.ckTai())); if (coCanh) may.cpu.xetLai(); }
    }
    may.usart.forEach((u, id) => { const v = ng.uDoc(id, u.CR1 & 4); if (v >= 0) u.nhan(v); });
  }
}

async function chayAvr(tep, m, sauKhi) {
  const [flash, co] = napFlash(tep, "uno", 32768, 0), avr = globalThis.avr8js ?? await import(AVR8), HZ = 16e6;
  const cpu = new avr.CPU(new Uint16Array(flash.buffer), 2048), ng = noiMach(m, "uno", { ck: () => cpu.cycles }, HZ), chu = giaiMa();
  const cong = [[avr.portDConfig, 0, 8], [avr.portBConfig, 8, 6], [avr.portCConfig, 14, 6]].map(([c, dau, n]) => {
    const p = new avr.AVRIOPort(cpu, c), cu = Array(n).fill(-1);
    p.addListener(() => { for (let i = 0; i < n; i++) { const v = p.pinState(i); if (v !== cu[i]) { cu[i] = v; if (!(giu.has(dau + i))) ng.dat(dau + i, v < 2 ? { k: "ra", v, ho: 0 } : { k: "vao", keo: v - 2 }); } } });
    const vao = Array(n).fill(-1), cap = () => { for (let i = 0; i < n; i++) { const v = ng.t.muc(ng.t.chan(dau + i)); if (v !== vao[i]) { vao[i] = v; p.setPin(i, !!v); } } };
    cpu.readHooks[c.PIN] = () => { ng.muc(dau); cap(); return cpu.data[c.PIN]; };
    return cap;
  });
  const giu = new Set();                                             // chân đang do UART, I2C, SPI lái
  const clock = new avr.AVRClock(cpu, HZ, avr.clockConfig);
  for (const c of [avr.timer0Config, avr.timer1Config, avr.timer2Config]) new avr.AVRTimer(cpu, c);
  new avr.AVREEPROM(cpu, new avr.EEPROMMemoryBackend(1024));
  new avr.AVRWatchdog(cpu, avr.watchdogConfig, clock);
  const sau = (ham) => cpu.addClockEvent(ham, Math.max(1, Math.ceil(ng.ckTai() - cpu.cycles)));      // báo xong khi CPU đã đuổi kịp giờ của bus

  const usart = new avr.AVRUSART(cpu, avr.usart0Config, HZ);
  let bd = 0;
  const moU = () => { if ((usart.rxEnable || usart.txEnable) && usart.baudRate !== bd) { bd = usart.baudRate; ng.uMo(0, bd, usart.rxEnable ? 0 : -1, usart.txEnable ? 1 : -1); if (usart.txEnable) giu.add(1); } };
  usart.onConfigurationChange = moU;
  usart.onByteTransmit = (v) => { moU(); ng.in(chu(v)); ng.uGui(0, v); };

  const twi = new avr.AVRTWI(cpu, avr.twiConfig, HZ);
  twi.eventHandler = {
    start() { giu.add(18).add(19); ng.iMo(18, 19, twi.sclFrequency); cpu.addClockEvent(() => twi.completeStart(), HZ / twi.sclFrequency); },
    stop() { ng.iDung(); twi.completeStop(); },
    connectToSlave(dc, ghi) { const r = ng.iBat(dc << 1 | (ghi ? 0 : 1)); if (r === 2) ng.nhac("Bus I2C không lên mức cao được: thiếu điện trở kéo lên ở SDA hoặc SCL.", "The I2C bus never goes high: pull-up resistors are missing on SDA or SCL."); sau(() => twi.completeConnect(r === 0)); },
    writeByte(v) { const r = ng.iGhi(v); sau(() => twi.completeWrite(!r)); },
    readByte(ack) { const v = ng.iDoc(ack); sau(() => twi.completeRead(v)); },
  };
  const spi = new avr.AVRSPI(cpu, avr.spiConfig, HZ), dao = (v) => { let r = 0; for (let i = 0; i < 8; i++) r = r << 1 | v >> i & 1; return r; };
  let cheSpi = "";
  spi.onByte = (v) => {
    const k = `${spi.spiFrequency} ${spi.spiMode}`, nguoc = spi.dataOrder === "lsbFirst";
    if (k !== cheSpi) { cheSpi = k; giu.add(13).add(12).add(11); ng.sMo(13, 12, 11, spi.spiFrequency, spi.spiMode); }
    const r = ng.sGui(nguoc ? dao(v) : v);
    sau(() => spi.completeTransfer(nguoc ? dao(r) : r));
  };
  const adc = new avr.AVRADC(cpu, avr.adcConfig);
  adc.onADCRead = (vao) => {
    const v = vao.type === avr.ADCMuxInputType.SingleEnded ? (vao.channel < 6 ? ng.von(14 + vao.channel) : 0) : vao.type === avr.ADCMuxInputType.Constant ? vao.voltage : 0.314, ref = { 0: 5, 1: 5, 2: 1.1 }[adc.referenceVoltageType] ?? 5;
    cpu.addClockEvent(() => adc.completeADCRead(Math.max(0, Math.min(1023, Math.floor(v / ref * 1024)))), adc.sampleCycles);
  };
  const EIMSK = 0x3D, PCICR = 0x68;
  sauKhi(() => ({ ck: cpu.cycles, hz: HZ, nhac: ng.nhac.ds, lai: 0, co }));
  if (![...flash.subarray(0, 4)].some((b) => b !== 255)) ng.nhac("Địa chỉ 0 của flash trống: tệp này có thể chỉ là bootloader.", "Flash address 0 is empty: this file may be a bootloader only.");
  for (;;) {
    const den = cpu.cycles + (cpu.data[EIMSK] || cpu.data[PCICR] || ng.t.cong.size ? 160 : 1600);
    while (cpu.cycles < den) { avr.avrInstruction(cpu); cpu.tick(); }
    ng.dongBo();
    if (cpu.data[EIMSK] || cpu.data[PCICR]) cong.forEach((cap) => cap());
    const v = usart.rxEnable && !usart.rxBusy ? ng.uDoc(0, true) : -1;
    if (v >= 0) usart.writeByte(v);
  }
}

async function chayFirmware(yc, tep, xong) {
  const en = yc.en, viet = (e) => (e.vi ? (en ? e.en : e.vi) : e.message);
  let doc = () => null, loi = "", vetRa = null;
  const m = moMach(yc, (vet) => { vetRa = vet; });
  try { if (yc.bo === "uno") await chayAvr(tep, m, (f) => { doc = f; }); else chayStm32(tep, m, yc.bo, (f) => { doc = f; }); } catch (e) { if (!m.laHet(e)) { loi = viet(e); if (!e.vi) loi += "\n" + (e.stack ?? "").split("\n")[1]; } }
  const fw = doc();
  if (vetRa) { if (fw) vetRa.fw = { ...fw, nhac: fw.nhac.map(([vi, e]) => (en ? e : vi)) }; xong(vetRa); }
  return loi;
}
if (typeof onmessage !== "undefined") onmessage = async ({ data: { tep, mach: yc } }) => {
  if (!globalThis.moMach) importScripts(...yc.tep);
  postMessage({ dich: true, loi: "" });
  const loi = await chayFirmware(yc, tep, (vet) => postMessage({ vet }));
  postMessage({ xong: true, loi });
};
