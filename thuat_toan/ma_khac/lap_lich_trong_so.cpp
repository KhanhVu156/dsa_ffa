#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct Viec {
    char ten;
    int bat_dau, ket_thuc, loi_nhuan;
};

void sap_theo_ket_thuc(vector<Viec>& v) {
    stable_sort(v.begin(), v.end(), [](auto& a, auto& b) { return a.ket_thuc < b.ket_thuc; });
}

void lap_lich(vector<Viec> v) {
    sap_theo_ket_thuc(v);
    int n = v.size();
    vector<int> acc(n), truoc(n, -1);
    for (int i = 0; i < n; i++) {
        acc[i] = v[i].loi_nhuan;
        for (int j = 0; j < i; j++)
            if (v[j].ket_thuc <= v[i].bat_dau && acc[j] + v[i].loi_nhuan > acc[i]) {
                acc[i] = acc[j] + v[i].loi_nhuan;
                truoc[i] = j;
            }
    }
    int i = max_element(acc.begin(), acc.end()) - acc.begin();
    cout << acc[i] << "\n";
    vector<char> chon;
    for (; i != -1; i = truoc[i]) chon.push_back(v[i].ten);
    for (auto it = chon.rbegin(); it != chon.rend(); ++it) cout << *it << " ";
    cout << "\n";
    for (int k = 0; k < n; k++) cout << v[k].ten << " " << acc[k] << "\n";
}

int lap_lich_nlogn(vector<Viec> v) {
    sap_theo_ket_thuc(v);
    vector<int> ket_thuc, f = {0};
    for (auto& x : v) {
        int k = upper_bound(ket_thuc.begin(), ket_thuc.end(), x.bat_dau) - ket_thuc.begin();
        f.push_back(max(f.back(), x.loi_nhuan + f[k]));
        ket_thuc.push_back(x.ket_thuc);
    }
    return f.back();
}

int main() {
    vector<Viec> viec = {{'A', 2, 5, 6}, {'B', 6, 7, 4}, {'C', 7, 9, 2}, {'D', 1, 3, 5}, {'E', 5, 8, 11}, {'F', 4, 6, 5}};
    lap_lich(viec);
    cout << lap_lich_nlogn(viec) << "\n";
}
