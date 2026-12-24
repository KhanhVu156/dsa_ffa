# Chạy: python bai.py 5 3       rồi gõ tên khi được hỏi
from sys import argv

script, a, b = argv                 # thiếu hoặc thừa đối số thì ValueError
print("Noi hai chuoi:", a + b)
print("Cong hai so:", int(a) + int(b))

ten = input("Ten ban la gi? ")      # luôn trả về chuỗi
print(f"Chao {ten}!")

tuoi = input("Tuoi? ")
try:
    print("Nam sau:", int(tuoi) + 1)
except ValueError:
    print(f"{tuoi!r} khong phai la so.")
