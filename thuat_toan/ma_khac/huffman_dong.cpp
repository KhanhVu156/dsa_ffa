#include <functional>
#include <iostream>
#include <map>
#include <queue>
#include <string>
#include <utility>
#include <vector>
using namespace std;

struct Nut {
    char32_t ky_tu = 0;
    int trai = -1, phai = -1;
};

int main() {
    const string utf8 = "học học nữa học mãi, cấu trúc dữ liệu và giải thuật";
    const u32string van_ban = U"học học nữa học mãi, cấu trúc dữ liệu và giải thuật";
    map<char32_t, int> tan_so;
    for (char32_t c : van_ban) tan_so[c]++;

    vector<Nut> cay;
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> dong;
    for (auto [c, f] : tan_so) {
        dong.push({f, (int)cay.size()});
        cay.push_back({c, -1, -1});
    }
    while (dong.size() > 1) {
        auto [f1, a] = dong.top();
        dong.pop();
        auto [f2, b] = dong.top();
        dong.pop();
        dong.push({f1 + f2, (int)cay.size()});
        cay.push_back({0, a, b});
    }

    map<char32_t, string> ma;
    function<void(int, string)> gan = [&](int u, string tien_to) {
        if (cay[u].trai == -1) {
            ma[cay[u].ky_tu] = tien_to;
        } else {
            gan(cay[u].trai, tien_to + "0");
            gan(cay[u].phai, tien_to + "1");
        }
    };
    gan(dong.top().second, "");

    size_t so_bit = 0;
    for (auto& [c, m] : ma) {
        cout << m << " ";
        so_bit += tan_so[c] * m.size();
    }
    cout << "\n" << so_bit << " " << 8 * utf8.size() << "\n";
}
