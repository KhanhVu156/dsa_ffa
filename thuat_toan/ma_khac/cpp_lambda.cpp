#include <algorithm>
#include <functional>
#include <iostream>
#include <vector>

std::vector<std::function<bool(int)>> bo_loc;

void them_bo_loc(int uoc) {
    bo_loc.push_back([uoc](int x) { return x % uoc == 0; });    // chép uoc vào lambda
    // Viết [&uoc] ở đây là lỗi: uoc biến mất khi hàm trả về, lambda giữ tham chiếu treo.
}

int main() {
    std::vector<int> a{5, 7, 10, 14, 35};
    int uoc = 5;
    auto theo_gia_tri = [uoc](int x) { return x % uoc == 0; };
    auto theo_tham_chieu = [&uoc](int x) { return x % uoc == 0; };
    uoc = 7;
    for (int x : a) if (theo_gia_tri(x)) std::cout << x << ' ';
    std::cout << '\n';
    for (int x : a) if (theo_tham_chieu(x)) std::cout << x << ' ';
    std::cout << '\n';

    them_bo_loc(5);
    std::cout << std::count_if(a.begin(), a.end(), bo_loc[0]) << '\n';
}
