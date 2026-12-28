// Bản đồ kiến thức: các <ul> lồng nhau xếp ngang thành sơ đồ nhánh, đường nối vẽ bằng SVG theo vị trí thật của từng nút.
(() => {
  const khung = document.getElementById("ban-do"), trong = khung.querySelector(".bd-trong"), svg = khung.querySelector("svg"), KHOA = "ban-do-mo";
  const nut = [...khung.querySelectorAll("button")], giam = matchMedia("(prefers-reduced-motion: reduce)");
  const dat = (b, mo) => { b.setAttribute("aria-expanded", mo); b.parentNode.classList.toggle("dong", !mo); };
  const ten = (b) => { const ds = []; for (let li = b.parentNode; li && khung.contains(li); li = li.parentNode.closest("li")) ds.push([...li.parentNode.children].indexOf(li)); return ds.reverse().join("."); };
  const nho = () => { try { sessionStorage.setItem(KHOA, nut.filter((b) => b.ariaExpanded === "true").map(ten).join(" ")); } catch {} };

  function noi() {                                               // đường nối từ mép phải nút cha tới mép trái từng nút con đang hiện
    const g = trong.getBoundingClientRect(), d = [], doc = getComputedStyle(trong).display === "block";
    svg.setAttribute("width", trong.scrollWidth); svg.setAttribute("height", trong.scrollHeight);
    if (!doc) khung.querySelectorAll(".bd-goc, button[aria-expanded=true]").forEach((cha) => {
      if (!cha.offsetParent) return;
      const a = cha.getBoundingClientRect(), x = a.right - g.left, y = a.top + a.height / 2 - g.top;
      for (const li of cha.nextElementSibling?.children ?? []) {
        const c = li.firstElementChild.getBoundingClientRect(), u = c.left - g.left, v = c.top + c.height / 2 - g.top, m = (x + u) / 2;
        d.push(`M${x} ${y}C${m} ${y} ${m} ${v} ${u} ${v}`);
      }
    });
    svg.innerHTML = `<path d="${d.join("")}"/>`;
  }
  const hien = (li) => { if (!giam.matches) li.querySelector(":scope > ul")?.animate([{ opacity: 0, transform: "translateX(-12px)" }, { opacity: 1, transform: "none" }], { duration: 220, easing: "ease-out" }); };
  nut.forEach((b) => b.addEventListener("click", () => {
    if (keo?.xa) return;
    const truoc = b.getBoundingClientRect(), mo = b.ariaExpanded !== "true";
    dat(b, mo); if (mo) hien(b.parentNode);
    const sau = b.getBoundingClientRect();                       // giữ nút vừa bấm đứng yên trên màn hình
    khung.scrollLeft += sau.left - truoc.left; khung.scrollTop += sau.top - truoc.top;
    noi(); nho();
  }));
  document.getElementById("bd-mo").addEventListener("click", () => { nut.forEach((b) => dat(b, true)); noi(); nho(); });
  document.getElementById("bd-dong").addEventListener("click", () => { nut.forEach((b) => dat(b, false)); noi(); nho(); khung.scrollTo(0, 0); });

  let keo = null;                                                // kéo nền để di chuyển; bấm vào nút hay bài vẫn là bấm
  khung.addEventListener("pointerdown", (e) => { if (e.pointerType === "mouse" && e.button === 0) keo = { x: e.clientX, y: e.clientY, l: khung.scrollLeft, t: khung.scrollTop, xa: false }; });
  addEventListener("pointermove", (e) => {
    if (!keo || !(e.buttons & 1)) return;
    const dx = e.clientX - keo.x, dy = e.clientY - keo.y;
    if (Math.abs(dx) + Math.abs(dy) > 5) keo.xa = true;
    if (keo.xa) { khung.classList.add("keo"); khung.scrollLeft = keo.l - dx; khung.scrollTop = keo.t - dy; }
  });
  addEventListener("pointerup", () => { khung.classList.remove("keo"); setTimeout(() => { keo = null; }); });
  khung.addEventListener("click", (e) => { if (keo?.xa) { e.preventDefault(); e.stopPropagation(); } }, true);
  khung.addEventListener("dragstart", (e) => e.preventDefault());

  let da = null; try { da = sessionStorage.getItem(KHOA); } catch {}
  da = new Set((da ?? "0").split(" "));                          // lần đầu: mở môn đầu tiên
  nut.forEach((b) => dat(b, da.has(ten(b))));
  noi();
  document.fonts?.ready.then(noi);
  new ResizeObserver(noi).observe(trong);
})();
