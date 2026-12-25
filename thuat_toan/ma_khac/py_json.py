import json
import tempfile
from pathlib import Path

du_lieu = {"numbers": [2, 3, 5, 7, 11, 13], "name": "Eric", "vip": True, "note": None}
chu = json.dumps(du_lieu)
print(chu)
print(json.loads(chu) == du_lieu)

print(json.loads(json.dumps((1, 2))), json.dumps({1: "mot"}))      # tuple thành list, khoá số thành chuỗi


def chao(duong_dan, hoi_ten):
    """Lần đầu hỏi tên rồi lưu lại; các lần sau đọc từ tệp."""
    if duong_dan.exists():
        return "Mung tro lai, " + json.loads(duong_dan.read_text(encoding="utf-8"))
    ten = hoi_ten()
    duong_dan.write_text(json.dumps(ten), encoding="utf-8")
    return "Se nho ban, " + ten


with tempfile.TemporaryDirectory() as thu_muc:
    tep = Path(thu_muc) / "username.json"
    print(chao(tep, lambda: "Eric"))
    print(chao(tep, lambda: "Eric"))
try:
    json.loads("{ten: Eric}")
except json.JSONDecodeError:
    print("Chuoi nay khong phai JSON.")
