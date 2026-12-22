#include <cstdlib>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

vector<pair<int, int>> bresenham(int x0, int y0, int x1, int y1) {
    int dx = abs(x1 - x0), dy = -abs(y1 - y0);
    int sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
    int err = dx + dy;
    vector<pair<int, int>> diem;
    while (true) {
        diem.push_back({x0, y0});
        if (x0 == x1 && y0 == y1) return diem;
        int e2 = 2 * err;
        if (e2 >= dy) {
            err += dy;
            x0 += sx;
        }
        if (e2 <= dx) {
            err += dx;
            y0 += sy;
        }
    }
}

int main() {
    for (auto [x, y] : bresenham(1, 1, 14, 6)) cout << x << " " << y << "\n";
}
