import contextlib
import tempfile
from pathlib import Path


class TaiNguyen:
    def __init__(self, ten):
        self.ten = ten

    def __enter__(self):
        print("mo", self.ten)
        return self

    def __exit__(self, loai_loi, loi, vet):
        print("dong", self.ten)
        return False                # không nuốt lỗi


try:
    with TaiNguyen("file1"), TaiNguyen("file2"):
        print("than with")
        raise ValueError("let's try it")
except ValueError as loi:
    print("ValueError:", loi)


@contextlib.contextmanager          # cách viết gọn: trước yield là vào, sau yield là ra
def trong_the(ten):
    print(f"<{ten}>")
    try:
        yield ten.upper()
    finally:
        print(f"</{ten}>")


with trong_the("b") as chu:
    print(chu)

with tempfile.TemporaryDirectory() as thu_muc:
    tep = Path(thu_muc) / "a.txt"
    with open(tep, "w", encoding="utf-8") as f:
        f.write("xin chao")
    print(f.closed, tep.read_text(encoding="utf-8"))
print(tep.exists())
