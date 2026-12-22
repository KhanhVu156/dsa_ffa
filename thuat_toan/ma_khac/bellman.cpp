#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

const int VO_CUC = 1e9;
struct Cung {
    int u, v, w;
};

bool bellman_ford(int n, const vector<Cung>& canh, int s, vector<int>& d) {
    d.assign(n, VO_CUC);
    d[s] = 0;
    for (int vong = 1; vong <= n; vong++) {
        bool doi = false;
        for (auto& [u, v, w] : canh)
            if (d[u] < VO_CUC && d[u] + w < d[v]) {
                d[v] = d[u] + w;
                doi = true;
            }
        if (!doi) return true;
    }
    return false;
}

vector<vector<int>> floyd_warshall(int n, const vector<Cung>& canh) {
    vector<vector<int>> D(n, vector<int>(n, VO_CUC));
    for (int i = 0; i < n; i++) D[i][i] = 0;
    for (auto& [u, v, w] : canh) D[u][v] = min(D[u][v], w);
    for (int k = 0; k < n; k++)
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                if (D[i][k] < VO_CUC && D[k][j] < VO_CUC) D[i][j] = min(D[i][j], D[i][k] + D[k][j]);
    return D;
}

int main() {
    vector<Cung> canh = {{0, 1, 6},  {0, 2, 7}, {1, 2, 8},  {1, 3, 5}, {1, 4, -4},
                         {2, 3, -3}, {2, 4, 9}, {3, 1, -2}, {4, 0, 2}, {4, 3, 7}};
    vector<int> d;
    if (!bellman_ford(5, canh, 0, d)) return 1;
    for (int kc : d) cout << kc << " ";
    cout << "\n";
    for (auto& hang : floyd_warshall(5, canh)) {
        for (int kc : hang) cout << kc << " ";
        cout << "\n";
    }
}
