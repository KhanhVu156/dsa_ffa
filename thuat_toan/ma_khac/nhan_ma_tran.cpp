#include <climits>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<vector<int>> tach;

string ngoac(int i, int j) {
    if (i == j) return "A" + to_string(i);
    return "(" + ngoac(i, tach[i][j]) + "×" + ngoac(tach[i][j] + 1, j) + ")";
}

long long nhan_day_ma_tran(const vector<int>& p) {
    int n = (int)p.size() - 1;
    vector<vector<long long>> f(n + 1, vector<long long>(n + 1, 0));
    tach.assign(n + 1, vector<int>(n + 1, 0));
    for (int do_dai = 2; do_dai <= n; do_dai++)
        for (int i = 1; i + do_dai - 1 <= n; i++) {
            int j = i + do_dai - 1;
            f[i][j] = LLONG_MAX;
            for (int k = i; k < j; k++) {
                long long c = f[i][k] + f[k + 1][j] + (long long)p[i - 1] * p[k] * p[j];
                if (c < f[i][j]) {
                    f[i][j] = c;
                    tach[i][j] = k;
                }
            }
        }
    return f[1][n];
}

int main() {
    cout << nhan_day_ma_tran({10, 30, 5, 60}) << " ";
    cout << ngoac(1, 3) << "\n";
}
