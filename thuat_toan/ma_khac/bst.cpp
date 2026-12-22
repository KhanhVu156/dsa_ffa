#include <iostream>
#include <memory>
#include <utility>
#include <vector>
using namespace std;

struct Nut {
    int gt;
    unique_ptr<Nut> trai, phai;
    explicit Nut(int gt) : gt(gt) {}
};
using Cay = unique_ptr<Nut>;

void chen(Cay& g, int gt) {
    if (!g)
        g = make_unique<Nut>(gt);
    else if (gt < g->gt)
        chen(g->trai, gt);
    else if (gt > g->gt)
        chen(g->phai, gt);
}

bool tim(const Nut* g, int gt) {
    while (g && g->gt != gt) g = (gt < g->gt ? g->trai : g->phai).get();
    return g != nullptr;
}

void xoa(Cay& g, int gt) {
    if (!g) return;
    if (gt < g->gt) {
        xoa(g->trai, gt);
    } else if (gt > g->gt) {
        xoa(g->phai, gt);
    } else if (!g->trai || !g->phai) {
        Cay con = std::move(g->trai ? g->trai : g->phai);
        g = std::move(con);
    } else {
        Nut* ke_vi = g->phai.get();
        while (ke_vi->trai) ke_vi = ke_vi->trai.get();
        g->gt = ke_vi->gt;
        xoa(g->phai, ke_vi->gt);
    }
}

void duyet_giua(const Cay& g) {
    if (!g) return;
    duyet_giua(g->trai);
    cout << g->gt << " ";
    duyet_giua(g->phai);
}

void duyet_truoc(const Cay& g) {
    if (!g) return;
    cout << g->gt << " ";
    duyet_truoc(g->trai);
    duyet_truoc(g->phai);
}

int main() {
    Cay g;
    for (int x : {50, 30, 70, 20, 40, 60, 80}) chen(g, x);
    cout << tim(g.get(), 40) << "\n";
    duyet_giua(g);
    cout << "\n";
    for (int x : {20, 30, 70}) xoa(g, x);
    duyet_giua(g);
    cout << "\n";
    duyet_truoc(g);
    cout << "\n";
}
