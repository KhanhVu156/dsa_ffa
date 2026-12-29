"""Trình mô phỏng firmware: chạy từng tệp dựng sẵn ở static/firmware/ trên mạch và so với kết quả biết trước; tệp hỏng phải báo lỗi rõ."""
import json
import re

import pytest

from app import JS_DUNG_MACH, JS_FIRMWARE
from test_mach_ic import can_node, node

pytestmark = can_node
_TEP = (*(f"static/js/{t}.js" for t in (*JS_DUNG_MACH, "chay_mach", *JS_FIRMWARE)),)
_CHAY = """
const fs = require("fs"), vm = require("vm");
globalThis.postMessage = () => {};
vm.runInThisContext(fs.readFileSync("static/js/chay_firmware.js", "utf8"), "chay_firmware");
const BP = machMau.find(([, , x]) => x?.nn === "fw")[1];
const chay = async (tep, giay, bo = "bluepill", chu = BP) => { let v = null; const loi = await chayFirmware({ chu, giay, tuKhong: true, hanMay: 9e4, en: true, bo, nhap: {} }, Uint8Array.from(tep).buffer, (x) => { v = x; });
  return { loi, ra: v?.ra, vt: String.fromCharCode(...(v?.vt?.VT1 ?? []).map(([, b]) => b)), hong: (v?.vt?.VT1 ?? []).filter(([, , l]) => l).length, fw: v?.fw, het: v?.het }; };
"""


@pytest.fixture(scope="module")
def kq():
    return json.loads(node("en", *dict.fromkeys(_TEP), them=_CHAY + """
(async () => {
  const ra = {};
  for (const [t, g] of [["bp_thanh_ghi", 1.2], ["bp_hal", 1], ["bp_freertos", 1.2], ["bp_do_toc_do", 0.2], ["bp_loi", 1.2], ["bp_rust", 1], ["bp_rust_ngat", 1], ["bp_rtic", 1], ["bp_embassy", 1]]) ra[t] = await chay(fs.readFileSync(`static/firmware/${t}.hex`), g);
  const hex = fs.readFileSync("static/firmware/bp_hal.hex", "latin1");
  ra.sai_tong = await chay(Buffer.from(hex.replace(":10", ":11")), 0.1);
  ra.rac = await chay(Buffer.from("\\x7fELF\\x02\\x01" + "x".repeat(60)), 0.1);
  ra.trong = await chay(Buffer.from(""), 0.1);
  console.log(JSON.stringify(ra));
})();"""))


def test_firmware_dung_san(kq):
    """Mỗi chương trình in đúng, và chữ tới thiết bị đầu cuối qua dây TX trùng với chữ chip đã gửi."""
    for ten in ("bp_thanh_ghi", "bp_hal", "bp_freertos", "bp_do_toc_do", "bp_loi", "bp_rust", "bp_rust_ngat", "bp_rtic", "bp_embassy"):
        r = kq[ten]
        assert not r["loi"] and r["ra"] and not r["hong"] and r["ra"].startswith(r["vt"]) and len(r["ra"]) - len(r["vt"]) <= 1, (ten, r)
    assert kq["bp_thanh_ghi"]["ra"].startswith("LED on\r\nLED off\r\n")
    assert kq["bp_hal"]["ra"].startswith("SYSCLK 72000000 Hz\r\npress 1: duty 25 %") and kq["bp_hal"]["fw"]["hz"] == 72_000_000
    assert [int(x) for x in re.findall(r"sent at (\d+) ms", kq["bp_freertos"]["ra"])] == [0, 250, 500, 750, 1000]
    assert re.findall(r"pressed at (\d+) ms", kq["bp_embassy"]["ra"])[:2] == ["300", "601"]
    assert "Rust on 8000000 Hz\r\npress 1" in kq["bp_rust"]["ra"]
    for ten in ("bp_thanh_ghi", "bp_hal", "bp_freertos", "bp_rust", "bp_rust_ngat", "bp_rtic", "bp_embassy"):
        assert kq[ten]["fw"]["nhac"] == [] and kq[ten]["fw"]["lai"] == 0


def test_loi_phan_cung_va_watchdog(kq):
    r = kq["bp_loi"]
    assert re.search(r"HardFault at pc=0800\w{4} .*\r\nCFSR=00008200 BFAR=30000000\r\nrestarted by the watchdog", r["ra"]) and r["fw"]["lai"] == 1 and len(r["fw"]["nhac"]) == 2


def test_so_chu_ky(kq):
    so = {t.strip(): int(n) for t, n in re.findall(r"^(.+?) +(\d+) cycles", kq["bp_do_toc_do"]["ra"], re.M)}
    assert so["integer add"] < so["float multiply"] < so["float divide"] < so["sinf"] and 3 < so["CRC-32, 1 KB, bits"] / so["CRC-32, 1 KB, table"] < 6


def test_tep_hong(kq):
    assert "bad checksum" in kq["sai_tong"]["loi"] and "ELF" in kq["rac"]["loi"] and kq["trong"]["loi"]
