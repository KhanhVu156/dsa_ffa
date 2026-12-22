#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <string>
#include <utility>
#include <vector>
using namespace std;

struct Mau {
    double so_bai, so_phut;
    string nhan;
};

string k_lang_gieng(vector<Mau> du_lieu, double so_bai, double so_phut, int k) {
    auto theo_bai = [](const Mau& a, const Mau& b) { return a.so_bai < b.so_bai; };
    auto theo_phut = [](const Mau& a, const Mau& b) { return a.so_phut < b.so_phut; };
    auto [b1, b2] = minmax_element(du_lieu.begin(), du_lieu.end(), theo_bai);
    auto [p1, p2] = minmax_element(du_lieu.begin(), du_lieu.end(), theo_phut);
    double bai_min = b1->so_bai, bai_max = b2->so_bai, phut_min = p1->so_phut, phut_max = p2->so_phut;

    vector<pair<double, int>> kc;
    for (int i = 0; i < (int)du_lieu.size(); i++) {
        double x = (du_lieu[i].so_bai - so_bai) / (bai_max - bai_min);
        double y = (du_lieu[i].so_phut - so_phut) / (phut_max - phut_min);
        kc.push_back({sqrt(x * x + y * y), i});
    }
    sort(kc.begin(), kc.end());

    map<string, int> phieu;
    string thang;
    for (int i = 0; i < k; i++) phieu[du_lieu[kc[i].second].nhan]++;
    for (auto& [nhan, so] : phieu)
        if (thang.empty() || so > phieu[thang]) thang = nhan;
    printf("%s\n", thang.c_str());
    for (int i = 0; i < k; i++) printf("%d %.4f\n", kc[i].second + 1, kc[i].first);
    return thang;
}

int main() {
    vector<Mau> du_lieu = {{2, 300, "chưa đạt"},  {3, 450, "chưa đạt"}, {4, 600, "chưa đạt"},  {15, 1800, "đạt"},
                           {16, 2000, "đạt"},     {18, 2400, "đạt"},    {5, 2200, "chưa đạt"}, {17, 700, "đạt"}};
    k_lang_gieng(du_lieu, 14, 800, 3);
}
