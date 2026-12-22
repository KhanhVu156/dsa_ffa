#include <iostream>
#include <vector>
using namespace std;

int main() {
    const int so_hang = 8;
    vector<vector<long long>> c(so_hang);
    for (int n = 0; n < so_hang; n++) {
        c[n].assign(n + 1, 1);
        for (int k = 1; k < n; k++) c[n][k] = c[n - 1][k - 1] + c[n - 1][k];
        for (long long v : c[n]) cout << v << " ";
        cout << "\n";
    }
}
