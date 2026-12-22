#include <algorithm>
#include <functional>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;

vector<int> may_ban_ve(int gia, int tra, vector<int> menh_gia) {
    int con = tra - gia;
    vector<int> xu;
    sort(menh_gia.begin(), menh_gia.end(), greater<>());
    for (int c : menh_gia)
        for (; con >= c; con -= c) xu.push_back(c);
    if (con != 0) throw runtime_error("Không trả được tiền thừa");
    return xu;
}

int main() {
    for (int c : may_ban_ve(13, 50, {1, 2, 5, 10, 20})) cout << c << " ";
    cout << "\n";
}
