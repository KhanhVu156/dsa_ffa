// Chạy một chương trình Arduino đã biên dịch bằng g++ cùng máy giải mạch của web: đọc lệnh bo_* từ stdin, trả lời ra stdout, ghi kết quả vào tệp.
// node chay_nhung.js <tệp mạch> <giây> <tệp kết quả> <tệp chữ gõ vào> [tệp .wasm của chương trình Rust: chạy thẳng, không qua ống]
const fs = require("fs"), path = require("path"), vm = require("vm");
const js = path.join(__dirname, "../static/js/");
for (const t of ["bo_mach", "linh_kien", "mach", "chay_mach"]) vm.runInThisContext(fs.readFileSync(js + t + ".js", "utf8"), t);
const [, , tepMach, giay, tepRa, tepNhap, tepWasm] = process.argv, chu = fs.readFileSync(tepMach, "utf8");
let kho = Buffer.alloc(0);
const o = Buffer.alloc(65536);
function dong() {
  for (;;) {
    const k = kho.indexOf(10);
    if (k >= 0) { const s = kho.toString("latin1", 0, k); kho = kho.subarray(k + 1); return s; }
    const n = fs.readSync(0, o);
    if (!n) return null;
    kho = Buffer.concat([kho, o.subarray(0, n)]);
  }
}
const gui = (s) => fs.writeSync(1, s + "\n");
let vet = null, loi = "";
const bo = moMach({ chu, giay: +giay, tuKhong: true, hanMay: 9e4, en: true, nhap: JSON.parse(fs.readFileSync(tepNhap, "utf8")) }, (v) => { vet = v; });
const goiLai = (ham) => { gui("c " + ham); phucVu(true); };
function phucVu(long) {
  for (let s; (s = dong()) !== null;) {
    const [ten, ...a] = s.split(" ");
    if (ten === "x") { if (long) return; continue; }
    let r = 0;
    if (ten === "in") bo.in(Buffer.from(a[0] ?? "", "hex").toString());
    else if (ten === "ngat") bo.ngat(+a[0], +a[1], a[2] === "-1" ? null : () => goiLai(a[2]));
    else if (ten === "hen") bo.hen(a[0], +a[1], +a[2], a[3] === "-1" ? null : () => goiLai(a[3]));
    else if (ten === "tat") bo.hen("tone" + a[0], +a[1], 0, +a[1] > 0 ? () => bo.ghi(+a[0], 0) : null);
    else if (ten === "mang") { gui("s " + Buffer.from(bo.mang(Buffer.from(a[0] ?? "", "hex").toString())).toString("hex")); continue; }
    else r = +(bo[ten](...a.map(Number)) ?? 0);
    gui("r " + r);
  }
}
if (tepWasm) {
  globalThis.postMessage = () => {};
  vm.runInThisContext(fs.readFileSync(js + "chay_rust.js", "utf8"), "chay_rust");
  loi = chayMach(new WebAssembly.Module(fs.readFileSync(tepWasm)), bo);
} else try { phucVu(false); } catch (e) { if (!bo.laHet(e)) loi = e.message; }
if (!tepWasm) try { gui("q"); } catch { /* chương trình đã thoát */ }
const ban = mach.doc(chu), p = mach.may(ban).pt.find((q) => q.loai === "VDK"), nhac = [];
if (vet) {
  for (const [m, s] of boMach.loi(p, vet.theo, boMach.dungChan(ban, p), (vi, en) => en, (v, d) => mach.gon(v, d))) nhac.push([m, s]);
}
const nut = Object.fromEntries(Object.entries(ban.ten).map(([t, i]) => [t, vet && i >= 0 ? [Math.min(...vet.x.map((x) => x[i])), Math.max(...vet.x.map((x) => x[i]))] : null]));
fs.writeFileSync(tepRa, JSON.stringify({ ra: vet?.ra ?? "", het: vet?.het ?? 0, cat: vet?.cat ?? "", doi: vet?.che?.length ?? 0, nhac, nut, loi, lk: Object.fromEntries(Object.entries(vet?.lk ?? {}).map(([k, v]) => [k, v.at(-1)?.[1] ?? null])), vt: vet?.vt ?? {}, dien: vet?.dien ?? [], song: (vet?.song ?? []).map((s) => [s.ten, s.t.length]) }));
