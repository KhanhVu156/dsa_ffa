#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<string> b = {"530070000", "600195000", "098000060", "800060003", "400803001",
                    "700020006", "060000280", "000419005", "000080079"};
int so_loi_goi = 0;

bool hop_le(int r, int c, char v) {
    for (int i = 0; i < 9; i++)
        if (b[r][i] == v || b[i][c] == v || b[r / 3 * 3 + i / 3][c / 3 * 3 + i % 3] == v) return false;
    return true;
}

bool giai() {
    so_loi_goi++;
    for (int r = 0; r < 9; r++)
        for (int c = 0; c < 9; c++) {
            if (b[r][c] != '0') continue;
            for (char v = '1'; v <= '9'; v++)
                if (hop_le(r, c, v)) {
                    b[r][c] = v;
                    if (giai()) return true;
                    b[r][c] = '0';
                }
            return false;
        }
    return true;
}

int main() {
    giai();
    cout << so_loi_goi << "\n";
    for (auto& hang : b) {
        for (char v : hang) cout << v << " ";
        cout << "\n";
    }
}
