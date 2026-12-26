// Tiến trình học, lưu trong localStorage: {khoá bài: {xong, luc, dung, tong}}, luc là lúc bấm đánh dấu gần nhất.
// Đã đăng nhập thì gộp với bản của tài khoản (thẻ #tai-khoan do máy chủ in ra) và gửi phần mới lên.
const tienTrinh = (function () {
  const taiKhoan = JSON.parse(document.getElementById("tai-khoan")?.textContent ?? "null");
  function doc() {
    try {
      return JSON.parse(localStorage.getItem("tien-trinh")) || {};
    } catch {
      return {};
    }
  }
  function ghi(tt) {
    try {
      localStorage.setItem("tien-trinh", JSON.stringify(tt));
    } catch {}   // trình duyệt hết chỗ lưu: ve() hiện đúng phần đã lưu được
  }
  function gui(moi) {   // gửi hỏng thì lần mở trang sau dongBo() gửi lại
    fetch(taiKhoan.url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(moi), keepalive: true }).catch(() => {});
  }
  function dongBo() {
    const chu = localStorage.getItem("tien-trinh-cua");
    // Đã đăng xuất hoặc đổi tài khoản: không để tiến trình của người trước lại cho người sau
    if (chu && chu !== String(taiKhoan.id)) ["tien-trinh", "tien-trinh-cua", "bai-gan-nhat"].forEach((k) => localStorage.removeItem(k));
    if (!taiKhoan.id) return;
    // Bản nháp và các lần chấm không có trên máy chủ: đăng xuất vẫn giữ, chỉ xoá khi người khác đăng nhập
    if (![null, String(taiKhoan.id)].includes(localStorage.getItem("ma-cua"))) Object.keys(localStorage).filter((k) => /^(nhap|nop)-/.test(k)).forEach((k) => localStorage.removeItem(k));
    localStorage.setItem("ma-cua", taiKhoan.id);
    const tt = taiKhoan.tien_trinh, moi = {};
    for (const [khoa, m] of Object.entries(doc())) {
      const c = tt[khoa] ?? {};
      const dau = (m.luc ?? 0) > (c.luc ?? 0), diem = (m.tong ?? 0) > (c.tong ?? 0);
      if (dau || diem) tt[khoa] = moi[khoa] = { ...c, ...(dau && { xong: m.xong, luc: m.luc }), ...(diem && { dung: m.dung, tong: m.tong }) };
    }
    ghi(tt);
    localStorage.setItem("tien-trinh-cua", taiKhoan.id);
    if (Object.keys(moi).length) gui(moi);
  }
  function ve() {
    const tt = doc();
    document.querySelectorAll("[data-xong]").forEach((e) => (e.hidden = !tt[e.dataset.xong]?.xong));
    document.querySelectorAll("[data-chua]").forEach((e) => (e.hidden = !!tt[e.dataset.chua]?.xong));
    document.querySelectorAll("[data-bai]").forEach((e) => {
      const bai = e.dataset.bai.split(" "), xong = bai.filter((k) => tt[k]?.xong).length;
      e.textContent = xong ? `${xong}/${bai.length}` : bai.length;
    });
    const nut = document.getElementById("hoc-tiep"), gan = localStorage.getItem("bai-gan-nhat");
    if (nut && gan) {
      if (gan[0] === "/") nut.href = gan;                        // bài vi mạch, tiếng Anh: ghi cả đường dẫn
      else nut.search = "?algo=" + gan;
      nut.textContent = nut.dataset.chu;
    }
  }
  function sua(khoa, moi) {
    const tt = doc();
    tt[khoa] = { ...tt[khoa], ...moi, ...("xong" in moi && { luc: Date.now() }) };
    ghi(tt);
    if (taiKhoan?.id) gui({ [khoa]: tt[khoa] });
    ve();
  }
  if (taiKhoan) dongBo();
  ve();
  // quay lại bằng nút Back, hoặc vừa đổi ở thẻ khác
  addEventListener("pageshow", ve);
  addEventListener("storage", ve);
  return { doc, sua };
})();
