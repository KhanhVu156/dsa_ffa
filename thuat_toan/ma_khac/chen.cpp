#include <iostream>
#include <vector>
using namespace std;

void sap_xep_chen(vector<int>& a) {
    int so_sanh = 0, di_chuyen = 0;
    for (int i = 1; i < (int)a.size(); i++) {
        int x = a[i], j = i - 1, dc = 0;
        while (j >= 0) {
            so_sanh++;
            if (a[j] <= x) break;
            a[j + 1] = a[j];
            dc++;
            j--;
        }
        a[j + 1] = x;
        di_chuyen += dc;
        for (int v : a) cout << v << " ";
        cout << " " << dc << "\n";
    }
    cout << so_sanh << " " << di_chuyen << "\n";
}

int main() {
    vector<int> a = {8, 3, 5, 1, 9, 2};
    sap_xep_chen(a);
}
