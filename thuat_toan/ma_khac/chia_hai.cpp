#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

int phan_nho_lon_nhat(const vector<int>& a) {
    int W = accumulate(a.begin(), a.end(), 0) / 2;
    vector<bool> f(W + 1, false);
    f[0] = true;
    for (int v : a)
        for (int j = W; j >= v; j--)
            if (f[j - v]) f[j] = true;
    while (!f[W]) W--;
    return W;
}

int main() {
    vector<int> a = {3, 1, 4, 2, 2, 1};
    int tong = accumulate(a.begin(), a.end(), 0);
    int p1 = phan_nho_lon_nhat(a);
    cout << tong - 2 * p1 << " " << p1 << " " << tong - p1 << "\n";
}
