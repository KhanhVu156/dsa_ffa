// Bật/tắt chế độ tối: lớp .dark trên <html>, lưu lựa chọn vào localStorage.
(function () {
  const root = document.documentElement;
  function apply(dark) {
    root.classList.toggle("dark", dark);
    document.querySelectorAll("[data-theme-icon]").forEach((el) => {
      el.textContent = dark ? "🌙" : "☀️";
    });
  }
  apply(root.classList.contains("dark"));
  document.addEventListener("click", (e) => {
    if (!e.target.closest("[data-theme-toggle]")) return;
    const dark = !root.classList.contains("dark");
    localStorage.setItem("theme", dark ? "dark" : "light");
    if (!document.startViewTransition || matchMedia("(prefers-reduced-motion: reduce)").matches) return apply(dark);
    root.classList.add("doi-mau");
    document.startViewTransition(() => apply(dark)).finished.finally(() => root.classList.remove("doi-mau"));
  });
})();
