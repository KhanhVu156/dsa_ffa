#include <algorithm>
#include <iostream>
#include <numeric>
#include <set>
#include <utility>
#include <vector>
using namespace std;

using Canh = vector<pair<int, int>>;

set<int> phu_dinh_an(int n, const Canh& canh) {
    vector<set<int>> ke(n);
    for (auto [u, v] : canh) {
        ke[u].insert(v);
        ke[v].insert(u);
    }
    vector<int> thu_tu(n);
    iota(thu_tu.begin(), thu_tu.end(), 0);
    stable_sort(thu_tu.begin(), thu_tu.end(), [&](int a, int b) { return ke[a].size() > ke[b].size(); });
    set<int> C;
    for (int v : thu_tu)
        if (none_of(ke[v].begin(), ke[v].end(), [&](int u) { return C.count(u); })) C.insert(v);
    return C;
}

set<int> phu_dinh_xap_xi_2(const Canh& canh) {
    set<int> C;
    for (auto [u, v] : canh)
        if (!C.count(u) && !C.count(v)) C.insert({u, v});
    return C;
}

set<int> phu_dinh_tham_lam_bac(int n, Canh con) {
    set<int> C;
    while (!con.empty()) {
        vector<int> bac(n, 0);
        for (auto [u, v] : con) bac[u]++, bac[v]++;
        int x = max_element(bac.begin(), bac.end()) - bac.begin();
        C.insert(x);
        con.erase(remove_if(con.begin(), con.end(), [&](auto& e) { return e.first == x || e.second == x; }), con.end());
    }
    return C;
}

set<int> phu_dinh_toi_uu(int n, const Canh& canh) {
    for (int k = 0; k <= n; k++) {
        vector<bool> chon(n, false);
        fill(chon.begin(), chon.begin() + k, true);
        do {
            if (all_of(canh.begin(), canh.end(), [&](auto& e) { return chon[e.first] || chon[e.second]; })) {
                set<int> C;
                for (int i = 0; i < n; i++)
                    if (chon[i]) C.insert(i);
                return C;
            }
        } while (prev_permutation(chon.begin(), chon.end()));
    }
    return {};
}

int main() {
    Canh canh = {{0, 1}, {0, 2}, {1, 3}, {2, 3}, {3, 4}, {4, 5}, {4, 6}, {5, 6}};
    for (auto& C : {phu_dinh_an(7, canh), phu_dinh_xap_xi_2(canh), phu_dinh_tham_lam_bac(7, canh), phu_dinh_toi_uu(7, canh)}) {
        for (int v : C) cout << v << " ";
        cout << "\n";
    }
}
