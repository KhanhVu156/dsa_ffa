// Ô chọn tự vẽ thay cho <select class="field">. <select> gốc vẫn giữ giá trị, gửi biểu mẫu và phát "change"; tắt JavaScript thì hiện lại.
globalThis.tuVeChon = (goc) => {
  if (goc.hidden) return;                         // đã vẽ rồi
  const khung = document.createElement("div"), nut = document.createElement("button"), ds = document.createElement("ul");
  khung.className = "chon";
  nut.type = "button";
  nut.id = goc.id + "-nut";
  nut.className = "field";
  ds.id = goc.id + "-ds";
  ds.hidden = true;
  ds.setAttribute("role", "listbox");
  for (const [k, v] of [["role", "combobox"], ["aria-haspopup", "listbox"], ["aria-expanded", "false"], ["aria-controls", ds.id]]) nut.setAttribute(k, v);
  const muc = [...goc.options].map((o, i) => {
    const li = document.createElement("li");
    li.id = ds.id + i;
    li.textContent = o.text;
    li.setAttribute("role", "option");
    ds.append(li);
    return li;
  });
  for (const nhan of goc.labels) {
    ds.setAttribute("aria-label", nhan.textContent.trim());
    nhan.htmlFor = nut.id;
  }
  goc.hidden = true;
  goc.after(khung);
  khung.append(nut, ds);

  let dang = 0;
  const hien = () => {
    nut.textContent = goc.selectedOptions[0].text;
    muc.forEach((li, i) => li.setAttribute("aria-selected", i === goc.selectedIndex));
  };
  const toi = (i) => {
    muc[dang].classList.remove("dang-xet");
    dang = Math.max(0, Math.min(i, muc.length - 1));
    muc[dang].classList.add("dang-xet");
    muc[dang].scrollIntoView({ block: "nearest" });
    nut.setAttribute("aria-activedescendant", muc[dang].id);
  };
  const dong = () => {
    ds.hidden = true;
    nut.setAttribute("aria-expanded", "false");
    nut.removeAttribute("aria-activedescendant");
  };
  const mo = () => {
    nut.focus();                                  // Safari không tự đưa con trỏ vào nút khi bấm
    ds.hidden = false;
    nut.setAttribute("aria-expanded", "true");
    const o = nut.getBoundingClientRect(), cao = ds.offsetHeight + 8;
    ds.classList.toggle("len-tren", o.bottom + cao > innerHeight && o.top > cao);
    toi(goc.selectedIndex);
  };
  const lay = (i) => {
    dong();
    if (i === goc.selectedIndex) return;
    goc.selectedIndex = i;
    hien();
    goc.dispatchEvent(new Event("change", { bubbles: true }));
  };

  nut.addEventListener("click", () => (ds.hidden ? mo() : dong()));
  nut.addEventListener("blur", dong);
  nut.addEventListener("keyup", (e) => { if (e.key === " ") e.preventDefault(); });     // phím cách đã xử lý ở keydown
  nut.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey) return;
    if (ds.hidden) {
      if (!["ArrowDown", "ArrowUp", "Enter", " "].includes(e.key)) return;
      mo();
    } else if (e.key === "Tab") return lay(dang);
    else if (e.key === "Enter" || e.key === " ") lay(dang);
    else if (e.key === "Escape") dong();
    else if (e.key === "ArrowDown") toi(dang + 1);
    else if (e.key === "ArrowUp") toi(dang - 1);
    else if (e.key === "Home") toi(0);
    else if (e.key === "End") toi(muc.length - 1);
    else if (e.key.length === 1) {                // gõ chữ đầu để nhảy tới mục kế tiếp
      const hop = (li, i) => i !== dang && li.textContent.toLowerCase().startsWith(e.key.toLowerCase());
      const sau = muc.findIndex((li, i) => i > dang && hop(li, i));
      const i = sau < 0 ? muc.findIndex(hop) : sau;
      if (i >= 0) toi(i);
    } else return;
    e.preventDefault();
  });
  ds.addEventListener("mousedown", (e) => e.preventDefault());                          // giữ con trỏ ở nút để không bị blur
  ds.addEventListener("mousemove", (e) => { const i = muc.indexOf(e.target); if (i >= 0 && i !== dang) toi(i); });
  ds.addEventListener("click", (e) => { const i = muc.indexOf(e.target); if (i >= 0) lay(i); });
  document.addEventListener("pointerdown", (e) => { if (!khung.contains(e.target)) dong(); });   // iOS: chạm ra ngoài không làm nút mất con trỏ
  goc.addEventListener("ve-lai", hien);           // trang vừa đổi giá trị bằng mã
  addEventListener("pageshow", hien);             // trình duyệt khôi phục lựa chọn cũ khi bấm Quay lại
  hien();
};
document.querySelectorAll("select.field").forEach(tuVeChon);
