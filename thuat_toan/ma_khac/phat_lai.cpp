#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

class BoNhoPhatLai {
    vector<int> a;
    size_t vt = 0, so = 0;

public:
    explicit BoNhoPhatLai(size_t n) : a(n) {}

    void them(int x) {
        a[vt] = x;
        vt = (vt + 1) % a.size();
        so = min(so + 1, a.size());
    }

    vector<int> theo_thoi_gian() const {
        size_t bat_dau = so == a.size() ? vt : 0;
        vector<int> kq;
        for (size_t i = 0; i < so; i++) kq.push_back(a[(bat_dau + i) % a.size()]);
        return kq;
    }

    const vector<int>& noi_dung() const { return a; }
};

int main() {
    BoNhoPhatLai b(5);
    for (int i = 1; i <= 8; i++) b.them(i);
    for (int v : b.noi_dung()) cout << v << " ";
    cout << "\n";
    for (int v : b.theo_thoi_gian()) cout << v << " ";
    cout << "\n";
}
