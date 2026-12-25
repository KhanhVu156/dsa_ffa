#include <iostream>
#include <memory>
#include <utility>

struct Widget {
    int so;
    explicit Widget(int s) : so(s) {}
    ~Widget() { std::cout << "xoa #" << so << '\n'; }
};

std::unique_ptr<Widget> tao(int so) { return std::make_unique<Widget>(so); }    // hàm nhà máy trao quyền sở hữu

int main() {
    auto p = tao(1);
    // auto q = p;                          // không biên dịch được: unique_ptr không chép được
    auto q = std::move(p);                  // chuyển quyền sở hữu
    std::cout << (p ? "p con" : "p null") << ' ' << q->so << '\n';

    p = tao(2);
    q = std::move(p);                       // q bỏ #1 để nhận #2
    std::cout << sizeof(q) / sizeof(Widget*) << " con tro\n";
}                                           // hết phạm vi: q xoá #2
