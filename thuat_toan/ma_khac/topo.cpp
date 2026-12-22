#include <algorithm>
#include <functional>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

using DoThi = vector<vector<int>>;

vector<int> sap_xep_topo_kahn(const DoThi& ke) {
    vector<int> bac_vao(ke.size(), 0), thu_tu;
    for (auto& ds : ke)
        for (int v : ds) bac_vao[v]++;
    priority_queue<int, vector<int>, greater<>> pq;
    for (int u = 0; u < (int)ke.size(); u++)
        if (bac_vao[u] == 0) pq.push(u);
    while (!pq.empty()) {
        int u = pq.top();
        pq.pop();
        thu_tu.push_back(u);
        for (int v : ke[u])
            if (--bac_vao[v] == 0) pq.push(v);
    }
    return thu_tu;
}

struct Tarjan {
    const DoThi& ke;
    vector<int> chi_so, low, st;
    vector<bool> tren_st;
    int dem = 0, so_thanh_phan = 0;

    explicit Tarjan(const DoThi& ke) : ke(ke), chi_so(ke.size(), -1), low(ke.size()), tren_st(ke.size()) {
        for (int u = 0; u < (int)ke.size(); u++)
            if (chi_so[u] == -1) di(u);
    }

    void di(int u) {
        chi_so[u] = low[u] = dem++;
        st.push_back(u);
        tren_st[u] = true;
        for (int v : ke[u]) {
            if (chi_so[v] == -1) {
                di(v);
                low[u] = min(low[u], low[v]);
            } else if (tren_st[v]) {
                low[u] = min(low[u], chi_so[v]);
            }
        }
        if (low[u] != chi_so[u]) return;
        so_thanh_phan++;
        int x;
        do {
            x = st.back();
            st.pop_back();
            tren_st[x] = false;
        } while (x != u);
    }
};

int main() {
    DoThi ke = {{}, {}, {3}, {1}, {0, 1}, {0, 2}};
    for (int u : sap_xep_topo_kahn(ke)) cout << u << " ";
    cout << "\n" << Tarjan(ke).so_thanh_phan << "\n";
}
