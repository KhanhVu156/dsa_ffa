#include <iostream>
using namespace std;

struct Nut {
    int gia_tri;
    Nut* tiep;
};

class DanhSachLienKet {
    Nut* dau = nullptr;

public:
    ~DanhSachLienKet() {
        while (dau) {
            Nut* p = dau;
            dau = dau->tiep;
            delete p;
        }
    }

    void them_dau(int x) { dau = new Nut{x, dau}; }

    void them_cuoi(int x) {
        Nut** p = &dau;
        while (*p) p = &(*p)->tiep;
        *p = new Nut{x, nullptr};
    }

    void chen_sau(int a, int x) {
        for (Nut* p = dau; p; p = p->tiep)
            if (p->gia_tri == a) {
                p->tiep = new Nut{x, p->tiep};
                return;
            }
    }

    void xoa(int x) {
        Nut** p = &dau;
        while (*p && (*p)->gia_tri != x) p = &(*p)->tiep;
        if (!*p) return;
        Nut* bo = *p;
        *p = bo->tiep;
        delete bo;
    }

    void dao() {
        Nut* truoc = nullptr;
        while (dau) {
            Nut* sau = dau->tiep;
            dau->tiep = truoc;
            truoc = dau;
            dau = sau;
        }
        dau = truoc;
    }

    void in() const {
        for (Nut* p = dau; p; p = p->tiep) cout << p->gia_tri << " ";
        cout << "\n";
    }
};

int main() {
    DanhSachLienKet ds;
    ds.them_cuoi(5);
    ds.in();
    ds.them_cuoi(9);
    ds.in();
    ds.them_dau(2);
    ds.in();
    ds.xoa(9);
    ds.in();
    ds.them_cuoi(7);
    ds.in();
    ds.chen_sau(2, 4);
    ds.in();
    ds.dao();
    ds.in();
}
