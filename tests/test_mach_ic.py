"""Phần vi mạch: mạch mô phỏng khớp công thức và ví dụ trong sách, bài tập chấm đúng, trang chạy được."""
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app import app
from mach_ic import BAI_IC, BAI_TAP_IC, cham, chi_so, de_bai
from mach_ic import bai_tap as bt
from thuat_toan.dich import _VIET

GOC = Path(__file__).parent.parent


def node(lang, *tep, them=""):
    ma = f"const document={{documentElement:{{lang:'{lang}'}}}},matchMedia=()=>({{matches:false}});" + "".join((GOC / t).read_text(encoding="utf-8") for t in tep) + them
    r = subprocess.run(["node", "-"], input=ma, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-2000:]
    return r.stdout


JS = ("static/js/bo_mach.js", "static/js/mach.js", "static/js/mach_ve.js", "static/js/mach_bai.js")
can_node = pytest.mark.skipif(not shutil.which("node"), reason="cần Node.js")


@can_node
@pytest.mark.parametrize("lang", ["vi", "en"])
def test_moi_canh_dung_cong_thuc(lang):
    assert [d for d in node(lang, *JS, "tests/mach_ic.js").split("\n") if d.startswith("SAI")] == []


@can_node
def test_moi_bai_co_canh():
    assert set(node("vi", *JS, them="console.log(Object.keys(CANH).join(' '))").split()) == set(BAI_IC)
    assert {b["canh"] for b in BAI_TAP_IC.values() if b.get("canh")} <= set(BAI_IC)


# Số liệu ví dụ trong sách: (sách, cảnh, giá trị linh kiện, dòng của bảng so sánh, kết quả mô phỏng phải ra, sai số cho phép)
SACH = [
    ("Franco vd 1.2, a = 100", "oa_vong_kin", {"vi": 1, "R1": 2000, "R2": 18000, "a": 100}, 0, 10 / (1 + 10 / 100), 0.002),
    ("Franco vd 1.2, a = 10^4", "oa_vong_kin", {"vi": 1, "R1": 2000, "R2": 18000, "a": 1e4}, 0, 10 / (1 + 10 / 1e4), 0.002),
    ("Franco vd 3.8, 1 kHz Q = 5: K = 2,8", "oa_loc2", {"R": 15920, "C": 1e-8, "Q": 5}, 0, 2.8, 0.005),
    ("Franco vd 5.1, IB = 80 nA: 175 mV", "oa_lech", {"vos": 0, "ib": 80e-9, "ios": 0, "R1": 22e3, "R2": 2.2e6, "rp": 0}, 2, 0.175, 0.02),
    ("Franco vd 9, Schmitt ±5 V", "oa_so_sanh", {"R1": 5000, "R2": 8000, "A": 10, "n": 0}, 0, 5, 0.01),
    ("Franco vd 10.3, 50 kHz", "oa_555", {"RA": 14400, "RB": 7210, "C": 1e-9, "vcc": 5}, 0, 50e3, 0.02),
    ("Franco vd 10.3, 75 %", "oa_555", {"RA": 14400, "RB": 7210, "C": 1e-9, "vcc": 5}, 1, 75, 0.01),
    ("Razavi: nhiễu của 1 pF ở 300 K là 64,3 µV", "mos_nhieu", {"R": 1000, "C": 1e-12, "T": 300}, 1, 64.3e-6, 0.02),
    ("Razavi: (1 + R2/R3) ln n = 17,2 cho bandgap", "mos_bandgap", {"T": 300, "n": 31, "tl": 4}, 1, 0.75 + 17.2 * 0.026, 0.05),
    ("Wakerly 14.4: 100 pF qua 100 Ω, 8,5 ns", "ic_tai_tu", {"Rn": 100, "C": 1e-10, "V": 5}, 0, 8.5e-9, 0.02),
    ("Wakerly 14.4: 100 pF qua 200 Ω, 17 ns", "ic_tai_tu", {"Rp": 200, "C": 1e-10, "V": 5}, 1, 17e-9, 0.02),
    ("Floyd 12-2: 5,1 V ra 0101", "ic_sar", {"vi": 5.1}, 4, 5, 0.001),
    ("Gray 3.3.1: −7,25 (sách lấy VT = 26 mV)", "bjt_ce", {"ic": 1e-4, "bf": 100, "RC": 5e3, "RL": 1e4, "RS": 2e4, "va": 1e9}, 2, 7.25, 0.01),
    ("Gray 4.2: gương dòng lệch 22 %", "bjt_guong", {"I": 1e-4, "n": 1, "vo": 30, "bf": 200, "va": 130}, 3, 22, 0.05),
    ("Gray 4.4.1: Widlar 5 µA cần 27,4 kΩ", "bjt_widlar", {"R1": 4300, "R2": 27400}, 1, 5e-6, 0.02),
    ("Razavi vd 7.9: 100/0,5, gm = 10 mS, fC = 500 kHz", "nh_1f", {"W": 1e-4, "L": 5e-7, "I": 5e-3, "K": 1.06e-25}, 2, 500e3, 0.02),
    ("Razavi 14.1: Vm = 0,2 Vov, nguồn chung méo 5 %", "mos_phi_tuyen", {"l": 0, "a": 0.08, "v": 0.4}, 0, 5, 0.01),
    ("Razavi 14.1: Vm = 0,2 Vov, cặp vi sai méo 0,125 %", "mos_phi_tuyen", {"l": 1, "a": 0.08, "v": 0.4}, 1, 0.125, 0.03),
    ("Gray 11.9: f3dB = 27 kHz thì fN = 42 kHz", "nh_bang", {"n": 1, "R": 1e4, "C": 5.895e-10}, 1, 42.4e3, 0.02),
    ("Gray 4.100: Wilson β = 100 lệch 2/10202", "bjt_wilson", {"I": 1e-4, "bf": 100, "va": 100, "vo": 5}, 0, 200 / 10202, 0.02),
    ("Gray 1.8: n = 1,5 thì gm/I = 26 µA/V cho mỗi µA", "mos_duoi", {"n": 1.5}, 2, 25.8, 0.02),
    ("Wakerly 14.5.4: 1,5 kΩ, 100 pF lên với τ = 150 ns", "ic_ho_mang", {"R": 1500, "C": 1e-10, "b": 0}, 1, 150e-9, 0.02),
    ("Wakerly 14.5.4: 80 Ω, 100 pF xuống với τ ≈ 8 ns", "ic_ho_mang", {"R": 1500, "C": 1e-10, "b": 0}, 2, 8e-9, 0.06),
    ("Fiore DC 3.3: 9 V, 40 Ω", "md_ohm", {"V": 9, "R": 40}, 1, 2.025, 0.001),
    ("Fiore DC 3.7: chia áp ra 4 V", "md_noi_tiep", {"E": 12, "R1": 200, "R2": 100}, 1, 4, 0.001),
    ("Fiore DC 4.2: 10 A chia ra 2,5 A", "md_song_song", {"I": 10, "R1": 15, "R2": 5}, 1, 2.5, 0.001),
    ("Fiore DC 5.2: mạch thang 4,2 kΩ", "md_hon_hop", {"R1": 3000, "R2": 1500, "R3": 1200, "R4": 8000, "R5": 12000}, 2, 4200, 0.001),
    ("Fiore DC 7.1: Vb = 11,379 V", "md_nut", {"E1": 15, "E2": 6, "R1": 1000, "R2": 4000, "R3": 5000}, 0, 11.379, 0.001),
    ("Fiore DC 6.4: chỉ có 15 V", "md_chong_chat", {"E1": 15, "E2": 6, "R1": 1000, "R2": 4000, "R3": 5000}, 0, 10.34, 0.001),
    ("Fiore DC 6.4: chỉ có 6 V", "md_chong_chat", {"E1": 15, "E2": 6, "R1": 1000, "R2": 4000, "R3": 5000}, 1, 1.034, 0.001),
    ("Kuphaldt DC 10.3: dòng vòng 5 A", "md_vong", {"E1": 28, "E2": 7, "R1": 4, "R2": 2, "R3": 1}, 0, 5, 0.001),
    ("Kuphaldt DC 10.3: dòng vòng 1 A", "md_vong", {"E1": 28, "E2": 7, "R1": 4, "R2": 2, "R3": 1}, 1, 1, 0.001),
    ("Fiore DC 6.5: Eth", "md_thevenin", {"E": 10, "R1": 100, "R2": 800, "R3": 200, "RL": 1000}, 0, 8.889, 0.001),
    ("Fiore DC 6.5: Rth", "md_thevenin", {"E": 10, "R1": 100, "R2": 800, "R3": 200, "RL": 1000}, 2, 288.89, 0.001),
    ("Fiore DC 6.5: Vc", "md_thevenin", {"E": 10, "R1": 100, "R2": 800, "R3": 200, "RL": 1000}, 3, 6.897, 0.001),
    ("Kuphaldt DC 8.3: đồng hồ chỉ 0,8889 V", "md_do", {"E": 24, "R": 250e6, "Rm": 10e6}, 0, 0.8889, 0.001),
    ("Fiore DC 8.6: 39,35 V sau 50 ms", "md_rc", {"E": 100, "R": 5e4, "C": 2e-6}, 1, 39.35, 0.005),
    ("Fiore DC 9.5: 31,66 mA sau 2 µs", "md_rl", {"E": 9, "R": 150, "L": 4e-4}, 1, 31.66e-3, 0.005),
    ("Fiore DC 9.5: vL = 4,251 V", "md_rl", {"E": 9, "R": 150, "L": 4e-4}, 2, 4.251, 0.005),
    ("Fiore AC 2.4: |Z| = 5301 Ω", "md_xoay_chieu", {"A": 1, "f": 1000, "R": 2200, "C": 33e-9}, 1, 5301, 0.001),
    ("Fiore AC 2.4: pha 65,5°", "md_xoay_chieu", {"A": 1, "f": 1000, "R": 2200, "C": 33e-9}, 3, 65.5, 0.001),
    ("Fiore AC 8.1: f0 = 159 kHz", "md_cong_huong", {"L": 1e-3, "C": 1e-9, "R": 50}, 0, 159e3, 0.002),
    ("Fiore AC 8.1: Q = 20", "md_cong_huong", {"L": 1e-3, "C": 1e-9, "R": 50}, 1, 20, 0.002),
    ("Fiore AC 8.1: BW = 7,95 kHz", "md_cong_huong", {"L": 1e-3, "C": 1e-9, "R": 50}, 2, 7.95e3, 0.002),
    ("Fiore AC 7.1: P = 3,58 W", "md_cos_phi", {"A": 10, "f": 1000, "R": 10, "L": 1e-3, "C": 1e-12}, 1, 3.58, 0.005),
    ("DS5319 bảng 37: chân ra 1 cấp 8 mA thì tụt 0,4 V (LED 2 V)", "vk_ra", {"bo": "bluepill", "R": 112.5, "l": 1}, 2, 2.9, 0.02),
    ("ATmega328P 28.2: chân ra 1 cấp 20 mA còn 4,1 V", "vk_ra", {"bo": "uno", "R": 101, "l": 1}, 2, 4.1, 0.02),
    ("Fiore AC 7.1: S = 4,23 VA", "md_cos_phi", {"A": 10, "f": 1000, "R": 10, "L": 1e-3, "C": 1e-12}, 2, 4.23, 0.005),
]


@can_node
def test_vi_du_trong_sach():
    them = f"""
const S = {json.dumps([[c, p, d] for _, c, p, d, _, _ in SACH])};
console.log(JSON.stringify(S.map(([k, p, d]) => {{ const C = CANH[k], q = {{ ...Object.fromEntries((C.ts ?? []).map((t) => [t.k, t.v])), ...p }}, m = mach.may(mach.doc(C.mach(q)), q.T ?? 300);
  return C.soSanh(C.quaDo ? m.quaDo(...C.quaDo(q)) : m.tinh(), q, m)[d][2]; }})));"""
    for (ten, *_, mong, sai), ra in zip(SACH, json.loads(node("vi", *JS, them=them))):
        assert math.isclose(abs(ra), mong, rel_tol=sai), (ten, ra, mong)


@pytest.mark.parametrize("khoa", BAI_TAP_IC)
def test_bai_tap(khoa):
    assert BAI_TAP_IC[khoa]["bai"] in BAI_IC
    for hat in range(25):
        for lang in ("vi", "en"):
            de, xong = de_bai(khoa, hat, lang), cham(khoa, hat, None, lang)
            if lang == "en":
                assert not _VIET.search(str((de, xong)))
            hoi = bt._lam(khoa, hat)["hoi"]
            nop = [f"{h['gia']:.4g}" if h["loai"] == "so" else a if h["loai"] == "ham" else str(h["gia"]) for h, a in zip(hoi, map(str, xong["dap_an"]))]
            assert cham(khoa, hat, nop, lang)["dung"], (hat, nop)
            assert not cham(khoa, hat, [""] * len(nop), lang)["dung"]
    assert len({str(de_bai(khoa, h)) for h in range(25)}) > 3 or not any(h["loai"] == "so" for h in hoi)      # đổi hạt thì đổi đề


def test_cu_phap_chi_so():
    assert chi_so("V_GS − V_TH, 2^{n}, <b>") == "V<sub>GS</sub> − V<sub>TH</sub>, 2<sup>n</sup>, &lt;b&gt;"
    assert chi_so("ω_n² + g_m1²") == "ω<sub>n</sub>² + g<sub>m1</sub>²"
    for b in BAI_IC.values():
        for s in re.findall(r"'([^']*)'", str([b["y"], b["cong_thuc"], b["vi_du"], b["thu"], b["sai"]])):
            assert not re.search(r"[_{}^]", str(chi_so(s))), s


def test_api():
    c, khoa = app.test_client(), next(iter(BAI_TAP_IC))
    url = f"/api/electrical-engineering/{khoa}"
    assert "giai" in c.post(url, json={"hat": 3}).json
    r = c.post(url, json={"hat": 3, "dap": ["x"]})
    assert r.status_code == 200 and not r.json["dung"] and "giai" not in r.json
    for xau in ({}, [], {"hat": -1}, {"hat": True}, {"hat": 3, "dap": "x"}, {"hat": 3, "dap": [1]}):
        assert c.post(url, json=xau).status_code == 400
    assert c.post("/api/electrical-engineering/khong", json={"hat": 1}).status_code == 404
    assert c.get("/electrical-engineering/khong").status_code == c.get("/electrical-engineering/bai-tap/khong").status_code == 404
