#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

string lcs(const string& x, const string& y) {
    int m = x.size(), n = y.size();
    vector<vector<int>> f(m + 1, vector<int>(n + 1, 0));
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++)
            f[i][j] = x[i - 1] == y[j - 1] ? f[i - 1][j - 1] + 1 : max(f[i - 1][j], f[i][j - 1]);
    string kq;
    int i = m, j = n;
    while (i > 0 && j > 0) {
        if (x[i - 1] == y[j - 1]) {
            kq += x[i - 1];
            i--, j--;
        } else if (f[i - 1][j] >= f[i][j - 1]) {
            i--;
        } else {
            j--;
        }
    }
    reverse(kq.begin(), kq.end());
    return kq;
}

int main() {
    cout << lcs("ABCBDAB", "BDCABA").size() << "\n";
}
