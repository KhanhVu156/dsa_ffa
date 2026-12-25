#include <iostream>
#include <utility>
#include <vector>

template <bool AnToan>
struct Widget {
    inline static int copy = 0, move = 0;
    Widget() = default;
    Widget(const Widget&) { ++copy; }
    Widget(Widget&&) noexcept(AnToan) { ++move; }
};

template <bool AnToan>
void thu(int n) {
    std::vector<Widget<AnToan>> v;
    Widget<AnToan> w;
    for (int i = 0; i < n; ++i) v.push_back(w);
    std::cout << Widget<AnToan>::copy << " copy " << Widget<AnToan>::move << " move\n";
}

int main() {
    std::vector<int> a(1000, 1);
    std::vector<int> b = a;                 // chép 1000 số
    std::vector<int> c = std::move(a);      // chỉ lấy con trỏ, a còn rỗng
    std::cout << b.size() << ' ' << c.size() << ' ' << a.size() << '\n';

    thu<true>(10);                          // số lần này ứng với cách tăng gấp đôi của GCC và Clang
    thu<false>(10);
}
