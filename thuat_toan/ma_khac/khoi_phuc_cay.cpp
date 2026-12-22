#include <climits>
#include <iostream>
#include <memory>
#include <queue>
#include <unordered_map>
#include <vector>
using namespace std;

struct Nut {
    int gt;
    unique_ptr<Nut> trai, phai;
};
using Cay = unique_ptr<Nut>;

Cay khoi_phuc(const vector<int>& truoc, const vector<int>& giua) {
    unordered_map<int, int> vi_tri;
    for (int i = 0; i < (int)giua.size(); i++) vi_tri[giua[i]] = i;
    size_t tiep = 0;
    auto xay = [&](auto&& tu_goi, int lo, int hi) -> Cay {
        if (lo > hi) return nullptr;
        int v = truoc[tiep++], k = vi_tri[v];
        auto g = make_unique<Nut>();
        g->gt = v;
        g->trai = tu_goi(tu_goi, lo, k - 1);
        g->phai = tu_goi(tu_goi, k + 1, hi);
        return g;
    };
    return xay(xay, 0, giua.size() - 1);
}

void duyet_sau(const Nut* g) {
    if (!g) return;
    duyet_sau(g->trai.get());
    duyet_sau(g->phai.get());
    cout << g->gt << " ";
}

void duyet_theo_muc(const Nut* g) {
    queue<const Nut*> q;
    if (g) q.push(g);
    while (!q.empty()) {
        const Nut* u = q.front();
        q.pop();
        cout << u->gt << " ";
        if (u->trai) q.push(u->trai.get());
        if (u->phai) q.push(u->phai.get());
    }
}

bool la_bst(const Nut* g, long long lo = LLONG_MIN, long long hi = LLONG_MAX) {
    if (!g) return true;
    return lo < g->gt && g->gt < hi && la_bst(g->trai.get(), lo, g->gt) && la_bst(g->phai.get(), g->gt, hi);
}

const Nut* lca(const Nut* g, int a, int b) {
    if (!g || g->gt == a || g->gt == b) return g;
    const Nut* t = lca(g->trai.get(), a, b);
    const Nut* p = lca(g->phai.get(), a, b);
    return t && p ? g : t ? t : p;
}

int main() {
    Cay g = khoi_phuc({50, 30, 20, 40, 70, 60, 80}, {20, 30, 40, 50, 60, 70, 80});
    duyet_sau(g.get());
    cout << "\n";
    duyet_theo_muc(g.get());
    cout << "\n" << la_bst(g.get()) << " " << lca(g.get(), 20, 40)->gt << "\n";
}
