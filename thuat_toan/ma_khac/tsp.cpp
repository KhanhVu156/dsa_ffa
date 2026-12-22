#include <algorithm>
#include <climits>
#include <iostream>
#include <vector>
using namespace std;

const int n = 8;
const int C[n][n] = {
    {0, 12, 29, 22, 13, 24, 31, 18},  {12, 0, 19, 30, 25, 27, 17, 21}, {29, 19, 0, 15, 28, 33, 20, 26},
    {22, 30, 15, 0, 16, 11, 34, 23},  {13, 25, 28, 16, 0, 14, 32, 19}, {24, 27, 33, 11, 14, 0, 21, 15},
    {31, 17, 20, 34, 32, 21, 0, 13},  {18, 21, 26, 23, 19, 15, 13, 0}};

int c_min = INT_MAX, ky_luc = INT_MAX, so_nut = 0;
bool tham[n];
vector<int> x = {0}, tot_nhat;

void thu(int k, int f) {
    so_nut++;
    if (k == n) {
        int tong = f + C[x.back()][0];
        if (tong < ky_luc) {
            ky_luc = tong;
            tot_nhat = x;
        }
        return;
    }
    for (int j = 1; j < n; j++) {
        if (tham[j]) continue;
        int f_moi = f + C[x.back()][j];
        if (f_moi + (n - k) * c_min >= ky_luc) continue;
        tham[j] = true;
        x.push_back(j);
        thu(k + 1, f_moi);
        x.pop_back();
        tham[j] = false;
    }
}

int held_karp() {
    const int VO_CUC = 1e9;
    vector<vector<int>> dp(1 << n, vector<int>(n, VO_CUC));
    dp[1][0] = 0;
    for (int tap = 1; tap < 1 << n; tap++)
        for (int i = 0; i < n; i++) {
            if (dp[tap][i] == VO_CUC) continue;
            for (int j = 1; j < n; j++)
                if (!(tap >> j & 1)) dp[tap | 1 << j][j] = min(dp[tap | 1 << j][j], dp[tap][i] + C[i][j]);
        }
    int kq = VO_CUC;
    for (int i = 1; i < n; i++) kq = min(kq, dp[(1 << n) - 1][i] + C[i][0]);
    return kq;
}

int main() {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j) c_min = min(c_min, C[i][j]);
    thu(1, 0);
    cout << ky_luc << " " << so_nut << "\n";
    for (int v : tot_nhat) cout << v << " ";
    cout << 0 << "\n" << held_karp() << "\n";
}
