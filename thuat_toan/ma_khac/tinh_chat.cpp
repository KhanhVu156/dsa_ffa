#include <algorithm>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

using DoThi = vector<vector<int>>;

vector<int> duong_it_canh_nhat(const DoThi& ke, int s, int t) {
    vector<int> cha(ke.size(), -1);
    cha[s] = s;
    queue<int> q;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : ke[u])
            if (cha[v] == -1) {
                cha[v] = u;
                q.push(v);
            }
    }
    if (cha[t] == -1) return {};
    vector<int> duong = {t};
    while (t != s) duong.push_back(t = cha[t]);
    reverse(duong.begin(), duong.end());
    return duong;
}

int main() {
    const int n = 9;
    vector<pair<int, int>> canh = {{0, 1}, {1, 2}, {2, 0}, {3, 4}, {5, 6}, {6, 7}, {7, 8}};
    DoThi ke(n);
    for (auto [u, v] : canh) {
        ke[u].push_back(v);
        ke[v].push_back(u);
    }

    int so_thanh_phan = 0;
    bool hai_phia = true;
    vector<int> mau(n, -1);
    for (int s = 0; s < n; s++) {
        if (mau[s] != -1) continue;
        so_thanh_phan++;
        mau[s] = 0;
        queue<int> q;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int v : ke[u]) {
                if (mau[v] == -1) {
                    mau[v] = 1 - mau[u];
                    q.push(v);
                } else if (mau[v] == mau[u]) {
                    hai_phia = false;
                }
            }
        }
    }
    bool co_chu_trinh = (int)canh.size() > n - so_thanh_phan;
    cout << so_thanh_phan << " " << co_chu_trinh << " " << hai_phia << "\n";
    for (int v : duong_it_canh_nhat(ke, 5, 8)) cout << v << " ";
    cout << "\n";
}
