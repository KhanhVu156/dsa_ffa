from pathlib import Path


def chia(a, b):
    try:
        kq = int(a) / int(b)
    except ZeroDivisionError:
        print("Khong chia duoc cho 0!")
    except ValueError:
        print("Hay nhap hai so nguyen.")
    else:                           # chỉ chạy khi khối try không có lỗi
        print(kq)
    finally:                        # lúc nào cũng chạy
        print("---")


chia("5", "0")
chia("5", "2")
chia("7", "ba")

try:
    noi_dung = Path("tep_khong_co.txt").read_text(encoding="utf-8")
except FileNotFoundError:
    print("Khong thay tep.")
else:
    print(len(noi_dung.split()), "tu")
