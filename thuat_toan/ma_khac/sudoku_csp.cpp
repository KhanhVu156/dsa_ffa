#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<string> b = {"530070000", "600195000", "098000060", "800060003", "400803001",
                    "700020006", "060000280", "000419005", "000080079"};
int mien[9][9];
int so_loi_goi = 0;

bool lien_quan(int r, int c, int i, int j) {
    return (r != i || c != j) && (r == i || c == j || (r / 3 == i / 3 && c / 3 == j / 3));
}

bool giai() {
    so_loi_goi++;
    int r = -1, c = -1, it_nhat = 10;
    for (int i = 0; i < 9; i++)
        for (int j = 0; j < 9; j++)
            if (b[i][j] == '0' && __builtin_popcount(mien[i][j]) < it_nhat) {
                it_nhat = __builtin_popcount(mien[i][j]);
                r = i;
                c = j;
            }
    if (r < 0) return true;

    for (int v = 1; v <= 9; v++) {
        if (!(mien[r][c] >> v & 1)) continue;
        b[r][c] = '0' + v;
        vector<int*> bi_loai;
        bool rong = false;
        for (int i = 0; i < 9; i++)
            for (int j = 0; j < 9; j++)
                if (b[i][j] == '0' && lien_quan(r, c, i, j) && (mien[i][j] >> v & 1)) {
                    mien[i][j] ^= 1 << v;
                    bi_loai.push_back(&mien[i][j]);
                    if (mien[i][j] == 0) rong = true;
                }
        if (!rong && giai()) return true;
        for (int* m : bi_loai) *m |= 1 << v;
        b[r][c] = '0';
    }
    return false;
}

int main() {
    for (int r = 0; r < 9; r++)
        for (int c = 0; c < 9; c++) {
            mien[r][c] = 0b1111111110;
            for (int i = 0; i < 9; i++)
                for (int j = 0; j < 9; j++)
                    if (b[i][j] != '0' && lien_quan(r, c, i, j)) mien[r][c] &= ~(1 << (b[i][j] - '0'));
        }
    giai();
    cout << so_loi_goi << "\n";
    for (auto& hang : b) {
        for (char v : hang) cout << v << " ";
        cout << "\n";
    }
}
