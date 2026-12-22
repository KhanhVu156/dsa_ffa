#include <iostream>
#include <vector>
using namespace std;

const int n = 10, s = 15;
vector<int> x;
vector<vector<int>> ket_qua;

void thu(int bat_dau, int tong) {
    if (tong == s) {
        ket_qua.push_back(x);
        return;
    }
    for (int v = bat_dau; v <= n && tong + v <= s; v++) {
        x.push_back(v);
        thu(v + 1, tong + v);
        x.pop_back();
    }
}

int main() {
    thu(1, 0);
    cout << ket_qua.size() << "\n";
    for (auto& t : ket_qua) {
        for (int v : t) cout << v << " ";
        cout << "\n";
    }
}
