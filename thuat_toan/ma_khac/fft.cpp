#include <cmath>
#include <complex>
#include <cstdio>
#include <vector>
using namespace std;

using Phuc = complex<double>;

vector<Phuc> fft(const vector<Phuc>& a, bool nghich = false) {
    size_t n = a.size();
    if (n == 1) return a;
    vector<Phuc> chan, le;
    for (size_t i = 0; i < n; i += 2) {
        chan.push_back(a[i]);
        le.push_back(a[i + 1]);
    }
    chan = fft(chan, nghich);
    le = fft(le, nghich);
    vector<Phuc> kq(n);
    for (size_t k = 0; k < n / 2; k++) {
        Phuc w = polar(1.0, (nghich ? 2 : -2) * M_PI * k / n) * le[k];
        kq[k] = chan[k] + w;
        kq[k + n / 2] = chan[k] - w;
    }
    return kq;
}

vector<long> nhan_da_thuc(vector<Phuc> p, vector<Phuc> q) {
    size_t can = p.size() + q.size() - 1, n = 1;
    while (n < can) n *= 2;
    p.resize(n);
    q.resize(n);
    p = fft(p);
    q = fft(q);
    for (size_t i = 0; i < n; i++) p[i] *= q[i];
    p = fft(p, true);
    vector<long> kq;
    for (size_t i = 0; i < can; i++) kq.push_back(lround(p[i].real() / n));
    return kq;
}

double tron(double x) { return round(x * 1000) / 1000 + 0.0; }

int main() {
    for (Phuc z : fft({1, 1, 1, 1, 0, 0, 0, 0})) printf("%.3f %.3f\n", tron(z.real()), tron(z.imag()));
    for (long c : nhan_da_thuc({1, 2, 3}, {4, 5})) printf("%ld ", c);
    printf("\n");
}
