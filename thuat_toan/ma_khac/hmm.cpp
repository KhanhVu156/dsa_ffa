#include <cstdio>
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>
using namespace std;

using CauGan = vector<pair<string, string>>;

int main() {
    vector<CauGan> kho = {{{"tôi", "N"}, {"ăn", "V"}, {"cơm", "N"}},   {{"mẹ", "N"}, {"nấu", "V"}, {"cơm", "N"}},
                          {{"em", "N"}, {"đi", "V"}, {"học", "V"}},    {{"tôi", "N"}, {"đọc", "V"}, {"sách", "N"}},
                          {{"bạn", "N"}, {"ăn", "V"}, {"phở", "N"}},   {{"mẹ", "N"}, {"đi", "V"}, {"chợ", "N"}},
                          {{"em", "N"}, {"học", "V"}, {"toán", "N"}},
                          {{"tôi", "N"}, {"thích", "V"}, {"đọc", "V"}, {"sách", "N"}}};
    const double lam_tron = 1e-3;
    map<string, double> dem_pi, tong_a, tong_b;
    map<pair<string, string>, double> dem_a, dem_b;
    set<string> tu, nhan;
    for (auto& cau : kho) {
        dem_pi[cau[0].second]++;
        for (size_t i = 0; i < cau.size(); i++) {
            auto& [w, t] = cau[i];
            tu.insert(w);
            nhan.insert(t);
            dem_b[{t, w}]++;
            tong_b[t]++;
            if (i > 0) {
                dem_a[{cau[i - 1].second, t}]++;
                tong_a[cau[i - 1].second]++;
            }
        }
    }
    auto pi = [&](string t) { return (dem_pi[t] + lam_tron) / (kho.size() + lam_tron * nhan.size()); };
    auto A = [&](string s, string t) { return (dem_a[{s, t}] + lam_tron) / (tong_a[s] + lam_tron * nhan.size()); };
    auto B = [&](string t, string w) { return (dem_b[{t, w}] + lam_tron) / (tong_b[t] + lam_tron * tu.size()); };
    printf("%.3f %.3f %.3f %.3f\n", pi("N"), A("N", "V"), A("V", "N"), B("V", "ăn"));
}
