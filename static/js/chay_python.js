// Chạy mã Python của người học ngay trong trình duyệt (Pyodide trong Web Worker), không gửi lên máy chủ.
// Trang có thể dừng vòng lặp vô hạn bằng terminate(). app.py đặt CSP riêng cho tệp này, chỉ mở thêm CDN dưới đây.
const GOC = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
const KHUNG = `
import io, sys, traceback

class _Ra(io.StringIO):
    def write(self, s):
        if self.tell() > 200_000:
            raise RuntimeError("output > 200000")
        return super().write(s)

def _nhap(loi_nhac=""):
    d = sys.stdin.readline()
    if not d:
        raise EOFError("EOF when reading a line")
    return d.rstrip("\\n")

def _chay(ma, vao):
    cu, ra, loi = (sys.stdin, sys.stdout), _Ra(), ""
    sys.stdin, sys.stdout = io.StringIO(vao + "\\n"), ra
    try:
        exec(compile(ma, "bai.py", "exec"), {"__name__": "__main__", "input": _nhap})
    except SystemExit:
        pass
    except BaseException as e:
        loi = "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next))
    finally:
        sys.stdin, sys.stdout = cu
    return [ra.getvalue(), loi]
`;
const san = (async () => {
  importScripts(GOC + "pyodide.js");
  const py = await loadPyodide({ indexURL: GOC });
  py.runPython(KHUNG);
  return py.globals.get("_chay");
})();
san.then(() => postMessage({ san: true }), (e) => postMessage({ hong: String(e) }));
onmessage = async ({ data: { ma, cacVao } }) => {
  const chay = await san;
  cacVao.forEach((vao, i) => {
    const kq = chay(ma, vao), [ra, loi] = kq.toJs();
    kq.destroy();
    postMessage({ i, ra, loi });
  });
};
