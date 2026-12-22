#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

bool hoan_vi_ke_tiep(vector<int>& x) {
    int n = x.size(), i = n - 2;
    while (i >= 0 && x[i] > x[i + 1]) i--;
    if (i < 0) return false;
    int j = n - 1;
    while (x[j] < x[i]) j--;
    swap(x[i], x[j]);
    reverse(x.begin() + i + 1, x.end());
    return true;
}

int main() {
    vector<int> x = {1, 2, 3, 4};
    do {
        for (int v : x) cout << v << " ";
        cout << "\n";
    } while (hoan_vi_ke_tiep(x));
}
