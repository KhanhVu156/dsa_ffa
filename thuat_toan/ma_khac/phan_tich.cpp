#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<int> x;

void thu(int con_lai, int toi_da) {
    if (con_lai == 0) {
        for (int v : x) cout << v << " ";
        cout << "\n";
        return;
    }
    for (int v = min(con_lai, toi_da); v >= 1; v--) {
        x.push_back(v);
        thu(con_lai - v, v);
        x.pop_back();
    }
}

int main() {
    thu(6, 6);
}
