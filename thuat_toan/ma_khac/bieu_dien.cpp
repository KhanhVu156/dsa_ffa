#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int main() {
    const int n = 8;
    vector<pair<int, int>> canh = {{0, 1}, {0, 2}, {1, 3}, {1, 4}, {2, 5}, {3, 6}, {4, 6}, {5, 6}, {5, 7}, {6, 7}};
    vector<vector<int>> ke(n), A(n, vector<int>(n, 0));
    for (auto [u, v] : canh) {
        ke[u].push_back(v);
        ke[v].push_back(u);
        A[u][v] = A[v][u] = 1;
    }
    for (auto& ds : ke) {
        sort(ds.begin(), ds.end());
        for (int v : ds) cout << v << " ";
        cout << "\n";
    }
    for (auto& hang : A) {
        for (int v : hang) cout << v << " ";
        cout << "\n";
    }
}
