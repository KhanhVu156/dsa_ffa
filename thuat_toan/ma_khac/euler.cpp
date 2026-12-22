#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

vector<int> chu_trinh_euler(int n, const vector<pair<int, int>>& canh) {
    vector<vector<pair<int, int>>> ke(n);
    for (int i = 0; i < (int)canh.size(); i++) {
        auto [u, v] = canh[i];
        ke[u].push_back({v, i});
        ke[v].push_back({u, i});
    }
    for (auto& ds : ke)
        if (ds.size() % 2 != 0) return {};
    vector<bool> da_dung(canh.size(), false);
    vector<int> st = {canh[0].first}, kq;
    while (!st.empty()) {
        int u = st.back();
        while (!ke[u].empty() && da_dung[ke[u].back().second]) ke[u].pop_back();
        if (ke[u].empty()) {
            kq.push_back(u);
            st.pop_back();
        } else {
            auto [v, i] = ke[u].back();
            ke[u].pop_back();
            da_dung[i] = true;
            st.push_back(v);
        }
    }
    reverse(kq.begin(), kq.end());
    return kq;
}

int main() {
    for (int v : chu_trinh_euler(5, {{0, 1}, {1, 2}, {2, 0}, {0, 3}, {3, 4}, {4, 0}})) cout << v << " ";
    cout << "\n";
}
