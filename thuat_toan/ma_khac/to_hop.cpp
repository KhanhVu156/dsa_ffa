#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

bool to_hop_ke_tiep(vector<int>& x, int n) {
    int k = x.size(), i = k - 1;
    while (i >= 0 && x[i] == n - k + i + 1) i--;
    if (i < 0) return false;
    x[i]++;
    for (int j = i + 1; j < k; j++) x[j] = x[j - 1] + 1;
    return true;
}

int main() {
    const int n = 5, k = 3;
    vector<int> x(k);
    iota(x.begin(), x.end(), 1);
    do {
        for (int v : x) cout << v << " ";
        cout << "\n";
    } while (to_hop_ke_tiep(x, n));
}
