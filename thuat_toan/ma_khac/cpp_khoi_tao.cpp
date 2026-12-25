#include <iostream>
#include <vector>

void in(const std::vector<int>& v) {
    for (int x : v) std::cout << x << ' ';
    std::cout << "(" << v.size() << " phan tu)\n";
}

int main() {
    std::vector<int> a(10, 20);     // 10 phần tử, đều bằng 20
    std::vector<int> b{10, 20};     // hai phần tử 10 và 20
    in(a);
    in(b);

    double d = 7.9;
    int x(d);                       // lặng lẽ cắt còn 7
    // int y{d};                    // không biên dịch được: thu hẹp double thành int
    int z{};                        // 0
    // int w();                     // khai báo một hàm tên w, không phải biến
    std::cout << x << ' ' << z << '\n';

    auto n = 5;                     // int
    auto ds = {1, 2, 3};            // std::initializer_list<int>
    std::cout << n << ' ' << ds.size() << '\n';
}
