#include <algorithm>
#include <climits>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

const vector<int> t = {3, 2, 1, 4, 3, 2}, d = {6, 8, 9, 9, 10, 11};

int tre_han_lon_nhat(const vector<int>& thu_tu) {
    int tg = 0, tre = 0;
    for (int j : thu_tu) {
        tg += t[j];
        tre = max(tre, tg - d[j]);
    }
    return tre;
}

template <class Khoa>
void giam_tre_han(Khoa khoa) {
    vector<int> thu_tu(t.size());
    iota(thu_tu.begin(), thu_tu.end(), 0);
    stable_sort(thu_tu.begin(), thu_tu.end(), [&](int a, int b) { return khoa(a) < khoa(b); });
    cout << tre_han_lon_nhat(thu_tu) << " ";
    for (int j : thu_tu) cout << j << " ";
    cout << "\n";
}

int main() {
    giam_tre_han([](int j) { return d[j]; });
    giam_tre_han([](int j) { return t[j]; });
    giam_tre_han([](int j) { return d[j] - t[j]; });

    vector<int> hv(t.size());
    iota(hv.begin(), hv.end(), 0);
    int tot = INT_MAX;
    do tot = min(tot, tre_han_lon_nhat(hv));
    while (next_permutation(hv.begin(), hv.end()));
    cout << tot << "\n";
}
