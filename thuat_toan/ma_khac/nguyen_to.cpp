#include <iostream>
#include <utility>
using namespace std;

pair<bool, long long> la_nguyen_to(long long n) {
    if (n < 2) return {false, 0};
    if (n % 2 == 0) return {n == 2, 1};
    long long so_phep_chia = 1;
    for (long long d = 3; d * d <= n; d += 2) {
        so_phep_chia++;
        if (n % d == 0) return {false, so_phep_chia};
    }
    return {true, so_phep_chia};
}

int main() {
    auto [nguyen_to, so_phep_chia] = la_nguyen_to(1000000007);
    cout << nguyen_to << " " << so_phep_chia << "\n";
}
