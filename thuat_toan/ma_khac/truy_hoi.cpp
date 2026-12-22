#include <iostream>
#include <vector>
using namespace std;

using MaTran = vector<vector<long long>>;
const long long MOD = 1000000007;

MaTran nhan_mod(const MaTran& A, const MaTran& B) {
    MaTran C(A.size(), vector<long long>(B[0].size(), 0));
    for (size_t i = 0; i < A.size(); i++)
        for (size_t k = 0; k < B.size(); k++)
            for (size_t j = 0; j < B[0].size(); j++) C[i][j] = (C[i][j] + A[i][k] * B[k][j]) % MOD;
    return C;
}

long long truy_hoi(const vector<long long>& he_so, const vector<long long>& dau, long long n) {
    int k = he_so.size();
    if (n < k) return dau[n] % MOD;
    MaTran T(k, vector<long long>(k, 0)), R = T;
    T[0] = he_so;
    for (int i = 0; i < k; i++) {
        R[i][i] = 1;
        if (i > 0) T[i][i - 1] = 1;
    }
    for (long long e = n - k + 1; e > 0; e >>= 1) {
        if (e & 1) R = nhan_mod(R, T);
        T = nhan_mod(T, T);
    }
    long long kq = 0;
    for (int j = 0; j < k; j++) kq = (kq + R[0][j] * dau[k - 1 - j]) % MOD;
    return kq;
}

int main() {
    for (long long n : {10LL, 100LL, 1000000000000000000LL}) cout << truy_hoi({1, 1}, {0, 1}, n) << "\n";
}
