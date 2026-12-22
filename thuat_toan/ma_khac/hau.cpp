#include <iostream>
#include <vector>
using namespace std;

const int n = 8;
int x[n];
bool cot[n], cheo1[2 * n], cheo2[2 * n];
int so_nut = 0;
vector<vector<int>> loi_giai;

void dat(int i) {
    so_nut++;
    if (i == n) {
        loi_giai.push_back(vector<int>(x, x + n));
        return;
    }
    for (int j = 0; j < n; j++)
        if (!cot[j] && !cheo1[i + j] && !cheo2[i - j + n]) {
            x[i] = j;
            cot[j] = cheo1[i + j] = cheo2[i - j + n] = true;
            dat(i + 1);
            cot[j] = cheo1[i + j] = cheo2[i - j + n] = false;
        }
}

int main() {
    dat(0);
    cout << loi_giai.size() << " " << so_nut << "\n";
    for (int j : loi_giai[0]) cout << j + 1 << " ";
    cout << "\n";
}
