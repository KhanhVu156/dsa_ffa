#include <cstdlib>
#include <functional>
#include <iostream>
#include <queue>
#include <string>
#include <tuple>
#include <utility>
#include <vector>
using namespace std;

const int N = 40;

vector<string> sinh_ban_do() {
    vector<string> b(N, string(N, '.'));
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            if ((i * 7 + j * 13 + i * j) % 11 < 3) b[i][j] = '#';
    b[0][0] = b[N - 1][N - 1] = '.';
    return b;
}

pair<int, int> tim_duong(const vector<string>& b, bool dung_h) {
    auto h = [&](int i, int j) { return dung_h ? abs(i - N + 1) + abs(j - N + 1) : 0; };
    vector<vector<int>> g(N, vector<int>(N, 1e9));
    vector<vector<bool>> da_xet(N, vector<bool>(N, false));
    priority_queue<tuple<int, int, int, int>, vector<tuple<int, int, int, int>>, greater<>> pq;
    g[0][0] = 0;
    pq.push({h(0, 0), 0, 0, 0});
    int so_o = 0;
    while (!pq.empty()) {
        auto [f, gu, i, j] = pq.top();
        pq.pop();
        if (da_xet[i][j]) continue;
        da_xet[i][j] = true;
        so_o++;
        if (i == N - 1 && j == N - 1) return {gu, so_o};
        const int di[] = {0, 1, 0, -1}, dj[] = {1, 0, -1, 0};
        for (int k = 0; k < 4; k++) {
            int x = i + di[k], y = j + dj[k];
            if (x < 0 || x >= N || y < 0 || y >= N || b[x][y] == '#' || gu + 1 >= g[x][y]) continue;
            g[x][y] = gu + 1;
            pq.push({g[x][y] + h(x, y), g[x][y], x, y});
        }
    }
    return {-1, so_o};
}

int main() {
    vector<string> b = sinh_ban_do();
    auto [do_dai, o_a_sao] = tim_duong(b, true);
    int o_dijkstra = tim_duong(b, false).second;
    cout << do_dai << " " << (o_a_sao < o_dijkstra) << "\n";
}
