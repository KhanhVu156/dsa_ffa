#include <iostream>
#include <utility>
#include <vector>
using namespace std;

struct Dong {
    vector<int> a;

    void them(int x) {
        a.push_back(x);
        for (int i = a.size() - 1; i > 0 && a[i] > a[(i - 1) / 2]; i = (i - 1) / 2) swap(a[i], a[(i - 1) / 2]);
    }

    int lay() {
        int goc = a[0];
        a[0] = a.back();
        a.pop_back();
        int n = a.size();
        for (int i = 0;;) {
            int lon = i;
            for (int c : {2 * i + 1, 2 * i + 2})
                if (c < n && a[c] > a[lon]) lon = c;
            if (lon == i) return goc;
            swap(a[i], a[lon]);
            i = lon;
        }
    }
};

void day_xuong(vector<int>& a, int i, int n, int& dem) {
    while (true) {
        int lon = i;
        for (int c : {2 * i + 1, 2 * i + 2})
            if (c < n) {
                dem++;
                if (a[c] > a[lon]) lon = c;
            }
        if (lon == i) return;
        swap(a[i], a[lon]);
        i = lon;
    }
}

int sap_xep_vun_dong(vector<int>& a) {
    int n = a.size(), dem = 0;
    for (int i = n / 2 - 1; i >= 0; i--) day_xuong(a, i, n, dem);
    for (int cuoi = n - 1; cuoi > 0; cuoi--) {
        swap(a[0], a[cuoi]);
        day_xuong(a, 0, cuoi, dem);
    }
    return dem;
}

void in(const vector<int>& a) {
    for (int x : a) cout << x << " ";
    cout << "\n";
}

int main() {
    vector<int> day = {3, 9, 2, 15, 7, 1, 20};
    Dong d;
    for (int x : day) d.them(x);
    in(d.a);
    d.them(18);
    in(d.a);
    cout << d.lay() << "\n";
    in(d.a);
    int so_sanh = sap_xep_vun_dong(day);
    in(day);
    cout << so_sanh << "\n";
}
