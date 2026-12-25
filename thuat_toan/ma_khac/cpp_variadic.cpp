#include <iostream>
#include <string>

int so_lan = 0;

void in() { ++so_lan; std::cout << '\n'; }      // hết đối số

template <typename T, typename... Con>
void in(T dau, Con... con) {
    ++so_lan;
    std::cout << dau << ' ';
    in(con...);                                 // phần còn lại, ngắn hơn một đối số
}

template <typename... T>
auto tong(T... v) { return (v + ... + 0); }     // biểu thức gấp của C++17

template <typename T>
T lon_hon(T a, T b) { return a < b ? b : a; }   // một khuôn, dùng được cho nhiều kiểu

int main() {
    in("first:", 1, 2.2, std::string("hello"));
    std::cout << so_lan << " lan goi\n";
    in(7, 8);
    std::cout << tong(1, 2, 3, 4, 5) << '\n';
    std::cout << lon_hon(3, 9) << ' ' << lon_hon(std::string("an"), std::string("binh")) << '\n';
}
