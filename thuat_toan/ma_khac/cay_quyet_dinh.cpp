#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

using Mau = map<string, string>;
const string NHAN = "nhãn";

map<string, vector<Mau>> nhom_theo(const vector<Mau>& mau, const string& thuoc_tinh) {
    map<string, vector<Mau>> nhom;
    for (auto& m : mau) nhom[m.at(thuoc_tinh)].push_back(m);
    return nhom;
}

double gini(const vector<Mau>& mau) {
    double g = 1, n = mau.size();
    for (auto& [nhan, ds] : nhom_theo(mau, NHAN)) g -= (ds.size() / n) * (ds.size() / n);
    return g;
}

double gini_chia(const vector<Mau>& mau, const string& thuoc_tinh) {
    double tong = 0;
    for (auto& [gia_tri, ds] : nhom_theo(mau, thuoc_tinh)) tong += ds.size() * gini(ds) / mau.size();
    return tong;
}

void xay(const vector<Mau>& mau, vector<string> thuoc_tinh, int muc) {
    auto nhan = nhom_theo(mau, NHAN);
    if (nhan.size() == 1 || thuoc_tinh.empty()) {
        string da_so = nhan.begin()->first;
        for (auto& [ten, ds] : nhan)
            if (ds.size() > nhan[da_so].size()) da_so = ten;
        cout << " → " << da_so;
        return;
    }
    size_t tot = 0;
    for (size_t i = 1; i < thuoc_tinh.size(); i++)
        if (gini_chia(mau, thuoc_tinh[i]) < gini_chia(mau, thuoc_tinh[tot])) tot = i;
    string ten = thuoc_tinh[tot];
    thuoc_tinh.erase(thuoc_tinh.begin() + tot);
    for (auto& [gia_tri, ds] : nhom_theo(mau, ten)) {
        cout << "\n" << string(4 * muc, ' ') << ten << " = " << gia_tri;
        xay(ds, thuoc_tinh, muc + 1);
    }
}

int main() {
    vector<Mau> mau;
    string du_lieu[][3] = {{"nắng", "nhẹ", "có"},    {"nắng", "mạnh", "không"}, {"mây", "nhẹ", "có"},
                           {"mây", "mạnh", "có"},    {"mưa", "nhẹ", "không"},   {"mưa", "mạnh", "không"},
                           {"nắng", "nhẹ", "có"},    {"mưa", "mạnh", "không"}};
    for (auto& [troi, gio, nhan] : du_lieu) mau.push_back({{"thời tiết", troi}, {"gió", gio}, {NHAN, nhan}});
    xay(mau, {"thời tiết", "gió"}, 0);
    cout << "\n";
}
