do = "tao cam qua dien_thoai den duong".split(" ")
kho = ["ngay", "dem", "nhac", "dia", "ngo", "chuoi", "be_gai", "be_trai"]

while len(do) != 10:
    mon = kho.pop()                 # lấy ra phần tử cuối
    print("Them:", mon)
    do.append(mon)

print(do[0], do[1], do[-1])         # đầu tiên, thứ hai, cuối cùng
print(do.pop())
print(" ".join(do))
print("#".join(do[3:5]))            # phần tử 3 và 4, không có 5

do.sort()                           # sắp xếp ngay trong danh sách, trả về None
print(do[:3])
print("cam" in do, len(do))
