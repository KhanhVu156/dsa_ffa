// Trang Xem thuật toán chạy: mã Python của người học chạy trong Web Worker cùng khung ghi bước (khung_xem.py), rồi phát lại từng bước.
function trangXem({ khoa, urlWorker, chu, khung, viDu }) {
  const $ = (id) => document.getElementById(id);
  const { o, chay, dung: huy, daMo, doi } = oSoanMa({ khoa, urlWorker, chu, khung: { ma: khung }, han: 15000 });
  const nut = $("xem-chay"), nutHuy = $("xem-huy"), nutPhat = $("mp-chay"), thanh = $("mp-thanh"), tt = $("trang-thai"), maXem = $("ma-xem"), chuyen = $("mp-dieu-khien");
  let buoc = [], kq = null, i = 0, hen = null;

  const nhipMs = () => +document.querySelector("[name=mp-toc-do]:checked").value;
  function hien() {
    const b = buoc[i], d = maXem.children[b.line], cuoi = i === buoc.length - 1;
    maXem.querySelector(".dang-chay")?.classList.remove("dang-chay");
    d.classList.add("dang-chay");
    const k = maXem.parentElement;
    if (d.offsetTop < k.scrollTop + 20 || d.offsetTop + d.offsetHeight > k.scrollTop + k.clientHeight - 20) k.scrollTop = d.offsetTop - k.clientHeight / 3;
    moHinh.ve($("mp-hinh"), b, kq.index, "", hen ? nhipMs() : 600);
    $("mp-trang-thai").textContent = (b.func === "<module>" ? chu.buocChinh : chu.buoc).replace("{i}", i + 1).replace("{n}", buoc.length).replace("{d}", b.line + 1).replace("{h}", b.func) + (b.depth > 2 ? chu.long.replace("{m}", b.depth - 1) : "")
      + (b.ret ? `. ${chu.traVe} ${b.ret}` : "") + (cuoi && kq.truncated ? ". " + chu.cat.replace("{n}", buoc.length) : "");
    $("mp-bien").querySelector("tbody").replaceChildren(...Object.entries(b.vars).map(([ten, gt]) => {
      const tr = document.createElement("tr");
      if (ten in b.doi) tr.className = "vua-doi";
      for (const [s, lop] of [[ten, "whitespace-nowrap"], [gt, "break-all"]]) { const td = document.createElement("td"); td.className = "font-mono text-[13px] " + lop; td.textContent = s; tr.append(td); }
      return tr;
    }));
    // số ký tự đã in ghi theo từng bước nên output hiện dần đúng lúc print chạy; Python đếm theo điểm mã nên phải tách mảng
    $("mp-ra").textContent = [...kq.out].slice(0, cuoi ? undefined : b.out).join("") || "∅";
    $("xem-loi").hidden = !(kq.error && cuoi);
    thanh.value = i;
    $("mp-lui").disabled = i === 0;
    $("mp-toi").disabled = cuoi;
  }
  function dung() { clearTimeout(hen); hen = null; nutPhat.textContent = i && i >= buoc.length - 1 ? chu.lai : chu.phat; $("mp-trang-thai").setAttribute("aria-live", "polite"); }
  function toi(k) { i = Math.max(0, Math.min(buoc.length - 1, k)); dung(); hien(); }
  function nhip() { hen = setTimeout(() => { if (i >= buoc.length - 1) return dung(); i++; hien(); nhip(); }, nhipMs()); }
  function phat() {
    if (i >= buoc.length - 1) { i = 0; hien(); }
    nutPhat.textContent = chu.tamDung;
    $("mp-trang-thai").setAttribute("aria-live", "off");
    nhip();
  }
  nutPhat.addEventListener("click", () => (hen ? dung() : phat()));
  $("mp-lui").addEventListener("click", () => toi(i - 1));
  $("mp-toi").addEventListener("click", () => toi(i + 1));
  thanh.addEventListener("input", () => toi(+thanh.value));

  async function xem() {
    if (!o.value.trim()) { tt.textContent = chu.chuaCoMa; return; }
    dung();
    nut.disabled = true;
    nutHuy.hidden = false;
    tt.textContent = daMo() ? chu.dangChay : chu.dangTai;
    const ma = o.value;
    try {
      await chay(ma, [$("vao").value], (_, { ra, loi }) => {
        if (loi) { tt.textContent = loi; return; }
        kq = JSON.parse(ra);
        const e = kq.error;
        $("xem-loi").textContent = e ? (e.line ? chu.loiDong.replace("{d}", e.line) + " " : "") + e.text : "";
        if (!kq.steps.length) { $("ket-qua").hidden = true; tt.textContent = e ? $("xem-loi").textContent : chu.khongBuoc; return; }
        buoc = moHinh.ghep(kq.steps);
        maXem.replaceChildren(...ma.split("\n").map((d) => { const s = document.createElement("span"); s.textContent = d + "\n"; return s; }));
        $("ket-qua").hidden = false;
        thanh.max = buoc.length - 1;
        tt.textContent = chu.daGhi.replace("{n}", buoc.length);
        i = 0;
        hien();
        $("ket-qua").scrollIntoView({ block: "start" });
        if (!matchMedia("(prefers-reduced-motion: reduce)").matches) phat();
      });
    } catch (e) { tt.textContent = e.message; }
    nut.disabled = false;
    nutHuy.hidden = true;
  }
  nut.addEventListener("click", xem);
  nutHuy.addEventListener("click", huy);
  o.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !nut.disabled) xem(); });
  chonViDu($("vi-du"), viDu, (v) => { doi("py", v.ma); $("vao").value = v.vao ?? ""; }, () => o.value);
}

// Ô chọn ví dụ: chỉ hỏi trước khi thay nếu người học đã sửa mã
function chonViDu(o, ds, dat, dangCo) {
  o.addEventListener("change", () => {
    const v = ds[o.value], ma = dangCo();
    if (v && (!ma.trim() || ds.some((x) => x.ma === ma) || Object.values(KHUNG_MA).includes(ma) || confirm(o.dataset.hoi))) dat(v);
  });
}
