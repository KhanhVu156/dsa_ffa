// Thanh đầu trang: menu trên điện thoại, đóng nhóm đang mở, ô tìm kiếm có gợi ý. Tắt JavaScript thì ô tìm vẫn mở trang /tim.
(() => {
  const dau = document.getElementById("dau-trang"), nut = document.getElementById("mo-menu"), o = document.getElementById("o-tim");
  if (!dau) return;
  nut.addEventListener("click", () => nut.setAttribute("aria-expanded", dau.classList.toggle("mo")));
  const nhom = [...dau.querySelectorAll("details")];
  const dongNhom = (tru) => nhom.forEach((d) => { if (d !== tru) d.open = false; });
  nhom.forEach((d) => d.addEventListener("toggle", () => d.open && dongNhom(d)));      // trình duyệt cũ chưa hiểu <details name>
  document.addEventListener("click", (e) => { if (!e.target.closest?.(".nhom-dt")) dongNhom(); });
  dau.addEventListener("keydown", (e) => {
    const d = e.target.closest("details[open]");
    if (e.key === "Escape" && d) { d.open = false; d.firstElementChild.focus(); }
  });

  // ---------- Ô tìm kiếm ----------
  const ds = document.createElement("ul");
  ds.id = "ds-tim";
  ds.hidden = true;
  ds.setAttribute("role", "listbox");
  ds.setAttribute("aria-label", o.getAttribute("aria-label"));
  o.after(ds);
  for (const [k, v] of [["role", "combobox"], ["aria-expanded", "false"], ["aria-controls", ds.id], ["aria-autocomplete", "list"]]) o.setAttribute(k, v);
  let dang = -1, hen, lan = 0;
  const dong = () => { ds.hidden = true; o.setAttribute("aria-expanded", "false"); o.removeAttribute("aria-activedescendant"); dang = -1; };
  const toi = (i) => {
    const muc = [...ds.querySelectorAll("a")];
    if (!muc.length) return;
    dang = (i + muc.length) % muc.length;
    muc.forEach((a, j) => a.setAttribute("aria-selected", j === dang));
    muc[dang].scrollIntoView({ block: "nearest" });
    o.setAttribute("aria-activedescendant", muc[dang].id);
  };
  const the = (ten, lop, chu) => { const e = document.createElement(ten); if (lop) e.className = lop; e.textContent = chu; return e; };
  const muc = (i, url, ...con) => {
    const li = document.createElement("li"), a = document.createElement("a");
    li.setAttribute("role", "presentation");
    a.id = "kq-tim" + i;
    a.href = url;
    a.tabIndex = -1;
    a.setAttribute("role", "option");
    a.append(...con);
    li.append(a);
    return li;
  };
  async function hoi() {
    const q = o.value.trim(), lanNay = ++lan;
    if (!q) return dong();
    let kq;
    try {
      const tra = await fetch(o.dataset.url + "&q=" + encodeURIComponent(q));
      if (!tra.ok) return;
      kq = await tra.json();
    } catch { return; }                       // mất mạng: bấm Enter vẫn mở được trang kết quả
    if (lanNay !== lan || document.activeElement !== o) return;
    dang = -1;
    o.removeAttribute("aria-activedescendant");
    const dong_ = kq.results.map((r, i) => muc(i, r.url, the("b", "", r.name), the("small", "", [r.kind, r.chapter].filter(Boolean).join(" · "))));
    if (kq.total > kq.results.length) dong_.push(muc(dong_.length, o.form.action + "?q=" + encodeURIComponent(q), the("span", "tat-ca", o.dataset.tatCa.replace("{n}", kq.total))));
    ds.replaceChildren(...(dong_.length ? dong_ : [the("li", "khong", o.dataset.khong)]));
    ds.hidden = false;
    o.setAttribute("aria-expanded", "true");
  }
  o.addEventListener("input", () => { clearTimeout(hen); hen = setTimeout(hoi, 140); });
  o.addEventListener("focus", () => { if (o.value.trim() && ds.hidden) hoi(); });
  o.addEventListener("blur", dong);
  ds.addEventListener("mousedown", (e) => e.preventDefault());      // giữ con trỏ ở ô để danh sách không đóng trước khi bấm
  o.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { lan++; if (!ds.hidden) { dong(); e.preventDefault(); } else o.blur(); }
    else if (ds.hidden) return;
    else if (e.key === "ArrowDown" || e.key === "ArrowUp") { toi(e.key === "ArrowDown" ? dang + 1 : dang < 0 ? -1 : dang - 1); e.preventDefault(); }
    else if (e.key === "Enter" && dang >= 0) { ds.querySelectorAll("a")[dang].click(); e.preventDefault(); }
  });
  document.addEventListener("keydown", (e) => {
    const dangGo = e.target.closest?.("input, textarea, select, [contenteditable]");
    if (e.key === "/" && !dangGo && !e.ctrlKey && !e.metaKey && !e.altKey || e.key.toLowerCase() === "k" && (e.ctrlKey || e.metaKey) && !e.shiftKey) { e.preventDefault(); o.focus(); o.select(); }
  });
})();

// Ô nền của lựa chọn trượt từ chỗ cũ (tu: khung của nút cũ) sang nút mới, ở mọi nhóm ô chọn
globalThis.truotO = (nut, tu) => {
  const den = nut.getBoundingClientRect();
  if (den.width && !matchMedia("(prefers-reduced-motion: reduce)").matches) nut.animate([{ transform: `translate(${tu.left - den.left}px, ${tu.top - den.top}px) scaleX(${tu.width / den.width})` }, { transform: "none" }], { duration: 220, easing: "cubic-bezier(.2,.8,.2,1)", pseudoElement: "::before" });
};
(() => {
  const truoc = new WeakMap();                                 // nhóm -> nhãn đang chọn
  addEventListener("change", (e) => {
    const nhan = e.target.closest?.(".toc-do label");
    if (!nhan) return;
    const nhom = nhan.parentNode, cu = truoc.get(nhom) ?? [...nhom.children].find((l) => l.querySelector("input")?.defaultChecked);
    truoc.set(nhom, nhan);
    if (cu && cu !== nhan) truotO(nhan, cu.getBoundingClientRect());
  }, true);
})();
