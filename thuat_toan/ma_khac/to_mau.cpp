#include <iostream>
#include <utility>
#include <vector>
using namespace std;

const int n = 10, so_mau = 3;
vector<int> ke[n];
int mau[n], so_nut = 0;

bool hop_le(int v, int m) {
    for (int u : ke[v])
        if (mau[u] == m) return false;
    return true;
}

bool to(int v) {
    so_nut++;
    if (v == n) return true;
    for (int m = 1; m <= so_mau; m++)
        if (hop_le(v, m)) {
            mau[v] = m;
            if (to(v + 1)) return true;
            mau[v] = 0;
        }
    return false;
}

int main() {
    vector<pair<int, int>> canh = {{0, 1}, {1, 2}, {2, 3}, {3, 4}, {4, 0}, {0, 5}, {1, 6}, {2, 7},
                                   {3, 8}, {4, 9}, {5, 7}, {7, 9}, {9, 6}, {6, 8}, {8, 5}};
    for (auto [u, v] : canh) {
        ke[u].push_back(v);
        ke[v].push_back(u);
    }
    to(0);
    cout << so_nut << "\n";
    for (int m : mau) cout << m << " ";
    cout << "\n";
}
