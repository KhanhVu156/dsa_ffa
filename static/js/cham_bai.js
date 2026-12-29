// Trang bài tập: chấm mã Python chạy trong trình duyệt, hoặc so output dán vào từ chương trình viết bằng ngôn ngữ bất kỳ.
const chamBai = (() => {
  const SO = /^-?\d*\.?\d+(e[-+]?\d+)?$/i;
  function cungTu(mong, nhan) {
    if (mong === nhan) return true;
    if (!mong.includes(".") || !SO.test(mong) || !SO.test(nhan)) return false;
    // số thực: lệch một đơn vị ở chữ số cuối được yêu cầu vẫn tính là đúng
    return Math.abs(mong - nhan) <= Math.max(1.5 * 10 ** -(mong.length - mong.indexOf(".") - 1), Math.abs(mong) * 1e-6);
  }
  // null nếu khớp; ngược lại {dong, mong, nhan} của dòng khác đầu tiên (dong đếm từ 1)
  function soSanh(mong, nhan, khoangTrang) {
    const tach = (s) => s.replace(/\r/g, "").replace(/\s+$/, "").split("\n");
    const a = tach(mong), b = tach(nhan);
    for (let i = 0; i < Math.max(a.length, b.length); i++) {
      const x = (a[i] ?? "").trimEnd(), y = (b[i] ?? "").trimEnd();
      const u = x.split(/\s+/).filter(Boolean), v = y.split(/\s+/).filter(Boolean);
      const khop = i < a.length && i < b.length && (khoangTrang ? x === y : u.length === v.length && u.every((t, k) => cungTu(t, v[k])));
      if (!khop) return { dong: i + 1, mong: i < a.length ? x : null, nhan: i < b.length ? y : null };
    }
    return null;
  }
  return { soSanh };
})();

const KHUNG_MA = {
  c: `#include <stdio.h>

int main(void) {
    
    return 0;
}
`,
  rs: `use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    
}
`,
  cpp: `#include <bits/stdc++.h>
using namespace std;

int main() {
    
    return 0;
}
`,
};

// Ô soạn mã #ma (nhớ bản nháp, tô màu) và máy chạy trong Web Worker; dùng ở trang bài tập và trang CTF.
// han: số mili giây cho mỗi lần chạy. khungSql: khung chạy khi chọn ngôn ngữ SQL (trang trình biên dịch).
// urlWorker: {py, c, rs}. khung: {loai, ma} khi bài làm là SQL, lệnh Git hay Dockerfile (xem bai_tap_it.py). Trang có nhóm nút #ngon-ngu thì chọn được Python, C, C++, Rust; không có thì chỉ Python.
// Phím trong ô soạn mã: Tab lùi vào, Enter giữ lề. nn() trả về ngôn ngữ, rỗng thì không tự lùi thêm sau dấu mở khối
function phimSoan(o, nn) {
  let thoat = false;                       // Esc rồi Tab để rời ô soạn mã bằng bàn phím
  o.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { thoat = true; return; }
    if (e.key === "Tab" && !e.shiftKey && !thoat) {
      e.preventDefault();
      o.setRangeText("    ", o.selectionStart, o.selectionEnd, "end");
      o.dispatchEvent(new Event("input"));
    } else if (e.key === "Enter" && !e.isComposing && !e.ctrlKey && !e.metaKey) {
      const dong = o.value.slice(o.value.lastIndexOf("\n", o.selectionStart - 1) + 1, o.selectionStart);
      e.preventDefault();
      o.setRangeText("\n" + dong.match(/^ */)[0] + (nn() && (nn() === "py" ? /:\s*$/ : /\{\s*$/).test(dong) ? "    " : ""), o.selectionStart, o.selectionEnd, "end");
      o.dispatchEvent(new Event("input"));
    }
    if (e.key !== "Shift") thoat = false;
  });
}
function oSoanMa({ khoa, urlWorker, chu, khung, khungSql, han: HAN = 5000 }) {
  const o = document.getElementById("ma"), nhom = document.getElementById("ngon-ngu"), HAN_DICH = 60000;
  const doc = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const ghi = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  const nhap = () => "nhap-" + khoa + (nn === "py" ? "" : "-" + nn), banDau = () => (nn === "rs" && o.dataset.rs) || (KHUNG_MA[nn] ?? o.defaultValue);
  const nho = nhom && doc("ngon-ngu-ma");
  // Bài nhúng mở sẵn C; người quen viết C++ hay Rust vẫn được giữ ngôn ngữ đó, còn bài Rust luôn mở Rust.
  const goc = nhom?.querySelector(":checked").value ?? "py";
  let nn = { py: ["py", "c", "cpp", "rs"], c: ["cpp", "rs"], rs: [] }[goc].includes(nho) ? nho : goc;
  o.value = doc(nhap()) ?? banDau();
  const ve = toMau.gan(o, () => khung?.loai ?? nn);
  function doi(moi, ma) {
    const khac = moi !== nn;
    nn = moi;
    if (nhom) {
      nhom.querySelector(`[value=${nn}]`).checked = true;
      if (khac) ghi("ngon-ngu-ma", nn);
      document.querySelectorAll("[data-nn]").forEach((e) => (e.hidden = !e.dataset.nn.split(" ").includes(nn)));
    }
    o.value = ma ?? doc(nhap()) ?? banDau();
    if (ma !== undefined) ghi(nhap(), ma);
    ve();
  }
  if (nhom) doi(nn);
  nhom?.addEventListener("change", (e) => doi(e.target.value));
  document.getElementById("ma-lai")?.addEventListener("click", () => { o.value = banDau(); o.dispatchEvent(new Event("input")); });
  o.addEventListener("input", () => ghi(nhap(), o.value));
  phimSoan(o, () => (khung?.loai ? "" : nn));

  const hong = (loi, chiTiet) => Object.assign(new Error(loi), { chiTiet });
  let may = null, san = null, loaiMay = null, huy = null;
  const loaiCan = () => ({ c: "c", cpp: "c", rs: "rs" }[nn] ?? "py");
  function moMay() {
    if (may && loaiMay === loaiCan()) return san;
    tat();
    loaiMay = loaiCan();
    const m = may = new Worker(urlWorker[loaiMay], loaiMay === "c" ? { type: "module" } : {}), loi = ({ c: chu.hongTaiC, rs: chu.hongTaiRs }[loaiMay] ?? chu.hongTai);
    san = new Promise((xong, hongTai) => {
      huy = () => { tat(); hongTai(hong(chu.daDung)); };             // bấm dừng khi còn đang tải
      m.onmessage = ({ data }) => data.san ? xong() : hongTai(hong(loi));
      m.onerror = () => hongTai(hong(loi));
    }).catch((e) => { tat(); throw e; });
    return san;
  }
  function tat() { may?.terminate(); may = null; }
  // Gọi moiTest(i, {ra, loi}) cho từng input; dừng ở test chạy quá HAN mili giây. Lỗi biên dịch: ném Error có chiTiet.
  async function chay(ma, cacVao, moiTest, tep) {
    await moMay();
    await new Promise((xong, nem) => {
      let i = 0, hen;
      huy = () => { clearTimeout(hen); tat(); nem(hong(chu.daDung)); };
      const dat = () => { hen = setTimeout(() => { tat(); moiTest(i, { ra: "", loi: chu.quaLau }); xong(); }, HAN); };
      may.onmessage = ({ data }) => {
        clearTimeout(hen);
        if (data.hong) return nem(hong(chu.hongTaiRs, data.hong));
        if (data.dich) return data.loi ? nem(hong(chu.loiDich, data.loi)) : dat();
        moiTest(data.i, data);
        i = data.i + 1;
        if (i === cacVao.length) xong(); else dat();
      };
      if (loaiMay !== "py") hen = setTimeout(() => { tat(); nem(hong(chu.dichLau)); }, HAN_DICH); else dat();
      may.postMessage({ ma, cacVao, tep, nn, khung: khung?.ma ?? (nn === "sql" ? khungSql : undefined) });
    });
  }
  return { o, chay, dung: () => huy?.(), daMo: () => !!may && loaiMay === loaiCan() && loaiMay !== "rs", nn: () => nn, doi };
}

// Các lần chấm của một bài, mới nhất đứng đầu, chỉ lưu trong trình duyệt: [{luc, nn, dung, tong, ma}]
const lichSuNop = {
  doc(khoa) { try { return JSON.parse(localStorage.getItem("nop-" + khoa)) ?? []; } catch { return []; } },
  them(khoa, lan) {
    if (lan.ma.length > 50_000) return;
    const cu = this.doc(khoa).filter((x) => x.ma !== lan.ma || x.nn !== lan.nn);      // nộp lại đúng mã cũ thì chỉ giữ lần mới
    try { localStorage.setItem("nop-" + khoa, JSON.stringify([lan, ...cu].slice(0, 20))); } catch {}
  },
};

function trangBaiTap({ khoa, url, urlWorker, chu, khung }) {
  const $ = (id) => document.getElementById(id);
  const the = (ten, lop, ...con) => { const e = document.createElement(ten); e.className = lop; e.append(...con); return e; };
  const khoi = (ten, s) => the("div", "min-w-0", the("p", "label", ten), the("pre", "ma-khoi max-h-60", s === "" ? "∅" : s));

  // ---------- Hai cách làm ----------
  const nut = [...document.querySelectorAll("[data-cach]")];
  const chon = (n) => nut.forEach((x) => {
    x.setAttribute("aria-selected", x === n);
    x.tabIndex = x === n ? 0 : -1;
    $(x.getAttribute("aria-controls")).hidden = x !== n;
  });
  nut.forEach((n, i) => {
    n.addEventListener("click", () => chon(n));
    n.addEventListener("keydown", (e) => {
      if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
      const m = nut[(i + 1) % nut.length];
      m.focus();
      chon(m);
    });
  });

  async function layTest() {
    const r = await fetch(url);
    const kq = await r.json();
    if (!r.ok) throw new Error(kq.error);
    return kq;
  }

  // ---------- Viết mã tại chỗ ----------
  const { o, chay, daMo, nn, doi } = oSoanMa({ khoa, urlWorker, chu, khung });
  const trangThai = $("trang-thai"), ketQua = $("ket-qua"), cacNut = [$("cham"), $("chay-thu"), $("ngon-ngu")].filter(Boolean);
  async function lam(viec) {
    if (!o.value.trim()) { trangThai.textContent = chu.chuaCoMa; return; }
    cacNut.forEach((n) => (n.disabled = true));
    ketQua.replaceChildren();
    trangThai.textContent = daMo() ? chu.dangChay : ({ py: chu.dangTai, rs: chu.dangTaiRs }[nn()] ?? chu.dangTaiC);
    try { await viec(); } catch (e) {
      trangThai.textContent = e.message;
      if (e.chiTiet) ketQua.append(khoi(chu.loi, e.chiTiet));
    }
    cacNut.forEach((n) => (n.disabled = false));
  }
  $("chay-thu").addEventListener("click", () => lam(() => chay(o.value, [$("vao-thu").value], (_, { ra, loi }) => {
    trangThai.textContent = loi ? chu.coLoi : chu.chayXong;
    ketQua.append(khoi("Output", ra));
    if (loi) ketQua.append(khoi(chu.loi, loi));
  })));
  $("cham").addEventListener("click", () => lam(async () => {
    const bo = await layTest(), ma = o.value;
    let dung = 0;
    await chay(ma, bo.tests.map((t) => t.vao), (i, { ra, loi }) => {
      const t = bo.tests[i], khac = loi ? {} : chamBai.soSanh(t.ra, ra, bo.khoang_trang);
      dung += !khac;
      const tom = the("summary", "cursor-pointer py-1 font-medium " + (khac ? "text-rose-700 dark:text-rose-300" : "text-brand-700 dark:text-brand-300"),
        `${khac ? "✗" : "✓"} Test ${i + 1}${t.mau ? ` (${chu.viDu})` : ""}: ${loi ? chu.coLoi : khac ? chu.saiDong.replace("{1}", khac.dong) : chu.dung}`);
      const ct = the("details", "border-t border-slate-200 py-2 dark:border-slate-800", tom,
        the("div", "mt-2 grid gap-4 md:grid-cols-3", khoi("Input", t.vao), khoi(chu.mong, t.ra), khoi(chu.cuaBan, loi || ra)));
      ct.open = !!khac && !ketQua.querySelector("details[open]");
      ketQua.append(ct);
      trangThai.textContent = `${chu.dangChay} ${i + 1}/${bo.tests.length}`;
    });
    ketThuc(trangThai, dung, bo.tests.length);
    lichSuNop.them(khoa, { luc: Date.now(), nn: nn(), dung, tong: bo.tests.length, ma });
    veLichSu();
  }));

  const TEN = { py: { sql: "SQL", git: "Git", docker: "Dockerfile" }[khung?.loai] ?? "Python", c: "C", cpp: "C++", rs: "Rust" };
  function veLichSu() {
    const ds = lichSuNop.doc(khoa);
    $("da-nop").hidden = !ds.length;
    $("cac-lan-nop").replaceChildren(...ds.map((x) => {
      const mo = the("button", "btn-control min-h-9 px-3 py-1.5", chu.moLai);
      mo.type = "button";
      mo.disabled = !$("ngon-ngu") && x.nn !== "py";
      mo.addEventListener("click", () => {
        if (cacNut[0].disabled) return;                 // đang chấm
        if (o.value !== x.ma && o.value.trim() && !lichSuNop.doc(khoa).some((y) => y.ma === o.value) && !confirm(chu.ghiDe)) return;
        doi(x.nn, x.ma);
        o.focus();
      });
      return the("li", "flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-slate-200 py-2 dark:border-slate-800",
        the("span", x.dung === x.tong ? "font-medium text-brand-700 dark:text-brand-300" : "font-medium text-rose-700 dark:text-rose-300", `${x.dung === x.tong ? "✓" : "✗"} ${x.dung}/${x.tong}`),
        the("span", "", TEN[x.nn]), the("span", "text-slate-500 dark:text-slate-400", new Date(x.luc).toLocaleString(document.documentElement.lang)), the("span", "ml-auto", mo));
    }));
  }
  veLichSu();

  function ketThuc(noi, dung, tong) {
    noi.textContent = (dung === tong ? chu.datHet : chu.datMotPhan).replace("{1}", dung).replace("{2}", tong);
    if (dung === tong) tienTrinh.sua(khoa, { xong: true });
  }

  // ---------- Dán output ----------
  let boDan = null;
  async function taoDan() {
    const noi = $("trang-thai-dan");
    noi.textContent = "";
    try {
      const bo = await layTest();
      boDan = { ...bo, tests: [bo.tests[0], ...bo.tests.slice(-2)] };   // ví dụ đầu và hai bộ ngẫu nhiên
    } catch (e) { noi.textContent = e.message; return; }
    $("cac-test").replaceChildren(...boDan.tests.map((t, i) => {
      const chep = the("button", "btn-control min-h-9 px-3 py-1.5", chu.chep), o = the("textarea", "field font-mono"), nhan = the("label", "label", `${chu.danOutput} ${i + 1}`);
      chep.type = "button";
      chep.addEventListener("click", async () => { await navigator.clipboard.writeText(t.vao + "\n"); chep.textContent = chu.daChep; });
      o.id = "dan-" + i; o.rows = 5; o.spellcheck = false;
      nhan.htmlFor = o.id;
      return the("div", "grid gap-4 border-t border-slate-200 py-4 md:grid-cols-2 dark:border-slate-800",
        the("div", "min-w-0 space-y-2", khoi(`Input ${i + 1}`, t.vao), chep), the("div", "min-w-0", nhan, o, the("p", "mt-2 text-sm font-medium whitespace-pre-wrap")));
    }));
  }
  if (!nut.length) return;                 // bài SQL, Git, Dockerfile chỉ làm tại chỗ
  nut[1].addEventListener("click", () => boDan ?? taoDan());
  $("doi-test").addEventListener("click", taoDan);
  $("so-output").addEventListener("click", () => {
    if (!boDan) return;
    let dung = 0;
    boDan.tests.forEach((t, i) => {
      const o = $("dan-" + i), k = chamBai.soSanh(t.ra, o.value, boDan.khoang_trang), viet = (s) => (s === null ? chu.khongCoDong : `“${s}”`);
      dung += !k;
      o.nextElementSibling.textContent = !k ? `✓ ${chu.dung}` : !o.value.trim() ? chu.chuaDan : `✗ ${chu.saiDong.replace("{1}", k.dong)}\n${chu.mong}: ${viet(k.mong)}\n${chu.cuaBan}: ${viet(k.nhan)}`;
    });
    ketThuc($("trang-thai-dan"), dung, boDan.tests.length);
  });
}
