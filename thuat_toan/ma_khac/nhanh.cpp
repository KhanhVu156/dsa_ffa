#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void sap_xep_nhanh(vector<int>& a, int l, int r) {
    if (l >= r) return;
    int chot = a[(l + r) / 2], i = l, j = r;
    while (i <= j) {
        while (a[i] < chot) i++;
        while (a[j] > chot) j--;
        if (i <= j) swap(a[i++], a[j--]);
    }
    sap_xep_nhanh(a, l, j);
    sap_xep_nhanh(a, i, r);
}

int main() {
    vector<int> a = {6, 1, 7, 5, 3, 8, 2, 4};
    sap_xep_nhanh(a, 0, (int)a.size() - 1);
    for (int v : a) cout << v << " ";
    cout << "\n";
}
