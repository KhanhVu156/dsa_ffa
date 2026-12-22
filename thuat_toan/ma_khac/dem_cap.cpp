#include <algorithm>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

int dem_cap_n2(const vector<int>& a, int x) {
    int dem = 0;
    for (size_t i = 0; i < a.size(); i++)
        for (size_t j = i + 1; j < a.size(); j++)
            if (a[i] + a[j] == x) dem++;
    return dem;
}

int dem_cap_nlogn(vector<int> a, int x) {
    sort(a.begin(), a.end());
    int dem = 0;
    for (auto it = a.begin(); it != a.end(); ++it) {
        auto [l, r] = equal_range(it + 1, a.end(), x - *it);
        dem += r - l;
    }
    return dem;
}

int dem_cap_bam(const vector<int>& a, int x) {
    unordered_map<int, int> da_gap;
    int dem = 0;
    for (int v : a) {
        auto it = da_gap.find(x - v);
        if (it != da_gap.end()) dem += it->second;
        da_gap[v]++;
    }
    return dem;
}

int main() {
    vector<int> a = {1, 5, 7, -1, 5, 3, 3};
    cout << dem_cap_n2(a, 6) << " " << dem_cap_nlogn(a, 6) << " " << dem_cap_bam(a, 6) << "\n";
}
