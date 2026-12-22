#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct DoVat {
    int w, v;
};

vector<DoVat> ds = {{12, 24}, {7, 13}, {11, 23}, {8, 15}, {9, 16}};
int tot_nhat = 0, so_nut = 0;

double can_tren(size_t i, int w_con, double gia_tri) {
    while (i < ds.size() && ds[i].w <= w_con) {
        w_con -= ds[i].w;
        gia_tri += ds[i].v;
        i++;
    }
    if (i < ds.size()) gia_tri += (double)ds[i].v * w_con / ds[i].w;
    return gia_tri;
}

void thu(size_t i, int w_con, int gia_tri) {
    so_nut++;
    tot_nhat = max(tot_nhat, gia_tri);
    if (i == ds.size() || can_tren(i, w_con, gia_tri) <= tot_nhat) return;
    if (ds[i].w <= w_con) thu(i + 1, w_con - ds[i].w, gia_tri + ds[i].v);
    thu(i + 1, w_con, gia_tri);
}

int quy_hoach_dong(int W) {
    vector<int> f(W + 1, 0);
    for (auto& d : ds)
        for (int j = W; j >= d.w; j--) f[j] = max(f[j], f[j - d.w] + d.v);
    return f[W];
}

int main() {
    const int W = 26;
    stable_sort(ds.begin(), ds.end(), [](const DoVat& a, const DoVat& b) { return a.v * b.w > b.v * a.w; });
    thu(0, W, 0);
    cout << tot_nhat << " " << so_nut << " " << quy_hoach_dong(W) << "\n";
}
