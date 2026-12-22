#include <iostream>
#include <vector>
using namespace std;

bool ke_tiep(vector<int>& x, int n) {
    int i = (int)x.size() - 1;
    while (i >= 0 && x[i] == n) x[i--] = 1;
    if (i < 0) return false;
    x[i]++;
    return true;
}

int main() {
    const int n = 3, k = 2;
    vector<int> x(k, 1);
    do {
        for (int v : x) cout << v << " ";
        cout << "\n";
    } while (ke_tiep(x, n));
}
