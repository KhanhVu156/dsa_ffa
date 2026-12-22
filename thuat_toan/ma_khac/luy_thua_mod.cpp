#include <iostream>
using namespace std;

long long luy_thua_mod(long long a, long long n, long long M) {
    if (n == 0) return 1 % M;
    long long t = luy_thua_mod(a, n / 2, M);
    t = t * t % M;
    if (n % 2 == 1) t = t * (a % M) % M;
    return t;
}

int main() {
    cout << luy_thua_mod(3, 45, 1000000007) << "\n";
}
