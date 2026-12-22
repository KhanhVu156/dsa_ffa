#include <iostream>
#include <utility>
#include <vector>
using namespace std;

void sap_xep_noi_bot(vector<int>& a) {
    int n = a.size(), so_sanh = 0, doi_cho = 0;
    for (int i = 0; i < n - 1; i++) {
        bool doi = false;
        for (int j = n - 1; j > i; j--) {
            so_sanh++;
            if (a[j] < a[j - 1]) {
                swap(a[j], a[j - 1]);
                doi_cho++;
                doi = true;
            }
        }
        for (int v : a) cout << v << " ";
        cout << " " << doi << "\n";
        if (!doi) break;
    }
    cout << so_sanh << " " << doi_cho << "\n";
}

int main() {
    vector<int> a = {8, 3, 5, 1, 9, 2};
    sap_xep_noi_bot(a);
}
