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

// Ô soạn mã #ma (nhớ bản nháp) và máy chạy Python trong Web Worker; dùng ở trang bài tập và trang CTF
function oPython({ khoa, urlWorker, chu }) {
  const o = document.getElementById("ma"), HAN = 5000, nhap = "nhap-" + khoa;
  try { o.value = localStorage.getItem(nhap) ?? o.defaultValue; } catch {}
  document.getElementById("ma-lai")?.addEventListener("click", () => { o.value = o.defaultValue; o.dispatchEvent(new Event("input")); });
  o.addEventListener("input", () => { try { localStorage.setItem(nhap, o.value); } catch {} });
  let thoat = false;                       // Esc rồi Tab để rời ô soạn mã bằng bàn phím
  o.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { thoat = true; return; }
    if (e.key === "Tab" && !e.shiftKey && !thoat) {
      e.preventDefault();
      o.setRangeText("    ", o.selectionStart, o.selectionEnd, "end");
      o.dispatchEvent(new Event("input"));
    } else if (e.key === "Enter" && !e.isComposing) {
      const dong = o.value.slice(o.value.lastIndexOf("\n", o.selectionStart - 1) + 1, o.selectionStart);
      e.preventDefault();
      o.setRangeText("\n" + dong.match(/^ */)[0] + (/:\s*$/.test(dong) ? "    " : ""), o.selectionStart, o.selectionEnd, "end");
      o.dispatchEvent(new Event("input"));
    }
    if (e.key !== "Shift") thoat = false;
  });

  let may = null, san = null;
  function moMay() {
    if (may) return san;
    may = new Worker(urlWorker);
    const m = may;
    san = new Promise((xong, hong) => {
      m.onmessage = ({ data }) => data.san ? xong() : hong(new Error(chu.hongTai));
      m.onerror = () => hong(new Error(chu.hongTai));
    }).catch((e) => { tat(); throw e; });
    return san;
  }
  function tat() { may?.terminate(); may = null; }
  // Gọi moiTest(i, {ra, loi}) cho từng input; dừng ở test chạy quá HAN mili giây
  async function chay(ma, cacVao, moiTest, tep) {
    await moMay();
    await new Promise((xong) => {
      let i = 0, hen;
      const dat = () => { hen = setTimeout(() => { tat(); moiTest(i, { ra: "", loi: chu.quaLau }); xong(); }, HAN); };
      may.onmessage = ({ data }) => {
        clearTimeout(hen);
        moiTest(data.i, data);
        i = data.i + 1;
        if (i === cacVao.length) xong(); else dat();
      };
      dat();
      may.postMessage({ ma, cacVao, tep });
    });
  }
  return { o, chay, daMo: () => !!may };
}

function trangBaiTap({ khoa, url, urlWorker, chu }) {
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

  // ---------- Python ----------
  const { o, chay, daMo } = oPython({ khoa, urlWorker, chu });
  const trangThai = $("trang-thai"), ketQua = $("ket-qua"), cacNut = [$("cham"), $("chay-thu")];
  async function lam(viec) {
    if (!o.value.trim()) { trangThai.textContent = chu.chuaCoMa; return; }
    cacNut.forEach((n) => (n.disabled = true));
    ketQua.replaceChildren();
    trangThai.textContent = daMo() ? chu.dangChay : chu.dangTai;
    try { await viec(); } catch (e) { trangThai.textContent = e.message; }
    cacNut.forEach((n) => (n.disabled = false));
  }
  $("chay-thu").addEventListener("click", () => lam(() => chay(o.value, [$("vao-thu").value], (_, { ra, loi }) => {
    trangThai.textContent = loi ? chu.coLoi : chu.chayXong;
    ketQua.append(khoi("Output", ra));
    if (loi) ketQua.append(khoi(chu.loi, loi));
  })));
  $("cham").addEventListener("click", () => lam(async () => {
    const bo = await layTest();
    let dung = 0;
    await chay(o.value, bo.tests.map((t) => t.vao), (i, { ra, loi }) => {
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
  }));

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
