#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int duong_di_luoi(vector<vector<int>> f) {
    int m = f.size(), n = f[0].size();
    for (int i = 0; i < m; i++)
        for (int j = 0; j < n; j++) {
            if (i > 0 && j > 0)
                f[i][j] += min(f[i - 1][j], f[i][j - 1]);
            else if (i > 0)
                f[i][j] += f[i - 1][j];
            else if (j > 0)
                f[i][j] += f[i][j - 1];
        }
    return f[m - 1][n - 1];
}

int main() {
    cout << duong_di_luoi({{1, 3, 1, 2}, {1, 5, 1, 3}, {4, 2, 1, 1}, {2, 1, 4, 1}}) << "\n";
}
