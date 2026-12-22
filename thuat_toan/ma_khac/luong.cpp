#include <algorithm>
#include <climits>
#include <iostream>
#include <queue>
#include <utility>
#include <vector>
using namespace std;

pair<int, int> luong_cuc_dai(vector<vector<int>> cap, int s, int t) {
    int n = cap.size(), luong = 0, so_lan = 0;
    while (true) {
        vector<int> cha(n, -1);
        cha[s] = s;
        queue<int> q;
        q.push(s);
        while (!q.empty() && cha[t] == -1) {
            int u = q.front();
            q.pop();
            for (int v = 0; v < n; v++)
                if (cha[v] == -1 && cap[u][v] > 0) {
                    cha[v] = u;
                    q.push(v);
                }
        }
        if (cha[t] == -1) return {luong, so_lan};
        int f = INT_MAX;
        for (int v = t; v != s; v = cha[v]) f = min(f, cap[cha[v]][v]);
        for (int v = t; v != s; v = cha[v]) {
            cap[cha[v]][v] -= f;
            cap[v][cha[v]] += f;
        }
        luong += f;
        so_lan++;
    }
}

int main() {
    vector<vector<int>> cap(6, vector<int>(6, 0));
    int cung[][3] = {{0, 1, 16}, {0, 2, 13}, {1, 2, 10}, {2, 1, 4},  {1, 3, 12},
                     {3, 2, 9},  {2, 4, 14}, {4, 3, 7},  {3, 5, 20}, {4, 5, 4}};
    for (auto& [u, v, c] : cung) cap[u][v] += c;
    auto [luong, so_lan] = luong_cuc_dai(cap, 0, 5);
    cout << luong << " " << so_lan << "\n";
}
