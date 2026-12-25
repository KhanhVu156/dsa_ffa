#include <iostream>
#include <type_traits>

template <typename T>
const char* ten_kieu() {
    if constexpr (std::is_same_v<T, int>) return "int";
    else if constexpr (std::is_same_v<T, const int>) return "const-int";
    else if constexpr (std::is_same_v<T, int&>) return "int&";
    else if constexpr (std::is_same_v<T, const int&>) return "const-int&";
    else if constexpr (std::is_same_v<T, int&&>) return "int&&";
    else return "khac";
}

template <typename T> void gia_tri(T x) { (void)x; std::cout << ten_kieu<T>() << ' ' << ten_kieu<decltype(x)>() << '\n'; }
template <typename T> void tham_chieu(T& x) { (void)x; std::cout << ten_kieu<T>() << ' ' << ten_kieu<decltype(x)>() << '\n'; }
template <typename T> void van_nang(T&& x) { (void)x; std::cout << ten_kieu<T>() << ' ' << ten_kieu<decltype(x)>() << '\n'; }

int main() {
    int x = 27;
    const int cx = x;
    const int& rx = x;
    gia_tri(x);  gia_tri(cx);  gia_tri(rx);              // bản sao: bỏ cả & lẫn const
    tham_chieu(x);  tham_chieu(cx);  tham_chieu(rx);     // giữ const
    van_nang(x);  van_nang(cx);  van_nang(rx);  van_nang(27);

    auto a = cx;                                         // auto theo cùng quy tắc: int
    auto& b = cx;                                        // const int&
    std::cout << ten_kieu<decltype(a)>() << ' ' << ten_kieu<decltype(b)>() << '\n';
}
