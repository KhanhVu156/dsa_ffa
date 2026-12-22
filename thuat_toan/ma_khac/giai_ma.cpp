#include <algorithm>
#include <cstdio>
#include <map>
#include <string>
#include <vector>
using namespace std;

struct Cau {
    vector<string> tu;
    double diem;
};

map<string, vector<pair<string, double>>> mo_hinh = {
    {"tôi", {{"ăn", 0.55}, {"đi", 0.45}}},
    {"ăn", {{"cơm", 0.42}, {"sáng", 0.33}, {"tối", 0.25}}},
    {"đi", {{"học", 0.56}, {"làm", 0.24}, {"chơi", 0.20}}}};

Cau giai_ma_chum(const string& bat_dau, int buoc, size_t k) {
    vector<Cau> chum = {{{bat_dau}, 1.0}};
    for (int b = 0; b < buoc; b++) {
        vector<Cau> mo_rong;
        for (auto& c : chum)
            for (auto& [tu, p] : mo_hinh[c.tu.back()]) {
                Cau moi = c;
                moi.tu.push_back(tu);
                moi.diem *= p;
                mo_rong.push_back(moi);
            }
        stable_sort(mo_rong.begin(), mo_rong.end(), [](auto& a, auto& b) { return a.diem > b.diem; });
        if (mo_rong.size() > k) mo_rong.resize(k);
        chum = mo_rong;
    }
    return chum[0];
}

int main() {
    for (int k : {1, 2}) {
        Cau c = giai_ma_chum("tôi", 2, k);
        for (auto& tu : c.tu) printf("%s ", tu.c_str());
        printf("%.4f\n", c.diem);
    }
}
