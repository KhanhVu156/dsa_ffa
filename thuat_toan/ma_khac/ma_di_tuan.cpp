#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>
using namespace std;

const int n = 6;
const int dr[] = {2, 1, -1, -2, -2, -1, 1, 2}, dc[] = {1, 2, 2, 1, -1, -2, -2, -1};
int ban[n][n], so_nut = 0;

bool trong(int r, int c) {
    return 0 <= r && r < n && 0 <= c && c < n && ban[r][c] == 0;
}

int bac(int r, int c) {
    int d = 0;
    for (int i = 0; i < 8; i++) d += trong(r + dr[i], c + dc[i]);
    return d;
}

bool thu(int r, int c, int buoc) {
    so_nut++;
    ban[r][c] = buoc;
    if (buoc == n * n) return true;
    vector<pair<int, int>> ung_vien;
    for (int i = 0; i < 8; i++)
        if (trong(r + dr[i], c + dc[i])) ung_vien.push_back({r + dr[i], c + dc[i]});
    stable_sort(ung_vien.begin(), ung_vien.end(),
                [](auto a, auto b) { return bac(a.first, a.second) < bac(b.first, b.second); });
    for (auto [rr, cc] : ung_vien)
        if (thu(rr, cc, buoc + 1)) return true;
    ban[r][c] = 0;
    return false;
}

int main() {
    thu(0, 0, 1);
    printf("%d\n", so_nut);
    for (auto& hang : ban) {
        for (int v : hang) printf("%3d", v);
        printf("\n");
    }
}
