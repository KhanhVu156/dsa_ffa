// Dịch và chạy mã C/C++ của người học ngay trong trình duyệt (Clang bản WebAssembly trong Web Worker), không gửi lên máy chủ.
// Chương trình đã dịch chỉ thấy các hàm WASI viết dưới đây: đọc input, ghi output, giờ, số ngẫu nhiên; không có tệp và mạng.
const GOC = "https://cdn.jsdelivr.net/npm/@yowasp/clang@22.0.0-git20695-13/gen/bundle.js";
const MAX_RA = 200_000;
const co = ["-O1", "-I.", "-Wl,--max-memory=268435456", "-Wl,-z,stack-size=8388608", "-lc-printscan-long-double"];
const LENH = {
  c: ["clang", "bai.c", "-std=c17", "-lm", ...co],
  cpp: ["clang++", "bai.cpp", "-std=c++20", "-fno-exceptions", ...co],
};
// Clang này không kèm <bits/stdc++.h> của GCC
const STDCPP = `algorithm array bit bitset cassert cctype climits cmath cstdint cstdio cstdlib cstring deque functional iomanip iostream
iterator limits list map memory numeric optional queue random set sstream stack string string_view tuple unordered_map unordered_set utility vector`
  .split(/\s+/).map((t) => `#include <${t}>\n`).join("")
  + "namespace std { template <class T> T __gcd(T a, T b) { return gcd(a, b); } template <class T> int __lg(T n) { return bit_width((make_unsigned_t<T>)n) - 1; } }\n";

const bo = import(GOC);
bo.then(() => postMessage({ san: true }), (e) => postMessage({ hong: String(e) }));

async function dich(nn, ma) {
  const { runClang } = await bo, chu = new TextDecoder();
  let loi = "";
  const ghi = (b) => { if (b) loi += chu.decode(b, { stream: true }); };
  const [lenh, tep, ...doiSo] = LENH[nn];
  try {
    const ra = await runClang([lenh, tep, ...doiSo, "-o", "bai.wasm"], { [tep]: ma, bits: { "stdc++.h": STDCPP } }, { stdout: ghi, stderr: ghi });
    return { mo: await WebAssembly.compile(ra["bai.wasm"]) };
  } catch (e) {
    return { loi: loi || String(e) };
  }
}

class Thoat { constructor(ma) { this.ma = ma; } }

function chay(mo, vao) {
  const doc = new TextEncoder().encode(vao + "\n"), chu = new TextDecoder();
  let nho, daDoc = 0, daGhi = 0, ra = "", loi = "";
  const dv = () => new DataView(nho.buffer);
  const wasi = {
    fd_read(fd, iov, n, kq) {
      if (fd) return 8;
      let tong = 0;
      for (; n--; iov += 8) {
        const p = doc.subarray(daDoc, daDoc + dv().getUint32(iov + 4, true));
        new Uint8Array(nho.buffer).set(p, dv().getUint32(iov, true));
        daDoc += p.length;
        tong += p.length;
      }
      dv().setUint32(kq, tong, true);
      return 0;
    },
    fd_write(fd, iov, n, kq) {
      if (fd !== 1 && fd !== 2) return 8;
      let tong = 0;
      for (; n--; iov += 8) {
        const p = new Uint8Array(nho.buffer, dv().getUint32(iov, true), dv().getUint32(iov + 4, true));
        if (fd === 1) ra += chu.decode(p, { stream: true }); else loi += new TextDecoder().decode(p);
        tong += p.length;
      }
      daGhi += tong;
      if (daGhi > MAX_RA) throw new Error("output > " + MAX_RA);
      dv().setUint32(kq, tong, true);
      return 0;
    },
    fd_fdstat_get(fd, kq) {
      if (fd > 2) return 8;
      new Uint8Array(nho.buffer).fill(0, kq, kq + 24);
      dv().setUint8(kq, 2);                      // thiết bị ký tự: libc đẩy output ra sau mỗi dòng
      return 0;
    },
    environ_sizes_get(a, b) { dv().setUint32(a, 0, true); dv().setUint32(b, 0, true); return 0; },
    environ_get: () => 0,
    clock_time_get(_, __, kq) { dv().setBigUint64(kq, BigInt(Math.round((performance.timeOrigin + performance.now()) * 1e6)), true); return 0; },
    random_get(p, n) { for (let i = 0; i < n; i += 65536) crypto.getRandomValues(new Uint8Array(nho.buffer, p + i, Math.min(65536, n - i))); return 0; },
    proc_exit(ma) { throw new Thoat(ma); },
    fd_prestat_get: () => 8,
  };
  try {
    const { exports } = new WebAssembly.Instance(mo, { wasi_snapshot_preview1: new Proxy(wasi, { get: (o, t) => o[t] ?? (() => 52) }) });
    nho = exports.memory;
    exports._start();
  } catch (e) {
    if (!(e instanceof Thoat)) loi += e.message;
    else if (e.ma) loi += `exit code ${e.ma}`;
  }
  return { ra, loi };
}

onmessage = async ({ data: { ma, cacVao, nn } }) => {
  const { mo, loi } = await dich(nn, ma);
  postMessage({ dich: true, loi });
  if (mo) cacVao.forEach((vao, i) => postMessage({ i, ...chay(mo, vao) }));
};
