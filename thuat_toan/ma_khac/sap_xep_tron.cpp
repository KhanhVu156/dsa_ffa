#include <iostream>
#include <vector>
using namespace std;

int so_sanh = 0;
long long nghich_the = 0;

vector<int> sap_xep_tron(const vector<int>& a) {
    if (a.size() <= 1) return a;
    size_t giua = (a.size() + 1) / 2;
    vector<int> trai = sap_xep_tron(vector<int>(a.begin(), a.begin() + giua));
    vector<int> phai = sap_xep_tron(vector<int>(a.begin() + giua, a.end()));
    vector<int> kq;
    size_t i = 0, j = 0;
    while (i < trai.size() && j < phai.size()) {
        so_sanh++;
        if (trai[i] <= phai[j]) {
            kq.push_back(trai[i++]);
        } else {
            nghich_the += trai.size() - i;
            kq.push_back(phai[j++]);
        }
    }
    kq.insert(kq.end(), trai.begin() + i, trai.end());
    kq.insert(kq.end(), phai.begin() + j, phai.end());
    return kq;
}

int main() {
    for (int v : sap_xep_tron({38, 27, 43, 3, 9, 82, 10})) cout << v << " ";
    cout << "\n" << so_sanh << " " << nghich_the << "\n";
}
