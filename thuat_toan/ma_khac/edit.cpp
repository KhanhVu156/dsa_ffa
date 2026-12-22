#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int khoang_cach_chinh_sua(const string& x, const string& y) {
    int m = x.size(), n = y.size();
    vector<vector<int>> f(m + 1, vector<int>(n + 1));
    for (int i = 0; i <= m; i++) f[i][0] = i;
    for (int j = 0; j <= n; j++) f[0][j] = j;
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++)
            f[i][j] = min({f[i - 1][j] + 1, f[i][j - 1] + 1, f[i - 1][j - 1] + (x[i - 1] != y[j - 1])});
    return f[m][n];
}

int main() {
    cout << khoang_cach_chinh_sua("kitten", "sitting") << "\n";
}
