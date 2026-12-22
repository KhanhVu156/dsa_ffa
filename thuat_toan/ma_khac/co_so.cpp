#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

void sap_xep_co_so(vector<int>& a) {
    int lon_nhat = *max_element(a.begin(), a.end());
    for (int exp = 1; lon_nhat / exp > 0; exp *= 10) {
        vector<vector<int>> thung(10);
        for (int v : a) thung[v / exp % 10].push_back(v);
        a.clear();
        for (auto& t : thung) a.insert(a.end(), t.begin(), t.end());
        for (int v : a) cout << v << " ";
        cout << "\n";
    }
}

int main() {
    vector<int> a = {329, 457, 657, 839, 436, 720, 355};
    sap_xep_co_so(a);
}
