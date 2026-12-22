#include <iostream>
using namespace std;

struct Nut {
    int so;
    Nut* tiep;
};

int josephus(int n, int k) {
    Nut* dau = new Nut{1, nullptr};
    Nut* p = dau;
    for (int i = 2; i <= n; i++) p = p->tiep = new Nut{i, nullptr};
    p->tiep = dau;
    while (p->tiep != p) {
        for (int i = 1; i < k; i++) p = p->tiep;
        Nut* bi_loai = p->tiep;
        cout << bi_loai->so << " ";
        p->tiep = bi_loai->tiep;
        delete bi_loai;
    }
    int con_lai = p->so;
    delete p;
    return con_lai;
}

int main() {
    int con_lai = josephus(7, 3);
    cout << "\n" << con_lai << "\n";
}
