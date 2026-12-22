#include <iostream>
#include <utility>
#include <vector>
using namespace std;

struct Dem {
    int so_sanh = 0, doi_cho = 0;
};

Dem doi_cho(vector<int>& a) {
    Dem d;
    int n = a.size();
    for (int i = 0; i < n - 1; i++)
        for (int j = i + 1; j < n; j++) {
            d.so_sanh++;
            if (a[j] < a[i]) swap(a[i], a[j]), d.doi_cho++;
        }
    return d;
}

Dem lua_chon(vector<int>& a) {
    Dem d;
    int n = a.size();
    for (int i = 0; i < n - 1; i++) {
        int m = i;
        for (int j = i + 1; j < n; j++) {
            d.so_sanh++;
            if (a[j] < a[m]) m = j;
        }
        if (m != i) swap(a[i], a[m]), d.doi_cho++;
    }
    return d;
}

Dem chen(vector<int>& a) {
    Dem d;
    for (int i = 1; i < (int)a.size(); i++) {
        int x = a[i], j = i - 1;
        while (j >= 0) {
            d.so_sanh++;
            if (a[j] <= x) break;
            a[j + 1] = a[j];
            d.doi_cho++;
            j--;
        }
        a[j + 1] = x;
    }
    return d;
}

Dem noi_bot(vector<int>& a) {
    Dem d;
    int n = a.size();
    for (int i = 0; i < n - 1; i++) {
        bool doi = false;
        for (int j = n - 1; j > i; j--) {
            d.so_sanh++;
            if (a[j] < a[j - 1]) swap(a[j], a[j - 1]), d.doi_cho++, doi = true;
        }
        if (!doi) break;
    }
    return d;
}

int main() {
    const vector<int> goc = {8, 3, 5, 1, 9, 2};
    for (auto sap_xep : {doi_cho, lua_chon, chen, noi_bot}) {
        vector<int> a = goc;
        Dem d = sap_xep(a);
        cout << d.so_sanh << " " << d.doi_cho << " ";
        for (int v : a) cout << v << " ";
        cout << "\n";
    }
}
