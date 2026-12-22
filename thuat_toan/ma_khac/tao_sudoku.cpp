#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <random>
using namespace std;

using Bang = array<array<int, 9>, 9>;
mt19937 rng(2024);

bool hop_le(const Bang& b, int r, int c, int v) {
    for (int i = 0; i < 9; i++)
        if (b[r][i] == v || b[i][c] == v || b[r / 3 * 3 + i / 3][c / 3 * 3 + i % 3] == v) return false;
    return true;
}

int dem_nghiem(Bang& b, int toi_da, bool ngau_nhien, bool giu_lai) {
    int o = 0;
    while (o < 81 && b[o / 9][o % 9] != 0) o++;
    if (o == 81) return 1;
    array<int, 9> gia_tri;
    iota(gia_tri.begin(), gia_tri.end(), 1);
    if (ngau_nhien) shuffle(gia_tri.begin(), gia_tri.end(), rng);
    int dem = 0;
    for (int v : gia_tri) {
        if (!hop_le(b, o / 9, o % 9, v)) continue;
        b[o / 9][o % 9] = v;
        dem += dem_nghiem(b, toi_da - dem, ngau_nhien, giu_lai);
        if (dem >= toi_da && giu_lai) return dem;
        b[o / 9][o % 9] = 0;
        if (dem >= toi_da) return dem;
    }
    return dem;
}

int main() {
    Bang b{};
    dem_nghiem(b, 1, true, true);

    array<int, 81> thu_tu;
    iota(thu_tu.begin(), thu_tu.end(), 0);
    shuffle(thu_tu.begin(), thu_tu.end(), rng);
    int da_xoa = 0;
    for (int o : thu_tu) {
        if (da_xoa == 40) break;
        int giu = b[o / 9][o % 9];
        b[o / 9][o % 9] = 0;
        if (dem_nghiem(b, 2, false, false) == 1)
            da_xoa++;
        else
            b[o / 9][o % 9] = giu;
    }
    cout << da_xoa << " " << dem_nghiem(b, 2, false, false) << "\n";
}
