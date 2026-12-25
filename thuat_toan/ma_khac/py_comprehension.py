# Cách dài: danh sách rỗng, vòng lặp, append
binh_phuong = []
for x in range(1, 11):              # range(1, 11) dừng trước 11
    binh_phuong.append(x ** 2)
print(binh_phuong)

# Cách gọn: [biểu thức for biến in dãy if điều kiện]
print([x ** 2 for x in range(1, 11)])
print([x for x in range(1, 21) if x % 2 == 1])

ten = ["an", "binh", "chi"]
print([t.title() for t in ten])
print({t: len(t) for t in ten})     # từ điển cũng viết gọn được
print(sum(x for x in range(1, 1_000_001)))      # ngoặc tròn: generator, không giữ cả triệu số trong bộ nhớ
