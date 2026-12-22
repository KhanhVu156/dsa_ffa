#include <iostream>
using namespace std;

int so_nhan = 0;

long long luy_thua_nhanh(long long a, int n) {
    if (n == 0) return 1;
    long long t = luy_thua_nhanh(a, n / 2);
    so_nhan++;
    t *= t;
    if (n % 2 == 1) {
        so_nhan++;
        t *= a;
    }
    return t;
}

int main() {
    long long v = luy_thua_nhanh(2, 10);
    cout << v << " " << so_nhan << "\n";
}
