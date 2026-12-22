#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

const int HANG[8][3] = {{0, 1, 2}, {3, 4, 5}, {6, 7, 8}, {0, 3, 6}, {1, 4, 7}, {2, 5, 8}, {0, 4, 8}, {2, 4, 6}};
long long so_nut = 0;

bool ket_thuc(const string& b, int& diem) {
    for (auto& h : HANG)
        if (b[h[0]] != ' ' && b[h[0]] == b[h[1]] && b[h[1]] == b[h[2]]) {
            diem = b[h[0]] == 'X' ? 1 : -1;
            return true;
        }
    diem = 0;
    return b.find(' ') == string::npos;
}

int minimax(string& b, bool la_X) {
    so_nut++;
    int diem;
    if (ket_thuc(b, diem)) return diem;
    int tot = la_X ? -2 : 2;
    for (int i = 0; i < 9; i++) {
        if (b[i] != ' ') continue;
        b[i] = la_X ? 'X' : 'O';
        int v = minimax(b, !la_X);
        b[i] = ' ';
        tot = la_X ? max(tot, v) : min(tot, v);
    }
    return tot;
}

int alpha_beta(string& b, bool la_X, int alpha, int beta, const vector<int>& thu_tu) {
    so_nut++;
    int diem;
    if (ket_thuc(b, diem)) return diem;
    int tot = la_X ? -2 : 2;
    for (int i : thu_tu) {
        if (b[i] != ' ') continue;
        b[i] = la_X ? 'X' : 'O';
        int v = alpha_beta(b, !la_X, alpha, beta, thu_tu);
        b[i] = ' ';
        if (la_X)
            alpha = max(alpha, tot = max(tot, v));
        else
            beta = min(beta, tot = min(tot, v));
        if (beta <= alpha) break;
    }
    return tot;
}

int main() {
    string b(9, ' ');
    int v = minimax(b, true);
    cout << v << " " << so_nut << "\n";
    vector<vector<int>> cac_thu_tu = {{0, 1, 2, 3, 4, 5, 6, 7, 8}, {4, 0, 2, 6, 8, 1, 3, 5, 7}};
    for (auto& thu_tu : cac_thu_tu) {
        so_nut = 0;
        v = alpha_beta(b, true, -2, 2, thu_tu);
        cout << v << " " << so_nut << "\n";
    }
}
