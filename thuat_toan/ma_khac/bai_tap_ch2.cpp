#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int lon_thu_k(vector<int> a, int k) {
    int l = 0, r = (int)a.size() - 1, dich = k - 1;
    while (l < r) {
        int chot = a[(l + r) / 2], i = l, j = r;
        while (i <= j) {
            while (a[i] > chot) i++;
            while (a[j] < chot) j--;
            if (i <= j) swap(a[i++], a[j--]);
        }
        if (dich <= j)
            r = j;
        else if (dich >= i)
            l = i;
        else
            break;
    }
    return a[dich];
}

long long can_bac_hai_nguyen(long long n) {
    long long l = 0, r = n + 1;
    while (l < r) {
        long long t = (l + r) / 2;
        if (t * t > n)
            r = t;
        else
            l = t + 1;
    }
    return l - 1;
}

int main() {
    vector<int> a = {5, 3, 8, 3, 1, 9, 3, 8};
    vector<int> b = a;
    sort(b.begin(), b.end());

    auto dau = lower_bound(b.begin(), b.end(), 8);
    auto cuoi = upper_bound(b.begin(), b.end(), 8);
    cout << dau - b.begin() << "\n";
    cout << dau - b.begin() << " " << cuoi - b.begin() - 1 << "\n";

    int i = 0, j = (int)b.size() - 1;
    while (i < j && b[i] + b[j] != 11) {
        if (b[i] + b[j] < 11)
            i++;
        else
            j--;
    }
    if (i < j) cout << b[i] << " " << b[j] << "\n";

    cout << lon_thu_k(a, 2) << "\n" << can_bac_hai_nguyen(11) << "\n";
}
