// Chạy mã Python của người học ngay trong trình duyệt (Pyodide trong Web Worker), không gửi lên máy chủ.
// Trang có thể dừng vòng lặp vô hạn bằng terminate(). app.py đặt CSP riêng cho tệp này, chỉ mở thêm CDN dưới đây.
const GOC = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
const KHUNG = `
import io, json, sys, traceback

class _Ra(io.StringIO):
    han = 200_000
    def write(self, s):
        if self.tell() > self.han:
            raise RuntimeError(f"output > {self.han}")
        return super().write(s)

def _nhap(loi_nhac=""):
    d = sys.stdin.readline()
    if not d:
        raise EOFError("EOF when reading a line")
    return d.rstrip("\\n")

def _chay(ma, vao, tep, khung=None):
    cu, ra, loi = (sys.stdin, sys.stdout), _Ra(), ""
    if khung:
        ra.han = 5_000_000                # khung in dữ liệu mô phỏng; nó tự giới hạn phần người học in ra
    sys.stdin, sys.stdout = io.StringIO(vao + "\\n"), ra
    try:
        exec(compile(khung or ma, "bai.py", "exec"), {"__name__": "__main__", "input": _nhap, "TEP": json.loads(tep), "MA": ma})
    except SystemExit:
        pass
    except BaseException as e:
        # có khung chấm (SQL, Git, Dockerfile) thì vết lỗi chỉ vào mã của khung, người học chỉ cần câu báo lỗi
        loi = str(e) or type(e).__name__ if khung else "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next))
    finally:
        sys.stdin, sys.stdout = cu
    return [ra.getvalue(), loi]
`;
const san = (async () => {
  importScripts(GOC + "pyodide.js");
  const py = await loadPyodide({ indexURL: GOC });
  if (location.hash === "#sqlite3") await py.loadPackage("sqlite3");   // không có sẵn trong lõi Pyodide
  py.runPython(KHUNG);
  return py.globals.get("_chay");
})();
san.then(() => postMessage({ san: true }), (e) => postMessage({ hong: String(e) }));
onmessage = async ({ data: { ma, cacVao, tep = {}, khung } }) => {
  const chay = await san;
  cacVao.forEach((vao, i) => {
    const kq = chay(ma, vao, JSON.stringify(tep), khung), [ra, loi] = kq.toJs();
    kq.destroy();
    postMessage({ i, ra, loi });
  });
};
