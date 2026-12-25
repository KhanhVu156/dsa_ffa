import random


class XucXac:
    def __init__(self, so_mat=6):
        self.so_mat = so_mat

    def gieo(self):
        return random.randint(1, self.so_mat)       # tính cả hai đầu 1 và so_mat


a, b, n = XucXac(), XucXac(), 100_000
random.seed(1)
dem = [0] * 13
for _ in range(n):
    dem[a.gieo() + b.gieo()] += 1

for tong in range(2, 13):                           # biểu đồ bằng chữ
    print(f"{tong:2} {dem[tong] / n:6.1%} " + "#" * round(dem[tong] / n * 200))
