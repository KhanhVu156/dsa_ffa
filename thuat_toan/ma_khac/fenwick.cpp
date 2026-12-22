#include <iostream>
#include <vector>
using namespace std;

struct CayFenwick {
    int n;
    vector<int> t;

    explicit CayFenwick(const vector<int>& a) : n(a.size()), t(n + 1, 0) {
        for (int i = 0; i < n; i++) cong(i, a[i]);
    }
    void cong(int i, int delta) {
        for (i++; i <= n; i += i & -i) t[i] += delta;
    }
    int tien_to(int i) const {
        int s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
    int tong_doan(int l, int r) const { return tien_to(r + 1) - tien_to(l); }
};

struct CayPhanDoan {
    int n;
    vector<int> t;

    explicit CayPhanDoan(const vector<int>& a) : n(a.size()), t(2 * n) {
        for (int i = 0; i < n; i++) t[n + i] = a[i];
        for (int i = n - 1; i > 0; i--) t[i] = t[2 * i] + t[2 * i + 1];
    }
    void gan(int i, int x) {
        for (t[i += n] = x; i > 1; i /= 2) t[i / 2] = t[i] + t[i ^ 1];
    }
    int tong_doan(int l, int r) const {
        int s = 0;
        for (l += n, r += n + 1; l < r; l /= 2, r /= 2) {
            if (l & 1) s += t[l++];
            if (r & 1) s += t[--r];
        }
        return s;
    }
};

int main() {
    vector<int> a = {5, 2, 9, -3, 5, 20, 10, -7, 2, 3};
    CayFenwick f(a);
    CayPhanDoan p(a);
    for (int i = 1; i <= f.n; i++) cout << f.t[i] << " ";
    cout << "\n" << f.tong_doan(2, 6) << " " << p.tong_doan(2, 6) << "\n";
    f.cong(4, 100 - a[4]);
    p.gan(4, 100);
    cout << f.tong_doan(2, 6) << " " << p.tong_doan(2, 6) << "\n";
}
