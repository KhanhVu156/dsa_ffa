#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void sap_xep_lua_chon(vector<int>& a) {
    int n = a.size(), so_sanh = 0, doi_cho = 0;
    for (int i = 0; i < n - 1; i++) {
        int m = i;
        for (int j = i + 1; j < n; j++) {
            so_sanh++;
            if (a[j] < a[m]) m = j;
        }
        if (m != i) {
            swap(a[i], a[m]);
            doi_cho++;
        }
        for (int v : a) cout << v << " ";
        cout << " " << (m != i) << "\n";
    }
    cout << so_sanh << " " << doi_cho << "\n";
}

int main() {
    vector<int> a = {8, 3, 5, 1, 9, 2};
    sap_xep_lua_chon(a);
}
