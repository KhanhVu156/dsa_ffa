#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
using namespace std;

using Vecto = vector<double>;

int lap(const vector<Vecto>& A, const Vecto& b, bool gauss_seidel, Vecto& x) {
    int n = b.size();
    x.assign(n, 0);
    for (int k = 1;; k++) {
        Vecto cu = x;
        const Vecto& nguon = gauss_seidel ? x : cu;
        double sai_so = 0;
        for (int i = 0; i < n; i++) {
            double tong = b[i];
            for (int j = 0; j < n; j++)
                if (j != i) tong -= A[i][j] * nguon[j];
            x[i] = tong / A[i][i];
            sai_so = max(sai_so, abs(x[i] - cu[i]));
        }
        if (sai_so < 1e-6 || k == 500) return k;
    }
}

int main() {
    vector<Vecto> A = {{10, -1, 2, 0}, {-1, 11, -1, 3}, {2, -1, 10, -1}, {0, 3, -1, 8}};
    Vecto b = {6, 25, -11, 15}, x;
    for (bool gauss_seidel : {false, true}) {
        int so_lan = lap(A, b, gauss_seidel, x);
        for (double v : x) printf("%.4f ", v);
        printf("%d\n", so_lan);
    }
}
