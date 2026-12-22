#include <cstdio>
#include <numeric>
#include <utility>
#include <vector>
using namespace std;

pair<int, int> tim_kiem_tuan_tu(const vector<int>& a, int x) {
    int so_sanh = 0;
    for (int i = 0; i < (int)a.size(); i++) {
        so_sanh++;
        if (a[i] == x) return {i, so_sanh};
    }
    return {-1, so_sanh};
}

double so_sanh_trung_binh(const vector<int>& a) {
    long long tong = 0;
    for (int x : a) tong += tim_kiem_tuan_tu(a, x).second;
    return (double)tong / a.size();
}

int main() {
    vector<int> a(1000);
    iota(a.begin(), a.end(), 0);
    auto [vi_tri, so_sanh] = tim_kiem_tuan_tu(a, 700);
    printf("%d %d\n", vi_tri, so_sanh);
    printf("%.1f\n", so_sanh_trung_binh(a));
}
