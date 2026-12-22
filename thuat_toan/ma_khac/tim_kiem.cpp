#include <iostream>
#include <vector>
using namespace std;

int tim_tuyen_tinh(const vector<int>& a, int x) {
    for (int i = 0; i < (int)a.size(); i++)
        if (a[i] == x) return i;
    return -1;
}

int tim_nhi_phan(const vector<int>& a, int x) {
    int l = 0, r = (int)a.size() - 1;
    while (l <= r) {
        int giua = l + (r - l) / 2;
        if (a[giua] == x) return giua;
        if (a[giua] < x)
            l = giua + 1;
        else
            r = giua - 1;
    }
    return -1;
}

int tim_noi_suy(const vector<int>& a, int x) {
    int l = 0, r = (int)a.size() - 1;
    while (l <= r && a[l] <= x && x <= a[r]) {
        if (a[l] == a[r]) return a[l] == x ? l : -1;
        int p = l + (long long)(x - a[l]) * (r - l) / (a[r] - a[l]);
        if (a[p] == x) return p;
        if (a[p] < x)
            l = p + 1;
        else
            r = p - 1;
    }
    return -1;
}

int main() {
    vector<int> a = {2, 5, 8, 12, 16, 23, 38, 56, 72, 91};
    cout << tim_tuyen_tinh(a, 23) << " " << tim_nhi_phan(a, 23) << " " << tim_noi_suy(a, 23) << "\n";
}
