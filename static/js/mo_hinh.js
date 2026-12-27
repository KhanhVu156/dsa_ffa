// Mô hình 2D của bước đang mô phỏng: cột, ô, bảng, đồ thị, cây, danh sách liên kết, bàn cờ, tháp Hà Nội.
// Dữ liệu hình do thuat_toan/hinh.py tạo ra. moHinh.ghep() ghép phần thay đổi, moHinh.ve() vẽ một bước.
const moHinh = (() => {
  const SVG = "http://www.w3.org/2000/svg";
  const NHAT_KY = new Set(["vet", "nhat_ky", "lenh", "huong", "_", "g.hang", "self.hang", "hang_mau"]);
  const TOI_DA = 5;

  function svg(the, tt, ...con) {
    const e = document.createElementNS(SVG, the);
    for (const [k, v] of Object.entries(tt)) e.setAttribute(k, v);
    e.append(...con.filter((c) => c !== null && c !== undefined));
    return e;
  }
  function the(lop, ...con) {
    const e = document.createElement("div");
    e.className = lop;
    e.append(...con);
    return e;
  }
  const khungSvg = (w, h, ...con) => {
    const ti = w < 300 && h < 220 ? 1.5 : 1;      // hình nhỏ thì phóng to cho dễ nhìn
    return svg("svg", { width: w * ti, height: h * ti, viewBox: `0 0 ${w} ${h}`, class: "mh-svg" }, ...con);
  };
  const chu = (x, y, s, lop = "") => svg("text", { x, y, class: lop, "text-anchor": "middle" }, String(s));
  const viet = (v) => (v === null ? "" : v === true ? "✓" : v === false ? "·" : v === " " ? "␣" : String(v));
  const laSo = (v) => typeof v === "number";

  // ---------- Ghép các bước ----------
  function capNhat(cu, moi) {
    if (!moi || moi[1] !== 0 || moi[0] === "n") return moi;
    if (moi[0] === "p") return ["p", cu[1].concat(moi[2])];
    const hang = cu[1].slice();
    const da = new Set();
    for (const [r, c, v] of moi[2]) {
      if (!da.has(r)) { hang[r] = hang[r].slice(); da.add(r); }
      hang[r][c] = v;
    }
    return ["l", hang];
  }
  // Máy chủ chỉ gửi phần vừa đổi. Sau khi ghép, vars là mọi biến của lời gọi và doi là các biến vừa đổi;
  // hinh / so: biến của lời gọi hiện tại
  // chồng lên biến của các lời gọi đang chờ, và truoc: hình ở bước trước của cùng lời gọi.
  function ghep(buoc) {
    const hinh = {}, bien = {}, ngan = [];
    for (const b of buoc) {
      b.doi = b.frame in bien ? b.vars : {};
      b.vars = bien[b.frame] = Object.fromEntries(Object.entries({ ...bien[b.frame], ...b.vars }).filter(([, v]) => v !== null));
      const cu = hinh[b.frame], h = { ...cu };
      for (const [t, v] of Object.entries(b.draw || {})) {
        const m = capNhat(h[t], v);
        if (m) h[t] = m; else delete h[t];
      }
      hinh[b.frame] = h;
      const so = Object.fromEntries(Object.entries(b.vars).filter(([, v]) => /^-?\d+(\.\d+)?$/.test(v)).map(([t, v]) => [t, +v]));
      const cha = ngan[b.depth - 2];
      ngan.length = b.depth - 1;
      b.hinh = { ...cha?.hinh, ...h };
      b.so = { ...cha?.so, ...so };
      b.rieng = so;
      b.truoc = cu || {};
      ngan.push(b);
    }
    return buoc;
  }

  // ---------- Từng loại hình ----------
  const conTro = (b, ten, chieu, i) => (b.chiSo[ten]?.[chieu] || []).filter((t) => b.so[t] === i && t !== "n" && t !== "m");   // n, m là kích thước
  function lopO(b, ten, i, v, chon) {
    const cu = b.truoc[ten]?.[1];
    if (cu && (cu.length <= i || cu[i] !== v)) return " vua-doi";
    return chon ? " dang-tro" : v === true ? " bat" : "";
  }

  // Giá trị vừa đổi ở ô i vốn nằm ở ô nào trước đó? Dùng để cho cột / ô trượt từ chỗ cũ sang chỗ mới.
  function tuDau(b, ten, i, v) {
    const cu = b.truoc[ten]?.[1];
    if (!cu || cu[i] === v || typeof v === "boolean") return i;
    let tot = i;
    for (let j = 0; j < cu.length; j++) if (cu[j] === v && (tot === i || Math.abs(j - i) < Math.abs(tot - i))) tot = j;
    return tot;
  }

  function cot(b, ten, [, a]) {
    const w = a.length > 24 ? 26 : 36, cao = 120, max = Math.max(0, ...a), min = Math.min(0, ...a);
    const ti = cao / (max - min || 1), nen = 18 + max * ti;
    let day = 0;
    const con = a.flatMap((v, i) => {
      const x = i * w + w / 2, h = Math.max(3, Math.abs(v) * ti), tro = conTro(b, ten, 0, i);
      day = Math.max(day, tro.length);
      return [
        svg("g", { "data-truot": (tuDau(b, ten, i, v) - i) * w },
          svg("rect", { x: x - w / 2 + 3, y: v >= 0 ? nen - h : nen, width: w - 6, height: h, rx: 3, class: "cot" + lopO(b, ten, i, v, tro.length) }),
          chu(x, (v >= 0 ? nen - h : nen) - 5, v, "gia-tri")),
        chu(x, cao + 36, i, "chi-so"),
        ...tro.map((t, k) => chu(x, cao + 50 + k * 13, t, "con-tro")),
      ];
    });
    return khungSvg(a.length * w, cao + 42 + day * 13, ...con);
  }

  function day(b, ten, [, a, dai]) {
    if (!a.length) return the("mh-rong", "∅");
    const o = [...a].map((v, i) => {
      const tro = conTro(b, ten, 0, i);
      return the("mh-cot", the("mh-o" + lopO(b, ten, i, v, tro.length), viet(v)), the("chi-so", String(i)), ...tro.map((t) => the("con-tro", t)));
    });
    if (dai > a.length) o.push(the("mh-rong", `… (${dai})`));
    return the("mh-day", ...o);
  }

  function tuDien(b, ten, [, ds]) {
    const cu = new Map(b.truoc[ten]?.[1] || []);
    return the("mh-day", ...ds.map(([k, v]) => the("mh-cot", the("chi-so", viet(k)), the("mh-o" + (b.truoc[ten] && cu.get(k) !== v ? " vua-doi" : ""), viet(v)))));
  }

  function bang(b, ten, [, hang]) {
    const co = b.chiSo[ten], cu = b.truoc[ten]?.[1], bo = co || hang.length <= 10 ? 0 : hang.length - 10;
    const luoi = the("mh-bang");
    const soCot = Math.max(...hang.map((h) => h.length), 0);
    luoi.style.gridTemplateColumns = `auto repeat(${soCot}, auto)`;
    luoi.append(the("chi-so", ""), ...Array.from({ length: soCot }, (_, c) => the("chi-so" + (co && conTro(b, ten, 1, c).length ? " con-tro" : ""), [c, ...conTro(b, ten, 1, c)].join(" "))));
    hang.slice(bo).forEach((h, k) => {
      const r = k + bo, troR = conTro(b, ten, 0, r);
      luoi.append(the("chi-so" + (troR.length ? " con-tro" : ""), [r, ...troR].join(" ")));
      for (let c = 0; c < soCot; c++) {
        if (c >= h.length) { luoi.append(the("")); continue; }
        const doi = cu && (!cu[r] || cu[r][c] !== h[c]), tro = troR.length && (!co[1].length || conTro(b, ten, 1, c).length);
        luoi.append(the("mh-o" + (doi ? " vua-doi" : tro ? " dang-tro" : h[c] === true ? " bat" : ""), viet(h[c])));
      }
    });
    return luoi;
  }

  function banDo(b, hang) {
    const khoa = (r, c) => r * 1000 + c;
    const xet = new Set((b.hinh.da_xet?.[0] === "p" ? b.hinh.da_xet[1] : []).map(([r, c]) => khoa(r, c)));
    const tai = (t) => { const h = b.hinh[t]; return h?.[0] === "d" && h[1].length === 2 ? khoa(...h[1]) : -1; };
    const u = tai("u"), v = tai("v"), luoi = the("mh-ban-do");
    luoi.style.gridTemplateColumns = `repeat(${hang[0].length}, 1.1rem)`;
    hang.forEach((h, r) => h.forEach((o, c) => {
      const k = khoa(r, c);
      luoi.append(the(o === "#" ? "tuong" : k === u ? "vua-doi" : k === v ? "dang-tro" : o === "S" || o === "G" ? "moc" : o === "o" ? "duong" : xet.has(k) || o === "+" ? "bat" : "", o === "#" || o === "." || o === "+" || o === "o" ? "" : o));
    }));
    return luoi;
  }

  function diem(b, ds) {
    const xs = ds.map((d) => d[0]), ys = ds.map((d) => d[1]), x0 = Math.min(...xs), y0 = Math.min(...ys);
    const w = Math.max(...xs) - x0 + 1, h = Math.max(...ys) - y0 + 1, k = Math.min(24, 600 / w);
    const con = [];
    for (let i = 0; i <= w; i++) con.push(svg("line", { x1: i * k + 1, y1: 1, x2: i * k + 1, y2: h * k + 1, class: "luoi" }));
    for (let i = 0; i <= h; i++) con.push(svg("line", { x1: 1, y1: i * k + 1, x2: w * k + 1, y2: i * k + 1, class: "luoi" }));
    ds.forEach(([x, y], i) => con.push(svg("rect", { x: (x - x0) * k + 2, y: (h - 1 - y + y0) * k + 2, width: k - 2, height: k - 2, class: "cot" + (i === ds.length - 1 ? " vua-doi" : "") })));
    return khungSvg(w * k + 2, h * k + 2, ...con);
  }

  function doThi(b, [, n, canh, huong]) {
    const R = Math.max(80, n * 14), k = 2 * R + 80, tam = k / 2;
    const vt = Array.from({ length: n }, (_, i) => { const g = (2 * Math.PI * i) / n - Math.PI / 2; return [tam + R * Math.cos(g), tam + R * Math.sin(g)]; });
    const co = new Set(canh.map(([u, v]) => u * 100 + v));
    if (huong === null) huong = canh.some(([u, v]) => !co.has(v * 100 + u));
    const { u, v } = b.so, d = b.hinh, cha = d.cha?.[0] === "d" && d.cha[2] === n ? d.cha[1] : [];
    const la = (h) => h?.[0] === "d" ? h[1] : [];
    const tham = ["da_xet", "tham", "trong_cay", "trong_kq", "C"].map((t) => la(d[t])).find((h) => h.length) || [];
    const phuTen = ["mau", "d", "bac_vao", "low", "khoang_cach"].find((t) => d[t]?.[0] === "d" && d[t][2] === n);
    const phu = phuTen ? d[phuTen][1] : null, ten = (i) => [...new Set([..."uvst", ...(b.chiSo.ke?.[0] || [])])].filter((t) => b.so[t] === i);
    const con = [];
    const ve = new Set();
    for (const [a, c, w] of canh) {
      if (a === c || (!huong && ve.has(c * 100 + a))) continue;
      ve.add(a * 100 + c);
      const [x1, y1] = vt[a], [x2, y2] = vt[c], L = Math.hypot(x2 - x1, y2 - y1), dx = (x2 - x1) / L, dy = (y2 - y1) / L;
      const lech = huong && co.has(c * 100 + a) ? 5 : 0, ox = -dy * lech, oy = dx * lech;
      const noi = (p, q) => (a === p && c === q) || (!huong && a === q && c === p);
      const lop = noi(u, v) ? " vua-doi" : cha[c] === a || (!huong && cha[a] === c) ? " bat" : "";
      const ex = x2 - dx * 17 + ox, ey = y2 - dy * 17 + oy;
      con.push(svg("line", { x1: x1 + dx * 16 + ox, y1: y1 + dy * 16 + oy, x2: ex, y2: ey, class: "canh" + lop }));
      if (huong) con.push(svg("path", { d: `M${ex} ${ey}L${ex - dx * 9 - dy * 4} ${ey - dy * 9 + dx * 4}L${ex - dx * 9 + dy * 4} ${ey - dy * 9 - dx * 4}Z`, class: "mui-ten" + lop }));
      if (w !== null) con.push(chu(x1 + (x2 - x1) * 0.4 + ox - dy * 9, y1 + (y2 - y1) * 0.4 + oy + dx * 9 + 4, w, "trong-so"));
    }
    vt.forEach(([x, y], i) => {
      const tro = ten(i), xa = 1 + 27 / R;
      const lop = i === u ? " vua-doi" : tro.length ? " dang-tro" : tham.length === n && typeof tham[0] === "boolean" ? (tham[i] ? " bat" : "") : tham.includes(i) ? " bat" : "";
      const nhan = [tro.join(","), phu && phu[i] !== null ? `${phuTen}=${phu[i]}` : ""].filter(Boolean).join(" ");
      con.push(svg("circle", { cx: x, cy: y, r: 15, class: "nut" + lop }), chu(x, y + 4.5, i, "nhan-nut" + lop), nhan ? chu(tam + (x - tam) * xa, tam + (y - tam) * xa + 4, nhan, "con-tro") : null);
    });
    return khungSvg(k, k, ...con);
  }

  function troNut(b) {
    const m = new Map();
    for (const [t, h] of Object.entries(b.hinh)) if (h[0] === "n" && !(t === "self")) m.set(h[1], (m.get(h[1]) || []).concat(t));
    // tên dạng ds.dau chỉ hiện khi nút không có biến nào trỏ trực tiếp
    for (const [i, ds] of m) { const gon = ds.filter((t) => !t.includes(".")); m.set(i, gon.length ? gon : ds.slice(0, 1)); }
    return m;
  }

  function cay(b, [, ds]) {
    const nut = new Map(ds.map((x) => [x[0], x])), laCon = new Set(ds.flatMap((x) => [x[2], x[3]])), tro = troNut(b);
    const cu = new Set((b.truoc["*"]?.[1] || []).map((x) => x[0]));
    const vt = new Map();
    let x = 0, sau = 0;
    const xep = (i, muc) => {
      const n = nut.get(i);
      if (!n || vt.has(i)) return;
      vt.set(i, null);
      xep(n[2], muc + 1);
      vt.set(i, [30 + x++ * 40, 34 + muc * 58]);
      sau = Math.max(sau, muc);
      xep(n[3], muc + 1);
    };
    ds.filter((n) => !laCon.has(n[0])).forEach((n) => { xep(n[0], 0); x += 0.6; });
    ds.forEach((n) => xep(n[0], 0));
    const con = [];
    for (const [i, , l, r] of ds) for (const c of [l, r]) if (vt.get(c)) con.push(svg("line", { x1: vt.get(i)[0], y1: vt.get(i)[1], x2: vt.get(c)[0], y2: vt.get(c)[1], class: "canh" }));
    for (const [i, nhan] of ds) {
      const [cx, cy] = vt.get(i), t = tro.get(i), lop = b.truoc["*"] && !cu.has(i) ? " vua-doi" : t ? " dang-tro" : "";
      con.push(svg("circle", { cx, cy, r: 15, class: "nut" + lop }), chu(cx, cy + 4.5, viet(nhan), "nhan-nut" + lop), t ? chu(cx, cy - 20, t.join(","), "con-tro") : null);
    }
    return khungSvg(30 + x * 40, 64 + sau * 58, ...con);
  }

  function danhSach(b, [, ds]) {
    const nut = new Map(ds.map((x) => [x[0], x])), laTiep = new Set(ds.map((x) => x[2])), tro = troNut(b), thu = [], da = new Set();
    const di = (i) => { while (i !== null && nut.has(i) && !da.has(i)) { da.add(i); thu.push(i); i = nut.get(i)[2]; } };
    ds.filter((x) => !laTiep.has(x[0])).forEach((x) => di(x[0]));
    ds.forEach((x) => di(x[0]));
    const vt = new Map(thu.map((i, k) => [i, 24 + k * 68])), con = [];
    let thap = 74;
    for (const i of thu) {
      const [, nhan, tiep] = nut.get(i), x = vt.get(i), t = tro.get(i);
      con.push(svg("rect", { x, y: 24, width: 44, height: 28, rx: 6, class: "nut" + (t ? " dang-tro" : "") }), chu(x + 22, 43, viet(nhan), "nhan-nut" + (t ? " dang-tro" : "")), t ? chu(x + 22, 16, t.join(","), "con-tro") : null);
      if (tiep === null) { con.push(chu(x + 57, 43, "∅", "chi-so")); continue; }
      const y = vt.get(tiep);
      if (y === undefined) continue;
      if (y === x + 68) con.push(svg("path", { d: `M${x + 44} 38H${y - 6}`, class: "canh" }), svg("path", { d: `M${y} 38l-8 -4v8Z`, class: "mui-ten" }));
      else { con.push(svg("path", { d: `M${x + 22} 52C${x + 22} 92 ${y + 22} 92 ${y + 22} 60`, class: "canh", fill: "none" }), svg("path", { d: `M${y + 22} 52l-4 8h8Z`, class: "mui-ten" })); thap = 92; }
    }
    return khungSvg(40 + thu.length * 68, thap, ...con);
  }

  function banCo(n, hau, thu) {
    const luoi = the("mh-co");
    luoi.style.gridTemplateColumns = `repeat(${n}, 2rem)`;
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) luoi.append(the(((r + c) % 2 ? "den" : "trang") + (r === thu[0] && c === thu[1] ? " vua-doi" : ""), hau[r] === c ? "♛" : ""));
    return luoi;
  }

  function haNoi(n, nuoc) {
    const coc = { A: [], B: [], C: [] }, w = 40 + n * 22, h = 34 + n * 18;
    for (let i = n; i > 0; i--) coc.A.push(i);
    for (const s of nuoc) { const [, tu, den] = s.split(", "); coc[den].push(coc[tu].pop()); }
    const cuoi = nuoc.length ? +nuoc[nuoc.length - 1].split(", ")[0] : 0;
    return khungSvg(3 * w, h + 20, ...Object.entries(coc).flatMap(([t, dia], k) => {
      const x = k * w + w / 2;
      return [svg("line", { x1: x, y1: 8, x2: x, y2: h, class: "canh" }), svg("line", { x1: x - w / 2 + 6, y1: h, x2: x + w / 2 - 6, y2: h, class: "canh" }), chu(x, h + 15, t, "con-tro"),
        ...dia.flatMap((d, i) => [svg("rect", { x: x - 10 - d * 9, y: h - 17 * (i + 1), width: 20 + d * 18, height: 15, rx: 5, class: "cot" + (d === cuoi ? " vua-doi" : "") }), chu(x, h - 17 * i - 5.5, d, "nhan-dia")])];
    }));
  }

  function thanhSo(so) {
    const ds = Object.entries(so).slice(0, 8), lon = Math.max(...ds.map(([, v]) => Math.abs(v)), 1), nho = Math.min(...ds.map(([, v]) => Math.abs(v)).filter((v) => v > 0), lon);
    const ti = lon / nho > 1000 ? (v) => Math.log10(1 + Math.abs(v)) / Math.log10(1 + lon) : (v) => Math.abs(v) / lon;
    return the("mh-thanh", ...ds.flatMap(([t, v]) => {
      const vach = the("cot");
      vach.style.width = `${Math.max(0.5, ti(v) * 100)}%`;
      return [the("ten", t), the("", vach), the("so", String(v))];
    }));
  }

  // ---------- Chọn hình cho một bước ----------
  function ve(khung, b, chiSo, khoa, nhip = 600) {
    b.chiSo = chiSo;
    const h = b.hinh, o = [], bo = new Set(NHAT_KY);
    const them = (hang, ten, e) => o.push([hang, ten, e]);
    if (khoa === "ha_noi" && h.nuoc_di && h.nuoc_di[2] === h.nuoc_di[1].length && b.so.n <= 10) { them(0, "nuoc_di", haNoi(b.so.n, h.nuoc_di[1])); bo.add("nuoc_di"); }
    if ((khoa === "hau" || khoa === "hau_csp") && (h.gan || h.x)) {
      const n = b.so.n || h.x[2], i = b.so.i ?? 0;
      if (n <= 16) them(0, h.gan ? "gan" : "x", banCo(n, h.gan ? Object.fromEntries(h.gan[1]) : h.x[1].slice(0, i), [i, b.so.j]));
      ["x", "gan"].forEach((t) => bo.add(t));
    }
    const map = ["luoi", "ban_do"].find((t) => h[t]?.[0] === "l" && h[t][1].flat().includes("#"));
    if (map) { them(0, map, banDo(b, h[map][1])); ["ban_do", "luoi", "S", "G", "u", "v", "da_xet", "o"].forEach((t) => bo.add(t)); }
    const g = ["ke_ts", "ke", "canh_co_huong", "canh"].find((t) => h[t]?.[0] === "g") ?? Object.keys(h).find((t) => h[t][0] === "g");
    if (g) { them(0, g, doThi(b, h[g])); ["ke_ts", "ke", "canh_co_huong", "canh"].forEach((t) => bo.add(t)); }
    if (h["*"]) them(0, "", (h["*"][0] === "c" ? cay : danhSach)(b, h["*"]));
    const daVe = new Set();
    let coCot = false;
    for (const ten of Object.keys(h).sort((a, c) => a.includes(".") - c.includes("."))) {
      const x = h[ten], tro = chiSo[ten]?.[0].length;
      if (bo.has(ten) || "ncgm".includes(x[0]) || ten === "*" || (x[0] === "s" && !tro)) continue;
      const ma = JSON.stringify(x);
      if (x[1].length > 1 && daVe.has(ma)) continue;
      daVe.add(ma);
      if (x[0] === "l") them(tro ? 1 : 4, ten, bang(b, ten, x));
      else if (x[0] === "t") them(3, ten, tuDien(b, ten, x));
      else if (x[0] === "p") them(1, ten, x[1].length ? diem(b, x[1]) : the("mh-rong", "∅"));
      else if (x[0] === "s") them(2, ten, day(b, ten, [0, [...x[1]], x[1].length]));
      // mảng có nhỏ nhất là −1 thường là mảng cha / vị trí ("chưa có"), vẽ bằng ô dễ đọc hơn cột
      else if (!coCot && tro && x[1].length > 2 && x[1].every(laSo) && Math.min(...x[1]) !== -1) { coCot = true; them(1, ten, cot(b, ten, x)); }
      else them(tro ? 2 : 3, ten, day(b, ten, x));
    }
    if (!o.length) {
      const so = Object.keys(b.rieng).length ? b.rieng : b.so;
      const bien = Object.entries(b.vars).slice(0, TOI_DA);
      if (Object.keys(so).length) them(0, "", thanhSo(so));
      else if (bien.length) for (const [ten, v] of bien) them(0, ten, the("mh-o mh-chu" + (ten in b.doi ? " vua-doi" : ""), v));   // bài chỉ có chữ: hiện thẳng giá trị
      else them(0, "", the("mh-rong", "∅"));
    }
    o.sort((a, c) => a[0] - c[0]);
    khung.replaceChildren(...o.slice(0, TOI_DA).map(([, ten, e]) => { const p = the("mh-hinh", e); if (ten) p.prepend(the("mh-ten", ten)); return p; }));
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    for (const e of khung.querySelectorAll("[data-truot]")) {
      if (+e.dataset.truot) e.animate([{ transform: `translateX(${e.dataset.truot}px)` }, { transform: "none" }], { duration: Math.min(350, nhip * 0.7), easing: "ease-in-out" });
    }
  }

  return { ghep, ve };
})();
