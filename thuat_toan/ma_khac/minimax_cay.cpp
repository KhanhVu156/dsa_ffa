#include <algorithm>
#include <climits>
#include <iostream>
#include <vector>
using namespace std;

struct TroChoi {
    vector<int> la;
    int nhanh;
    vector<bool> da_xet;

    int minimax(int lo, int kt, bool la_max) {
        if (kt - lo == 1) return la[lo];
        int b = (kt - lo) / nhanh, tot = la_max ? INT_MIN : INT_MAX;
        for (int i = lo; i < kt; i += b) {
            int v = minimax(i, i + b, !la_max);
            tot = la_max ? max(tot, v) : min(tot, v);
        }
        return tot;
    }

    int alpha_beta(int lo, int kt, bool la_max, int alpha, int beta) {
        if (kt - lo == 1) {
            da_xet[lo] = true;
            return la[lo];
        }
        int b = (kt - lo) / nhanh, tot = la_max ? INT_MIN : INT_MAX;
        for (int i = lo; i < kt && alpha < beta; i += b) {
            int v = alpha_beta(i, i + b, !la_max, alpha, beta);
            if (la_max)
                alpha = max(alpha, tot = max(tot, v));
            else
                beta = min(beta, tot = min(tot, v));
        }
        return tot;
    }
};

int main() {
    TroChoi t{{3, 12, 8, 2, 4, 6, 14, 5, 2}, 3, vector<bool>(9, false)};
    cout << t.minimax(0, 9, true) << " " << t.alpha_beta(0, 9, true, INT_MIN, INT_MAX) << "\n";
    for (int i = 0; i < 9; i++)
        if (!t.da_xet[i]) cout << i << " ";
    cout << "\n";
}
