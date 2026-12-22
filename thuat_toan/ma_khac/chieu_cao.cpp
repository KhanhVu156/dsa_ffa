#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct Nut {
    int gt, trai = -1, phai = -1, h = 1;
};

int chieu_cao_bst(const vector<int>& day) {
    vector<Nut> cay = {{day[0]}};
    int cao = 1;
    for (int x : day) {
        int u = 0, sau = 1;
        while (cay[u].gt != x) {
            sau++;
            int v = x < cay[u].gt ? cay[u].trai : cay[u].phai;
            if (v == -1) {
                v = cay.size();
                (x < cay[u].gt ? cay[u].trai : cay[u].phai) = v;
                cay.push_back({x});
            }
            u = v;
        }
        cao = max(cao, sau);
    }
    return cao;
}

struct CayAVL {
    vector<Nut> t;
    int goc = -1;

    int h(int u) const { return u == -1 ? 0 : t[u].h; }
    void cap_nhat(int u) { t[u].h = 1 + max(h(t[u].trai), h(t[u].phai)); }

    int quay_trai(int x) {
        int y = t[x].phai;
        t[x].phai = t[y].trai;
        t[y].trai = x;
        cap_nhat(x);
        cap_nhat(y);
        return y;
    }

    int chen_cuoi(int u, int gt) {
        if (u == -1) {
            t.push_back({gt});
            return t.size() - 1;
        }
        int v = chen_cuoi(t[u].phai, gt);
        t[u].phai = v;
        cap_nhat(u);
        return h(t[u].phai) - h(t[u].trai) > 1 ? quay_trai(u) : u;
    }
};

int main() {
    vector<int> day;
    for (int i = 1, x = 1; i <= 10006; i++) day.push_back(x = x * 5 % 10007);
    cout << chieu_cao_bst(day) << "\n";

    CayAVL avl;
    for (int i = 1; i <= 10000; i++) avl.goc = avl.chen_cuoi(avl.goc, i);
    cout << avl.h(avl.goc) << "\n";
}
