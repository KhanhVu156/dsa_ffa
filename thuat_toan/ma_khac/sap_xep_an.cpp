#include <algorithm>
#include <cmath>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

using Day = vector<int>;

int sap_xep_dem(Day& a) {
    auto [lo, hi] = minmax_element(a.begin(), a.end());
    int be = *lo;
    vector<int> dem(*hi - be + 1, 0);
    for (int x : a) dem[x - be]++;
    a.clear();
    for (int v = 0; v < (int)dem.size(); v++) a.insert(a.end(), dem[v], v + be);
    return -1;
}

int sap_xep_thung(Day& a) {
    int k = max(1, (int)sqrt(a.size()));
    int lo = *min_element(a.begin(), a.end()), hi = *max_element(a.begin(), a.end());
    double rong = hi == lo ? 1 : double(hi - lo) / k;
    vector<Day> thung(k);
    for (int x : a) thung[min(k - 1, int((x - lo) / rong))].push_back(x);
    a.clear();
    for (auto& b : thung) {
        for (int i = 1; i < (int)b.size(); i++)
            for (int j = i; j > 0 && b[j - 1] > b[j]; j--) swap(b[j - 1], b[j]);
        a.insert(a.end(), b.begin(), b.end());
    }
    return -1;
}

int sap_xep_chu_trinh(Day& a) {
    int ghi = 0, n = a.size();
    for (int bd = 0; bd < n - 1; bd++) {
        int x = a[bd];
        while (true) {
            int vt = bd;
            for (int i = bd + 1; i < n; i++) vt += a[i] < x;
            if (vt == bd && a[bd] == x) break;
            while (vt != bd && a[vt] == x) vt++;
            swap(a[vt], x);
            ghi++;
            if (vt == bd) break;
        }
    }
    return ghi;
}

int sap_xep_chan_le(Day& a) {
    int pha = 0;
    for (bool xong = false; !xong;) {
        xong = true;
        for (int bd : {1, 0}) {
            for (int i = bd; i + 1 < (int)a.size(); i += 2)
                if (a[i] > a[i + 1]) {
                    swap(a[i], a[i + 1]);
                    xong = false;
                }
            pha++;
        }
    }
    return pha;
}

int nhanh_lomuto(Day& a, int lo, int hi) {
    if (lo >= hi) return 0;
    int i = lo;
    for (int j = lo; j < hi; j++)
        if (a[j] < a[hi]) swap(a[i++], a[j]);
    swap(a[i], a[hi]);
    return hi - lo + nhanh_lomuto(a, lo, i - 1) + nhanh_lomuto(a, i + 1, hi);
}

int sap_xep_nhanh_lomuto(Day& a) { return nhanh_lomuto(a, 0, a.size() - 1); }

int sap_xep_tron_duoi_len(Day& a) {
    int n = a.size(), luot = 0;
    for (int w = 1; w < n; w *= 2, luot++)
        for (int lo = 0; lo + w < n; lo += 2 * w)
            inplace_merge(a.begin() + lo, a.begin() + lo + w, a.begin() + min(n, lo + 2 * w));
    return luot;
}

int main() {
    const Day goc = {29, 25, 3, 49, 9, 37, 21, 43, 3, -4, 18, 0};
    for (auto ham : {sap_xep_dem, sap_xep_thung, sap_xep_chu_trinh, sap_xep_chan_le, sap_xep_nhanh_lomuto,
                     sap_xep_tron_duoi_len}) {
        Day a = goc;
        int dem = ham(a);
        for (int x : a) cout << x << " ";
        if (dem >= 0) cout << dem;
        cout << "\n";
    }
}
