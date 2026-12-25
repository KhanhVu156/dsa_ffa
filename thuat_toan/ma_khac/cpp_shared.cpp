#include <iostream>
#include <memory>
#include <utility>

struct Widget { ~Widget() { std::cout << "huy\n"; } };

int main() {
    auto p = std::make_shared<Widget>();
    std::cout << p.use_count() << '\n';
    auto q = p;                             // chép: bộ đếm tăng
    std::cout << p.use_count() << '\n';
    auto r = std::move(q);                  // di chuyển: bộ đếm không đổi
    std::weak_ptr<Widget> w = p;            // con trỏ yếu: không tính
    std::cout << p.use_count() << '\n';
    p = nullptr;
    std::cout << r.use_count() << '\n';
    if (auto s = w.lock()) std::cout << "con song " << s.use_count() << '\n';
    r.reset();                              // về 0: huỷ ngay tại đây
    std::cout << (w.expired() ? "het han" : "con") << ' ' << (w.lock() ? "co" : "null") << '\n';
}
