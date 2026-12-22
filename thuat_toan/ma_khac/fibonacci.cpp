#include <iostream>
#include <vector>
using namespace std;

long long so_loi_goi = 0;

long long fib_lap(int n) {
    long long a = 0, b = 1;
    for (int i = 0; i < n; i++) {
        long long c = a + b;
        a = b;
        b = c;
    }
    return a;
}

long long fib_de_quy(int n) {
    so_loi_goi++;
    if (n <= 2) return 1;
    return fib_de_quy(n - 1) + fib_de_quy(n - 2);
}

long long fib_ghi_nho(int n, vector<long long>& nho) {
    if (n <= 2) return 1;
    if (nho[n] == 0) nho[n] = fib_ghi_nho(n - 1, nho) + fib_ghi_nho(n - 2, nho);
    return nho[n];
}

int main() {
    const int n = 20;
    vector<long long> nho(n + 1, 0);
    cout << fib_lap(n) << "\n";
    long long f = fib_de_quy(n);
    cout << f << " " << so_loi_goi << "\n";
    cout << fib_ghi_nho(n, nho) << "\n";
}
