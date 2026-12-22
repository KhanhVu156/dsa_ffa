#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>
#include <memory>
#include <utility>
#include <vector>
using namespace std;

struct Mau {
    array<double, 2> x;
    int nhan;
};

struct Nut {
    int nhan;
    int cot = -1;
    double nguong = 0;
    unique_ptr<Nut> trai, phai;
};

double gini(double mot, double n) { return 1 - (mot / n) * (mot / n) - ((n - mot) / n) * ((n - mot) / n); }

unique_ptr<Nut> xay_cay(vector<Mau> mau, int do_sau) {
    int n = mau.size(), mot = 0;
    for (auto& m : mau) mot += m.nhan;
    auto nut = make_unique<Nut>();
    nut->nhan = 2 * mot == n ? mau[0].nhan : 2 * mot > n;
    if (mot == 0 || mot == n || do_sau == 0) return nut;

    double tot = 2;
    for (int cot = 0; cot < 2; cot++) {
        vector<pair<double, int>> cap;
        for (auto& m : mau) cap.push_back({m.x[cot], m.nhan});
        sort(cap.begin(), cap.end());
        int trai = 0;
        for (int i = 1; i < n; i++) {
            trai += cap[i - 1].second;
            if (cap[i - 1].first == cap[i].first) continue;
            double g = (i * gini(trai, i) + (n - i) * gini(mot - trai, n - i)) / n;
            if (g < tot - 1e-12) {
                tot = g;
                nut->cot = cot;
                nut->nguong = (cap[i - 1].first + cap[i].first) / 2;
            }
        }
    }
    if (nut->cot == -1) return nut;
    auto giua = stable_partition(mau.begin(), mau.end(), [&](auto& m) { return m.x[nut->cot] <= nut->nguong; });
    nut->trai = xay_cay({mau.begin(), giua}, do_sau - 1);
    nut->phai = xay_cay({giua, mau.end()}, do_sau - 1);
    return nut;
}

double do_chinh_xac(const Nut* goc, const vector<Mau>& mau) {
    double dung = 0;
    for (auto& m : mau) {
        const Nut* u = goc;
        while (u->cot != -1) u = (m.x[u->cot] <= u->nguong ? u->trai : u->phai).get();
        dung += u->nhan == m.nhan;
    }
    return dung / mau.size();
}

int main() {
    vector<Mau> hoc, thu;
    for (int i = 0; i < 300; i++) {
        double a = (i * i * 7 + i * 31) % 101 / 10.0, b = (i * i * 3 + i * 57) % 103 / 10.0;
        int nhan = (a - 5) * (a - 5) + (b - 5) * (b - 5) < 9;
        if (i % 10 == 3) nhan = 1 - nhan;
        (i < 200 ? hoc : thu).push_back({{a, b}, nhan});
    }
    cout << fixed << setprecision(3);
    for (int do_sau : {1, 2, 4, 20}) {
        auto cay = xay_cay(hoc, do_sau);
        cout << do_sau << " " << do_chinh_xac(cay.get(), hoc) << " " << do_chinh_xac(cay.get(), thu) << "\n";
    }
}
