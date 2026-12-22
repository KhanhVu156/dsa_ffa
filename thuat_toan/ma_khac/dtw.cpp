#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int dtw(const vector<int>& a, const vector<int>& b, vector<pair<int, int>>& duong) {
    int n = a.size(), m = b.size();
    vector<vector<int>> T(n + 1, vector<int>(m + 1, 1e9));
    T[0][0] = 0;
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= m; j++)
            T[i][j] = abs(a[i - 1] - b[j - 1]) + min({T[i - 1][j], T[i - 1][j - 1], T[i][j - 1]});

    int i = n, j = m;
    duong = {{n - 1, m - 1}};
    while (i != 1 || j != 1) {
        int cheo = T[i - 1][j - 1], tren = T[i - 1][j], trai = T[i][j - 1];
        if (i == 1) j--;
        else if (j == 1) i--;
        else if (cheo <= tren && cheo <= trai) i--, j--;
        else if (tren < trai) i--;
        else j--;
        duong.push_back({i - 1, j - 1});
    }
    reverse(duong.begin(), duong.end());
    return T[n][m];
}

int main() {
    vector<pair<int, int>> duong;
    cout << dtw({1, 2, 3, 5, 5, 5, 6}, {1, 1, 2, 2, 3, 5}, duong) << "\n";
    for (auto [i, j] : duong) cout << i << " " << j << "\n";
}
