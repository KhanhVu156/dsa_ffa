#include <iostream>
#include <vector>
using namespace std;

vector<long long> so_catalan(int n) {
    vector<long long> c(n + 1, 0);
    c[0] = 1;
    for (int m = 0; m < n; m++)
        for (int i = 0; i <= m; i++) c[m + 1] += c[i] * c[m - i];
    return c;
}

int main() {
    for (long long v : so_catalan(10)) cout << v << " ";
    cout << "\n";
}
