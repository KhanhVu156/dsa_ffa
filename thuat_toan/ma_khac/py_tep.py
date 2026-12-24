import os
import tempfile

ten_tep = os.path.join(tempfile.gettempdir(), f"hoc_python_{os.getpid()}.txt")

with open(ten_tep, "w", encoding="utf-8") as tep:    # "w" xoá sạch tệp cũ nếu có
    tep.write("dong mot\n")
    tep.write("dong hai\n")
# ra khỏi with thì tệp tự đóng

with open(ten_tep, "a", encoding="utf-8") as tep:    # "a" ghi tiếp vào cuối
    tep.write("dong ba\n")

with open(ten_tep, encoding="utf-8") as tep:         # mặc định là "r": chỉ đọc
    print(tep.readline(), end="")                    # dòng đọc được đã có sẵn \n
    print(tep.readline(), end="")
    tep.seek(0)                                      # quay lại đầu tệp
    chu = tep.read()

print(len(chu), "ky tu")
with open(ten_tep, encoding="utf-8") as tep:
    for so, dong in enumerate(tep, 1):
        print(so, dong.rstrip())

os.remove(ten_tep)
print(os.path.exists(ten_tep))
