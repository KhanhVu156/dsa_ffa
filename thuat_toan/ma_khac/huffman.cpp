#include <functional>
#include <iostream>
#include <map>
#include <memory>
#include <queue>
#include <string>
#include <vector>
using namespace std;

struct Nut {
    int tan_suat;
    char ky_tu;
    shared_ptr<Nut> trai, phai;
};
using P = shared_ptr<Nut>;

void gan_ma(const P& g, const string& tien_to, map<char, string>& ma) {
    if (!g->trai) {
        ma[g->ky_tu] = tien_to.empty() ? "0" : tien_to;
        return;
    }
    gan_ma(g->trai, tien_to + "0", ma);
    gan_ma(g->phai, tien_to + "1", ma);
}

int main() {
    string s = "cau truc du lieu va giai thuat";
    map<char, int> tan_suat;
    for (char c : s) tan_suat[c]++;

    auto lon_hon = [](const P& a, const P& b) { return a->tan_suat > b->tan_suat; };
    priority_queue<P, vector<P>, decltype(lon_hon)> dong(lon_hon);
    for (auto [c, f] : tan_suat) dong.push(make_shared<Nut>(Nut{f, c, nullptr, nullptr}));
    while (dong.size() > 1) {
        P a = dong.top();
        dong.pop();
        P b = dong.top();
        dong.pop();
        dong.push(make_shared<Nut>(Nut{a->tan_suat + b->tan_suat, 0, a, b}));
    }

    map<char, string> ma;
    gan_ma(dong.top(), "", ma);
    int so_bit = 0;
    for (char c : s) so_bit += ma[c].size();
    cout << so_bit << " " << ma.size() << "\n";
}
