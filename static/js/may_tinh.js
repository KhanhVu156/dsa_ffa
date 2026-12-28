// Mô hình 2D các bộ phận của máy tính: bo mạch chủ, CPU, ALU, RAM, cache, đường ống lệnh, ổ đĩa, ngắt và DMA.
// Mỗi mô hình có ve(p) → chữ SVG, và buoc(p) → các bước. Một bước: {l: lời giải thích, s: [phần đang làm việc], c: {ô: chữ}, k: {ô: lớp}, b: {phần: transform}, g: [[đường, chữ, đi ngược]]}.
// c, k, b giữ nguyên tới khi bước sau đổi; s và g chỉ của riêng bước đó.
const mayTinh = (() => {
  const EN = document.documentElement.lang === "en", T = (vi, en) => (EN ? en : vi);
  const thoat = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
  const chu = (x, y, s, lop = "", them = "") => `<text x="${x}" y="${y}" class="${lop}" ${them}>${thoat(s)}</text>`;
  const hop = (k, x, y, w, h, ten, con = "") => `<g class="mt-hop" data-k="${k}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10"/>${ten ? chu(x + 12, y + 22, ten, "ten") : ""}${con}</g>`;
  const o = (k, x, y, w, h, s = "") => `<g class="mt-o" data-k="${k}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5"/><text data-c="${k}" x="${x + w / 2}" y="${y + h / 2}">${thoat(s)}</text></g>`;
  const day = (k, d) => `<path class="mt-day" data-k="${k}" d="${d}"/>`;
  const bit = (v, n = 8) => (v >>> 0).toString(2).padStart(n, "0").slice(-n);
  const b = (s) => `<b>${s}</b>`;
  const dsSo = (s, max, macDinh) => { const ds = (String(s).match(/\d+/g) ?? []).map(Number).filter((x) => x <= max).slice(0, 12); return ds.length ? ds : macDinh; };

  const M = {};

  // ---------------- Cả máy ----------------
  M.bo_mach = {
    ten: T("Bo mạch chủ", "Motherboard"), w: 900, h: 500,
    y: T("Các bộ phận nối với nhau bằng những đường dữ liệu. Chọn một việc quen thuộc và xem dữ liệu đi qua đâu.", "The parts are joined by data paths. Pick a familiar task and watch where the data goes."),
    chon: [["viec", T("Việc", "Task"), [["bat", T("Bật máy", "Power on")], ["mo", T("Mở chương trình", "Open a program")], ["phim", T("Gõ một phím", "Press a key")], ["mang", T("Tải trang web", "Load a web page")]]]],
    ve: () => `<rect class="mt-bo" x="30" y="30" width="840" height="350" rx="18"/>
      ${day("nguon-cpu", "M240 95 H340")}${day("cpu-ram", "M500 110 H640")}${day("cpu-gpu", "M340 140 H200 V240")}${day("cpu-ssd", "M500 150 H570 V285 H640")}${day("cpu-chip", "M420 180 V260")}${day("chip-usb", "M420 340 V410")}${day("chip-net", "M500 300 H550 V440 H640")}${day("gpu-hinh", "M160 330 V410")}
      ${hop("nguon", 60, 60, 180, 70, T("Nguồn điện", "Power supply"), chu(72, 108, "12 V → ~1 V", "phu"))}
      ${hop("cpu", 340, 60, 160, 120, "CPU", o("viec", 352, 100, 136, 30, "") + chu(352, 160, T("vài tỉ nhịp mỗi giây", "a few GHz"), "phu"))}
      ${hop("ram", 640, 60, 200, 120, "RAM", o("ram1", 652, 95, 176, 26) + o("ram2", 652, 124, 176, 26) + chu(652, 170, "~100 ns", "phu"))}
      ${hop("gpu", 60, 240, 220, 90, T("GPU: vẽ hình", "GPU: draws pictures"), chu(72, 290, T("hàng nghìn phép tính", "thousands of sums"), "phu") + chu(72, 312, T("cùng lúc", "at once"), "phu"))}
      ${hop("chip", 340, 260, 160, 80, "Chipset", chu(352, 310, T("USB, mạng, âm thanh", "USB, network, audio"), "phu"))}
      ${hop("ssd", 640, 240, 200, 90, "SSD", o("ssd1", 652, 272, 176, 26, T("hệ điều hành, tệp", "OS, files")) + chu(652, 318, "~100 µs", "phu"))}
      ${hop("hinh", 60, 410, 220, 60, T("Màn hình", "Monitor"), o("anh", 150, 436, 118, 26))}
      ${hop("usb", 340, 410, 160, 60, T("Bàn phím, chuột", "Keyboard, mouse"))}
      ${hop("net", 640, 410, 200, 60, T("Card mạng", "Network card"))}`,
    phan: [["CPU", T("Thực hiện lệnh. Trong CPU ngày nay có luôn bộ điều khiển RAM và một số đường PCIe, nên RAM, GPU và SSD nối thẳng vào nó.", "Carries out instructions. Modern CPUs contain the memory controller and some PCIe lanes, so RAM, GPU and SSD connect directly to it.")],
      ["RAM", T("Giữ lệnh và dữ liệu đang dùng. Mất điện là mất.", "Holds the instructions and data in use. Lost when power goes.")],
      ["SSD", T("Giữ tệp lâu dài. Chậm hơn RAM khoảng một nghìn lần.", "Keeps files for good. About a thousand times slower than RAM.")],
      ["Chipset", T("Trạm trung chuyển cho các thiết bị chậm hơn: USB, mạng, âm thanh, và chip nhớ firmware.", "A hub for slower devices: USB, network, audio, and the firmware chip.")],
      ["GPU", T("Tính màu cho hàng triệu điểm ảnh. Có thể nằm trên card riêng hoặc ngay trong CPU.", "Computes colours for millions of pixels. It may be a separate card or part of the CPU.")]],
    *buoc({ viec }) {
      if (viec === "bat") {
        yield { l: T("Bạn bấm nút nguồn. Bộ nguồn cấp 12 V; các mạch cạnh CPU hạ xuống khoảng 1 V cho lõi.", "You press the power button. The supply gives 12 V; circuits beside the CPU step it down to about 1 V for the cores."), s: ["nguon", "nguon-cpu", "cpu"], g: [["nguon-cpu", "12 V"]], c: { viec: T("bật", "on") } };
        yield { l: T("RAM còn trống. CPU đọc lệnh đầu tiên từ <b>firmware</b> (UEFI), nằm trong một chip nhớ nhỏ nối với chipset.", "RAM is empty. The CPU reads its first instructions from <b>firmware</b> (UEFI) in a small flash chip behind the chipset."), s: ["chip", "cpu-chip", "cpu"], g: [["cpu-chip", "UEFI", 1]], c: { viec: "UEFI" } };
        yield { l: T("Firmware dò và chỉnh RAM, rồi tìm các thiết bị khác.", "The firmware detects and tunes the RAM, then finds the other devices."), s: ["cpu", "cpu-ram", "ram"], g: [["cpu-ram", "test"], ["cpu-ram", "OK", 1]], c: { ram1: T("đã sẵn sàng", "ready") } };
        yield { l: T("Nó nạp <b>bộ khởi động</b> rồi <b>nhân hệ điều hành</b> từ SSD vào RAM.", "It loads the <b>boot loader</b>, then the <b>operating system kernel</b>, from the SSD into RAM."), s: ["ssd", "cpu-ssd", "cpu-ram", "ram"], g: [["cpu-ssd", "OS", 1], ["cpu-ram", "OS"]], c: { ram1: T("nhân hệ điều hành", "OS kernel") } };
        yield { l: T("CPU chạy hệ điều hành từ RAM. Hệ điều hành nạp driver rồi vẽ màn hình đăng nhập.", "The CPU runs the operating system from RAM. It loads drivers and draws the login screen."), s: ["ram", "cpu-ram", "cpu", "cpu-gpu", "gpu", "gpu-hinh", "hinh"], g: [["cpu-ram", T("lệnh", "code"), 1], ["cpu-gpu", T("vẽ", "draw")], ["gpu-hinh", T("ảnh", "image")]], c: { viec: "OS", anh: T("đăng nhập", "login") } };
      } else if (viec === "mo") {
        yield { l: T("Bạn bấm đúp vào biểu tượng. Chuột báo qua USB và chipset tới CPU.", "You double-click an icon. The mouse reports through USB and the chipset to the CPU."), s: ["usb", "chip-usb", "chip", "cpu-chip", "cpu"], g: [["chip-usb", "click", 1], ["cpu-chip", "click", 1]], c: { ram1: T("hệ điều hành", "OS"), viec: "OS" } };
        yield { l: T("Hệ điều hành yêu cầu SSD đọc tệp chương trình.", "The operating system asks the SSD for the program file."), s: ["cpu", "cpu-ssd", "ssd"], g: [["cpu-ssd", T("đọc", "read")]] };
        yield { l: T("SSD chép dữ liệu <b>thẳng vào RAM</b> (DMA). CPU không phải chép từng byte.", "The SSD copies the data <b>straight into RAM</b> (DMA). The CPU does not move each byte."), s: ["ssd", "cpu-ssd", "cpu-ram", "ram"], g: [["cpu-ssd", "app", 1], ["cpu-ram", "app"]], c: { ram2: T("mã của ứng dụng", "app code") } };
        yield { l: T("CPU lấy lệnh của ứng dụng từ RAM và thực hiện.", "The CPU fetches the app's instructions from RAM and runs them."), s: ["ram", "cpu-ram", "cpu"], g: [["cpu-ram", T("lệnh", "code"), 1]], c: { viec: "app" } };
        yield { l: T("Ứng dụng nhờ GPU vẽ cửa sổ; GPU gửi ảnh ra màn hình, thường 60 lần mỗi giây hoặc hơn.", "The app asks the GPU to draw its window; the GPU sends the image to the monitor, often 60 or more times a second."), s: ["cpu", "cpu-gpu", "gpu", "gpu-hinh", "hinh"], g: [["cpu-gpu", T("vẽ", "draw")], ["gpu-hinh", T("ảnh", "image")]], c: { anh: T("cửa sổ", "window") } };
      } else if (viec === "phim") {
        yield { l: T("Bạn gõ phím A. Bàn phím gửi <b>mã phím</b>, không gửi chữ.", "You press A. The keyboard sends a <b>key code</b>, not a letter."), s: ["usb", "chip-usb", "chip"], g: [["chip-usb", "0x04", 1]], c: { ram1: T("văn bản: ''", "text: ''"), viec: "app" } };
        yield { l: T("Bộ điều khiển USB tạo một <b>ngắt</b>: CPU tạm dừng việc đang làm để nhận phím.", "The USB controller raises an <b>interrupt</b>: the CPU pauses its work to take the key."), s: ["chip", "cpu-chip", "cpu"], g: [["cpu-chip", "IRQ", 1]], c: { viec: T("nhận phím", "key handler") } };
        yield { l: T("Hệ điều hành đổi mã phím thành chữ theo bố cục bàn phím, rồi đưa cho ứng dụng ghi vào RAM.", "The operating system turns the code into a letter using the layout, and the app stores it in RAM."), s: ["cpu", "cpu-ram", "ram"], g: [["cpu-ram", "a"]], c: { ram1: T("văn bản: 'a'", "text: 'a'"), viec: "app" } };
        yield { l: T("Ứng dụng nhờ GPU vẽ lại dòng chữ. Từ lúc bấm tới lúc thấy thường mất vài chục mili giây.", "The app has the line redrawn by the GPU. From press to picture usually takes tens of milliseconds."), s: ["cpu", "cpu-gpu", "gpu", "gpu-hinh", "hinh"], g: [["cpu-gpu", T("vẽ", "draw")], ["gpu-hinh", T("ảnh", "image")]], c: { anh: "a" } };
      } else {
        yield { l: T("CPU soạn yêu cầu và giao cho card mạng gửi đi.", "The CPU prepares the request and hands it to the network card."), s: ["cpu", "cpu-chip", "chip", "chip-net", "net"], g: [["cpu-chip", "GET"], ["chip-net", "GET"]], c: { viec: T("trình duyệt", "browser") } };
        yield { l: T("Gói tin trả về. Card mạng ghi chúng vào RAM bằng DMA rồi báo ngắt.", "Packets come back. The network card writes them into RAM by DMA, then raises an interrupt."), s: ["net", "chip-net", "chip", "cpu-chip", "cpu-ram", "ram"], g: [["chip-net", "HTML", 1], ["cpu-chip", "HTML", 1], ["cpu-ram", "HTML"]], c: { ram1: T("gói tin (mã hoá)", "packets (encrypted)") } };
        yield { l: T("CPU giải mã, đọc HTML và CSS, chạy JavaScript, tính vị trí từng khối.", "The CPU decrypts, reads the HTML and CSS, runs JavaScript and lays out every block."), s: ["ram", "cpu-ram", "cpu"], g: [["cpu-ram", "HTML", 1], ["cpu-ram", T("bố cục", "layout")]], c: { ram2: T("cây trang", "page tree") } };
        yield { l: T("Ảnh và phông chữ được lưu lại ở SSD (cache) để lần sau khỏi tải.", "Images and fonts are kept on the SSD (cache) so they need not be fetched again."), s: ["cpu", "cpu-ssd", "ssd"], g: [["cpu-ssd", "cache"]], c: { ssd1: T("+ cache trình duyệt", "+ browser cache") } };
        yield { l: T("GPU ghép các lớp của trang và gửi ra màn hình.", "The GPU combines the layers of the page and sends them to the monitor."), s: ["cpu", "cpu-gpu", "gpu", "gpu-hinh", "hinh"], g: [["cpu-gpu", T("vẽ", "draw")], ["gpu-hinh", T("ảnh", "image")]], c: { anh: T("trang web", "web page") } };
      }
    },
  };

  // ---------------- CPU: lấy lệnh, giải mã, thực hiện ----------------
  const CT = {                                                    // lệnh: [tên, đích, nguồn]; ô 12, 13 là dữ liệu, 14 là kết quả
    cong: [["LOAD", 0, 12], ["LOAD", 1, 13], ["ADD", 0, 1], ["STORE", 0, 14], ["HALT"]],
    max: [["LOAD", 0, 12], ["LOAD", 1, 13], ["CMP", 0, 1], ["JGE", 5], ["MOV", 0, 1], ["STORE", 0, 14], ["HALT"]],
    dem: [["LOAD", 0, 12], ["SET", 1, 1], ["SUB", 0, 1], ["JNZ", 2], ["STORE", 0, 14], ["HALT"]],
  };
  const vietLenh = ([l, a, c]) => ({ LOAD: `LOAD R${a}, [${c}]`, STORE: `STORE [${c}], R${a}`, SET: `SET R${a}, ${c}`, HALT: "HALT", JGE: `JGE ${a}`, JNZ: `JNZ ${a}` })[l] ?? `${l} R${a}, R${c}`;
  M.cpu = {
    ten: "CPU", w: 900, h: 560,
    y: T("CPU lặp mãi ba việc: lấy một lệnh từ bộ nhớ, giải mã, thực hiện. Đây là một máy nhỏ để học: mỗi ô nhớ chứa một lệnh hoặc một số.", "A CPU repeats three jobs forever: fetch an instruction from memory, decode it, execute it. This is a small teaching machine: each memory cell holds one instruction or one number."),
    chon: [["ct", T("Chương trình", "Program"), [["cong", T("Cộng hai số", "Add two numbers")], ["max", T("Số lớn hơn", "Larger number")], ["dem", T("Đếm ngược", "Count down")]]]],
    so: [["a", T("Ô 12", "Cell 12"), 1, 99, 3], ["b", T("Ô 13", "Cell 13"), 1, 99, 5]],
    ve: ({ ct, a, b: c }) => `<rect class="mt-bo" x="24" y="24" width="556" height="512" rx="18"/>${chu(44, 52, "CPU", "ten")}
      ${day("pc-mar", "M60 105 H42 V405 H60")}${day("mdr-ir", "M290 405 H308 V192 H290")}${day("ir-cu", "M175 220 V260")}${day("cu-mar", "M115 330 V380")}${day("cu-alu", "M290 310 H352")}${day("reg-alu", "M530 150 H556 V355 H518")}${day("alu-reg", "M435 300 V262")}${day("mdr-reg", "M290 420 H324 V120 H340")}${day("dc", "M115 430 V506 H660")}${day("dl", "M235 430 V474 H660")}
      ${hop("pc", 60, 80, 120, 50, "PC", o("vpc", 112, 90, 56, 30, "0"))}
      ${hop("ir", 60, 165, 230, 55, "IR", o("vir", 104, 176, 176, 32))}
      ${hop("cu", 60, 260, 230, 70, T("Bộ điều khiển", "Control unit"), o("vcu", 72, 292, 206, 28))}
      ${hop("mar", 60, 380, 120, 50, "MAR", o("vmar", 118, 390, 52, 30))}
      ${hop("mdr", 190, 380, 100, 50, "", chu(198, 400, "MDR", "ten") + o("vmdr", 198, 406, 84, 20))}
      ${hop("reg", 340, 60, 190, 202, T("Thanh ghi", "Registers"), [0, 1, 2, 3].map((i) => chu(352, 113 + i * 42, `R${i}`, "phu") + o("r" + i, 390, 92 + i * 42, 128, 32, "0")).join(""))}
      <g class="mt-hop" data-k="alu"><path d="M352 300 H518 L488 410 H382 Z"/>${chu(420, 325, "ALU", "ten")}<text data-c="valu" x="435" y="368">–</text></g>
      ${hop("co", 340, 424, 190, 40, T("Cờ", "Flags"), o("vco", 392, 430, 130, 28, "Z=0 N=0"))}
      ${chu(600, 498, T("địa chỉ", "address"), "phu", 'text-anchor="middle"')}${chu(600, 466, T("dữ liệu", "data"), "phu", 'text-anchor="middle"')}
      ${hop("ram", 660, 24, 216, 512, T("Bộ nhớ", "Memory"), Array.from({ length: 16 }, (_, i) => chu(674, 73 + i * 29, i, "phu") + o("m" + i, 700, 54 + i * 29, 164, 26, i < CT[ct].length ? vietLenh(CT[ct][i]) : i === 12 ? a : i === 13 ? c : "0")).join(""))}`,
    phan: [["PC", T("Bộ đếm chương trình: địa chỉ của lệnh kế tiếp.", "Program counter: the address of the next instruction.")], ["IR", T("Thanh ghi lệnh: lệnh đang làm.", "Instruction register: the instruction in progress.")],
      ["MAR, MDR", T("Địa chỉ và dữ liệu đang trao đổi với bộ nhớ.", "The address and the data being exchanged with memory.")], ["ALU", T("Làm phép tính và phép so sánh.", "Does the arithmetic and comparisons.")],
      [T("Cờ", "Flags"), T("Z = 1 khi kết quả bằng 0, N = 1 khi âm. Lệnh nhảy có điều kiện nhìn vào đây.", "Z = 1 when the result is zero, N = 1 when negative. Conditional jumps look here.")]],
    *buoc({ ct, a, b: c }) {
      const lenh = CT[ct], nho = Array(16).fill(0), R = [0, 0, 0, 0];
      let pc = 0, Z = 0, N = 0;
      nho[12] = a; nho[13] = c;
      for (let vong = 0; vong < 40; vong++) {
        const L = lenh[pc], ten = vietLenh(L);
        yield { l: T(`${b("Lấy lệnh.")} PC = ${pc}. Địa chỉ này đi ra bộ nhớ qua MAR.`, `${b("Fetch.")} PC = ${pc}. This address goes to memory through MAR.`), s: ["pc", "pc-mar", "mar", "dc", "m" + pc], g: [["pc-mar", pc], ["dc", pc]], c: { vmar: pc, vpc: pc, vcu: T("lấy lệnh", "fetch") } };
        yield { l: T(`Ô ${pc} trả về <code>${ten}</code>. Lệnh vào IR, và PC tăng lên ${pc + 1}.`, `Cell ${pc} returns <code>${ten}</code>. It goes into IR, and PC becomes ${pc + 1}.`), s: ["m" + pc, "dl", "mdr", "mdr-ir", "ir", "pc"], g: [["dl", L[0], 1], ["mdr-ir", L[0]]], c: { vmdr: L[0], vir: ten, vpc: pc + 1 } };
        pc++;
        yield { l: T(`${b("Giải mã.")} Bộ điều khiển nhận ra lệnh ${b(L[0])} và bật đúng các đường cần dùng.`, `${b("Decode.")} The control unit recognises ${b(L[0])} and opens exactly the paths it needs.`), s: ["ir", "ir-cu", "cu"], g: [["ir-cu", L[0]]], c: { vcu: L[0] } };
        const [l, x, y] = L, tinh = T("Thực hiện.", "Execute.");
        if (l === "LOAD") {
          yield { l: T(`${b(tinh)} Gửi địa chỉ ${y} ra bộ nhớ.`, `${b(tinh)} Send address ${y} to memory.`), s: ["cu", "cu-mar", "mar", "dc", "m" + y], g: [["cu-mar", y], ["dc", y]], c: { vmar: y } };
          R[x] = nho[y];
          yield { l: T(`Số ${R[x]} về CPU và nằm lại ở R${x}.`, `The number ${R[x]} comes back and stays in R${x}.`), s: ["m" + y, "dl", "mdr", "mdr-reg", "reg", "r" + x], g: [["dl", R[x], 1], ["mdr-reg", R[x]]], c: { vmdr: R[x], ["r" + x]: R[x] } };
        } else if (l === "STORE") {
          nho[y] = R[x];
          yield { l: T(`${b(tinh)} Chép R${x} = ${R[x]} ra ô nhớ ${y}.`, `${b(tinh)} Copy R${x} = ${R[x]} to memory cell ${y}.`), s: ["r" + x, "reg", "mdr-reg", "mdr", "cu-mar", "mar", "dc", "dl", "m" + y], g: [["mdr-reg", R[x], 1], ["dc", y], ["dl", R[x]]], c: { vmar: y, vmdr: R[x], ["m" + y]: R[x] } };
        } else if (l === "SET") {
          R[x] = y;
          yield { l: T(`${b(tinh)} Con số ${y} nằm ngay trong lệnh, chép thẳng vào R${x}.`, `${b(tinh)} The number ${y} is inside the instruction and goes straight to R${x}.`), s: ["ir", "cu", "reg", "r" + x], c: { ["r" + x]: y } };
        } else if (l === "MOV") {
          R[x] = R[y];
          yield { l: T(`${b(tinh)} Chép R${y} sang R${x}.`, `${b(tinh)} Copy R${y} to R${x}.`), s: ["reg", "r" + x, "r" + y], c: { ["r" + x]: R[x] } };
        } else if (l === "ADD" || l === "SUB" || l === "CMP") {
          const kq = l === "ADD" ? R[x] + R[y] : R[x] - R[y], bt = `${R[x]} ${l === "ADD" ? "+" : "−"} ${R[y]} = ${kq}`;
          Z = +(kq === 0); N = +(kq < 0);
          yield { l: T(`${b(tinh)} R${x} và R${y} đi vào ALU: ${bt}.`, `${b(tinh)} R${x} and R${y} enter the ALU: ${bt}.`), s: ["r" + x, "r" + y, "reg", "reg-alu", "cu-alu", "alu"], g: [["reg-alu", R[x]], ["reg-alu", R[y]]], c: { valu: bt } };
          if (l !== "CMP") R[x] = kq;
          yield { l: l === "CMP" ? T("CMP chỉ đặt cờ rồi bỏ kết quả.", "CMP only sets the flags and throws the result away.") : T(`Kết quả về R${x}; cờ được cập nhật.`, `The result goes back to R${x}; the flags are updated.`), s: l === "CMP" ? ["alu", "co"] : ["alu", "alu-reg", "reg", "r" + x, "co"], g: l === "CMP" ? [] : [["alu-reg", kq]], c: { ["r" + x]: R[x], vco: `Z=${Z} N=${N}` } };
        } else if (l === "HALT") {
          yield { l: T(`${b("Xong.")} Kết quả nằm ở ô 14: ${b(nho[14])}.`, `${b("Done.")} The result is in cell 14: ${b(nho[14])}.`), s: ["cu", "m14"], c: { vcu: "HALT" } };
          return;
        } else {
          const nhay = l === "JNZ" ? !Z : !N, dk = l === "JNZ" ? "Z = 0" : "N = 0";
          if (nhay) pc = x;
          yield { l: nhay ? T(`${b(tinh)} Điều kiện ${dk} đúng, nên PC đổi thành ${x}: chương trình <b>nhảy</b>.`, `${b(tinh)} The condition ${dk} holds, so PC becomes ${x}: the program <b>jumps</b>.`) : T(`${b(tinh)} Điều kiện ${dk} sai, nên đi tiếp lệnh kế.`, `${b(tinh)} The condition ${dk} fails, so continue with the next instruction.`), s: ["co", "cu", "pc"], c: { vpc: pc } };
        }
      }
      yield { l: T("Dừng ở đây cho ngắn. Với số nhỏ hơn, vòng lặp sẽ tới hết.", "Stopped here to keep it short. With a smaller number the loop finishes."), s: ["cu"] };
    },
  };

  // ---------------- ALU 8 bit ----------------
  M.alu = {
    ten: "ALU", w: 900, h: 440,
    y: T("ALU 8 bit: mỗi cột là một bộ cộng một bit. Số nhớ chạy từ phải sang trái, nên phép cộng phải chờ nó.", "An 8-bit ALU: each column adds one bit. The carry travels from right to left, so an addition has to wait for it."),
    chon: [["phep", T("Phép", "Operation"), [["+", "A + B"], ["−", "A − B"], ["AND", "AND"], ["OR", "OR"], ["XOR", "XOR"]]]],
    so: [["a", "A", -128, 255, 90], ["b", "B", -128, 255, 60]],
    ve: ({ a, b: c }) => {
      const A = bit(a), B = bit(c), x = (i) => 90 + i * 98;
      return `${chu(30, 58, "A", "ten")}${chu(30, 104, "B", "ten")}${chu(24, 336, T("Kết quả", "Result"), "phu")}` + [...A].map((_, i) => `${day("va" + i, `M${x(i) + 34} 70 V150`)}${i < 7 ? day("nho" + i, `M${x(i + 1) - 4} 200 H${x(i) + 72}`) : ""}${day("ra" + i, `M${x(i) + 34} 246 V312`)}
        ${chu(x(i) + 34, 26, `2^${7 - i}`, "phu", 'text-anchor="middle"')}${o("a" + i, x(i) + 10, 38, 48, 32, A[i])}${o("b" + i, x(i) + 10, 84, 48, 32, B[i])}${hop("fa" + i, x(i) - 4, 150, 76, 96, "", `<text data-c="vf${i}" x="${x(i) + 34}" y="198"></text>`)}${o("k" + i, x(i) + 10, 312, 48, 40)}`).join("") + `${o("co", 90, 384, 330, 38)}${o("so", 440, 384, 386, 38)}`;
    },
    phan: [["Z", T("Kết quả bằng 0.", "The result is zero.")], ["N", T("Bit cao nhất bằng 1: nếu hiểu là số có dấu thì kết quả âm.", "The top bit is 1: negative, if read as a signed number.")],
      ["C", T("Có nhớ ra khỏi bit cao nhất: tràn khi hiểu là số không dấu. Với phép trừ, ở đây theo kiểu ARM: C = 1 là không phải mượn; x86 ghi ngược lại.", "A carry left the top bit: overflow for unsigned numbers. For subtraction this follows ARM: C = 1 means no borrow; x86 stores the opposite.")],
      ["V", T("Tràn khi hiểu là số có dấu: hai số cùng dấu cộng lại ra khác dấu.", "Signed overflow: two numbers of the same sign give the other sign.")]],
    *buoc({ phep, a, b: c }) {
      a &= 255; c &= 255;
      const A = [...bit(a)].map(Number), co = (kq, C, V) => ({ co: `Z=${+(kq === 0)}  N=${kq >> 7}  C=${C}  V=${V}`, so: T(`không dấu ${kq} · có dấu ${kq > 127 ? kq - 256 : kq}`, `unsigned ${kq} · signed ${kq > 127 ? kq - 256 : kq}`) });
      if (phep.length > 1) {
        const kq = { AND: a & c, OR: a | c, XOR: a ^ c }[phep], K = bit(kq);
        yield { l: T(`${b(phep)} làm trên từng cột riêng, không có số nhớ, nên cả 8 bit xong cùng lúc.`, `${b(phep)} works on each column by itself with no carry, so all 8 bits finish together.`), s: A.flatMap((_, i) => ["fa" + i, "va" + i]), c: Object.fromEntries(A.map((_, i) => ["vf" + i, phep])), g: A.map((x, i) => ["va" + i, x]) };
        yield { l: T(`Kết quả: ${b(K)} = ${kq}.`, `Result: ${b(K)} = ${kq}.`), s: A.flatMap((_, i) => ["ra" + i, "k" + i]), c: { ...Object.fromEntries([...K].map((x, i) => ["k" + i, x])), ...co(kq, "–", "–") } };
        return;
      }
      const tru = phep === "−", B = [...bit(tru ? ~c : c)].map(Number);
      let nho = +tru, vao7 = 0, kq = 0;
      if (tru) yield { l: T("Trừ là cộng với số bù hai: đảo mọi bit của B rồi cho số nhớ ban đầu bằng 1. Nhờ vậy không cần mạch trừ riêng.", "To subtract, add the two's complement: flip every bit of B and start with carry 1. No separate subtractor is needed."), s: B.map((_, i) => "b" + i), c: Object.fromEntries(B.map((x, i) => ["b" + i, x])) };
      for (let i = 7; i >= 0; i--) {
        const t = A[i] + B[i] + nho, r = t & 1, cu = nho;
        if (!i) vao7 = nho;
        nho = t >> 1; kq |= r << (7 - i);
        yield { l: T(`Bit ${7 - i}: ${A[i]} + ${B[i]} + nhớ ${cu} = ${t} → ghi ${b(r)}, nhớ ${b(nho)}${i ? " sang cột bên trái" : ""}.`, `Bit ${7 - i}: ${A[i]} + ${B[i]} + carry ${cu} = ${t} → write ${b(r)}, carry ${b(nho)}${i ? " to the column on the left" : ""}.`), s: ["a" + i, "b" + i, "va" + i, "fa" + i, "ra" + i, "k" + i, ...(i ? ["nho" + (i - 1)] : [])], c: { ["vf" + i]: `${A[i]}+${B[i]}+${cu}`, ["k" + i]: r }, g: [["ra" + i, r], ...(i ? [["nho" + (i - 1), nho]] : [])] };
      }
      const V = nho ^ vao7;
      yield { l: T(`Kết quả ${b(bit(kq))}. ${nho && !tru ? "Có nhớ ra ngoài: tổng không dấu vượt 255. " : ""}${V ? "V = 1: tràn số có dấu, kết quả có dấu ở đây là sai." : "V = 0: kết quả có dấu đúng."}`, `Result ${b(bit(kq))}. ${nho && !tru ? "A carry fell out: the unsigned sum exceeds 255. " : ""}${V ? "V = 1: signed overflow, so the signed result here is wrong." : "V = 0: the signed result is correct."}`), s: ["co", "so"], c: co(kq, nho, V) };
    },
  };

  // ---------------- DRAM ----------------
  const DONG = 14;                                                // ns cho mỗi pha, gần DDR4-3200 CL22
  M.ram = {
    ten: "RAM", w: 900, h: 520,
    y: T("Chip nhớ DRAM là một lưới ô, mỗi ô là một tụ điện rất nhỏ. Muốn đọc một ô phải mở cả hàng của nó ra bộ đệm hàng trước.", "A DRAM chip is a grid of cells, each a tiny capacitor. To read one cell, its whole row must first be opened into the row buffer."),
    chon: [["kieu", T("Các địa chỉ đọc", "Addresses read"), [["lien", T("Liền nhau", "In sequence")], ["nhay", T("Nhảy lung tung", "Scattered")], ["tu", T("Tự nhập", "Your own")]]]],
    chu: [["ds", T("Địa chỉ 0–63", "Addresses 0–63"), "5, 6, 7, 40, 5"]],
    ve: () => `${day("dc-hang", "M80 120 V170")}${day("dc-cot", "M80 360 V484 H290")}${day("ra", "M650 484 H740")}
      ${hop("dc", 20, 50, 140, 70, T("Địa chỉ", "Address"), o("vdc", 32, 80, 116, 32))}
      ${hop("hang", 20, 170, 230, 190, T("Chọn hàng", "Row decoder"), o("vh", 32, 210, 206, 34) + chu(32, 280, T("3 bit cao", "top 3 bits"), "phu"))}
      ${Array.from({ length: 8 }, (_, r) => chu(268, 77 + r * 46, r, "phu") + Array.from({ length: 8 }, (_, c) => o(`o${r * 8 + c}`, 290 + c * 45, 50 + r * 46, 43, 42, (r * 8 + c) * 37 % 90 + 10)).join("")).join("")}
      ${chu(290, 444, T("Bộ đệm hàng", "Row buffer"), "phu")}${Array.from({ length: 8 }, (_, c) => o("d" + c, 290 + c * 45, 462, 43, 42)).join("")}
      ${hop("kq", 740, 440, 140, 72, T("Dữ liệu ra", "Data out"), o("vkq", 752, 470, 116, 32))}
      ${hop("dem", 690, 50, 190, 200, T("Đồng hồ", "Clock"), chu(702, 104, T("thời gian", "time"), "phu") + o("tg", 780, 86, 90, 30, "0 ns") + chu(702, 148, T("hàng đã mở", "row open"), "phu") + o("tr", 808, 130, 62, 30, "0") + chu(702, 192, T("phải mở hàng", "row opened"), "phu") + o("ng", 808, 174, 62, 30, "0"))}`,
    phan: [[T("Mở hàng", "Activate"), T("Nối cả hàng với bộ đệm. Đọc làm tụ mất điện tích, nhưng bộ đệm khuếch đại tín hiệu và nạp lại ngay.", "Connects the whole row to the buffer. Reading drains the capacitors, but the buffer amplifies the signal and refills them at once.")], [T("Đóng hàng", "Precharge"), T("Ngắt hàng cũ và đưa các đường bit về mức giữa để mở hàng khác.", "Disconnects the old row and returns the bit lines to the middle level so another can open.")],
      [T("Làm tươi", "Refresh"), T("Tụ rò điện nên mỗi hàng phải được đọc và nạp lại định kỳ, thường trong vòng 64 ms. Vì thế gọi là RAM <b>động</b>.", "Capacitors leak, so every row is read and refilled regularly, typically within 64 ms. That is why it is called <b>dynamic</b> RAM.")]],
    *buoc({ kieu, ds }) {
      const cac = kieu === "lien" ? [16, 17, 18, 19, 20] : kieu === "nhay" ? [3, 40, 12, 57, 21] : dsSo(ds, 63, [5]);
      let mo = -1, tg = 0, tr = 0, ng = 0;
      for (const d of cac) {
        const h = d >> 3, c = d & 7;
        yield { l: T(`Đọc địa chỉ ${b(d)} = ${bit(d, 6)}: hàng ${b(h)}, cột ${b(c)}.`, `Read address ${b(d)} = ${bit(d, 6)}: row ${b(h)}, column ${b(c)}.`), s: ["dc", "dc-hang", "hang"], g: [["dc-hang", h]], c: { vdc: d, vh: `${bit(h, 3)} | ${bit(c, 3)}`, vkq: "" } };
        if (mo === h) { tr++; yield { l: T(`Hàng ${h} <b>đang mở sẵn</b> trong bộ đệm, khỏi mở lại.`, `Row ${h} is <b>already open</b> in the buffer, so no need to open it.`), s: Array.from({ length: 8 }, (_, i) => "d" + i), c: { tr } }; }
        else {
          if (mo >= 0) { tg += DONG; const m = mo; yield { l: T(`Hàng ${m} đang mở, phải <b>đóng</b> nó trước (+${DONG} ns).`, `Row ${m} is open and must be <b>closed</b> first (+${DONG} ns).`), s: Array.from({ length: 8 }, (_, i) => `o${m * 8 + i}`), c: { ...Object.fromEntries(Array.from({ length: 8 }, (_, i) => ["d" + i, ""])), tg: tg + " ns" }, k: Object.fromEntries(Array.from({ length: 8 }, (_, i) => [`o${m * 8 + i}`, ""])) }; }
          tg += DONG; ng++; mo = h;
          yield { l: T(`<b>Mở</b> hàng ${h}: cả 8 ô được chép ra bộ đệm (+${DONG} ns).`, `<b>Open</b> row ${h}: all 8 cells are copied to the buffer (+${DONG} ns).`), s: ["hang", ...Array.from({ length: 8 }, (_, i) => [`o${h * 8 + i}`, "d" + i]).flat()], c: { ...Object.fromEntries(Array.from({ length: 8 }, (_, i) => ["d" + i, (h * 8 + i) * 37 % 90 + 10])), tg: tg + " ns", ng }, k: Object.fromEntries(Array.from({ length: 8 }, (_, i) => [`o${h * 8 + i}`, "mo"])) };
        }
        tg += DONG;
        yield { l: T(`Chọn cột ${c} trong bộ đệm: dữ liệu là ${b(d * 37 % 90 + 10)} (+${DONG} ns).`, `Pick column ${c} in the buffer: the data is ${b(d * 37 % 90 + 10)} (+${DONG} ns).`), s: ["dc-cot", "d" + c, "ra", "kq"], g: [["dc-cot", c], ["ra", d * 37 % 90 + 10]], c: { vkq: d * 37 % 90 + 10, tg: tg + " ns" } };
      }
      yield { l: T(`Đọc ${cac.length} ô mất ${b(tg + " ns")}, ${tr} lần gặp hàng đang mở. Đọc liền nhau nhanh hơn vì dùng lại hàng đã mở. (Chip thật còn xen kẽ nhiều dãy nhớ nên các lần đọc gối lên nhau.)`, `${cac.length} reads took ${b(tg + " ns")}, ${tr} of them on an open row. Reading in sequence is faster because the open row is reused. (Real chips also interleave several banks, so reads overlap.)`), s: ["dem"] };
    },
  };

  // ---------------- Cache ----------------
  M.cache = {
    ten: "Cache", w: 900, h: 540,
    y: T("Cache giữ bản sao của vài khối RAM vừa dùng, ngay cạnh lõi CPU. Địa chỉ được cắt ra để biết phải tìm ở dòng nào.", "The cache keeps copies of a few recently used blocks of RAM right beside the core. The address is cut into pieces that say which line to check."),
    chon: [["duong", T("Kiểu", "Design"), [[1, T("Ánh xạ trực tiếp", "Direct mapped")], [2, T("Kết hợp tập 2 đường", "2-way set associative")]]], ["kieu", T("Các địa chỉ đọc", "Addresses read"), [["mang", T("Duyệt mảng", "Walk an array")], ["dung", T("Hai khối tranh một dòng", "Two blocks, one line")], ["lap", T("Lặp lại", "Repeat")], ["tu", T("Tự nhập", "Your own")]]]],
    chu: [["ds", T("Địa chỉ 0–63", "Addresses 0–63"), "0, 4, 0, 32, 0"]],
    ve: ({ duong }) => `${day("dc-cache", "M190 116 V170")}${day("ram-cache", "M690 270 H600")}${day("ra", "M190 370 V436")}
      ${hop("dc", 30, 30, 320, 86, T("Địa chỉ (6 bit)", "Address (6 bits)"), o("tag", 42, 64, 110, 34) + o("idx", 160, 64, 80, 34) + o("off", 248, 64, 80, 34) + chu(97, 111, "tag", "phu", 'text-anchor="middle"') + chu(200, 111, duong > 1 ? "set" : "index", "phu", 'text-anchor="middle"') + chu(288, 111, "offset", "phu", 'text-anchor="middle"'))}
      ${hop("cache", 30, 170, 570, 200, "Cache", [0, 1, 2, 3].map((i) => chu(42, 226 + i * 38, duong > 1 ? `set ${i >> 1} · ${i & 1}` : i, "phu") + o("v" + i, 120, 206 + i * 38, 34, 32, "0") + o("t" + i, 160, 206 + i * 38, 76, 32) + [0, 1, 2, 3].map((j) => o(`l${i}_${j}`, 246 + j * 84, 206 + i * 38, 80, 32)).join("")).join("") + chu(137, 198, "V", "phu", 'text-anchor="middle"') + chu(198, 198, "tag", "phu", 'text-anchor="middle"') + chu(410, 198, T("khối 4 byte", "4-byte block"), "phu", 'text-anchor="middle"'))}
      ${hop("cpu", 30, 436, 200, 80, "CPU", o("vcpu", 92, 456, 126, 40))}
      ${hop("dem", 260, 400, 340, 116, T("Đếm", "Counts"), chu(272, 450, T("trúng", "hits"), "phu") + o("trung", 330, 432, 60, 30, "0") + chu(410, 450, T("trượt", "misses"), "phu") + o("truot", 480, 432, 60, 30, "0") + chu(272, 494, T("trung bình", "average"), "phu") + o("tb", 380, 476, 160, 30, "–"))}
      ${hop("ram", 690, 20, 190, 510, "RAM", Array.from({ length: 16 }, (_, i) => chu(702, 66 + i * 29, i, "phu") + o("m" + i, 730, 50 + i * 29, 138, 26, `${i * 4} – ${i * 4 + 3}`)).join(""))}`,
    phan: [["offset", T("Byte thứ mấy trong khối.", "Which byte inside the block.")], ["index", T("Khối được phép nằm ở dòng (hay tập) nào.", "Which line (or set) the block may use.")], ["tag", T("Phần còn lại, để biết dòng đó đang giữ đúng khối này hay khối khác.", "The rest, to tell whether that line holds this block or another one.")],
      ["LRU", T("Khi tập đã đầy, bỏ khối lâu nhất chưa dùng.", "When a set is full, drop the block unused for the longest time.")]],
    *buoc({ duong, kieu, ds }) {
      duong = +duong;
      const cac = { mang: [0, 1, 2, 3, 4, 5, 6, 7], dung: [0, 16, 0, 16, 0, 16], lap: [0, 4, 8, 0, 4, 8] }[kieu] ?? dsSo(ds, 63, [0]), dong = Array.from({ length: 4 }, () => null), tap = 4 / duong, bi = Math.log2(tap), TR = 4, TT = 200;
      let trung = 0, truot = 0, luc = 0;
      for (const d of cac) {
        const kh = d >> 2, off = d & 3, idx = kh % tap, tag = kh >> bi, cho = Array.from({ length: duong }, (_, i) => idx * duong + i);
        const dem = () => ({ trung, truot, tb: T(`${((trung * TR + truot * (TR + TT)) / (trung + truot)).toFixed(0)} nhịp`, `${((trung * TR + truot * (TR + TT)) / (trung + truot)).toFixed(0)} cycles`) });
        yield { l: T(`CPU cần byte ở địa chỉ ${b(d)} = ${bit(d, 6)}. Nó nằm ở khối ${kh}, chỉ được phép ở ${duong > 1 ? "tập" : "dòng"} ${b(idx)}.`, `The CPU wants the byte at address ${b(d)} = ${bit(d, 6)}. It is in block ${kh}, which may only use ${duong > 1 ? "set" : "line"} ${b(idx)}.`), s: ["cpu", "dc", "dc-cache", ...cho.map((i) => "t" + i)], g: [["dc-cache", d]], c: { tag: bit(tag, 4 - bi), idx: bit(idx, bi), off: bit(off, 2), vcpu: `${d} ?` } };
        let i = cho.find((x) => dong[x]?.tag === tag);
        if (i !== undefined) trung++;
        else {
          truot++;
          i = cho.find((x) => !dong[x]) ?? cho.reduce((x, y) => (dong[x].luc < dong[y].luc ? x : y));
          const cu = dong[i];
          yield { l: `${b(T("Trượt.", "Miss."))} ${cu ? T(`Dòng này đang giữ khối ${cu.kh}, phải bỏ đi.`, `This line holds block ${cu.kh}, which must go.`) : T("Dòng còn trống.", "The line is empty.")} ${T(`Chép cả khối ${kh} (4 byte) từ RAM về, mất khoảng ${TT} nhịp.`, `Copy the whole of block ${kh} (4 bytes) from RAM, about ${TT} cycles.`)}`, s: ["m" + kh, "ram-cache", "v" + i, "t" + i, ...[0, 1, 2, 3].map((j) => `l${i}_${j}`)], g: [["ram-cache", T("khối ", "block ") + kh]], c: { ["v" + i]: 1, ["t" + i]: bit(tag, 4 - bi), ...Object.fromEntries([0, 1, 2, 3].map((j) => [`l${i}_${j}`, kh * 4 + j])) } };
          dong[i] = { tag, kh };
        }
        dong[i].luc = ++luc;
        yield { l: T(`${b(`Dòng ${i} giữ đúng tag.`)} Lấy byte thứ ${off} giao cho CPU, chỉ mất khoảng ${TR} nhịp.`, `${b(`Line ${i} has the right tag.`)} Byte ${off} goes to the CPU in only about ${TR} cycles.`), s: ["t" + i, `l${i}_${off}`, "ra", "cpu"], g: [["ra", d]], c: { vcpu: `${d} ✓`, ...dem() } };
      }
      yield { l: { mang: T("Trượt một lần được bốn byte: ba lần đọc sau trúng. Đó là lý do duyệt mảng theo thứ tự rất nhanh.", "One miss brings four bytes, so the next three reads hit. That is why walking an array in order is fast."), dung: duong > 1 ? T("Hai đường nên cả hai khối ở chung một tập được. Đổi về ánh xạ trực tiếp để thấy khác biệt.", "With two ways both blocks fit in the same set. Switch to direct mapped to see the difference.") : T("Khối 0 và khối 4 cứ đuổi nhau khỏi dòng 0 dù ba dòng kia trống. Đổi sang 2 đường để thấy hết tranh chấp.", "Blocks 0 and 4 keep evicting each other from line 0 while three lines stay empty. Switch to 2-way and the conflict disappears.") }[kieu] ?? T(`Tổng cộng ${trung} lần trúng, ${truot} lần trượt.`, `In total ${trung} hits and ${truot} misses.`), s: ["dem"] };
    },
  };

  // ---------------- Đường ống 5 tầng ----------------
  const DO = {                                                    // [chữ, ghi, [đọc], loại]
    doc_lap: [["ADD R1, R2, R3", 1, [2, 3]], ["SUB R4, R5, R6", 4, [5, 6]], ["AND R7, R8, R9", 7, [8, 9]], ["OR R10, R11, R12", 10, [11, 12]]],
    phu_thuoc: [["ADD R1, R2, R3", 1, [2, 3]], ["SUB R4, R1, R5", 4, [1, 5]], ["AND R6, R1, R7", 6, [1, 7]], ["OR R8, R4, R6", 8, [4, 6]]],
    nap: [["LOAD R1, 0(R2)", 1, [2], "nap"], ["ADD R4, R1, R5", 4, [1, 5]], ["SUB R6, R4, R7", 6, [4, 7]]],
    nhanh: [["ADD R1, R1, R3", 1, [1, 3]], ["BEQ R2, R2, X", 0, [2], "nhanh"], ["SUB R4, R5, R6", 4, [5, 6], "bo"], ["AND R7, R8, R9", 7, [8, 9], "bo"], ["X: OR R5, R6, R7", 5, [6, 7]]],
  };
  const TANG = ["IF", "ID", "EX", "MEM", "WB"], TEN_TANG = [T("lấy lệnh", "fetch"), T("giải mã, đọc thanh ghi", "decode, read regs"), T("tính ở ALU", "ALU"), T("đọc, ghi bộ nhớ", "memory"), T("ghi thanh ghi", "write back")];
  M.duong_ong = {
    ten: T("Đường ống", "Pipeline"), w: 900, h: 470,
    y: T("Như dây chuyền giặt là: lệnh sau vào tầng đầu ngay khi lệnh trước sang tầng kế. Mỗi nhịp xong được một lệnh, trừ khi phải chờ nhau.", "Like a laundry line: the next instruction enters the first stage as soon as the previous one moves on. One finishes per cycle, unless they must wait for each other."),
    chon: [["ct", T("Đoạn lệnh", "Code"), [["doc_lap", T("Độc lập", "Independent")], ["phu_thuoc", T("Phụ thuộc nhau", "Dependent")], ["nap", T("Dùng ngay số vừa nạp", "Use a loaded value")], ["nhanh", T("Rẽ nhánh", "Branch")]]], ["tat", T("Chuyển tiếp dữ liệu", "Forwarding"), [[1, T("Có", "On")], [0, T("Không", "Off")]]]],
    ve: ({ ct }) => TANG.map((t, i) => `${i ? day("t" + i, `M${24 + i * 174 - 20} 80 H${24 + i * 174}`) : ""}${hop(t, 24 + i * 174, 30, 154, 104, `${t}`, chu(36 + i * 174, 74, TEN_TANG[i], "phu") + o("s" + i, 34 + i * 174, 90, 134, 32))}`).join("")
      + DO[ct].map(([s], r) => chu(24, 206 + r * 42, s, "ma") + Array.from({ length: 13 }, (_, c) => o(`n${r}_${c}`, 212 + c * 51, 184 + r * 42, 48, 34)).join("")).join("") + Array.from({ length: 13 }, (_, c) => chu(236 + c * 51, 172, c + 1, "phu", 'text-anchor="middle"')).join("") + chu(24, 172, T("Nhịp", "Cycle"), "phu")
      + hop("dem", 24, 404, 300, 50, "", chu(36, 435, "CPI", "ten") + o("cpi", 80, 414, 232, 30)),
    phan: [[T("Chuyển tiếp", "Forwarding"), T("Đưa kết quả từ ALU thẳng cho lệnh sau, không chờ ghi vào thanh ghi.", "Hands the ALU result straight to the next instruction instead of waiting for the register write.")], [T("Bong bóng", "Bubble"), T("Một nhịp bỏ trống vì phải chờ.", "A wasted cycle spent waiting.")],
      [T("Đoán nhánh", "Branch prediction"), T("CPU thật đoán trước nên chỉ mất nhịp khi đoán sai. Ở đây CPU luôn đoán là không nhảy và biết kết quả ở tầng EX.", "Real CPUs guess ahead and lose cycles only on a wrong guess. Here the CPU always guesses “not taken” and learns the answer in EX.")]],
    *buoc({ ct, tat }) {
      const L = DO[ct]; tat = +tat;
      let tang = [null, null, null, null, null], sau = 0, xong = 0, nhip = 0;
      const ngan = (i) => (i === null ? "" : L[i][0].replace("X: ", "").split(" ")[0]);
      while (xong < L.filter((x) => x[3] !== "bo").length && nhip < 13) {
        // sang nhịp mới: lệnh ở ID có đi tiếp được không?
        let dung = "", huy = false;
        const [f, d, e, m] = tang;
        if (e !== null && L[e][3] === "nhanh") huy = true;
        else if (d !== null) for (const [vt, i] of [["EX", e], ["MEM", m]]) if (i !== null && L[i][1] && L[d][2].includes(L[i][1]) && (tat ? vt === "EX" && L[i][3] === "nap" : true)) dung ||= T(`${ngan(d)} cần R${L[i][1]} mà ${ngan(i)} chưa có`, `${ngan(d)} needs R${L[i][1]}, which ${ngan(i)} does not have yet`);
        if (huy) { sau = L.findIndex((x) => x[0].startsWith("X:")); tang = [sau++, null, null, e, m]; }
        else if (dung) tang = [f, d, null, e, m];
        else tang = [sau < L.length ? sau++ : null, f, d, e, m];
        const c = Object.fromEntries(tang.map((i, t) => ["s" + t, ngan(i)])), k = {}, s = tang.map((i, t) => (i === null ? null : TANG[t])).filter(Boolean);
        tang.forEach((i, t) => { if (i !== null) { c[`n${i}_${nhip}`] = TANG[t]; k[`n${i}_${nhip}`] = "tang" + t; s.push(`n${i}_${nhip}`); } });
        if (dung) { c[`n${d}_${nhip}`] = T("chờ", "wait"); k[`n${d}_${nhip}`] = "hong"; if (f !== null) { c[`n${f}_${nhip}`] = T("chờ", "wait"); k[`n${f}_${nhip}`] = "hong"; } }
        if (huy) for (const i of [f, d]) if (i !== null) { c[`n${i}_${nhip}`] = "✗"; k[`n${i}_${nhip}`] = "hong"; }
        if (tang[4] !== null) xong++;
        nhip++;
        const e2 = tang[2], nguon = tat && e2 !== null ? [tang[3], tang[4]].find((i) => i !== null && L[i][1] && L[e2][2].includes(L[i][1])) : undefined;
        yield { l: `${b(T("Nhịp ", "Cycle ") + nhip + ".")} ` + (huy ? T("Nhánh <b>có nhảy</b>: hai lệnh lấy nhầm bị huỷ, mất hai nhịp.", "The branch <b>is taken</b>: two wrongly fetched instructions are thrown away, costing two cycles.") : dung ? T(`<b>Phải chờ</b>: ${dung}. Một bong bóng đi vào EX.`, `<b>Stall</b>: ${dung}. A bubble enters EX.`) : nguon != null ? T(`Kết quả R${L[nguon][1]} của ${ngan(nguon)} được <b>chuyển tiếp</b> thẳng vào ALU cho ${ngan(e2)}.`, `The result R${L[nguon][1]} of ${ngan(nguon)} is <b>forwarded</b> straight into the ALU for ${ngan(e2)}.`) : T("Mọi lệnh tiến một tầng.", "Every instruction moves one stage.")), s, c, k, g: tang.slice(1).map((i, t) => (i !== null && !(dung && t === 0) ? ["t" + (t + 1), ngan(i)] : null)).filter(Boolean) };
      }
      const n = L.filter((x) => x[3] !== "bo").length;
      yield { l: T(`${n} lệnh xong trong ${b(nhip + " nhịp")}. Không có đường ống thì cần ${n * 5} nhịp. ${nhip > n + 4 ? `Phí ${nhip - n - 4} nhịp vì chờ.` : "Không phí nhịp nào; 4 nhịp đầu là lúc làm đầy đường ống."}`, `${n} instructions finished in ${b(nhip + " cycles")}. Without a pipeline: ${n * 5}. ${nhip > n + 4 ? `${nhip - n - 4} cycles were lost waiting.` : "No cycle was lost; the first 4 filled the pipeline."}`), s: ["dem"], c: { cpi: `${nhip} / ${n} = ${(nhip / n).toFixed(2)}`, s0: "", s1: "", s2: "", s3: "", s4: "" } };
    },
  };

  // ---------------- Ổ đĩa ----------------
  const [CX, CY, PX, PY, CAN] = [250, 250, 500, 430, 285], BK = [185, 140, 95], KC = Math.hypot(CX - PX, CY - PY), HUONG = Math.atan2(CY - PY, CX - PX);
  const gocTay = (t) => Math.acos((CAN * CAN + KC * KC - BK[t] ** 2) / (2 * CAN * KC)), dauDoc = (t) => { const g = HUONG + gocTay(t); return Math.atan2(PY + CAN * Math.sin(g) - CY, PX + CAN * Math.cos(g) - CX); };
  const TRANG = 8, KHOI = 4;
  M.o_dia = {
    ten: T("Ổ đĩa", "Disk"), w: 900, h: 500,
    y: T("Đĩa cứng phải chờ cơ học: đưa đầu đọc tới đúng vòng rồi chờ đĩa quay tới. SSD không có gì chuyển động, nhưng không ghi đè được mà phải xoá cả khối.", "A hard disk waits for mechanics: move the head to the right track, then wait for the platter to turn. An SSD has no moving parts, but it cannot overwrite; it must erase whole blocks."),
    chon: [["loai", T("Loại", "Type"), [["hdd", T("Đĩa cứng (HDD)", "Hard disk (HDD)")], ["ssd", "SSD"]]], ["kieu", T("Các cung đọc (HDD)", "Sectors read (HDD)"), [["lien", T("Liền nhau", "In sequence")], ["rai", T("Rải rác", "Scattered")]], (p) => p.loai === "hdd"]],
    ve: ({ loai }) => loai === "hdd" ? `<g class="mt-dia" data-b="dia" style="transform-origin:${CX}px ${CY}px">${BK.map((r, t) => Array.from({ length: 8 }, (_, i) => { const a0 = (i - 0.5) * Math.PI / 4 + 0.03, a1 = (i + 0.5) * Math.PI / 4 - 0.03, R = r + 20, q = r - 20, p = (g, k) => `${(CX + k * Math.cos(g)).toFixed(1)} ${(CY + k * Math.sin(g)).toFixed(1)}`; return `<g class="mt-o" data-k="c${t * 8 + i}"><path d="M${p(a0, R)} A${R} ${R} 0 0 1 ${p(a1, R)} L${p(a1, q)} A${q} ${q} 0 0 0 ${p(a0, q)} Z"/><text x="${CX + r * Math.cos((a0 + a1) / 2)}" y="${CY + r * Math.sin((a0 + a1) / 2)}">${t * 8 + i}</text></g>`; }).join("")).join("")}<circle class="mt-truc" cx="${CX}" cy="${CY}" r="52"/></g>
      <g class="mt-tay" data-b="tay" style="transform-origin:${PX}px ${PY}px"><path d="M${PX} ${PY} L${PX + CAN * Math.cos(HUONG)} ${PY + CAN * Math.sin(HUONG)}"/><circle cx="${PX + CAN * Math.cos(HUONG)}" cy="${PY + CAN * Math.sin(HUONG)}" r="9"/><circle cx="${PX}" cy="${PY}" r="20"/></g>
      ${hop("dem", 600, 40, 270, 230, T("Đồng hồ, đĩa 7200 vòng/phút", "Clock, 7200 rpm disk"), [["tim", T("dời đầu đọc", "seek")], ["quay", T("chờ đĩa quay", "rotation")], ["doc", T("đọc", "transfer")], ["tong", T("tổng", "total")]].map(([k, s], i) => chu(614, 96 + i * 44, s, "phu") + o(k, 740, 78 + i * 44, 116, 32, "0 ms")).join(""))}`
      : `${Array.from({ length: KHOI }, (_, i) => hop("kh" + i, 30 + i * 145, 40, 132, 330, T("Khối ", "Block ") + i, Array.from({ length: TRANG }, (_, j) => o(`p${i}_${j}`, 42 + i * 145, 74 + j * 36, 108, 32)).join(""))).join("")}
      ${hop("ftl", 630, 40, 240, 230, T("Bảng dịch địa chỉ (FTL)", "Address map (FTL)"), ["A", "B", "C", "D"].map((t, i) => chu(646, 98 + i * 42, t, "ten") + o("f" + t, 680, 78 + i * 42, 176, 34, "–")).join(""))}
      ${hop("dem", 630, 290, 240, 170, T("Đếm số trang đã ghi", "Pages written"), chu(642, 346, T("bạn yêu cầu", "you asked"), "phu") + o("yc", 770, 328, 86, 32, "0") + chu(642, 388, T("ổ thật sự ghi", "drive wrote"), "phu") + o("that", 770, 370, 86, 32, "0") + chu(642, 430, T("số lần xoá khối", "block erases"), "phu") + o("xoa", 770, 412, 86, 32, "0"))}
      ${chu(30, 410, T("Trắng: trống. Xanh: đang dùng. Đỏ: bản cũ, chờ xoá.", "White: empty. Green: in use. Red: stale, waiting for erase."), "phu")}`,
    phan: [["HDD", T("Mỗi lần nhảy chỗ mất khoảng 5–15 ms, nên đọc rải rác chậm hơn đọc liền hàng trăm lần.", "Each jump costs about 5–15 ms, so scattered reads are hundreds of times slower than sequential ones.")], ["SSD", T("Đọc và ghi theo trang (thường 4–16 KB), xoá theo khối hàng trăm trang trở lên. Mỗi khối chỉ chịu được số lần xoá có hạn, nên ổ rải đều việc ghi.", "Reads and writes by page (often 4–16 KB), erases by block of hundreds of pages or more. Each block survives a limited number of erases, so the drive spreads the writes.")],
      ["TRIM", T("Hệ điều hành báo tệp nào đã xoá để SSD khỏi chép lại rác.", "The operating system says which files were deleted, so the SSD does not copy garbage around.")]],
    dau: ({ loai }) => (loai === "hdd" ? { b: { dia: "rotate(0rad)", tay: `rotate(${gocTay(0)}rad)` } } : {}),
    *buoc({ loai, kieu }) {
      if (loai === "hdd") {
        const VONG = 60000 / 7200, cac = kieu === "lien" ? [0, 1, 2, 3, 4] : [3, 20, 9, 22, 1], CHU_KY = 2 * Math.PI;
        let vong = 0, t = 0, tim = 0, quay = 0, doc = 0;      // vong: góc đĩa đã quay (rad); đĩa quay ngược chiều kim đồng hồ để số cung tăng dần dưới đầu đọc
        const ms = (x) => x.toFixed(2) + " ms", dem = () => ({ tim: ms(tim), quay: ms(quay), doc: ms(doc), tong: ms(tim + quay + doc) });
        for (const c of cac) {
          const r = c >> 3, i = c & 7;
          if (r !== t) {
            const d = 3 + 2 * Math.abs(r - t); tim += d; vong += d / VONG * CHU_KY; t = r;
            yield { l: T(`Cung ${b(c)} ở vòng khác. Dời đầu đọc mất ${d} ms; đĩa vẫn quay trong lúc đó.`, `Sector ${b(c)} is on another track. Moving the head takes ${d} ms; the platter keeps turning.`), s: ["c" + c], b: { tay: `rotate(${gocTay(r)}rad)`, dia: `rotate(${-vong}rad)` }, c: dem() };
          }
          // mép đầu của cung i phải tới đầu đọc: (i − 0.5)·π/4 − vong ≡ góc đầu đọc
          const can = (i - 0.5) * Math.PI / 4 - dauDoc(t), cho = ((can - vong) % CHU_KY + CHU_KY + 1e-9) % CHU_KY;
          if (cho > 1e-6) { quay += cho / CHU_KY * VONG; vong += cho; yield { l: T(`Chờ cung ${b(c)} quay tới đầu đọc: ${ms(cho / CHU_KY * VONG)}. Trung bình là nửa vòng, 4,17 ms.`, `Wait for sector ${b(c)} to come round: ${ms(cho / CHU_KY * VONG)}. The average is half a turn, 4.17 ms.`), s: ["c" + c], b: { dia: `rotate(${-vong}rad)` }, c: dem() }; }
          doc += VONG / 8; vong += Math.PI / 4;
          yield { l: T(`Đọc cung ${b(c)} trong lúc nó lướt qua: ${ms(VONG / 8)}.`, `Read sector ${b(c)} as it slides past: ${ms(VONG / 8)}.`), s: ["c" + c], b: { dia: `rotate(${-vong}rad)` }, c: dem(), k: { ["c" + c]: "mo" } };
        }
        yield { l: T(`Tổng ${b(ms(tim + quay + doc))} cho ${cac.length} cung, trong đó chỉ ${ms(doc)} là đọc thật. (Đĩa thật có hàng trăm cung trên mỗi vòng, nên phần đọc còn nhỏ hơn nữa.)`, `${b(ms(tim + quay + doc))} for ${cac.length} sectors, of which only ${ms(doc)} was real reading. (Real disks have hundreds of sectors per track, so the reading part is even smaller.)`), s: ["dem"] };
        return;
      }
      const o_ = Array.from({ length: KHOI }, () => Array(TRANG).fill(null)), ban = {}, moc = {};
      let yc = 0, that = 0, xoa = 0, kh = 0, tr = 0;
      const dem = () => ({ yc, that, xoa }), ten = (i, j) => T(`khối ${i}, trang ${j}`, `block ${i}, page ${j}`);
      const ghi = (t) => {
        const c = {}, k = {}, cu = moc[t]; that++;
        ban[t] = ban[t] ?? 0;
        if (cu) { o_[cu[0]][cu[1]] = "x"; k[`p${cu[0]}_${cu[1]}`] = "hong"; }
        moc[t] = [kh, tr]; o_[kh][tr] = t; c[`p${kh}_${tr}`] = t + ban[t]; k[`p${kh}_${tr}`] = "mo"; c["f" + t] = ten(kh, tr);
        const vua = `p${kh}_${tr}`; if (++tr === TRANG) { tr = 0; kh++; }
        return { c, k, s: [vua, "f" + t, "ftl", ...(cu ? [`p${cu[0]}_${cu[1]}`] : [])] };
      };
      for (const t of "ABCD") { yc++; ban[t] = 1; const r = ghi(t); yield { l: T(`Ghi tệp ${b(t)} vào trang trống kế tiếp. Bảng dịch nhớ nó nằm ở đâu.`, `Write file ${b(t)} to the next empty page. The map remembers where it went.`), ...r, c: { ...r.c, ...dem() } }; }
      for (const t of "ABAB") { yc++; ban[t]++; const cu = moc[t], r = ghi(t); yield { l: T(`Sửa ${b(t)}. Không ghi đè được, nên bản mới sang trang khác, còn ${ten(...cu)} thành bản cũ.`, `Update ${b(t)}. It cannot be overwritten, so the new copy goes to another page and ${ten(...cu)} becomes stale.`), ...r, c: { ...r.c, ...dem() } }; }
      yield { l: T("Khối 0 đã đầy, nhưng một nửa là bản cũ. Muốn lấy lại chỗ thì phải xoá cả khối, mà trong đó còn dữ liệu đang dùng.", "Block 0 is full, but half of it is stale. To reclaim the space the whole block must be erased, and it still holds live data."), s: ["kh0"] };
      for (const t of "CDAB") { const r = ghi(t); yield { l: T(`<b>Dọn rác:</b> chép ${b(t)} còn dùng sang khối 1. Ổ ghi thêm một trang mà bạn không hề yêu cầu.`, `<b>Garbage collection:</b> copy live ${b(t)} to block 1. The drive writes a page you never asked for.`), ...r, c: { ...r.c, ...dem() } }; }
      xoa++;
      yield { l: T("<b>Xoá</b> cả khối 0. Việc này mất vài mili giây, lâu hơn đọc một trang hàng chục lần.", "<b>Erase</b> the whole of block 0. This takes milliseconds, tens of times longer than reading a page."), s: ["kh0"], c: { ...Object.fromEntries(o_[0].map((_, j) => [`p0_${j}`, ""])), ...dem() }, k: Object.fromEntries(o_[0].map((_, j) => [`p0_${j}`, ""])) };
      yield { l: T(`Bạn yêu cầu ghi ${yc} trang, ổ ghi ${that}: hệ số khuếch đại ghi là ${b((that / yc).toFixed(2))}. Để trống một phần ổ giúp con số này nhỏ lại.`, `You asked for ${yc} pages and the drive wrote ${that}: a write amplification of ${b((that / yc).toFixed(2))}. Leaving part of the drive free keeps this low.`), s: ["dem"] };
    },
  };

  // ---------------- Ngắt và DMA ----------------
  M.ngat = {
    ten: T("Ngắt và DMA", "Interrupts and DMA"), w: 900, h: 500,
    y: T("Thiết bị chậm hơn CPU rất nhiều. Có ba cách lấy dữ liệu từ nó: hỏi liên tục, chờ nó báo, hoặc nhờ mạch DMA chép hộ.", "Devices are far slower than the CPU. There are three ways to get their data: keep asking, wait to be told, or let a DMA circuit copy it."),
    chon: [["cach", T("Cách", "Method"), [["hoi", T("Hỏi liên tục", "Polling")], ["ngat", T("Ngắt", "Interrupts")], ["dma", "DMA"]]]],
    ve: () => `${day("tb-cpu", "M130 330 V260 H400 V190")}${day("cpu-ram", "M560 120 H640")}${day("tb-irq", "M250 380 H340")}${day("irq-cpu", "M480 340 V190")}${day("tb-dma", "M130 430 V474 H750 V430")}${day("dma-ram", "M750 330 V260")}${day("dma-irq", "M640 380 H560")}${day("cpu-dma", "M530 190 V290 H680 V330")}
      ${hop("cpu", 340, 50, 220, 140, "CPU", o("viec", 352, 84, 196, 40) + o("pc", 352, 136, 196, 36, "PC = 100"))}
      ${hop("ram", 640, 50, 230, 210, "RAM", [0, 1, 2, 3].map((i) => o("m" + i, 652 + i * 53, 84, 48, 40)).join("") + chu(652, 152, T("bảng địa chỉ xử lý ngắt", "interrupt vector table"), "phu") + o("vec", 652, 162, 206, 32, "IRQ 5 → 800") + chu(652, 216, T("ngăn xếp", "stack"), "phu") + o("nx", 740, 204, 118, 32))}
      ${hop("tb", 30, 330, 220, 100, T("Thiết bị", "Device"), o("vtb", 42, 366, 196, 44))}
      ${hop("irq", 340, 340, 220, 90, T("Bộ điều khiển ngắt", "Interrupt controller"), o("virq", 352, 376, 196, 40))}
      ${hop("dma", 640, 330, 230, 100, "DMA", o("vdma", 652, 366, 206, 44))}
      ${hop("dem", 30, 50, 260, 140, T("Lệnh CPU tốn cho việc này", "CPU instructions spent"), o("ton", 42, 90, 236, 40, "0") + chu(42, 164, T("việc khác làm được:", "other work done:"), "phu") + o("khac", 200, 146, 78, 32, "0"))}`,
    phan: [[T("Hỏi liên tục", "Polling"), T("Đơn giản, phản ứng nhanh nhất, nhưng CPU không làm gì khác. Hợp khi biết chắc dữ liệu tới ngay.", "Simple and fastest to react, but the CPU does nothing else. Good when data is certain to arrive at once.")], [T("Ngắt", "Interrupts"), T("Hợp với sự kiện thưa: phím bấm, nút nhấn, hết giờ.", "Good for rare events: keys, buttons, timers.")],
      ["DMA", T("Hợp với khối dữ liệu lớn: đĩa, mạng, âm thanh, ADC tốc độ cao. Con số lệnh ở đây chỉ để so sánh.", "Good for big blocks: disk, network, audio, fast ADC. The instruction counts here are only for comparison.")]],
    *buoc({ cach }) {
      const DL = [7, 2, 9, 4]; let ton = 0, khac = 0;
      const dem = () => ({ ton, khac });
      if (cach === "hoi") {
        for (let i = 0; i < 4; i++) {
          for (let j = 0; j < (i ? 1 : 2); j++) { ton += 100; yield { l: T(`CPU hỏi “xong chưa?” và nhận về “chưa”. Vòng lặp này chạy hàng trăm lần.`, `The CPU asks “ready?” and gets “no”. This loop runs hundreds of times.`), s: ["cpu", "tb-cpu", "tb"], g: [["tb-cpu", "?", 1], ["tb-cpu", T("chưa", "no")]], c: { viec: T("chờ thiết bị", "waiting"), vtb: T("đang chuẩn bị…", "preparing…"), ...dem() } }; }
          ton += 5;
          yield { l: T(`Có rồi: CPU đọc số ${b(DL[i])} rồi tự chép vào RAM.`, `Ready: the CPU reads ${b(DL[i])} and copies it to RAM itself.`), s: ["tb", "tb-cpu", "cpu", "cpu-ram", "ram", "m" + i], g: [["tb-cpu", DL[i]], ["cpu-ram", DL[i]]], c: { vtb: T("có dữ liệu", "data ready"), ["m" + i]: DL[i], ...dem() } };
        }
        yield { l: T(`Xong 4 số, tốn khoảng ${b(ton)} lệnh, gần như chỉ để hỏi. CPU không làm được việc nào khác.`, `4 numbers for about ${b(ton)} instructions, nearly all spent asking. No other work was done.`), s: ["dem"] };
      } else if (cach === "ngat") {
        for (let i = 0; i < 4; i++) {
          const pc = 100 + i * 40 + 12; khac += 100;
          yield { l: T("CPU làm việc khác trong lúc thiết bị chuẩn bị.", "The CPU does other work while the device prepares."), s: ["cpu"], c: { viec: T("chương trình chính", "main program"), pc: `PC = ${pc}`, vtb: T("đang chuẩn bị…", "preparing…"), virq: "", nx: "", ...dem() } };
          yield { l: T(`Có dữ liệu. Thiết bị kéo đường ngắt, bộ điều khiển chuyển ${b("IRQ 5")} tới CPU.`, `Data is ready. The device raises its line and the controller passes ${b("IRQ 5")} to the CPU.`), s: ["tb", "tb-irq", "irq", "irq-cpu", "cpu"], g: [["tb-irq", "!"], ["irq-cpu", "IRQ 5"]], c: { vtb: T("có dữ liệu", "data ready"), virq: "IRQ 5" } };
          ton += 12;
          yield { l: T(`CPU cất PC = ${pc} vào ngăn xếp, tra bảng rồi nhảy tới hàm xử lý ở địa chỉ 800.`, `The CPU saves PC = ${pc} on the stack, looks up the table and jumps to the handler at 800.`), s: ["cpu", "cpu-ram", "ram", "nx", "vec", "pc"], g: [["cpu-ram", pc], ["cpu-ram", 800, 1]], c: { nx: pc, pc: "PC = 800", viec: T("hàm xử lý ngắt", "interrupt handler"), ...dem() } };
          ton += 13;
          yield { l: T(`Hàm xử lý đọc số ${b(DL[i])}, chép vào RAM, rồi trả CPU về đúng chỗ cũ (PC = ${pc}).`, `The handler reads ${b(DL[i])}, stores it in RAM, and returns the CPU to where it was (PC = ${pc}).`), s: ["tb", "tb-cpu", "cpu", "cpu-ram", "m" + i, "nx"], g: [["tb-cpu", DL[i]], ["cpu-ram", DL[i]]], c: { ["m" + i]: DL[i], pc: `PC = ${pc}`, nx: "", viec: T("chương trình chính", "main program"), virq: "", ...dem() } };
        }
        yield { l: T(`Tốn ${b(ton)} lệnh cho 4 lần ngắt, và làm thêm được ${khac} lệnh việc khác. Nhưng một triệu byte mà ngắt một triệu lần thì lại quá tải.`, `${b(ton)} instructions for 4 interrupts, plus ${khac} instructions of other work. But a million bytes with a million interrupts would swamp the CPU.`), s: ["dem"] };
      } else {
        ton += 10;
        yield { l: T("CPU chỉ dặn một lần: lấy từ thiết bị, chép vào RAM từ ô 0, đủ 4 số thì báo.", "The CPU gives one order: take from the device, write to RAM from cell 0, report after 4 numbers."), s: ["cpu", "cpu-dma", "dma"], g: [["cpu-dma", T("4 số", "4 items")]], c: { viec: T("cài đặt DMA", "set up DMA"), vdma: T("còn 4", "4 left"), ...dem() } };
        for (let i = 0; i < 4; i++) {
          khac += 100;
          yield { l: T(`Số ${b(DL[i])} đi thẳng từ thiết bị vào RAM. CPU vẫn chạy chương trình chính.`, `${b(DL[i])} goes straight from the device to RAM. The CPU keeps running the main program.`), s: ["tb", "tb-dma", "dma", "dma-ram", "m" + i, "cpu"], g: [["tb-dma", DL[i]], ["dma-ram", DL[i]]], c: { viec: T("chương trình chính", "main program"), pc: `PC = ${112 + i * 40}`, vtb: T("gửi dữ liệu", "sending"), ["m" + i]: DL[i], vdma: T(`còn ${3 - i}`, `${3 - i} left`), ...dem() } };
        }
        ton += 25;
        yield { l: T("Đủ 4 số, DMA báo <b>một ngắt duy nhất</b>.", "All 4 done: the DMA raises <b>a single interrupt</b>."), s: ["dma", "dma-irq", "irq", "irq-cpu", "cpu"], g: [["dma-irq", "!"], ["irq-cpu", "IRQ 5"]], c: { virq: "IRQ 5", viec: T("dùng dữ liệu", "use the data"), ...dem() } };
        yield { l: T(`Chỉ tốn ${b(ton)} lệnh, và con số này gần như không đổi dù chép 4 số hay 4 triệu số. Lưu ý: khi có cache, CPU phải bỏ bản cũ trong cache trước khi đọc vùng DMA vừa ghi.`, `Only ${b(ton)} instructions, and almost the same for 4 numbers or 4 million. Note: with a cache, stale cached copies must be discarded before reading what the DMA wrote.`), s: ["dem"] };
      }
    },
  };

  // ---------------- Khung điều khiển chung ----------------
  let dem = 0;
  function dung(goc, ma, { doi } = {}) {
    const m = M[ma], so = ++dem, p = {}, giam = matchMedia("(prefers-reduced-motion: reduce)");
    for (const [k, , lua] of m.chon ?? []) p[k] = lua[0][0];
    for (const [k, , , , v] of m.so ?? []) p[k] = v;
    for (const [k, , v] of m.chu ?? []) p[k] = v;
    goc.className = "mt";
    goc.innerHTML = `<p class="mt-y">${m.y}</p><div class="mt-dat"></div><div class="mt-khung" tabindex="0" role="group" aria-label="${T("Mô hình", "Model")}: ${m.ten}"><svg viewBox="0 0 ${m.w} ${m.h}" aria-hidden="true"></svg></div>
      <p class="mt-loi" role="status"></p><div class="mt-nut"></div>
      <details class="mt-phan"><summary>${T("Từng phần làm gì?", "What does each part do?")}</summary><dl>${m.phan.map(([t, s]) => `<div><dt>${t}</dt><dd>${s}</dd></div>`).join("")}</dl></details>`;
    const svg = goc.querySelector("svg"), loi = goc.querySelector(".mt-loi"), dat = goc.querySelector(".mt-dat"), hang = goc.querySelector(".mt-nut");
    let buoc = [], i = 0, hen = 0, chay = false, luot = 0, phan = {};
    const nut = (s, ham, lop = "btn-control") => { const n = Object.assign(document.createElement("button"), { type: "button", className: lop, textContent: s }); n.addEventListener("click", ham); return n; };
    const nLui = nut(T("Bước trước", "Previous"), () => { dung_(); toi(i - 1); }), nToi = nut(T("Bước sau", "Next"), () => { dung_(); toi(i + 1); }), nChay = nut("", () => (chay ? dung_() : bat()), "btn-control btn-primary");
    const thanh = Object.assign(document.createElement("input"), { type: "range", min: 0, value: 0, className: "min-w-32 flex-1 accent-brand-600" }), dem_ = document.createElement("span");
    thanh.setAttribute("aria-label", T("Chọn bước", "Choose a step"));
    thanh.addEventListener("input", () => { dung_(); toi(+thanh.value); });
    hang.append(nChay, nLui, nToi, thanh, dem_);
    const veNut = () => { nChay.textContent = chay ? T("Tạm dừng", "Pause") : i >= buoc.length - 1 ? T("Chạy lại", "Replay") : T("Chạy", "Play"); };
    function dung_() { chay = false; clearTimeout(hen); veNut(); }
    function bat() { chay = true; if (i >= buoc.length - 1) toi(0); veNut(); henBuoc(); }
    function henBuoc() { clearTimeout(hen); if (chay) hen = setTimeout(() => { if (!goc.isConnected) return; if (document.hidden) return henBuoc(); toi(i + 1); if (i >= buoc.length - 1) dung_(); else henBuoc(); }, Math.max(1500, 650 * (buoc[i]?.g?.length ?? 0) + 900) + (buoc[i]?.l.length ?? 0) * 9); }

    function goi(ds, lan) {                                       // các gói dữ liệu lần lượt chạy dọc đường nối
      if (giam.matches) return;
      const cung = new Set(ds.map(([d]) => d)).size === ds.length && ds.length > 3;       // nhiều đường khác nhau cùng lúc (ALU, đường ống): chạy song song
      ds.forEach(([d, s, nguoc], n) => {
        const duong = phan[d]?.[0]; if (!duong) return;
        const dai = duong.getTotalLength(), g = document.createElementNS("http://www.w3.org/2000/svg", "g"), w = String(s).length * 8.5 + 16, tre = cung ? 0 : n * 600, lau = 560;
        g.setAttribute("class", "mt-goi"); g.style.opacity = 0;
        g.innerHTML = `<rect x="${-w / 2}" y="-13" width="${w}" height="26" rx="13"/><text>${thoat(s)}</text>`;
        svg.append(g);
        let dau;
        const ve = (t) => {
          if (lan !== luot) return g.remove();
          dau ??= t; const q = (t - dau - tre) / lau;
          if (q >= 1.25) return g.remove();
          if (q >= 0) { const e = Math.min(1, q), u = e < 0.5 ? 2 * e * e : 1 - 2 * (1 - e) ** 2, d_ = duong.getPointAtLength(dai * (nguoc ? 1 - u : u)); g.setAttribute("transform", `translate(${d_.x} ${d_.y})`); g.style.opacity = q > 1 ? (1.25 - q) * 4 : 1; }
          requestAnimationFrame(ve);
        };
        requestAnimationFrame(ve);
      });
    }
    function toi(n) {
      i = Math.max(0, Math.min(buoc.length - 1, n)); luot++;
      const d = buoc[i], chuyen = giam.matches;
      loi.innerHTML = d.l;
      for (const [k, ds] of Object.entries(phan)) for (const e of ds) {
        const cu = e.dataset.lop ?? "", moi = d.k_[k] ?? "";
        if (cu !== moi) { if (cu) e.classList.remove(cu); if (moi) e.classList.add(moi); e.dataset.lop = moi; }
        e.classList.toggle("sang", d.s.includes(k));
      }
      svg.querySelectorAll("[data-c]").forEach((e) => { const s = String(d.c_[e.dataset.c] ?? e.dataset.goc); if (e.textContent !== s) e.textContent = s; });
      svg.querySelectorAll("[data-b]").forEach((e) => { e.style.transition = chuyen ? "none" : ""; if (d.b_[e.dataset.b]) e.style.transform = d.b_[e.dataset.b]; });
      goi(d.g ?? [], luot);
      thanh.value = i; dem_.textContent = `${i}/${buoc.length - 1}`;
      nLui.disabled = !i; nToi.disabled = i >= buoc.length - 1; veNut();
    }
    function dungLai() {
      dung_(); luot++;
      svg.innerHTML = m.ve(p);
      phan = {}; svg.querySelectorAll("[data-k]").forEach((e) => (phan[e.dataset.k] ??= []).push(e));
      svg.querySelectorAll("[data-c]").forEach((e) => { e.dataset.goc = e.textContent; });
      const dau = m.dau?.(p) ?? {};
      buoc = [{ l: T("Bấm <b>Chạy</b>, hoặc đi từng bước.", "Press <b>Play</b>, or go step by step."), s: [], ...dau }, ...m.buoc(p)];
      let c = {}, k = {}, b_ = {};
      for (const d of buoc) { d.s ??= []; d.c_ = c = { ...c, ...d.c }; d.k_ = k = { ...k, ...d.k }; d.b_ = b_ = { ...b_, ...d.b }; }
      thanh.max = buoc.length - 1;
      const kq = goc.querySelectorAll(".mt-dat [data-an]"); kq.forEach((e) => { e.hidden = !(m.chon.find(([x]) => x === e.dataset.an)?.[3]?.(p) ?? p.kieu === "tu"); });
      toi(0);
    }
    for (const [k, ten, lua, khi] of m.chon ?? []) {
      const f = document.createElement("div"); f.className = "mt-chon"; if (khi) f.dataset.an = k;
      f.innerHTML = `<span id="mt${so}-${k}">${ten}</span><div class="toc-do" role="radiogroup" aria-labelledby="mt${so}-${k}">${lua.map(([v, s], j) => `<label><input type="radio" class="sr-only" name="mt${so}-${k}" value="${v}"${j ? "" : " checked"}>${s}</label>`).join("")}</div>`;
      f.addEventListener("change", (e) => { p[k] = e.target.value; dungLai(); });
      dat.append(f);
    }
    for (const [k, ten, min, max, v] of m.so ?? []) {
      const f = document.createElement("label"); f.className = "mt-chon";
      f.innerHTML = `<span>${ten}</span><input type="number" class="field mt-so" min="${min}" max="${max}" value="${v}">`;
      const o_ = f.lastElementChild;
      o_.addEventListener("input", () => { const x = Math.round(+o_.value); if (o_.value !== "" && x >= min && x <= max) { p[k] = x; dungLai(); } });
      o_.addEventListener("blur", () => { o_.value = p[k]; });
      dat.append(f);
    }
    for (const [k, ten, v] of m.chu ?? []) {
      const f = document.createElement("label"); f.className = "mt-chon"; f.dataset.an = k;
      f.innerHTML = `<span>${ten}</span><input type="text" class="field mt-ds" maxlength="60" value="${v}" autocomplete="off">`;
      f.lastElementChild.addEventListener("input", (e) => { p[k] = e.target.value; dungLai(); });
      dat.append(f);
    }
    dungLai();
    doi?.(ma);
    return { bat, dung: dung_ };
  }
  return { dung, M };
})();
