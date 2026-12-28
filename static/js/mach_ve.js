// Vẽ mạch của mach.js: ký hiệu linh kiện, màu dây theo điện áp, chấm chạy theo dòng điện, đồ thị, giản đồ thời gian.
// Cảnh (mach_bai.js) khai báo tham số, sơ đồ, đồ thị; tệp này dựng giao diện và phát lại kết quả.
const T = (vi, en) => (document.documentElement.lang === "en" ? en : vi);
const machVe = (() => {
  mach.dauPhay(T(true, false));
  const U = 20, MAU = ["var(--mc1)", "var(--mc2)", "var(--mc3)", "var(--mc4)"];
  const giamChuyenDong = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  const thoat = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
  const chi = (t) => { const m = !["CK", "SI", "FF", "FF1", "FF2", "PMOS", "NMOS", "BUS", "WL", "BL", "VCO", "ERR", "RN", "GT", "EQ", "LT", "PFD", "FAIL", "FB", "SW", "BE", "SDA", "SCL", "CLK", "DIN", "DOUT", "CS", "SCK", "MISO", "MOSI", "TX", "RX", "V5", "V33"].includes(t) && !/^(OSC|VT|NET)\d+$/.test(t) && /^([A-Za-zβ])([A-Za-z\d]+)$/.exec(t); return m ? `${m[1]}<tspan dy="3" font-size="9">${m[2]}</tspan>` : thoat(t); };
  const DON_VI = { R: "Ω", CB: "Ω", C: "F", L: "H", V: "V", I: "A" };

  // ---------------- Ký hiệu ----------------
  const net = (d, them = "") => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" ${them}/>`;
  const chu = (x, y, s, them = "") => `<text x="${x}" y="${y}" font-size="12" fill="currentColor" ${them}>${s}</text>`;
  function haiChan(p, m) {
    const [[x1, y1], [x2, y2]] = p.diem, L = Math.hypot(x2 - x1, y2 - y1) * U, g = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI, c = L / 2, d = p.d;
    let h = "", w = 20;
    if (p.loai === "R" || p.loai === "CB") h = net(`M${c - 20},0 L${[-17, -11, -5, 1, 7, 13].map((x, i) => `${c + x},${i % 2 ? 7 : -7}`).join(" L")} L${c + 17},7 L${c + 20},0`.replace(` L${c + 17},7`, ` L${c + 17},-4`));
    if (p.loai === "CB") h += net(`M${c - 16},14 L${c + 14},-14 m-7,1 l7,-1 l-1,7`);
    if (p.loai === "C") { w = 4; h = net(`M${c - 4},-11 V11 M${c + 4},-11 V11`); }
    if (p.loai === "L") h = net(`M${c - 20},0 ${"a5,5 0 0 1 10,0 ".repeat(4)}`);
    if (p.loai === "V") { w = 15; h = `<circle cx="${c}" r="15" class="nen" stroke="currentColor" stroke-width="1.8"/>` + (d.sin || d.vuong || d.tam ? `<g transform="translate(${c} 0) rotate(${-g})">${net(d.sin ? "M-8,0 q4,-10 8,0 t8,0" : d.vuong ? "M-8,5 V-5 H0 V5 H8 V-5" : "M-8,4 L-3,-5 L3,5 L8,-4")}</g>` : net(`M${c - 9},-3.5 v7 M${c - 12.5},0 h7 M${c + 9},-3.5 v7`)); }
    if (p.loai === "I") { w = 15; h = `<circle cx="${c}" r="15" class="nen" stroke="currentColor" stroke-width="1.8"/>` + net(`M${c - 8},0 H${c + 8} m-5,-4 l5,4 l-5,4`); }
    if (p.loai === "G") { w = 16; h = `<path d="M${c - 16},0 L${c},-13 L${c + 16},0 L${c},13 Z" class="nen" stroke="currentColor" stroke-width="1.8"/>` + net(`M${c - 8},0 H${c + 8} m-5,-4 l5,4 l-5,4`); }
    if (p.loai === "D") { w = 8; h = `<path d="M${c - 8},-8 V8 L${c + 7},0 Z" fill="currentColor"/>` + net(`M${c + 8},-8 V8`); if (d.nhan === "LED") h = `<circle cx="${c}" r="17" class="led-sang" data-led="${m}" style="opacity:0"/>` + h + net(`M${c - 2},12 l5,7 m-4,-1 l4,1 l0,-4 M${c + 6},12 l5,7 m-4,-1 l4,1 l0,-4`, 'stroke-width="1.2"'); }
    if (p.loai === "SW") { w = 12; h = `<circle cx="${c - 12}" r="2.5" fill="currentColor"/><circle cx="${c + 12}" r="2.5" fill="currentColor"/>` + (d.f || d.den !== undefined ? `<g data-cong-tac="${m}">${net(`M${c - 12},0 H${c + 12}`)}${net(`M${c - 12},0 L${c + 8},-11`)}</g>` : net(d.dong ? `M${c - 12},0 H${c + 12}` : `M${c - 12},0 L${c + 8},-11`)); }
    const doc = Math.abs(y2 - y1) > Math.abs(x2 - x1), tx = (x1 + x2) / 2 * U, ty = (y1 + y2) / 2 * U;
    const gt = d.nhan ? String(d.nhan).replaceAll("_", " ") : DON_VI[p.loai] && !d.an ? mach.gon(d.R ?? d.C ?? d.L ?? (d.sin || d.vuong || d.tam ? d.sin || d.cao || d.tam : d.buoc ?? d.dc ?? 0), DON_VI[p.loai]) : "";
    const ten = `<tspan font-weight="600">${chi(p.ten)}</tspan>`;
    const nhan = doc
      ? chu(tx + (d.t ? -19 : 19), ty - (gt ? 2 : -4), ten, d.t ? 'text-anchor="end"' : "") + (gt ? chu(tx + (d.t ? -19 : 19), ty + 13, thoat(gt), `class="phu" ${d.t ? 'text-anchor="end"' : ""}`) : "")
      : chu(tx, ty + (d.d ? 26 : w === 15 ? -21 : -14), ten + (gt ? `<tspan dy="${p.ten.length > 1 ? -3 : 0}" class="phu"> ${thoat(gt)}</tspan>` : ""), 'text-anchor="middle"');
    return `<g transform="translate(${x1 * U} ${y1 * U}) rotate(${g})">${net(`M0,0 H${c - w} M${c + w},0 H${L}`)}${h}<path class="dong" data-lk="${m}" d="M0,0 H${L}"/></g>${nhan}`;
  }
  function congLogic(p) {
    const l = p.loai, n = p.nut.length - 1, h = n > 3 ? 40 : 26, dao = l[0] === "N" || l === "XNOR", ys = p.diem.slice(0, -1).map((q) => (q[1] - p.goc[1]) * U);
    if (l === "NOT" || l === "BUF") return net("M0,0 H8 M8,-11 L30,0 L8,11 Z") + (l === "NOT" ? '<circle cx="33.5" r="3.5" class="nen" stroke="currentColor" stroke-width="1.8"/>' + net("M37,0 H40") : net("M30,0 H40"));
    const cuoi = dao ? 50 : 56, va = l === "AND" || l === "NAND";
    const than = va ? `M12,${-h} H${cuoi - 26} C${cuoi + 4},${-h} ${cuoi + 4},${h} ${cuoi - 26},${h} H12 Z` : `M12,${-h} Q${cuoi - 18},${-h} ${cuoi},0 Q${cuoi - 18},${h} 12,${h} Q22,0 12,${-h} Z`;
    return `<path d="${than}" class="nen" stroke="currentColor" stroke-width="1.8"/>` + net(ys.map((y) => `M0,${y} H${va ? 12 : 15}`).join(" ")) + (l[0] === "X" ? net(`M6,${-h} Q16,0 6,${h}`) : "")
      + (dao ? '<circle cx="53.5" r="3.5" class="nen" stroke="currentColor" stroke-width="1.8"/>' + net("M57,0 H60") : net("M55,0 H60"));
  }
  // ---------------- Linh kiện số: khung có tên chân, và phần thay đổi theo thời gian ----------------
  const CONG = { and: "AND", or: "OR", nand: "NAND", nor: "NOR", xor: "XOR", not: "NOT" };
  const TEN_LK = () => ({ osc: T("Máy hiện sóng", "Oscilloscope"), vt: T("Đầu cuối", "Terminal"), lcd: "LCD 16×2", oled: "SSD1306", mpu: "MPU6050", eeprom: "24C02", dac: "MCP4725", adc: "MCP3004", hc595: "74HC595", servo: "Servo", sr04: "HC-SR04", dht: "DHT22", enc: "Encoder", ws: "WS2812", gps: "GPS", lut: "LUT4", dem: T("Đếm 4 bit", "4-bit counter"), dff: "D FF", dc: T("Động cơ", "Motor"), led7: T("7 đoạn", "7-segment") });
  // Ô vẽ của mỗi loại tính từ góc trên bên trái của khung: [x, y, rộng, cao]
  const manCua = (p) => { const k = linhKien.LK[p.d.kieu]; return [44, -8, k.rong * U - 58, k.cao * U - 6]; };
  function linhKienSo(p, m) {
    const K = linhKien.LK[p.d.kieu], w = K.rong * U, h = K.cao * U, kieu = p.d.kieu, ten = `<tspan font-weight="600">${chi(p.ten)}</tspan>`;
    if (CONG[kieu]) {
      const mot = kieu === "not", n = mot ? 1 : 2;
      return `<g transform="translate(0 ${mot ? 0 : 20})">${congLogic({ loai: CONG[kieu], nut: Array(n + 1).fill(0), diem: mot ? [[0, 0], [2, 0]] : [[0, -1], [0, 1], [3, 0]], goc: [0, 0] })}${net(`M${mot ? 40 : 60},0 H80`)}</g>${chu(34, mot ? -18 : -14, ten, 'text-anchor="middle"')}`;
    }
    const chan = K.chan.map((t, i) => { const [cx, cy] = K.vt[i], trai = cx === 0, X = cx * U, Y = cy * U; return net(`M${X},${Y} H${trai ? 10 : X - 10}`) + `<rect x="${trai ? 6 : X - 14}" y="${Y - 4}" width="8" height="8" class="chan-bo" data-chan-lk="${m}:${i}"/>` + (kieu === "dc" ? "" : `<text x="${trai ? 17 : X - 17}" y="${Y + 3.5}" font-size="9.5" font-weight="600" fill="currentColor" ${trai ? "" : 'text-anchor="end"'}>${t}</text>`); }).join("");
    const phu = kieu === "vt" ? ` <tspan class="phu">${p.d.baud} baud</tspan>` : p.d.dc ? ` <tspan class="phu">0${p.d.dc}</tspan>` : "";
    return `<rect x="10" y="-14" width="${w - 20}" height="${h + 8}" rx="6" class="nen" stroke="currentColor" stroke-width="1.8"/>${chan}<g data-may="${m}">${veMay(p, null, null)}</g>${chu(w / 2, -20, `${ten} <tspan class="phu">${TEN_LK()[kieu]}</tspan>${phu}`, 'text-anchor="middle"')}`;
  }
  // s: trạng thái linh kiện ghi lại lúc này; dong: dòng ra từng chân (A), chỉ LED 7 đoạn cần
  function veMay(p, s, dong, t = 0) {
    const kieu = p.d.kieu, [x, y, w, h] = manCua(p), cx = x + w / 2, cy = y + h / 2, d = p.d, giua = (yy, c, co = 12, them = "") => `<text x="${cx}" y="${yy}" text-anchor="middle" font-size="${co}" fill="currentColor" ${them}>${c}</text>`;
    const o = (mau) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="3" fill="${mau}"/>`;
    if (kieu === "lcd") {
      const den = s?.den, sang = s?.a, chuMau = den ? "#e8f1ff" : "#1d2b16", kt = (c) => (c < 8 ? "▪" : c === 0xdf ? "°" : c === 0xff ? "█" : c >= 32 && c < 127 ? thoat(String.fromCharCode(c)) : " ");
      return o(den ? "#1f4fd8" : "#8a9a6b") + (sang ?? []).map((g, r) => g.map((c, i) => (c === 32 ? "" : `<text x="${x + 8 + (i + 0.5) * (w - 16) / 16}" y="${y + h * (r ? 0.78 : 0.4)}" text-anchor="middle" font-size="15" font-family="ui-monospace,monospace" fill="${chuMau}">${kt(c)}</text>`)).join("")).join("");
    }
    if (kieu === "oled") {
      const k = Math.min(w / 128, h / 64), x0 = x + (w - 128 * k) / 2, y0 = y + (h - 64 * k) / 2;
      let r = "";
      if (s?.a) for (let c = 0; c < 128; c++) for (let q = 0, dai = 0; q <= 64; q++) { const bat = q < 64 && parseInt(s.a.substr(((q >> 3) * 128 + c) * 2, 2), 16) >> (q & 7) & 1; if (bat) dai++; else if (dai) { r += `M${c + 0.5},${q - dai}v${dai}`; dai = 0; } }
      return `<rect x="${x0 - 3}" y="${y0 - 3}" width="${128 * k + 6}" height="${64 * k + 6}" rx="3" fill="#05070c"/><path transform="translate(${x0} ${y0}) scale(${k})" d="${r}" stroke="#9fd8ff" stroke-width="1.04" fill="none"/>`;
    }
    if (kieu === "osc") return o("#0b1a14") + `<path d="M${x + 5},${cy} q${w / 8},-${h * 0.7} ${w / 4 - 2},0 t${w / 4 - 2},0 t${w / 4 - 2},0 t${w / 4 - 2},0" fill="none" stroke="#3ddc97" stroke-width="2"/>`;
    if (kieu === "vt") return o("#0b0f19") + `<text x="${x + 8}" y="${y + 20}" font-size="13" font-family="ui-monospace,monospace" fill="#d1fae5">&gt;_</text>`;
    if (kieu === "servo") { const g = s?.goc ?? 90; const cy = y + h / 2 - 6; return `<circle cx="${cx}" cy="${cy}" r="${h / 2 - 11}" class="nen" stroke="currentColor" stroke-width="1.6"/><g transform="rotate(${90 - g} ${cx} ${cy})"><rect x="${cx - 4}" y="${cy - h / 2 + 6}" width="8" height="${h / 2 - 4}" rx="4" fill="var(--mc1)"/></g><circle cx="${cx}" cy="${cy}" r="4" fill="currentColor"/>${giua(y + h + 2, `${Math.round(g)}°`, 11)}`; }
    if (kieu === "dc") { const r = Math.min(w, h) / 2 - 8, v = s?.rpm ?? 0; return `<circle cx="${cx}" cy="${cy}" r="${r}" class="nen" stroke="currentColor" stroke-width="1.8"/><g transform="rotate(${(v / 60 * 360 * t / 20) % 360} ${cx} ${cy})">${net(`M${cx - r + 6},${cy} h${2 * r - 12} M${cx},${cy - r + 6} v${2 * r - 12}`, 'style="stroke-width:4"')}</g>${giua(y + h + 2, `${Math.round(v)} rpm`, 11)}`; }
    if (kieu === "enc") { const cy = y + h / 2 - 6; return `<circle cx="${cx}" cy="${cy}" r="${h / 2 - 8}" class="nen" stroke="currentColor" stroke-width="1.6"/><g transform="rotate(${s?.goc ?? 0} ${cx} ${cy})">${net(`M${cx},${cy} V${cy - h / 2 + 11}`, 'style="stroke-width:4"')}</g>${giua(y + h + 2, `${mach.gon(d.vg, "")} ${T("vòng/s", "rev/s")}`, 10)}`; }
    if (kieu === "ws") return Array.from({ length: 8 }, (_, i) => { const [r, g, b] = s?.mau?.[i] ?? [0, 0, 0], k = Math.max(r, g, b); return `<circle cx="${x + (i + 0.5) * w / 8}" cy="${cy}" r="${w / 20}" fill="${k ? `rgb(${[r, g, b].map((c) => Math.round(255 * (c / 255) ** 0.45)).join()})` : "#3a3f4a"}" stroke="currentColor" stroke-width="1"/>`; }).join("");
    if (kieu === "led7") {
      const g = Math.min(w, h * 0.6), x0 = cx - g * 0.32, x1 = cx + g * 0.32, y0 = y + 8, y1 = cy, y2 = y + h - 8, D = [[x0, y0, x1, y0], [x1, y0, x1, y1], [x1, y1, x1, y2], [x0, y2, x1, y2], [x0, y1, x0, y2], [x0, y0, x0, y1], [x0, y1, x1, y1]];
      const sang = (i) => 0.08 + 0.92 * Math.min(1, Math.max(0, -(dong?.[i] ?? 0)) / 0.01) ** 0.6;
      return `<rect x="${cx - g / 2}" y="${y}" width="${g}" height="${h}" rx="4" fill="#15181f"/>` + D.map(([a, b, c, e], i) => `<path d="M${a},${b} L${c},${e}" stroke="#ff4338" stroke-width="8" stroke-linecap="round" style="opacity:${sang(i)}"/>`).join("") + `<circle cx="${x1 + 13}" cy="${y2}" r="4" fill="#ff4338" style="opacity:${sang(7)}"/>`;
    }
    if (kieu === "hc595") return Array.from({ length: 8 }, (_, i) => { const b = (s?.q ?? 0) >> i & 1; return `<text x="${cx}" y="${i * U + 4}" text-anchor="middle" font-size="12" font-weight="700" fill="currentColor" style="opacity:${b ? 1 : 0.35}">${b}</text>`; }).join("");
    if (kieu === "mpu") { const g = linhKien.quet(d.a1 ?? 0, d.a2 ?? 0, d.ky ?? 0, t); return `<g transform="rotate(${-g} ${cx} ${cy})"><rect x="${cx - w * 0.36}" y="${cy - 5}" width="${w * 0.72}" height="10" rx="2" fill="var(--mc1)"/></g>${giua(y + h + 2, `${Math.round(g)}°`, 11)}`; }
    if (kieu === "sr04") { const cm = linhKien.quet(d.a1 ?? 50, d.a2 ?? d.a1 ?? 50, d.ky ?? 0, t); return `<circle cx="${cx - 18}" cy="${cy - 6}" r="13" class="nen" stroke="currentColor" stroke-width="1.8"/><circle cx="${cx + 18}" cy="${cy - 6}" r="13" class="nen" stroke="currentColor" stroke-width="1.8"/>${giua(y + h + 2, `${cm.toFixed(1)} cm`, 11)}`; }
    if (kieu === "dht") return giua(cy, `${mach.gon(d.a1, "")} °C`, 13, 'font-weight="600"') + giua(cy + 17, `${mach.gon(d.a2, "")} %`, 13);
    if (kieu === "gps") return giua(cy, "◉", 18) + giua(cy + 16, `${s?.n ?? 0} NMEA`, 10);
    if (kieu === "eeprom") return giua(cy - 4, "256 × 8", 11) + giua(cy + 12, s?.a ? s.a.slice(0, 3).map((b) => b.toString(16).toUpperCase().padStart(2, "0")).join(" ") + "…" : "", 10, 'font-family="ui-monospace,monospace"');
    if (kieu === "dac" || kieu === "adc") return giua(cy + 2, s ? String(s.ma) : "–", 14, 'font-weight="700"') + giua(cy + 18, kieu === "dac" ? "/ 4095" : s ? `CH${s.kenh}` : "", 10);
    if (kieu === "dem") return giua(cy + 6, String(s?.n ?? 0), 22, 'font-weight="700"');
    if (kieu === "dff") return giua(cy + 6, `Q=${s?.v ?? 0}`, 13, 'font-weight="700"');
    if (kieu === "lut") return giua(cy - 4, String(d.lut).slice(1).toUpperCase().padStart(4, "0"), 13, 'font-weight="700" font-family="ui-monospace,monospace"') + giua(cy + 14, +d.ff ? "LUT4 + FF" : "LUT4", 10) + giua(cy + 32, `O=${s?.v ?? 0}`, 12);
    return "";
  }
  function ve1(p, m) {
    const [x, y] = [p.diem[0][0] * U, p.diem[0][1] * U], g = [p.goc[0] * U, p.goc[1] * U], d = p.d, l = p.loai;
    const nhom = (s) => `<g transform="translate(${g[0]} ${g[1]})">${s}</g>`;
    if (DON_VI[l] || l === "CB" || l === "D" || l === "SW" || l === "G") return haiChan(p, m);
    if (l === "GND") return `<g transform="translate(${x} ${y})">${net("M0,0 V6 M-9,6 H9 M-5.5,10 H5.5 M-2,14 H2")}</g>`;
    if (l === "CC") return `<g transform="translate(${x} ${y})">${net("M0,0 V-6 M-10,-6 H10")}${chu(0, -11, `<tspan font-weight="600">${chi(p.ten)}</tspan> <tspan class="phu">${mach.gon(d.V, "V")}</tspan>`, 'text-anchor="middle"')}</g>`;
    if (l === "NOI") return chu(x + (d.t ? -8 : d.g ? 0 : 8), y + (d.g ? -8 : 4), `<tspan font-weight="600">${chi(p.ten)}</tspan>`, d.t ? 'text-anchor="end"' : d.g ? 'text-anchor="middle"' : "");
    if (l === "NUT") return `<circle cx="${x}" cy="${y}" r="3.2" fill="currentColor"/>` + chu(x + (d.t ? -8 : d.g ? 0 : 8), y + (d.d ? 17 : -8), `<tspan font-weight="600">${d.nhan ? thoat(String(d.nhan).replaceAll("_", " ")) : chi(p.ten === "ra" ? "Vout" : p.ten)}</tspan>${d.an ? "" : ` <tspan data-nut="${p.ten}" class="phu"></tspan>`}`, d.t ? 'text-anchor="end"' : d.g ? 'text-anchor="middle"' : "");
    if (l === "N" || l === "P") {
      const s = d.trai ? -1 : 1, n = l === "N", mt = (yy, vao) => (vao ? "m-7,-4 l7,4 l-7,4" : "m-6,-4 l6,4 l-6,4");
      const cucNguon = n ? 16 : -16;
      return `<g transform="translate(${g[0]} ${g[1]}) scale(${s} 1)">${net(`M0,0 H${n ? 24 : 18} M24,-13 V13`)}${n ? "" : '<circle cx="21" r="3" class="nen" stroke="currentColor" stroke-width="1.6"/>'}${net("M29,-20 V20", 'stroke-width="2.6"')}${net("M29,-16 H40 V-40 M29,16 H40 V40")}`
        + `<path d="${n ? `M40,${cucNguon} l-7,-4 v8 Z` : `M30,${cucNguon} l7,-4 v8 Z`}" fill="currentColor"/><path class="dong" data-lk="${m}" d="${n ? "M40,-40 V-16 H29 V16 H40 V40" : "M40,40 V16 H29 V-16 H40 V-40"}"/></g>`
        + chu(g[0] + s * 48, g[1] + 4, `<tspan font-weight="600">${chi(p.ten)}</tspan>`, s < 0 ? 'text-anchor="end"' : "") + (d.nhan ? chu(g[0] + s * 48, g[1] + 18, thoat(String(d.nhan).replaceAll("_", " ")), `class="phu" ${s < 0 ? 'text-anchor="end"' : ""}`) : "");
    }
    if (l === "Q" || l === "QP") {
      const s = d.trai ? -1 : 1, n = l === "Q", c = n ? 1 : -1, neo = s < 0 ? 'text-anchor="end"' : "";       // c: phía cực phát
      return `<g transform="translate(${g[0]} ${g[1]}) scale(${s} 1)">${net("M0,0 H26 M26,-7 L40,-20 V-40 M26,7 L40,20 V40")}${net("M26,-15 V15", 'stroke-width="3"')}<path transform="translate(${n ? 37 : 30} ${c * (n ? 17.2 : 10.7)}) rotate(${n ? 43 : 137})" d="M2,0 L-7,-4 V4 Z" fill="currentColor"/>`
        + `<path class="dong" data-lk="${m}" d="${n ? "M40,-40 V-20 L26,-7 V7 L40,20 V40" : "M40,40 V20 L26,7 V-7 L40,-20 V-40"}"/></g>`
        + chu(g[0] + s * 48, g[1] + 4, `<tspan font-weight="600">${chi(p.ten)}</tspan>`, neo) + (d.nhan ? chu(g[0] + s * 48, g[1] + 18, thoat(String(d.nhan).replaceAll("_", " ")), `class="phu" ${neo}`) : "");
    }
    if (l === "RL") {
      const k = d.trai ? -1 : 1;
      return nhom(`<g transform="scale(${k} 1)">${net("M0,0 V18 M0,62 V80 M80,0 V24 M80,80 V56")}<rect x="-11" y="18" width="22" height="44" class="nen" stroke="currentColor" stroke-width="1.8"/>${net("M-11,52 L11,28")}${net("M14,40 H66", 'stroke-dasharray="4 4" stroke-width="1.2"')}<circle cx="80" cy="26" r="2.5" fill="currentColor"/><circle cx="80" cy="54" r="2.5" fill="currentColor"/>`
        + `<g data-ro-le="${m}">${net("M80,54 V26")}${net("M80,54 L66,30")}</g><path class="dong" data-lk="${m}" d="M0,0 V80"/></g>` + chu(k * 40, 96, `<tspan font-weight="600">${chi(p.ten)}</tspan>`, 'text-anchor="middle"'));
    }
    if (l === "VDK") {
      const b = boMach.BO[d.bo], w = boMach.RONG * U, cao = Math.max(b.trai.length, b.phai.length) * U;
      const chan = b.chan.map((t, i) => {
        const [cx, cy] = b.vt[i], trai = cx === 0, X = cx * U, Y = cy * U, xo = trai ? X + 10 : X - 10;
        return `<path d="M${X},${Y} H${xo}" stroke="currentColor" stroke-width="1.8"/><rect x="${trai ? xo - 4 : xo - 4}" y="${Y - 4}" width="8" height="8" class="chan-bo" data-chan-bo="${m}:${i}"/>`
          + `<text x="${trai ? xo + 9 : xo - 9}" y="${Y + 4}" font-size="11" fill="currentColor" ${trai ? "" : 'text-anchor="end"'} font-weight="600">${t}</text>`;
      }).join("");
      return nhom(`<rect x="10" y="-14" width="${w - 20}" height="${cao + 8}" rx="6" class="nen" stroke="currentColor" stroke-width="1.8"/>${chan}`
        + `<text transform="translate(${w / 2 + 4} ${cao / 2 - 10}) rotate(-90)" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">${b.ten}</text>`
        + (b.led ? `<circle cx="${w / 2}" cy="${cao - 18}" r="8" class="led-sang" data-led-bo="${m}" style="opacity:0"/><circle cx="${w / 2}" cy="${cao - 18}" r="3.5" class="nen" stroke="currentColor"/>` : "")
        + chu(w / 2, -20, `<tspan font-weight="600">${chi(p.ten)}</tspan>`, 'text-anchor="middle"'));
    }
    if (l === "BT") { const k = d.trai ? -1 : 1; return nhom(`${net(`M0,0 V20 L7,23 L-7,29 L7,35 L-7,41 L7,47 L-7,53 L0,58 V80 M${k * 80},40 H${k * 12} m${k * 8},-5 L${k * 11},40 l${k * 9},5`)}<path class="dong" data-lk="${m}" d="M0,0 V80"/>${chu(k * 18, 24, `<tspan font-weight="600">${chi(p.ten)}</tspan> <tspan class="phu">${mach.gon(d.R, "Ω")}, ${mach.gon(d.vtri, "%")}</tspan>`, k < 0 ? 'text-anchor="end"' : "")}`); }
    if (l === "MX") return nhom(`<circle cx="40" cy="20" r="22" class="nen" stroke="currentColor" stroke-width="1.8"/>${net("M0,0 H16 L25,5 M0,40 H16 L25,35 M62,20 H80 M30,10 L50,30 M50,10 L30,30")}${chu(40, -10, `<tspan font-weight="600">${chi(p.ten)}</tspan>`, 'text-anchor="middle"')}`);
    if (l === "LK") return nhom(linhKienSo(p, m));
    if (l === "PFD") return nhom(`<rect x="10" y="-34" width="100" height="68" rx="4" class="nen" stroke="currentColor" stroke-width="1.8"/>${net("M0,0 H10 M110,0 H120 M-20,-20 H10 m-6,-4 l6,4 l-6,4")}${chu(60, -8, T("So pha", "Phase detector"), 'text-anchor="middle" font-size="11" font-weight="600"')}${chu(60, 12, T("+ bơm điện tích", "+ charge pump"), 'text-anchor="middle" font-size="11"')}${chu(-24, -24, `fref ${mach.gon(d.f, "Hz")}`, 'text-anchor="end" class="phu"')}`);
    if (l === "TRI") return nhom(net("M0,0 H8 M8,-11 L30,0 L8,11 Z M30,0 H40 M20,20 V5.5") + (d.nhan ? chu(26, 18, thoat(d.nhan), 'class="phu"') : ""));
    if (l === "OA" || l === "SS") { const c = d.dao ? 1 : -1; return nhom(`<path d="M12,-40 L72,0 L12,40 Z" class="nen" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>${net(`M0,-20 H12 M0,20 H12 M72,0 H80 M17,${-20 * c * -1} h8 M17,${20 * c * -1} h8 m-4,-4 v8`)}${chu(48, -30, `<tspan font-weight="600">${chi(p.ten)}</tspan>`)}`); }
    if (l === "T555") return nhom(`<rect x="10" y="10" width="80" height="100" rx="4" class="nen" stroke="currentColor" stroke-width="1.8"/>${net("M0,20 H10 M0,60 H10 M0,100 H10 M90,20 H100 M50,0 V10 M50,110 V120")}${chu(15, 24, "DIS", 'font-size="10"')}${chu(15, 64, "THR", 'font-size="10"')}${chu(15, 104, "TRG", 'font-size="10"')}${chu(86, 36, "OUT", 'font-size="10" text-anchor="end"')}${chu(62, 74, "555", 'text-anchor="middle" font-weight="600"')}`);
    if (l === "VAO") return `<g class="nut-vao" data-vao="${p.ten}" tabindex="0" role="switch" aria-label="${p.ten}"><rect x="${x - 46}" y="${y - 13}" width="30" height="26" rx="6" class="nen" stroke="currentColor" stroke-width="1.8"/><text x="${x - 31}" y="${y + 5}" text-anchor="middle" font-size="14" font-weight="700" fill="currentColor" data-so="${p.nut[0]}">0</text>${chu(x - 52, y + 4, chi(p.ten), 'text-anchor="end" font-weight="600"')}</g>${net(`M${x - 16},${y} H${x}`)}`;
    if (l === "XUNG") return `<g><rect x="${x - 46}" y="${y - 13}" width="30" height="26" rx="6" class="nen" stroke="currentColor" stroke-width="1.8"/>${net(`M${x - 41},${y + 5} v-10 h7 v10 h7 v-10 h6`)}${chu(x - 52, y + 4, chi(p.ten), 'text-anchor="end" font-weight="600"')}</g>${net(`M${x - 16},${y} H${x}`)}`;
    if (l === "DEN") return `${net(`M${x},${y} H${x + 10}`)}<circle cx="${x + 21}" cy="${y}" r="11" class="den" data-den="${p.nut[0]}" stroke="currentColor" stroke-width="1.8"/><text x="${x + 21}" y="${y + 5}" text-anchor="middle" font-size="13" font-weight="700" fill="currentColor" data-so="${p.nut[0]}">0</text>${chu(x + 38, y + 4, d.nhan ? thoat(String(d.nhan).replaceAll("_", " ")) : chi(p.ten), 'font-weight="600"')}`;
    if (l === "FA") { const [cx, cy] = g; return `<rect x="${cx - 28}" y="${cy - 28}" width="56" height="56" rx="4" class="nen" stroke="currentColor" stroke-width="1.8"/>${net(`M${cx - 20},${cy - 40} V${cy - 28} M${cx + 20},${cy - 40} V${cy - 28} M${cx - 40},${cy} H${cx - 28} M${cx + 28},${cy} H${cx + 40} M${cx},${cy + 28} V${cy + 40}`)}${chu(cx, cy + 5, "FA", 'text-anchor="middle" font-weight="600"')}`; }
    if (["DFF", "TFF", "JK"].includes(l)) {
      const jk = l === "JK", yc = jk ? 0 : 20;
      return nhom(`<rect x="12" y="-36" width="56" height="72" rx="3" class="nen" stroke="currentColor" stroke-width="1.8"/>${net(`M0,-20 H12 M0,20 H12 M68,-20 H80 M68,20 H80 ${jk ? "M0,0 H12" : ""} M12,${yc - 6} l8,6 l-8,6`)}${d.xuong ? `<circle cx="8.5" cy="${yc}" r="3.5" class="nen" stroke="currentColor" stroke-width="1.6"/>` : ""}${chu(jk ? 24 : 18, -16, jk ? "J" : l[0])}${jk ? chu(24, 25, "K") : ""}${chu(64, -16, "Q", 'text-anchor="end"')}${chu(64, 25, "Q′", 'text-anchor="end"')}${chu(40, -42, chi(p.ten), 'text-anchor="middle" font-weight="600"')}`);
    }
    return nhom(congLogic(p) + (d.an || l === "NOT" ? "" : chu(30, (p.nut.length > 4 ? 40 : 26) + 14, chi(p.ten), 'text-anchor="middle" class="phu"')));
  }
  function soDo(ban, nhan) {
    const xs = [], ys = [];
    const them = (p) => { xs.push(p[0] * U); ys.push(p[1] * U); };
    ban.pt.forEach((p) => p.diem.forEach(them)); ban.day.forEach((w) => w.forEach(them));
    if (!xs.length) return '<svg class="so-do"></svg>';
    const le = ban.pt.some((p) => ["VAO", "XUNG"].includes(p.loai) || p.d.t) ? 88 : 56, phai = ban.pt.some((p) => p.loai === "DEN" && p.d.nhan) ? 120 : 96;
    const x0 = Math.min(...xs) - le, y0 = Math.min(...ys) - 38, w = Math.max(...xs) + phai - x0, h = Math.max(...ys) + 36 - y0;
    const bac = new Map();
    ban.doan.forEach(({ d }) => d.forEach((p) => bac.set(ban.K(p), (bac.get(ban.K(p)) ?? 0) + 1)));
    ban.pt.forEach((p) => p.loai !== "NUT" && p.diem.forEach((q) => bac.has(ban.K(q)) && bac.set(ban.K(q), bac.get(ban.K(q)) + 1)));
    const day = ban.doan.map(({ d: [a, b], nut }, i) => `<path class="day" data-day="${nut}" d="M${a[0] * U},${a[1] * U} L${b[0] * U},${b[1] * U}"/><path class="dong" data-doan="${i}" d="M${a[0] * U},${a[1] * U} L${b[0] * U},${b[1] * U}"/>`).join("");
    const cham = [...bac].filter(([, n]) => n > 2).map(([k]) => { const [x, y] = k.split(","); return `<circle cx="${x * U}" cy="${y * U}" r="3" fill="currentColor"/>`; }).join("");
    return `<svg class="so-do" viewBox="${x0} ${y0} ${w} ${h}" style="max-width:${Math.round(w * 1.35)}px;min-width:${Math.min(560, Math.round(w * 0.85))}px" role="img" aria-label="${thoat(nhan)}">${day}${ban.pt.map((p) => ve1(p, ban.pt.indexOf(p))).join("")}${cham}</svg>`;
  }

  // ---------------- Màu và chuyển động ----------------
  const tron = (a, b, f) => a.map((v, i) => Math.round(v + (b[i] - v) * f));
  function mauAp(v, cuc) {                                    // âm: xanh, 0: xám, dương: cam
    const f = Math.min(1, Math.abs(v) / (cuc || 1)) ** 0.7;
    return `rgb(${tron([138, 138, 140], v < 0 ? [51, 140, 237] : [235, 104, 36], f).join()})`;
  }

  // ---------------- Đồ thị ----------------
  function vach(a, b, n = 5) {
    const tho = (b - a) / n, m = 10 ** Math.floor(Math.log10(tho)), buoc = [1, 2, 2.5, 5, 10].find((k) => k * m >= tho * 0.999) * m, ra = [];
    for (let v = Math.ceil(a / buoc - 1e-9) * buoc; v <= b + buoc * 1e-6; v += buoc) ra.push(Math.abs(v) < buoc * 1e-6 ? 0 : v);
    return ra;
  }
  function doThi(o, s) {
    const W = 560, H = s.cao ?? 220, L = 62, R = 14, D = H - 38, tr = 14, dl = s.duong.flatMap((d) => d.y).filter(Number.isFinite);
    let [y0, y1] = s.y.mien ?? [Math.min(...dl), Math.max(...dl)];
    if (y1 - y0 < 1e-12 * Math.max(1, Math.abs(y0)) || y0 === y1) { const l = Math.abs(y0) * 0.1 || 1; y0 -= l; y1 += l; } else if (!s.y.mien) { const l = (y1 - y0) * 0.08; y0 -= l; y1 += l; }
    const tx = s.duong.flatMap((d) => [d.x[0], d.x.at(-1)]), [x0, x1] = s.x.mien ?? [Math.min(...tx), Math.max(...tx)], lg = s.x.log;
    const X = (v) => L + (lg ? Math.log(v / x0) / Math.log(x1 / x0) : (v - x0) / (x1 - x0)) * (W - L - R), Y = (v) => D - (Math.min(y1 + (y1 - y0), Math.max(y0 - (y1 - y0), v)) - y0) / (y1 - y0) * (D - tr);
    const vx = lg ? Array.from({ length: 13 }, (_, i) => 10 ** (Math.ceil(Math.log10(x0) - 1e-9) + i)).filter((v) => v <= x1 * 1.0001) : vach(x0, x1);
    const luoi = vach(y0, y1, 4).map((v) => `<path d="M${L},${Y(v)} H${W - R}" class="luoi"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${mach.gon(v, s.y.dv ?? "")}</text>`).join("")
      + vx.map((v) => `<path d="M${X(v)},${tr} V${D}" class="luoi"/><text x="${X(v)}" y="${D + 15}" text-anchor="middle">${mach.gon(v, s.x.dv ?? "")}</text>`).join("");
    const cat = `cat-${Math.random().toString(36).slice(2, 8)}`;
    o.innerHTML = `<figcaption>${thoat(s.ten)}</figcaption>${s.duong.length > 1 ? `<p class="chu-giai">${s.duong.map((d, i) => `<span><i style="background:${MAU[d.mau ?? i]}"></i>${thoat(d.ten)}</span>`).join("")}</p>` : ""}
      <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${thoat(s.ten)}"><clipPath id="${cat}"><rect x="${L}" y="${tr - 4}" width="${W - L - R}" height="${D - tr + 8}"/></clipPath>${luoi}<path d="M${L},${tr} V${D} H${W - R}" class="truc"/>
      <g clip-path="url(#${cat})">${s.duong.map((d, i) => `<path d="${d.x.map((v, j) => (Number.isFinite(d.y[j]) ? `${j && Number.isFinite(d.y[j - 1]) ? "L" : "M"}${X(v).toFixed(1)},${Y(d.y[j]).toFixed(1)}` : "")).join("")}" fill="none" stroke="${MAU[d.mau ?? i]}" stroke-width="2" ${d.dut ? 'stroke-dasharray="5 4"' : ""} stroke-linejoin="round"/>`).join("")}</g>
      ${(s.diem ?? []).map((q) => `<circle cx="${X(q.x)}" cy="${Y(q.y)}" r="5" fill="${MAU[q.mau ?? 0]}" class="vien"/>${q.ten ? `<text x="${X(q.x) + (X(q.x) > W - 130 ? -9 : 9)}" y="${Y(q.y) - 9}" class="dam" text-anchor="${X(q.x) > W - 130 ? "end" : "start"}">${thoat(q.ten)}</text>` : ""}`).join("")}
      <path class="kim" d="M0,0"/><text x="${(L + W - R) / 2}" y="${H - 4}" text-anchor="middle">${thoat(s.x.ten)}</text></svg><output class="doc"></output>`;
    const kim = o.querySelector(".kim"), doc = o.querySelector("output"), svg = o.querySelector("svg");
    const tai = (v) => {                                       // đặt kim ở hoành độ v và đọc giá trị các đường
      kim.setAttribute("d", `M${X(v)},${tr} V${D}`);
      const gan = (d) => { let a = 0, b = d.x.length - 1; while (b - a > 1) { const g = (a + b) >> 1; if (d.x[g] <= v) a = g; else b = g; } return Math.abs(d.x[a] - v) < Math.abs(d.x[b] - v) ? a : b; };
      doc.textContent = `${mach.gon(v, s.x.dv ?? "")}: ${s.duong.map((d) => `${s.duong.length > 1 ? d.ten + " " : ""}${mach.gon(d.y[gan(d)], s.y.dv ?? "")}`).join(" · ")}`;
    };
    if (s.xy) return { tai() {} };                               // đường cong khép kín, một hoành độ ứng với nhiều điểm
    svg.addEventListener("pointermove", (e) => {
      const r = svg.getBoundingClientRect(), f = Math.min(1, Math.max(0, ((e.clientX - r.left) / r.width * W - L) / (W - L - R)));
      o.dataset.tay = 1; tai(lg ? x0 * (x1 / x0) ** f : x0 + f * (x1 - x0));
    });
    svg.addEventListener("pointerleave", () => { delete o.dataset.tay; if (!s.theoT) { kim.setAttribute("d", "M0,0"); doc.textContent = ""; } });
    return { tai: (v) => { if (!o.dataset.tay) tai(v); } };
  }

  // ---------------- Dựng một cảnh ----------------
  function dung(goc, C, dat = {}) {                          // dat: giá trị đặt sẵn, dùng ở trang bài tập
    if (C.tu) return C.tu(goc);
    C = { ...C, ts: C.ts?.map((t) => (t.k in dat ? { ...t, v: dat[t.k] } : t)), __proto__: C };
    const p = Object.fromEntries((C.ts ?? []).map((t) => [t.k, t.v]));
    goc.innerHTML = `<div class="mach-hinh"><div class="mach-cuon"></div><p class="mach-bao" role="status"></p><div class="mach-nut"></div></div><div class="mach-chinh"></div><div class="mach-do"></div>`;
    const [oHinh, oBao, oNut, oTs, oDo] = [".mach-cuon", ".mach-bao", ".mach-nut", ".mach-chinh", ".mach-do"].map((s) => goc.querySelector(s));
    let chay = !giamChuyenDong(), hinh = () => {}, tinhLai = () => {}, veDau = () => {}, denLuc = () => {};
    const nutChay = document.createElement("button");
    nutChay.type = "button"; nutChay.className = "btn-control min-h-9 px-4 py-1.5";
    const ghiNut = () => { nutChay.textContent = chay ? T("Tạm dừng", "Pause") : T("Chạy", "Run"); };
    nutChay.addEventListener("click", () => { chay = !chay; ghiNut(); });
    ghiNut(); oNut.append(nutChay);
    let hen = 0;
    const doiTs = () => { cancelAnimationFrame(hen); hen = requestAnimationFrame(() => tinhLai()); };
    for (const t of C.ts ?? []) {
      const o = document.createElement("label"), id = `ts-${t.k}`;
      if (t.chon) {
        o.className = "mach-chon";
        o.innerHTML = `<span>${thoat(t.ten)}</span><span class="mach-o"></span>`;
        t.chon.forEach(([gt, chuHien]) => { const n = document.createElement("button"); n.type = "button"; n.textContent = chuHien; n.setAttribute("aria-pressed", gt === t.v); n.addEventListener("click", () => { const cu = n.parentNode.querySelector("[aria-pressed=true]"), tu = cu.getBoundingClientRect(); cu.setAttribute("aria-pressed", false); n.setAttribute("aria-pressed", true); truotO(n, tu); p[t.k] = gt; doiTs(); }); o.lastChild.append(n); });
        const d = document.createElement("div"); d.className = o.className; d.append(...o.childNodes); oTs.append(d);
        continue;
      }
      const vao = document.createElement("input"), ra = document.createElement("output"), lg = t.log;
      Object.assign(vao, { type: "range", id, min: 0, max: 1000, step: 1 });
      const toi = (v) => Math.round(1000 * (lg ? Math.log(v / t.min) / Math.log(t.max / t.min) : (v - t.min) / (t.max - t.min)));
      const tu = (s) => { const v = lg ? t.min * (t.max / t.min) ** (s / 1000) : t.min + (t.max - t.min) * s / 1000; return t.buoc ? +(Math.round(v / t.buoc) * t.buoc).toPrecision(12) : +v.toPrecision(lg ? 2 : 3); };
      vao.value = toi(t.v);
      const ghi = () => { ra.textContent = mach.gon(p[t.k], t.dv ?? ""); };
      vao.addEventListener("input", () => { p[t.k] = tu(+vao.value); ghi(); doiTs(); });
      o.append(Object.assign(document.createElement("span"), { textContent: t.ten }), vao, ra);
      ghi(); oTs.append(o);
    }
    const bang = (ds, o) => { o.innerHTML = ds?.length ? `<table class="tbl"><thead><tr><th>${T("Đại lượng", "Quantity")}</th><th>${T("Công thức", "Formula")}</th><th>${T("Mô phỏng", "Simulation")}</th></tr></thead><tbody>${ds.map(([t, a, b, dv]) => `<tr><td>${thoat(t)}</td><td class="font-mono">${typeof a === "string" ? thoat(a) : mach.gon(a, dv)}</td><td class="font-mono">${typeof b === "string" ? thoat(b) : mach.gon(b, dv)}</td></tr>`).join("")}</tbody></table>` : ""; };
    let truoc = 0;
    const khung = (luc) => { const dt = Math.min(0.05, (luc - truoc) / 1000); truoc = luc; hinh(dt, chay); requestAnimationFrame(khung); };

    if (C.so) canhSo(); else canhMach();
    requestAnimationFrame(khung);
    return { p, tinhLai: () => tinhLai(), tuDau: () => veDau(), denLuc: (f) => denLuc(f) };

    function canhMach() {
      let ban, m, kq, cacDo, pha = [], bom = 0, cuc = 1, day = [], doan = [], lk = [], nut = [], congTac = [], den = [], denBo = [], roLe = [], chanBo = [], mayLk = [], chanLk = [], cucDong = 1, thu = 0;
      const giay = C.giay ?? 8, tua = Object.assign(document.createElement("input"), { type: "range", min: 0, max: 1000, value: 0 });
      tua.setAttribute("aria-label", T("Thời điểm", "Time"));
      const coT = !!C.quaDo;
      if (coT) { oNut.append(tua); tua.addEventListener("input", () => { chay = false; ghiNut(); bom = tua.value / 1000; }); }
      tinhLai = () => {
        try {
          ban = mach.doc(C.mach(p)); m = mach.may(ban, p.T ?? 300);
          kq = coT ? (C.ketQua?.(m, p) || m.quaDo(...C.quaDo(p))) : m.tinh();
        } catch (e) {
          if (C.sua) { kq = null; oHinh.innerHTML = soDo(ban, C.ten ?? ""); oDo.innerHTML = ""; C.sua(oHinh, ban); }      // khung dựng mạch: vẫn phải thấy và sửa được mạch đang lỗi
          oBao.textContent = C.loi?.(ban) ?? T("Mạch này không giải được với các giá trị đang chọn.", "This circuit cannot be solved with the values chosen."); return; }
        if (coT) thu = -1;
        if (!coT) { kq.t = [0]; kq.x = [kq.x]; kq.i = [kq.i]; }
        oHinh.innerHTML = (C.veThem?.(p, kq, m) ?? "") + (C.anMach ? "" : soDo(ban, C.ten ?? ""));
        C.sua?.(oHinh, ban);
        const ma = new Map(m.pt.map((q, i) => [q, i]));
        day = [...oHinh.querySelectorAll("[data-day]")]; doan = [...oHinh.querySelectorAll("[data-doan]")].map((e) => [e, +e.dataset.doan]);
        lk = [...oHinh.querySelectorAll("[data-lk]")].map((e) => [e, ma.get(ban.pt[+e.dataset.lk])]);
        nut = [...oHinh.querySelectorAll("[data-nut]")]; congTac = [...oHinh.querySelectorAll("[data-cong-tac]")].map((e) => [e, ban.pt[+e.dataset.congTac].d]);
        const lay = (ten) => [...oHinh.querySelectorAll(`[data-${ten}]`)].map((e) => [e, ma.get(ban.pt[+e.getAttribute("data-" + ten).split(":")[0]])]);
        den = lay("led"); denBo = lay("led-bo"); chanBo = lay("chan-bo").map(([e, k]) => [e, m.pt[k], +e.dataset.chanBo.split(":")[1]]).filter(([, q, k]) => (q.noi ??= boMach.dungChan(ban, q))[k]); mayLk = lay("may").map(([e, k]) => [e, m.pt[k], kq.lk?.[m.pt[k].ten] ?? [], m.pt.slice(0, k).reduce((s, q) => s + mach.dongPhu(q), m.pt.length)]);
        chanLk = lay("chan-lk").map(([e, k]) => [e, m.pt[k], +e.dataset.chanLk.split(":")[1]]).filter(([, q, k]) => q.noi[k]);
        roLe = lay("ro-le").map(([e, k]) => [e, m.pt[k]]);
        pha = new Float64Array(doan.length + lk.length);
        cuc = Math.max(1e-9, ...kq.x.filter((_, i) => i % 8 === 0).flatMap((x) => Array.from(x.subarray(0, ban.so), Math.abs)));
        cucDong = Math.max(1e-15, ...kq.i.filter((_, i) => i % 8 === 0).flatMap((i) => i.map(Math.abs).filter(Number.isFinite)));
        oBao.textContent = C.bao?.(kq, p, m) ?? "";
        const ds = C.doThi?.(kq, p, m, ban) ?? [];
        while (oDo.children.length > ds.length + 1 || !oDo.children.length) { oDo.innerHTML = '<div class="mach-bang"></div>'; }
        while (oDo.children.length < ds.length + 1) oDo.insertBefore(document.createElement("figure"), oDo.lastChild);
        cacDo = ds.map((s, i) => [doThi(oDo.children[i], s), s]);
        bang(C.soSanh?.(kq, p, m), oDo.lastChild);
        thu = -1;
      };
      veDau = () => { bom = 0; thu = -1; };
      denLuc = (f) => { bom = Math.min(0.999, Math.max(0, f)); tua.value = bom * 1000; thu = -1; };
      hinh = (dt, di) => {
        if (!kq) return;
        if (coT && di) { bom = (bom + dt / (C.giayChay?.() ?? giay)) % 1; tua.value = bom * 1000; }
        const j = Math.min(kq.x.length - 1, Math.floor(bom * kq.x.length)), x = kq.x[j], i = kq.i[j];
        if (thu !== j) {
          thu = j;
          day.forEach((e) => { const n = +e.dataset.day; e.style.stroke = mauAp(n < 0 ? 0 : x[n], cuc); });
          nut.forEach((e) => { const n = ban.ten[e.dataset.nut]; e.textContent = mach.gon(n < 0 ? 0 : Math.abs(x[n]) < cuc * 1e-6 ? 0 : x[n], "V"); });
          congTac.forEach(([e, d]) => { const kin = mach.dongMach(d, kq.t[j]); e.children[0].style.display = kin ? "" : "none"; e.children[1].style.display = kin ? "none" : ""; });
          den.forEach(([e, k]) => { e.style.opacity = Math.min(1, Math.max(0, i[k]) / 0.01) ** 0.6; });          // sáng hẳn ở 10 mA
          roLe.forEach(([e, q]) => { const kin = Math.abs(x[q.nhanh]) * q.d.R / q.d.dc > (e.dataset.kin === "1" ? 0.1 : 0.75); e.dataset.kin = +kin; e.children[0].style.display = kin ? "" : "none"; e.children[1].style.display = kin ? "none" : ""; });
          chanBo.forEach(([e, q, k]) => { const v = (n) => (n < 0 ? 0 : x[n]); e.style.fill = mauAp(v(q.nut[k]) - v(q.nut[q.bo.gnd]), q.bo.vdd); });
          chanLk.forEach(([e, q, k]) => { const v = (n) => (n < 0 ? 0 : x[n]), g = q.may.k.gnd; e.style.fill = mauAp(v(q.nut[k]) - (g < 0 ? 0 : v(q.nut[g])), 3.3); });
          mayLk.forEach(([e, q, nhat, dau]) => {
            const t = kq.t[j], kieu = q.d.kieu; let s = null;
            for (const [luc, tt] of nhat) { if (luc > t) break; s = tt; }
            const dong = q.may.k.led ? i.slice(dau, dau + q.nut.length) : null;
            if (e._s === s && !dong && !["dc", "sr04", "mpu"].includes(kieu)) return;
            e._s = s; e.innerHTML = veMay(q, s, dong, t);
          });
          denBo.forEach(([e, k]) => { const { bo: b, nut: nq } = m.pt[k], v = (n) => (n < 0 ? 0 : x[n]), u = (v(nq[b.chan.indexOf(b.led[0])]) - v(nq[b.gnd])) / b.vdd; e.style.opacity = C.denBo?.(m.pt[k], j, kq) === false ? 0 : Math.max(0, Math.min(1, b.led[1] ? u : 1 - u)) ** 0.6; });
          if (coT) cacDo.forEach(([d, s]) => s.theoT && d.tai(kq.t[j]));
          C.buoc?.(j, kq, ban);
        }
        if (!di) return;
        const dd = mach.dongDay(ban, m.pt, i), toc = (v) => (Math.abs(v) < cucDong * 1e-4 ? 0 : Math.sign(v) * (Math.abs(v) / cucDong) ** 0.5 * 60 * dt);
        [...doan.map(([e, k]) => [e, dd[k]]), ...lk.map(([e, k]) => [e, i[k] ?? 0])].forEach(([e, v], k) => {
          pha[k] = (pha[k] - toc(v)) % 12;
          e.style.strokeDashoffset = pha[k];
          e.style.opacity = Math.abs(v) < cucDong * 1e-4 ? 0 : 1;
        });
      };
      tinhLai();
      // màn hình hẹp: hình rộng hơn khung thì cuộn sẵn tới phần mạch nối vào bo, vì bo chiếm hết phần nhìn thấy
      const bo = !C.sua && ban?.pt.find((q) => q.loai === "VDK");
      if (bo && ban.pt.some((q) => q.diem[0][0] > Math.max(...bo.diem.map((d) => d[0])))) oHinh.scrollLeft = oHinh.scrollWidth;
    }

    function canhSo() {
      let ban, L, du = 0;
      const day = [], tocDo = C.nhip ?? 12;
      const them = (chuHien, ham) => { const b = Object.assign(document.createElement("button"), { type: "button", className: "btn-control min-h-9 px-4 py-1.5", textContent: chuHien }); b.addEventListener("click", ham); oNut.append(b); };
      them(T("Từng nhịp", "One tick"), () => { chay = false; ghiNut(); L.nhip(); ve(); });
      const oMa = C.ma && document.createElement("figure"); if (oMa) oDo.append(oMa);
      const oSong = document.createElement("figure"); oDo.append(oSong);
      const oBang = document.createElement("div"); oBang.className = "mach-bang"; oDo.append(oBang);
      const RONG = 120;
      const ve = () => {
        day.forEach((e) => { const v = L.nut(+e.dataset.day); e.style.stroke = ["", "rgb(235,104,36)", "var(--mc3)", "rgb(220,38,38)"][v]; e.style.strokeWidth = v ? 3 : 2; e.style.strokeDasharray = v === 2 ? "4 4" : ""; });
        oHinh.querySelectorAll("[data-so]").forEach((e) => { e.textContent = "01ZX"[L.nut(+e.dataset.so)]; });
        oHinh.querySelectorAll("[data-den]").forEach((e) => e.classList.toggle("sang", L.nut(+e.dataset.den) === 1));
        oHinh.querySelectorAll("[data-vao]").forEach((e) => e.setAttribute("aria-checked", !!L.vao[e.dataset.vao]));
        const ds = C.song, h = 30, W = 560;
        oSong.innerHTML = `<figcaption>${T("Giản đồ thời gian", "Timing diagram")}</figcaption><svg viewBox="0 0 ${W} ${ds.length * h + 22}" role="img" aria-label="${T("Giản đồ thời gian", "Timing diagram")}">${ds.map(([t, nhan], i) => {
          let d = ""; const y = (v) => i * h + 24 - (v > 1 ? 0.5 : v) * 17, x = (k) => 60 + (k / RONG) * (W - 70);
          for (let k = 0; k <= RONG; k++) { const v = L.gt(t, RONG - k); d += k ? `H${x(k)}V${y(v)}` : `M${x(k)},${y(v)}`; }
          return `<text x="52" y="${i * h + 20}" text-anchor="end" class="dam">${thoat(nhan ?? t)}</text><path d="M60,${y(0)}H${W - 10}" class="luoi"/><path d="${d}" fill="none" stroke="${MAU[i % 4]}" stroke-width="2"/>`;
        }).join("")}<text x="${W - 10}" y="${ds.length * h + 16}" text-anchor="end">${T("thời gian →", "time →")}</text></svg>`;
        oBao.textContent = C.bao?.(L, p) ?? "";
        const b = C.bang?.(L, p);
        oBang.innerHTML = b ? `<table class="tbl"><thead><tr>${b.dau.map((c) => `<th>${thoat(c)}</th>`).join("")}</tr></thead><tbody>${b.dong.map((d) => `<tr${d.nay ? ' class="nay"' : ""}>${d.o.map((c) => `<td class="font-mono">${thoat(c)}</td>`).join("")}</tr>`).join("")}</tbody></table>` : "";
      };
      tinhLai = () => {
        ban = mach.doc(C.mach(p));
        const cu = L?.vao ?? dat._vao; L = mach.logic(ban);
        if (cu) for (const k in cu) if (k in L.vao) L.vao[k] = cu[k];
        L.nhip(C.truoc ?? 40);
        if (oMa) oMa.innerHTML = `<figcaption>Verilog</figcaption><pre class="mach-ma">${thoat(C.ma(p))}</pre>`;
        oHinh.innerHTML = (C.veThem?.(p, L) ?? "") + (C.anMach ? "" : soDo(ban, C.ten ?? ""));
        day.splice(0, day.length, ...oHinh.querySelectorAll("[data-day]"));
        oHinh.querySelectorAll("[data-vao]").forEach((e) => {
          const doi = () => { L.vao[e.dataset.vao] ^= 1; if (!chay) L.nhip(); ve(); };
          e.addEventListener("click", doi);
          e.addEventListener("keydown", (s) => { if (s.key === " " || s.key === "Enter") { s.preventDefault(); doi(); } });
        });
        ve();
      };
      hinh = (dt, di) => { if (!di) return; du += dt * tocDo; if (du >= 1) { L.nhip(Math.floor(du)); du %= 1; ve(); } };
      tinhLai();
    }
  }
  return { dung, soDo, doThi, mauAp, chu, net, thoat, ve1, TEN_LK };
})();
