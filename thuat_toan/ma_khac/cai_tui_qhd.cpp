#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int cai_tui_bang(int W, const vector<pair<int, int>>& do_vat, vector<int>& chon) {
    int n = do_vat.size();
    vector<vector<int>> f(n + 1, vector<int>(W + 1, 0));
    for (int i = 1; i <= n; i++) {
        auto [w, v] = do_vat[i - 1];
        for (int j = 0; j <= W; j++) {
            f[i][j] = f[i - 1][j];
            if (w <= j) f[i][j] = max(f[i][j], f[i - 1][j - w] + v);
        }
    }
    for (int i = n, j = W; i > 0; i--)
        if (f[i][j] != f[i - 1][j]) {
            chon.push_back(i);
            j -= do_vat[i - 1].first;
        }
    reverse(chon.begin(), chon.end());
    return f[n][W];
}

int cai_tui_mot_chieu(int W, const vector<pair<int, int>>& do_vat) {
    vector<int> f(W + 1, 0);
    for (auto [w, v] : do_vat)
        for (int j = W; j >= w; j--) f[j] = max(f[j], f[j - w] + v);
    return f[W];
}

int main() {
    vector<pair<int, int>> do_vat = {{5, 10}, {4, 40}, {6, 30}, {3, 50}};
    vector<int> chon;
    cout << cai_tui_bang(10, do_vat, chon) << "\n";
    for (int i : chon) cout << i << " ";
    cout << "\n" << cai_tui_mot_chieu(10, do_vat) << "\n";
}
