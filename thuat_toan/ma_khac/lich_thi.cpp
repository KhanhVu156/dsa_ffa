#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;

vector<string> mon;
map<string, set<string>> xung_dot;
map<string, int> ca;

bool xep(size_t i, int so_ca) {
    if (i == mon.size()) return true;
    for (int c = 1; c <= so_ca; c++) {
        bool duoc = true;
        for (auto& m : xung_dot[mon[i]])
            if (ca[m] == c) duoc = false;
        if (!duoc) continue;
        ca[mon[i]] = c;
        if (xep(i + 1, so_ca)) return true;
        ca[mon[i]] = 0;
    }
    return false;
}

int main() {
    map<string, vector<string>> dang_ky = {{"An", {"Toán", "Lý"}},
                                           {"Bình", {"Lý", "Hoá"}},
                                           {"Chi", {"Toán", "Hoá"}},
                                           {"Dũng", {"Văn", "Sử"}},
                                           {"Em", {"Sử", "Toán"}}};
    for (auto& [sv, ds] : dang_ky)
        for (auto& a : ds)
            for (auto& b : ds)
                if (a != b) xung_dot[a].insert(b);
    for (auto& [m, _] : xung_dot) mon.push_back(m);

    int so_ca = 1;
    while (!xep(0, so_ca)) so_ca++;
    cout << so_ca << "\n";
}
