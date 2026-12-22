#include <algorithm>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <utility>
#include <vector>
using namespace std;

struct Canh {
    int u, v, w;
};

int prim(int n, const vector<Canh>& canh) {
    vector<vector<pair<int, int>>> ke(n);
    for (auto& [u, v, w] : canh) {
        ke[u].push_back({w, v});
        ke[v].push_back({w, u});
    }
    vector<bool> trong_cay(n, false);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
    pq.push({0, 0});
    int tong = 0;
    while (!pq.empty()) {
        auto [w, u] = pq.top();
        pq.pop();
        if (trong_cay[u]) continue;
        trong_cay[u] = true;
        tong += w;
        for (auto& c : ke[u])
            if (!trong_cay[c.second]) pq.push(c);
    }
    return tong;
}

struct TapRoiNhau {
    vector<int> cha;
    explicit TapRoiNhau(int n) : cha(n) { iota(cha.begin(), cha.end(), 0); }
    int goc(int x) { return cha[x] == x ? x : cha[x] = goc(cha[x]); }
    bool hop(int a, int b) {
        a = goc(a), b = goc(b);
        cha[a] = b;
        return a != b;
    }
};

vector<Canh> kruskal(int n, vector<Canh> canh) {
    stable_sort(canh.begin(), canh.end(), [](auto& a, auto& b) { return a.w < b.w; });
    TapRoiNhau tap(n);
    vector<Canh> chon;
    for (auto& c : canh)
        if (tap.hop(c.u, c.v)) chon.push_back(c);
    return chon;
}

int main() {
    vector<Canh> canh = {{0, 1, 4}, {0, 2, 8}, {1, 2, 11}, {1, 3, 8}, {2, 4, 7}, {2, 5, 1}, {3, 4, 2},
                         {3, 6, 7}, {3, 7, 4}, {4, 5, 6},  {4, 7, 9}, {5, 7, 2}, {6, 7, 14}};
    vector<Canh> chon = kruskal(8, canh);
    int tong = 0;
    for (auto& c : chon) tong += c.w;
    cout << prim(8, canh) << " " << tong << "\n";
    for (auto& [u, v, w] : chon) cout << u << " " << v << " " << w << "\n";
}
