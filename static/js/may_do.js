// Hai máy đo của khung dựng mạch: máy hiện sóng bốn kênh và thiết bị đầu cuối. Dữ liệu là từng cạnh mà máy giải mạch ghi lại (vet.song, vet.vt), không phải khung hình đã lấy trung bình.
const mayDo = (() => {
  const the = (ten, tt = {}, ...con) => { const e = Object.assign(document.createElement(ten), tt); e.append(...con); return e; };
  const buoc125 = (a, b) => { const ra = []; for (let k = a; k <= b; k++) for (const m of [1, 2, 5]) ra.push(+`${m}e${k}`); return ra; };
  let soO = 0;
  const chon = (nhan, ds, gt, dat) => { const s = the("select", { className: "field", id: `md-chon-${++soO}` }), o = the("div", { className: "md-o" }, the("label", { htmlFor: s.id, textContent: nhan }), s); s.append(...ds.map(([v, t]) => new Option(t, v, v === gt, v === gt))); s.addEventListener("change", () => dat(ds[s.selectedIndex][0])); return Object.assign(o, { s }); };
  const datChon = (o, v) => { o.s.value = String(v); o.s.dispatchEvent(new Event("ve-lai")); };
  const tim = (t, v) => { let a = 0, b = t.length; while (a < b) { const g = (a + b) >> 1; if (t[g] <= v) a = g + 1; else b = g; } return a - 1; };      // chỉ số điểm cuối cùng có thời gian <= v

  // ---------- Phép đo trên một đoạn tín hiệu ----------
  // Tín hiệu là đường gấp khúc (t[i], v[i]); trung bình và RMS tính theo thời gian, đúng cả khi các điểm cách không đều
  function doKenh(t, v, t0, t1) {
    let mn = Infinity, mx = -Infinity, s1 = 0, s2 = 0, T_ = 0;
    const a = Math.max(0, tim(t, t0)), b = Math.min(t.length - 1, tim(t, t1) + 1);
    for (let i = a; i < b; i++) {
      const u0 = Math.max(t[i], t0), u1 = Math.min(t[i + 1], t1), d = t[i + 1] - t[i];
      if (u1 < u0) continue;
      const g = (u) => (d > 0 ? v[i] + (v[i + 1] - v[i]) * (u - t[i]) / d : v[i + 1]), x = g(u0), y = g(u1), w = u1 - u0;
      mn = Math.min(mn, x, y); mx = Math.max(mx, x, y);
      s1 += (x + y) / 2 * w; s2 += (x * x + x * y + y * y) / 3 * w; T_ += w;
    }
    if (!(T_ > 0)) return null;
    const kq = { min: mn, max: mx, pp: mx - mn, tb: s1 / T_, rms: Math.sqrt(s2 / T_), f: NaN, duty: NaN };
    if (kq.pp < 1e-3) return kq;
    // tần số: đếm sườn lên qua mức giữa, có trễ 10 % để nhiễu và gợn không bị đếm
    const giua = (mn + mx) / 2, tre = kq.pp * 0.1, len = [], xuong = [];
    let cao = null;
    for (let i = a; i <= b; i++) {
      if (t[i] < t0 || t[i] > t1) { if (cao === null) cao = v[i] > giua; continue; }
      const moi = v[i] > giua + tre ? true : v[i] < giua - tre ? false : cao;
      if (cao !== null && moi !== cao && i) { let j = i; while (j > a + 1 && (v[j - 1] - giua) * (v[i] - giua) > 0) j--; const d = v[j] - v[j - 1], u = d ? t[j - 1] + (giua - v[j - 1]) / d * (t[j] - t[j - 1]) : t[j]; (moi ? len : xuong).push(u); }
      cao = moi;
    }
    if (len.length > 1) {
      const ky = (len.at(-1) - len[0]) / (len.length - 1);
      kq.f = 1 / ky;
      const x = xuong.filter((u) => u > len[0] && u < len.at(-1));
      if (x.length === len.length - 1) kq.duty = x.reduce((s, u, k) => s + (u - len[k]), 0) / (len.at(-1) - len[0]);
    }
    return kq;
  }
  // Sườn bắt được đầu tiên từ thời điểm tu
  function batSuon(t, v, tu, muc, len) {
    for (let i = Math.max(1, tim(t, tu)); i < t.length; i++) if (len ? v[i - 1] < muc && v[i] >= muc : v[i - 1] > muc && v[i] <= muc) { const d = v[i] - v[i - 1], u = t[i - 1] + (d ? (muc - v[i - 1]) / d : 0) * (t[i] - t[i - 1]); if (u >= tu) return u; }
    return null;
  }
  const layMau = (t, v, t0, t1, n) => { const ra = new Float64Array(n); let i = Math.max(0, tim(t, t0)); for (let k = 0; k < n; k++) { const u = t0 + (t1 - t0) * k / n; while (i < t.length - 2 && t[i + 1] <= u) i++; const d = t[i + 1] - t[i]; ra[k] = d > 0 ? v[i] + (v[i + 1] - v[i]) * Math.min(1, Math.max(0, (u - t[i]) / d)) : v[i]; } return ra; };
  // Phổ biên độ (V đỉnh) bằng FFT cơ số 2 với cửa sổ Hann, đã bỏ thành phần một chiều
  function pho(x) {
    const n = x.length, re = new Float64Array(n), im = new Float64Array(n), tb = x.reduce((a, b) => a + b, 0) / n;
    for (let i = 0, j = 0; i < n; i++) { re[j] = (x[i] - tb) * (1 - Math.cos(2 * Math.PI * i / n)) / 2; let m = n >> 1; while (m && j & m) { j ^= m; m >>= 1; } j |= m; }
    for (let L = 2; L <= n; L <<= 1) for (let k = 0; k < L / 2; k++) {
      const c = Math.cos(-2 * Math.PI * k / L), s = Math.sin(-2 * Math.PI * k / L);
      for (let i = k; i < n; i += L) { const j = i + L / 2, a = re[j] * c - im[j] * s, b = re[j] * s + im[j] * c; re[j] = re[i] - a; im[j] = im[i] - b; re[i] += a; im[i] += b; }
    }
    return Float64Array.from({ length: n / 2 }, (_, k) => Math.hypot(re[k], im[k]) * 4 / n);
  }

  // ---------- Máy hiện sóng ----------
  function hienSong(o) {
    const NGANG = 10, DOC = 8, NHO = 4096;
    let W = 760, H = 380;                                       // màn hình hẹp thì vẽ khung cao hơn cho đọc được
    let song = null, het = 1, phat = 0, dung_ = false, laMoi = true;
    const c = { td: 1e-3, kieu: "t", nguon: 0, suon: 1, muc: 1, bat: 1, k: Array.from({ length: 4 }, (_, i) => ({ hien: 0, vd: 1, lech: [2, 0, -2, -3][i], ac: 0 })) };
    const kv = the("canvas", { className: "md-man", width: W * 2, height: H * 2 }), g = kv.getContext("2d"), doc = the("output", { className: "md-doc" });
    kv.setAttribute("role", "img"); kv.setAttribute("aria-label", T("Màn hình máy hiện sóng; số đo của từng kênh nằm trong bảng bên dưới", "Oscilloscope screen; each channel's readings are in the table below"));
    const ve_ = () => ve();
    const oTd = chon(T("Thời gian mỗi ô", "Time per division"), buoc125(-7, 0).map((v) => [v, mach.gon(v, "s")]), c.td, (v) => { c.td = v; ve_(); });
    const oKieu = chon(T("Hiển thị", "Display"), [["t", T("Theo thời gian", "Voltage over time")], ["f", T("Phổ (FFT)", "Spectrum (FFT)")], ["xy", "CH1–CH2 (X–Y)"]], c.kieu, (v) => { c.kieu = v; ve_(); });
    const oBat = chon(T("Bắt sườn", "Trigger"), [["1:1", T("Sườn lên", "Rising edge")], ["1:0", T("Sườn xuống", "Falling edge")], ["0:1", T("Tắt", "Off")]], "1:1", (v) => { [c.bat, c.suon] = v.split(":").map(Number); ve_(); });
    const oNguon = chon(T("Kênh bắt", "Trigger channel"), [0, 1, 2, 3].map((i) => [i, `CH${i + 1}`]), 0, (v) => { c.nguon = v; ve_(); });
    const oMuc = the("input", { className: "field font-mono", value: "1", maxLength: 8, inputMode: "decimal" });
    oMuc.addEventListener("change", () => { const v = +oMuc.value.replace(",", "."); oMuc.setAttribute("aria-invalid", !Number.isFinite(v)); if (Number.isFinite(v)) { c.muc = v; ve_(); } });
    const nut = (chu, ham) => { const b = the("button", { type: "button", className: "btn-control min-h-9 px-4 py-1.5", textContent: chu }); b.addEventListener("click", ham); return b; };
    const nutGiu = nut("", () => { dung_ = !dung_; ghiGiu(); ve_(); }), ghiGiu = () => { nutGiu.textContent = dung_ ? T("Chạy tiếp màn hình", "Run the screen") : T("Giữ màn hình", "Hold the screen"); nutGiu.setAttribute("aria-pressed", dung_); };
    ghiGiu();
    const oViTri = the("input", { type: "range", min: 0, max: 1000, value: 0 });
    oViTri.setAttribute("aria-label", T("Thời điểm bắt đầu xem", "Start of the view"));
    oViTri.addEventListener("input", () => { dung_ = true; ghiGiu(); phat = oViTri.value / 1000 * het; ve_(); });
    const oKenh = the("div", { className: "md-kenh" }), oK = c.k.map((k, i) => {
      const hien = the("input", { type: "checkbox", id: `md-ch${i}` }), vd = chon(T("Vôn mỗi ô", "Volts per division"), buoc125(-3, 1).map((v) => [v, mach.gon(v, "V")]), k.vd, (v) => { k.vd = v; ve_(); }), ac = chon(T("Ghép", "Coupling"), [[0, "DC"], [1, "AC"]], 0, (v) => { k.ac = v; ve_(); });
      const lech = the("input", { type: "range", min: -4, max: 4, step: 0.1, value: k.lech });
      lech.setAttribute("aria-label", T(`Vị trí dọc của CH${i + 1}`, `Vertical position of CH${i + 1}`));
      hien.addEventListener("change", () => { k.hien = +hien.checked; ve_(); }); lech.addEventListener("input", () => { k.lech = +lech.value; ve_(); });
      const o_ = the("fieldset", {}, the("legend", {}, the("label", { htmlFor: hien.id }, hien, the("i", {}), ` CH${i + 1}`)), vd, ac, the("label", { className: "md-o" }, the("span", { textContent: T("Vị trí dọc", "Position") }), lech));
      o_.style.setProperty("--k", `var(--mc${i + 1})`);
      oKenh.append(o_);
      return { hien, vd, ac, lech };
    });
    const bang = the("div", { className: "mach-bang" });
    o.append(the("h2", { textContent: T("Máy hiện sóng", "Oscilloscope") }), the("div", { className: "md-hang" }, oTd, oKieu, oBat, oNguon, the("label", { className: "md-o" }, the("span", { textContent: T("Mức bắt (V)", "Trigger level (V)") }), oMuc)),
      the("div", { className: "md-khung" }, kv, doc), the("div", { className: "md-hang md-chay" }, nut(T("Tự chỉnh", "Auto set"), () => { tuChinh(); ve_(); }), nutGiu, oViTri), oKenh, bang,
      the("p", { className: "dm-nho", textContent: T("Đầu dò 1 MΩ đo so với đất của mạch. Phổ dùng cửa sổ Hann trên đoạn đang hiện; vạch cao nhất được ghi tần số.", "Each probe is 1 MΩ to circuit ground. The spectrum uses a Hann window over the visible span; the tallest line is labelled.") }));

    // Chọn thang theo tín hiệu: chừng bốn chu kỳ trên màn hình, mỗi kênh một phần chiều cao
    function tuChinh() {
      const noi = song.noi.map((n, i) => (n ? i : -1)).filter((i) => i >= 0);
      c.k.forEach((k, i) => { k.hien = +noi.includes(i); });
      let f = 0, nguon = noi[0] ?? 0;
      noi.forEach((i, thu) => {
        const m = doKenh(song.t, song.v[i], het * 0.02, het);
        if (!m) return;
        const k = c.k[i], cao = DOC / Math.max(1, noi.length);
        k.ac = 0; k.vd = buoc125(-3, 1).find((v) => Math.max(m.pp, 0.02) / v <= cao * 0.85) ?? 50;
        k.lech = +(DOC / 2 - cao * (thu + 0.5) - (m.max + m.min) / 2 / k.vd).toFixed(1);
        if (m.f > 0 && m.pp > 0.02 && (!f || m.f < f)) { f = m.f; nguon = i; }
      });
      c.nguon = nguon; c.bat = 1; c.suon = 1;
      const m = doKenh(song.t, song.v[nguon], het * 0.02, het);
      c.muc = m ? +((m.max + m.min) / 2).toPrecision(3) : 1;
      c.td = buoc125(-7, 0).find((v) => v * NGANG >= (f ? Math.min(4 / f, het) : het)) ?? 1;
      ghiO();
    }
    function ghiO() { datChon(oTd, c.td); datChon(oNguon, c.nguon); datChon(oBat, `${c.bat}:${c.suon}`); oMuc.value = c.muc; oK.forEach((x, i) => { const k = c.k[i]; x.hien.checked = !!k.hien; datChon(x.vd, k.vd); datChon(x.ac, k.ac); x.lech.value = k.lech; }); }

    let khungXem = [0, 1], doc1 = () => "";
    function ve() {
      if (!song) return;
      const moiW = kv.clientWidth && kv.clientWidth < 520 ? 400 : 760;
      if (moiW !== W) { W = moiW; H = W === 400 ? 300 : 380; kv.width = W * 2; kv.height = H * 2; }
      const cs = getComputedStyle(kv), mau = [1, 2, 3, 4].map((i) => cs.getPropertyValue(`--mc${i}`)), chu = cs.color, rong = c.td * NGANG, dx = W / NGANG, dy = H / DOC;
      let t0 = Math.max(0, Math.min(phat, het - rong));
      if (c.bat && song.noi[c.nguon]) { const b = batSuon(song.t, song.v[c.nguon], t0, c.muc, c.suon); if (b !== null && b + rong * 0.9 <= het * 1.0001) t0 = Math.max(0, b - rong * 0.1); }
      khungXem = [t0, t0 + rong];
      g.setTransform(2, 0, 0, 2, 0, 0); g.clearRect(0, 0, W, H);
      g.lineWidth = 1; g.strokeStyle = chu; g.fillStyle = chu; g.font = "12px ui-monospace, monospace";
      g.globalAlpha = 0.16; g.beginPath();
      for (let i = 1; i < NGANG; i++) { g.moveTo(i * dx, 0); g.lineTo(i * dx, H); }
      for (let i = 1; i < DOC; i++) { g.moveTo(0, i * dy); g.lineTo(W, i * dy); }
      g.stroke(); g.globalAlpha = 0.45; g.beginPath(); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.moveTo(W / 2, 0); g.lineTo(W / 2, H); g.stroke(); g.globalAlpha = 1;
      const kenh = c.k.map((k, i) => ({ ...k, i })).filter((k) => k.hien), so = kenh.map((k) => [k, doKenh(song.t, song.v[k.i], t0, Math.min(het, t0 + rong))]);
      if (c.kieu === "t") {
        for (const [k, m] of so) {
          const v = song.v[k.i], nen = k.ac && m ? m.tb : 0, Y = (x) => H / 2 - (k.lech + (x - nen) / k.vd) * dy, X = (u) => (u - t0) / rong * W;
          g.strokeStyle = mau[k.i]; g.lineWidth = 1.8; g.beginPath();
          // cột điểm ảnh có quá nhiều điểm thì chỉ vẽ một vạch từ thấp nhất tới cao nhất
          let cot = -9, mn, mx, cho = [], dau = true;
          const xa = () => { if (cho.length > 6) { g.lineTo(cot, mn); g.lineTo(cot, mx); g.lineTo(...cho.at(-1)); } else cho.forEach((q) => g.lineTo(...q)); cho = []; };
          for (let i = Math.max(0, tim(song.t, t0)); i < song.t.length; i++) {
            const x = X(song.t[i]), y = Math.max(-H, Math.min(2 * H, Y(v[i]))), q = Math.round(x * 2) / 2;
            if (q !== cot) { xa(); if (dau) { g.moveTo(x, y); dau = false; } cot = q; mn = mx = y; } else { mn = Math.min(mn, y); mx = Math.max(mx, y); }
            cho.push([x, y]);
            if (song.t[i] > t0 + rong) break;
          }
          xa(); g.stroke();
          g.fillStyle = mau[k.i]; const y0 = Math.max(8, Math.min(H - 8, H / 2 - k.lech * dy)); g.beginPath(); g.moveTo(0, y0 - 6); g.lineTo(9, y0); g.lineTo(0, y0 + 6); g.fill(); g.fillText(`CH${k.i + 1}`, 12, y0 + 4);
        }
        if (c.bat && c.k[c.nguon].hien) { const k = c.k[c.nguon], m = so.find(([q]) => q.i === c.nguon)?.[1], y = H / 2 - (k.lech + (c.muc - (k.ac && m ? m.tb : 0)) / k.vd) * dy; g.globalAlpha = 0.6; g.setLineDash([5, 5]); g.strokeStyle = mau[c.nguon]; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); g.setLineDash([]); g.globalAlpha = 1; }
        doc1 = (x, y) => { const u = t0 + x * rong; return `t = ${mach.gon(u, "s")}` + kenh.map((k) => { const v = layMau(song.t, song.v[k.i], u, u + 1e-12, 1)[0]; return ` · CH${k.i + 1} ${mach.gon(Math.abs(v) < 1e-9 ? 0 : v, "V")}`; }).join(""); };
      } else if (c.kieu === "f") {
        const t1 = Math.min(het, t0 + rong), fMax = NHO / (t1 - t0) / 2, hienMax = fMax / 8;       // chỉ vẽ một phần tám dải, nơi mẫu còn đủ dày
        g.fillStyle = chu;
        for (let i = 1; i < DOC; i++) g.fillText(`${-i * 10} dB`, 4, i * dy - 3);
        for (let i = 2; i < NGANG; i += 2) g.fillText(mach.gon(hienMax * i / NGANG, "Hz"), i * dx + 3, H - 5);
        const A = kenh.map((k) => [k, pho(layMau(song.t, song.v[k.i], t0, t1, NHO))]), dinh = Math.max(1e-9, ...A.map(([, a]) => a.reduce((x, y) => Math.max(x, y), 0)));
        for (const [k, a] of A) {
          const n = a.length / 8; let cao = 1;
          g.strokeStyle = mau[k.i]; g.lineWidth = 1.6; g.beginPath();
          for (let j = 0; j <= n; j++) { if (j && a[j] > a[cao]) cao = j; const y = Math.min(H, -20 * Math.log10(Math.max(1e-12, a[j] / dinh)) / 10 * dy + 2); j ? g.lineTo(j / n * W, y) : g.moveTo(0, y); }
          g.stroke();
          if (a[cao] > dinh * 1e-3) { g.fillStyle = mau[k.i]; const x = cao / n * W, phai = x > W - 150; g.textAlign = phai ? "right" : "left"; g.fillText(`CH${k.i + 1}: ${mach.gon(cao / (t1 - t0), "Hz")}`, x + (phai ? -8 : 8), 16 + 15 * k.i); g.textAlign = "left"; }
        }
        doc1 = (x, y) => `f = ${mach.gon(x * hienMax, "Hz")} · ${Math.round(-y * DOC * 10)} dB`;
      } else {
        const n = 2000, t1 = Math.min(het, t0 + rong), [a, b] = [0, 1].map((i) => layMau(song.t, song.v[i], t0, t1, n)), X = (v) => W / 2 + v / c.k[0].vd * dy, Y = (v) => H / 2 - v / c.k[1].vd * dy;
        g.strokeStyle = mau[0]; g.lineWidth = 1.6; g.beginPath(); a.forEach((v, i) => (i ? g.lineTo(X(v), Y(b[i])) : g.moveTo(X(v), Y(b[i])))); g.stroke();
        doc1 = (x, y) => `CH1 ${mach.gon((x - 0.5) * W / dy * c.k[0].vd, "V")} · CH2 ${mach.gon((0.5 - y) * DOC * c.k[1].vd, "V")}`;
      }
      if (!dung_) oViTri.value = het ? t0 / het * 1000 : 0;
      const o2 = (v, dv) => (Number.isFinite(v) ? mach.gon(Math.abs(v) < 1e-6 ? 0 : v, dv) : "–");
      bang.innerHTML = `<table class="tbl"><caption>${T("Số đo trong khoảng đang hiện", "Readings over the visible span")}: ${mach.gon(t0, "s", 4)} – ${mach.gon(t0 + rong, "s", 4)}</caption><thead><tr>${[T("Kênh", "Channel"), "Vpp", "Vmin", "Vmax", T("Trung bình", "Mean"), "RMS", T("Tần số", "Frequency"), "Duty"].map((s) => `<th>${s}</th>`).join("")}</tr></thead><tbody>${so.map(([k, m]) => `<tr>${[`CH${k.i + 1}`, ...(m ? [o2(m.pp, "V"), o2(m.min, "V"), o2(m.max, "V"), o2(m.tb, "V"), o2(m.rms, "V"), o2(m.f, "Hz"), o2(m.duty * 100, "%")] : Array(7).fill("–"))].map((s) => `<td class="font-mono">${s}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    }
    kv.addEventListener("pointermove", (e) => { const r = kv.getBoundingClientRect(); doc.textContent = doc1((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); });
    kv.addEventListener("pointerleave", () => { doc.textContent = ""; });
    new MutationObserver(ve_).observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    let truoc = 0;
    return {
      dat(s, giay) { const moi = !song || song.ten !== s?.ten || String(song.noi) !== String(s?.noi) || het !== giay; song = s?.t.length > 1 ? s : null; het = giay; o.hidden = !song; if (!song) return; if (moi || laMoi) { laMoi = false; tuChinh(); } ve(); },
      moi() { laMoi = true; },
      toi(t) { if (!song || dung_ || performance.now() - truoc < 90) return; truoc = performance.now(); phat = t; ve(); },
    };
  }

  // ---------- Thiết bị đầu cuối ----------
  // go(tên, chữ, thời điểm): gửi chữ người dùng gõ; trang chạy lại chương trình với chữ đó ở đúng thời điểm đó
  function dauCuoi(o, { go, xoaGo, coMa }) {
    let ds = [], nhap = {}, gio = 0;
    const khung = the("div", { className: "md-vt" });
    o.append(the("h2", { textContent: T("Thiết bị đầu cuối ảo", "Virtual terminal") }), khung);
    const hienByte = (b) => (b === 10 ? "\n" : b === 13 ? "" : b === 9 || b >= 32 && b < 127 ? String.fromCharCode(b) : null);
    function chuCua(d) {
      const n = d.t.filter(([t]) => t <= gio), loi = n.filter((q) => q[2]).length;
      let s = "";
      if (d.kieu === "hex") n.forEach(([, b], i) => { s += b.toString(16).toUpperCase().padStart(2, "0") + (i % 16 === 15 ? "\n" : " "); });
      else {
        // các byte từ 0x80 là phần của ký tự UTF-8
        const bo = new TextDecoder(); let dau = true;
        for (const [t, b] of n) { if (d.kieu === "gio" && dau) { s += `[${t.toFixed(4)}] `; dau = false; } s += b < 128 ? hienByte(b) ?? "·" : bo.decode(Uint8Array.of(b), { stream: true }); if (b === 10) dau = true; }
      }
      return [s, loi];
    }
    function ghi() { for (const d of ds) { const n = d.t.findLastIndex(([t]) => t <= gio) + 1; if (n === d.n && d.kieuCu === d.kieu) continue; d.n = n; d.kieuCu = d.kieu; const [s, loi] = chuCua(d); const cuoi = d.ra.scrollTop + d.ra.clientHeight > d.ra.scrollHeight - 30; d.ra.textContent = s || T("(chưa nhận được gì)", "(nothing received yet)"); if (cuoi) d.ra.scrollTop = d.ra.scrollHeight; d.loi.textContent = loi ? T(`${loi} khung sai bit dừng. Thường do tốc độ hai bên khác nhau.`, `${loi} framing errors. The two sides usually use different baud rates.`) : ""; } }
    return {
      dat(cacVt, thu, nhap_) {
        o.hidden = !cacVt.length; nhap = nhap_;
        const cu = Object.fromEntries(ds.map((d) => [d.ten, d]));
        ds = cacVt.map(([ten, baud]) => {
          const d = { ten, t: thu?.[ten] ?? [], kieu: cu[ten]?.kieu ?? "chu" };
          d.ra = the("pre", { className: "ma-khoi md-ra", tabIndex: 0 }); d.loi = the("p", { className: "dm-nhac" });
          d.ra.setAttribute("aria-label", T(`Dữ liệu ${ten} nhận được`, `Data received by ${ten}`));
          const oGo = the("input", { className: "field font-mono", value: cu[ten]?.oGo.value ?? "", autocomplete: "off", spellcheck: false, maxLength: 200 }), het = chon(T("Kết thúc", "Line ending"), [["\n", "\\n"], ["\r\n", "\\r\\n"], ["", T("Không", "None")]], cu[ten]?.ket ?? "\n", (v) => { d.ket = v; });
          d.oGo = oGo; d.ket = cu[ten]?.ket ?? "\n";
          oGo.setAttribute("aria-label", T(`Chữ gửi từ ${ten}`, `Text to send from ${ten}`));
          const f = the("form", { className: "md-hang" }, oGo, het, the("button", { className: "btn-control min-h-9 px-4 py-1.5", textContent: T("Gửi", "Send") }));
          f.addEventListener("submit", (e) => { e.preventDefault(); if (!oGo.value && !d.ket) return; const s = oGo.value + d.ket; oGo.value = ""; go(ten, s, gio); });
          const kieu = chon(T("Hiện", "Show"), [["chu", T("Chữ", "Text")], ["gio", T("Chữ kèm giờ", "Text with time")], ["hex", "HEX"]], d.kieu, (v) => { d.kieu = v; ghi(); });
          const daGo = nhap[ten] ?? [], oDaGo = the("p", { className: "dm-nho" });
          if (daGo.length) { oDaGo.append(T("Đã gõ: ", "Typed: ") + daGo.map(([t, s]) => `${JSON.stringify(s)} @ ${mach.gon(t, "s")}`).join(", ") + " "); const b = the("button", { type: "button", className: "underline", textContent: T("Xoá các lần gõ", "Clear typed text") }); b.addEventListener("click", () => xoaGo(ten)); oDaGo.append(b); }
          d.o = the("div", {}, the("div", { className: "md-hang" }, the("b", { textContent: `${ten} · ${baud} baud, 8N1` }), kieu), d.ra, d.loi, coMa() ? f : "", oDaGo);
          return d;
        });
        khung.replaceChildren(...ds.map((d) => d.o));
        khung.querySelectorAll("select").forEach((e) => globalThis.tuVeChon?.(e));
        ghi();
      },
      toi(t) { gio = t; ghi(); },
    };
  }
  return { hienSong, dauCuoi, doKenh, batSuon, pho, layMau };
})();
