trai_cay = ["tao", "cam", "le"]
for t in trai_cay:                      # đi qua từng phần tử
    print("Qua:", t)

so = []
for i in range(0, 6):                   # 0 tới 5, không có 6
    so.append(i)
print(so)

i = 0
while i < 6:                            # lặp khi điều kiện còn đúng
    i += 2
print("i cuoi cung:", i)

for i, t in enumerate(trai_cay):        # cần cả chỉ số
    print(i, t)

bang = [[1, 2, 3], [4, 5, 6]]           # danh sách trong danh sách
for hang in bang:
    for o in hang:
        print(o, end=" ")
    print()
