"""Lời giải Rust của mọi bài tập phải biên dịch không cảnh báo và cho đúng output; mã nạp sẵn của bài Rust phải ở đúng trạng thái đã hứa."""
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pytest

from app import app
from test_bai_doc import _VIET
from thuat_toan.bai_tap import BAI_TAP, bo_test

RS = [k for k, b in BAI_TAP.items() if "rs" in b]
DAU = [k for k, b in BAI_TAP.items() if "rs_dau" in b]
can_rustc = pytest.mark.skipif(not shutil.which("rustc"), reason="máy này không có rustc")


@pytest.fixture
def cho(tmp_path):
    yield tmp_path
    (tmp_path / "a").unlink(missing_ok=True)      # mỗi tệp chạy vài MB, pytest giữ lại ba lượt


def dich(ma, thu_muc, *them):
    (thu_muc / "a.rs").write_text(ma, "utf-8")
    return subprocess.run(["rustc", "--edition", "2024", "-Copt-level=1", "-Coverflow-checks=on", "-Cstrip=symbols", *them, "-o", "a", "a.rs"], cwd=thu_muc, capture_output=True, text=True)


def dong(s):
    return [d.split() for d in s.rstrip().splitlines()]


def dung(thu_muc, tests):
    def chay(t):
        p = subprocess.run([thu_muc / "a"], input=t["vao"] + "\n", capture_output=True, text=True, timeout=20)
        return p.returncode == 0 and dong(p.stdout) == dong(t["ra"]), t["vao"], p.stdout, p.stderr[:300]
    with ThreadPoolExecutor(4) as e:
        return [k for k in e.map(chay, tests) if not k[0]]


def test_bai_nao_cung_co_rust():
    """Chỉ bài SQL, Git, Dockerfile và bài sửa mã Python cho sẵn là không có lời giải Rust."""
    assert set(RS) == {k for k, b in BAI_TAP.items() if not b.get("khung") and not b.get("ma_dau")} and len(DAU) >= 30
    assert not [k for k in RS if _VIET.search(BAI_TAP[k]["rs"] + BAI_TAP[k].get("rs_dau", ""))]


@can_rustc
@pytest.mark.parametrize("khoa", RS)
def test_loi_giai_rust(khoa, cho):
    p = dich(BAI_TAP[khoa]["rs"], cho, "-Dwarnings")
    assert p.returncode == 0, p.stderr
    sai = dung(cho, [t for s in range(6) for t in bo_test(khoa, s)["tests"]])
    assert not sai, sai[0]


@can_rustc
@pytest.mark.parametrize("khoa", DAU)
def test_ma_nap_san(khoa, cho):
    """Bài sửa lỗi báo đúng một mã lỗi như đề nói; các bài khác biên dịch được nhưng chưa qua hết các test."""
    b = BAI_TAP[khoa]
    p = dich(b["rs_dau"], cho, "-Awarnings")
    if b["loi_dich"]:
        assert set(re.findall(r"^error\[(E\d+)\]", p.stderr, re.M)) == {b["loi_dich"]}, p.stderr
    else:
        assert p.returncode == 0, p.stderr
        assert dung(cho, bo_test(khoa, 1)["tests"])


@pytest.mark.parametrize("khoa", DAU)
def test_trang_bai_rust(khoa):
    b, c = BAI_TAP[khoa], app.test_client()
    assert khoa.startswith("rs_") and len(b["goi_y"]) == 2
    for (vao, ra), t in zip(b["mau"], bo_test(khoa, 1)["tests"]):
        assert t["vao"] == vao and dong(t["ra"]) == dong(ra)
    assert len({t["ra"] for s in range(8) for t in bo_test(khoa, s)["tests"]}) >= 5
    en, vi = (c.get(f"/bai-tap/{khoa}?lang={l}").get_data(as_text=True) for l in ("en", "vi"))
    assert not _VIET.findall(en[en.index("<main"):en.index("</main>")])
    assert re.search(r'value="rs"[^>]* checked', vi) and 'id="cham-rs"' in vi and "data-rs=" in vi
