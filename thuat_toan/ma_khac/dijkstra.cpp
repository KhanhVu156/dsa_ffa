#include <algorithm>
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <utility>
#include <vector>
using namespace std;

const int VO_CUC = 1e9;
using DoThi = vector<vector<pair<int, int>>>;

vector<int> dijkstra(const DoThi& ke, int s, vector<int>& cha) {
    vector<int> d(ke.size(), VO_CUC);
    cha.assign(ke.size(), -1);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
    d[s] = 0;
    pq.push({0, s});
    while (!pq.empty()) {
        auto [du, u] = pq.top();
        pq.pop();
        if (du > d[u]) continue;
        for (auto [v, w] : ke[u])
            if (du + w < d[v]) {
                d[v] = du + w;
                cha[v] = u;
                pq.push({d[v], v});
            }
    }
    return d;
}

int main() {
    vector<tuple<int, int, int>> canh = {{0, 1, 4}, {0, 2, 8}, {1, 2, 11}, {1, 3, 8}, {2, 4, 7}, {2, 5, 1}, {3, 4, 2},
                                         {3, 6, 7}, {3, 7, 4}, {4, 5, 6},  {4, 7, 9}, {5, 7, 2}, {6, 7, 14}};
    DoThi ke(8);
    for (auto [u, v, w] : canh) {
        ke[u].push_back({v, w});
        ke[v].push_back({u, w});
    }
    vector<int> cha;
    for (int kc : dijkstra(ke, 0, cha)) cout << kc << " ";
    cout << "\n";

    vector<int> duong;
    for (int v = 6; v != -1; v = cha[v]) duong.push_back(v);
    reverse(duong.begin(), duong.end());
    for (int v : duong) cout << v << " ";
    cout << "\n";
}
