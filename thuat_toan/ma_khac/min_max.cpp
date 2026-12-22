#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int so_sanh = 0;

pair<int, int> min_max(const vector<int>& a, int l, int r) {
    if (l == r) return {a[l], a[l]};
    if (r == l + 1) {
        so_sanh++;
        return a[l] < a[r] ? make_pair(a[l], a[r]) : make_pair(a[r], a[l]);
    }
    int giua = (l + r) / 2;
    auto [min1, max1] = min_max(a, l, giua);
    auto [min2, max2] = min_max(a, giua + 1, r);
    so_sanh += 2;
    return {min(min1, min2), max(max1, max2)};
}

int main() {
    vector<int> a = {7, 2, 9, 4, 1, 6, 8, 3};
    auto [nho, lon] = min_max(a, 0, (int)a.size() - 1);
    cout << nho << " " << lon << " " << so_sanh << "\n";
}
