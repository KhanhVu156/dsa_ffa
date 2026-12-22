#include <cstdlib>
#include <functional>
#include <iostream>
#include <queue>
#include <string>
#include <tuple>
#include <vector>
using namespace std;

const vector<string> ban_do = {"####################", "#..................#", "#..................#",
                               "#........#.........#", "#.S......#......G..#", "#........#.........#",
                               "#..................#", "#..................#", "####################"};

void a_sao(int si, int sj, int gi, int gj, bool dung_h) {
    auto h = [&](int i, int j) { return dung_h ? abs(i - gi) + abs(j - gj) : 0; };
    int H = ban_do.size(), W = ban_do[0].size(), so_o = 0;
    vector<vector<int>> g(H, vector<int>(W, 1e9));
    vector<vector<bool>> da_xet(H, vector<bool>(W, false));
    priority_queue<tuple<int, int, int, int>, vector<tuple<int, int, int, int>>, greater<>> pq;
    g[si][sj] = 0;
    pq.push({h(si, sj), 0, si, sj});
    while (!pq.empty()) {
        auto [f, gu, i, j] = pq.top();
        pq.pop();
        if (da_xet[i][j]) continue;
        da_xet[i][j] = true;
        so_o++;
        if (i == gi && j == gj) {
            cout << gu << " " << so_o << "\n";
            return;
        }
        const int di[] = {0, 1, 0, -1}, dj[] = {1, 0, -1, 0};
        for (int k = 0; k < 4; k++) {
            int x = i + di[k], y = j + dj[k];
            if (ban_do[x][y] != '#' && gu + 1 < g[x][y]) {
                g[x][y] = gu + 1;
                pq.push({g[x][y] + h(x, y), g[x][y], x, y});
            }
        }
    }
}

int main() {
    a_sao(4, 2, 4, 16, true);
    a_sao(4, 2, 4, 16, false);
}
