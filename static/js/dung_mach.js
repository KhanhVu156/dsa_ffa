// Khung dựng mạch: người học đặt linh kiện và nối dây trên lưới. Bản gốc của mạch là chữ (cùng cú pháp với mach.js), hình và kết quả đều dựng từ chữ đó.
const dungMach = (() => {
  const RONG = 44, CAO = 24, U = 20, TOI_DA = 120, KHOA = "nhap-dung-mach";
  const so = (ten, dv, them = {}) => ({ ten, dv, min: 0, ...them });
  const F = so(T("Tần số", "Frequency"), "Hz"), BAT = { min: -Infinity };
  // loai: dòng lệnh của mach.js; hai: có hai chân kéo được; d: giá trị lúc mới đặt; o: các ô sửa được. min: phải lớn hơn (không kể hai đầu với duty)
  const MAY = {
    R: { loai: "R", ten: T("Điện trở", "Resistor"), hai: 1, d: { R: "1k" }, o: { R: so(T("Điện trở", "Resistance"), "Ω") } },
    C: { loai: "C", ten: T("Tụ điện", "Capacitor"), hai: 1, d: { C: "1u" }, o: { C: so(T("Điện dung", "Capacitance"), "F") } },
    L: { loai: "L", ten: T("Cuộn cảm", "Inductor"), hai: 1, d: { L: "10m" }, o: { L: so(T("Điện cảm", "Inductance"), "H") } },
    V: { loai: "V", ten: T("Nguồn DC", "DC source"), hai: 1, d: { dc: "9" }, o: { dc: so(T("Điện áp", "Voltage"), "V", BAT) } },
    VS: { loai: "V", ten: T("Nguồn sin", "Sine source"), hai: 1, d: { sin: "5", f: "1k", dc: "0" }, o: { sin: so(T("Biên độ", "Amplitude"), "V"), f: F, dc: so(T("Điện áp nền", "Offset"), "V", BAT) } },
    VX: { loai: "V", ten: T("Nguồn xung", "Square source"), hai: 1, d: { vuong: true, cao: "5", thap: "0", f: "1k", duty: "0.5" }, o: { cao: so(T("Mức cao", "High level"), "V", BAT), thap: so(T("Mức thấp", "Low level"), "V", BAT), f: F, duty: so(T("Phần thời gian ở mức cao", "Duty cycle"), "", { max: 1 }) } },
    I: { loai: "I", ten: T("Nguồn dòng", "Current source"), hai: 1, d: { dc: "1m" }, o: { dc: so(T("Dòng điện", "Current"), "A", BAT) } },
    SW: { loai: "SW", tien: "S", ten: T("Công tắc", "Switch"), hai: 1, d: { dong: true }, o: {} },
    D: { loai: "D", ten: T("Diode", "Diode"), hai: 1, d: {}, o: {} },
    LED: { loai: "D", ten: "LED", hai: 1, d: { nn: "2", is: "1.5e-19", nhan: "LED" }, o: {} },
    Q: { loai: "Q", ten: "NPN", d: { bf: "100" }, o: { bf: so("β", "") } },
    QP: { loai: "QP", tien: "Q", ten: "PNP", d: { bf: "100" }, o: { bf: so("β", "") } },
    N: { loai: "N", tien: "M", ten: "NMOS", d: { vt: "2", k: "50m" }, o: { vt: so(T("Điện áp ngưỡng", "Threshold voltage"), "V"), k: so("k", "A/V²") } },
    P: { loai: "P", tien: "M", ten: "PMOS", d: { vt: "2", k: "50m" }, o: { vt: so(T("Điện áp ngưỡng (độ lớn)", "Threshold voltage (magnitude)"), "V"), k: so("k", "A/V²") } },
    OA: { loai: "OA", tien: "U", ten: "Op-amp", d: { vs: "12" }, o: { vs: so(T("Ngõ ra tới tối đa ±", "Output limit ±"), "V") } },
    GND: { loai: "GND", ten: T("Đất (0 V)", "Ground (0 V)"), d: {}, o: {} },
    NUT: { loai: "NUT", tien: "N", ten: T("Điểm đo", "Probe"), d: {}, o: {} },
  };
  const SUA_DUOC = new Set(["R", "C", "L", "dc", "sin", "f", "cao", "thap", "duty", "nn", "is", "vt", "k", "la", "bf", "va", "vs", "ic", "pha"]), CO = new Set(["vuong", "dong", "trai", "dao"]);
  const VI_DU = [
    [T("Mạch chia áp", "Voltage divider"), "V V1 6,4 6,12 dc=12\nR R1 16,4 16,8 R=2k\nR R2 16,8 16,12 R=1k\nW 6,4 16,4\nW 6,12 16,12\nGND G1 6,12\nNUT ra 16,8"],
    [T("Tụ nạp và xả (RC)", "Charging a capacitor (RC)"), "V V1 6,4 6,12 vuong cao=5 thap=0 f=100 duty=0.5\nR R1 10,4 14,4 R=1k\nC C1 20,4 20,12 C=1u\nW 6,4 10,4\nW 14,4 20,4\nW 6,12 20,12\nGND G1 6,12\nNUT vao 6,4\nNUT ra 20,4"],
    [T("Chỉnh lưu có tụ lọc", "Rectifier with smoothing"), "V V1 6,4 6,12 sin=10 f=50 dc=0\nD D1 10,4 14,4\nC C1 18,4 18,12 C=100u\nR R1 24,4 24,12 R=1k\nW 6,4 10,4\nW 14,4 24,4\nW 6,12 24,12\nGND G1 6,12\nNUT vao 6,4\nNUT ra 24,4"],
    [T("Transistor bật tắt LED", "Transistor switching an LED"), "V V1 4,4 4,16 dc=9\nSW S1 8,6 8,10 dong\nR R2 8,14 12,14 R=10k\nQ Q1 14,14 bf=100\nR R1 16,4 16,8 R=330\nD D1 16,8 16,12 nn=2 is=1.5e-19 nhan=LED\nW 4,4 16,4\nW 8,4 8,6\nW 8,10 8,14\nW 12,14 14,14\nW 4,16 16,16\nGND G1 4,16"],
    [T("Op-amp khuếch đại đảo", "Inverting op amp"), "V V1 4,10 4,16 sin=0.5 f=1k dc=0\nR R1 8,10 12,10 R=1k\nOA U1 16,11 vs=12\nR R2 14,6 20,6 R=10k\nW 4,10 8,10\nW 12,10 16,10\nW 14,10 14,6\nW 20,6 20,11\nW 16,12 16,16\nW 4,16 16,16\nGND G1 4,16\nNUT vao 4,10\nNUT ra 20,11"],
    [T("Mạch RLC dao động tắt dần", "Damped RLC oscillation"), "V V1 6,4 6,12 vuong cao=5 thap=0 f=100 duty=0.5\nR R1 10,4 14,4 R=20\nL L1 16,4 20,4 L=10m\nC C1 24,4 24,12 C=1u\nW 6,4 10,4\nW 14,4 16,4\nW 20,4 24,4\nW 6,12 24,12\nGND G1 6,12\nNUT ra 24,4"],
  ];

  const chu = (p) => [p.loai, p.loai === "W" ? "" : p.ten, ...p.diem.map((q) => q.join()), ...Object.entries(p.d).map(([k, v]) => (v === true ? k : `${k}=${v}`))].filter(Boolean).join(" ");
  const kieu = (p) => (p.loai === "V" ? (p.d.sin ? "VS" : p.d.vuong ? "VX" : "V") : p.loai === "D" && p.d.nhan ? "LED" : p.loai);
  const soCua = (s) => { const m = /^([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)([fpnumkMG]?)$/.exec(s); return m ? +m[1] * ({ f: 1e-15, p: 1e-12, n: 1e-9, u: 1e-6, m: 1e-3, k: 1e3, M: 1e6, G: 1e9 }[m[2]] ?? 1) : NaN; };
  // Chữ người dùng gõ hoặc nhận qua liên kết -> danh sách linh kiện; ném lỗi có số dòng nếu có gì lạ
  function doc(vb) {
    const ds = [], ten = new Set();
    vb.split("\n").forEach((dong, i) => {
      const [loai, ...tu] = dong.trim().split(/\s+/);
      if (!loai) return;
      const loi = (s) => { throw new Error(T("Dòng ", "Line ") + `${i + 1}: ${s}`); };
      if (ds.length >= TOI_DA) loi(T(`tối đa ${TOI_DA} dòng`, `at most ${TOI_DA} lines`));
      const p = { loai, ten: "", diem: [], d: {} };
      for (const w of tu) {
        const m = /^(\d+),(\d+)$/.exec(w), [k, v] = w.split("=");
        if (m) { if (+m[1] > RONG || +m[2] > CAO) loi(T("toạ độ nằm ngoài lưới", "point outside the grid")); p.diem.push([+m[1], +m[2]]); }
        else if (v !== undefined && SUA_DUOC.has(k) && Number.isFinite(soCua(v))) p.d[k] = v;
        else if (v !== undefined && k === "nhan" && /^\w{1,12}$/.test(v)) p.d.nhan = v;
        else if (v === undefined && CO.has(w)) p.d[w] = true;
        else if (v === undefined && !p.ten && !p.diem.length && /^[A-Za-z]\w{0,9}$/.test(w)) p.ten = w;
        else loi(T(`không hiểu “${w}”`, `cannot read “${w}”`));
      }
      if (loai === "W") { if (p.diem.length < 2 || p.ten) loi(T("dây cần ít nhất hai điểm", "a wire needs at least two points")); ds.push(p); return; }
      const c = MAY[loai];
      if (!c || c.loai !== loai) loi(T(`không có linh kiện “${loai}”`, `no component “${loai}”`));
      if (p.diem.length !== (c.hai ? 2 : 1) || c.hai && String(p.diem[0]) === String(p.diem[1])) loi(T(`linh kiện này cần ${c.hai ? "hai điểm khác nhau" : "một điểm"}`, `this component needs ${c.hai ? "two different points" : "one point"}`));
      if (!p.ten || ten.has(p.ten)) loi(T("thiếu tên hoặc tên bị trùng", "missing or repeated name"));
      ten.add(p.ten);
      for (const [k, o] of Object.entries(MAY[kieu(p)].o)) { if (!(k in p.d) && k !== "duty" && !(k === "dc" && p.d.sin)) loi(T("thiếu ", "missing ") + k + "="); if (k in p.d && !hop(o, p.d[k])) loi(k + T(" ngoài khoảng cho phép", " out of range")); }
      ds.push(p);
    });
    return ds;
  }
  const hop = (o, v) => { const x = soCua(v); return Number.isFinite(x) && x > o.min && x < (o.max ?? Infinity) && Math.abs(x) < 1e12; };
  const chan = (p) => (p.loai === "W" ? [p.diem[0], p.diem.at(-1)] : mach.doc(chu(p)).pt[0].diem);
  const duong = (a, b) => (a[0] === b[0] || a[1] === b[1] ? [a, b] : [a, [b[0], a[1]], b]);
  const trong = ([x, y]) => x >= 0 && y >= 0 && x <= RONG && y <= CAO;

  function dung(goc) {
    let ds = [], cu = [], moi = [], chon = -1, congCu = "chon", doc_ = false, keo = null, dau = null, may = null, veLai = () => {};
    const $ = (s) => goc.querySelector(s), nut = (chuHien, ham, lop = "btn-control min-h-9 px-4 py-1.5") => { const b = Object.assign(document.createElement("button"), { type: "button", className: lop, textContent: chuHien }); b.addEventListener("click", ham); return b; };
    goc.innerHTML = `<div class="dm-thanh" role="toolbar" aria-label="${T("Linh kiện", "Components")}"></div><div class="dm-khung"></div>`;
    const thanh = $(".dm-thanh"), khung = $(".dm-khung");
    // ---------- Thanh linh kiện ----------
    const hinhNut = (k) => {
      if (k === "chon") return '<path d="M14,8 L14,30 L20,24 L24,33 L28,31 L24,22 L32,22 Z" fill="currentColor"/>';
      if (k === "W") return machVe.net("M4,30 H20 V10 H40") + '<circle cx="4" cy="30" r="3" fill="currentColor"/><circle cx="40" cy="10" r="3" fill="currentColor"/>';
      const c = MAY[k], tam = { loai: c.loai, ten: "", diem: c.hai ? [[0, 1], [4, 1]] : [[1, k === "GND" ? 1 : 2]], d: { ...c.d } }, p = mach.doc(chu({ ...tam, ten: "x" })).pt[0];
      return `<g>${machVe.ve1(p, 0).replace(/<text[^]*?<\/text>/g, "")}</g>`;
    };
    const khungNho = (k) => (k === "chon" ? "4 0 40 40" : k === "W" ? "-6 0 56 40" : MAY[k].hai ? "10 -2 60 44" : k === "OA" ? "10 -8 100 96" : k === "GND" ? "0 10 40 36" : k === "NUT" ? "10 30 20 20" : "10 -8 66 96");
    for (const [k, ten] of [["chon", T("Chọn, di chuyển", "Select, move")], ["W", T("Dây nối", "Wire")], ...Object.entries(MAY).map(([k, c]) => [k, c.ten])]) {
      const b = nut("", () => datCongCu(k), "dm-lk");
      b.dataset.lk = k;
      b.innerHTML = `<svg viewBox="${khungNho(k)}" aria-hidden="true">${hinhNut(k)}</svg><span>${machVe.thoat(ten)}</span>`;
      thanh.append(b);
    }
    function datCongCu(k) {
      congCu = k; dau = null;
      thanh.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lk === k));
      goc.classList.toggle("dang-dat", k !== "chon");
      phu();
    }

    // ---------- Mạch và lịch sử ----------
    const vanBan = () => ds.map(chu).join("\n");
    const nhoLai = () => { cu.push(vanBan()); if (cu.length > 100) cu.shift(); moi = []; };
    function xong() {
      try { localStorage.setItem(KHOA, vanBan()); } catch {}
      if (document.activeElement !== oChu) oChu.value = vanBan();
      nutLui.disabled = !cu.length; nutToi.disabled = !moi.length;
      may.tinhLai();
      bangSua();
    }
    const thay = (vb) => { ds = doc(vb); chon = -1; };
    const lui = (tu, sang) => { if (!tu.length) return; sang.push(vanBan()); thay(tu.pop()); xong(); };
    const tenMoi = (k) => { const t = MAY[k].tien ?? MAY[k].loai[0]; let i = 1; while (ds.some((p) => p.ten === t + i)) i++; return t + i; };
    // Đổi một linh kiện rồi kéo các đầu dây đang gắn vào chân của nó theo
    function doiChan(p, ham) {
      const truoc = chan(p), sao = { diem: p.diem, d: { ...p.d } };
      ham();
      const sau = chan(p);
      if (!sau.every(trong)) { Object.assign(p, sao); return false; }
      if (p.loai !== "W") for (const w of ds) {
        if (w.loai !== "W") continue;
        const dauDay = [w.diem[0], w.diem.at(-1)], m = dauDay.map((q) => { const i = truoc.findIndex((c) => String(c) === String(q)); return i < 0 ? q : sau[i]; });
        if (m.some((q, i) => q !== dauDay[i])) w.diem = duong(...m);
      }
      ds = ds.filter((w) => w.loai !== "W" || String(w.diem[0]) !== String(w.diem.at(-1)));     // hai chân vừa trùng nhau thì bỏ sợi dây dài 0
      chon = ds.indexOf(p);
      return true;
    }
    function xoay() {
      const p = ds[chon];
      if (!p || p.loai === "W" || p.loai === "GND" || p.loai === "NUT") return;
      nhoLai();
      const c = MAY[kieu(p)], [a, b] = p.diem;
      const ok = doiChan(p, () => {
        if (c.hai) p.diem = [a, [a[0] - (b[1] - a[1]), a[1] + (b[0] - a[0])]];
        else { const k = p.loai === "OA" ? "dao" : "trai"; if (p.d[k]) delete p.d[k]; else p.d[k] = true; }
      }) || c.hai && doiChan(p, () => { p.diem = [b, a]; });       // sát mép lưới thì đảo hai đầu
      if (!ok) cu.pop();
      xong();
    }
    function xoa() { if (!ds[chon]) return; nhoLai(); ds.splice(chon, 1); chon = -1; xong(); }

    // ---------- Cảnh cho machVe ----------
    const DAI = [[0, T("Tự động", "Auto")], [1e-5, "10 µs"], [1e-4, "100 µs"], [1e-3, "1 ms"], [1e-2, "10 ms"], [0.1, "100 ms"], [1, "1 s"], [10, "10 s"]];
    const tuDong = () => {
      const lay = (l, k) => ds.filter((p) => p.loai === l).map((p) => soCua(p.d[k])), tong = (a) => a.reduce((x, y) => x + y, 0), f = ds.flatMap((p) => (p.d.f ? [soCua(p.d.f)] : []));
      if (f.length) return 4 / Math.min(...f);
      const [R, C, L] = [lay("R", "R"), lay("C", "C"), lay("L", "L")];
      if (!C.length && !L.length) return 1e-3;
      return Math.min(1e3, Math.max(1e-9, 5 * tong(R) * tong(C), L.length ? 5 * tong(L) / (Math.min(...R, 1e6)) : 0, 10 * Math.sqrt(tong(L) * tong(C))));
    };
    const hoChan = (ban) => {
      const dem = new Map(), ra = new Set();
      ban.pt.forEach((p) => p.loai !== "NUT" && p.nut.forEach((n) => dem.set(n, (dem.get(n) ?? 0) + 1)));
      ban.pt.forEach((p) => p.loai !== "NUT" && p.loai !== "GND" && p.nut.forEach((n, i) => { if (n >= 0 && dem.get(n) < 2 && !(p.loai === "OA" && i === 2)) ra.add(p.ten); }));
      return [...ra];
    };
    const nhacNho = (ban) => {
      if (!ds.length) return T("Lưới đang trống. Chọn một linh kiện ở trên rồi bấm lên lưới, hoặc mở một mạch mẫu.", "The grid is empty. Pick a component above and click the grid, or open a sample circuit.");
      if (!ds.some((p) => p.loai === "GND")) return T("Mạch cần một ký hiệu đất: đó là chỗ có điện áp 0 V để đo các chỗ khác.", "The circuit needs a ground symbol: that is the 0 V point every other voltage is measured from.");
      const ho = hoChan(ban);
      return ho.length ? T("Còn chân chưa nối: ", "Pins left unconnected: ") + ho.join(", ") + "." : "";
    };
    const thoiGian = { ten: T("Thời gian", "Time"), dv: "s" };
    const CANH = {
      ten: T("Mạch bạn đang dựng", "The circuit you are building"),
      ts: [{ k: "dai", ten: T("Thời gian xem", "Time window"), v: 0, chon: DAI }, { k: "khong", ten: T("Lúc bắt đầu", "At the start"), v: 1, chon: [[1, T("Tụ và cuộn cảm chưa có năng lượng", "Capacitors and inductors empty")], [0, T("Mạch đã ổn định", "Circuit already settled")]] }],
      mach: vanBan, giay: 6,
      quaDo: (p) => [p.dai || tuDong(), 800, { tuKhong: !!p.khong }],
      sua: (o, ban) => { veLai = () => phuLen(o, ban); veLai(); },
      bao: () => nhacNho(mach.doc(vanBan())),
      loi: (ban) => nhacNho(ban) || T("Không giải được mạch này. Kiểm tra xem nguồn áp có bị nối tắt bằng dây, hoặc hai nguồn áp có mắc song song không.", "This circuit has no solution. Check whether a voltage source is shorted by a wire, or two voltage sources are in parallel."),
      doThi: (kq, p, m, ban) => {
        const ra = [], diem = ban.pt.filter((q) => q.loai === "NUT").slice(0, 4), p1 = ds[chon];
        if (diem.length) ra.push({ ten: T("Điện áp tại các điểm đo", "Voltage at the probes"), theoT: true, x: thoiGian, y: { dv: "V" }, duong: diem.map((q, i) => ({ ten: q.ten === "ra" ? "Vout" : q.ten, x: kq.t, y: kq.v(q.ten), mau: i })) });
        if (p1 && MAY[kieu(p1)]?.hai) ra.push({ ten: T("Dòng qua ", "Current through ") + p1.ten, theoT: true, x: thoiGian, y: { dv: "A" }, duong: [{ ten: p1.ten, x: kq.t, y: kq.dong(p1.ten), mau: 1 }] });
        return ra;
      },
      buoc: (j, kq) => {
        const x = kq.x[j], V = (n) => (n < 0 ? 0 : x[n]);
        oDo.querySelector("tbody").replaceChildren(...kq.pt.flatMap((p, i) => {
          if (p.nut.length !== 2) return [];
          const u = V(p.nut[0]) - V(p.nut[1]), a = kq.i[j][i], tr = document.createElement("tr");
          for (const s of [p.ten, mach.gon(Math.abs(u) < 1e-9 ? 0 : u, "V"), mach.gon(Math.abs(a) < 1e-11 ? 0 : a, "A"), mach.gon(Math.abs(u * a) < 1e-14 ? 0 : u * a, "W")]) { const td = document.createElement("td"); td.className = "font-mono"; td.textContent = s; tr.append(td); }
          return [tr];
        }));
        oDo.querySelector("caption").textContent = T("Số đo tại t = ", "Readings at t = ") + mach.gon(kq.t[j], "s");
      },
    };

    // ---------- Lớp phủ: lưới, vùng bấm, khung chọn ----------
    const hop4 = (p) => {
      const c = chan(p), xs = c.map((q) => q[0]), ys = c.map((q) => q[1]);
      const [l, t, r, b] = { GND: [0.6, 0.2, 0.6, 0.9], NUT: [0.4, 1.1, 1.6, 0.3], Q: [0, 0, 0.8, 0], QP: [0, 0, 0.8, 0], N: [0, 0, 0.8, 0], P: [0, 0, 0.8, 0], OA: [0, 1, 0, 1] }[p.loai] ?? [0.7, 0.7, 0.7, 0.7];
      const [x0, y0, x1, y1] = [Math.min(...xs) - l, Math.min(...ys) - t, Math.max(...xs) + r, Math.max(...ys) + b];
      return [x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U];
    };
    let nenSvg = null, lop = null;
    function phuLen(o, ban) {
      nenSvg = o.querySelector("svg");
      nenSvg.setAttribute("viewBox", `-16 -24 ${RONG * U + 32} ${CAO * U + 44}`);
      nenSvg.setAttribute("style", "min-width:760px");
      nenSvg.setAttribute("tabindex", "0");
      nenSvg.setAttribute("role", "application");
      nenSvg.setAttribute("aria-label", T("Lưới dựng mạch. Dùng phím mũi tên để dời linh kiện đang chọn, R để xoay, Delete để xoá. Có thể sửa mạch bằng chữ ở mục bên dưới.", "Circuit grid. Arrow keys move the selected component, R rotates it, Delete removes it. You can also edit the circuit as text below."));
      nenSvg.insertAdjacentHTML("afterbegin", `<defs><pattern id="dm-luoi" width="${U}" height="${U}" patternUnits="userSpaceOnUse" x="${-U / 2}" y="${-U / 2}"><circle cx="${U / 2}" cy="${U / 2}" r="1.1" class="dm-cham"/></pattern></defs><rect x="${-U / 2}" y="${-U / 2}" width="${(RONG + 1) * U}" height="${(CAO + 1) * U}" fill="url(#dm-luoi)"/>`);
      nenSvg.insertAdjacentHTML("beforeend", '<g class="dm-phu"></g>');
      lop = nenSvg.lastElementChild;
      phu();
    }
    function phu(tam = "") {
      if (!lop) return;
      const vungDay = ds.map((p, i) => (p.loai === "W" ? `<path data-i="${i}" class="dm-vung day" d="M${p.diem.map((q) => q.map((v) => v * U).join()).join(" L")}"/>` : "")).join("");
      const vungLk = ds.map((p, i) => { if (p.loai === "W") return ""; const [x, y, w, h] = hop4(p); return `<rect data-i="${i}" class="dm-vung" x="${x}" y="${y}" width="${w}" height="${h}" rx="6"/>`; }).join("");
      const p = ds[chon], vien = !p ? "" : p.loai === "W" ? `<path class="dm-chon" d="M${p.diem.map((q) => q.map((v) => v * U).join()).join(" L")}"/>` : (([x, y, w, h]) => `<rect class="dm-chon" x="${x - 3}" y="${y - 3}" width="${w + 6}" height="${h + 6}" rx="8"/>`)(hop4(p));
      const cacChan = new Map(ds.flatMap(chan).map((q) => [String(q), q]));
      lop.innerHTML = vungDay + vungLk + vien + [...cacChan.values()].map(([x, y]) => `<circle class="dm-chan" data-chan="${x},${y}" cx="${x * U}" cy="${y * U}" r="8"/>`).join("") + tam;
      nenSvg.style.touchAction = congCu === "chon" ? "auto" : "none";
    }

    // ---------- Chuột, chạm ----------
    const o_ = (e) => {
      const m = nenSvg.getScreenCTM(), x = (e.clientX - m.e) / m.a / U, y = (e.clientY - m.f) / m.d / U;
      return [Math.min(RONG, Math.max(0, Math.round(x))), Math.min(CAO, Math.max(0, Math.round(y)))];
    };
    const veTam = (diem) => `<path class="dm-tam" d="M${diem.map((q) => q.map((v) => v * U).join()).join(" L")}"/>`;
    const dauCuoi = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1]; b = Math.abs(dx) >= Math.abs(dy) ? [b[0], a[1]] : [a[0], b[1]]; if (Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]) < 2) b = doc_ ? [a[0], a[1] + 4] : [a[0] + 4, a[1]]; return trong(b) ? [a, b] : [[2 * a[0] - b[0], 2 * a[1] - b[1]], a]; };
    function them(k, diem) {
      nhoLai();
      if (k === "W") ds.push({ loai: "W", ten: "", diem, d: {} });
      else { ds.push({ loai: MAY[k].loai, ten: tenMoi(k), diem, d: { ...MAY[k].d } }); if (!chan(ds.at(-1)).every(trong)) { ds.pop(); cu.pop(); return; } chon = ds.length - 1; datCongCu("chon"); }
      xong();
    }
    khung.addEventListener("pointerdown", (e) => {
      if (!nenSvg?.contains(e.target) || e.button) return;
      const q = o_(e), oChan = e.target.dataset.chan, i = e.target.dataset.i;
      if (congCu === "chon" && oChan === undefined) {
        const truoc = chon;
        chon = i === undefined ? -1 : +i;
        if (i !== undefined) keo = { kieu: "doi", tu: q, den: q };
        if (chon !== truoc) { phu(); bangSua(); }
      } else if (congCu === "chon" || congCu === "W") { keo = { kieu: "day", tu: dau ?? q, tiep: !!dau }; dau = null; }
      else keo = { kieu: "dat", tu: q, den: q };
      if (keo) { nenSvg.focus({ preventScroll: true }); try { khung.setPointerCapture(e.pointerId); } catch {} e.preventDefault(); }
    });
    khung.addEventListener("pointermove", (e) => {
      if (!nenSvg) return;
      const q = o_(e);
      if (!keo) { if (dau) phu(veTam(duong(dau, q))); return; }
      keo.den = q;
      if (keo.kieu === "day") phu(veTam(duong(keo.tu, q)));
      else if (keo.kieu === "dat") phu(MAY[congCu].hai ? veTam(dauCuoi(keo.tu, q)) : `<circle class="dm-tam" cx="${q[0] * U}" cy="${q[1] * U}" r="8"/>`);
      else { const v = lop.querySelector(".dm-chon"); if (v) v.setAttribute("transform", `translate(${(q[0] - keo.tu[0]) * U} ${(q[1] - keo.tu[1]) * U})`); }
    });
    khung.addEventListener("pointercancel", () => { keo = null; phu(); });
    khung.addEventListener("pointerup", (e) => {
      if (!keo) return;
      const k = keo, q = o_(e), dx = q[0] - k.tu[0], dy = q[1] - k.tu[1];
      keo = null;
      if (k.kieu === "day") {
        if (!dx && !dy) { if (k.tiep) dau = null; else { dau = q; if (congCu === "chon") { congCu = "W"; datCongCu("W"); dau = q; } } phu(); return; }      // bấm một cái: chờ cái bấm thứ hai làm đầu kia
        them("W", duong(k.tu, q));
      } else if (k.kieu === "dat") them(congCu, MAY[congCu].hai ? dauCuoi(k.tu, q) : [q]);
      else if (dx || dy) dich(dx, dy);
    });
    function dich(dx, dy) {
      const p = ds[chon];
      if (!p) return;
      nhoLai();
      const doi = () => { p.diem = p.diem.map(([x, y]) => [x + dx, y + dy]); };
      if (!doiChan(p, doi)) cu.pop();
      xong();
    }
    document.addEventListener("keydown", (e) => {
      if (e.target.closest("input, textarea, select") || !goc.contains(e.target) && e.target !== document.body) return;
      const k = e.key.toLowerCase(), m = { arrowleft: [-1, 0], arrowright: [1, 0], arrowup: [0, -1], arrowdown: [0, 1] }[k];
      if (e.ctrlKey || e.metaKey) { if (k === "z") { e.shiftKey ? lui(moi, cu) : lui(cu, moi); e.preventDefault(); } else if (k === "y") { lui(moi, cu); e.preventDefault(); } return; }
      if (k === "escape") { keo = null; chon = -1; datCongCu("chon"); bangSua(); }
      else if (k === "delete" || k === "backspace") { if (ds[chon]) { xoa(); e.preventDefault(); } }
      else if (k === "r") { if (ds[chon]) xoay(); else doc_ = !doc_; }
      else if (k === "w") datCongCu("W");
      else if (m && ds[chon] && e.target === nenSvg) { dich(...m); nenSvg.focus({ preventScroll: true }); e.preventDefault(); }
    });

    // ---------- Bảng sửa linh kiện ----------
    const oSua = document.createElement("div"); oSua.className = "dm-sua";
    function bangSua() {
      const p = ds[chon];
      oSua.replaceChildren();
      if (!p) { oSua.append(Object.assign(document.createElement("p"), { className: "dm-nhac", textContent: T("Bấm vào một linh kiện để đổi giá trị. Kéo từ một chân sang chân khác để nối dây.", "Click a component to change its value. Drag from one pin to another to wire them.") })); return; }
      const c = MAY[kieu(p)];
      const oNhap = (nhan, gt, dv, dat) => {
        const l = document.createElement("label"), i = Object.assign(document.createElement("input"), { className: "field font-mono", value: gt, autocomplete: "off", spellcheck: false, maxLength: 12 });
        l.append(Object.assign(document.createElement("span"), { textContent: nhan + (dv ? ` (${dv})` : "") }), i);
        i.addEventListener("change", () => { const ok = dat(i.value.trim().replace(",", ".").replace(/[µμ]/g, "u").replace(/\s|[ΩFHVA]|Hz$/g, "")); i.setAttribute("aria-invalid", !ok); });
        oSua.append(l);
      };
      if (p.loai === "W") oSua.append(Object.assign(document.createElement("b"), { textContent: T("Dây nối", "Wire") }));
      else {
        oNhap(T("Tên", "Name"), p.ten, "", (v) => { if (!/^[A-Za-z]\w{0,9}$/.test(v) || ds.some((q) => q !== p && q.ten === v)) return false; nhoLai(); p.ten = v; xong(); return true; });
        for (const [k, o] of Object.entries(c.o)) oNhap(o.ten, p.d[k] ?? "0", o.dv, (v) => { if (!hop(o, v)) return false; nhoLai(); p.d[k] = v; xong(); return true; });
      }
      if (p.loai === "SW") oSua.append(nut(p.d.dong ? T("Mở công tắc", "Open the switch") : T("Đóng công tắc", "Close the switch"), () => { nhoLai(); if (p.d.dong) delete p.d.dong; else p.d.dong = true; xong(); }));
      if (!["W", "GND", "NUT"].includes(p.loai)) oSua.append(nut(c.hai ? T("Xoay", "Rotate") : T("Lật", "Flip"), xoay));
      oSua.append(nut(T("Xoá", "Delete"), xoa, "btn-control btn-danger min-h-9 px-4 py-1.5"));
    }

    // ---------- Hàng nút, chữ ----------
    const oDo = document.createElement("div"); oDo.className = "mach-bang dm-do";
    oDo.innerHTML = `<table class="tbl"><caption></caption><thead><tr>${[T("Linh kiện", "Component"), T("Điện áp", "Voltage"), T("Dòng điện", "Current"), T("Công suất nhận", "Power absorbed")].map((s) => `<th>${s}</th>`).join("")}</tr></thead><tbody></tbody></table>`;
    const hang = document.createElement("div"); hang.className = "dm-hang";
    const mau = document.createElement("select"); mau.id = "dm-mau"; mau.className = "field";
    mau.append(new Option(T("Mở mạch mẫu…", "Open a sample…"), ""), ...VI_DU.map(([t], i) => new Option(t, i)));
    const nhanMau = Object.assign(document.createElement("label"), { className: "sr-only", htmlFor: "dm-mau", textContent: T("Mở mạch mẫu", "Open a sample circuit") });
    mau.addEventListener("change", () => { if (mau.value === "") return; nhoLai(); thay(VI_DU[mau.value][1]); xong(); });
    const nutLui = nut(T("Hoàn tác", "Undo"), () => lui(cu, moi)), nutToi = nut(T("Làm lại", "Redo"), () => lui(moi, cu));
    const nutChep = nut(T("Chép liên kết", "Copy link"), async () => {
      const url = `${location.origin}${location.pathname}#m=${encodeURIComponent(vanBan())}`;
      try { await navigator.clipboard.writeText(url); nutChep.textContent = T("Đã chép", "Copied"); } catch { prompt(T("Chép liên kết này:", "Copy this link:"), url); }
      setTimeout(() => { nutChep.textContent = T("Chép liên kết", "Copy link"); }, 2000);
    });
    hang.append(nhanMau, mau, nutLui, nutToi, nut(T("Xoá hết", "Clear all"), () => { if (!ds.length) return; nhoLai(); thay(""); xong(); }), nutChep);
    const ct = document.createElement("details"); ct.className = "dm-chu";
    ct.innerHTML = `<summary>${T("Sửa mạch bằng chữ", "Edit the circuit as text")}</summary><p>${T("Mỗi dòng một linh kiện: loại, tên, toạ độ các chân, giá trị. Ví dụ <code>R R1 10,4 14,4 R=1k</code>; dây là <code>W 6,4 10,4</code>. Tiền tố: f p n u m k M G.", "One component per line: type, name, pin positions, values. For example <code>R R1 10,4 14,4 R=1k</code>; a wire is <code>W 6,4 10,4</code>. Prefixes: f p n u m k M G.")}</p><textarea class="field" rows="10" spellcheck="false" aria-label="${T("Mạch viết bằng chữ", "The circuit as text")}"></textarea><p role="status"></p>`;
    const oChu = ct.querySelector("textarea"), oLoi = ct.querySelector("[role=status]");
    oChu.addEventListener("change", () => { try { const moiDs = doc(oChu.value); nhoLai(); ds = moiDs; chon = -1; oLoi.textContent = ""; xong(); } catch (e) { oLoi.textContent = e.message; } });

    // ---------- Khởi động ----------
    const nap = (vb) => { try { thay(vb); return ds.length > 0; } catch { return false; } };
    addEventListener("hashchange", () => location.reload());      // dán liên kết của mạch khác vào đúng thẻ đang mở
    const tuLink = () => { try { return location.hash.startsWith("#m=") ? decodeURIComponent(location.hash.slice(3)).slice(0, 8000) : ""; } catch { return ""; } };
    let luu = ""; try { luu = localStorage.getItem(KHOA) ?? ""; } catch {}
    const lk = tuLink();
    if (lk) history.replaceState(null, "", location.pathname + location.search);        // tải lại trang thì mở bản đang sửa, không quay về bản trong liên kết
    if (!nap(lk) && !nap(luu)) nap(VI_DU[0][1]);
    may = machVe.dung(khung, CANH);
    khung.querySelector(".mach-hinh").before(hang);
    khung.querySelector(".mach-hinh").after(oSua);
    khung.append(oDo, ct);
    datCongCu("chon");
    xong();
    return { vanBan, thay: (vb) => { nhoLai(); thay(vb); xong(); }, chon: (i) => { chon = i; may.tinhLai(); bangSua(); } };
  }
  return { dung, doc, chu, VI_DU, MAY };
})();
