#include <array>
#include <iostream>
using namespace std;

using MaTran = array<array<unsigned long long, 2>, 2>;

MaTran nhan(const MaTran& X, const MaTran& Y) {
    MaTran Z{};
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 2; j++)
            for (int k = 0; k < 2; k++) Z[i][j] += X[i][k] * Y[k][j];
    return Z;
}

unsigned long long fib_ma_tran(int n) {
    MaTran kq = {{{1, 0}, {0, 1}}}, A = {{{1, 1}, {1, 0}}};
    while (n > 0) {
        if (n % 2 == 1) kq = nhan(kq, A);
        A = nhan(A, A);
        n /= 2;
    }
    return kq[0][1];
}

int main() {
    cout << fib_ma_tran(90) << "\n";
}
