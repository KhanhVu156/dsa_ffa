#include <functional>
#include <iostream>
#include <map>
#include <vector>
using namespace std;

struct CSP {
    int so_bien;
    vector<vector<int>> mien, lang_gieng;
    function<bool(int, int, int, int)> hop_le;
    map<int, int> gan;
    int so_nut = 0, so_loi_giai = 0;

    bool nhat_quan(int x, int a) {
        for (int y : lang_gieng[x])
            if (gan.count(y) && !hop_le(x, a, y, gan[y])) return false;
        return true;
    }

    void thu() {
        so_nut++;
        int x = 0;
        while (x < so_bien && gan.count(x)) x++;
        if (x == so_bien) {
            so_loi_giai++;
            return;
        }
        for (int a : mien[x])
            if (nhat_quan(x, a)) {
                gan[x] = a;
                thu();
                gan.erase(x);
            }
    }
};

int main() {
    const int n = 8;
    CSP csp;
    csp.so_bien = n;
    csp.mien.resize(n);
    csp.lang_gieng.resize(n);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            csp.mien[i].push_back(j);
            if (i != j) csp.lang_gieng[i].push_back(j);
        }
    csp.hop_le = [](int x, int a, int y, int b) { return a != b && abs(x - y) != abs(a - b); };
    csp.thu();
    cout << csp.so_loi_giai << " " << csp.so_nut << "\n";
}
