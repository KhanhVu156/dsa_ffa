#include <iostream>
#include <utility>

struct Widget {
    Widget() = default;
    Widget(const Widget&) { std::cout << "copy "; }
    Widget(Widget&&) noexcept { std::cout << "move "; }
};

void nhan(Widget w) { (void)w; }

template <typename T> void co_forward(T&& x) { nhan(std::forward<T>(x)); }
template <typename T> void quen_forward(T&& x) { nhan(x); }         // x có tên nên là lvalue
template <typename T> void luon_move(T&& x) { nhan(std::move(x)); } // cướp cả đồ của người gọi

int main() {
    Widget w;
    co_forward(w);  co_forward(std::move(w));
    quen_forward(w);  quen_forward(std::move(w));
    luon_move(w);  luon_move(std::move(w));
    std::cout << '\n';
}
