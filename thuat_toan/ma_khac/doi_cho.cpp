#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void sap_xep_doi_cho(vector<int>& a) {
    int n = a.size(), so_sanh = 0, tong_doi = 0;
    for (int i = 0; i < n - 1; i++) {
        int doi = 0;
        for (int j = i + 1; j < n; j++) {
            so_sanh++;
            if (a[j] < a[i]) {
                swap(a[i], a[j]);
                doi++;
            }
        }
        tong_doi += doi;
        for (int v : a) cout << v << " ";
        cout << " " << doi << "\n";
    }
    cout << so_sanh << " " << tong_doi << "\n";
}

int main() {
    vector<int> a = {8, 3, 5, 1, 9, 2};
    sap_xep_doi_cho(a);
}
