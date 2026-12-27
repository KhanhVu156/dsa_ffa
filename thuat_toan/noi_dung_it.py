"""Đọc noi_dung_it.txt: bài giảng và mã giả song ngữ của các chương SQL, Git, Docker, hệ điều hành.
Mỗi bài: '# khoá', '. ý tưởng', 'o độ phức tạp', '! điểm cần nhớ', rồi các dòng mã giả. Bản tiếng Anh đứng sau ' ||| '."""

from pathlib import Path

from .dich import them_nhieu


def _tach(dong):
    vi, _, en = dong.partition(" ||| ")
    if en:
        them_nhieu((vi.strip(), en.strip()))
    return vi.rstrip()


BAI_GIANG_IT, MA_GIA_IT = {}, {}
for _khoi in Path(__file__).with_suffix(".txt").read_text(encoding="utf-8").split("\n# "):
    _khoa, _y, _o, _nho, *_ma = _khoi.removeprefix("# ").rstrip("\n").split("\n")
    BAI_GIANG_IT[_khoa] = tuple(_tach(d[2:]) for d in (_y, _o, _nho))
    MA_GIA_IT[_khoa] = "\n".join(map(_tach, _ma))

them_nhieu(("Cơ sở dữ liệu và SQL", "Databases and SQL"), ("Hệ điều hành", "Operating systems"), ("Cơ sở dữ liệu, Git, Docker, hệ điều hành", "Databases, Git, Docker, operating systems"))
them_nhieu(("Cấp", "Level"), ("ổn", "fine"), ("Ô", "Item"))
them_nhieu(("Câu SQL của bạn", "Your SQL"), ("Các lệnh Git của bạn, mỗi dòng một lệnh", "Your Git commands, one per line"), ("Dockerfile của bạn", "Your Dockerfile"), ("Xem lời giải mẫu", "Show the sample solution"),
           ("Input đã được nạp sẵn, bạn chỉ viết phần trả lời. Bài chạy trong trình duyệt của bạn, không gửi lên máy chủ. Lần chạy đầu cần tải khoảng 10 MB. Nhấn Esc rồi Tab để rời ô soạn mã.",
            "The input is already loaded; write only your answer. It runs in your browser and is never sent to the server. The first run downloads about 10 MB. Press Esc, then Tab, to leave the editor."))
