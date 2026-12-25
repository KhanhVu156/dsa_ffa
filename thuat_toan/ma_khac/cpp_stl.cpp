#include <algorithm>
#include <iostream>
#include <iterator>
#include <list>
#include <map>
#include <string>
#include <vector>

template <typename C>
void in(const C& c) {
    for (const auto& x : c) std::cout << x << ' ';
    std::cout << '\n';
}

int main() {
    std::vector<int> v{3, 1, 3, 3, 2, 1, 2};
    std::list<int> l;
    std::unique_copy(v.begin(), v.end(), std::back_inserter(l));    // chỉ bỏ phần tử trùng đứng cạnh nhau
    in(l);
    std::sort(v.begin(), v.end());
    l.clear();
    std::unique_copy(v.begin(), v.end(), std::back_inserter(l));
    in(l);

    auto p = std::find(v.begin(), v.end(), 3);                      // trả về iterator; không thấy thì là end()
    std::cout << p - v.begin() << ' ' << (std::find(v.begin(), v.end(), 9) == v.end() ? "khong co" : "co") << '\n';

    std::map<std::string, int> dem;
    for (std::string tu : {"to", "be", "or", "not", "to", "be"}) ++dem[tu];
    for (const auto& [tu, so] : dem) std::cout << tu << ':' << so << ' ';
    std::cout << '\n';
}
