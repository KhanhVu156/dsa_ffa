"""Kiểm thử Chương 1, đối chiếu ví dụ trong giáo trình."""
import math
import random

import pytest

from thuat_toan.ch1_co_ban import (
    ucln, tim_max, tim_min, dem_am, dao_nguoc_tai_cho, fizz_buzz, la_nguyen_to,
    la_nguyen_to_ngay_tho, doan_con_cach1, doan_con_cach2, kadane, fib_de_quy,
    fib_ghi_nho, fib_lap, tim_kiem_tuan_tu, so_sanh_trung_binh_tuan_tu, dem_cap_n2,
    dem_cap_nlogn, dem_cap_bam, phan_loai_1nn, HOA_DIEN_VI, khoang_cach,
)


def test_euclid_bang_1_7():
    g, vong, vet = ucln(48, 18)
    assert g == 6 and vet == [(48, 18, 12), (18, 12, 6), (12, 6, 0)] and vong == 3
    assert ucln(0, 5)[0] == 5 and ucln(7, 0)[0] == 7
    for a, b in [(123456, 7890), (17, 5), (100, 75)]:
        assert ucln(a, b)[0] == math.gcd(a, b)
    # Bài 16: cặp Fibonacci liên tiếp cho nhiều vòng lặp nhất
    assert ucln(89, 55)[1] == 9 and ucln(144, 89)[1] == 10


def test_mang_co_ban():
    a = [3, -1, 7, 0, -5, 9, 2]
    assert tim_max(a) == (9, 5) and tim_min(a) == -5 and dem_am(a) == 2
    assert dao_nguoc_tai_cho(list(a)) == a[::-1]
    assert dao_nguoc_tai_cho([]) == []
    with pytest.raises(ValueError):
        tim_max([])


def test_fizz_buzz():
    kq = fizz_buzz(15)
    assert kq[2] == "Fizz" and kq[4] == "Buzz" and kq[14] == "FizzBuzz" and kq[0] == "1"


def test_nguyen_to():
    ds = [n for n in range(200) if la_nguyen_to(n)[0]]
    assert ds == [n for n in range(200) if la_nguyen_to_ngay_tho(n)[0]]
    assert ds[:10] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    kq, chia = la_nguyen_to(1_000_000_007)
    assert kq and chia < 20000                     # ~ sqrt(n)/2
    assert la_nguyen_to(10 ** 12)[0] is False


def test_doan_con_hinh_1_6():
    a = [-2, 3, -1, 4, -5, 2]
    assert doan_con_cach1(a)[0] == doan_con_cach2(a)[0] == kadane(a)[0] == 6
    assert kadane(a)[2] == (1, 3)
    rng = random.Random(1)
    for _ in range(50):
        b = [rng.randint(-10, 10) for _ in range(rng.randint(1, 15))]
        dung = max(sum(b[i:j + 1]) for i in range(len(b)) for j in range(i, len(b)))
        assert doan_con_cach1(b)[0] == doan_con_cach2(b)[0] == kadane(b)[0] == dung
    assert kadane([-3, -1, -2])[0] == -1
    # số phép cộng: n(n+1)(n+2)/6, n(n+1)/2, n-1
    n = 20
    b = list(range(n))
    assert doan_con_cach1(b)[1] == n * (n + 1) * (n + 2) // 6
    assert doan_con_cach2(b)[1] == n * (n + 1) // 2
    assert kadane(b)[1] == n - 1


def test_fibonacci():
    assert fib_lap(50) == 12586269025
    for n in (1, 2, 10, 20):
        f, goi = fib_de_quy(n)
        assert f == fib_lap(n) == fib_ghi_nho(n)[0]
        assert goi == 2 * f - 1                      # hình 1.8
    assert fib_ghi_nho(30)[1] <= 2 * 30


def test_tuan_tu():
    assert tim_kiem_tuan_tu([4, 2, 9], 9) == (2, 3)
    assert tim_kiem_tuan_tu([4, 2, 9], 5) == (-1, 3)
    tb = so_sanh_trung_binh_tuan_tu(1000, 10000)
    assert abs(tb - 500.5) < 15


def test_dem_cap_bai_21():
    rng = random.Random(3)
    for _ in range(30):
        a = [rng.randint(-5, 5) for _ in range(rng.randint(0, 25))]
        x = rng.randint(-6, 6)
        assert dem_cap_n2(a, x) == dem_cap_nlogn(a, x) == dem_cap_bam(a, x)
    assert dem_cap_bam([1, 5, 7, -1, 5, 3, 3], 6) == 4


def test_lang_gieng_gan_nhat():
    assert phan_loai_1nn((4.8, 1.4), HOA_DIEN_VI)[0] == "Versicolor"
    assert phan_loai_1nn((1.6, 0.3), HOA_DIEN_VI)[0] == "Setosa"
    assert phan_loai_1nn((6.1, 2.3), HOA_DIEN_VI)[0] == "Virginica"
    nhan, kc, ops = phan_loai_1nn((4.8, 1.4), HOA_DIEN_VI)
    assert abs(kc - 0.1) < 1e-9 and ops == 9 * 2
    assert khoang_cach((0, 0, 0), (1, 2, 2)) == 3.0
