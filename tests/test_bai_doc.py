"""Bài đọc (nhập môn, khoa học máy tính, nhúng, TinyML): đủ mọi mục của nguồn, mã trong bài chạy ra đúng kết quả đã ghi, mạch mô phỏng chạy được, hai thứ tiếng, và các mô hình máy tính 2D."""
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import nhung  # noqa: E402
from app import app  # noqa: E402
from bai_doc import BAI_DOC, MACH, NGUON  # noqa: E402
from mon import BO_PHAN, MON_CUA_BAI, MUC  # noqa: E402
from thuat_toan.bai_tap_tt import BAI_THEO_BAI_HOC  # noqa: E402
from thuat_toan.dich import _VIET  # noqa: E402

GOC = Path(__file__).parent.parent
PHU = {the for b in BAI_DOC.values() for the in b["phu"]}
KHOI = [(k, m) for k, b in BAI_DOC.items() for loai, m in b["khoi"] if loai == "ma"]

# ---------- Sổ đối chiếu nguồn: mỗi mục phải có ít nhất một bài nhận dạy ----------
CIU = """how_to_use impostor language books prep_courses mistakes flashcards focus daily_plan coding_practice big_o amortized master linked_list ptr_ptr stack queue hash_table array jagged
 consistent_hashing bitwise complement parity duplicates tree_traversal bfs dfs bst heap priority_queue sorting stability linear_sorting graph_repr cycle scc bipartite recursion tail_recursion backtracking dp dp_text dp_blackjack dp_paren dp_guitar dp_rna
 combinatorics probability np approximation reductions fpt processes threads context_switch monitor livelock async gil testing mock integration di tdd string_search rabin_karp suffix_array tries unicode endianness osi tcp_udp http tls sockets cidr
 final_review resume interview_process behavioural questions_to_ask after_job system_design scalability estimates considerations cap paxos raft distributed_time fallacies nosql redis load_balancer cache_design sharding messaging kafka rabbitmq grpc protobuf serialization transactions_dc approx_query
 ex_short_url ex_kv ex_cache ex_unique_id ex_recommend ex_photo scale_cases compilers emacs vim unix information_theory entropy markov markov_text parallel gc hyperloglog bloom lsh veb augmented b_tree red_black splay treap tree_23 tree_234 n_ary kd_tree skip_list
 network_flow union_find median_finding karatsuba linear_programming convex_hull compression lz77 security web_security sandbox privilege_sep capabilities buffer_defence side_channel symbolic threat_model devops solid patterns patterns_behaviour uml video_series courses papers curriculum tsp crt all_pairs""".split()
CIU_BAI_CU = {                                                   # mục của Coding Interview University đã có bài mô phỏng riêng từ trước
    "binary_search": "tim_kiem", "avl": "avl", "topological_sort": "topo", "dijkstra": "dijkstra", "mst": "cay_khung", "kmp": "tim_xau", "a_star": "a_sao", "fft": "fft", "max_flow": "luong",
    "caches": "kt_cache", "lru_cache": "cache", "floating_point": "kt_float", "scheduling": "hdh_lap_lich", "virtual_memory": "kt_bo_nho_ao", "deadlock": "hdh_be_tac", "semaphore": "hdh_semaphore", "hamming": "ic_hamming", "cpu_executes": "kt_lc3", "n_queens": "hau", "huffman": "huffman", "dns": "hk_dns", "rsa": "hk_rsa"}
EMB = """c_easy c_medium c_advanced cpp_easy cpp_medium cpp_advanced c_cpp_easy data_structures driver_basics device_tree alsa_driver drm_driver v4l2_driver spi_i2c_uart usb_driver network_driver embedded generic ipc kernel_dma kernel_interrupts
 kernel_topics linux_booting linux_fs kernel_debug kernel_internals kernel_process gstreamer gst_plugins gpu multimedia_basics video_coding soft_skills logical_puzzles toolchains git yocto todo_atf todo_bsp todo_bootloader todo_client todo_debugging_tools todo_devtools
 todo_docs todo_file_systems todo_hal todo_leadership todo_poc todo_protocols todo_quality todo_drivers gpio hdmi mipi_csi2 iio regulator ffmpeg""".split()
TINYML = [f"w:{i}" for i in (*range(1, 22), "A", "B")] + [f"q:{i}" for i in range(1, 6)] + [f"c:{i}" for i in range(1, 11)]     # chương của ba cuốn sách


def test_moi_muc_cua_nguon_deu_co_bai_day():
    assert not {f"b{i:03}" for i in range(378)} - PHU                                 # 378 bài của blog Lập trình – Điện tử
    assert not {f"ciu:{m}" for m in CIU} - PHU and not {f"emb:{m}" for m in EMB} - PHU
    assert not {ten: k for ten, k in CIU_BAI_CU.items() if k not in MUC}
    ai = [k for k in BAI_DOC if k.startswith("ai_")]                                 # 30 chủ đề kỹ sư AI, bài mở đầu và dự án cuối
    assert not [k for k in BAI_DOC if k.startswith(("pe_", "do_", "ha_", "sc_")) and not BAI_THEO_BAI_HOC.get(k)]     # bài prompt, DevOps, harness, an ninh mạng nào cũng có bài tập
    assert {f"ai:{i}" for i in range(32)} <= PHU and len(ai) == 32 and not [k for k in ai if not BAI_THEO_BAI_HOC.get(k)]
    assert not [c for c in TINYML if not any(p == c or p.startswith(c + ".") for p in PHU)]


def test_khoa_lien_ket_va_nguon():
    assert set(BAI_DOC) <= set(MON_CUA_BAI)
    assert not {(k, x) for k, b in BAI_DOC.items() for x in b["lien_quan"] if x not in MUC}
    assert set(NGUON) == {n for b in BAI_DOC.values() for n in b["nguon"]} and all(url.startswith("http") for _, url in NGUON.values())
    for k, b in BAI_DOC.items():
        assert b["nguon"] and b["hoi"], k
        for c in b["hoi"]:
            assert sum(dung for dung, _ in c["dap"]) == 1 and len(c["dap"]) > 1, (k, c["hoi"])
    assert set(MACH) == {k for k in BAI_DOC if k.startswith("nh_")}                    # bài nhúng nào cũng có mạch và mã Arduino
    assert all(k in MUC for _, ds in BO_PHAN.values() for k in ds)


def _chu(b):
    for loai, k in b["khoi"]:
        if loai in ("h", "p", "sai"):
            yield k
        elif loai == "ds":
            yield from k
        elif loai == "bang":
            for vi, en in k:
                assert len(vi) == len(en) and len(k) > 1, vi
                yield from (o for o in zip(vi, en) if any(o))      # ô góc trái của bảng để trống được
    for c in b["hoi"]:
        yield from (c["hoi"], *(d for _, d in c["dap"]), *([c["giai"]] if c["giai"] else []))


def test_du_hai_thu_tieng():
    for k, b in BAI_DOC.items():
        for vi, en in _chu(b):
            assert en and not _VIET.search(en), (k, en[:80])
    for k, m in KHOI:
        assert not _VIET.search(m["ma"] + (m["ra"] or "")), (k, m["ma"][:80])   # mã dùng chung cho hai bản


@pytest.mark.parametrize("lang", ["vi", "en"])
def test_trang_mo_duoc(lang):
    khach = app.test_client()
    for k in BAI_DOC:
        r = khach.get(f"/bai/{k}?lang={lang}")
        trang = r.get_data(as_text=True)
        assert r.status_code == 200 and ('id="mo-mach"' in trang) == (k in MACH), k
    for u in ("/ban-do", "/lap-trinh-nhung", "/tinyml", "/ky-su-ai", *(f"/mo-hinh-may-tinh?mo={m}" for m in BO_PHAN)):
        assert khach.get(u).status_code == 200, u
    assert khach.get("/bai/khong_co").status_code == 404
    assert 'id="may-tinh"' in khach.get("/thuat-toan?algo=kt_cache").get_data(as_text=True)


def _chay(m):
    if m["nn"] == "py":
        r = subprocess.run([sys.executable, "-I", "-c", m["ma"]], capture_output=True, text=True, timeout=60)
        return r.stdout, r.stderr
    with tempfile.TemporaryDirectory() as t:
        tep, ra = Path(t) / f"a.{m['nn']}", str(Path(t) / "a")
        tep.write_text(m["ma"], encoding="utf-8")
        lenh = {"c": ["gcc", "-std=c2x"], "cpp": ["g++", "-std=c++20"]}.get(m["nn"])
        lenh = [*lenh, "-O1", "-Wall", "-Wextra", "-Wno-unused-parameter", str(tep), "-o", ra, "-lm"] if lenh else ["rustc", "--edition", "2024", "-Copt-level=1", str(tep), "-o", ra]
        d = subprocess.run(lenh, capture_output=True, text=True)
        if d.returncode or d.stderr:
            return "", d.stderr
        r = subprocess.run([ra], input="", capture_output=True, text=True, timeout=60)
        return r.stdout, r.stderr


@pytest.mark.parametrize("nn", [pytest.param("py"), pytest.param("c", marks=pytest.mark.skipif(not shutil.which("g++"), reason="cần gcc và g++")),
                                pytest.param("rs", marks=pytest.mark.skipif(not shutil.which("rustc"), reason="cần rustc"))])
def test_ma_trong_bai_ra_dung_ket_qua(nn):
    ds = [(k, m) for k, m in KHOI if m["chay"] and {"cpp": "c"}.get(m["nn"], m["nn"]) == nn]
    with ThreadPoolExecutor(4) as e:
        for (k, m), (ra, loi) in zip(ds, e.map(lambda x: _chay(x[1]), ds)):
            assert not loi and ra.rstrip() == (m["ra"] or "").rstrip(), f"{k}: {loi[:300] or ra[:300]}"


@pytest.mark.skipif(not (shutil.which("g++") and shutil.which("node")), reason="cần g++ và Node.js")
@pytest.mark.parametrize("phan", range(4))
def test_mach_va_ma_cua_bai_nhung(phan):
    khoa = list(MACH)[phan::4]
    goi = {nn: {k: (MACH[k]["mach"], MACH[k]["giay"], MACH[k]["bo"], MACH[k]["ma"]) for k in khoa if MACH[k]["nn"] == nn} for nn in ("ino", "rs", "fw")}
    kq = {**nhung.chay(goi["ino"]), **(nhung.chay_rs(goi["rs"]) if shutil.which("rustc") else {}), **nhung.chay_fw(goi["fw"])}
    for k, r in kq.items():
        assert not r["loi"] and not r["canh"] and (r["ra"] or r["doi"]), (k, r["loi"], r["canh"])      # chạy hết, không cảnh báo, có điều để nhìn


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node.js")
@pytest.mark.parametrize("lang", ["vi", "en"])
def test_mo_hinh_may_tinh(lang):
    ma = f"const document={{documentElement:{{lang:'{lang}'}}}};" + (GOC / "static/js/may_tinh.js").read_text(encoding="utf-8") + r"""
    const ra = {bo: Object.keys(mayTinh.M), loi: [], cpi: {}, alu: [], cpu: {}, chu: []};
    for (const [ma, M] of Object.entries(mayTinh.M)) {
      let to = (M.chon ?? []).reduce((ds, [k, , l]) => ds.flatMap((d) => l.map(([v]) => ({...d, [k]: v}))), [{}]);
      const goc = Object.fromEntries([...(M.so ?? []).map(([k, , , , v]) => [k, v]), ...(M.chu ?? []).map(([k, , v]) => [k, v])]);
      for (const p of to) {
        const q = {...goc, ...p}, svg = M.ve(q), co = (k) => svg.includes(`data-k="${k}"`), buoc = [...M.buoc(q)];
        ra.chu.push(M.ten, M.y, svg.replace(/<[^>]+>/g, " "), ...M.phan.flat());
        for (const d of buoc) { ra.chu.push(d.l, ...Object.values(d.c ?? {}).map(String)); for (const k of [...(d.s ?? []), ...Object.keys(d.c ?? {}), ...Object.keys(d.k ?? {}), ...(d.g ?? []).map((x) => x[0])]) if (!co(k) && !svg.includes(`data-c="${k}"`)) ra.loi.push([ma, k]); }
        if (ma === "duong_ong") ra.cpi[p.ct + p.tat] = parseInt(buoc.at(-1).c.cpi);
        if (ma === "cpu") for (const [a, b] of [[3, 5], [9, 2], [4, 4]]) ra.cpu[[p.ct, a, b]] = [...M.buoc({...q, a, b})].reduce((x, d) => d.c?.m14 ?? x, null);
        if (ma === "alu") for (const [a, b] of [[90, 60], [255, 1], [-128, 1], [5, 5], [0, 200]]) { const c = [...M.buoc({...q, a, b})].at(-1).c; ra.alu.push([p.phep, a & 255, b & 255, c.co, +/\d+/.exec(c.so)[0]]); }
      }
    }
    console.log(JSON.stringify(ra));"""
    r = subprocess.run(["node", "-"], input=ma, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-1500:]
    kq = json.loads(r.stdout)
    assert kq["bo"] == list(BO_PHAN) and not kq["loi"]
    # số nhịp của đường ống năm tầng: n + 4 cộng số nhịp chờ (không chuyển tiếp: 2 mỗi lần phụ thuộc sát nhau; nạp rồi dùng: 1; nhánh sai: 2)
    assert kq["cpi"] == {"doc_lap1": 8, "doc_lap0": 8, "phu_thuoc1": 8, "phu_thuoc0": 12, "nap1": 8, "nap0": 11, "nhanh1": 9, "nhanh0": 9}
    for k, v in kq["cpu"].items():
        ct, a, b = k.split(",")
        assert v == {"cong": int(a) + int(b), "max": max(int(a), int(b)), "dem": 0}[ct], k
    for phep, a, b, co, so in kq["alu"]:
        that = {"+": a + b, "−": a - b, "AND": a & b, "OR": a | b, "XOR": a ^ b}[phep]
        assert so == that & 255, (phep, a, b)
        Z, N, C, V = (x.split("=")[1] for x in co.split())
        assert Z == str(int(so == 0)) and N == str(so >> 7), co
        if len(phep) == 1:
            dau = [x - 256 if x > 127 else x for x in (a, b)]
            th = dau[0] + dau[1] if phep == "+" else dau[0] - dau[1]
            assert C == str(int(that > 255 if phep == "+" else a >= b)) and V == str(int(not -128 <= th <= 127)), (phep, a, b, co)
    if lang == "en":
        assert not [c for c in kq["chu"] if _VIET.search(c)]
