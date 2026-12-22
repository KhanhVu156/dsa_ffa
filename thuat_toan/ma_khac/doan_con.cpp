#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int doan_con_cach1(const vector<int>& a) {
    int n = a.size(), best = a[0];
    for (int i = 0; i < n; i++)
        for (int j = i; j < n; j++) {
            int tong = 0;
            for (int k = i; k <= j; k++) tong += a[k];
            best = max(best, tong);
        }
    return best;
}

int doan_con_cach2(const vector<int>& a) {
    int n = a.size(), best = a[0];
    for (int i = 0; i < n; i++) {
        int tong = 0;
        for (int j = i; j < n; j++) {
            tong += a[j];
            best = max(best, tong);
        }
    }
    return best;
}

struct Doan {
    int tong, dau, cuoi;
};

Doan kadane(const vector<int>& a) {
    Doan best = {a[0], 0, 0};
    int cur = a[0], dau = 0;
    for (int i = 1; i < (int)a.size(); i++) {
        if (cur > 0) {
            cur += a[i];
        } else {
            cur = a[i];
            dau = i;
        }
        if (cur > best.tong) best = {cur, dau, i};
    }
    return best;
}

int main() {
    vector<int> a = {-2, 3, -1, 4, -5, 2};
    Doan d = kadane(a);
    cout << doan_con_cach1(a) << " " << doan_con_cach2(a) << " " << d.tong << "\n";
    cout << d.dau << " " << d.cuoi << "\n";
}
