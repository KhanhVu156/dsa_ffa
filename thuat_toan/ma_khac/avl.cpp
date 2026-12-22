#include <algorithm>
#include <iostream>
#include <memory>
#include <utility>
using namespace std;

struct Nut {
    int gt, h = 1;
    unique_ptr<Nut> trai, phai;
    explicit Nut(int gt) : gt(gt) {}
};
using Cay = unique_ptr<Nut>;

int h(const Cay& g) { return g ? g->h : 0; }
int he_so(const Cay& g) { return g ? h(g->trai) - h(g->phai) : 0; }
void cap_nhat(Cay& g) { g->h = 1 + max(h(g->trai), h(g->phai)); }

void quay_trai(Cay& x) {
    Cay y = std::move(x->phai);
    x->phai = std::move(y->trai);
    cap_nhat(x);
    y->trai = std::move(x);
    x = std::move(y);
    cap_nhat(x);
}

void quay_phai(Cay& y) {
    Cay x = std::move(y->trai);
    y->trai = std::move(x->phai);
    cap_nhat(y);
    x->phai = std::move(y);
    y = std::move(x);
    cap_nhat(y);
}

void can_bang_lai(Cay& g) {
    cap_nhat(g);
    if (he_so(g) > 1) {
        if (he_so(g->trai) < 0) quay_trai(g->trai);
        quay_phai(g);
    } else if (he_so(g) < -1) {
        if (he_so(g->phai) > 0) quay_phai(g->phai);
        quay_trai(g);
    }
}

void chen(Cay& g, int gt) {
    if (!g) {
        g = make_unique<Nut>(gt);
        return;
    }
    if (gt == g->gt) return;
    chen(gt < g->gt ? g->trai : g->phai, gt);
    can_bang_lai(g);
}

void xoa(Cay& g, int gt) {
    if (!g) return;
    if (gt != g->gt) {
        xoa(gt < g->gt ? g->trai : g->phai, gt);
    } else if (!g->trai || !g->phai) {
        Cay con = std::move(g->trai ? g->trai : g->phai);
        g = std::move(con);
        return;
    } else {
        Nut* ke_vi = g->phai.get();
        while (ke_vi->trai) ke_vi = ke_vi->trai.get();
        g->gt = ke_vi->gt;
        xoa(g->phai, g->gt);
    }
    can_bang_lai(g);
}

void duyet_truoc(const Cay& g) {
    if (!g) return;
    cout << g->gt << " ";
    duyet_truoc(g->trai);
    duyet_truoc(g->phai);
}

int main() {
    Cay g;
    for (int x : {10, 20, 30, 40, 50, 25}) chen(g, x);
    duyet_truoc(g);
    cout << "\n" << h(g) << "\n";
    xoa(g, 10);
    duyet_truoc(g);
    cout << "\n";
}
