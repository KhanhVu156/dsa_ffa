#include <iostream>
#include <utility>
#include <vector>
using namespace std;

pair<int, int> tim_max(const vector<int>& a) {
    int best = a[0], vi_tri = 0;
    for (int i = 1; i < (int)a.size(); i++)
        if (a[i] > best) {
            best = a[i];
            vi_tri = i;
        }
    return {best, vi_tri};
}

int tim_min(const vector<int>& a) {
    int best = a[0];
    for (int v : a)
        if (v < best) best = v;
    return best;
}

int dem_am(const vector<int>& a) {
    int dem = 0;
    for (int v : a)
        if (v < 0) dem++;
    return dem;
}

void dao_nguoc_tai_cho(vector<int>& a) {
    int i = 0, j = (int)a.size() - 1;
    while (i < j) swap(a[i++], a[j--]);
}

int main() {
    vector<int> a = {3, -1, 7, 0, -5, 9, 2};
    auto [lon_nhat, vi_tri] = tim_max(a);
    cout << lon_nhat << " " << vi_tri << "\n";
    cout << tim_min(a) << "\n" << dem_am(a) << "\n";
    dao_nguoc_tai_cho(a);
    for (int v : a) cout << v << " ";
    cout << "\n";
}
