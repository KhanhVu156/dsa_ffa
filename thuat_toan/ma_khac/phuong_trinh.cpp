#include <cmath>
#include <cstdio>
#include <utility>
using namespace std;

const double EPS = 1e-5;
using KetQua = pair<double, int>;

double f(double x) { return x * x * x - x - 2; }
double df(double x) { return 3 * x * x - 1; }

KetQua chia_doi(double a, double b) {
    for (int k = 1;; k++) {
        double c = (a + b) / 2;
        if (abs(f(c)) < EPS) return {c, k};
        (f(a) * f(c) < 0 ? b : a) = c;
    }
}

KetQua day_cung(double a, double b) {
    for (int k = 1;; k++) {
        double c = (a * f(b) - b * f(a)) / (f(b) - f(a));
        if (abs(f(c)) < EPS) return {c, k};
        (f(a) * f(c) < 0 ? b : a) = c;
    }
}

KetQua newton_raphson(double x) {
    for (int k = 1;; k++) {
        x -= f(x) / df(x);
        if (abs(f(x)) < EPS) return {x, k};
    }
}

KetQua day_cat(double x0, double x1) {
    for (int k = 1;; k++) {
        double x2 = x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0));
        x0 = x1;
        x1 = x2;
        if (abs(f(x1)) < EPS) return {x1, k};
    }
}

int main() {
    for (auto [x, k] : {chia_doi(1, 2), day_cung(1, 2), newton_raphson(2), day_cat(1, 2)}) printf("%.4f %d\n", x, k);
}
