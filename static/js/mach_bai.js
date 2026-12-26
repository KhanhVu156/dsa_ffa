// Các cảnh mô phỏng của mục /ic. Khoá trùng khoá bài học trong mach_ic/. Toạ độ sơ đồ tính theo ô 20 px, trục y hướng xuống.
const CANH = (() => {
  const { PI, sqrt, log, log10, abs, min, max } = Math;
  const ss = (a, b) => a * b / (a + b), db = (x) => 20 * log10(abs(x));
  const ts = (k, ten, v, mn, mx, dv, them = {}) => ({ k, ten, v, min: mn, max: mx, dv, ...them });
  const LOG = { log: true };
  const R_ = (k, v, mn = 1e3, mx = 1e5) => ts(k, k, v, mn, mx, "Ω", LOG);
  const thoiGian = { ten: T("Thời gian", "Time"), dv: "s" }, tanSo = { ten: T("Tần số", "Frequency"), dv: "Hz", log: true };
  const theoT = (kq, ten, duong, y = "V") => ({ ten, theoT: true, x: thoiGian, y: { dv: y }, duong: duong.map(([t, n, mau]) => ({ ten: t, x: kq.t, y: typeof n === "string" ? kq.v(n) : n, mau })) });
  const dinh = (a) => max(...a) - min(...a);
  // Quét một tham số, trả về điểm tĩnh ở từng giá trị
  const quet = (C, p, k, a, b, n = 81) => { let truoc; const gt = Array.from({ length: n }, (_, i) => a + (b - a) * i / (n - 1)); return { x: gt, d: gt.map((v) => { const q = mach.may(mach.doc(C.mach({ ...p, [k]: v })), k === "T" ? v : p.T ?? 300).tinh(truoc); truoc = q.x; return q; }) }; };
  const bode = (m, ra, fs, tieu = T("Độ lợi", "Gain"), them = []) => ({ ten: tieu, x: tanSo, y: { dv: "dB" }, duong: [{ ten: T("Mô phỏng", "Simulated"), x: fs, y: m.xoayChieu(fs).db(ra) }, ...them] });
  const f3 = (m, ra, a, b) => { // tần số −3 dB so với độ lợi ở a
    const g0 = m.xoayChieu([a]).db(ra)[0] - 3.0103; let [l, h] = [a, b];
    for (let i = 0; i < 50; i++) { const f = sqrt(l * h); if (m.xoayChieu([f]).db(ra)[0] > g0) l = f; else h = f; }
    return l;
  };
  const bat = (a) => (a ? 1 : 0), phay = (a) => a + "′";
  const nhapNhi = (n) => Array.from({ length: 1 << n }, (_, i) => [...i.toString(2).padStart(n, "0")].map(Number));
  const CANH = {};

  // ==================== MẠCH SỐ ====================
  const TEN_CONG = ["AND", "OR", "NOT", "NAND", "NOR", "XOR", "XNOR"];
  const tinhCong = (c, a, b) => bat({ AND: a & b, OR: a | b, NOT: 1 - a, NAND: !(a & b), NOR: !(a | b), XOR: a ^ b, XNOR: !(a ^ b) }[c]);
  CANH.ic_cong = {
    so: 1, ts: [{ k: "c", ten: T("Loại cổng", "Gate type"), v: "NAND", chon: TEN_CONG.map((c) => [c, c]) }],
    mach: (p) => (p.c === "NOT" ? "VAO A 0,1 v=1\nNOT G 3,1 an\nW 0,1 3,1\nW 5,1 7,1\nDEN F 7,1" : `VAO A 0,0 v=1\nVAO B 0,2 v=0\n${p.c} G 3,1 an\nW 0,0 3,0\nW 0,2 3,2\nW 6,1 8,1\nDEN F 8,1`),
    song: [["A"], ["F"]],
    bang: (L, p) => { const n = p.c === "NOT" ? 1 : 2; return { dau: [..."AB".slice(0, n), "F"], dong: nhapNhi(n).map(([a, b]) => ({ o: [a, ...(n > 1 ? [b] : []), tinhCong(p.c, a, b)], nay: L.vao.A === a && (n < 2 || L.vao.B === b) })) }; },
    bao: () => T("Bấm vào ô 0/1 để đổi đầu vào.", "Click the 0/1 boxes to change the inputs."),
  };
  CANH.ic_demorgan = {
    so: 1, mach: () => `VAO A 0,0 v=1\nVAO B 0,3 v=0
W 0,0 5,0 5,.5 6,.5\nW 0,3 4,3 4,2.5 6,2.5\nNAND G1 6,1.5
W 9,1.5 11,1.5\nDEN F1 11,1.5 nhan=(AB)′
W 2,0 2,6 3,6\nNOT G2 3,6\nW 5,6 7,6 7,6.5 8,6.5\nW 1,3 1,9 3,9\nNOT G3 3,9\nW 5,9 7,9 7,8.5 8,8.5\nOR G4 8,7.5\nW 11,7.5 12,7.5\nDEN F2 12,7.5 nhan=A′_+_B′`,
    song: [["A"], ["B"], ["F1", "(AB)′"], ["F2", "A′+B′"]],
    bang: (L) => ({ dau: ["A", "B", "(AB)′", "A′ + B′"], dong: nhapNhi(2).map(([a, b]) => ({ o: [a, b, bat(!(a & b)), bat(!a || !b)], nay: L.vao.A === a && L.vao.B === b })) }),
    bao: () => T("Hai đèn luôn giống nhau với mọi A, B. Nhánh dưới chậm hơn một nhịp vì tín hiệu đi qua hai lớp cổng.", "The two lamps always agree for every A, B. The lower branch is one tick later because the signal passes two gate levels."),
  };
  CANH.ic_karnaugh = {
    tu(goc) {
      const THU_TU = [0, 1, 3, 2], o = [1, 0, 1, 0, 0, 1, 0, "X", 1, 0, 1, 0, 0, 0, 0, 0], MAU = [1, 2, 3, 4].map((i) => `var(--mc${i})`);   // o[m] là giá trị ô ABCD = m
      const W = 76, H = 52, X0 = 64, Y0 = 52;
      const nut = [[T("Ví dụ khác", "Another example"), () => o.forEach((_, i) => { const r = Math.random(); o[i] = r < 0.45 ? 1 : r < 0.55 ? "X" : 0; })], [T("Bốn góc", "Four corners"), () => o.forEach((_, i) => { o[i] = bat([0, 2, 8, 10].includes(i)); })], [T("Xoá hết", "Clear"), () => o.fill(0)]];
      goc.innerHTML = `<div class="mach-hinh"><div class="mach-cuon"></div><p class="mach-bao" role="status"></p><div class="mach-nut"></div></div><div class="mach-bang"></div>`;
      const [hinh, bao, oNut] = [".mach-cuon", ".mach-bao", ".mach-nut"].map((s) => goc.querySelector(s));
      nut.forEach(([chu, ham]) => { const b = Object.assign(document.createElement("button"), { type: "button", className: "btn-control min-h-9 px-4 py-1.5", textContent: chu }); b.addEventListener("click", () => { ham(); ve(); }); oNut.append(b); });
      function ve(dat) {
        const loc = (g) => o.flatMap((v, m) => (v === g ? [m] : [])), nhom = mach.rutGon(loc(1), loc("X"), 4);
        const net = nhom.map(([g, m], n) => {                 // viền từng nhóm; cạnh ở mép bảng để hở nếu nhóm vòng sang mép kia
          const co = (h, c) => ((4 * THU_TU[(c + 4) % 4] + THU_TU[(h + 4) % 4]) & m) === g, d = 4 + 3 * (n % 4);
          let p = "";
          for (let h = 0; h < 4; h++) for (let c = 0; c < 4; c++) {
            if (!co(h, c)) continue;
            const [l, r, t, b] = [co(h, c - 1), co(h, c + 1), co(h - 1, c), co(h + 1, c)], x = X0 + c * W, y = Y0 + h * H;
            const [x1, x2, y1, y2] = [x + (l ? 0 : d), x + W - (r ? 0 : d), y + (t ? 0 : d), y + H - (b ? 0 : d)];
            if (!l) p += `M${x1},${y1}V${y2}`; if (!r) p += `M${x2},${y1}V${y2}`; if (!t) p += `M${x1},${y1}H${x2}`; if (!b) p += `M${x1},${y2}H${x2}`;
          }
          return `<path d="${p}" fill="none" stroke="${MAU[n % 4]}" stroke-width="2.6" stroke-linecap="round" ${n > 3 ? 'stroke-dasharray="5 5"' : ""}/>`;
        }).join("");
        const c = machVe.chu, cd = ["00", "01", "11", "10"];
        hinh.innerHTML = `<svg class="so-do" viewBox="0 0 ${X0 + 4 * W + 12} ${Y0 + 4 * H + 12}" style="max-width:460px;min-width:300px">${c(X0 + 2 * W, 16, "AB", 'text-anchor="middle" font-weight="600"')}${c(14, Y0 + 2 * H + 4, "CD", 'text-anchor="middle" font-weight="600"')}${cd.map((t, i) => c(X0 + (i + 0.5) * W, 40, t, 'text-anchor="middle" class="phu"') + c(46, Y0 + (i + 0.5) * H + 4, t, 'text-anchor="middle" class="phu"')).join("")}
${THU_TU.flatMap((h, i) => THU_TU.map((k, j) => { const m = 4 * k + h; return `<g class="o-bia" data-o="${m}" tabindex="0" role="button" aria-label="ABCD = ${m.toString(2).padStart(4, "0")}: ${o[m]}"><rect x="${X0 + j * W}" y="${Y0 + i * H}" width="${W}" height="${H}" class="nen" stroke="currentColor" stroke-opacity=".35"/><text x="${X0 + (j + 0.5) * W}" y="${Y0 + (i + 0.5) * H + 6}" text-anchor="middle" font-size="18" font-weight="600" fill="currentColor" ${o[m] === 0 ? 'opacity=".35"' : ""}>${o[m]}</text>${c(X0 + (j + 1) * W - 17, Y0 + (i + 1) * H - 15, m, 'text-anchor="end" style="font-size:9px" class="phu"')}</g>`; })).join("")}<g pointer-events="none">${net}</g></svg>`;
        hinh.querySelectorAll("[data-o]").forEach((e) => {
          const doi = () => { const m = +e.dataset.o; o[m] = { 0: 1, 1: "X", X: 0 }[o[m]]; ve(m); };
          e.addEventListener("click", doi);
          e.addEventListener("keydown", (s) => { if (s.key === " " || s.key === "Enter") { s.preventDefault(); doi(); } });
        });
        if (dat !== undefined) hinh.querySelector(`[data-o="${dat}"]`).focus({ preventScroll: true });
        const chuSo = nhom.reduce((s, [, m]) => s + [...m.toString(2)].filter((b) => b === "1").length, 0);
        bao.textContent = `F = ${mach.viet(nhom)}`;
        goc.querySelector(".mach-bang").innerHTML = `<table class="tbl"><thead><tr><th>${T("Nhóm", "Group")}</th><th>${T("Tích", "Product")}</th><th>${T("Các ô", "Cells")}</th></tr></thead><tbody>${nhom.map(([g, m], n) => `<tr><td><i class="mau-nhom" style="background:${MAU[n % 4]}"></i>${n + 1}${n > 3 ? T(" (nét đứt)", " (dashed)") : ""}</td><td class="font-mono">${mach.viet([[g, m]])}</td><td class="font-mono">${o.flatMap((_, x) => ((x & m) === g ? [x] : [])).join(", ")}</td></tr>`).join("")}</tbody></table><p class="mt-3 text-sm">${T(`${nhom.length} tích, ${chuSo} chữ.`, `${nhom.length} products, ${chuSo} literals.`)}</p>`;
      }
      ve();
    },
  };
  const FA1 = `VAO A 0,0 v=1\nVAO B 0,2 v=0\nVAO C 0,5 v=1
XOR G1 3,1\nW 0,0 3,0\nW 0,2 3,2\nXOR G2 9,2\nW 6,1 9,1\nW 0,5 8,5 8,3 9,3\nW 12,2 17,2\nDEN S 17,2
AND G3 9,6\nW 7,1 7,7 9,7\nW 8,5 9,5\nAND G4 9,10\nW 2,0 2,11 9,11\nW 1,2 1,9 9,9\nW 12,6 13,6 13,7 14,7\nW 12,10 13,10 13,9 14,9\nOR G5 14,8\nDEN Cra 17,8 nhan=C_ra`;
  const FA4 = [0, 1, 2, 3].map((i) => { const x = 5 + 7 * i; return `FA F${i} ${x},4 tre=6\nVAO A${i} ${x - 1},.5 v=${bat(i === 0)}\nW ${x - 1},.5 ${x - 1},2\nVAO B${i} ${x + 1},-1 v=1\nW ${x + 1},-1 ${x + 1},2\nW ${x},6 ${x},7\nDEN S${i} ${x},7\n${i < 3 ? `W ${x + 2},4 ${x + 5},4\nNUT c${i + 1} ${x + 3.5},4 g an` : `DEN C4 ${x + 2},4`}`; }).join("\n") + "\nVAO C0 2,4\nW 2,4 3,4";
  CANH.ic_cong_bit = {
    so: 1, nhip: 14, ts: [{ k: "n", ten: T("Mạch", "Circuit"), v: 1, chon: [[1, T("Cộng đủ 1 bit", "1-bit full adder")], [4, T("Cộng 4 bit", "4-bit adder")]] }],
    mach: (p) => (p.n === 1 ? FA1 : FA4), get song() { return this.ds ?? [["S"], ["Cra", "C ra"]]; },
    bang(L, p) {
      this.ds = p.n === 1 ? [["A"], ["B"], ["C"], ["S"], ["Cra", "C ra"]] : [["A0"], ["c1", "C1"], ["c2", "C2"], ["c3", "C3"], ["C4"], ["S3"]];
      if (p.n === 1) return { dau: ["A", "B", "C", "C ra", "S"], dong: nhapNhi(3).map(([a, b, c]) => ({ o: [a, b, c, (a + b + c) >> 1, (a + b + c) & 1], nay: L.vao.A === a && L.vao.B === b && L.vao.C === c })) };
      const so = (t) => [3, 2, 1, 0].reduce((s, i) => 2 * s + L.vao[t + i], 0), ra = [3, 2, 1, 0].reduce((s, i) => 2 * s + L.gt("S" + i), L.gt("C4"));
      return { dau: ["A", "B", "C0", T("Mạch đang báo", "Circuit shows"), T("Tổng đúng", "True sum")], dong: [{ o: [so("A"), so("B"), L.vao.C0, ra, so("A") + so("B") + L.vao.C0] }] };
    },
    bao: (L, p) => (p.n === 4 ? T("Đổi A0 rồi nhìn C1, C2, C3, C4 đổi lần lượt: nhớ phải lan qua từng tầng.", "Toggle A0 and watch C1, C2, C3, C4 change one after another: the carry ripples through every stage.") : ""),
  };
  CANH.ic_tre = {
    so: 1, nhip: 24, ts: [{ k: "v", ten: T("Mạch", "Circuit"), v: 0, chon: [[0, "AB′ + BC"], [1, T("thêm nhóm AC", "with AC added")]] }, ts("t", T("Trễ mỗi cổng (nhịp)", "Gate delay (ticks)"), 6, 2, 12, "", { buoc: 1 })],
    mach: (p) => `VAO A 0,0 v=1\nVAO B 0,3 v=1\nVAO C 0,6 v=1
W 0,0 6,0\nNOT G1 3,2 tre=${p.t}\nW 0,3 2,3 2,2 3,2\nW 5,2 6,2\nAND D 6,1 tre=${p.t}\nW 2,3 2,4 6,4\nW 0,6 6,6\nAND E 6,5 tre=${p.t}\nNUT d 9,1 an g\nNUT e 9,5 an g
${p.v ? `AND H 6,9 tre=${p.t}\nW 1,0 1,8 6,8\nW 4,6 4,10 6,10\nW 9,9 11,9 11,4 12,4\nW 9,1 11,1 11,2 12,2\nW 9,5 10,5 10,3 12,3\nOR G4 12,3 n=3 tre=${p.t}` : `W 9,1 11,1 11,2 12,2\nW 9,5 11,5 11,4 12,4\nOR G4 12,3 tre=${p.t}`}\nW 15,3 16,3\nDEN F 16,3`,
    song: [["B"], ["d", "D"], ["e", "E"], ["F"]],
    bao: (L, p) => (p.v ? T("Nhóm AC giữ F = 1 suốt lúc B đổi: hết xung nhiễu.", "The AC term holds F = 1 while B changes: no glitch.") : T("Giữ A = C = 1, đổi B từ 1 về 0: F tụt xuống 0 trong một khoảng bằng trễ của cổng NOT.", "Keep A = C = 1 and switch B from 1 to 0: F drops to 0 for a time equal to the inverter delay.")),
  };
  CANH.ic_mux = {
    so: 1, mach: () => `VAO I0 0,1 v=1\nVAO I1 0,5\nVAO I2 0,9 v=1\nVAO I3 0,13
VAO A 0,-5\nVAO B 0,-3
W 0,-5 7,-5 7,12 10,12\nW 7,8 10,8\nNOT N1 2,-7 an\nW 1,-5 1,-7 2,-7\nW 4,-7 9,-7 9,4 10,4\nW 9,0 10,0
W 0,-3 6,-3 6,13 10,13\nW 6,5 10,5\nNOT N2 2,-1 an\nW 1,-3 1,-1 2,-1\nW 4,-1 8,-1 8,9 10,9\nW 8,1 10,1
AND G0 10,1 n=3\nAND G1 10,5 n=3\nAND G2 10,9 n=3\nAND G3 10,13 n=3
W 0,1 3,1 3,2 10,2\nW 0,5 3,5 3,6 10,6\nW 0,9 3,9 3,10 10,10\nW 0,13 3,13 3,14 10,14
W 13,1 16,1 16,5.5 17,5.5\nW 13,5 15,5 15,6.5 17,6.5\nW 13,9 15,9 15,7.5 17,7.5\nW 13,13 16,13 16,8.5 17,8.5\nOR G4 17,7 n=4\nW 20,7 21,7\nDEN Z 21,7`,
    song: [["A"], ["B"], ["Z"]],
    bang: (L) => ({ dau: ["A", "B", "Z"], dong: [0, 1, 2, 3].map((i) => ({ o: [i >> 1, i & 1, `I${i} = ${L.vao["I" + i]}`], nay: 2 * L.vao.A + L.vao.B === i })) }),
    bao: (L) => T(`Địa chỉ AB = ${L.vao.A}${L.vao.B} chọn đầu vào I${2 * L.vao.A + L.vao.B}; ba cổng AND kia bị khoá ở 0.`, `Address AB = ${L.vao.A}${L.vao.B} selects input I${2 * L.vao.A + L.vao.B}; the other three AND gates are held at 0.`),
  };
  CANH.ic_chot = {
    so: 1, ts: [{ k: "l", ten: T("Mạch", "Circuit"), v: "sr", chon: [["sr", T("Chốt SR", "SR latch")], ["d", T("Chốt D có cổng", "Gated D latch")]] }],
    mach: (p) => (p.l === "sr" ? "VAO R 0,0\nVAO S 0,7 v=1" : "VAO D 0,7 v=1\nVAO G 0,3.5 v=1\nNOT N 0.5,1 an\nW 0,7 0,5.5 -.5,5.5 -.5,1 .5,1\nAND H1 3,1 an\nW 2.5,1 2.5,0 3,0\nW 0,3.5 2,3.5 2,2 3,2\nAND H2 3,6 an\nW 2,3.5 2,5 3,5\nW 0,7 3,7")
      + (p.l === "sr" ? "\nW 0,0 8,0\nW 0,7 8,7" : "\nW 6,1 7,1 7,0 8,0\nW 6,6 7,6 7,7 8,7")
      + "\nNOR G1 8,1\nNOR G2 8,6\nW 11,1 15,1\nDEN Q 15,1\nW 11,6 15,6\nDEN P 15,6 nhan=Q′\nW 13,1 13,2.7 7.5,4 7.5,5 8,5\nW 12,6 12,4.4 7,2.7 7,2 8,2".replace("7,2.7 7,2", "7.5,3 7.5,2"),
    get song() { return this.ds ?? [["S"], ["R"], ["Q"], ["P", "Q′"]]; }, truoc: 41,
    bao(L, p) {
      this.ds = p.l === "sr" ? [["S"], ["R"], ["Q"], ["P", "Q′"]] : [["D"], ["G"], ["Q"], ["P", "Q′"]];
      if (p.l === "d") return L.vao.G ? T("G = 1: chốt trong suốt, Q chạy theo D.", "G = 1: the latch is transparent, Q follows D.") : T("G = 0: Q giữ giá trị lúc G vừa về 0, D đổi cũng không ảnh hưởng.", "G = 0: Q keeps the value it had when G fell, whatever D does.");
      const { S, R } = L.vao;
      return S && R ? T("S = R = 1 bị cấm: cả hai đầu ra cùng bằng 0, không còn ngược nhau.", "S = R = 1 is not allowed: both outputs are 0 and no longer complementary.") : S ? T("S = 1: đặt Q = 1.", "S = 1: sets Q = 1.") : R ? T("R = 1: xoá Q = 0.", "R = 1: resets Q = 0.") : T("S = R = 0: mạch nhớ trạng thái cũ.", "S = R = 0: the circuit remembers its last state.");
    },
  };
  CANH.ic_ff = {
    so: 1, nhip: 16, ts: [{ k: "l", ten: T("Loại", "Type"), v: "DFF", chon: [["DFF", "D"], ["JK", "J-K"], ["TFF", "T"]] }],
    mach: (p) => (p.l === "JK" ? "VAO J 0,0 v=1\nXUNG CK 0,1.7 ky=30\nVAO K 0,3.4 v=1\nW 0,0 4,0 4,.7 5,.7\nW 0,1.7 5,1.7\nW 0,3.4 4,3.4 4,2.7 5,2.7\nJK FF 5,1.7\nW 9,.7 11,.7\nDEN Q 11,.7" : `VAO ${p.l[0]} 0,0 v=1\nXUNG CK 0,2 ky=30\n${p.l} FF 4,1\nW 0,0 4,0\nW 0,2 4,2\nW 8,0 10,0\nDEN Q 10,0`),
    get song() { return this.ds ?? [["CK"], ["Q"]]; },
    bao(L, p) {
      this.ds = p.l === "JK" ? [["CK"], ["J"], ["K"], ["Q"]] : [["CK"], [p.l[0]], ["Q"]];
      return { DFF: T("Đổi D giữa hai sườn lên: Q không nhúc nhích cho tới sườn lên kế tiếp.", "Change D between rising edges: Q does not move until the next rising edge."), TFF: T("T = 1: Q đảo ở mỗi sườn lên, nên tần số của Q bằng nửa tần số xung nhịp.", "T = 1: Q toggles on each rising edge, so Q runs at half the clock frequency."), JK: T("J = K = 1: Q đảo; J đặt, K xoá, J = K = 0: giữ.", "J = K = 1: Q toggles; J sets, K resets, J = K = 0: hold.") }[p.l];
    },
  };
  CANH.ic_dich = {
    so: 1, nhip: 16, ts: [{ k: "l", ten: T("Đầu vào nối tiếp", "Serial input"), v: 0, chon: [[0, T("SI từ ngoài", "SI from outside")], [1, T("Q′ cuối vòng về (Johnson)", "Last Q′ fed back (Johnson)")]] }],
    mach: (p) => `${p.l ? "W 21.6,2 23,2 23,-4 -1,-4 -1,0 1,0" : "VAO SI 0,0 v=1\nW 0,0 1,0"}\nXUNG CK 0,5 ky=30\nW 0,5 16.8,5 16.8,2 17.6,2
DFF A 1,1\nDFF B 6.5,1\nDFF C 12,1\nDFF D 17.6,1\nW .5,5 .5,2 1,2\nW 6,5 6,2 6.5,2\nW 11.5,5 11.5,2 12,2
W 5,0 6.5,0\nW 10.5,0 12,0\nW 16,0 17.6,0\nW 5.5,0 5.5,-2\nDEN Q3 5.5,-2\nW 11,0 11,-2\nDEN Q2 11,-2\nW 16.3,0 16.3,-2\nDEN Q1 16.3,-2\nW 21.6,0 22,0 22,-2\nDEN Q0 22,-2`,
    song: [["CK"], ["Q3"], ["Q2"], ["Q1"], ["Q0"]],
    bao: (L, p) => `Q3 Q2 Q1 Q0 = ${["Q3", "Q2", "Q1", "Q0"].map((k) => L.gt(k)).join(" ")}` + (p.l ? T(" · vòng có 8 trạng thái", " · the loop has 8 states") : ""),
  };
  CANH.ic_dem = {
    so: 1, nhip: 20, mach: () => `VAO E 0,0 v=1\nXUNG CK 0,5 ky=24\nTFF A 3,1\nTFF B 11,1\nTFF C 22,1\nW 0,0 3,0\nW 0,5 20.5,5 20.5,2 22,2\nW 2,5 2,2 3,2\nW 10.3,5 10.3,2 11,2
W 1,0 1,-3 8,-3\nAND G1 8,-2 an\nW 7,0 7.5,0 7.5,-1 8,-1\nW 11,-2 11,-1 10.5,-1 10.5,0 11,0\nAND G2 18,-2 an\nW 11,-2 17,-2 17,-3 18,-3\nW 15,0 17,0 17,-1 18,-1\nW 21,-2 21,0 22,0
W 7.5,0 7.5,3\nDEN Q0 7.5,3\nW 16,0 16,3\nDEN Q1 16,3\nW 26,0 27,0 27,3\nDEN Q2 27,3`,
    song: [["CK"], ["Q0"], ["Q1"], ["Q2"]],
    bao: (L) => T(`Đang đếm: ${L.gt("Q2")}${L.gt("Q1")}${L.gt("Q0")} (nhị phân) = ${4 * L.gt("Q2") + 2 * L.gt("Q1") + L.gt("Q0")}`, `Count: ${L.gt("Q2")}${L.gt("Q1")}${L.gt("Q0")} (binary) = ${4 * L.gt("Q2") + 2 * L.gt("Q1") + L.gt("Q0")}`),
  };
  CANH.ic_trang_thai = {
    so: 1, nhip: 10, mach: () => `VAO X 0,0 v=1\nXUNG CK 0,8 ky=36\nNOT N 1.5,4 an\nW 0,0 0.7,0 .7,4 1.5,4\nAND G1 6,3 an\nW 3.5,4 6,4\nDFF B 10,1\nW 0.7,0 10,0\nW 14,0 15,0 15,-2 5,-2 5,2 6,2
DFF A 10,6\nW 9,3 9.5,3 9.5,5 10,5\nW 0,8 9,8 9,7 10,7\nW 9,7 9,6.3 8,6.3 8,2 10,2\nAND G2 19,4 an\nW 14,5 19,5\nW .7,0 .7,-3 17,-3 17,3 19,3\nW 22,4 23,4\nDEN Z 23,4
NUT qa 14,5 an\nNUT qb 14,0 an g`,
    song: [["CK"], ["X"], ["qb", "B"], ["qa", "A"], ["Z"]],
    bang: (L) => { const s = L.gt("qa") ? 2 : L.gt("qb"); return { dau: [T("Trạng thái", "State"), "A B", T("Đã nhận", "Seen so far"), T("X = 0 đi tới", "X = 0 goes to"), T("X = 1 đi tới", "X = 1 goes to"), T("Z khi X = 1", "Z when X = 1")], dong: [["S0", "0 0", "–", "S0", "S1", 0], ["S1", "0 1", "1", "S2", "S1", 0], ["S2", "1 0", "10", "S0", "S1", 1]].map((o, i) => ({ o, nay: i === s })) }; },
    bao: (L) => (L.gt("Z") ? T("Vừa thấy đủ chuỗi 101: Z = 1.", "The sequence 101 has just appeared: Z = 1.") : T("Đổi X giữa hai sườn lên của CK để nhập chuỗi 1, 0, 1.", "Change X between rising edges of CK to enter the sequence 1, 0, 1.")),
  };
  CANH.ic_cmos_so = {
    ts: [ts("vin", "Vin", 2.2, 0, 5, "V", { buoc: 0.02 }), ts("vdd", "VDD", 5, 3, 5, "V", { buoc: 0.1 }), ts("tl", T("kP / kN", "kP / kN"), 1, 0.2, 5, "", LOG)],
    mach: (p) => `CC VDD 6,0 V=${p.vdd}\nW 6,0 6,1\nP M2 4,3 k=${p.tl * 2e-3} vt=0.8 la=0.02 nhan=PMOS\nN M1 4,8 k=2m vt=0.8 la=0.02 nhan=NMOS\nW 6,5 6,6\nGND 6,10\nV Vin 1,6 1,10 dc=${min(p.vin, p.vdd)}\nGND 1,10\nW 1,6 3,6 3,3 4,3\nW 3,6 3,8 4,8\nW 6,5.5 10,5.5\nNUT ra 10,5.5`,
    doThi(kq, p) {
      const q = quet(this, p, "vin", 0, p.vdd, 121), v = min(p.vin, p.vdd);
      return [{ ten: T("Điện áp ra theo điện áp vào", "Output voltage versus input voltage"), x: { ten: "Vin", dv: "V" }, y: { dv: "V" }, duong: [{ x: q.x, y: q.d.map((d) => d.v("ra")) }], diem: [{ x: v, y: kq.v("ra") }] },
        { ten: T("Dòng rút từ nguồn", "Current drawn from the supply"), cao: 170, x: { ten: "Vin", dv: "V" }, y: { dv: "A" }, duong: [{ x: q.x, y: q.d.map((d) => d.dong("M1")), mau: 1 }], diem: [{ x: v, y: kq.dong("M1"), mau: 1 }] }];
    },
    soSanh(kq, p) { const VT = 0.8, r = sqrt(p.tl), vm = (VT + r * (p.vdd - VT)) / (1 + r), q = quet(this, p, "vin", 0, p.vdd, 401), i = q.d.findIndex((d, j) => d.v("ra") < q.x[j]); return [[T("Ngưỡng chuyển (Vin = Vout)", "Switching threshold (Vin = Vout)"), vm, q.x[i], "V"]]; },
    bao: (kq) => { const t = { tat: T("tắt", "off"), tuyen_tinh: T("dẫn như điện trở", "on, like a resistor"), bao_hoa: T("bão hoà", "saturated") }; return `NMOS: ${t[kq.mos("M1").vung]} · PMOS: ${t[kq.mos("M2").vung]}`; },
  };

  // ==================== OP-AMP ====================
  const khongDao = (vao, oa, R1, R2) => `V Vi 0,5 0,8 ${vao}\nGND 0,8\nW 0,5 0,3 5,3\nOA U1 5,4 dao ${oa}`
    + `\nW 5,5 4,5 4,8 6,8\nR R1 4,8 4,12 R=${R1}\nGND 4,12\nR R2 6,8 9,8 R=${R2}\nW 9,8 10,8 10,4\nW 9,4 13,4\nNUT ra 13,4\nNUT vN 4,8 t d`;
  const daoMach = (vao, oa, R1, R2, them = "") => `V Vi 0,4 0,7 ${vao}\nGND 0,7\nW 0,4 0,3 1,3\nR R1 1,3 4,3 R=${R1}\nW 4,3 7,3\nOA U1 7,4 ${oa}\nW 7,5 7,6\nGND 7,6\nW 5,3 5,0 6,0\nR R2 6,0 10,0 R=${R2}\nW 10,0 12,0 12,4\nW 11,4 14,4\nNUT ra 14,4\nNUT vN 4,3 g d${them}`;
  const sin2 = (f, bo = 0) => [2 / f, 600, { bo }];
  CANH.oa_vong_kin = {
    ts: [ts("vi", "Vi", 1, 0.1, 3, "V", { buoc: 0.05 }), R_("R1", 2e3), R_("R2", 18e3), ts("a", T("Độ lợi vòng hở a", "Open-loop gain a"), 1e4, 10, 1e6, "V/V", LOG)],
    mach: (p) => khongDao(`dc=${p.vi}`, `a0=${p.a} vs=13`, p.R1, p.R2),
    doThi(kq, p) { const fs = mach.dayLog(1, 1e6, 61), l = 1 + p.R2 / p.R1; return [{ ten: T("Độ lợi vòng kín theo a", "Closed-loop gain versus a"), x: { ten: "a", dv: "V/V", log: true }, y: { dv: "V/V" }, duong: [{ ten: T("Độ lợi vòng kín", "Closed-loop gain"), x: fs, y: fs.map((a) => l / (1 + l / a)) }, { ten: "1 + R2/R1", x: [1, 1e6], y: [l, l], dut: 1 }], diem: [{ x: p.a, y: kq.v("ra") / p.vi }] }]; },
    soSanh: (kq, p) => { const l = 1 + p.R2 / p.R1; return [["Vo = Vi (1 + R2/R1) / (1 + (1 + R2/R1)/a)", max(-13, min(13, p.vi * l / (1 + l / p.a))), kq.v("ra"), "V"], [T("Lý tưởng (a → ∞)", "Ideal (a → ∞)"), p.vi * l, kq.v("ra"), "V"], [T("Vi − vN (đất ảo → 0)", "Vi − vN (virtual short → 0)"), min(p.vi * l / (1 + l / p.a), 13) / p.a, p.vi - kq.v("vN"), "V"]]; },
    bao: (kq) => (abs(kq.v("ra")) > 12.99 ? T("Op-amp đã bão hoà ở +13 V: vN không còn bám Vi.", "The op amp is saturated at +13 V: vN no longer tracks Vi.") : ""),
  };
  CANH.oa_dao = {
    ts: [ts("A", T("Biên độ Vi", "Vi amplitude"), 0.5, 0.05, 3, "V", { buoc: 0.05 }), R_("R1", 1e4), R_("R2", 5e4)],
    mach: (p) => daoMach(`sin=${p.A} f=1k`, "vs=13", p.R1, p.R2), quaDo: () => sin2(1e3),
    doThi: (kq) => [theoT(kq, T("Vào và ra", "Input and output"), [["Vi", kq.t.map((t) => mach.song(kq.pt[0].d, t))], ["Vo", "ra"]])],
    soSanh: (kq, p) => { const r = p.R2 / p.R1, bh = p.A * r > 13; return [["Vo / Vi = −R2/R1", -r, bh ? T("bị xén", "clipped") : kq.v("ra")[75] / p.A, "V/V"], [T("Dòng đỉnh qua R1 = Vi/R1", "Peak current in R1 = Vi/R1"), p.A / p.R1, max(...kq.dong("R1")), "A"], [T("Dòng đỉnh qua R2", "Peak current in R2"), p.A / p.R1, max(...kq.dong("R2")), "A"]]; },
    bao: (kq, p) => (p.A * p.R2 / p.R1 > 13 ? T("Đầu ra bị xén ở ±13 V. Lúc đó vN không còn là đất ảo.", "The output clips at ±13 V. While it does, vN is no longer a virtual ground.") : T("Mọi dòng qua R1 đi tiếp qua R2 vì chân vào op-amp không nhận dòng.", "All the current in R1 continues through R2 because the op amp inputs take no current.")),
  };
  CANH.oa_hieu = {
    ts: [ts("vd", T("Vi sai v2 − v1", "Difference v2 − v1"), 0.1, -1, 1, "V", { buoc: 0.01 }), ts("vc", T("Đồng pha", "Common mode"), 5, 0, 5, "V", { buoc: 0.1 }), R_("R1", 1e4), R_("R2", 1e5), ts("e", T("Lệch điện trở ε", "Resistor mismatch ε"), 0, 0, 4, "%", { buoc: 0.1 })],
    mach: (p) => `V V1 0,3 0,6 dc=${p.vc - p.vd / 2}\nGND 0,6\nW 0,3 2,3\nR R1 2,3 5,3 R=${p.R1}\nW 5,3 8,3\nOA U1 8,4 vs=30\nW 6,3 6,0 7,0\nR R2 7,0 11,0 R=${p.R2 * (1 - p.e / 100)}\nW 11,0 13,0 13,4\nW 12,4 15,4\nNUT ra 15,4
V V2 -3,7 -3,10 dc=${p.vc + p.vd / 2}\nGND -3,10\nW -3,7 2,7\nR R3 2,7 5,7 R=${p.R1}\nW 5,7 7,7 7,5 8,5\nR R4 7,7 7,11 R=${p.R2}\nGND 7,11\nNUT vP 7,7`,
    doThi(kq, p) { const q = quet(this, p, "vc", 0, 5, 41); return [{ ten: T("Điện áp ra khi chỉ đổi mức đồng pha", "Output when only the common-mode level changes"), x: { ten: T("Mức đồng pha", "Common-mode level"), dv: "V" }, y: { dv: "V", ...(p.e < 0.05 && { mien: [p.vd * p.R2 / p.R1 - 0.5, p.vd * p.R2 / p.R1 + 0.5] }) }, duong: [{ x: q.x, y: q.d.map((d) => d.v("ra")) }], diem: [{ x: p.vc, y: kq.v("ra") }] }]; },
    soSanh(kq, p) {
      const e = p.e / 100, r = p.R2 / p.R1, acm = p.R2 / (p.R1 + p.R2) * e, adm = r * (1 - (p.R1 + 2 * p.R2) / (p.R1 + p.R2) * e / 2);
      const do1 = (vd, vc) => mach.may(mach.doc(this.mach({ ...p, vd, vc }))).tinh().v("ra"), am = do1(0, 1), ad = do1(1, 0);
      return [[T("Độ lợi vi sai Adm", "Differential gain Adm"), adm, ad, "V/V"], [T("Độ lợi đồng pha Acm", "Common-mode gain Acm"), acm, am, "V/V"], ["CMRR = 20 log |Adm/Acm|", e ? db(adm / acm) : "∞", abs(am) > 1e-5 ? db(ad / am) : T("> 100 dB", "> 100 dB"), "dB"], ["Vo", adm * p.vd + acm * p.vc, kq.v("ra"), "V"]];
    },
  };
  CANH.oa_do_luong = {
    ts: [ts("vd", T("Vi sai v2 − v1", "Difference v2 − v1"), 0.02, -0.05, 0.05, "V", { buoc: 0.001 }), ts("vc", T("Đồng pha", "Common mode"), 3, -5, 5, "V", { buoc: 0.1 }), ts("RG", "RG", 1e3, 200, 2e4, "Ω", LOG), R_("R3", 5e4, 1e4, 1e5), R_("R2", 1e4, 1e4, 1e5)],
    mach: (p) => `V V1 -3,1 -3,4 dc=${p.vc - p.vd / 2}\nGND -3,4\nW -3,1 0,1\nOA U1 0,2 dao\nNUT a1 6,2\nW 4,2 9,2\nR R3 6,2 6,6 R=${p.R3} t\nW 6,6 0,6 0,3\nR RG 6,6 6,10 R=${p.RG} t\nR R3 6,10 6,14 R=${p.R3} t\nW 0,13 0,10 6,10\nW 0,15 -3,15\nV V2 -3,15 -3,18 dc=${p.vc + p.vd / 2}\nGND -3,18\nOA U2 0,14\nW 4,14 9,14\nNUT a2 6,14 d
R R1 9,2 12,2 R=10k\nW 12,2 13,2 13,7 15,7\nOA U3 15,8\nW 13,2 13,1 14,1\nR R2 14,1 18,1 R=${p.R2}\nW 18,1 20,1 20,8\nW 19,8 22,8\nNUT ra 22,8\nR R1 9,14 12,14 R=10k d\nW 12,14 13,14 13,9 15,9\nR R2 13,14 13,18 R=${p.R2}\nGND 13,18`,
    doThi(kq, p) { const q = quet(this, p, "vd", -0.05, 0.05, 41); return [{ ten: T("Ra theo tín hiệu vi sai", "Output versus differential input"), x: { ten: "v2 − v1", dv: "V" }, y: { dv: "V" }, duong: [{ x: q.x, y: q.d.map((d) => d.v("ra")) }], diem: [{ x: p.vd, y: kq.v("ra") }] }]; },
    soSanh: (kq, p) => { const A1 = 1 + 2 * p.R3 / p.RG, A2 = p.R2 / 1e4; return [["A = (1 + 2R3/RG)(R2/R1)", A1 * A2, p.vd ? kq.v("ra") / p.vd : 0, "V/V"], [T("Chênh lệch sau tầng 1", "Difference after stage 1"), A1 * p.vd, kq.v("a2") - kq.v("a1"), "V"], ["Vo", max(-13, min(13, A1 * A2 * p.vd)), kq.v("ra"), "V"]]; },
    bao: (kq) => (["ra", "a1", "a2"].some((n) => abs(kq.v(n)) > 12.99) ? T("Có op-amp bị bão hoà: giảm độ lợi hoặc mức đồng pha.", "An op amp is saturated: lower the gain or the common-mode level.") : T("Đổi mức đồng pha: Vo gần như không đổi.", "Change the common-mode level: Vo hardly moves.")),
  };
  CANH.oa_tich_phan = {
    ts: [ts("A", T("Biên độ sóng vuông", "Square-wave amplitude"), 1, 0.2, 4, "V", { buoc: 0.1 }), ts("f", "f", 1e3, 200, 5e3, "Hz", LOG), R_("R", 1e4), ts("C", "C", 1e-8, 2e-9, 1e-7, "F", LOG)],
    mach: (p) => daoMach(`vuong=1 cao=${p.A} thap=${-p.A} f=${p.f} tre=0.25`, "vs=13", p.R, 1).replace(/R R2 [^\n]*/, `C C 6,0 10,0 C=${p.C}`).replace("R R1", "R R"), quaDo: (p) => [2 / p.f, 1200, { tuKhong: true, ghi: 2 }],
    doThi: (kq) => [theoT(kq, T("Sóng vuông vào, sóng tam giác ra", "Square wave in, triangle out"), [["Vi", kq.t.map((t) => mach.song(kq.pt[0].d, t))], ["Vo", "ra"]])],
    soSanh: (kq, p) => { const doc = p.A / p.R / p.C, d = doc / 2 / p.f, ra = kq.v("ra"), i = kq.t.findIndex((t) => t > 0.35 / p.f), j = kq.t.findIndex((t) => t > 0.65 / p.f); return [[T("Độ dốc |dVo/dt| = Vi/(RC)", "Slope |dVo/dt| = Vi/(RC)"), doc, abs(ra[j] - ra[i]) / (kq.t[j] - kq.t[i]), "V/s"], [T("Biên độ đỉnh-đỉnh = Vi/(2RCf)", "Peak-to-peak = Vi/(2RCf)"), d, dinh(ra), "V"]]; },
    bao: (kq) => (max(...kq.v("ra").map(abs)) > 12.99 ? T("Đầu ra đã chạm mức bão hoà: tăng RC hoặc tăng tần số.", "The output has hit saturation: raise RC or the frequency.") : T("Dòng Vi/R không đổi trong nửa chu kỳ nên tụ nạp đều: đầu ra là đường thẳng.", "The current Vi/R is constant for half a period, so the capacitor charges evenly: the output is a straight line.")),
  };
  CANH.oa_loc1 = {
    ts: [ts("f", T("Tần số tín hiệu", "Signal frequency"), 1e3, 10, 1e5, "Hz", LOG), R_("R1", 1e4), R_("R2", 2e4), ts("C", "C", 1e-8, 1e-9, 1e-7, "F", LOG)],
    mach: (p) => daoMach(`sin=1 f=${p.f} ac=1`, "vs=13 ft=1G", p.R1, p.R2, `\nW 6,0 6,-3 6.5,-3\nC C 6.5,-3 9.5,-3 C=${p.C}\nW 9.5,-3 10,-3 10,0`), quaDo: (p) => [2 / p.f, 600, { bo: Math.min(8, Math.ceil(5 * p.R2 * p.C * p.f) + 1) / p.f }],
    doThi: (kq, p, m) => { const fs = mach.dayLog(10, 1e5, 90), g = db(p.R2 / p.R1), f0 = 1 / (2 * PI * p.R2 * p.C); return [theoT(kq, T("Tín hiệu ở tần số đang chọn", "Signals at the chosen frequency"), [["Vi", kq.t.map((t) => Math.sin(2 * PI * p.f * t))], ["Vo", "ra"]]), { ...bode(m, "ra", fs, T("Đáp ứng tần số", "Frequency response"), [{ ten: T("Tiệm cận", "Asymptotes"), x: fs, y: fs.map((f) => g - max(0, db(f / f0))), dut: 1 }]), diem: [{ x: p.f, y: m.xoayChieu([p.f]).db("ra")[0] }] }]; },
    soSanh: (kq, p, m) => { const f0 = 1 / (2 * PI * p.R2 * p.C), r = p.R2 / p.R1; return [["f0 = 1/(2πR2C)", f0, f3(m, "ra", f0 / 1e3, f0 * 1e2), "Hz"], [T("Độ lợi ở tần số thấp R2/R1", "Low-frequency gain R2/R1"), r, 10 ** (m.xoayChieu([f0 / 1e3]).db("ra")[0] / 20), "V/V"], [T("Biên độ ra ở f", "Output amplitude at f"), r / sqrt(1 + (p.f / f0) ** 2), dinh(kq.v("ra")) / 2, "V"]]; },
  };
  CANH.oa_loc2 = {
    ts: [R_("R", 15.92e3), ts("C", "C", 1e-8, 1e-9, 1e-7, "F", LOG), ts("Q", "Q", 1.5, 0.5, 8, "", LOG)],
    mach: (p) => `V Vi 0,4 0,8 buoc=1 ac=1\nGND 0,8\nW 0,4 1,4\nR R 1,4 4,4 R=${p.R}\nW 4,4 5,4\nR R 5,4 8,4 R=${p.R}\nW 8,4 9,4\nOA K 9,5 dao vs=13 ft=1G\nC C 8,4 8,8 C=${p.C} t\nGND 8,8\nW 4.5,4 4.5,1 7,1\nC C 7,1 11,1 C=${p.C}\nW 11,1 14,1 14,5\nW 13,5 17,5\nNUT ra 17,5\nW 9,6 9,9 11,9\nR RB 11,9 14,9 R=${10e3 * (2 - 1 / p.Q) + 0.001}\nW 14,9 15,9 15,5\nR RA 9,9 9,13 R=10k\nGND 9,13`,
    quaDo: (p) => [30 * p.R * p.C * max(1, sqrt(p.Q)), 1200, { ghi: 2, tuKhong: true }],
    doThi: (kq, p, m) => { const f0 = 1 / (2 * PI * p.R * p.C), fs = mach.dayLog(f0 / 50, f0 * 50, 140); return [theoT(kq, T("Đáp ứng bước 1 V", "Response to a 1 V step"), [["Vo", "ra"]]), bode(m, "ra", fs, T("Đáp ứng tần số (dốc −40 dB mỗi decade)", "Frequency response (−40 dB per decade)"))]; },
    soSanh: (kq, p, m) => { const f0 = 1 / (2 * PI * p.R * p.C), K = 3 - 1 / p.Q, a = m.xoayChieu([f0, f0 / 1e3]).db("ra"); return [["K = 3 − 1/Q", K, 10 ** (a[1] / 20), "V/V"], [T("Q = |H(f0)| / K, với f0 = 1/(2πRC)", "Q = |H(f0)| / K, with f0 = 1/(2πRC)"), p.Q, 10 ** ((a[0] - a[1]) / 20), ""], ["f0", f0, f0, "Hz"]].slice(0, 2); },
    bao: (kq, p) => (p.Q > 0.71 ? T("Q > 0,707: có đỉnh cộng hưởng, đáp ứng bước vọt lố rồi rung.", "Q > 0.707: there is a resonance peak, and the step response overshoots and rings.") : T("Q ≤ 0,707: không có đỉnh cộng hưởng.", "Q ≤ 0.707: no resonance peak.")),
  };
  CANH.oa_gbw = {
    ts: [ts("A", T("Độ lợi vòng kín 1 + R2/R1", "Closed-loop gain 1 + R2/R1"), 100, 1.1, 1000, "V/V", LOG), ts("ft", "ft", 1e6, 1e5, 1e7, "Hz", LOG)],
    mach: (p) => khongDao("sin=1m f=1k ac=1", `a0=200k ft=${p.ft} vs=13`, 1e3, 1e3 * (p.A - 1)), quaDo: (p) => { const t = p.A / (2 * PI * p.ft); return [2e-3, 800, { bo: 1e-3 * Math.ceil(8 * t / 1e-3) }]; },
    doThi: (kq, p, m) => { const fs = mach.dayLog(1, 1e8, 120), fb = p.ft / 2e5; return [{ ...bode(m, "ra", fs, T("Vòng hở và vòng kín", "Open loop and closed loop"), [{ ten: T("a (vòng hở)", "a (open loop)"), x: fs, y: fs.map((f) => db(2e5) - 10 * log10(1 + (f / fb) ** 2)), mau: 1 }]), y: { dv: "dB", mien: [-20, 115] }, diem: [{ x: p.ft / p.A, y: db(p.A) - 3, ten: "fB" }] }]; },
    soSanh: (kq, p, m) => { const b = f3(m, "ra", 1, 1e9); return [["fB = ft / A0", p.ft / p.A, b, "Hz"], [T("Tích độ lợi × băng thông", "Gain-bandwidth product"), p.ft, b * p.A, "Hz"]]; },
  };
  CANH.oa_slew = {
    ts: [ts("A", T("Biên độ Vom", "Amplitude Vom"), 5, 0.1, 12, "V", { buoc: 0.1 }), ts("f", "f", 2e4, 1e3, 2e5, "Hz", LOG), ts("sr", "SR", 5e5, 1e5, 1e7, "V/s", LOG)],
    mach: (p) => `V Vi 0,5 0,8 sin=${p.A} f=${p.f}\nGND 0,8\nW 0,5 0,3 3,3\nOA U1 3,4 dao a0=200k ft=${20 * p.sr / 12} sr=${p.sr} vs=13\nW 3,5 3,7 8,7 8,4\nW 7,4 10,4\nNUT ra 10,4`, quaDo: (p) => sin2(p.f, 3 / p.f),
    doThi: (kq) => [theoT(kq, T("Vào và ra của mạch lặp", "Follower input and output"), [["Vi", kq.t.map((t) => mach.song(kq.pt[0].d, t))], ["Vo", "ra"]])],
    soSanh: (kq, p) => { const ra = kq.v("ra"), d = max(...ra.slice(1).map((v, i) => abs(v - ra[i]) / (kq.t[1] - kq.t[0]))); return [[T("Độ dốc cần có 2πf·Vom", "Slope required 2πf·Vom"), 2 * PI * p.f * p.A, T("đạt được ", "achieved ") + mach.gon(d, "V/s"), "V/s"], [T("Tần số lớn nhất không méo SR/(2πVom)", "Highest undistorted frequency SR/(2πVom)"), p.sr / (2 * PI * p.A), T("đang dùng ", "in use ") + mach.gon(p.f, "Hz"), "Hz"]]; },
    bao: (kq, p) => (2 * PI * p.f * p.A > p.sr ? T("Bị giới hạn tốc độ: đầu ra thành các đoạn thẳng dốc đúng bằng SR.", "Slew limited: the output becomes straight segments whose slope is exactly SR.") : T("Chưa chạm giới hạn: đầu ra vẫn là hình sin.", "Below the limit: the output is still a sine wave.")),
  };
  CANH.oa_lech = {
    ts: [ts("vos", "VOS", 1e-3, -5e-3, 5e-3, "V", { buoc: 1e-4 }), ts("ib", "IB", 8e-8, 0, 2e-7, "A", { buoc: 1e-9 }), ts("ios", "IOS", 2e-8, -5e-8, 5e-8, "A", { buoc: 1e-9 }), R_("R1", 22e3), ts("R2", "R2", 2.2e6, 1e5, 3e6, "Ω", LOG), { k: "rp", ten: "Rp", v: 0, chon: [[0, "0"], [1, "R1 ∥ R2"]] }],
    mach: (p) => `GND 1,3\nW 1,3 2,3\nR R1 2,3 5,3 R=${p.R1}\nW 5,3 8,3\nOA U1 8,4 vs=13 vos=${p.vos} ibp=${p.ib + p.ios / 2} ibn=${p.ib - p.ios / 2}\nW 6,3 6,0 7,0\nR R2 7,0 11,0 R=${p.R2}\nW 11,0 13,0 13,4\nW 12,4 15,4\nNUT ra 15,4\n${p.rp ? `W 8,5 8,6\nR Rp 8,6 8,10 R=${ss(p.R1, p.R2)}\nGND 8,10` : "W 8,5 8,7\nGND 8,7"}\nNUT vN 5,3 g d`,
    doThi(kq, p) { const n = 1 + p.R2 / p.R1, q = quet(this, p, "ib", 0, 2e-7, 41); return [{ ten: T("Sai số đầu ra theo dòng phân cực", "Output error versus bias current"), x: { ten: "IB", dv: "A" }, y: { dv: "V" }, duong: [{ x: q.x, y: q.d.map((d) => d.v("ra")) }], diem: [{ x: p.ib, y: kq.v("ra") }] }]; },
    soSanh: (kq, p) => { const n = 1 + p.R2 / p.R1, r = ss(p.R1, p.R2), e = n * p.vos, i = n * (r * (p.ib - p.ios / 2) - (p.rp ? r : 0) * (p.ib + p.ios / 2)); return [[T("Do VOS: (1 + R2/R1)·VOS", "From VOS: (1 + R2/R1)·VOS"), e, "–", "V"], [T("Do dòng: (1 + R2/R1)[(R1∥R2)IN − Rp·IP]", "From currents: (1 + R2/R1)[(R1∥R2)IN − Rp·IP]"), i, "–", "V"], [T("Tổng EO", "Total EO"), max(-13, min(13, e + i)), kq.v("ra"), "V"]]; },
    bao: () => T("Không có tín hiệu vào, vậy mà đầu ra khác 0. Đó là sai số một chiều.", "There is no input signal, yet the output is not 0. That is the dc error."),
  };
  CANH.oa_so_sanh = {
    ts: [R_("R1", 5e3), R_("R2", 8e3), ts("A", T("Biên độ Vi", "Vi amplitude"), 10, 1, 12, "V", { buoc: 0.5 }), ts("n", T("Nhiễu", "Noise"), 0.8, 0, 3, "V", { buoc: 0.1 })],
    mach: (p) => `V Vi 0,4 0,7 tam=${p.A} f=100\nV Vn 0,1 0,4 sin=${p.n + 1e-9} f=2.3k\nGND 0,7\nW 0,1 0,0 5,0 5,3\nSS U1 5,4 voh=13 vol=-13 cao=1\nW 5,5 5,7 6,7\nR R2 6,7 9,7 R=${p.R2}\nW 9,7 10,7 10,4\nR R1 5,7 5,11 R=${p.R1}\nGND 5,11\nW 9,4 12,4\nNUT ra 12,4\nNUT vP 5,7 t\nNUT vi 3,0 g`, quaDo: () => [0.02, 4000, { ghi: 4 }],
    doThi: (kq) => [theoT(kq, T("Tín hiệu vào, ngưỡng và đầu ra", "Input, threshold and output"), [["Vi", "vi"], ["Vo", "ra"], [T("Ngưỡng vP", "Threshold vP"), "vP"]])],
    soSanh: (kq, p) => { const v = 13 * p.R1 / (p.R1 + p.R2), th = kq.v("vP"); return [["VTH = R1/(R1 + R2)·VOH", v, max(...th), "V"], ["VTL = R1/(R1 + R2)·VOL", -v, min(...th), "V"], [T("Độ rộng trễ", "Hysteresis width"), 2 * v, dinh(th), "V"]]; },
    bao: (kq, p) => { const ra = kq.v("ra"), n = ra.filter((v, i) => i && v * ra[i - 1] < 0).length; return T(`Đầu ra đổi trạng thái ${n} lần trong 2 chu kỳ.`, `The output changes state ${n} times in 2 periods.`) + (n > 4 ? T(" Nhiễu làm đầu ra giật: tăng độ rộng trễ lên hơn hai lần biên độ nhiễu.", " Noise makes the output chatter: widen the hysteresis beyond twice the noise amplitude.") : ""); },
  };
  CANH.oa_chinh_luu = {
    ts: [ts("A", T("Biên độ Vi", "Vi amplitude"), 0.5, 0.05, 3, "V", LOG)],
    mach: (p) => `V Vi 0,4 0,7 sin=${p.A} f=100\nGND 0,7\nW 0,4 0,3 4,3\nOA U1 4,4 dao vs=13 ft=10M\nD D1 9,4 12,4\nW 8,4 9,4\nW 12,4 14,4\nW 13,4 13,7 4,7 4,5\nR RL 13,7 13,11 R=10k\nGND 13,11\nNUT ra 14,4\nW 3,3 3,14 4,14\nD D2 4,14 8,14\nR RL 8,14 8,18 R=10k\nGND 8,18\nW 8,14 10,14\nNUT rt 10,14 nhan=chỉ_có_đi-ốt`.replace("chỉ_có_đi-ốt", T("chỉ_có_đi-ốt", "diode_only")), quaDo: () => sin2(100),
    doThi: (kq, p) => [theoT(kq, T("Chỉnh lưu nửa chu kỳ", "Half-wave rectification"), [["Vi", kq.t.map((t) => p.A * Math.sin(200 * PI * t))], [T("Op-amp + đi-ốt", "Op amp + diode"), "ra"], [T("Chỉ có đi-ốt", "Diode only"), "rt"]])],
    soSanh: (kq, p) => [[T("Đỉnh ra, mạch chính xác = đỉnh vào", "Peak output, precision circuit = input peak"), p.A, max(...kq.v("ra")), "V"], [T("Đỉnh ra, chỉ có đi-ốt", "Peak output, diode only"), "≈ " + mach.gon(max(0, p.A - 0.6), "V"), max(...kq.v("rt")), "V"]],
    bao: () => T("Op-amp tự nâng đầu ra của nó cao hơn Vi khoảng 0,6 V để bù sụt áp đi-ốt.", "The op amp raises its own output about 0.6 V above Vi to make up for the diode drop."),
  };
  CANH.oa_555 = {
    ts: [R_("RA", 14.4e3, 1e3, 1e5), R_("RB", 7.21e3, 1e3, 1e5), ts("C", "C", 1e-9, 1e-10, 1e-6, "F", LOG), ts("vcc", "VCC", 5, 5, 15, "V", { buoc: 0.5 })],
    mach: (p) => `CC VCC 2,0 V=${p.vcc}\nW 2,0 2,1\nR RA 2,1 2,4 R=${p.RA} t\nW 2,4 5,4\nR RB 2,4 2,8 R=${p.RB} t\nW 2,8 2,9\nC C 2,9 2,12 C=${p.C} t\nGND 2,12\nT555 U1 5,3 cao=1\nCC VCC 7.5,2 V=${p.vcc}\nW 7.5,2 7.5,3\nGND 7.5,9.5\nW 7.5,9 7.5,9.5\nW 2,8 4,8 5,8\nW 4,8 4,6 5,6\nW 10,4 13,4\nNUT ra 13,4\nNUT vC 3,8 d`,
    quaDo: (p) => { const Tt = log(2) * (p.RA + 2 * p.RB) * p.C; return [2.5 * Tt, 2000, { bo: 2 * Tt, ghi: 2 }]; },
    doThi: (kq, p) => [theoT(kq, T("Điện áp tụ và đầu ra", "Capacitor voltage and output"), [["vC", "vC"], ["Vo", "ra"]])],
    soSanh: (kq, p) => {
      const Tt = log(2) * (p.RA + 2 * p.RB) * p.C, ra = kq.v("ra"), h = p.vcc / 2, sn = [], xg = [];
      ra.forEach((v, i) => { if (i && v > h && ra[i - 1] < h) sn.push(kq.t[i]); if (i && v < h && ra[i - 1] > h) xg.push(kq.t[i]); });
      const c = sn[1] - sn[0], cao = xg.find((x) => x > sn[0]) - sn[0], v = kq.v("vC");
      return [["f0 = 1,44 / ((RA + 2RB)C)".replace(",", T(",", ".")), 1 / Tt, 1 / c, "Hz"], ["D = (RA + RB)/(RA + 2RB)", 100 * (p.RA + p.RB) / (p.RA + 2 * p.RB), 100 * cao / c, "%"], ["VTL = VCC/3", p.vcc / 3, min(...v), "V"], ["VTH = 2VCC/3", 2 * p.vcc / 3, max(...v), "V"]];
    },
    bao: () => T("Đổi VCC: hình dạng sóng giãn theo VCC, tần số giữ nguyên.", "Change VCC: the waveform scales with VCC while the frequency stays the same."),
  };
  CANH.oa_on_ap = {
    ts: [ts("vi", "VI", 12, 5, 20, "V", { buoc: 0.1 }), ts("R2", "R2", 30e3, 1e3, 1e5, "Ω", LOG), ts("R1", "R1", 10e3, 1e3, 1e5, "Ω", LOG), ts("il", "IO", 0.5, 0.01, 1, "A", { buoc: 0.01 })],
    mach: (p) => `CC VI 13,0 V=${p.vi}\nW 13,0 13,1\nN M1 11,3 k=4 vt=1\nV VREF 0,6 0,9 dc=1.25 nhan=${T("1,25", "1.25")}_V\nGND 0,9\nW 0,6 0,2 4,2\nOA U1 4,3 dao vs=${p.vi} ft=1M\nW 8,3 11,3\nW 13,5 18,5\nW 14,5 14,6\nR R2 14,6 14,9 R=${p.R2}\nW 14,9 4,9 4,4\nR R1 14,9 14,12 R=${p.R1}\nGND 14,12\nI IO 18,6 18,10 dc=${p.il}\nW 18,5 18,6\nGND 18,10\nNUT ra 18,5`,
    doThi(kq, p) { const q = quet(this, p, "vi", 2, 20, 73); return [{ ten: T("Điện áp ra theo điện áp vào", "Output voltage versus input voltage"), x: { ten: "VI", dv: "V" }, y: { dv: "V" }, duong: [{ ten: "VO", x: q.x, y: q.d.map((d) => max(0, d.v("ra"))) }, { ten: "VO = VI", x: [2, 20], y: [2, 20], dut: 1 }], diem: [{ x: p.vi, y: max(0, kq.v("ra")) }] }]; },
    soSanh: (kq, p) => { const vo = (1 + p.R2 / p.R1) * 1.25, v = kq.v("ra"); return [["VO = (1 + R2/R1)·VREF", vo, v, "V"], [T("Công suất toả trên transistor (VI − VO)·IO", "Power burned in the transistor (VI − VO)·IO"), (p.vi - vo) * p.il, (p.vi - v) * kq.dong("M1"), "W"], [T("Hiệu suất ≈ VO/VI", "Efficiency ≈ VO/VI"), 100 * vo / p.vi, 100 * v * p.il / (p.vi * kq.dong("M1")), "%"]]; },
    bao: (kq, p) => (kq.v("ra") < (1 + p.R2 / p.R1) * 1.24 ? T("VI quá thấp so với VO cần có: mạch mất ổn áp.", "VI is too low for the wanted VO: the circuit drops out of regulation.") : ""),
  };
  CANH.oa_dac = {
    ts: [1, 2, 3, 4].map((i) => ({ k: "b" + i, ten: `b${i}${i === 1 ? " (MSB)" : i === 4 ? " (LSB)" : ""}`, v: bat(i % 2), chon: [[0, "0"], [1, "1"]] })),
    mach: (p) => `V VREF 0,1 0,5 dc=5 nhan=5_V\nGND 0,5\nW 0,1 0,0 3,0\n${[1, 2, 3, 4].map((i) => { const x = 4 * i - 1; return `R 2R ${x},1 ${x},5 R=20k\nW ${x},0 ${x},1\n${i < 4 ? `R R ${x},0 ${x + 4},0 R=10k` : ""}\n${p["b" + i] ? `W ${x},5 ${x},8` : `GND ${x},5.5\nW ${x},5 ${x},5.5`}`; }).join("\n")}\nR 2R 15,0 18,0 R=20k\nW 18,0 19,0 19,1\nGND 19,1\nW 3,8 21,8\nOA U1 21,9 vs=13\nW 21,10 21,11\nGND 21,11\nW 20,8 20,5 21,5\nR Rf 21,5 25,5 R=10k\nW 25,5 26,5 26,9\nW 25,9 28,9\nNUT ra 28,9`,
    doThi(kq, p) { const n = 8 * p.b1 + 4 * p.b2 + 2 * p.b3 + p.b4, x = [], y = []; for (let i = 0; i < 16; i++) { const v = mach.may(mach.doc(this.mach({ b1: i >> 3, b2: (i >> 2) & 1, b3: (i >> 1) & 1, b4: i & 1 }))).tinh().v("ra"); x.push(i, i + 1); y.push(v, v); } return [{ ten: T("Đầu ra theo mã vào", "Output versus input code"), x: { ten: T("Mã nhị phân đổi ra thập phân", "Input code in decimal") }, y: { dv: "V" }, duong: [{ x, y }], diem: [{ x: n + 0.5, y: kq.v("ra") }] }]; },
    soSanh: (kq, p) => { const D = p.b1 / 2 + p.b2 / 4 + p.b3 / 8 + p.b4 / 16; return [["Vo = −(Rf/R)·VREF·D", -5 * D, kq.v("ra"), "V"], ["D = b1/2 + b2/4 + b3/8 + b4/16", D, "–", ""], ["1 LSB = VREF/16", 5 / 16, "–", "V"]]; },
    bao: () => T("Bit 1 đưa dòng của nhánh 2R vào đất ảo; bit 0 đưa dòng đó xuống đất. Dòng trong thang không đổi.", "A 1 bit steers its 2R branch current into the virtual ground, a 0 bit steers it to ground. The ladder currents never change."),
  };

  // ==================== CMOS TƯƠNG TỰ ====================
  const K0 = 5e-5, kWL = (p) => K0 * p.wl;                       // μnCox = 50 µA/V², như ví dụ 2.1 của Razavi
  const WL = (v = 10) => ts("wl", "W/L", v, 1, 100, "", LOG);
  const VUNG = { tat: T("tắt", "off"), tuyen_tinh: T("tuyến tính (triode)", "triode"), bao_hoa: T("bão hoà", "saturation") };
  // Mặt cắt NMOS: lớp đảo mỏng dần về cực máng; điện tích tại x theo VGS − VTH − V(x)
  function matCat(p, q) {
    const vov = max(0, p.vgs - 0.7), [xs, xd] = [150, 410], he = min(p.vds, vov), dai = vov ? (p.vds > vov ? 1 - 0.12 * min(1, (p.vds - vov) / 2) : 1) : 0, N = 26, tren = [], hat = [];
    const qx = (u) => sqrt(max(0, vov * vov - (vov * vov - (vov - he) ** 2) * u));
    for (let i = 0; i <= N; i++) { const u = i / N; tren.push(`${(xs + (xd - xs) * dai * u).toFixed(1)},${(118 + 3 + 9 * qx(u)).toFixed(1)}`); }
    if (vov > 0) for (let i = 0; i < 46; i++) { const u = ((i * 0.618034) % 1) ** 1.3, y = 121 + ((i * 0.37) % 1) * 9 * qx(u); hat.push(`<circle cx="${(xs + (xd - xs) * dai * u).toFixed(1)}" cy="${y.toFixed(1)}" r="1.9" fill="var(--mc1)"/>`); }
    const c = machVe.chu, n = (x, w, t) => `<rect x="${x}" y="118" width="${w}" height="46" rx="8" fill="var(--mc1)" fill-opacity=".22" stroke="currentColor"/>${c(x + w / 2, 148, t, 'text-anchor="middle"')}`;
    return `<svg class="so-do" viewBox="0 0 560 235" style="max-width:640px;min-width:420px" role="img" aria-label="${T("Mặt cắt transistor NMOS", "NMOS cross section")}">
<rect x="40" y="118" width="480" height="104" fill="var(--mc4)" fill-opacity=".12" stroke="currentColor"/>${c(280, 208, T("đế loại p", "p substrate"), 'text-anchor="middle" class="phu"')}
${n(80, 72, "n+")}${n(408, 72, "n+")}
<rect x="146" y="106" width="268" height="12" fill="var(--mc4)" fill-opacity=".45" stroke="currentColor"/><rect x="146" y="84" width="268" height="22" fill="currentColor" fill-opacity=".25" stroke="currentColor"/>
${c(280, 115.5, "SiO₂", 'text-anchor="middle" style="font-size:9px"')}${machVe.net("M280,84 V56 M116,118 V70 M444,118 V70")}${c(280, 46, `G ${mach.gon(p.vgs, "V")}`, 'text-anchor="middle" font-weight="600"')}${c(116, 60, "S 0 V", 'text-anchor="middle" font-weight="600"')}${c(444, 60, `D ${mach.gon(p.vds, "V")}`, 'text-anchor="middle" font-weight="600"')}
${vov > 0 ? `<path d="M${xs},118 L${tren.join(" L")} L${(xs + (xd - xs) * dai).toFixed(1)},118 Z" fill="var(--mc1)" fill-opacity=".35"/>${hat.join("")}` : ""}
${c(280, 176, vov <= 0 ? T("chưa có kênh dẫn", "no channel") : p.vds > vov ? T("kênh bị thắt trước cực máng", "channel pinched off before the drain") : T("kênh nối liền nguồn và máng", "channel joins source and drain"), 'text-anchor="middle"')}</svg>`;
  }
  CANH.mos_iv = {
    ts: [ts("vgs", "VGS", 1.7, 0, 3, "V", { buoc: 0.02 }), ts("vds", "VDS", 0.6, 0, 3, "V", { buoc: 0.02 }), WL()],
    veThem: (p) => matCat(p), mach: (p) => `N M1 4,4 k=${kWL(p)} vt=0.7\nV VGS 1,4 1,7 dc=${p.vgs}\nW 1,4 4,4\nGND 1,7\nGND 6,7\nW 6,6 6,7\nW 6,2 6,1 9,1 9,2\nV VDS 9,2 9,6 dc=${p.vds}\nW 9,6 9,7\nGND 9,7`,
    doThi(kq, p) { const ds = [...new Set([1.2, 1.7, 2.2, p.vgs])].filter((v, i) => i === 3 || abs(v - p.vgs) > 0.05).sort((a, b) => a - b).slice(-4), x = Array.from({ length: 121 }, (_, i) => i / 40); return [{ ten: T("Dòng máng theo VDS", "Drain current versus VDS"), x: { ten: "VDS", dv: "V" }, y: { dv: "A" }, duong: ds.map((g) => ({ ten: `VGS = ${mach.gon(g, "V")}`, x, y: x.map((v) => mach.mos({ k: kWL(p), vt: 0.7 }, false, v, g, 0, 0).id) })), diem: [{ x: p.vds, y: kq.dong("M1"), mau: ds.indexOf(p.vgs) }] }]; },
    soSanh: (kq, p) => { const o = p.vgs - 0.7, k = kWL(p), i = o <= 0 ? 0 : p.vds < o ? k * (o * p.vds - p.vds ** 2 / 2) : k / 2 * o * o; return [["VGS − VTH", o, kq.mos("M1").vov, "V"], [o > 0 && p.vds < o ? "ID = μnCox(W/L)[(VGS − VTH)VDS − VDS²/2]" : "ID = ½μnCox(W/L)(VGS − VTH)²", i, kq.dong("M1"), "A"]]; },
    bao: (kq) => T("Vùng làm việc: ", "Operating region: ") + VUNG[kq.mos("M1").vung],
  };
  CANH.mos_bac2 = {
    ts: [ts("vds", "VDS", 2, 0, 3, "V", { buoc: 0.05 }), ts("la", "λ", 0.1, 0, 0.3, "1/V", { buoc: 0.01 }), ts("vsb", "VSB", 0, 0, 3, "V", { buoc: 0.05 }), ts("ga", "γ", 0.4, 0, 0.6, "V½", { buoc: 0.02 })],
    mach: (p) => `N M1 4,4 k=1m vt=0.6 la=${p.la} ga=${p.ga} phi=0.7 b\nV VG 1,4 1,8 dc=${1.6 + p.vsb}\nW 1,4 4,4\nGND 1,8\nW 6,6 6,7\nV VSB 6,7 6,10 dc=${p.vsb}\nGND 6,10\nW 6,2 6,1 10,1 10,3\nV VD 10,3 10,7 dc=${p.vds + p.vsb}\nGND 10,7`,
    doThi(kq, p) { const x = Array.from({ length: 121 }, (_, i) => i / 40), d = { k: 1e-3, vt: 0.6, phi: 0.7 }, f = (la, sb) => x.map((v) => mach.mos({ ...d, la, ga: p.ga }, false, v + sb, 1.6 + sb, sb, 0).id); const s = x; return [{ ten: T("ID theo VDS với VGS = 1,6 V", "ID versus VDS at VGS = 1.6 V"), x: { ten: "VDS", dv: "V" }, y: { dv: "A" }, duong: [{ ten: T("λ, VSB đang chọn", "chosen λ, VSB"), x, y: f(p.la, p.vsb) }, { ten: "λ = 0, VSB = 0", x, y: f(0, 0), dut: 1 }], diem: [{ x: p.vds, y: kq.dong("M1") }] }, { ten: T("Điện áp ngưỡng theo VSB", "Threshold voltage versus VSB"), cao: 170, x: { ten: "VSB", dv: "V" }, y: { dv: "V" }, duong: [{ x: s, y: s.map((v) => 0.6 + p.ga * (sqrt(0.7 + v) - sqrt(0.7))), mau: 2 }], diem: [{ x: p.vsb, y: kq.mos("M1").vth, mau: 2 }] }]; },
    soSanh: (kq, p) => { const vt = 0.6 + p.ga * (sqrt(0.7 + p.vsb) - sqrt(0.7)), i = 5e-4 * (1.6 - vt) ** 2, q = kq.mos("M1"); return [["VTH = VTH0 + γ(√(2ΦF + VSB) − √(2ΦF))", vt, q.vth, "V"], ...(p.vds >= 1.6 - vt ? [["ID = ½k(VGS − VTH)²(1 + λVDS)", i * (1 + p.la * p.vds), kq.dong("M1"), "A"], ["ro ≈ 1/(λID)", p.la ? 1 / (p.la * i) : "∞", q.gds ? 1 / q.gds : "∞", "Ω"]] : [])]; },
  };
  CANH.mos_gm = {
    ts: [ts("vb", T("VGS tĩnh", "Bias VGS"), 1.2, 0.8, 2, "V", { buoc: 0.02 }), ts("a", T("Biên độ vgs", "vgs amplitude"), 0.02, 0.005, 0.5, "V", LOG), WL(20)],
    mach: (p) => `N M1 4,4 k=${kWL(p)} vt=0.7\nV vgs 1,4 1,7 dc=${p.vb} sin=${p.a} f=1k\nW 1,4 4,4\nGND 1,7\nW 6,6 6,7\nGND 6,7\nW 6,2 6,1 9,1 9,2\nV VDD 9,2 9,6 dc=3\nGND 9,6`, quaDo: () => sin2(1e3),
    doThi: (kq, p) => { const k = kWL(p), o = p.vb - 0.7, x = Array.from({ length: 100 }, (_, i) => 0.5 + i * 0.02); return [theoT(kq, T("Dòng máng: thật và tuyến tính hoá", "Drain current: actual and linearised"), [[T("ID thật", "actual ID"), kq.dong("M1")], ["ID0 + gm·vgs", kq.t.map((t) => k / 2 * o * o + k * o * p.a * Math.sin(2e3 * PI * t))]], "A"), { ten: T("gm là độ dốc của đường ID–VGS", "gm is the slope of the ID–VGS curve"), cao: 190, x: { ten: "VGS", dv: "V" }, y: { dv: "A", mien: [0, k / 2 * 1.8 ** 2 / 1.5] }, duong: [{ ten: "ID", x, y: x.map((v) => k / 2 * max(0, v - 0.7) ** 2) }, { ten: T("tiếp tuyến", "tangent"), x: [p.vb - 0.35, p.vb + 0.35], y: [-1, 1].map((s) => k / 2 * o * o + s * k * o * 0.35), dut: 1 }], diem: [{ x: p.vb, y: k / 2 * o * o }] }]; },
    soSanh: (kq, p) => { const k = kWL(p), o = p.vb - 0.7, i = k / 2 * o * o, m = kq.dong("M1"); return [["gm = μnCox(W/L)(VGS − VTH)", k * o, dinh(m) / 2 / p.a, "S"], ["gm = √(2μnCox(W/L)·ID)", sqrt(2 * k * i), "–", "S"], ["gm = 2ID/(VGS − VTH)", 2 * i / o, "–", "S"]]; },
    bao: (kq, p) => (p.a > 0.2 * (p.vb - 0.7) ? T("Tín hiệu không còn nhỏ so với VGS − VTH: dòng ra bị méo.", "The signal is no longer small compared with VGS − VTH: the current is distorted.") : ""),
  };
  const tangCS = (p, them = "") => `CC VDD 7,0 V=3\nR RD 7,0 7,4 R=${p.RD}\nN M1 5,6 k=${kWL(p)} vt=0.7 la=${p.la ?? 0}\n${p.RS ? `R RS 7,8 7,12 R=${p.RS}\nGND 7,12` : "GND 7,8"}\nV Vin 2,6 2,9 dc=${p.vb} sin=${p.a ?? 0} f=1k ac=1\nW 2,6 5,6\nGND 2,9\nW 7,4 10,4\nNUT ra 10,4${them}`;
  const veTruyen = (C, kq, p, k = "vb", x = "Vin", a = 0.4, b = 2.4) => { const q = quet(C, { ...p, a: 0 }, k, a, b, 81), v = Array.isArray(kq.t) && kq.t.length > 1 ? kq.v("ra")[0] : kq.v("ra"); return { ten: T("Vout theo Vin (một chiều)", "Vout versus Vin (dc)"), x: { ten: x, dv: "V" }, y: { dv: "V" }, duong: [{ x: q.x, y: q.d.map((d) => d.v("ra")) }], diem: [{ x: p[k], y: typeof v === "function" ? v() : v }] }; };
  CANH.mos_cs = {
    ts: [ts("vb", T("Vin tĩnh", "Bias Vin"), 1.05, 0.5, 2, "V", { buoc: 0.01 }), ts("a", T("Biên độ vào", "Input amplitude"), 0.02, 0.001, 0.2, "V", LOG), ts("RD", "RD", 1e4, 1e3, 5e4, "Ω", LOG), WL(40), ts("la", "λ", 0.1, 0, 0.3, "1/V", { buoc: 0.01 })],
    mach: tangCS, quaDo: () => sin2(1e3),
    doThi(kq, p) { return [theoT(kq, T("Tín hiệu ra", "Output signal"), [["Vout", "ra"]]), veTruyen(this, kq, p)]; },
    soSanh: (kq, p, m) => { const q = mach.may(mach.doc(CANH.mos_cs.mach({ ...p, a: 0 }))), d = q.tinh(), M = d.mos("M1"); if (M.vung !== "bao_hoa") return [[T("Vùng làm việc", "Region"), T("cần bão hoà", "saturation needed"), VUNG[M.vung], ""]]; const g = q.xoayChieu([1e3]).phuc("ra")[0][0], ro = M.gds ? 1 / M.gds : 1e15; return [["gm", kWL(p) * M.vov * (1 + p.la * M.vds), M.gm, "S"], ["Av = −gm(RD ∥ ro)", -M.gm * ss(p.RD, ro), g, "V/V"], [T("Mép vùng bão hoà: Vout = Vin − VTH", "Edge of saturation: Vout = Vin − VTH"), p.vb - 0.7, T("Vout đang là ", "Vout is now ") + mach.gon(d.v("ra"), "V"), "V"]]; },
    bao: (kq, p) => { const ra = kq.v("ra"); return min(...ra.map((v, i) => v - (p.vb + p.a * Math.sin(2e3 * PI * kq.t[i]) - 0.7))) < 0 ? T("Transistor rơi vào vùng tuyến tính trong một phần chu kỳ: độ lợi sụt, sóng méo.", "The transistor enters triode during part of the cycle: gain drops and the wave distorts.") : T("Transistor bão hoà trong cả chu kỳ.", "The transistor stays saturated through the whole cycle."); },
  };
  CANH.mos_rs = {
    ts: [ts("vb", T("Vin tĩnh", "Bias Vin"), 1.3, 0.8, 2, "V", { buoc: 0.01 }), ts("a", T("Biên độ vào", "Input amplitude"), 0.1, 0.01, 0.4, "V", LOG), ts("RS", "RS", 1e3, 100, 1e4, "Ω", LOG), ts("RD", "RD", 5e3, 1e3, 2e4, "Ω", LOG), WL(40)],
    mach: tangCS, quaDo: () => sin2(1e3),
    doThi(kq, p) { const q = quet(this, { ...p, a: 0 }, "vb", 0.5, 2.4, 61), q0 = quet(this, { ...p, a: 0, RS: 1e-3 }, "vb", 0.5, 2.4, 61); return [theoT(kq, T("Tín hiệu ra", "Output signal"), [["Vout", "ra"]]), { ten: T("Dòng máng theo Vin", "Drain current versus Vin"), x: { ten: "Vin", dv: "V" }, y: { dv: "A" }, duong: [{ ten: T("có RS", "with RS"), x: q.x, y: q.d.map((d) => d.dong("M1")) }, { ten: "RS = 0", x: q0.x, y: q0.d.map((d) => d.dong("M1")), dut: 1 }] }]; },
    soSanh: (kq, p) => { const q = mach.may(mach.doc(tangCS({ ...p, a: 0 }))), M = q.tinh().mos("M1"); if (M.vung !== "bao_hoa") return [[T("Vùng làm việc", "Region"), T("cần bão hoà", "saturation needed"), VUNG[M.vung], ""]]; return [["Av = −gmRD/(1 + gmRS)", -M.gm * p.RD / (1 + M.gm * p.RS), q.xoayChieu([1e3]).phuc("ra")[0][0], "V/V"], [T("Giới hạn khi gmRS lớn: −RD/RS", "Limit for large gmRS: −RD/RS"), -p.RD / p.RS, "–", "V/V"], ["gmRS", M.gm * p.RS, "–", ""]]; },
  };
  CANH.mos_sf = {
    ts: [ts("vb", T("Vin tĩnh", "Bias Vin"), 2, 1, 3, "V", { buoc: 0.02 }), ts("RS", "RS", 1e4, 500, 1e5, "Ω", LOG), WL(40), ts("ga", "γ", 0.4, 0, 0.6, "V½", { buoc: 0.02 })],
    mach: (p) => `CC VDD 7,1 V=3\nN M1 5,3 k=${kWL(p)} vt=0.7 ga=${p.ga} b\nV Vin 2,3 2,7 dc=${p.vb} sin=${p.a ?? 0.2} f=1k ac=1\nW 2,3 5,3\nGND 2,7\nW 7,5 7,6\nR RS 7,6 7,10 R=${p.RS}\nGND 7,10\nW 7,5 10,5\nNUT ra 10,5`, quaDo: () => sin2(1e3),
    doThi(kq, p) { const q = quet(this, { ...p, a: 0 }, "vb", 0, 3, 61); return [theoT(kq, T("Đầu ra bám đầu vào, thấp hơn một VGS", "The output tracks the input, one VGS lower"), [["Vin", kq.t.map((t) => p.vb + 0.2 * Math.sin(2e3 * PI * t))], ["Vout", "ra"]]), { ten: T("Vout theo Vin (một chiều)", "Vout versus Vin (dc)"), cao: 180, x: { ten: "Vin", dv: "V" }, y: { dv: "V" }, duong: [{ ten: "Vout", x: q.x, y: q.d.map((d) => d.v("ra")), mau: 1 }, { ten: "Vout = Vin", x: [0, 3], y: [0, 3], dut: 1, mau: 0 }] }]; },
    soSanh: (kq, p) => { const q = mach.may(mach.doc(CANH.mos_sf.mach({ ...p, a: 0 }))), d = q.tinh(), M = d.mos("M1"); return [["gmb = γ·gm/(2√(2ΦF + VSB))", p.ga * M.gm / (2 * sqrt(0.7 + d.v("ra"))), M.gmb, "S"], ["Av = gmRS/(1 + (gm + gmb)RS)", M.gm * p.RS / (1 + (M.gm + M.gmb) * p.RS), q.xoayChieu([1e3]).phuc("ra")[0][0], "V/V"], [T("Rout (nhìn vào cực nguồn) = 1/(gm + gmb)", "Rout (into the source) = 1/(gm + gmb)"), 1 / (M.gm + M.gmb), "–", "Ω"]]; },
  };
  CANH.mos_cg = {
    ts: [ts("vb", "Vb", 1.5, 1, 2.5, "V", { buoc: 0.02 }), ts("RD", "RD", 5e3, 1e3, 2e4, "Ω", LOG), ts("I", "I1", 2e-4, 5e-5, 5e-4, "A", { buoc: 1e-5 }), WL(40)],
    mach: (p) => `CC VDD 7,0 V=3\nR RD 7,0 7,4 R=${p.RD}\nN M1 5,6 k=${kWL(p)} vt=0.7 ga=0.4 b\nV Vb 2,6 2,9 dc=${p.vb}\nW 2,6 5,6\nGND 2,9\nW 7,8 7,10\nI I1 7,10 7,14 dc=${p.I}\nGND 7,14\nI iin 12,14 12,10 sin=${p.a ?? 1e-5} f=1k ac=1 nhan=i_vào\nW 12,10 7,10\nGND 12,14\nNUT vX 7,9\nW 7,4 10,4\nNUT ra 10,4`.replace("i_vào", T("i_vào", "i_in")), quaDo: () => sin2(1e3),
    doThi: (kq) => [theoT(kq, T("Điện áp ở cực nguồn (vào) và cực máng (ra), phần xoay chiều", "Source (input) and drain (output) voltages, ac part"), [["vX", kq.v("vX").map((v) => v - kq.v("vX")[0])], ["Vout", kq.v("ra").map((v) => v - kq.v("ra")[0])]])],
    soSanh: (kq, p) => { const q = mach.may(mach.doc(CANH.mos_cg.mach({ ...p, a: 0 }))), M = q.tinh().mos("M1"), x = q.xoayChieu([1e3]); if (M.vung !== "bao_hoa") return [[T("Vùng làm việc", "Region"), T("cần bão hoà", "saturation needed"), VUNG[M.vung], ""]]; const v = x.phuc("vX")[0][0], o = x.phuc("ra")[0][0]; return [[T("Điện trở vào 1/(gm + gmb)", "Input resistance 1/(gm + gmb)"), 1 / (M.gm + M.gmb), v, "Ω"], ["Vout/vX = (gm + gmb)RD", (M.gm + M.gmb) * p.RD, o / v, "V/V"], [T("Vout/i vào = RD", "Vout/iin = RD"), p.RD, o, "Ω"]]; },
  };
  CANH.mos_cascode = {
    ts: [ts("vx", "Vout", 2, 0, 3, "V", { buoc: 0.02 }), ts("vb", "Vb", 1.5, 1, 2, "V", { buoc: 0.02 }), ts("la", "λ", 0.1, 0.02, 0.3, "1/V", { buoc: 0.01 })],
    mach: (p) => `N M1 4,8 k=2m vt=0.7 la=${p.la}\nN M2 4,4 k=2m vt=0.7 la=${p.la}\nV Vin 1,8 1,11 dc=1\nW 1,8 4,8\nGND 1,11\nV Vb -1,4 -1,8 dc=${p.vb}\nW -1,4 4,4\nGND -1,8\nW 6,6 6,6\nGND 6,10\nNUT X 6,6\nW 6,2 6,1 11,1 11,3\nV Vout 11,3 11,7 dc=${p.vx}\nGND 11,7
N M3 14,6 k=2m vt=0.7 la=${p.la}\nW 14,6 13,6 13,8 14,8\nV Vin 14,8 14,11 dc=1\nGND 14,11\nGND 16,8\nW 16,4 16,3 19,3 19,4\nV Vout 19,4 19,8 dc=${p.vx}\nGND 19,8`.replace("W 6,6 6,6\n", ""),
    doThi(kq, p) { const q = quet(this, p, "vx", 0, 3, 101); return [{ ten: T("Dòng ra theo Vout", "Output current versus Vout"), x: { ten: "Vout", dv: "V" }, y: { dv: "A" }, duong: [{ ten: T("cascode (M1 + M2)", "cascode (M1 + M2)"), x: q.x, y: q.d.map((d) => d.dong("M2")) }, { ten: T("một transistor (M3)", "single transistor (M3)"), x: q.x, y: q.d.map((d) => d.dong("M3")) }], diem: [{ x: p.vx, y: kq.dong("M2") }] }]; },
    soSanh: (kq, p, m) => { const [M1, M2, M3] = ["M1", "M2", "M3"].map(kq.mos); if (M1.vung !== "bao_hoa" || M2.vung !== "bao_hoa") return [[T("Cần cả hai transistor bão hoà", "Both transistors must be saturated"), "Vout ≥ Vb − VTH = " + mach.gon(p.vb - 0.7, "V"), `M1: ${VUNG[M1.vung]}, M2: ${VUNG[M2.vung]}`, ""]]; const r1 = 1 / M1.gds, r2 = 1 / M2.gds, q = (v) => mach.may(mach.doc(CANH.mos_cascode.mach({ ...p, vx: v }))).tinh(), a = q(p.vx + 0.01), b = q(p.vx - 0.01); return [["Rout = [1 + gm2·ro2]ro1 + ro2", (1 + M2.gm * r2) * r1 + r2, 0.02 / (a.dong("M2") - b.dong("M2")), "Ω"], [T("Một transistor: ro", "Single transistor: ro"), 1 / M3.gds, 0.02 / (a.dong("M3") - b.dong("M3")), "Ω"], [T("Vout nhỏ nhất", "Minimum Vout"), p.vb - 0.7, "–", "V"]]; },
  };
  CANH.mos_vi_sai = {
    ts: [ts("vd", "ΔVin", 0.1, -1, 1, "V", { buoc: 0.01 }), ts("I", "ISS", 2e-4, 5e-5, 1e-3, "A", LOG), WL(20), ts("RD", "RD", 5e3, 1e3, 1e4, "Ω", LOG)],
    mach: (p) => `CC VDD 5,0 V=3\nW 5,0 13,0\nR RD 5,0 5,4 R=${p.RD} t\nR RD 13,0 13,4 R=${p.RD}\nN M1 3,6 k=${kWL(p)} vt=0.7\nN M2 15,6 k=${kWL(p)} vt=0.7 trai\nW 5,8 5,9 13,9 13,8\nI ISS 9,9 9,13 dc=${p.I}\nGND 9,13\nV Vin1 0,6 0,10 dc=${2 + p.vd / 2}\nW 0,6 3,6\nGND 0,10\nV Vin2 18,6 18,10 dc=${2 - p.vd / 2}\nW 18,6 15,6\nGND 18,10\nNUT X 5,4\nNUT Y 13,4 t\nNUT P 9,9 g`,
    doThi(kq, p) { const q = quet(this, p, "vd", -1, 1, 101); return [{ ten: T("Chia dòng ISS giữa hai nhánh", "How ISS splits between the branches"), x: { ten: "Vin1 − Vin2", dv: "V" }, y: { dv: "A" }, duong: [{ ten: "ID1", x: q.x, y: q.d.map((d) => d.dong("M1")) }, { ten: "ID2", x: q.x, y: q.d.map((d) => d.dong("M2")) }], diem: [{ x: p.vd, y: kq.dong("M1") }, { x: p.vd, y: kq.dong("M2"), mau: 1 }] }]; },
    soSanh: (kq, p) => { const k = kWL(p), v1 = sqrt(2 * p.I / k), v = p.vd, d = abs(v) >= v1 ? Math.sign(v) * p.I : k / 2 * v * sqrt(max(0, 4 * p.I / k - v * v)), q = (x) => { const r = mach.may(mach.doc(CANH.mos_vi_sai.mach({ ...p, vd: x }))).tinh(); return r.v("X") - r.v("Y"); }; return [["ID1 − ID2", d, kq.dong("M1") - kq.dong("M2"), "A"], [T("ΔVin làm một nhánh tắt: √(2ISS/k)", "ΔVin that turns one side off: √(2ISS/k)"), v1, "–", "V"], [T("Độ lợi vi sai |Av| = √(k·ISS)·RD", "Differential gain |Av| = √(k·ISS)·RD"), sqrt(k * p.I) * p.RD, abs(q(1e-3) - q(-1e-3)) / 2e-3, "V/V"]]; },
  };
  CANH.mos_guong = {
    ts: [ts("I", "IREF", 1e-4, 2e-5, 5e-4, "A", LOG), ts("n", "(W/L)2 / (W/L)1", 2, 0.5, 5, "", { buoc: 0.5 }), ts("vo", "Vout", 1.5, 0, 3, "V", { buoc: 0.02 }), ts("la", "λ", 0.1, 0, 0.3, "1/V", { buoc: 0.01 })],
    mach: (p) => `CC VDD 4,0 V=3\nI IREF 4,0 4,4 dc=${p.I} t\nN M1 6,6 k=1m vt=0.7 la=${p.la} trai\nGND 4,8\nW 4,4 6,4 6,6 8,6\nN M2 8,6 k=${p.n * 1e-3} vt=0.7 la=${p.la}\nGND 10,8\nW 10,4 10,3 14,3 14,4\nV Vout 14,4 14,8 dc=${p.vo}\nGND 14,8\nNUT X 6,4 g`,
    doThi(kq, p) { const q = quet(this, p, "vo", 0, 3, 101); return [{ ten: T("Dòng ra theo Vout", "Output current versus Vout"), x: { ten: "Vout", dv: "V" }, y: { dv: "A" }, duong: [{ ten: "Iout", x: q.x, y: q.d.map((d) => d.dong("M2")) }, { ten: T("lý tưởng", "ideal"), x: [0, 3], y: [p.n * p.I, p.n * p.I], dut: 1 }], diem: [{ x: p.vo, y: kq.dong("M2") }] }]; },
    soSanh: (kq, p) => { const x = kq.v("X"); return [[T("Iout = IREF·(W/L)2/(W/L)1 (bỏ qua λ)", "Iout = IREF·(W/L)2/(W/L)1 (ignoring λ)"), p.n * p.I, kq.dong("M2"), "A"], [T("Tính cả λ: nhân (1 + λVDS2)/(1 + λVDS1)", "With λ: times (1 + λVDS2)/(1 + λVDS1)"), p.vo >= x - 0.7 ? p.n * p.I * (1 + p.la * p.vo) / (1 + p.la * x) : T("M2 không bão hoà", "M2 not saturated"), kq.dong("M2"), "A"], [T("Vout nhỏ nhất = VGS − VTH", "Minimum Vout = VGS − VTH"), sqrt(2 * p.I / 1e-3 / (1 + p.la * x)), x - 0.7, "V"]]; },
  };
  CANH.mos_miller = {
    ts: [ts("RS", "RS", 5e4, 1e3, 1e5, "Ω", LOG), ts("RD", "RD", 1e4, 1e3, 1.5e4, "Ω", LOG), ts("cgd", "CGD", 2e-14, 1e-15, 2e-13, "F", LOG), ts("cgs", "CGS", 1e-13, 1e-14, 5e-13, "F", LOG)],
    mach: (p) => `CC VDD 11,0 V=3\nR RD 11,0 11,4 R=${p.RD}\nN M1 9,6 k=2m vt=0.7\nGND 11,8\nV Vin 0,6 0,10 dc=1 ac=1 sin=${p.a ?? 0} f=1M\nGND 0,10\nR RS 0,6 4,6 R=${p.RS}\nW 4,6 9,6\nC CGS 5,6 5,10 C=${p.cgs}\nGND 5,10\nW 7,6 7,4\nC CGD 7,4 11,4 C=${p.cgd}\nW 11,4 14,4 14,5\nC CDB 14,5 14,9 C=20f\nGND 14,9\nW 14,4 16,4\nNUT ra 16,4\nNUT X 7,6 d`,
    doThi: (kq, p, m) => { const fs = mach.dayLog(1e4, 1e11, 120), A = 6e-4 * p.RD, wi = 1 / (p.RS * (p.cgs + (1 + A) * p.cgd)) / 2 / PI, wo = 1 / (p.RD * (p.cgd + 2e-14)) / 2 / PI; return [bode(m, "ra", fs, T("Độ lợi theo tần số", "Gain versus frequency"), [{ ten: T("ước lượng Miller (hai cực)", "Miller estimate (two poles)"), x: fs, y: fs.map((f) => db(A) - 10 * log10(1 + (f / wi) ** 2) - 10 * log10(1 + (f / wo) ** 2)), dut: 1 }])]; },
    soSanh: (kq, p, m) => { const A = 6e-4 * p.RD, ci = p.cgs + (1 + A) * p.cgd; return [["|Av| = gmRD", A, 10 ** (m.xoayChieu([10]).db("ra")[0] / 20), "V/V"], [T("Điện dung vào CGS + (1 + gmRD)CGD", "Input capacitance CGS + (1 + gmRD)CGD"), ci, "–", "F"], [T("Cực vào 1/(2πRS·Cin); mô phỏng: điểm −3 dB", "Input pole 1/(2πRS·Cin); simulated: −3 dB point"), 1 / (2 * PI * p.RS * ci), f3(m, "ra", 10, 1e12), "Hz"]]; },
    bao: () => T("Ước lượng Miller đúng khi cực vào thấp hơn cực ra nhiều. Tăng RS để thấy hai đường khít nhau, giảm RS để thấy chúng tách ra.", "The Miller estimate holds when the input pole is well below the output pole. Raise RS to see the curves agree, lower it to see them part."),
  };
  const kB = 1.38e-23;
  CANH.mos_nhieu = {
    ts: [ts("R", "R", 1e3, 50, 1e6, "Ω", LOG), ts("C", "C", 1e-12, 1e-14, 1e-9, "F", LOG), ts("T", T("Nhiệt độ", "Temperature"), 300, 100, 500, "K", { buoc: 5 })],
    mach: (p) => `V Vn 0,2 0,6 dc=0 sin=0 nhan=4kTR\nW 0,2 0,1 2,1\nR R 2,1 6,1 R=${p.R}\nW 6,1 8,1 8,2\nC C 8,2 8,6 C=${p.C}\nW 0,6 8,6\nGND 4,6\nW 8,1 10,1\nNUT ra 10,1 an`,
    mau(p) { // tiến trình Gauss lọc qua RC: nghiệm chính xác giữa hai mẫu cách nhau RC/10
      let s = 12345; const u = () => ((s = (s * 48271) % 2147483647) / 2147483647), g = () => sqrt(-2 * log(u())) * Math.cos(2 * PI * u()), a = Math.exp(-0.1), sg = sqrt(kB * p.T / p.C), y = []; let v = 0;
      for (let i = 0; i < 60000; i++) y.push((v = a * v + sg * sqrt(1 - a * a) * g()));
      return y;
    },
    doThi(kq, p) { const y = this.mau(p).slice(0, 700), x = y.map((_, i) => i * p.R * p.C / 10), fs = mach.dayLog(1 / (p.R * p.C) / 1e3, 1 / (p.R * p.C) * 10, 80); return [{ ten: T("Điện áp nhiễu trên tụ (một mẫu ngẫu nhiên)", "Noise voltage on the capacitor (one random sample)"), x: thoiGian, y: { dv: "V" }, duong: [{ x, y }] }, { ten: T("Mật độ phổ ở đầu ra", "Output spectral density"), cao: 180, x: tanSo, y: { dv: "V/√Hz" }, duong: [{ x: fs, y: fs.map((f) => sqrt(4 * kB * p.T * p.R / (1 + (2 * PI * p.R * p.C * f) ** 2))), mau: 1 }] }]; },
    soSanh(kq, p) { const y = this.mau(p); return [["√(4kTR)", sqrt(4 * kB * p.T * p.R), "–", "V/√Hz"], [T("Nhiễu tổng √(kT/C)", "Total noise √(kT/C)"), sqrt(kB * p.T / p.C), sqrt(y.reduce((a, v) => a + v * v, 0) / y.length), "V"]]; },
    bao: () => T("Đổi R: mức phổ đổi nhưng nhiễu tổng giữ nguyên, vì băng thông co lại đúng bằng phần tăng thêm.", "Change R: the spectral level moves but the total noise does not, because the bandwidth shrinks by exactly the same factor."),
  };
  CANH.mos_ota = {
    ts: [ts("I", "ISS", 1e-4, 2e-5, 5e-4, "A", LOG), ts("cl", "CL", 5e-12, 1e-12, 2e-11, "F", LOG), ts("b", T("Bước vào", "Input step"), 1, 0.02, 1.2, "V", LOG)],
    mach: (p) => `CC VDD 5,0 V=3\nW 5,0 13,0\nP M3 7,2 k=1m vt=0.8 la=0.1 trai\nP M4 11,2 k=1m vt=0.8 la=0.1\nW 7,2 11,2\nW 9,2 9,4 5,4\nN M1 3,6 k=2m vt=0.7 la=0.1\nN M2 15,6 k=2m vt=0.7 la=0.1 trai\nW 5,8 5,9 13,9 13,8\nI ISS 9,9 9,13 dc=${p.I}\nGND 9,13\nV Vin 0,6 0,10 dau=1.2 buoc=${1.2 + p.b} dc=1.2 luc=0\nW 0,6 3,6\nGND 0,10\nW 13,4 19,4\nW 15,6 17,6 17,4\nC CL 18,5 18,9 C=${p.cl}\nW 18,4 18,5\nGND 18,9\nNUT ra 19,4`,
    quaDo: (p) => { const t = p.b * p.cl / p.I + 8 * p.cl / sqrt(2e-3 * p.I); return [2 * t, 1200, { ghi: 2 }]; },
    doThi: (kq, p) => [theoT(kq, T("Đầu ra của mạch lặp khi đầu vào nhảy bậc", "Follower output after an input step"), [["Vin", kq.t.map((t) => (t > 0 ? 1.2 + p.b : 1.2))], ["Vout", "ra"]]), theoT(kq, T("Dòng qua hai nhánh", "Current in the two branches"), [["ID1", kq.dong("M1")], ["ID2", kq.dong("M2")]], "A")],
    soSanh: (kq, p) => { const ra = kq.v("ra"), h = kq.t[1] - kq.t[0], sr = max(...ra.slice(1).map((v, i) => (v - ra[i]) / h)), g = sqrt(2e-3 * p.I), ro = 1 / (0.1 * p.I / 2); return [[T("SR = ISS/CL (bỏ qua λ)", "SR = ISS/CL (ignoring λ)"), p.I / p.cl, sr, "V/s"], [T("Độ lợi vòng hở gm(ro2 ∥ ro4)", "Open-loop gain gm(ro2 ∥ ro4)"), g * ro / 2, "–", "V/V"], [T("Bước lớn hơn mức này thì trượt: √(2ISS/k)", "Steps larger than this slew: √(2ISS/k)"), sqrt(2 * p.I / 2e-3), "–", "V"]]; },
    bao: (kq, p) => (p.b > sqrt(2 * p.I / 2e-3) ? T("M2 tắt hẳn, toàn bộ ISS nạp CL: đầu ra đi lên theo đường thẳng.", "M2 is fully off and all of ISS charges CL: the output rises in a straight line.") : T("Bước nhỏ: cả hai nhánh còn dẫn, đầu ra tiến tới đích theo hàm mũ.", "Small step: both sides still conduct and the output settles exponentially.")),
  };
  const haiTang = (p, vao, cp, cn) => `V Vin 0,3 0,7 ${vao}\nGND 0,7\nNUT vi 0,3 g an\nG G1 6,8 6,4 gm=1m cp=${cp} cn=${cn} nhan=gm1·vd t\nGND 6,8\nW 6,4 6,3 9,3\nR R1 9,4 9,8 R=200k\nW 9,3 9,4\nGND 9,8\nC C1 13,4 13,8 C=0.2p\nW 9,3 13,3 13,4\nGND 13,8\nNUT E 9,3 g an\nW 13,3 14,3\nC CC 14,3 21,3 C=${p.cc}\nG G2 21,4 21,8 gm=2m cp=E nhan=gm2·vE t\nW 21,3 21,4\nGND 21,8\nR R2 24,4 24,8 R=50k\nW 21,3 24,3 24,4\nGND 24,8\nC CL 28,4 28,8 C=${p.cl}\nW 24,3 28,3 28,4\nGND 28,8\nW 28,3 30,3\nNUT ra 30,3`;
  const PM = (m) => { const fs = mach.dayLog(1e3, 1e11, 1600), x = m.xoayChieu(fs), a = x.db("ra"), g = x.pha("ra"), i = a.findIndex((v) => v < 0); return { fs, a, g, i, pm: 180 + g[i] - (Math.round(g[0] / 360) * 360) }; };
  CANH.mos_on_dinh = {
    ts: [ts("cc", "CC", 1e-13, 1e-14, 1e-11, "F", LOG), ts("cl", "CL", 2e-12, 5e-13, 1e-11, "F", LOG)],
    // tầng 2 đảo pha nên đầu vào vòng kín lấy vi sai (vi − ra) với dấu cho hồi tiếp âm
    mach: (p) => haiTang(p, "buoc=1 ac=1", "ra", "vi"),
    quaDo: (p) => { const wu = 1e-3 / max(p.cc, 3e-14); return [max(60 / wu, 1.2e-7), 1600, { ghi: 2, tuKhong: true }]; },
    doThi: (kq, p) => { const q = PM(mach.may(mach.doc(haiTang(p, "ac=1", "vi", "vi").replace("cp=vi cn=vi", "cp=dat cn=vi").replace("GND 0,7", "GND 0,7\nNUT dat 0,7 an g d nhan=_")))); return [theoT(kq, T("Đáp ứng bước khi nối thành mạch lặp", "Step response as a unity-gain follower"), [["Vout", "ra"]]), { ten: T("Độ lợi vòng", "Loop gain"), cao: 190, x: tanSo, y: { dv: "dB", mien: [-60, 100] }, duong: [{ x: q.fs, y: q.a }], diem: [{ x: q.fs[q.i], y: 0, ten: "0 dB" }] }, { ten: T("Pha của độ lợi vòng", "Phase of the loop gain"), cao: 190, x: tanSo, y: { dv: "°", mien: [-270, 10] }, duong: [{ x: q.fs, y: q.g, mau: 1 }, { x: [1e3, 1e11], y: [-180, -180], dut: 1, mau: 2, ten: "−180°" }].map((d, i) => ({ ten: i ? "−180°" : T("pha", "phase"), ...d })), diem: [{ x: q.fs[q.i], y: q.g[q.i], ten: `PM = ${q.pm.toFixed(0)}°`, mau: 1 }] }]; },
    soSanh: (kq, p) => { const q = PM(mach.may(mach.doc(haiTang(p, "ac=1", "vi", "vi").replace("cp=vi cn=vi", "cp=dat cn=vi").replace("GND 0,7", "GND 0,7\nNUT dat 0,7 an g d nhan=_")))), ra = kq.v("ra"), rs = 2e5, rl = 5e4, ce = 2e-13, a = rs * ((1 + 2e-3 * rl) * p.cc + ce) + rl * (p.cc + p.cl), b = rs * rl * (p.cc * ce + p.cc * p.cl + ce * p.cl), f1 = 1 / a / 2 / PI, f2 = a / b / 2 / PI, A = 1e-3 * rs * 2e-3 * rl, k3 = q.a[0] - 3.01, i3 = q.a.findIndex((v) => v < k3); return [[T("Cực thứ nhất fp1", "First pole fp1"), f1, q.fs[i3], "Hz"], [T("Cực thứ hai fp2", "Second pole fp2"), f2, "–", "Hz"], [T("Độ lợi một chiều gm1R1·gm2R2", "Dc gain gm1R1·gm2R2"), db(A), q.a[0], "dB"], [T("Biên pha", "Phase margin"), T("cần ≥ 60° cho êm", "≥ 60° for a clean step"), q.pm, "°"], [T("Vọt lố của bước", "Step overshoot"), "–", max(0, (max(...ra) - 1) * 100), "%"]]; },
    bao: () => T("Tăng CC: cực thứ nhất lùi về gốc, cực thứ hai dạt ra xa, biên pha tăng, đáp ứng bớt rung nhưng chậm lại.", "Raise CC: the first pole moves in, the second moves out, phase margin grows, ringing fades and the response slows."),
  };
  CANH.mos_bandgap = {
    ts: [ts("T", T("Nhiệt độ", "Temperature"), 300, 233, 398, "K", { buoc: 1 }), ts("n", "n", 31, 2, 60, "", { buoc: 1 }), ts("tl", "R2/R3", 4, 1, 8, "", { buoc: 0.1 })],
    mach: (p) => `W 2,1 2,0 14,0 14,5\nR R1 2,1 2,5 R=${p.tl * 3e3} t\nR R2 7,1 7,5 R=${p.tl * 3e3} t\nW 7,0 7,1\nW 2,5 2,6 3.5,6 3.5,7.5 9,7.5 9,6\nW 2,6 2,11\nD Q1 2,11 2,14 is=5e-19 t\nGND 2,14\nW 7,5 7,6\nW 7,5 8,5 8,4 9,4\nR R3 7,8.5 7,11 R=3k\nW 7,6 7,7 6,7 6,8.2 7,8.2 7,8.5\nD Q2 7,11 7,14 is=5e-19 dt=${p.n}\nGND 7,14\nOA A1 9,5 vs=5 che=2\nW 13,5 16,5\nNUT ra 16,5\nNUT X 2,6 t\nNUT Y 7,5 t`,
    doThi(kq, p) { const q = quet(this, p, "T", 233, 398, 34), v = q.d.map((d) => d.v("ra")), be = q.d.map((d) => d.v("X")); return [{ ten: T("Điện áp ra theo nhiệt độ", "Output voltage versus temperature"), x: { ten: T("Nhiệt độ", "Temperature"), dv: "K" }, y: { dv: "V" }, duong: [{ x: q.x, y: v }], diem: [{ x: p.T, y: kq.v("ra") }] }, { ten: T("Hai thành phần: VBE giảm, phần PTAT tăng", "The two parts: VBE falls, the PTAT part rises"), cao: 190, x: { ten: T("Nhiệt độ", "Temperature"), dv: "K" }, y: { dv: "V" }, duong: [{ ten: "VBE1", x: q.x, y: be, mau: 1 }, { ten: "(R2/R3)·VT·ln n", x: q.x, y: v.map((a, i) => a - be[i]), mau: 2 }] }]; },
    soSanh: (kq, p) => { const VT = mach.NHIET * p.T; return [["ΔVBE = VT·ln n", VT * log(p.n), kq.dong("R3") * 3e3, "V"], ["Vout = VBE2 + VT·ln n·(1 + R2/R3)", kq.v("ra") - kq.dong("R2") * 3e3 * (1 + p.tl) + VT * log(p.n) * (1 + p.tl), kq.v("ra"), "V"], [T("(1 + R2/R3)·ln n, cần ≈ 17,2", "(1 + R2/R3)·ln n, should be ≈ 17.2"), (1 + p.tl) * log(p.n), "–", ""]]; },
  };

  // ==================== MẠCH SỐ THỰC TẾ ====================
  const quetLog = (C, p, k, a, b, n = 61) => { const x = mach.dayLog(a, b, n); return { x, d: x.map((v) => mach.may(mach.doc(C.mach({ ...p, [k]: v }))).tinh()) }; };
  const qua = (t, y, muc, tu = 0, len = null) => { // thời điểm y cắt mức, nội suy giữa hai mẫu; len: 1 chỉ lấy lúc đi lên, 0 đi xuống
    for (let i = 1; i < t.length; i++) if (t[i - 1] >= tu && (y[i - 1] - muc) * (y[i] - muc) <= 0 && y[i] !== y[i - 1] && (len === null || (y[i] > y[i - 1]) === !!len)) return t[i - 1] + (muc - y[i - 1]) / (y[i] - y[i - 1]) * (t[i] - t[i - 1]);
    return NaN;
  };
  CANH.ic_muc = {
    ts: [{ k: "m", ten: T("Đầu ra đang ở mức", "Output level"), v: 0, chon: [[0, T("thấp", "LOW")], [1, T("cao", "HIGH")]] }, ts("Rn", T("Điện trở dẫn NMOS", "NMOS on-resistance"), 100, 20, 500, "Ω", LOG), ts("Rp", T("Điện trở dẫn PMOS", "PMOS on-resistance"), 200, 20, 500, "Ω", LOG), ts("RL", T("Tải: R1 (R2 = 2R1)", "Load: R1 (R2 = 2R1)"), 1e3, 100, 1e5, "Ω", LOG)],
    mach: (p) => `CC VCC 6,0 V=5\nSW PMOS 6,0 6,3 ${p.m ? "dong=1" : ""}\nR Rp 6,3 6,6 R=${p.Rp}\nR Rn 6,6 6,9 R=${p.Rn}\nSW NMOS 6,9 6,12 ${p.m ? "" : "dong=1"}\nGND 6,12\nCC VCC 13,1 V=5\nR R1 13,1 13,6 R=${p.RL}\nR R2 13,6 13,11 R=${2 * p.RL}\nGND 13,11\nW 6,6 13,6\nNUT ra 10.8,6 g`,
    doThi(kq, p) { const a = quetLog(this, { ...p, m: 0 }, "RL", 100, 1e5), b = quetLog(this, { ...p, m: 1 }, "RL", 100, 1e5); return [{ ten: T("Mức cao và mức thấp khi tải nặng dần (R1 nhỏ dần)", "HIGH and LOW levels as the load gets heavier (smaller R1)"), x: { ten: "R1", dv: "Ω", log: true }, y: { dv: "V", mien: [0, 5.2] }, duong: [{ ten: "VOH", x: b.x, y: b.d.map((d) => d.v("ra")) }, { ten: "VOL", x: a.x, y: a.d.map((d) => d.v("ra")) }, { ten: "VIHmin", x: [100, 1e5], y: [3.5, 3.5], dut: 1 }, { ten: "VILmax", x: [100, 1e5], y: [1.5, 1.5], dut: 1 }], diem: [{ x: p.RL, y: kq.v("ra"), mau: p.m ? 0 : 1 }] }]; },
    soSanh: (kq, p) => { const Vt = 10 / 3, Rt = 2 * p.RL / 3, v = p.m ? 5 - (5 - Vt) * p.Rp / (p.Rp + Rt) : Vt * p.Rn / (p.Rn + Rt), ra = kq.v("ra"); return [[p.m ? "VOH = VCC − (VCC − VTh)·Rp/(Rp + RTh)" : "VOL = VTh·Rn/(Rn + RTh)", v, ra, "V"], [p.m ? T("Biên nhiễu mức cao VOH − VIHmin", "HIGH noise margin VOH − VIHmin") : T("Biên nhiễu mức thấp VILmax − VOL", "LOW noise margin VILmax − VOL"), p.m ? v - 3.5 : 1.5 - v, p.m ? ra - 3.5 : 1.5 - ra, "V"], [T("Dòng qua transistor đang dẫn", "Current in the conducting transistor"), p.m ? (5 - v) / p.Rp : v / p.Rn, abs(kq.dong(p.m ? "Rp" : "Rn")), "A"]]; },
    bao: (kq, p) => { const v = kq.v("ra"); return (p.m ? v >= 3.5 : v <= 1.5) ? T("Mức ra còn hợp lệ cho đầu vào CMOS kế tiếp.", "The level is still valid for the next CMOS input.") : T("Tải quá nặng: điện áp rơi vào vùng không xác định (1,5 V đến 3,5 V).", "Overloaded: the voltage falls in the undefined region (1.5 V to 3.5 V)."); },
  };
  CANH.ic_tai_tu = {
    ts: [ts("C", T("Tụ tải CL", "Load CL"), 1e-10, 2e-11, 3e-10, "F", LOG), ts("Rn", T("Điện trở dẫn NMOS", "NMOS on-resistance"), 100, 50, 400, "Ω", LOG), ts("Rp", T("Điện trở dẫn PMOS", "PMOS on-resistance"), 200, 50, 400, "Ω", LOG), ts("V", "VCC", 5, 1.2, 5, "V", { buoc: 0.1 }), ts("f", "f", 2e6, 1e6, 2e7, "Hz", LOG)],
    mach: (p) => `CC VCC 6,0 V=${p.V}\nSW PMOS 6,0 6,3 f=${p.f} ron=1\nR Rp 6,3 6,6 R=${p.Rp}\nR Rn 6,6 6,9 R=${p.Rn}\nSW NMOS 6,9 6,12 f=${p.f} pha=0.5 ron=1\nGND 6,12\nW 6,6 14,6 14,7\nC CL 14,7 14,11 C=${p.C}\nGND 14,11\nNUT ra 11,6 g`, quaDo: (p) => [2 / p.f, 6000, { bo: 1 / p.f }],
    doThi: (kq, p) => [theoT(kq, T("Điện áp trên tụ tải", "Voltage on the load capacitor"), [["Vout", "ra"]]), theoT(kq, T("Dòng lấy từ nguồn: chỉ có khi đầu ra đi lên", "Supply current: only while the output rises"), [["ICC", kq.dong("Rp"), 1]], "A")],
    soSanh: (kq, p) => { const v = kq.v("ra"), i = kq.dong("Rp"), day = 0.5 / p.f > 6 * max(p.Rn, p.Rp) * p.C, k = T("chưa tới mức ổn định", "never settles"), ln = log(0.7 / 0.3); return [[T("Thời gian xuống (70 % → 30 %) = 0,85·Rn·CL", "Fall time (70 % → 30 %) = 0.85·Rn·CL"), ln * (p.Rn + 1) * p.C, day ? qua(kq.t, v, 0.3 * p.V, 0.499 / p.f, 0) - qua(kq.t, v, 0.7 * p.V, 0.499 / p.f, 0) : k, "s"], [T("Thời gian lên = 0,85·Rp·CL", "Rise time = 0.85·Rp·CL"), ln * (p.Rp + 1) * p.C, day ? qua(kq.t, v, 0.7 * p.V, 0, 1) - qua(kq.t, v, 0.3 * p.V, 0, 1) : k, "s"], [T("Công suất P = CL·VCC²·f", "Power P = CL·VCC²·f"), p.C * p.V ** 2 * p.f, day ? p.V * i.slice(1).reduce((s, a) => s + a, 0) / (i.length - 1) : k, "W"]]; },
    bao: (kq, p) => (0.5 / p.f > 6 * max(p.Rn, p.Rp) * p.C ? T("Mỗi chu kỳ, điện tích CL·VCC đi từ nguồn xuống đất. Không có dòng nào khi đầu ra đứng yên.", "Each cycle moves a charge CL·VCC from the supply to ground. No current flows while the output is still.") : T("Tần số quá cao: tụ chưa nạp xong đã phải xả, mức ra không còn đủ.", "Too fast: the capacitor must discharge before it is fully charged, so the levels are not reached.")),
  };
  CANH.ic_ba_tt = {
    so: 1, mach: () => [0, 1, 2].map((i) => { const y = 5 * i; return `VAO D${i} 0,${y} v=${bat(i === 0)}\nVAO E${i} 0,${y + 2} v=${bat(i === 0)}\nTRI T${i} 5,${y}\nW 0,${y} 5,${y}\nW 0,${y + 2} 6,${y + 2} 6,${y + 1}\nW 7,${y} 11,${y}`; }).join("\n") + "\nW 11,0 11,10\nW 11,5 14,5\nDEN BUS 14,5",
    song: [["E0"], ["E1"], ["E2"], ["BUS"]],
    bang: (L) => ({ dau: [T("Cổng", "Driver"), "E", "D", T("Đưa ra bus", "Drives the bus with")], dong: [0, 1, 2].map((i) => ({ o: [`T${i}`, L.vao["E" + i], L.vao["D" + i], L.vao["E" + i] ? L.vao["D" + i] : T("Z (như không nối)", "Z (as if disconnected)")], nay: !!L.vao["E" + i] })) }),
    bao: (L) => { const n = [0, 1, 2].filter((i) => L.vao["E" + i]), v = new Set(n.map((i) => L.vao["D" + i])); return !n.length ? T("Không cổng nào được bật: bus thả nổi (Z). Cần điện trở kéo để có mức xác định.", "No driver is enabled: the bus floats (Z). A pull resistor is needed for a defined level.") : v.size > 1 ? T("Hai cổng đánh nhau: một cổng kéo lên VCC, cổng kia kéo xuống đất. Dòng lớn chạy thẳng qua cả hai.", "Two drivers fight: one pulls to VCC, the other to ground. A large current flows straight through both.") : n.length > 1 ? T("Hai cổng cùng bật nhưng may mắn cùng giá trị. Thiết kế đúng chỉ bật một cổng mỗi lúc.", "Two drivers are on and happen to agree. A correct design enables one at a time.") : T(`Bus đang mang D${n[0]} = ${L.vao["D" + n[0]]}.`, `The bus carries D${n[0]} = ${L.vao["D" + n[0]]}.`); },
  };
  CANH.ic_nho_truoc = {
    so: 1, ts: [ts("n", T("Số bit của bộ cộng (bảng dưới)", "Adder width (table below)"), 16, 4, 64, "", { buoc: 4 })],
    mach: () => `VAO A1 0,0 v=1\nVAO B1 0,2\nVAO A0 0,6 v=1\nVAO B0 0,8\nVAO C0 0,15 v=1\nW 0,0 5,0\nW 0,2 5,2\nAND G1 5,1\nW 2,0 2,-5 5,-5\nW 3,2 3,-3 5,-3\nOR P1 5,-4\nW 0,6 5,6\nW 0,8 5,8\nAND G0 5,7\nW 2,6 2,10 5,10\nW 3,8 3,12 5,12\nOR P0 5,11
W 8,-4 10,-4 10,2 12,2\nW 10,2 10,9 12,9\nW 8,7 9,7 9,4 12,4\nAND H1 12,3 an\nW 8,11 9,11 9,10 12,10\nW 0,15 11,15 11,11 12,11\nAND H2 12,10 n=3 an\nW 8,1 16,1 16,2 18,2\nW 15,3 18,3\nW 15,10 17,10 17,4 18,4\nOR H3 18,3 n=3 an\nW 21,3 23,3\nDEN C2 23,3\nNUT g1 8.6,1 an\nNUT p1 8.6,-4 an\nNUT g0 8.5,7 an\nNUT p0 8.5,11 an d`,
    song: [["C0"], ["g0"], ["p0"], ["g1"], ["p1"], ["C2"]],
    bang: (L, p) => ({ dau: [T("Cách nhớ", "Carry scheme"), T("Số lớp cổng cho tới bit nhớ cuối", "Gate levels to the last carry"), T("Ghi chú", "Note")], dong: [{ o: [T("Nối tiếp", "Ripple"), 2 * p.n, T("mỗi bộ cộng đủ thêm 2 lớp", "each full adder adds 2 levels")] }, { o: [T("Nhớ trước từng nhóm 4 bit", "Lookahead in 4-bit groups"), 1 + 2 * p.n / 4, T("1 lớp cho g, p; 2 lớp cho mỗi nhóm", "1 level for g, p; 2 levels per group")], nay: 1 }] }),
    bao: (L) => { const [a, b, c] = [2 * L.vao.A1 + L.vao.A0, 2 * L.vao.B1 + L.vao.B0, L.vao.C0]; return T(`${a} + ${b} + ${c} = ${a + b + c}, nên C2 = ${L.gt("C2")}. Dù bit nào sinh ra nhớ, C2 cũng chỉ đi qua ba lớp cổng.`, `${a} + ${b} + ${c} = ${a + b + c}, so C2 = ${L.gt("C2")}. Whichever bit creates the carry, C2 is only three gate levels away.`); },
  };
  CANH.ic_hamming = {
    so: 1, mach() {
      const dau = [0, 1, 1, 0, 0, 1, 1], nhom = [[1, 3, 5, 7], [2, 3, 6, 7], [4, 5, 6, 7]], cuoi = Array(8).fill(0); let cot = 1.2, ra = "";
      nhom.forEach((g, j) => { g.forEach((b, i) => { const y = 6 * j + [-1.5, -0.5, 0.5, 1.5][i], x = +cot.toFixed(1); ra += `W ${x},${2 * b - 2} ${x},${y} 12,${y}\n`; cuoi[b] = x; cot += 0.8; }); ra += `XOR X${j} 12,${6 * j} n=4 an\nW 15,${6 * j} 16,${6 * j}\nDEN S${j} 16,${6 * j} nhan=S${1 << j}\n`; });
      return ra + dau.map((v, i) => `VAO b${i + 1} 0,${2 * i} v=${v}\nW 0,${2 * i} ${cuoi[i + 1]},${2 * i}`).join("\n");
    },
    song: [["S0", "S1"], ["S1", "S2"], ["S2", "S4"]],
    bang(L) { const b = [1, 2, 3, 4, 5, 6, 7].map((i) => L.vao["b" + i]), s = L.gt("S0") + 2 * L.gt("S1") + 4 * L.gt("S2"), d = b.map((v, i) => (i + 1 === s ? 1 - v : v)); return { dau: [T("Từ mã", "Code word"), ..."1234567"], dong: [{ o: [T("Nhận được", "Received"), ...b] }, { o: [T("Sau khi sửa", "Corrected"), ...d.map((v, i) => (i + 1 === s ? `[${v}]` : v))], nay: 1 }, { o: [T("Vai trò", "Role"), "P1", "P2", "D3", "P4", "D5", "D6", "D7"] }] }; },
    bao: (L) => { const s = L.gt("S0") + 2 * L.gt("S1") + 4 * L.gt("S2"); return s ? T(`S4 S2 S1 = ${s.toString(2).padStart(3, "0")} = ${s}: bit số ${s} bị lật, đảo lại là xong. Mạch chỉ đúng khi có đúng một bit sai.`, `S4 S2 S1 = ${s.toString(2).padStart(3, "0")} = ${s}: bit ${s} was flipped, so invert it back. This is only right if exactly one bit is wrong.`) : T("S4 S2 S1 = 000: từ mã hợp lệ. Bấm lật một bit bất kỳ để tạo lỗi.", "S4 S2 S1 = 000: a valid code word. Click any bit to inject an error."); },
  };
  CANH.ic_dinh_thoi = {
    so: 1, nhip: 20, truoc: 130, ts: [ts("d", T("Trễ mạch tổ hợp", "Combinational delay"), 8, 2, 22, "", { buoc: 1 }), ts("ky", T("Chu kỳ xung nhịp", "Clock period"), 24, 14, 40, "", { buoc: 2 })],
    mach: (p) => `VAO T 0,0 v=1\nXUNG CK 0,6 ky=${p.ky}\nTFF FF1 4,1 tre=3\nW 0,0 4,0\nW 0,6 3,6 3,2 4,2\nNOT N1 11,0 tre=${p.d}\nW 8,0 11,0\nW 13,0 17,0\nDFF FF2 17,1 tre=3\nW 3,6 15,6 15,2 17,2\nW 21,0 23,0\nDEN Q2 23,0\nNUT q1 9.5,0 an g\nNUT d2 15,0 an g`,
    song: [["CK"], ["q1", "Q1"], ["d2", "D2"], ["Q2"]],
    dung: (L) => [0, 1, 2, 3].every((i) => L.gt("q1", 7 * i) === L.gt("Q2", 7 * i)),
    bang(L, p) { const t = 3 + p.d + 1; return { dau: [T("Đại lượng (nhịp)", "Quantity (ticks)"), T("Giá trị", "Value")], dong: [{ o: [T("Trễ flip-flop tpd", "Flip-flop delay tpd"), 3] }, { o: [T("Trễ mạch tổ hợp tcomb", "Combinational delay tcomb"), p.d] }, { o: [T("Thời gian thiết lập tsu", "Setup time tsu"), 1] }, { o: [T("Chu kỳ ngắn nhất tpd + tcomb + tsu", "Shortest period tpd + tcomb + tsu"), t], nay: 1 }, { o: [T("Biên thiết lập", "Setup margin"), p.ky - t], nay: p.ky < t }] }; },
    bao(L, p) { return p.ky >= p.d + 4 ? T("D2 đã ổn định trước sườn lên: FF2 lấy đúng giá trị NOT Q1 của chu kỳ này, Q2 trùng Q1.", "D2 is stable before the rising edge: FF2 captures this cycle's NOT Q1, and Q2 matches Q1.") : T("Vi phạm thời gian thiết lập: D2 tới quá muộn, FF2 lấy giá trị cũ và Q2 ngược với Q1.", "Setup violation: D2 arrives too late, FF2 captures the old value and Q2 is the opposite of Q1."); },
  };
  // hai cổng đảo CMOS mắc vòng; L là nút trái, R là nút phải
  const VONG_DAO = (kn, kp, V) => `CC VDD 4,0 V=${V}\nCC VDD 12,0 V=${V}\nP P1 6,3 trai k=${kp} vt=0.5 la=0.02\nW 4,0 4,1\nP P2 10,3 k=${kp} vt=0.5 la=0.02\nW 12,0 12,1\nN N1 6,8 trai k=${kn} vt=0.5 la=0.02\nN N2 10,8 k=${kn} vt=0.5 la=0.02\nW 4,5 4,6\nW 12,5 12,6\nW 6,3 6,8\nW 10,3 10,8\nW 4,5 10,5\nW 12,6 6,6\nGND 4,10\nGND 12,10`;
  CANH.ic_ban_on = {
    ts: [ts("d", T("Lệch ban đầu", "Initial imbalance"), 1e-3, 1e-6, 0.2, "V", LOG), ts("k", T("Độ mạnh transistor k", "Transistor strength k"), 2e-4, 5e-5, 1e-3, "A/V²", LOG), ts("C", T("Tụ ở mỗi nút", "Capacitance per node"), 5e-14, 1e-14, 2e-13, "F", LOG)],
    tau: (p) => p.C / p.k,
    mach: (p) => `${VONG_DAO(p.k, p.k, 2)}\nW 4,5.5 0,5.5 0,6\nC C1 0,6 0,10 C=${p.C} ic=${1 + p.d / 2} t\nGND 0,10\nW 12,5.5 16,5.5 16,6\nC C2 16,6 16,10 C=${p.C} ic=${1 - p.d / 2}\nGND 16,10\nNUT L 1.5,5.5 g\nNUT R 14.5,5.5 g`, quaDo(p) { return [this.tau(p) * (log(1 / p.d) + 5), 1500, { tuKhong: true, ghi: 3 }]; },
    doThi: (kq) => [theoT(kq, T("Hai nút tách khỏi điểm cân bằng 1 V", "The two nodes leave the 1 V balance point"), [["VL", "L"], ["VR", "R"]])],
    soSanh(kq, p) { const h = kq.v("L").map((v, i) => v - kq.v("R")[i]), t1 = qua(kq.t, h, 2 * p.d), t2 = qua(kq.t, h, 0.4); return [[T("Hằng số tách τ = C/(gmN + gmP), λ nhỏ", "Regeneration time τ = C/(gmN + gmP), small λ"), this.tau(p), (t2 - t1) / log(0.4 / (2 * p.d)), "s"], [T("Thời gian để lệch đạt 0,4 V: τ·ln(0,4/ΔV0), λ nhỏ", "Time to reach 0.4 V: τ·ln(0.4/ΔV0), small λ"), this.tau(p) * log(0.4 / p.d), t2, "s"]]; },
    bao: () => T("Chia lệch ban đầu cho 10 thì thời gian chờ chỉ dài thêm một lượng cố định 2,3τ. Lệch đúng bằng 0 thì mạch đứng mãi ở giữa.", "Divide the initial imbalance by 10 and the wait grows by a fixed 2.3τ. With exactly zero imbalance the circuit would stay in the middle for ever."),
  };
  CANH.ic_sram = {
    ts: [{ k: "D", ten: T("Bit cần ghi", "Bit to write"), v: 1, chon: [[0, "0"], [1, "1"]] }, { k: "q", ten: T("Bit đang nhớ", "Stored bit"), v: 0, chon: [[0, "0"], [1, "1"]] }, ts("ka", T("Transistor truy cập / PMOS", "Access device / PMOS"), 2, 0.2, 4, "", { buoc: 0.1 })],
    mach: (p) => `${VONG_DAO("400u", "100u", 1.8)}\nN A1 -2,3 k=${p.ka * 1e-4} vt=0.5\nW 0,5 4,5\nN A2 18,3 trai k=${p.ka * 1e-4} vt=0.5\nW 16,5 12,5\nW 0,1 0,-1 -5,-1 -5,1\nV BL -5,1 -5,5 dau=${p.D ? 1.8 : 0} buoc=${p.D ? 0 : 1.8} luc=6n t\nGND -5,5\nW 16,1 16,-1 21,-1 21,1\nV BL′ 21,1 21,5 dau=${p.D ? 0 : 1.8} buoc=${p.D ? 1.8 : 0} luc=6n\nGND 21,5\nNOI WL -2,3 t\nNOI WL 18,3\nNOI WL -5,8 g\nV VWL -5,8 -5,12 vuong=1 cao=1.8 thap=0 f=0.1G duty=0.3 tre=0.8 t\nGND -5,12\nC CQ 1,5 1,9 C=5f ic=${p.q ? 1.8 : 0} t\nGND 1,9\nC CP 15,5 15,9 C=5f ic=${p.q ? 0 : 1.8}\nGND 15,9\nNUT Q 2,5 g`, quaDo: () => [1e-8, 1000, { tuKhong: true, ghi: 2 }],
    doThi: (kq) => [theoT(kq, T("Từ 2 đến 5 ns đường từ WL lên cao: ghi. Sau đó đường bit đổi, ô nhớ không đổi theo", "From 2 to 5 ns the word line WL is high: write. Later the bit line changes and the cell does not follow"), [["WL", "WL"], ["Q", "Q"], ["BL", kq.t.map((t) => mach.song(kq.pt.find((q) => q.ten === "BL").d, t))]])],
    soSanh: (kq, p) => { const o = (v) => (v > 1.5 ? "1" : v < 0.3 ? "0" : "?"), q = kq.v("Q"); return [[T("Bit trong ô sau khi ghi", "Stored bit after the write"), String(p.D), o(q[Math.round(q.length * 0.55)]), ""], [T("Sau khi đường bit đổi, WL = 0", "After the bit line changes with WL = 0"), T("giữ nguyên", "unchanged"), o(q.at(-1)), ""]]; },
    bao: (kq, p) => ((kq.v("Q").at(-1) > 0.9) === !!p.D ? (p.D === p.q ? T("Ghi lại đúng giá trị cũ. Hãy chọn bit khác để thấy ô lật.", "The same value was written. Choose the other bit to see the cell flip.") : T("Ghi thành công: transistor truy cập thắng PMOS và kéo ô sang trạng thái mới.", "Write succeeded: the access device overpowers the PMOS and flips the cell.")) : T("Ghi hỏng: transistor truy cập quá yếu so với PMOS, ô nhớ không chịu lật.", "Write failed: the access device is too weak against the PMOS and the cell does not flip.")),
  };
  CANH.ic_dram = {
    ts: [{ k: "D", ten: T("Bit đang nhớ", "Stored bit"), v: 1, chon: [[0, "0"], [1, "1"]] }, ts("cs", T("Tụ ô nhớ CS", "Cell capacitor CS"), 3e-14, 1e-14, 1e-13, "F", LOG), ts("cb", T("Tụ đường bit CBL", "Bit-line capacitance CBL"), 3e-13, 5e-14, 1e-12, "F", LOG), ts("ir", T("Dòng rò của ô", "Cell leakage"), 1e-13, 1e-14, 1e-12, "A", LOG)],
    mach: (p) => `N M1 4,4 k=400u vt=0.5\nV WL 1,4 1,8 dau=0 buoc=4 luc=1n\nGND 1,8\nW 1,4 4,4\nW 6,2 6,1 13,1 13,3\nC CBL 13,3 13,7 C=${p.cb} ic=1.25\nGND 13,7\nW 6,6 6,7\nC CS 6,7 6,11 C=${p.cs} ic=${p.D ? 2.5 : 0}\nGND 6,11\nNUT BL 9.5,1 g\nNUT Vo 6,6.5`, quaDo: () => [5e-9, 1000, { tuKhong: true, ghi: 2 }],
    doThi: (kq, p) => { const t = Array.from({ length: 101 }, (_, i) => i * 2e-3), v0 = 2.5; return [theoT(kq, T("Đọc: ô nhớ và đường bit chia nhau điện tích", "Read: the cell and the bit line share charge"), [["BL", "BL"], [T("trong ô", "in the cell"), "Vo"]]), { ten: T("Không đọc, chỉ chờ: điện áp của bit 1 rò dần. Làm tươi mỗi 64 ms", "Left alone: a stored 1 leaks away. Refresh every 64 ms"), cao: 180, x: { ten: thoiGian.ten, dv: "s" }, y: { dv: "V", mien: [0, 2.6] }, duong: [{ ten: T("không làm tươi", "no refresh"), x: t, y: t.map((x) => max(0, v0 - p.ir * x / p.cs)) }, { ten: T("làm tươi mỗi 64 ms", "refresh every 64 ms"), x: t, y: t.map((x) => max(0, v0 - p.ir * (x % 0.064) / p.cs)) }, { ten: "VDD/2", x: [0, 0.2], y: [1.25, 1.25], dut: 1 }] }]; },
    soSanh: (kq, p) => { const b = kq.v("BL"); return [["ΔVBL = (VS − VDD/2)·CS/(CS + CBL)", (p.D ? 1.25 : -1.25) * p.cs / (p.cs + p.cb), b.at(-1) - b[0], "V"], [T("Điện áp còn trong ô sau khi đọc", "Cell voltage left after the read"), 1.25 + (p.D ? 1.25 : -1.25) * p.cs / (p.cs + p.cb), kq.v("Vo").at(-1), "V"], [T("Thời gian để bit 1 tụt tới VDD/2: CS·(VDD/2)/Irò", "Time for a 1 to sag to VDD/2: CS·(VDD/2)/Ileak"), p.cs * 1.25 / p.ir, "–", "s"]]; },
    bao: () => T("Đường bit chỉ nhích vài chục tới vài trăm mV, nên cần bộ khuếch đại cảm biến. Đọc xong ô mất mức ban đầu, phải ghi lại ngay.", "The bit line moves only tens to hundreds of mV, so a sense amplifier is needed. The read destroys the stored level, which must be written back at once."),
  };
  const TEN_HAM = ["0", "NOR", "A′B", "A′", "AB′", "B′", "XOR", "NAND", "AND", "XNOR", "B", "A′ + B", "A", "A + B′", "OR", "1"];
  CANH.ic_fpga = {
    so: 1, nhip: 16, mach: () => CANH.ic_mux.mach().replace(/VAO I(\d) (\S+)( v=1)?/g, (_, i, q) => `VAO M${i} ${q} v=${"0110"[i]}`).replace("VAO A 0,-5", "VAO A 0,-5 v=1").replace("W 20,7 21,7\nDEN Z 21,7", "W 20,7 26,7\nW 22,7 22,4\nDEN F 22,4\nXUNG CK 19,12 ky=30\nW 19,12 24,12 24,9 26,9\nDFF FF 26,8\nW 30,7 31,7\nDEN Q 31,7"),
    song: [["CK"], ["A"], ["B"], ["F"], ["Q"]],
    bang: (L) => ({ dau: ["A", "B", T("Ô nhớ được chọn", "Selected cell"), "F"], dong: [0, 1, 2, 3].map((i) => ({ o: [i >> 1, i & 1, "M" + i, L.vao["M" + i]], nay: 2 * L.vao.A + L.vao.B === i })) }),
    bao: (L) => { const h = [0, 1, 2, 3].reduce((s, i) => s + (L.vao["M" + i] << i), 0); return T(`Bốn ô nhớ M3…M0 = ${h.toString(2).padStart(4, "0")}: bảng tra đang làm hàm ${TEN_HAM[h]}. Bấm M0–M3 để “lập trình” hàm khác, không phải đổi dây.`, `The cells M3…M0 = ${h.toString(2).padStart(4, "0")}: the table now computes ${TEN_HAM[h]}. Click M0–M3 to program another function; no wire changes.`); },
  };
  CANH.ic_lay_mau = {
    ts: [ts("f", T("Tần số tín hiệu", "Signal frequency"), 1000, 200, 7800, "Hz", { buoc: 100 }), ts("fs", T("Tần số lấy mẫu fs", "Sampling rate fs"), 8000, 4000, 16000, "Hz", { buoc: 500 })],
    mach: (p) => `V Vin 1,3 1,7 sin=1 f=${p.f}\nGND 1,7\nW 1,3 1,2 4,2\nSW S1 4,2 7,2 f=${p.fs} duty=0.04 ron=50\nW 7,2 9,2 9,3\nC CH 9,3 9,7 C=1n\nGND 9,7\nW 9,2 12,2\nNUT ra 12,2`, quaDo: () => [4e-3, 4000, { ghi: 2, bo: 1e-3 }],
    gia: (p) => { const n = Math.round(p.f / p.fs); return { n, f: p.f - n * p.fs, y: (t) => Math.sin(2 * PI * ((p.f - n * p.fs) * t + n * 0.04)) }; },
    doThi(kq, p) { const a = this.gia(p); return [theoT(kq, T("Tín hiệu, giá trị giữ trên tụ, và sóng tần số thấp đi qua cùng các mẫu", "Signal, held value, and the low-frequency wave through the same samples"), [["Vin", kq.t.map((t) => Math.sin(2 * PI * p.f * t))], [T("trên tụ", "held"), "ra"], ...(a.n ? [[T("bí danh", "alias"), kq.t.map(a.y)]] : [])])]; },
    soSanh(kq, p) { const a = this.gia(p), v = kq.v("ra"), k = Math.floor(kq.t.at(-1) * p.fs) - 1, sai = max(...Array.from({ length: k }, (_, i) => { const t = (i + 0.04) / p.fs, j = kq.t.findIndex((x) => x > t + 0.3 / p.fs); return abs(v[j] - a.y(t)); })); return [[T("Tần số Nyquist fs/2", "Nyquist limit fs/2"), p.fs / 2, "–", "Hz"], [T("Tần số đọc được từ các mẫu |f − n·fs|", "Frequency read from the samples |f − n·fs|"), abs(a.f), "–", "Hz"], [T("Lệch lớn nhất giữa mẫu và sóng đó (biên độ 1 V)", "Largest gap between the samples and that wave (1 V amplitude)"), T("≈ 0", "≈ 0"), sai, "V"]]; },
    bao: (kq, p) => (p.f < p.fs / 2 ? T("f nhỏ hơn fs/2: từ các mẫu dựng lại được đúng tín hiệu.", "f is below fs/2: the signal can be rebuilt from its samples.") : T("f lớn hơn fs/2: các mẫu trùng khít với một sóng tần số thấp. Sau khi lấy mẫu, không cách nào phân biệt hai sóng.", "f is above fs/2: the samples fit a low-frequency wave exactly. After sampling, nothing can tell the two apart.")),
  };
  CANH.ic_adc = {
    ts: [ts("vi", "Vin", 1.7, 0, 4, "V", { buoc: 0.02 }), ts("vr", "VREF", 4, 2, 5, "V", { buoc: 0.1 })],
    mach: (p) => `CC VREF 8,0 V=${p.vr}\n${[0, 1, 2, 3].map((i) => `R R 8,${i ? 5 * i - 1 : 0} 8,${i < 3 ? 5 * i + 4 : 18} R=1k t`).join("\n")}\nGND 8,18\n${[0, 1, 2].map((i) => `W 8,${5 * i + 4} 14,${5 * i + 4}\nSS K${3 - i} 14,${5 * i + 5} voh=5 vol=0\nW 11,${5 * i + 6} 14,${5 * i + 6}\nW 18,${5 * i + 5} 20,${5 * i + 5}\nNUT T${3 - i} 20,${5 * i + 5}\nNUT V${3 - i} 9.5,${5 * i + 4} g`).join("\n")}\nW 11,6 11,20 3,20\nV Vin 3,20 3,24 dc=${p.vi}\nGND 3,24`,
    ma: (kq) => ["T1", "T2", "T3"].reduce((s, t) => s + bat(kq.v(t) > 2.5), 0),
    doThi(kq, p) { const q = quet(this, p, "vi", 0, p.vr, 161), m = q.d.map(this.ma); return [{ ten: T("Mã ra theo điện áp vào", "Output code versus input voltage"), x: { ten: "Vin", dv: "V" }, y: { mien: [0, 3.3] }, duong: [{ x: q.x, y: m }], diem: [{ x: min(p.vi, p.vr), y: this.ma(kq) }] }, { ten: T("Sai số lượng tử: Vin − mã·LSB", "Quantisation error: Vin − code·LSB"), cao: 170, x: { ten: "Vin", dv: "V" }, y: { dv: "V" }, duong: [{ x: q.x, y: q.x.map((v, i) => v - m[i] * p.vr / 4), mau: 1 }] }]; },
    soSanh(kq, p) { return [["1 LSB = VREF/2ⁿ", p.vr / 4, kq.v("V1"), "V"], ...[2, 3].map((k) => [T(`Ngưỡng của bộ so sánh K${k} = ${k}·LSB`, `Threshold of comparator K${k} = ${k}·LSB`), k * p.vr / 4, kq.v("V" + k), "V"]), [T("Mã = phần nguyên của Vin/LSB", "Code = integer part of Vin/LSB"), min(3, Math.floor(p.vi / (p.vr / 4) + 1e-9)), this.ma(kq), ""]]; },
    bao(kq) { const m = this.ma(kq); return T(`T3 T2 T1 = ${["T3", "T2", "T1"].map((t) => bat(kq.v(t) > 2.5)).join(" ")}: có ${m} bộ so sánh lên cao, nên mã nhị phân là ${m.toString(2).padStart(2, "0")}.`, `T3 T2 T1 = ${["T3", "T2", "T1"].map((t) => bat(kq.v(t) > 2.5)).join(" ")}: ${m} comparator(s) are high, so the binary code is ${m.toString(2).padStart(2, "0")}.`); },
  };
  CANH.ic_sar = {
    ts: [ts("vi", "Vin", 5.1, 0, 15.9, "V", { buoc: 0.1 })],
    buoc: (p) => { let m = 0; return [8, 4, 2, 1].map((b) => { const thu = m | b, giu = p.vi >= thu; if (giu) m = thu; return { thu, giu, m }; }); },
    mach(p) { const b = this.buoc(p), day = [3, 2, 1, 0].map((i) => "b" + b.map((s) => (s.thu >> i) & 1).join("") + ((b[3].m >> i) & 1));
      return `R 2R -4,0 0,0 R=20k d\nW -4,0 -4,1\nGND -4,1\n${[0, 1, 2, 3].map((i) => `R 2R ${4 * i},0 ${4 * i},4 R=20k\n${i < 3 ? `R R ${4 * i},0 ${4 * i + 4},0 R=10k` : ""}\nV D${i} ${4 * i},4 ${4 * i},8 bac=${day[3 - i]} cao=16 f=1M nhan=_\nGND ${4 * i},8`).join("\n")}\nW 12,0 19,0\nSS K 19,1 voh=5 vol=0\nW 17,2 19,2\nW 17,2 17,4\nV Vin 17,4 17,8 dc=${p.vi}\nGND 17,8\nW 23,1 24,1\nNUT VK 24,1\nNUT VDAC 15,0 g`; },
    quaDo: () => [5e-6, 1000, { ghi: 2 }],
    doThi: (kq, p) => [theoT(kq, T("Mỗi micro giây thử một bit, từ bit lớn nhất", "One bit is tried every microsecond, largest first"), [["DAC", "VDAC"], ["Vin", kq.t.map(() => p.vi)]])],
    soSanh(kq, p) { const b = this.buoc(p), d = kq.v("VDAC"); return [...b.map((s, i) => [T(`Bước ${i + 1}: thử bit ${[8, 4, 2, 1][i]}, DAC = ${s.thu} V → ${s.giu ? "giữ 1" : "trả về 0"}`, `Step ${i + 1}: try bit ${[8, 4, 2, 1][i]}, DAC = ${s.thu} V → ${s.giu ? "keep 1" : "reset to 0"}`), s.thu, d[Math.round((i + 0.6) / 5 * (d.length - 1))], "V"]), [T("Mã cuối", "Final code"), b[3].m, d.at(-1), ""]]; },
    bao(kq, p) { const m = this.buoc(p)[3].m; return T(`Kết quả ${m.toString(2).padStart(4, "0")} = ${m}, sai số ${mach.gon(p.vi - m, "V")} (luôn nhỏ hơn 1 LSB = 1 V).`, `Result ${m.toString(2).padStart(4, "0")} = ${m}, error ${mach.gon(p.vi - m, "V")} (always below 1 LSB = 1 V).`); },
  };

  // ==================== TRANSISTOR LƯỠNG CỰC ====================
  const VT0 = mach.NHIET * 300, VUNG_Q = { tat: T("tắt", "cut-off"), khuech_dai: T("khuếch đại thuận", "forward active"), bao_hoa: T("bão hoà (công tắc đóng)", "saturation (closed switch)") };
  const VA_ = (v = 100) => ts("va", T("Điện áp Early VA", "Early voltage VA"), v, 20, 1000, "V", LOG), BETA = (v = 100) => ts("bf", "β", v, 20, 500, "", LOG);
  CANH.bjt_iv = {
    ts: [ts("vbe", "VBE", 0.66, 0.5, 0.72, "V", { buoc: 0.002 }), ts("vce", "VCE", 2, 0, 5, "V", { buoc: 0.05 }), BETA(), VA_(), ts("T", T("Nhiệt độ", "Temperature"), 300, 250, 400, "K", { buoc: 1 })],
    mach: (p) => `Q Q1 6,5 is=1e-15 bf=${p.bf} va=${p.va}\nV VBE 2,5 2,9 dc=${p.vbe}\nW 2,5 6,5\nGND 2,9\nGND 8,7\nW 8,3 8,2 13,2 13,4\nV VCE 13,4 13,8 dc=${p.vce}\nGND 13,8`,
    doThi(kq, p) { const x = Array.from({ length: 121 }, (_, i) => i / 24), ds = [0, 1, 2].map((i) => p.vbe - i * 0.018), d = { is: 1e-15, bf: p.bf, va: p.va }; return [{ ten: T("IC theo VCE. Mỗi đường thấp hơn 18 mV VBE thì dòng còn một nửa", "IC versus VCE. Each curve is 18 mV lower in VBE and has half the current"), x: { ten: "VCE", dv: "V" }, y: { dv: "A" }, duong: ds.map((v) => ({ ten: `VBE = ${mach.gon(v, "V", 4)}`, x, y: x.map((c) => mach.bjt(d, false, c, v, 0, p.T).ic) })), diem: [{ x: p.vce, y: kq.dong("Q1") }] }]; },
    soSanh: (kq, p) => { const VT = mach.NHIET * p.T, q = kq.bjt("Q1"), i = q.is * Math.exp(p.vbe / VT); if (q.vung === "bao_hoa") return [[T("Vùng làm việc", "Region"), T("cần VCE lớn hơn khoảng 0,2 V", "VCE must exceed about 0.2 V"), VUNG_Q[q.vung], ""]]; return [["VT = kT/q", VT, "–", "V"], ["IC = IS·(1 + VCE/VA)·e^(VBE/VT)", i * (1 + p.vce / p.va), q.ic, "A"], [T("IB (với IS·e^(VBE/VT) = β·IB)", "IB (with IS·e^(VBE/VT) = β·IB)"), i / p.bf, q.ib, "A"], [T("VBE cần thêm để IC gấp 10", "Extra VBE for ten times IC"), VT * log(10), "–", "V"]]; },
    bao: (kq) => T("Vùng làm việc: ", "Operating region: ") + VUNG_Q[kq.bjt("Q1").vung],
  };
  CANH.bjt_ce = {
    ts: [ts("ic", T("Dòng tĩnh IC", "Bias current IC"), 1e-4, 2e-5, 5e-4, "A", LOG), ts("RC", "RC", 5e3, 1e3, 2e4, "Ω", LOG), ts("RS", "RS", 2e4, 10, 1e5, "Ω", LOG), ts("RL", "RL", 1e4, 1e3, 1e6, "Ω", LOG), BETA(), VA_(), ts("a", T("Biên độ vs", "vs amplitude"), 0.01, 0.001, 0.05, "V", LOG)],
    mach: (p) => `CC VCC 10,0 V=5\nR RC 10,0 10,4 R=${p.RC}\nQ Q1 8,6 is=1e-15 bf=${p.bf} va=${p.va}\nGND 10,8\nV vs 1,7 1,11 dc=${VT0 * log(p.ic / 1e-15) + p.ic / p.bf * p.RS} sin=${p.a} f=1k ac=1\nGND 1,11\nW 1,7 1,6\nR RS 1,6 5,6 R=${p.RS}\nW 5,6 8,6\nNUT vb 6.4,6 g\nW 10,4 12,4\nC CC 12,4 15,4 C=100u\nW 15,4 17,4 17,5\nR RL 17,5 17,9 R=${p.RL}\nGND 17,9\nW 17,4 19,4\nNUT ra 19,4`, quaDo: () => sin2(1e3),
    doThi: (kq, p) => [theoT(kq, T("Vào và ra (phần xoay chiều)", "Input and output (ac part)"), [["vs", kq.t.map((t) => p.a * Math.sin(2e3 * PI * t))], ["vo", "ra"]])],
    soSanh: (kq, p) => { const m = mach.may(mach.doc(CANH.bjt_ce.mach({ ...p, a: 0 }))), Q = m.tinh().bjt("Q1"); if (Q.vung !== "khuech_dai") return [[T("Vùng làm việc", "Region"), T("cần vùng khuếch đại: giảm IC hoặc RC", "forward-active needed: lower IC or RC"), VUNG_Q[Q.vung], ""]]; const x = m.xoayChieu([1e3]), g = Q.ic / VT0, r = p.bf / g * (1 + Q.vce / p.va), vb = x.phuc("vb")[0][0], ro = 1 / Q.go; return [["gm = IC/VT", g, Q.gm, "S"], ["rπ = β/gm", r, vb / (1 - vb) * p.RS, "Ω"], ["Av = −rπ/(rπ + RS)·gm·(RC ∥ RL ∥ ro)", -r / (r + p.RS) * g * ss(ss(p.RC, p.RL), ro), x.phuc("ra")[0][0], "V/V"], [T("Độ lợi lớn nhất có thể VA/VT", "Largest possible gain VA/VT"), p.va / VT0, "–", "V/V"]]; },
    bao: (kq, p) => (p.a * p.bf * VT0 / p.ic / (p.bf * VT0 / p.ic + p.RS) > 0.006 ? T("vbe không còn nhỏ so với VT = 26 mV: nửa dưới và nửa trên của sóng ra khác nhau.", "vbe is no longer small against VT = 26 mV: the two halves of the output differ.") : T("vbe nhỏ so với VT = 26 mV nên mô hình tuyến tính dùng được.", "vbe is small against VT = 26 mV, so the linear model applies.")),
  };
  CANH.bjt_re = {
    ts: [ts("RE", "RE", 1e3, 1, 5e3, "Ω", LOG), ts("RC", "RC", 5e3, 1e3, 1e4, "Ω", LOG), ts("ic", T("Dòng tĩnh IC", "Bias current IC"), 2e-4, 5e-5, 4e-4, "A", LOG), BETA(), ts("a", T("Biên độ vào", "Input amplitude"), 0.05, 0.002, 0.2, "V", LOG)],
    vb: (p) => VT0 * log(p.ic / 1e-15) + p.ic * (1 + 1 / p.bf) * p.RE,
    mach(p) { return `CC VCC 8,0 V=5\nR RC 8,0 8,4 R=${p.RC}\nQ Q1 6,6 is=1e-15 bf=${p.bf}\nR RE 8,8 8,12 R=${p.RE}\nGND 8,12\nV vi 1,7 1,11 dc=${this.vb(p)} sin=${p.a} f=1k ac=1\nGND 1,11\nW 1,7 1,6 2,6\nR Ro 2,6 5,6 R=10 nhan=10_Ω\nW 5,6 6,6\nW 8,4 11,4\nNUT ra 11,4\nNUT vb 5.5,6 an`; }, quaDo: () => sin2(1e3),
    doThi(kq, p) { const f = (RE) => { const x = Array.from({ length: 61 }, (_, i) => (i - 30) / 100), q = { ...p, RE, a: 0 }, v0 = this.vb(q), d = x.map((v) => { const c = this.mach(q).replace(/dc=[\d.e-]+/, `dc=${v0 + v}`); return mach.may(mach.doc(c)).tinh().dong("Q1"); }); return { x, y: d }; }; return [theoT(kq, T("Tín hiệu ra", "Output signal"), [["Vout", "ra"]]), { ten: T("IC theo Vin quanh điểm tĩnh", "IC versus Vin around the bias point"), x: { ten: T("lệch so với điểm tĩnh", "offset from the bias point"), dv: "V" }, y: { dv: "A", mien: [0, 4 * p.ic] }, duong: [{ ten: T("có RE", "with RE"), ...f(p.RE) }, { ten: "RE = 0", ...f(1e-3), dut: 1 }] }]; },
    soSanh(kq, p) { const m = mach.may(mach.doc(this.mach({ ...p, a: 0 }))), Q = m.tinh().bjt("Q1"); if (Q.vung !== "khuech_dai") return [[T("Vùng làm việc", "Region"), T("cần vùng khuếch đại: giảm IC, RC hoặc RE", "forward-active needed: lower IC, RC or RE"), VUNG_Q[Q.vung], ""]]; const x = m.xoayChieu([1e3]), g = p.ic / VT0, vb = x.phuc("vb")[0][0]; return [["Av = −gm·RC/(1 + gm·RE·(1 + 1/β))", -g * p.RC / (1 + g * p.RE * (1 + 1 / p.bf)), x.phuc("ra")[0][0], "V/V"], [T("Khi gm·RE lớn: −RC/RE", "For large gm·RE: −RC/RE"), -p.RC / p.RE, "–", "V/V"], ["Ri = rπ + (β + 1)RE", p.bf / g + (p.bf + 1) * p.RE, 10 * vb / (1 - vb), "Ω"]]; },
    bao: (kq, p) => T(`gm·RE = ${mach.gon(p.ic / VT0 * p.RE)}: độ lợi giảm bấy nhiêu lần, khoảng vào tuyến tính rộng ra bấy nhiêu lần.`, `gm·RE = ${mach.gon(p.ic / VT0 * p.RE)}: the gain falls by about that factor and the linear input range widens by the same factor.`),
  };
  CANH.bjt_cc = {
    ts: [ts("RS", "RS", 1e4, 100, 1e5, "Ω", LOG), ts("RL", T("Tải RL", "Load RL"), 1e3, 100, 1e4, "Ω", LOG), BETA(), ts("a", T("Biên độ vào", "Input amplitude"), 1, 0.1, 2, "V", { buoc: 0.1 })],
    mach: (p) => `CC VCC 9,0 V=5\nW 9,0 9,2\nQ Q1 7,4 is=1e-15 bf=${p.bf}\nW 9,6 9,7\nR RL 9,7 9,11 R=${p.RL}\nGND 9,11\nV vs 1,5 1,9 dc=3 sin=${p.a} f=1k ac=${p.ac ?? 1}\nGND 1,9\nW 1,5 1,4\nR RS 1,4 5,4 R=${p.RS}\nW 5,4 7,4\nW 9,6.5 12,6.5\nNUT ra 12,6.5\nNUT vb 6.4,4 g${p.thu ? `\nI it 14,11 14,7 ac=1\nGND 14,11\nW 14,7 14,6.5 12,6.5` : ""}`, quaDo: () => sin2(1e3),
    doThi: (kq, p) => [theoT(kq, T("Đầu ra bám đầu vào, thấp hơn một VBE", "The output follows the input, one VBE lower"), [["vs", kq.t.map((t) => 3 + p.a * Math.sin(2e3 * PI * t))], ["vo", "ra"]])],
    soSanh(kq, p) { const m = mach.may(mach.doc(this.mach({ ...p, a: 0 }))), Q = m.tinh().bjt("Q1"), x = m.xoayChieu([1e3]), r = p.bf * VT0 / Q.ic, vb = x.phuc("vb")[0][0], ro = mach.may(mach.doc(this.mach({ ...p, a: 0, ac: 0, thu: 1 }))).xoayChieu([1e3]).phuc("ra")[0][0]; return [["Av = 1/(1 + (RS + rπ)/((β + 1)RL))", 1 / (1 + (p.RS + r) / ((p.bf + 1) * p.RL)), x.phuc("ra")[0][0], "V/V"], ["Ri = rπ + (β + 1)RL", r + (p.bf + 1) * p.RL, vb / (1 - vb) * p.RS, "Ω"], [T("Ro = (rπ + RS)/(β + 1), song song RL", "Ro = (rπ + RS)/(β + 1), in parallel with RL"), ss((r + p.RS) / (p.bf + 1), p.RL), ro, "Ω"], [T("Nếu nối thẳng RS vào RL: RL/(RL + RS)", "RS driving RL directly: RL/(RL + RS)"), p.RL / (p.RL + p.RS), "–", "V/V"]]; },
    bao: () => T("Transistor đổi trở kháng: nhìn từ nguồn, tải lớn lên β + 1 lần; nhìn từ tải, nguồn nhỏ đi β + 1 lần.", "The transistor transforms impedance: seen from the source the load is β + 1 times larger; seen from the load the source is β + 1 times smaller."),
  };
  CANH.bjt_vi_sai = {
    ts: [ts("vd", "Vid", 0.02, -0.2, 0.2, "V", { buoc: 0.002 }), ts("I", "ITAIL", 2e-4, 5e-5, 1e-3, "A", LOG), ts("RC", "RC", 5e3, 1e3, 1e4, "Ω", LOG), ts("RE", "RE", 1e-3, 1e-3, 500, "Ω", { buoc: 10 }), BETA(200)],
    mach: (p) => `CC VCC 5,0 V=8\nW 5,0 13,0\nR RC 5,0 5,4 R=${p.RC} t\nR RC 13,0 13,4 R=${p.RC}\nQ Q1 3,6 is=1e-15 bf=${p.bf}\nQ Q2 15,6 is=1e-15 bf=${p.bf} trai\nR RE 5,8 5,11 R=${max(p.RE, 1e-3)} ${p.RE > 0.01 ? "" : "nhan=0_Ω"} t\nR RE 13,8 13,11 R=${max(p.RE, 1e-3)} ${p.RE > 0.01 ? "" : "nhan=0_Ω"}\nW 5,11 13,11\nI ITAIL 9,11 9,15 dc=${p.I}\nGND 9,15\nV Vi1 0,6 0,10 dc=${2 + p.vd / 2}\nW 0,6 3,6\nGND 0,10\nV Vi2 18,6 18,10 dc=${2 - p.vd / 2}\nW 18,6 15,6\nGND 18,10\nNUT X 5,4\nNUT Y 13,4 t`,
    doThi(kq, p) { const q = quet(this, p, "vd", -0.2, 0.2, 81); return [{ ten: T("Chia dòng giữa hai nhánh: chỉ vài lần VT là đủ gạt hết sang một bên", "How the current splits: a few VT steer all of it to one side"), x: { ten: "Vid", dv: "V" }, y: { dv: "A" }, duong: [{ ten: "IC1", x: q.x, y: q.d.map((d) => d.dong("Q1")) }, { ten: "IC2", x: q.x, y: q.d.map((d) => d.dong("Q2")) }], diem: [{ x: p.vd, y: kq.dong("Q1") }, { x: p.vd, y: kq.dong("Q2"), mau: 1 }] }]; },
    soSanh(kq, p) { const al = p.bf / (p.bf + 1), I = al * p.I, re = p.RE > 0.01, d = (v) => { const r = mach.may(mach.doc(this.mach({ ...p, vd: v }))).tinh(); return r.v("X") - r.v("Y"); }, g = I / 2 / VT0; return [[re ? T("Vod khi RE = 0 (để so)", "Vod with RE = 0 (for comparison)") : "Vod = −α·ITAIL·RC·tanh(Vid/2VT)", re ? mach.gon(-I * p.RC * Math.tanh(p.vd / 2 / VT0), "V") : -I * p.RC * Math.tanh(p.vd / 2 / VT0), kq.v("X") - kq.v("Y"), "V"], [T("Độ lợi quanh Vid = 0: −gm·RC/(1 + gm·RE/α)", "Gain near Vid = 0: −gm·RC/(1 + gm·RE/α)"), -g * p.RC / (1 + g * p.RE / al), (d(1e-4) - d(-1e-4)) / 2e-4, "V/V"], [T("Vid gạt 95 % dòng sang một bên (RE = 0): 3VT", "Vid that steers 95 % of the current (RE = 0): 3VT"), 3 * VT0, "–", "V"]]; },
    bao: (kq, p) => (p.RE > 0.01 ? T(`RE nới vùng tuyến tính thêm khoảng ITAIL·RE = ${mach.gon(p.I * p.RE, "V")}, đổi lại độ lợi giảm.`, `RE widens the linear range by about ITAIL·RE = ${mach.gon(p.I * p.RE, "V")}, at the cost of gain.`) : T("Không có RE, mạch chỉ tuyến tính khi |Vid| nhỏ hơn VT = 26 mV.", "Without RE the circuit is linear only for |Vid| below VT = 26 mV.")),
  };
  CANH.bjt_guong = {
    ts: [ts("I", "IIN", 1e-4, 1e-5, 1e-3, "A", LOG), ts("n", "IS2/IS1", 1, 1, 8, "", { buoc: 1 }), ts("vo", "VOUT", 5, 0, 30, "V", { buoc: 0.1 }), BETA(200), VA_(130)],
    mach: (p) => `CC VCC 4,0 V=5\nI IIN 4,0 4,4 dc=${p.I} t\nQ Q1 6,6 is=1e-15 bf=${p.bf} va=${p.va} trai\nGND 4,8\nW 4,4 6,4 6,6 8,6\nQ Q2 8,6 is=1e-15 dt=${p.n} bf=${p.bf} va=${p.va}\nGND 10,8\nW 10,4 10,3 14,3 14,4\nV VOUT 14,4 14,8 dc=${p.vo}\nGND 14,8\nNUT X 6,4 g`,
    doThi(kq, p) { const q = quet(this, p, "vo", 0, 30, 121); return [{ ten: T("Dòng ra theo điện áp ra", "Output current versus output voltage"), x: { ten: "VOUT", dv: "V" }, y: { dv: "A" }, duong: [{ ten: "IOUT", x: q.x, y: q.d.map((d) => d.dong("Q2")) }, { ten: T("lý tưởng", "ideal"), x: [0, 30], y: [p.n * p.I, p.n * p.I], dut: 1 }], diem: [{ x: p.vo, y: kq.dong("Q2") }] }]; },
    soSanh: (kq, p) => { const x = kq.v("X"), io = kq.dong("Q2"), I = p.n * p.I * (1 + (p.vo - x) / p.va) / (1 + (1 + p.n) / p.bf), k = p.vo < 0.3; return [["IOUT = (IS2/IS1)·IIN·(1 + (VCE2 − VCE1)/VA)/(1 + (1 + IS2/IS1)/β)", k ? T("Q2 bão hoà", "Q2 saturated") : I, io, "A"], [T("Sai số do β: −(1 + IS2/IS1)/β", "Error from β: −(1 + IS2/IS1)/β"), -100 * (1 + p.n) / p.bf, "–", "%"], [T("Sai số do Early: (VCE2 − VCE1)/VA", "Error from Early: (VCE2 − VCE1)/VA"), 100 * (p.vo - x) / p.va, "–", "%"], [T("Tổng sai số", "Total error"), k ? "–" : 100 * (I / p.n / p.I - 1), 100 * (io / p.n / p.I - 1), "%"]]; },
    bao: () => T("Hai sai số ngược dấu: β rút bớt dòng vào để nuôi hai cực gốc, hiệu ứng Early cộng thêm dòng khi VOUT cao.", "The two errors have opposite signs: β takes input current for the two bases, the Early effect adds current at high VOUT."),
  };
  CANH.bjt_widlar = {
    ts: [ts("R1", "R1", 4300, 1e3, 1e5, "Ω", LOG), ts("R2", "R2", 5e3, 100, 5e4, "Ω", LOG)],
    mach: (p) => `CC VCC 4,0 V=5\nR R1 4,0 4,4 R=${p.R1} t\nQ Q1 6,6 is=1.735e-15 bf=1e5 trai\nGND 4,8\nW 4,4 6,4 6,6 8,6\nQ Q2 8,6 is=1.735e-15 bf=1e5\nR R2 10,8 10,12 R=${p.R2}\nGND 10,12\nW 10,4 10,3 14,3 14,4\nV VOUT 14,4 14,8 dc=3\nGND 14,8\nNUT X 6,4 g`,
    iout: (I, R2) => { let a = 1e-12, b = I; for (let i = 0; i < 80; i++) { const m = sqrt(a * b); if (VT0 * log(I / m) > m * R2) a = m; else b = m; } return a; },
    doThi(kq, p) { const x = mach.dayLog(100, 5e4, 60), I = kq.dong("R1"); return [{ ten: T("Dòng ra theo R2", "Output current versus R2"), x: { ten: "R2", dv: "Ω", log: true }, y: { dv: "A" }, duong: [{ x, y: x.map((r) => this.iout(I, r)) }], diem: [{ x: p.R2, y: kq.dong("Q2") }] }]; },
    soSanh(kq, p) { const I = kq.dong("R1"), io = kq.dong("Q2"); return [["IIN = (VCC − VBE1)/R1", (5 - kq.v("X")) / p.R1, I, "A"], [T("IOUT: nghiệm của VT·ln(IIN/IOUT) = IOUT·R2", "IOUT: solves VT·ln(IIN/IOUT) = IOUT·R2"), this.iout(I, p.R2), io, "A"], [T("Điện áp trên R2", "Voltage across R2"), VT0 * log(I / io), kq.dong("R2") * p.R2, "V"], [T("Gương thường cần R1 = (VCC − VBE)/IOUT", "A plain mirror would need R1 = (VCC − VBE)/IOUT"), (5 - 0.6) / io, "–", "Ω"]]; },
    bao: (kq) => T(`Vài kΩ ở cực phát hạ dòng từ ${mach.gon(kq.dong("R1"), "A")} xuống ${mach.gon(kq.dong("Q2"), "A")}: hàm logarit làm phần việc của một điện trở lớn.`, `A few kΩ at the emitter bring ${mach.gon(kq.dong("R1"), "A")} down to ${mach.gon(kq.dong("Q2"), "A")}: the logarithm does the work of a very large resistor.`),
  };
  CANH.bjt_day_keo = {
    ts: [ts("vb", T("Điện áp mồi giữa hai cực gốc", "Bias between the bases"), 0, 0, 1.3, "V", { buoc: 0.02 }), ts("a", T("Biên độ vào", "Input amplitude"), 2, 0.3, 9.5, "V", { buoc: 0.1 }), ts("RL", T("Tải RL", "Load RL"), 1e3, 200, 5e3, "Ω", LOG)],
    mach: (p) => `CC VCC 11,-2 V=10\nW 11,-2 11,0\nQ Q1 9,2 is=1e-15 bf=200 nhan=npn\nW 11,4 11,8\nQP Q2 9,10 is=1e-15 bf=200 nhan=pnp\nW 11,12 11,13 14,13\nCC VEE 14,13 V=-10\nW 9,2 7,2\nV VB/2 7,2 7,6 dc=${p.vb / 2} t\nV VB/2 7,6 7,10 dc=${p.vb / 2} t\nW 7,10 9,10\nW 7,6 1,6 1,7\nV Vin 1,7 1,11 sin=${p.a} f=1k\nGND 1,11\nW 11,6 16,6 16,7\nR RL 16,7 16,11 R=${p.RL}\nGND 16,11\nNUT ra 14,6 g`, quaDo: () => sin2(1e3),
    doThi: (kq, p) => [theoT(kq, T("Vào và ra", "Input and output"), [["Vin", kq.t.map((t) => p.a * Math.sin(2e3 * PI * t))], ["Vout", "ra"]]), theoT(kq, T("Dòng của hai transistor", "Currents of the two transistors"), [["IC1 (npn)", kq.dong("Q1")], ["|IC2| (pnp)", kq.dong("Q2").map((i) => -i)]], "A")],
    soSanh: (kq, p) => { const v = max(...kq.v("ra")), tb = (a) => a.slice(0, -1).reduce((s, x) => s + x, 0) / (a.length - 1), ps = 10 * (tb(kq.dong("Q1")) - tb(kq.dong("Q2"))), pl = tb(kq.v("ra").map((x) => x * x)) / p.RL, dep = p.vb > 1.1 && p.vb < 1.24 && v > 3, k = T("chỉ áp dụng khi hết méo điểm không", "applies only without crossover distortion"); return [[T("Biên độ ra", "Output amplitude"), "–", v, "V"], [T("Công suất trên tải V²/(2RL)", "Load power V²/(2RL)"), dep ? v * v / 2 / p.RL : k, pl, "W"], [T("Hiệu suất lớp B lý tưởng (π/4)·V/VCC", "Ideal class-B efficiency (π/4)·V/VCC"), mach.gon(100 * PI / 4 * v / 10, "%"), 100 * pl / ps, "%"], [T("Dòng tĩnh khi Vin = 0", "Quiescent current at Vin = 0"), "–", 1e-15 * Math.exp(p.vb / 2 / VT0), "A"]]; },
    bao: (kq, p) => (p.vb < 0.9 ? T("Quanh điểm 0 cả hai transistor đều tắt: đầu ra nằm phẳng. Đó là méo điểm không của lớp B.", "Near zero both transistors are off and the output is flat. This is class-B crossover distortion.") : T("Hai transistor cùng dẫn nhẹ khi Vin = 0 (lớp AB): chỗ phẳng biến mất.", "Both transistors conduct slightly at Vin = 0 (class AB): the flat spot is gone.")),
  };

  // ==================== DAO ĐỘNG, PLL, TỤ CHUYỂN MẠCH ====================
  CANH.mos_lech = {
    ts: [ts("dvt", "ΔVTH", 5, -20, 20, "mV", { buoc: 0.5 }), ts("dr", "ΔRD/RD", 2, 0, 10, "%", { buoc: 0.5 }), ts("dw", "Δ(W/L)/(W/L)", 0, 0, 10, "%", { buoc: 0.5 }), ts("I", "ISS", 2e-4, 5e-5, 1e-3, "A", LOG), WL(40)],
    mach: (p) => `CC VDD 5,0 V=3\nW 5,0 13,0\nR R1 5,0 5,4 R=3k t\nR R2 13,0 13,4 R=${3e3 * (1 + p.dr / 100)}\nN M1 3,6 k=${kWL(p)} vt=0.7\nN M2 15,6 k=${kWL(p) * (1 + p.dw / 100)} vt=${0.7 + p.dvt / 1e3} trai\nW 5,8 5,9 13,9 13,8\nI ISS 9,9 9,13 dc=${p.I}\nGND 9,13\nV Vin 0,6 0,10 dc=${1.6 + (p.vd ?? 0)}\nW 0,6 3,6\nGND 0,10\nV VCM 18,6 18,10 dc=1.6\nW 18,6 15,6\nGND 18,10\nNUT X 5,4\nNUT Y 13,4 t`,
    ra(p, v) { const r = mach.may(mach.doc(this.mach({ ...p, vd: v }))).tinh(); return r.v("X") - r.v("Y"); },
    khong(p) { let a = -0.2, b = 0.2; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (this.ra(p, m) > 0) a = m; else b = m; } return a; },
    doThi(kq, p) { const x = Array.from({ length: 41 }, (_, i) => (i - 20) / 400), l = { ...p, dvt: 0, dr: 0, dw: 0 }; return [{ ten: T("Điện áp ra vi sai: đường thật không đi qua gốc", "Differential output: the real curve misses the origin"), x: { ten: "Vin − VCM", dv: "V" }, y: { dv: "V" }, duong: [{ ten: T("có lệch", "mismatched"), x, y: x.map((v) => this.ra(p, v)) }, { ten: T("hai nửa giống hệt", "perfectly matched"), x, y: x.map((v) => this.ra(l, v)), dut: 1 }], diem: [{ x: this.khong(p), y: 0, ten: "VOS" }] }]; },
    soSanh(kq, p) { const o = sqrt(p.I / kWL(p)), v = o / 2 * (p.dr / 100 + p.dw / 100) - p.dvt / 1e3; return [[T("VGS − VTH lúc cân bằng", "VGS − VTH at balance"), o, "–", "V"], ["VOS ≈ (VGS − VTH)/2·(ΔRD/RD + Δ(W/L)/(W/L)) − ΔVTH", v, this.khong(p), "V"], [T("Trong đó phần do kích thước và điện trở", "Part due to sizes and resistors"), v + p.dvt / 1e3, "–", "V"]]; },
    bao: () => T("Phần do ΔVTH đi thẳng vào điện áp lệch. Phần do điện trở và W/L tỉ lệ với VGS − VTH, nên giảm được bằng transistor rộng hơn hoặc dòng nhỏ hơn.", "ΔVTH goes straight into the offset. The resistor and W/L part scales with VGS − VTH, so wider devices or less current reduce it."),
  };
  CANH.mos_vong = {
    ts: [{ k: "n", ten: T("Số tầng", "Stages"), v: 3, chon: [[3, "3"], [5, "5"]] }, ts("k", T("Độ mạnh transistor k", "Transistor strength k"), 2e-4, 5e-5, 1e-3, "A/V²", LOG), ts("C", T("Tụ mỗi nút", "Capacitance per node"), 2e-14, 5e-15, 1e-13, "F", LOG), ts("V", "VDD", 1.8, 1.2, 3, "V", { buoc: 0.05 })],
    mach: (p) => Array.from({ length: p.n }, (_, i) => { const x = 8 * i; return `CC VDD ${x + 4},0 V=${p.V}\nW ${x + 4},0 ${x + 4},1\nP P${i + 1} ${x + 2},3 k=${p.k} vt=0.5 la=0.05\nN N${i + 1} ${x + 2},8 k=${p.k} vt=0.5 la=0.05\nW ${x + 2},3 ${x + 2},8\nW ${x + 4},5 ${x + 4},6\nGND ${x + 4},10\nW ${x + 4},5.5 ${i < p.n - 1 ? `${x + 10},5.5` : `${x + 8},5.5 ${x + 8},13 0,13 0,5.5 2,5.5`}\nW ${x + 6},5.5 ${x + 6},7\nC C${i + 1} ${x + 6},7 ${x + 6},11 C=${p.C} ic=${i % 2 ? 0 : i ? p.V * 0.98 : p.V} an\nGND ${x + 6},11\nNUT V${i + 1} ${x + 6},5.5 g an`; }).join("\n"),
    quaDo: (p) => [p.n * 2 * 2.6 * p.C * p.V / (p.k * (p.V - 0.5) ** 2) * 2.5, 2400, { tuKhong: true, ghi: 3 }],
    chuKy: (kq, p) => { const v = kq.v("V1"), t0 = qua(kq.t, v, p.V / 2, kq.t.at(-1) * 0.25, 1), t1 = qua(kq.t, v, p.V / 2, t0 * 1.0001, 1), a = qua(kq.t, kq.v("V2"), p.V / 2, t0, 0), b = qua(kq.t, kq.v("V3"), p.V / 2, a, 1); return { T: t1 - t0, len: b - a, xuong: a - t0 }; },
    doThi: (kq) => [theoT(kq, T("Điện áp ba nút đầu", "Voltages of the first three nodes"), [["V1", "V1"], ["V2", "V2"], ["V3", "V3"]])],
    soSanh(kq, p) { const q = this.chuKy(kq, p), td = (q.len + q.xuong) / 2; return [[T("Trễ mỗi tầng TD (đo)", "Delay per stage TD (measured)"), "–", td, "s"], [T("Chu kỳ = 2·N·TD", "Period = 2·N·TD"), 2 * p.n * td, q.T, "s"], [T("Tần số 1/(2·N·TD)", "Frequency 1/(2·N·TD)"), 1 / (2 * p.n * td), 1 / q.T, "Hz"]]; },
    bao: (kq, p) => T(`Một sườn chạy ${p.n} tầng thì quay về ngược dấu, nên phải đi hai vòng mới đủ một chu kỳ.`, `An edge returns inverted after ${p.n} stages, so one full period takes two trips around the ring.`),
  };
  CANH.mos_lc = {
    ts: [ts("L", "L", 5e-9, 1e-9, 2e-8, "H", LOG), ts("C", "C", 5e-13, 1e-13, 2e-12, "F", LOG), ts("RP", "RP", 1e3, 100, 5e3, "Ω", LOG), ts("I", "ISS", 1e-3, 2e-4, 4e-3, "A", LOG), WL(100)],
    f0: (p) => 1 / (2 * PI * sqrt(p.L * p.C)), gm: (p) => sqrt(kWL(p) * 2 * p.I),
    mach: (p) => `CC VDD 5,0 V=1.8\nW 5,0 13,0\nL L 5,0 5,4 L=${p.L} t\nL L 13,0 13,4 L=${p.L}\nW 5,4 5,9\nW 13,4 13,9\nC C/2 5,4 13,4 C=${p.C / 2}\nR 2RP 5,6 13,6 R=${2 * p.RP}\nN M1 7,11 trai k=${2 * kWL(p)} vt=0.5\nN M2 11,11 k=${2.04 * kWL(p)} vt=0.5\nW 5,8 11,8 11,11\nW 13,9 7,9 7,11\nW 5,13 13,13\nI ISS 9,13 9,17 dau=${p.I * 0.8} buoc=${p.I} luc=0\nGND 9,17\nNUT X 5,7 t\nNUT Y 13,7`,
    quaDo(p) { return [30 / this.f0(p), 2700]; },
    doThi: (kq) => [theoT(kq, T("Dao động lớn dần rồi ổn định; hai nút ngược pha", "The oscillation grows, then settles; the two nodes are in antiphase"), [["VX", "X"], ["VY", "Y"]])],
    soSanh(kq, p) { const d = kq.v("X").map((v, i) => v - kq.v("Y")[i]), n = d.length, co = dinh(d.slice(-200)) > 0.05, t = []; for (let u = kq.t[Math.round(n * 0.6)]; t.length < 9;) { const x = qua(kq.t, d, 0, u, 1); if (!Number.isFinite(x)) break; t.push(x); u = x * 1.0001; } return [["gm·RP", this.gm(p) * p.RP, this.gm(p) * p.RP >= 1 ? T("≥ 1: tự dao động", "≥ 1: it oscillates") : T("< 1: tắt dần", "< 1: it dies out"), ""], ["f = 1/(2π√(LC))", this.f0(p), co && t.length > 1 ? (t.length - 1) / (t.at(-1) - t[0]) : T("không dao động", "no oscillation"), "Hz"], [T("Biên độ đỉnh-đỉnh của VX", "Peak-to-peak VX"), "–", dinh(kq.v("X").slice(-200)), "V"]]; },
    bao(kq, p) { return this.gm(p) * p.RP >= 1 ? T("Cặp transistor bắt chéo tạo điện trở âm −1/gm mỗi bên, đủ bù tổn hao RP của khung cộng hưởng.", "The cross-coupled pair gives a negative resistance −1/gm per side, enough to cancel the tank loss RP.") : T("Độ lợi vòng nhỏ hơn 1: khung cộng hưởng chỉ rung rồi tắt. Tăng RP hoặc ISS.", "Loop gain is below 1: the tank rings and dies. Raise RP or ISS."); },
  };
  CANH.mos_pll = {
    ts: [ts("Rp", "RP", 1400, 0, 5000, "Ω", { buoc: 100 }), ts("Cp", "CP", 1e-10, 2e-11, 1e-9, "F", LOG), ts("Ip", "IP", 1e-4, 2e-5, 5e-4, "A", LOG), ts("Kv", "KVCO/2π", 1e8, 2e7, 5e8, "Hz/V", LOG)],
    wn: (p) => sqrt(p.Ip * p.Kv / p.Cp), ze(p) { return p.Rp / 2 * sqrt(p.Ip * p.Cp * p.Kv); },
    mach: (p) => `V φin 0,4 0,8 buoc=1 dau=0 luc=0 nhan=1_rad\nGND 0,8\nNUT vao 0,4 g an nhan=_\nG ICP 5,8 5,4 gm=${p.Ip / 2 / PI} cp=vao cn=ra nhan=IP/2π·(φin−φout)\nGND 5,8\nW 5,4 5,3 14,3 14,4\nR RP 14,4 14,8 R=${p.Rp + 0.01}\nC CP 14,8 14,12 C=${p.Cp}\nGND 14,12\nNUT Vc 9,3 g\nG VCO 22,8 22,4 gm=${2 * PI * p.Kv * 1e-9} cp=Vc nhan=KVCO·Vc t\nGND 22,8\nW 22,4 22,3 26,3 26,4\nC ∫ 26,4 26,8 C=1n nhan=_\nGND 26,8\nW 26,3 28,3\nNUT ra 28,3 nhan=φout an`,
    quaDo(p) { const z = this.ze(p); return [(z < 0.15 ? 40 : 14 / max(1, 1 / max(z, 0.4)) + 14) / this.wn(p), 1500, { ghi: 2 }]; },
    ham(p) { const w = this.wn(p), z = this.ze(p); return (t) => { if (abs(z - 1) < 1e-6) return 1 - Math.exp(-w * t) * (1 - w * t); if (z < 1) { const d = sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * w * t) - z / d * Math.sin(d * w * t)); } const d = sqrt(z * z - 1), a = w * (z + d), b = w * (z - d); return 1 - (a * Math.exp(-a * t) - b * Math.exp(-b * t)) / (a - b); }; },
    doThi(kq, p) { const f = this.ham(p); return [theoT(kq, T("Pha đầu ra đuổi theo bước nhảy pha 1 rad", "The output phase chases a 1 rad phase step"), [["φout", "ra"], ["φin", kq.t.map(() => 1)]], "rad"), theoT(kq, T("Điện áp điều khiển VCO", "VCO control voltage"), [["Vc", "Vc", 2]])]; },
    soSanh(kq, p) { const f = this.ham(p), ra = kq.v("ra"); return [["ωn = √(IP·KVCO/(2π·CP))", this.wn(p), "–", "rad/s"], ["ζ = (RP/2)·√(IP·CP·KVCO/2π)", this.ze(p), "–", ""], [T("Đỉnh của φout theo nghiệm bậc hai", "Peak of φout from the second-order solution"), max(...kq.t.map(f)), max(...ra), "rad"], [T("φout ở giữa đồ thị", "φout halfway through the plot"), f(kq.t[Math.floor(ra.length / 2)]), ra[Math.floor(ra.length / 2)], "rad"]]; },
    bao(kq, p) { const z = this.ze(p); return z < 0.05 ? T("RP = 0: hai khâu tích phân trong vòng, không có gì hãm. Pha dao động mãi.", "RP = 0: two integrators in the loop and nothing to damp it. The phase rings for ever.") : z < 0.5 ? T("ζ nhỏ: pha vọt lố và rung lâu trước khi khoá. Tăng RP.", "Small ζ: the phase overshoots and rings before it locks. Raise RP.") : T("Vòng khoá êm: sai pha về 0 và Vc trở lại giá trị ứng với tần số vào.", "The loop locks cleanly: the phase error goes to 0 and Vc returns to the value for the input frequency."); },
  };
  CANH.mos_tu_ck = {
    ts: [ts("vi", "Vin", 0.5, -1, 1, "V", { buoc: 0.05 }), ts("C1", "C1", 1e-12, 2e-13, 5e-12, "F", LOG), ts("C2", "C2", 1e-11, 3e-12, 5e-11, "F", LOG), ts("f", "fCK", 1e6, 2e5, 5e6, "Hz", LOG)],
    mach: (p) => `V Vin 0,3 0,7 dc=${p.vi}\nGND 0,7\nW 0,3 0,2 1,2\nSW S1 1,2 5,2 f=${p.f} duty=0.45 ron=1k nhan=φ1\nW 5,2 7,2\nC C1 6,3 6,7 C=${p.C1}\nW 6,2 6,3\nGND 6,7\nSW S2 7,2 11,2 f=${p.f} pha=0.5 duty=0.45 ron=1k nhan=φ2\nW 11,2 14,2\nOA U1 14,3 vs=5\nW 14,4 14,5\nGND 14,5\nW 12,2 12,-1 13,-1\nC C2 13,-1 17,-1 C=${p.C2} ic=0\nW 17,-1 19,-1 19,3\nW 18,3 21,3\nNUT ra 21,3\nNUT P 6,2 g`,
    quaDo: (p) => [8 / p.f, 3200, { tuKhong: true, ghi: 4 }],
    doThi: (kq, p) => [theoT(kq, T("Đầu ra đi từng bậc; đường thẳng là mạch tích phân dùng điện trở 1/(C1·fCK)", "The output moves in steps; the straight line is an integrator with a resistor 1/(C1·fCK)"), [["Vout", "ra"], [T("dùng điện trở", "with a resistor"), kq.t.map((t) => max(-5, min(5, -p.vi * p.C1 * p.f / p.C2 * t)))]]), theoT(kq, T("Điện áp trên C1", "Voltage on C1"), [["VC1", "P", 2]])],
    soSanh: (kq, p) => { const o = kq.v("ra"), i = (c) => kq.t.findIndex((t) => t >= (c + 0.99) / p.f), bh = abs(o[i(6)]) > 4.9; return [[T("Mỗi chu kỳ ΔVout = −Vin·C1/C2", "Each cycle ΔVout = −Vin·C1/C2"), -p.vi * p.C1 / p.C2, bh ? T("bão hoà", "saturated") : (o[i(5)] - o[i(1)]) / 4, "V"], [T("Điện trở tương đương 1/(C1·fCK)", "Equivalent resistance 1/(C1·fCK)"), 1 / p.C1 / p.f, bh || !p.vi ? "–" : -p.vi * 4 / p.f / p.C2 / (o[i(5)] - o[i(1)]), "Ω"]]; },
    bao: () => T("φ1 nạp C1 tới Vin, φ2 đổ hết điện tích đó sang C2. Hai công tắc không bao giờ đóng cùng lúc.", "φ1 charges C1 to Vin, φ2 dumps that charge onto C2. The two switches are never closed together."),
  };
  return CANH;
})();
