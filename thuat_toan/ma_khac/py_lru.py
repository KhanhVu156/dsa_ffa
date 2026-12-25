import functools


@functools.lru_cache(maxsize=2)
def binh_phuong(x):
    print("  tinh", x)
    return x * x


for x in (2, 2, 3, 4, 3):
    print(binh_phuong(x))
tt = binh_phuong.cache_info()
print(tt.hits, tt.misses, tt.maxsize, tt.currsize)


@functools.lru_cache(maxsize=None)          # không giới hạn: mỗi giá trị chỉ tính một lần
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


print(fib(80), fib.cache_info().misses)
