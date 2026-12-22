#include <iostream>
#include <vector>
using namespace std;

vector<int> xoan_oc(const vector<vector<int>>& M) {
    vector<int> kq;
    if (M.empty()) return kq;
    int tren = 0, duoi = M.size() - 1, trai = 0, phai = M[0].size() - 1;
    while (tren <= duoi && trai <= phai) {
        for (int j = trai; j <= phai; j++) kq.push_back(M[tren][j]);
        for (int i = tren + 1; i <= duoi; i++) kq.push_back(M[i][phai]);
        if (tren < duoi)
            for (int j = phai - 1; j >= trai; j--) kq.push_back(M[duoi][j]);
        if (trai < phai)
            for (int i = duoi - 1; i > tren; i--) kq.push_back(M[i][trai]);
        tren++, duoi--, trai++, phai--;
    }
    return kq;
}

int main() {
    vector<vector<int>> M(4, vector<int>(5));
    int dem = 0;
    for (auto& hang : M)
        for (int& o : hang) o = ++dem;
    for (int x : xoan_oc(M)) cout << x << " ";
    cout << "\n";
}
