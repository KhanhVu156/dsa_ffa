#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int doi_tien_tham_lam(vector<int> menh_gia, int S) {
    sort(menh_gia.rbegin(), menh_gia.rend());
    int so_to = 0;
    for (int m : menh_gia) {
        so_to += S / m;
        S %= m;
    }
    return S == 0 ? so_to : -1;
}

int doi_tien_qhd(const vector<int>& menh_gia, int S) {
    const int VO_CUC = 1e9;
    vector<int> f(S + 1, VO_CUC);
    f[0] = 0;
    for (int s = 1; s <= S; s++)
        for (int m : menh_gia)
            if (m <= s) f[s] = min(f[s], f[s - m] + 1);
    return f[S] < VO_CUC ? f[S] : -1;
}

int main() {
    cout << doi_tien_tham_lam({4, 3, 1}, 6) << " " << doi_tien_qhd({4, 3, 1}, 6) << "\n";
    cout << doi_tien_tham_lam({500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000}, 386000) << "\n";
}
