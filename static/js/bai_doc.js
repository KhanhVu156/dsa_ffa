// Trang bài đọc: các khối mã sửa và chạy được ngay trong bài (dùng worker của trình biên dịch), và câu hỏi kiểm tra nhanh.
function trangBaiDoc({ khoa, chu, dung, sai, urlWorker }) {
  localStorage.setItem("bai-gan-nhat", location.pathname);
  document.getElementById("nut-da-hoc").addEventListener("click", () => tienTrinh.sua(khoa, { xong: !tienTrinh.doc()[khoa]?.xong }));

  let may = null, loaiMay = "", san = null, hang = Promise.resolve();        // hang: bấm nhiều khối thì chạy lần lượt
  const tat = () => { may?.terminate(); may = null; };
  function moMay(loai) {
    if (may && loaiMay === loai) return san;
    tat();
    loaiMay = loai;
    const m = may = new Worker(urlWorker[loai], loai === "c" ? { type: "module" } : {}), hong = () => new Error(({ c: chu.hongTaiC, rs: chu.hongTaiRs }[loai] ?? chu.hongTai));
    return san = new Promise((ok, nem) => { m.onmessage = ({ data }) => (data.san ? ok() : nem(hong())); m.onerror = () => nem(hong()); }).catch((e) => { tat(); throw e; });
  }
  async function chay(ma, nn, loai) {
    await moMay(loai);
    return new Promise((ok, nem) => {
      let hen;
      const dat = (ms, s) => { clearTimeout(hen); hen = setTimeout(() => { tat(); nem(new Error(s)); }, ms); };
      may.onerror = () => { clearTimeout(hen); tat(); nem(new Error(chu.coLoi)); };
      may.onmessage = ({ data }) => {
        if (data.hong) { clearTimeout(hen); return nem(new Error(chu.hongTaiRs)); }
        if (data.dich && !data.loi) return dat(10000, chu.quaLau);
        clearTimeout(hen);
        ok({ ra: data.ra ?? "", loi: data.dich ? `${chu.loiDich}\n${data.loi}` : data.loi });
      };
      if (loai !== "py") dat(60000, chu.dichLau); else dat(10000, chu.quaLau);
      may.postMessage({ ma, cacVao: [""], nn });
    });
  }
  document.querySelectorAll(".bd-ma").forEach((k) => {
    const o = k.querySelector("textarea"), ra = k.querySelector("pre.ma-khoi"), tt = k.querySelector(".bd-tt"), nut = k.querySelector("[data-chay]"), nn = k.dataset.nn, loai = ({ py: "py", rs: "rs" }[nn] ?? "c");
    toMau.gan(o, () => nn);
    phimSoan(o, () => nn);
    k.querySelector("[data-lai]").addEventListener("click", () => { o.value = o.defaultValue; o.dispatchEvent(new Event("input")); });
    const lam = async () => {
      tt.textContent = may && loaiMay === loai && loai !== "rs" ? chu.dangChay : ({ py: chu.dangTai, rs: chu.dangTaiRs }[loai] ?? chu.dangTaiC);
      const luc = performance.now();
      try {
        const kq = await chay(o.value, nn, loai);
        ra.textContent = kq.ra + (kq.loi ? (kq.ra ? "\n" : "") + kq.loi : "");
        tt.textContent = kq.loi ? chu.coLoi : `${chu.chayXong} ${((performance.now() - luc) / 1000).toFixed(1)} s`;
      } catch (e) { tt.textContent = e.message; }
      nut.disabled = false;
    };
    const xep = () => {
      if (nut.disabled) return;
      if (!o.value.trim()) { tt.textContent = chu.chuaCoMa; return; }
      nut.disabled = true; tt.textContent = chu.dangCho;
      hang = hang.then(lam);
    };
    nut.addEventListener("click", xep);
    o.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); xep(); } });
  });

  document.querySelectorAll(".bd-hoi").forEach((h) => {
    const giai = h.querySelector(".bd-giai"), loi = [...giai.childNodes];
    h.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      const ok = b.dataset.dung === "1";
      b.classList.add(ok ? "dung" : "sai");
      if (ok) h.querySelectorAll("button").forEach((x) => (x.disabled = true));
      giai.hidden = false;
      if (ok) giai.replaceChildren(dung + " ", ...loi); else giai.textContent = sai;
    }));
  });
}
