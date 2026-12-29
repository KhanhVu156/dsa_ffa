// Máy giải mạch điện cho mục /ic: sơ đồ viết bằng chữ, hình vẽ và mạng nút lấy từ cùng một bản nên không lệch nhau.
// Mỗi dòng: LOẠI tên x,y [x,y] tham=số. Hai điểm nối với nhau khi dây W đi qua chúng. Tệp này không đụng tới DOM (chạy được bằng Node).
const mach = (() => {
  const TIEN_TO = { f: 1e-15, p: 1e-12, n: 1e-9, u: 1e-6, m: 1e-3, k: 1e3, M: 1e6, G: 1e9 };
  const NHIET = 8.617333e-5;                                  // k/q, V/K
  function so(s) {
    const m = /^([-+]?[\d.]+(?:e[-+]?\d+)?)([fpnumkMG]?)$/.exec(s);
    return m ? +m[1] * (TIEN_TO[m[2]] ?? 1) : s;
  }
  // 4700 -> "4,7 k"; số gọn để đặt cạnh linh kiện và trong bảng
  let phay = false;
  const gon = (v, donVi, chu) => { const s = gonGoc(v, donVi, chu); return (phay ? s.replace(".", ",") : s).replace("-", "−"); };
  function gonGoc(v, donVi = "", chu = 3) {
    if (!Number.isFinite(v)) return "–";
    if (["%", "°", "dB", "V/V"].includes(donVi)) return `${+v.toPrecision(chu)} ${donVi}`;
    v = +v.toPrecision(chu);
    const a = Math.abs(v);
    if (a < 1e-15) return `0 ${donVi}`.trim();
    const bac = donVi ? Math.min(3, Math.max(-5, Math.floor(Math.log10(a * (1 + 1e-9)) / 3))) : 0;
    return `${+(v / 10 ** (3 * bac)).toPrecision(chu)} ${["f", "p", "n", "µ", "m", "", "k", "M", "G"][bac + 5]}${donVi}`.trim();
  }

  // ---------------- Đọc sơ đồ ----------------
  const cong = (n) => ({ 1: [0], 2: [-1, 1], 3: [-1, 0, 1], 4: [-1.5, -0.5, 0.5, 1.5] })[n];
  const CONG = ["AND", "OR", "NAND", "NOR", "XOR", "XNOR"];
  // Vị trí các chân tính từ gốc (x, y), theo thứ tự nối vào máy giải
  function chan(l, d) {
    const lat = d.trai ? -1 : 1;
    if (l === "N" || l === "P") return [[2 * lat, l === "N" ? -2 : 2], [0, 0], [2 * lat, l === "N" ? 2 : -2]];         // D, G, S
    if (l === "Q" || l === "QP") return [[2 * lat, l === "Q" ? -2 : 2], [0, 0], [2 * lat, l === "Q" ? 2 : -2]];         // C, B, E
    if (l === "OA" || l === "SS") return d.dao ? [[0, -1], [0, 1], [4, 0]] : [[0, 1], [0, -1], [4, 0]];               // +, -, ra
    if (l === "T555") return [[5, 1], [0, 1], [0, 3], [0, 5], [2.5, 6], [2.5, 0]];                                     // OUT, DISCH, THRESH, TRIG, GND, VCC
    if (CONG.includes(l)) return [...cong(d.n ?? 2).map((y) => [0, y]), [3, 0]];
    if (l === "NOT" || l === "BUF") return [[0, 0], [2, 0]];
    if (l === "RL") return [[0, 0], [0, 4], [4 * lat, 0], [4 * lat, 4]];                                                // hai đầu cuộn dây, hai đầu tiếp điểm thường mở
    if (l === "VDK") return boMach.BO[d.bo].vt;                                                                          // bo vi điều khiển, xem bo_mach.js
    if (l === "LK") return linhKien.LK[d.kieu].vt;                                                                         // linh kiện số, xem linh_kien.js
    if (l === "BT") return [[0, 0], [4 * lat, 2], [0, 4]];                                                                // biến trở: hai đầu và con chạy ở giữa
    if (l === "MX") return [[0, 0], [0, 2], [4, 1]];                                                                      // bộ trộn: hai ngõ vào, ngõ ra
    if (l === "PFD") return [[0, 0], [6, 0]];                                                                            // pha vào, dòng bơm ra
    if (l === "TRI") return [[0, 0], [1, 1], [2, 0]];                                                                   // vào, cho phép, ra
    if (l === "FA") return [[-1, -2], [1, -2], [-2, 0], [0, 2], [2, 0]];                                              // A, B, C vào, S, C ra
    if (l === "DFF" || l === "TFF") return [[0, -1], [0, 1], [4, -1], [4, 1]];                                         // D, CK, Q, Q'
    if (l === "JK") return [[0, -1], [0, 0], [0, 1], [4, -1], [4, 1]];                                                // J, CK, K, Q, Q'
    return null;
  }
  function doc(chu) {
    const pt = [], day = [];
    for (const dong of chu.split("\n")) {
      const [loai, ...tu] = dong.trim().split(/\s+/);
      if (!loai) continue;
      const diem = [], d = {};
      let ten = "";
      for (const w of tu) {
        const m = /^(-?[\d.]+),(-?[\d.]+)$/.exec(w), g = w.indexOf("=");
        if (m) diem.push([+m[1], +m[2]]);
        else if (g > 0) d[w.slice(0, g)] = so(w.slice(g + 1));
        else if (!ten && !diem.length) ten = w;
        else d[w] = 1;
      }
      if (loai === "W") { day.push(diem); continue; }
      const c = chan(loai, d);
      pt.push({ loai, ten: ten || loai, goc: diem[0], diem: c ? c.map(([x, y]) => [diem[0][0] + x, diem[0][1] + y]) : diem, d });
    }
    return noi(pt, day);
  }
  // Gộp các điểm nối với nhau thành nút, tách dây tại mỗi chỗ nối
  function noi(pt, day) {
    const K = ([x, y]) => `${x},${y}`, cha = new Map(), diem = new Map();
    const them = (p) => { const k = K(p); if (!cha.has(k)) { cha.set(k, k); diem.set(k, p); } return k; };
    const goc = (k) => { while (cha.get(k) !== k) k = cha.get(k); return k; };
    pt.forEach((p) => p.diem.forEach(them));
    day.forEach((w) => w.forEach(them));
    const doan = [];
    for (const w of day) for (let i = 1; i < w.length; i++) {
      const [[x1, y1], [x2, y2]] = [w[i - 1], w[i]];
      const tren = [...diem.values()].filter(([x, y]) => (x - x1) * (y2 - y1) === (y - y1) * (x2 - x1)
        && x >= Math.min(x1, x2) && x <= Math.max(x1, x2) && y >= Math.min(y1, y2) && y <= Math.max(y1, y2))
        .sort((a, b) => Math.hypot(a[0] - x1, a[1] - y1) - Math.hypot(b[0] - x1, b[1] - y1));
      for (let j = 1; j < tren.length; j++) {
        doan.push([tren[j - 1], tren[j]]);
        cha.set(goc(K(tren[j - 1])), goc(K(tren[j])));
      }
    }
    // nguồn cùng tên và đất là một nút dù không có dây nối trên hình
    const chung = {};
    for (const p of pt) if (p.loai === "GND" || p.loai === "CC" || p.loai === "NOI") {
      const t = p.loai === "GND" ? "0" : p.ten, k = K(p.diem[0]);
      if (chung[t]) cha.set(goc(k), goc(chung[t])); else chung[t] = k;
    }
    const so = new Map([[chung["0"] ? goc(chung["0"]) : "", -1]]), nut = (p) => { const g = goc(K(p)); if (!so.has(g)) so.set(g, so.size - 1); return so.get(g); };
    pt.forEach((p) => { p.nut = p.diem.map(nut); });
    const ten = {};
    pt.forEach((p) => { if (["NUT", "CC", "NOI", "VAO", "DEN", "XUNG"].includes(p.loai)) ten[p.ten] = p.nut[0]; });
    return { pt, day, doan: doan.map((d) => ({ d, nut: nut(d[0]) })), ten, so: Math.max(...so.values()) + 1, K };
  }

  // ---------------- Đại số ----------------
  function khu(A, b, n) {                                     // Gauss có chọn trụ, nghiệm ghi vào b
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let r = c + 1; r < n; r++) if (Math.abs(A[r * n + c]) > Math.abs(A[p * n + c])) p = r;
      if (Math.abs(A[p * n + c]) < 1e-30) throw new Error("Mạch suy biến");
      if (p !== c) { for (let k = c; k < n; k++) [A[p * n + k], A[c * n + k]] = [A[c * n + k], A[p * n + k]]; [b[p], b[c]] = [b[c], b[p]]; }
      for (let r = c + 1; r < n; r++) {
        const f = A[r * n + c] / A[c * n + c];
        if (f) { for (let k = c; k < n; k++) A[r * n + k] -= f * A[c * n + k]; b[r] -= f * b[c]; }
      }
    }
    for (let r = n - 1; r >= 0; r--) {
      for (let k = r + 1; k < n; k++) b[r] -= A[r * n + k] * b[k];
      b[r] /= A[r * n + r];
    }
    return b;
  }

  // ---------------- Linh kiện ----------------
  function song(d, t) {                                       // điện áp hoặc dòng của nguồn tại thời điểm t
    if (d.bac) return d.cao * +(d.bac[1 + Math.floor(t * d.f + 1e-9)] ?? d.bac.at(-1));   // dãy bậc, vd bac=b0110: mỗi bậc dài 1/f
    if (d.sin) return (d.dc ?? 0) + d.sin * (1 + (d.am ?? 0) * Math.sin(2 * Math.PI * (d.fm ?? 0) * t)) * Math.sin(2 * Math.PI * d.f * t + (d.pha ?? 0) - (d.df ? d.df / d.fm * Math.cos(2 * Math.PI * d.fm * t) : 0));      // am: độ sâu điều biên; df: độ lệch tần (Hz); fm: tần số tin
    if (d.vuong) { const p = (t * d.f + (d.tre ?? 0)) % 1; return p < (d.duty ?? 0.5) ? d.cao : d.thap ?? 0; }
    if (d.tam) { const p = (t * d.f + 0.25) % 1; return (d.dc ?? 0) + d.tam * (p < 0.5 ? 4 * p - 1 : 3 - 4 * p); }
    if (d.buoc !== undefined) return t > (d.luc ?? 0) ? d.buoc : d.dau ?? 0;
    return d.dc ?? 0;
  }
  // MOSFET theo phương trình bậc hai (Razavi chương 2); (1 + λVDS) đặt ở cả hai vùng cho dòng liền mạch tại biên
  function mos(d, p, vd, vg, vs, vb) {
    const s = p ? -1 : 1;
    [vd, vg, vs, vb] = [vd * s, vg * s, vs * s, vb * s];
    const dao = vd < vs;
    if (dao) [vd, vs] = [vs, vd];
    const vds = vd - vs, vsb = Math.max(vs - vb, -0.3), phi = d.phi ?? 0.7, ga = d.ga ?? 0, la = d.la ?? 0;
    const vth = d.vt + ga * (Math.sqrt(phi + vsb) - Math.sqrt(phi)), vov = vg - vs - vth, k = d.k;
    let id = 0, gm = 0, gds = 0, vung = "tat";
    if (d.nw) {                                               // liền từ dưới ngưỡng tới trên ngưỡng; dưới ngưỡng trùng Gray 1.252, d.nw là hệ số n
      const vt = NHIET * 300, u = [vov / (d.nw * vt), vov / (d.nw * vt) - vds / vt], F = u.map((x) => (x > 80 ? x / 2 : Math.log1p(Math.exp(x / 2)))), D = u.map((x, i) => F[i] / (1 + Math.exp(-x / 2)));
      const g0 = 2 * d.nw * k * vt * vt, f = 1 + la * vds, q = F[0] ** 2 - F[1] ** 2;
      id = g0 * q * f; gm = g0 * (D[0] - D[1]) / (d.nw * vt) * f; gds = g0 * (D[1] / vt * f + q * la); vung = vov < 0 ? "duoi_nguong" : vds < vov / d.nw ? "tuyen_tinh" : "bao_hoa";
    } else if (d.es && vov > 0) {                             // bão hoà vận tốc, d.es = Ec·L (Gray 1.215, 1.220, 1.223)
      const E = d.es, r = Math.sqrt(1 + 2 * vov / E), va = E * (r - 1), f = 1 + la * vds;
      if (vds < va) { vung = "tuyen_tinh"; const m = 1 + vds / E, q = vov * vds - vds * vds / 2; id = k * q / m * f; gm = k * vds / m * f; gds = k * ((vov - vds) / m - q / (E * m * m)) * f + k * q / m * la; }
      else { vung = "bao_hoa"; id = k / 2 * va * va * f; gm = k * va / r * f; gds = k / 2 * va * va * la; }
    } else if (vov > 0) {
      const f = 1 + la * vds;
      if (vds < vov) { vung = "tuyen_tinh"; const q = vov * vds - vds * vds / 2; id = k * q * f; gm = k * vds * f; gds = k * (vov - vds) * f + k * q * la; }
      else { vung = "bao_hoa"; id = k / 2 * vov * vov * f; gm = k * vov * f; gds = k / 2 * vov * vov * la; }
    }
    return { id: s * (dao ? -id : id), idd: s * id, gm, gds, gmb: gm * ga / (2 * Math.sqrt(phi + vsb)), dao, vth, vov, vds, vung };
  }
  function diot(d, v, T, chiIs) {
    const vt = NHIET * T * (d.nn ?? 1);
    // Is theo nhiệt độ (Razavi 12.3, m = −3/2); dt là số lần diện tích
    const is = (d.is ?? 1e-14) * (d.dt ?? 1) * (T / 300) ** 2.5 * Math.exp((1.12 / NHIET) * (1 / 300 - 1 / T));
    if (chiIs) return is;
    const vm = vt * Math.log(10 / is);                        // trên 10 A kéo thẳng để Newton không tràn số
    if (v > vm) return [10 + 10 / vt * (v - vm), 10 / vt];
    const e = Math.exp(Math.max(v / vt, -40));
    return [is * (e - 1), is * e / vt];
  }

  // Transistor lưỡng cực theo Ebers–Moll, có điện áp Early (Gray 1.35, 1.47, 1.56, 1.72). p: loại pnp. Trả về dòng vào C, B và đạo hàm theo VBE, VBC
  function bjt(d, p, vc, vb, ve, T) {
    const s = p ? -1 : 1, vt = NHIET * T, bf = d.bf ?? 100, br = d.br ?? 1, is = diot(d, -100 * vt, T, 1);
    const vbe = s * (vb - ve), vbc = s * (vb - vc), vce = vbe - vbc, la = vce > 0 && d.va ? 1 / d.va : 0, f = 1 + la * vce;
    const [ie, ge] = diot(d, vbe, T), [ic0, gc] = diot(d, vbc, T), icc = ie - ic0;
    return { ic: s * (icc * f - ic0 / br), ib: s * (ie / bf + ic0 / br), gm: ge * f + icc * la, gmc: -gc * f - icc * la - gc / br, gpi: ge / bf, gmu: gc / br,
      go: icc * la, vbe, vce, is, vung: vbe < 0.4 ? "tat" : vbc > 0.4 ? "bao_hoa" : "khuech_dai" };
  }
  // Nút nhấn: đóng từ d.tu đến d.den (giây), lặp lại sau mỗi d.ky nếu có; trong d.nay giây sau mỗi lần đổi, tiếp điểm nảy bảy nhịp
  function nutNhan(d, t) {
    const u = d.ky > 0 ? t % d.ky : t, tu = d.tu <= u && u < d.den, e = u - (tu ? d.tu : d.den);
    return d.nay > 0 && e >= 0 && e < d.nay ? (Math.floor(e / d.nay * 7) % 2 === 0) === tu : tu;
  }
  const dongMach = (d, t) => (d.den !== undefined ? nutNhan(d, t) : d.f ? (((t * d.f + (d.pha ?? 0)) % 1) + 1) % 1 < (d.duty ?? 0.5) : d.dong);       // công tắc đóng ngắt theo xung nhịp f

  // Cảm biến kiểu điện trở: đi từ R tới R2 rồi quay về trong mỗi d.ky giây
  const camBien = (d, t) => { const u = d.ky > 0 ? (t / d.ky) % 1 : 0; return d.R + (d.R2 - d.R) * (u < 0.5 ? 2 * u : 2 - 2 * u); };

  // Số dòng ghi thêm sau dòng chính cho mỗi linh kiện nhiều chân, theo thứ tự linh kiện
  const dongPhu = (p) => (["Q", "QP", "RL", "BT"].includes(p.loai) ? 1 : ["VDK", "LK"].includes(p.loai) ? p.nut.length : 0);
  // Điện trở hai nửa của biến trở; pt là vị trí con chạy tính từ chân thứ nhất, 0–100 %
  const haiNua = (d) => { const a = Math.min(0.999, Math.max(0.001, d.vtri / 100)); return [d.R * a, d.R * (1 - a)]; };
  const LED_DOAN = { nn: 2, is: 1.5e-19 };

  // Đổi bản vẽ thành máy giải. T: nhiệt độ (K)
  function may(ban, T = 300) {
    const pt = ban.pt.filter((p, i) => !["GND", "NUT", "NOI", "DEN"].includes(p.loai) && !(p.loai === "CC" && ban.pt.findIndex((q) => q.loai === "CC" && q.ten === p.ten) < i)), nN = ban.so;
    let n = nN;
    pt.forEach((p) => { if (["V", "L", "OA", "SS", "CC", "T555", "RL"].includes(p.loai)) p.nhanh = n++; if (p.loai === "VDK") { p.bo = boMach.BO[p.d.bo]; p.ch = p.bo.chan.map((t) => boMach.che(p.d[t])); } if (p.loai === "LK") { p.may = linhKien.tao(p); p.noi = boMach.dungChan(ban, p); } });
    const lk = pt.filter((p) => p.loai === "LK"), nghe = [];
    const phi = pt.some((p) => ["N", "P", "D", "Q", "QP", "MX"].includes(p.loai) || p.may?.k.led);
    let A = new Float64Array(n * n), b = new Float64Array(n), B = null;
    const g = (i, j, v) => { if (i >= 0 && j >= 0) A[i * n + j] += v; }, r = (i, v) => { if (i >= 0) b[i] += v; };
    const dan = (i, j, G) => { g(i, i, G); g(j, j, G); g(i, j, -G); g(j, i, -G); };
    const V = (x, i) => (i < 0 ? 0 : x[i]);
    const trangThai = () => pt.map((p) => ({ che: p.d.che ?? 0, cao: p.d.cao ?? 0, v1: p.d.ic ?? 0, v2: 0, i: 0 }));

    // Giữ điện áp tiếp giáp không nhảy quá xa giữa hai lần lặp Newton (như pnjlim của SPICE); hut báo lần lặp này còn bị giữ
    let hut = false;
    function han(s, h, v, T) {
      const vt = NHIET * T, cu = Math.max((s.j ??= [0, 0])[h], 0.6);
      if (v > cu + 2 * vt) { v = cu + vt * Math.log1p((v - cu) / vt); hut = true; }
      return (s.j[h] = v);
    }
    // kieu: "dc" | "qd" (quá độ) | "ac"; h0 v + (h1 v1 + h2 v2) là đạo hàm theo thời gian
    function lap(x, st, c) {
      A.fill(0); b.fill(0); B?.fill(0);
      for (let i = 0; i < nN; i++) { A[i * n + i] += c.gmin + (c.neo ?? 0); if (c.neo) b[i] += c.neo * c.x0[i]; }
      pt.forEach((p, m) => {
        const d = p.d, s = st[m], k = p.nhanh, [a, e, o] = p.nut;
        if (p.loai === "R") dan(a, e, 1 / d.R);
        else if (p.loai === "SW") dan(a, e, dongMach(d, c.tg ?? c.t) ? 1 / (d.ron ?? 1e-3) : 1e-12);
        else if (p.loai === "CB") dan(a, e, 1 / camBien(d, c.t));
        else if (p.loai === "VDK") {
          const dat = p.nut[p.bo.gnd];
          p.ch.forEach((ch, i) => { if (i === p.bo.gnd) return; const [G, E] = boMach.nguon(p.bo, i, ch, c.tg ?? c.t); dan(p.nut[i], dat, G); if (c.kieu !== "ac") { r(p.nut[i], G * E); r(dat, -G * E); } });
        } else if (p.loai === "BT") { const [r1, r2] = haiNua(d); dan(a, e, 1 / r1); dan(e, o, 1 / r2); }
        else if (p.loai === "MX") {                           // ngõ ra là nguồn dòng kh·Va·Vb qua 1 kΩ xuống đất, tuyến tính hoá quanh nghiệm trước
          const G = 1e-3, [va, vb, h] = [V(x, a), V(x, e), (d.kh ?? 1) * 1e-3];
          g(o, o, G); g(o, a, -h * vb); g(o, e, -h * va);
          if (c.kieu !== "ac") r(o, -h * va * vb);
        } else if (p.loai === "LK") {
          const q = p.may, K = q.k, dat = K.gnd < 0 ? -1 : p.nut[K.gnd], nguon = K.vcc < 0 ? -1 : p.nut[K.vcc];
          if (nguon !== -1 && K.tai) dan(nguon, dat, K.tai / 5e3);
          for (const [i, R] of K.keo ?? []) dan(p.nut[i], nguon, 1 / R);
          if (K.dauDo) p.nut.forEach((j) => g(j, j, 1 / K.dauDo));
          q.ra.forEach((s, i) => {
            const j = p.nut[i];
            if (!s) return;
            if (s[2] === "V") dan(j, nguon, s[0]);
            else if (s[2] === "V*") { g(j, j, s[0]); g(j, nguon, -s[0] * s[1]); g(j, dat, -s[0] * (1 - s[1])); g(dat, j, -s[0]); g(dat, nguon, s[0] * s[1]); g(dat, dat, s[0] * (1 - s[1])); }
            else { dan(j, dat, s[0]); if (c.kieu !== "ac") { r(j, s[0] * s[1]); r(dat, -s[0] * s[1]); } }
          });
          for (const [i1, i2] of K.led ?? []) { const [j1, j2] = [p.nut[i1], p.nut[i2]], v = V(x, j1) - V(x, j2), [i, G] = diot(LED_DOAN, v, T); dan(j1, j2, G); if (c.kieu !== "ac") { r(j1, G * v - i); r(j2, i - G * v); } }
        } else if (p.loai === "RL") {                         // cuộn dây là L nối tiếp R; đủ dòng thì tiếp điểm đóng (s.cao)
          g(a, k, 1); g(e, k, -1); g(k, a, 1); g(k, e, -1); A[k * n + k] -= d.R;
          if (c.kieu === "qd") { A[k * n + k] -= d.L * c.h0; b[k] += d.L * (c.h1 * s.v1 + c.h2 * s.v2); }
          dan(o, p.nut[3], s.cao ? 20 : 1e-12);
        }
        else if (p.loai === "C") {
          if (c.kieu === "qd") { dan(a, e, d.C * c.h0); const q = d.C * (c.h1 * s.v1 + c.h2 * s.v2); r(a, -q); r(e, q); }
          if (B) { const w = c.w * d.C, gg = (i, j, v) => { if (i >= 0 && j >= 0) B[i * n + j] += v; }; gg(a, a, w); gg(e, e, w); gg(a, e, -w); gg(e, a, -w); }
        } else if (p.loai === "I") { const i = c.kieu === "ac" ? d.ac ?? 0 : song(d, c.t) * c.buoc; r(a, -i); r(e, i); }
        else if (p.loai === "V" || p.loai === "CC" || p.loai === "L") {
          const am = p.loai === "CC" ? -1 : e;
          g(a, k, 1); g(am, k, -1); g(k, a, 1); g(k, am, -1);
          if (p.loai === "L") { if (c.kieu === "qd") { A[k * n + k] -= d.L * c.h0; b[k] += d.L * (c.h1 * s.v1 + c.h2 * s.v2); } if (B) B[k * n + k] -= c.w * d.L; }
          else b[k] += c.kieu === "ac" ? d.ac ?? 0 : (p.loai === "CC" ? d.V : song(d, d.vuong ? c.tg ?? c.t : c.t)) * c.buoc;
        } else if (p.loai === "G") {                          // nguồn dòng điều khiển bằng áp giữa hai nút tên cp, cn
          const cp = nut(p.d.cp), cn = p.d.cn === undefined ? -1 : nut(p.d.cn);
          g(a, cp, d.gm); g(a, cn, -d.gm); g(e, cp, -d.gm); g(e, cn, d.gm);
        } else if (p.loai === "D") {
          const v = V(x, a) - V(x, e), [i, G] = diot(d, v, T);
          dan(a, e, G);
          if (c.kieu !== "ac") { r(a, G * v - i); r(e, i - G * v); }
        } else if (p.loai === "N" || p.loai === "P") {
          const nen = d.b ? (p.loai === "N" ? -1 : ban.ten.VDD) : o, vs = [a, e, o, nen].map((i) => V(x, i));
          const q = mos(d, p.loai === "P", ...vs), [D, S, vD, vS] = q.dao ? [o, a, vs[2], vs[0]] : [a, o, vs[0], vs[2]];
          dan(D, S, q.gds);
          for (const [cuc, G] of [[e, q.gm], [nen, q.gmb]]) { g(D, cuc, G); g(D, S, -G); g(S, cuc, -G); g(S, S, G); }
          const i0 = q.idd - q.gds * (vD - vS) - q.gm * (vs[1] - vS) - q.gmb * (vs[3] - vS);
          if (c.kieu !== "ac") { r(D, -i0); r(S, i0); }
        } else if (p.loai === "Q" || p.loai === "QP") {       // a: C, e: B, o: E
          const dau0 = p.loai === "QP" ? -1 : 1, [be, bc] = [[o, 0], [a, 1]].map(([j, h]) => dau0 * han(s, h, dau0 * (V(x, e) - V(x, j)), T)), q = bjt(d, dau0 < 0, be - bc, be, 0, T);
          for (const [cuc, G1, G2, i] of [[a, q.gm, q.gmc, q.ic], [e, q.gpi, q.gmu, q.ib]]) for (const [m2, dau] of [[cuc, 1], [o, -1]]) {
            g(m2, e, dau * (G1 + G2)); g(m2, o, -dau * G1); g(m2, a, -dau * G2);
            if (c.kieu !== "ac") r(m2, -dau * (i - G1 * be - G2 * bc));
          }
        } else if (p.loai === "OA") {                         // a: +, e: -, o: ra
          const wt = 2 * Math.PI * (d.ft ?? 1e8), a0 = d.a0 ?? 1e6, vos = d.vos ?? 0;
          g(o, k, 1);
          if (c.kieu !== "ac") { r(a, -(d.ibp ?? 0)); r(e, -(d.ibn ?? 0)); }
          if (c.kieu !== "ac" && Math.abs(s.che) === 2) { g(k, o, 1); b[k] = Math.sign(s.che) * (d.vs ?? 13); }
          else if (c.kieu !== "ac" && Math.abs(s.che) === 1) { g(k, o, c.h0); b[k] = Math.sign(s.che) * d.sr - c.h1 * s.v1 - c.h2 * s.v2; }
          else {
            g(k, a, -1); g(k, e, 1); g(k, o, 1 / a0);
            if (c.kieu === "qd") { g(k, o, c.h0 / wt); b[k] += -(c.h1 * s.v1 + c.h2 * s.v2) / wt; }
            if (c.kieu !== "ac") b[k] += vos;
            if (B && o >= 0) B[k * n + o] += c.w / wt;
          }
        } else if (p.loai === "PFD") { if (c.kieu === "qd") r(e, s.i); }
        else if (p.loai === "SS") { g(o, k, 1); g(k, o, 1); b[k] = s.cao ? d.voh : d.vol; }
        else if (p.loai === "T555") {                         // OUT, DISCH, THRESH, TRIG, GND, VCC
          const [ra, xa, , , , cc] = p.nut;
          g(ra, k, 1); g(k, ra, 1);
          if (s.cao) g(k, cc, -1);
          dan(xa, -1, s.cao ? 1e-12 : 0.1);
          dan(cc, -1, 1e-6);
        }
      });
    }
    // Sau mỗi nghiệm thử, op-amp có thể phải đổi chế độ: 0 tuyến tính, ±1 trượt (slew), ±2 bão hoà
    function doiChe(x, st, c) {
      let doi = false;
      pt.forEach((p, m) => {
        if (p.loai !== "OA") return;
        const d = p.d, s = st[m], [a, e, o] = p.nut, vs = d.vs ?? 13, ra = V(x, o), qd = c.kieu === "qd";
        const keo = V(x, a) - V(x, e) + (d.vos ?? 0) - ra / (d.a0 ?? 1e6), toc = 2 * Math.PI * (d.ft ?? 1e8) * keo;
        let moi = s.che;
        const dv = qd ? c.h0 * ra + c.h1 * s.v1 + c.h2 * s.v2 : 0;
        if (s.che === 0) { if (ra > vs * (1 + 1e-9)) moi = 2; else if (ra < -vs * (1 + 1e-9)) moi = -2; else if (qd && d.sr && Math.abs(dv) > d.sr * (1 + 1e-6)) moi = Math.sign(dv); }
        else if (Math.abs(s.che) === 1) { const h = s.che; if (h * ra > vs) moi = 2 * h; else if (h * toc < d.sr) moi = 0; }
        else if (Math.sign(s.che) * keo < 0) moi = 0;
        if (moi !== s.che) { s.che = moi; doi = true; }
      });
      return doi;
    }
    function giai(x, st, c, lan = 150) {
      for (let l = 0; l < lan; l++) {
        hut = false; lap(x, st, c);
        const y = khu(A, Float64Array.from(b), n);
        let lech = 0;
        for (let i = 0; i < nN; i++) lech = Math.max(lech, Math.abs(y[i] - x[i]));
        if (phi && (lech > 0.5 || (l > 40 && lech > 0.01))) { const f = Math.min(l > 40 ? 0.3 : 1, 0.5 / lech);   // lặp mãi không yên thì đi bước ngắn lại
          for (let i = 0; i < n; i++) x[i] += f * (y[i] - x[i]); continue; }
        x.set(y);
        const doi = l < 40 && doiChe(x, st, c);
        if (!doi && !hut && (!phi || lech < 1e-9)) return x;
      }
      throw new Error("Không hội tụ");
    }
    const soSanh = (x, st) => {
      let doi = false;
      pt.forEach((p, m) => {
        const s = st[m], cu = s.cao;
        if (p.loai === "RL") { const i = Math.abs(x[p.nhanh]) * p.d.R / p.d.dc; if (i > 0.75) s.cao = 1; else if (i < 0.1) s.cao = 0; }      // hút ở 75 %, nhả ở 10 % điện áp danh định
        if (p.loai === "SS") s.cao = V(x, p.nut[0]) > V(x, p.nut[1]) ? 1 : 0;
        if (p.loai === "T555") { const cc = V(x, p.nut[5]); if (V(x, p.nut[3]) < cc / 3) s.cao = 1; else if (V(x, p.nut[2]) > cc * 2 / 3) s.cao = 0; }
        doi ||= s.cao !== cu;
      });
      return doi;
    };
    function dc(x0, st = trangThai(), t = 0) {
      let x = x0 ? Float64Array.from(x0) : new Float64Array(n);
      const c = { kieu: "dc", t, gmin: 1e-12, buoc: 1 };
      for (let l = 0; l < 4; l++) {
        try { giai(x, st, c); } catch (e) {                    // không hội tụ thẳng: để mạch tự bò tới điểm tĩnh theo thời gian giả
          x = new Float64Array(n); st = trangThai();
          for (let i = 0, neo = 1; neo > 1e-9; i++) {
            const x0 = Float64Array.from(x), st0 = st.map((s) => ({ ...s, j: s.j && [...s.j] }));
            try { giai(x, st, { ...c, kieu: "qd", h0: neo * 1e6, h1: -neo * 1e6, h2: 0, neo, x0 }); neo *= i < 60 ? 0.93 : 0.8; } catch (loi) {   // bước quá dài: quay lại, đi bước ngắn hơn
              if (i > 600 || neo > 1e6) throw loi;
              x = x0; st = st0; neo *= 4; continue;
            }
            pt.forEach((p, m) => { st[m].v1 = luu(p, x); });
          }
          giai(x, st, c);
        }
        if (!soSanh(x, st)) break;
      }
      return { x, st };
    }
    // Dòng qua từng linh kiện: chiều dương là từ chân thứ nhất sang chân thứ hai (MOSFET: vào cực máng; op-amp: ra khỏi ngõ ra)
    // Dòng cực gốc của các transistor lưỡng cực nối thêm vào cuối, theo thứ tự linh kiện
    function dong(x, st, c) {
      const goc = [], ra = pt.map((p, m) => {
        const d = p.d, [a, e, o] = p.nut, v = V(x, a) - V(x, e);
        if (p.loai === "R") return v / d.R;
        if (p.loai === "SW") return v * (dongMach(d, c.tg ?? c.t) ? 1 / (d.ron ?? 1e-3) : 1e-12);
        if (p.loai === "CB") return v / camBien(d, c.t);
        if (p.loai === "RL") { goc.push((V(x, o) - V(x, p.nut[3])) * (st[m].cao ? 20 : 1e-12)); return x[p.nhanh]; }
        if (p.loai === "VDK") { const ra = dongChan(p, x, c.tg ?? c.t); goc.push(...ra); return Math.max(...ra.map(Math.abs)); }
        if (p.loai === "LK") { const ra = dongLk(p, x); goc.push(...ra); return Math.max(...ra.map(Math.abs)); }
        if (p.loai === "BT") { const [r1, r2] = haiNua(d), i2 = (V(x, e) - V(x, o)) / r2; goc.push(i2); return v / r1; }
        if (p.loai === "MX") return (V(x, a) * V(x, e) * (d.kh ?? 1) - V(x, o)) * 1e-3;
        if (p.loai === "Q" || p.loai === "QP") { const q = bjt(d, p.loai === "QP", V(x, a), V(x, e), V(x, o), T); goc.push(q.ib); return q.ic; }
        if (p.loai === "C") return c.kieu === "qd" ? d.C * (c.h0 * v + c.h1 * st[m].v1 + c.h2 * st[m].v2) : 0;
        if (p.loai === "I") return song(d, c.t);
        if (p.loai === "G") return d.gm * (V(x, nut(d.cp)) - (d.cn === undefined ? 0 : V(x, nut(d.cn))));
        if (p.loai === "D") return diot(d, v, T)[0];
        if (p.loai === "PFD") return st[m].i;
        if (p.loai === "N" || p.loai === "P") return mos(d, p.loai === "P", V(x, a), V(x, e), V(x, o), d.b ? (p.loai === "N" ? 0 : V(x, ban.ten.VDD)) : V(x, o)).id;
        return p.loai === "V" || p.loai === "L" ? x[p.nhanh] : -x[p.nhanh];
      });
      return goc.length ? [...ra, ...goc] : ra;
    }
    // Dòng đi ra khỏi từng chân của một linh kiện số
    function dongLk(p, x) {
      const q = p.may, K = q.k, n_ = p.nut.map((j) => V(x, j)), dat = K.gnd < 0 ? 0 : n_[K.gnd], cc = K.vcc < 0 ? 0 : n_[K.vcc], ra = n_.map(() => 0);
      const tu = (i, j, a) => { ra[i] += a; if (j >= 0) ra[j] -= a; };        // dòng a ra khỏi chân i, lấy vào từ chân j
      if (K.tai && K.vcc >= 0) tu(K.gnd, K.vcc, (cc - dat) * K.tai / 5e3);
      for (const [i, R] of K.keo ?? []) tu(i, K.vcc, (cc - n_[i]) / R);
      if (K.dauDo) n_.forEach((v, i) => tu(i, -1, -v / K.dauDo));
      q.ra.forEach((s, i) => { if (!s) return; if (s[2] === "V") tu(i, K.vcc, s[0] * (cc - n_[i])); else tu(i, K.gnd, s[0] * ((s[2] === "V*" ? s[1] * (cc - dat) : s[1]) + dat - n_[i])); });
      for (const [i1, i2] of K.led ?? []) tu(i2, i1, diot(LED_DOAN, n_[i1] - n_[i2], T)[0]);
      return ra;
    }
    // Cho mọi linh kiện số (và người nghe của bo) xem điện áp vừa giải; trả về true nếu có chân ra vừa đổi, phải giải lại
    const vLk = (p, x) => { const g0 = p.may.k.gnd < 0 ? 0 : V(x, p.nut[p.may.k.gnd]); return (i) => V(x, p.nut[i]) - g0; };
    function docLk(x, tc) { let doi = false; for (const p of lk) { p.may.doc(tc, vLk(p, x)); if (p.may.doi) { p.may.doi = false; doi = true; } } for (const p of nghe) p.may.doc(tc, vLk(p, x)); return doi; }
    function henLk(t) { let doi = false; for (const p of lk) { p.may.chayHen(t); if (p.may.doi) { p.may.doi = false; doi = true; } } for (const p of nghe) p.may.chayHen(t); return doi; }
    const henSom = () => { let u = Infinity; for (const p of lk) u = Math.min(u, p.may.luc); for (const p of nghe) u = Math.min(u, p.may.luc); return u; };
    // Dòng đi ra khỏi từng chân của bo; chân GND nhận lại tổng của các chân kia
    function dongChan(p, x, t) {
      const dat = V(x, p.nut[p.bo.gnd]), ra = p.ch.map((ch, i) => { if (i === p.bo.gnd) return 0; const [G, E] = boMach.nguon(p.bo, i, ch, t); return G * (E - V(x, p.nut[i]) + dat); });
      ra[p.bo.gnd] = -ra.reduce((a, c) => a + c, 0);
      return ra;
    }
    const luu = (p, x) => (p.loai === "OA" ? V(x, p.nut[2]) : p.loai === "L" || p.loai === "RL" ? x[p.nhanh] : V(x, p.nut[0]) - V(x, p.nut[1]));
    // Bộ so pha – tần số kèm bơm điện tích: chân vào mang pha(VCO chia N) − pha chuẩn, tính bằng chu kỳ. Trong mỗi bước, thời điểm các sườn được
    // nội suy nên dòng trung bình của bước đúng cả khi xung bơm ngắn hơn bước tính.
    function soPha(x, x0, st, t0, t1) {
      pt.forEach((p, m) => {
        if (p.loai !== "PFD") return;
        const d = p.d, s = st[m], a = V(x, p.nut[0]), doc = (a - V(x0, p.nut[0])) / (t1 - t0);
        if (s.dem === undefined) Object.assign(s, { dem: [0, 0], tt: 0 });
        const h = t1 - t0, su = [];
        for (const j of [0, 1]) { const b = (j ? d.f * t0 + a : d.f * t0), c = b + (d.f + (j ? doc : 0)) * h; while (s.dem[j] + 1 <= c && su.length < 1e3) { s.dem[j]++; su.push([Math.max(0, (s.dem[j] - b) / (c - b)), j ? -1 : 1]); } }
        let truoc = 0, q = 0;
        for (const [u, dau] of su.sort((A, B) => A[0] - B[0])) { q += s.tt * (u - truoc); truoc = u; s.tt = Math.max(-1, Math.min(1, s.tt + dau)); }
        s.i = d.ip * (q + s.tt * (1 - truoc));
      });
    }
    function giaiChac(x, st, c) {
      const truoc = Float64Array.from(x);
      try { giai(x, st, c); } catch (e) {                      // mạch lật trạng thái đột ngột: neo vào nghiệm trước rồi nới dần
        x.set(truoc);
        for (let neo = 1, lan = 0; neo > 1e-9; lan++) {
          const x0 = Float64Array.from(x);
          try { giai(x, st, { ...c, neo, x0 }); neo *= 0.5; } catch (loi) { if (lan > 400) throw loi; x.set(x0); neo *= 3; }
        }
        giai(x, st, c);
      }
    }
    // Lần đổi trạng thái kế tiếp sau thời điểm t của công tắc, nguồn xung và chân PWM
    function suKien(t) {
      let som = henSom();
      const tuan = (f, tre, ...pha) => { const k = Math.floor(t * f + tre); for (let j = k; j < k + 2; j++) for (const q of pha) { const u = (j + q - tre) / f; if (u > t * (1 + 1e-12) + 1e-12) som = Math.min(som, u); } };
      for (const p of pt) {
        const d = p.d;
        if (p.loai === "SW" && d.den !== undefined) {
          const moc = [d.tu, d.den].flatMap((m) => (d.nay > 0 ? Array.from({ length: 8 }, (_, i) => m + d.nay * i / 7) : [m]));
          if (d.ky > 0) tuan(1 / d.ky, 0, 0, ...moc.filter((m) => m < d.ky).map((m) => m / d.ky)); else for (const m of moc) if (m > t * (1 + 1e-12) + 1e-12) som = Math.min(som, m);
        } else if (p.loai === "SW" && d.f) tuan(d.f, d.pha ?? 0, 0, d.duty ?? 0.5);
        else if (d.vuong) tuan(d.f, d.tre ?? 0, 0, d.duty ?? 0.5);
        else if (p.loai === "VDK") for (const c of p.ch) { if (c.k === "pwm" && c.duty > 0 && c.duty < 1) tuan(c.f, -c.t0 * c.f, 0, c.duty); else if (c.k === "uart") som = Math.min(som, boMach.canhUart(c, t)); }
      }
      return som;
    }
    // Chạy từng đoạn thời gian, để chương trình của người học đổi chân của bo giữa chừng. ghi(t0, t1, x, i) được gọi sau mỗi bước tính.
    // Bước ngắn ngay sau mỗi lần mạch đổi trạng thái rồi dài dần; mạch đã yên thì nhảy thẳng tới lần đổi kế tiếp.
    function tung(tHet, ghi, { tuKhong = true } = {}) {
      const coNho = pt.some((p) => ["C", "L", "RL", "OA"].includes(p.loai)), nguonLien = pt.filter((p) => p.d.sin || p.d.tam || p.loai === "CB" && p.d.ky > 0);
      const hMax = Math.min(tHet / 1000, ...nguonLien.map((p) => (p.d.f ? 1 / (40 * p.d.f) : p.d.ky / 200)));
      let t = 0, h = hMax / 100, hTruoc = 0, yen = false, x, st, i;
      ({ x, st } = tuKhong ? { x: new Float64Array(n), st: trangThai() } : dc(null, trangThai(), 0));
      if (!tuKhong) pt.forEach((p, m) => { st[m].v1 = st[m].v2 = luu(p, x); });
      const doi = () => { h = hMax / 100; hTruoc = 0; yen = false; nhay = true; };
      let tCu = 0, nhay = true;                                // lúc bắt đầu bước vừa rồi; mạch vừa đổi trạng thái ở đầu bước này
      function buoc(b, lai) {
        const x0 = lk.length || nghe.length ? Float64Array.from(x) : null, c = { kieu: "qd", t: t + b, tg: t + b / 2, gmin: 1e-12, buoc: 1, h0: 1 / b, h1: -1 / b, h2: 0 }, truoc = Float64Array.from(x);
        if (hTruoc) { c.h0 = (2 * b + hTruoc) / (b * (b + hTruoc)); c.h1 = -(b + hTruoc) / (b * hTruoc); c.h2 = b / (hTruoc * (b + hTruoc)); }
        giaiChac(x, st, c);
        if (x0) {
          for (let l = 0; l < 12 && docLk(x, t); l++) { nhay = true; giaiChac(x, st, c); }      // linh kiện số đáp ngay trong bước: giải lại tới khi các chân ra thôi đổi
          const som = henSom();
          if (!lai && som < t + b - 1e-12) { x.set(x0); buoc(Math.max(som - t, 1e-9), 1); return; }      // cạnh vừa rồi hẹn một việc giữa bước này: đi bước ngắn tới đúng lúc đó
          for (const p of lk) p.may.xl.chay?.(b, vLk(p, x));
        }
        i = dong(x, st, c);
        pt.forEach((p, m) => { st[m].v2 = st[m].v1; st[m].v1 = luu(p, x); });
        const t0 = tCu = t, vua = nhay; t += b; hTruoc = b; h = Math.min(hMax, b * 1.6); nhay = false;
        if (soSanh(x, st)) doi();
        else if (!nguonLien.length) yen = !coNho || truoc.every((v, j) => Math.abs(x[j] - v) / b * (tHet - t) < (j < nN ? 1e-4 : 1e-6));
        ghi(t0, t, x, i, vua);
        if (x0 && henLk(t)) doi();
      }
      // Đi tới tDen; dung() được hỏi sau mỗi bước, trả về true thì dừng sớm. kyCang: sau mỗi lần mạch đổi thì đi thử 1 µs trước, để dung() thấy cạnh đúng lúc
      function toi(tDen, dung, kyCang) {
        tDen = Math.min(tDen, tHet);
        while (tDen - t > 1e-12) {
          const ke = suKien(t), het = Math.min(tDen, ke);
          if (yen) { ghi(t, het, x, i, false); tCu = t; t = het; if (henLk(t)) doi(); } else if (kyCang && nhay && het - t > 1.5e-6) buoc(1e-6); else { const con = het - t, dai = coNho || nguonLien.length ? h : con; buoc(con <= dai * 1.01 ? con : Math.min(dai, con / 2)); }
          if (ke - t < 2e-12 + t * 2e-12) doi();
          if (dung?.()) return;
        }
      }
      return { toi, doi, gio: () => t, x: () => x, V: (j) => V(x, j), gan: (d, nut) => { const p = { loai: "LK", d, nut }; p.may = linhKien.tao(p); nghe.push(p); } };
    }
    // Chạy tới tHet và gom vết: KHUNG khung hình trung bình cho hình vẽ, từng cạnh thật ở các đầu dò của máy hiện sóng, và điều mỗi linh kiện số đã làm
    function ghiVet(tHet, { tuKhong = true, KHUNG = 1200, them } = {}) {
      const vet = { giay: tHet, t: [], x: [], i: [], song: [] }, doRong = tHet / KHUNG;
      let tongX = null, tongI = null, day = 0, o = 0;
      const cat = () => { vet.t.push((o + 0.5) * doRong); vet.x.push(tongX.map((v) => v / day)); vet.i.push(tongI.map((v) => v / day)); tongX = tongI = null; day = 0; };
      const TOI_DA = 400_000, do_ = lk.filter((p) => p.d.kieu === "osc").map((p) => { const s = { ten: p.ten, nut: p.nut, noi: p.noi, t: [], v: p.nut.map(() => []) }; vet.song.push(s); return s; });
      const chep = (s, t, x) => { const n = s.t.length; if (n > 1 && s.nut.every((j, k) => { const v = V(x, j); return Math.abs(s.v[k][n - 1] - v) < 1e-6 && Math.abs(s.v[k][n - 2] - v) < 1e-6; })) { s.t[n - 1] = t; return; } s.t.push(t); s.nut.forEach((j, k) => s.v[k].push(V(x, j))); };
      const s = tung(tHet, (t0, t1, x, i, vua) => {
        them?.(t0, t1, x, i);
        for (const d of do_) { if (d.t.length >= TOI_DA) { vet.songDay = true; continue; } if (vua) chep(d, t0, x); chep(d, t1, x); }
        while (t1 - t0 > 1e-15 && o < KHUNG) {
          const cuoi = (o + 1) * doRong, d = Math.min(t1, cuoi) - t0;
          if (d > 0) { tongX ??= new Float64Array(x.length); tongI ??= new Array(i.length).fill(0); for (let k = 0; k < x.length; k++) tongX[k] += x[k] * d; for (let k = 0; k < i.length; k++) tongI[k] += i[k] * d; day += d; t0 += d; }
          if (cuoi - t0 < doRong * 1e-9) { if (tongX) cat(); o++; } else break;
        }
      }, { tuKhong });
      s.ket = () => {
        if (tongX && day) cat();
        vet.het = s.gio();
        for (const d of do_) { d.t = Float64Array.from(d.t); d.v = d.v.map((v) => Float32Array.from(v)); }
        vet.lk = Object.fromEntries(lk.map((p) => [p.ten, p.may.nhat]));
        vet.vt = Object.fromEntries(lk.filter((p) => p.d.kieu === "vt").map((p) => [p.ten, p.may.thu]));
        return vet;
      };
      return { s, vet };
    }
    // Mạch có linh kiện số mà không có mã điều khiển
    const vetChay = (tHet, tuy) => { const { s } = ghiVet(tHet, tuy); s.toi(tHet); return boc(s.ket()); };
    // Quá độ, công thức lùi bậc hai (BDF2). tuKhong: bắt đầu từ tụ điện ở điện áp ic thay vì điểm tĩnh. bo: thời gian chạy trước, không ghi
    function quaDo(tCuoi, buoc, { tuKhong = false, bo = 0, ghi = 1 } = {}) {
      const h = tCuoi / buoc, kq = { t: [], x: [], i: [] }, tu = -Math.ceil(bo / h);
      let { x, st } = tuKhong ? { x: new Float64Array(n), st: trangThai() } : dc(null, trangThai(), tu * h);
      if (!tuKhong) pt.forEach((p, m) => { st[m].v1 = st[m].v2 = luu(p, x); });
      let xTruoc = Float64Array.from(x);
      for (let l = tu; l <= buoc; l++) {
        if (l > tu) { const y = Float64Array.from(x); soPha(x, xTruoc, st, (l - 1) * h, l * h); xTruoc = y; }
        const dau = l === tu, c = { kieu: "qd", t: l * h, gmin: 1e-12, buoc: 1, h0: (dau ? 1 : 1.5) / h, h1: (dau ? -1 : -2) / h, h2: dau ? 0 : 0.5 / h };
        if (dau && tuKhong) { c.h0 *= 1e6; c.h1 *= 1e6; }       // bước đầu cực ngắn: tụ giữ nguyên điện áp ban đầu
        giaiChac(x, st, c);
        const i = dong(x, st, c);
        if (l >= 0 && l % ghi === 0) { kq.t.push(l * h); kq.x.push(Float64Array.from(x)); kq.i.push(i); }
        pt.forEach((p, m) => { st[m].v2 = dau && tuKhong ? luu(p, x) : st[m].v1; st[m].v1 = luu(p, x); });
        soSanh(x, st);
      }
      return boc(kq);
    }
    const chiSo = (ten) => { const m = pt.findIndex((p) => p.ten === ten); if (m < 0) throw new Error("Không có linh kiện " + ten); return m; };
    const nut = (ten) => { if (!(ten in ban.ten)) throw new Error("Không có nút " + ten); return ban.ten[ten]; };
    const boc = (kq) => ({ ...kq, pt, v: (ten) => { const i = nut(ten); return kq.x.map((x) => V(x, i)); }, dong: (ten) => { const m = chiSo(ten); return kq.i.map((i) => i[m]); } });
    function tinh(x0) {                                       // điểm làm việc một chiều
      const { x, st } = dc(x0), i = dong(x, st, { kieu: "dc", t: 0 });
      return { x, st, v: (ten) => V(x, nut(ten)), dong: (ten) => i[chiSo(ten)], i, pt,
        bjt: (ten) => { const p = pt[chiSo(ten)]; return bjt(p.d, p.loai === "QP", ...p.nut.map((j) => V(x, j)), T); },
        mos: (ten) => { const p = pt[chiSo(ten)], [a, e, o] = p.nut.map((j) => V(x, j)); return mos(p.d, p.loai === "P", a, e, o, p.d.b ? (p.loai === "N" ? 0 : V(x, ban.ten.VDD)) : o); } };
    }
    // Đáp ứng tần số quanh điểm tĩnh; nguồn có ac=1 là tín hiệu vào
    function xoayChieu(fs) {
      const { x, st } = dc(), N = 2 * n, ra = [];
      B = new Float64Array(n * n);
      for (const f of fs) {
        lap(x, st, { kieu: "ac", gmin: 1e-12, w: 2 * Math.PI * f, t: 0, buoc: 1 });
        const M = new Float64Array(N * N), y = new Float64Array(N);
        for (let i = 0; i < n; i++) { y[i] = b[i]; for (let j = 0; j < n; j++) { M[i * N + j] = M[(i + n) * N + j + n] = A[i * n + j]; M[i * N + j + n] = -B[i * n + j]; M[(i + n) * N + j] = B[i * n + j]; } }
        ra.push(khu(M, y, N));
      }
      B = null;
      const phuc = (ten) => { const i = nut(ten); return ra.map((y) => (i < 0 ? [0, 0] : [y[i], y[i + n]])); };
      return { f: fs, phuc, dong: (ten) => { const k = pt[chiSo(ten)].nhanh; return ra.map((y) => [y[k], y[k + n]]); }, db: (ten) => phuc(ten).map(([a, c]) => 20 * Math.log10(Math.hypot(a, c))),
        pha: (ten) => { let cu = null; return phuc(ten).map(([a, c]) => { let g = Math.atan2(c, a) * 180 / Math.PI; if (cu !== null) while (g - cu > 180) g -= 360; if (cu !== null) while (cu - g > 180) g += 360; return (cu = g); }); } };
    }
    // Nhiễu ở đầu ra ten (trừ ten2 nếu có), V²/Hz theo tần số: giải ma trận chuyển vị một lần là có hàm truyền từ mọi nguồn dòng nhiễu.
    // Điện trở 4kT/R; MOSFET 4kTγgm và nhiễu nhấp nháy kf·gm²/f với kf = K/(Cox·W·L); transistor lưỡng cực và diode 2qI. Trả về { tong, phan: {tên: [...]} }
    function nhieu(fs, ten, ten2) {
      const { x, st } = dc(), N = 2 * n, kT4 = 4 * 1.380649e-23 * T, q2 = 2 * 1.602177e-19, phan = {}, tong = [];
      const i = dong(x, st, { kieu: "dc", t: 0 });
      let goc = pt.length;
      const nguon = pt.flatMap((p, m) => {
        const d = p.d, [a, e, o] = p.nut;
        if (d.sach) return [];
        if (p.loai === "R") return [[p.ten, a, e, () => kT4 / d.R]];
        if (p.loai === "D") return [[p.ten, a, e, () => q2 * Math.abs(i[m])]];
        if (p.loai === "N" || p.loai === "P") { const g = mos(d, p.loai === "P", V(x, a), V(x, e), V(x, o), d.b ? (p.loai === "N" ? 0 : V(x, ban.ten.VDD)) : V(x, o)).gm; return [[p.ten, a, o, (f) => kT4 * (d.gamma ?? 2 / 3) * g + (d.kf ?? 0) * g * g / f]]; }
        if (p.loai === "Q" || p.loai === "QP") { const ib = i[goc++]; return [[p.ten, a, o, () => q2 * Math.abs(i[m])], [p.ten, e, o, () => q2 * Math.abs(ib)]]; }
        return [];
      });
      B = new Float64Array(n * n);
      fs.forEach((f, l) => {
        lap(x, st, { kieu: "ac", gmin: 1e-12, w: 2 * Math.PI * f, t: 0, buoc: 1 });
        const M = new Float64Array(N * N), y = new Float64Array(N), ra = nut(ten), am = ten2 === undefined ? -1 : nut(ten2);
        for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) { M[r * N + c] = M[(r + n) * N + c + n] = A[c * n + r]; M[r * N + c + n] = -B[c * n + r]; M[(r + n) * N + c] = B[c * n + r]; }
        if (ra >= 0) y[ra] = 1;
        if (am >= 0) y[am] = -1;
        khu(M, y, N);
        const w = (j) => (j < 0 ? [0, 0] : [y[j], y[j + n]]);
        tong[l] = 0;
        for (const [tenLk, a, e, S] of nguon) { const [p1, p2] = [w(a), w(e)], v = ((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2) * S(f); (phan[tenLk] ??= fs.map(() => 0))[l] += v; tong[l] += v; }
      });
      B = null;
      return { f: fs, tong, phan };
    }
    return { tinh, quaDo, xoayChieu, nhieu, tung, ghiVet, vetChay, boc, dongChan, V, pt, n };
  }

  // Dòng trên từng đoạn dây: mỗi cụm dây là một cây, dòng qua một đoạn bằng tổng dòng bơm vào phía con
  function dongDay(ban, pt, i) {
    const K = ban.K, bom = new Map(), ke = new Map();
    const cong = (p, v) => bom.set(K(p), (bom.get(K(p)) ?? 0) + v);
    let goc = pt.length;
    pt.forEach((p, m) => {
      const v = i[m];
      if (p.loai === "Q" || p.loai === "QP") { const ib = i[goc++]; cong(p.diem[0], -v); cong(p.diem[1], -ib); cong(p.diem[2], v + ib); return; }
      if (p.loai === "VDK" || p.loai === "LK") { p.diem.forEach((q) => cong(q, i[goc++])); return; }
      if (p.loai === "BT") { const i2 = i[goc++]; cong(p.diem[0], -v); cong(p.diem[1], v - i2); cong(p.diem[2], i2); return; }
      if (p.loai === "MX") { cong(p.diem[2], v); return; }
      if (p.loai === "RL") { const it = i[goc++]; cong(p.diem[0], -v); cong(p.diem[1], v); cong(p.diem[2], -it); cong(p.diem[3], it); return; }
      if (p.loai === "N" || p.loai === "P") { cong(p.diem[0], -v); cong(p.diem[2], v); }
      else if (p.loai === "OA" || p.loai === "SS") cong(p.diem[2], v);
      else if (p.loai === "T555") cong(p.diem[0], v);
      else if (p.loai === "PFD") cong(p.diem[1], v);
      else if (p.diem.length === 2) { cong(p.diem[0], -v); cong(p.diem[1], v); }
    });
    ban.doan.forEach(({ d }, m) => d.forEach((p, j) => { const k = K(p); if (!ke.has(k)) ke.set(k, []); ke.get(k).push([m, j]); }));
    const ra = new Float64Array(ban.doan.length), qua = new Set(), nguon = new Set(ban.pt.filter((p) => ["GND", "CC", "NOI"].includes(p.loai)).map((p) => K(p.diem[0])));
    // gốc của mỗi cây đặt ở đất hoặc nguồn (nơi dòng dư đi ra)
    for (const bat of [...nguon, ...ke.keys()]) {
      if (qua.has(bat) || !ke.has(bat)) continue;
      const di = (k) => {
        qua.add(k);
        let tong = bom.get(k) ?? 0;
        for (const [m, j] of ke.get(k)) {
          const kia = K(ban.doan[m].d[1 - j]);
          if (qua.has(kia)) continue;
          const v = di(kia);
          ra[m] = j === 1 ? v : -v;                            // chiều dương: từ d[0] sang d[1]
          tong += v;
        }
        return tong;
      };
      di(bat);
    }
    return ra;
  }

  // ---------------- Mạch số: từng nhịp một, mỗi cổng trễ đúng số nhịp của nó ----------------
  const HAM = {
    AND: (v) => v.every(Boolean), OR: (v) => v.some(Boolean), NAND: (v) => !v.every(Boolean), NOR: (v) => !v.some(Boolean),
    XOR: (v) => v.reduce((a, c) => a ^ c, 0), XNOR: (v) => !v.reduce((a, c) => a ^ c, 0), NOT: (v) => !v[0], BUF: (v) => v[0],
  };
  function logic(ban, giu = 260) {
    const lich = Array.from({ length: giu }, () => new Uint8Array(ban.so)), st = new Map();
    let t = 0;
    const vao = Object.fromEntries(ban.pt.filter((p) => p.loai === "VAO").map((p) => [p.ten, p.d.v ?? 0]));
    ban.pt.forEach((p) => { if (["DFF", "TFF", "JK"].includes(p.loai)) st.set(p, p.d.q ?? 0); });
    const xua = (tr) => lich[(t - tr + giu * 4) % giu];
    function nhip(so = 1) {
      while (so--) {
        t++;
        const nay = lich[t % giu], lai = new Map();            // lai: các đường dây do cổng ba trạng thái lái
        for (const p of ban.pt) {
          const tr = p.d.tre ?? 1;
          if (p.loai === "VAO") nay[p.nut[0]] = vao[p.ten];
          else if (p.loai === "XUNG") nay[p.nut[0]] = (t + (p.d.pha ?? 0)) % p.d.ky < p.d.ky / 2 ? 0 : 1;
          else if (HAM[p.loai]) { const v = xua(Math.min(tr, t)), o = p.nut.at(-1); nay[o] = HAM[p.loai](p.nut.slice(0, -1).map((i) => v[i])) ? 1 : 0; }
          else if (p.loai === "TRI") { const v = xua(tr), o = p.nut[2]; if (!lai.has(o)) lai.set(o, 2); if (v[p.nut[1]] === 1) lai.set(o, [2, v[p.nut[0]]].includes(lai.get(o)) ? v[p.nut[0]] : 3); }
          else if (p.loai === "FA") { const v = xua(tr), s = (v[p.nut[0]] ?? 0) + (v[p.nut[1]] ?? 0) + (v[p.nut[2]] ?? 0); nay[p.nut[3]] = s & 1; nay[p.nut[4]] = s >> 1; }
          else if (st.has(p)) {
            const v = xua(tr), v0 = xua(tr + 1), jk = p.loai === "JK", [ck, q1, q2] = jk ? [p.nut[1], p.nut[3], p.nut[4]] : p.nut.slice(1);
            let q = st.get(p);
            if (t > tr + 1 && (p.d.xuong ? v0[ck] && !v[ck] : !v0[ck] && v[ck])) {     // lấy mẫu ngay trước sườn tích cực
              const D = v0[p.nut[0]];
              q = p.loai === "DFF" ? D : p.loai === "TFF" ? q ^ D : D ? (v0[p.nut[2]] ? 1 - q : 1) : v0[p.nut[2]] ? 0 : q;
              st.set(p, q);
            }
            nay[q1] = q; nay[q2] = 1 - q;
          }
        }
        lai.forEach((v, o) => { nay[o] = v; });                // 2: thả nổi (Z), 3: hai cổng đánh nhau (X)
      }
    }
    return { nhip, vao, get t() { return t; }, gt: (ten, tr = 0) => (tr > t ? 0 : xua(tr)[ban.ten[ten]]), nut: (i) => (i < 0 ? 0 : xua(0)[i]), giu };
  }
  // Rút gọn hàm Boole: mọi tích cực đại, rồi tập phủ ít tích nhất, ít chữ nhất. Trả về [[giá trị, mặt nạ chữ còn lại]]
  function rutGon(mot, tuyY = [], n = 4) {
    const du = new Set([...mot, ...tuyY]), ung = [];
    for (let mn = 0; mn < 1 << n; mn++) for (let gt = mn; ; gt = (gt - 1) & mn) {       // gt là tập con của mn
      let ok = true;
      for (let m = 0; m < 1 << n && ok; m++) if ((m & mn) === gt && !du.has(m)) ok = false;
      if (ok) ung.push([gt, mn]);
      if (!gt) break;
    }
    const pi = ung.filter(([g, m]) => !ung.some(([g2, m2]) => m2 !== m && (m & m2) === m2 && (g & m2) === g2));
    const phu = ([g, m], x) => (x & m) === g, dem = (m) => m.toString(2).replaceAll("0", "").length;
    let tot = null;
    const gia = (ds) => ds.length * 100 + ds.reduce((s, [, m]) => s + dem(m), 0);
    (function thu(con, chon) {
      if (tot && gia(chon) >= gia(tot)) return;
      if (!con.length) { tot = [...chon]; return; }
      const it = con.map((x) => [x, pi.filter((p) => phu(p, x))]).sort((a, c) => a[1].length - c[1].length)[0];
      for (const p of it[1]) thu(con.filter((x) => !phu(p, x)), [...chon, p]);
    })([...mot], []);
    return tot ?? [];
  }
  const viet = (nhom, ten = "ABCD") => (nhom.length ? nhom.map(([g, m]) => [...ten].map((c, i) => { const bit = 1 << (ten.length - 1 - i); return m & bit ? c + (g & bit ? "" : "′") : ""; }).join("") || "1").join(" + ") : "0");
  const dayLog = (a, b, n) => Array.from({ length: n }, (_, i) => a * (b / a) ** (i / (n - 1)));
  return { doc, may, dongPhu, logic, mos, diot, bjt, dongMach, dongDay, rutGon, viet, gon, song, dayLog, NHIET, dauPhay: (co) => { phay = co; } };
})();
globalThis.mach = mach;                                        // để worker dạng module dùng được

