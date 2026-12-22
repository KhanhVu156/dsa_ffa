#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>
using namespace std;

struct CoCaro {
    int k;
    vector<vector<int>> hang;
    long long so_nut = 0;

    explicit CoCaro(int k) : k(k) {
        vector<int> cheo, cheo_phu;
        for (int r = 0; r < k; r++) {
            vector<int> ngang, doc;
            for (int c = 0; c < k; c++) {
                ngang.push_back(r * k + c);
                doc.push_back(c * k + r);
            }
            hang.push_back(ngang);
            hang.push_back(doc);
            cheo.push_back(r * k + r);
            cheo_phu.push_back(r * k + k - 1 - r);
        }
        hang.push_back(cheo);
        hang.push_back(cheo_phu);
    }

    bool toan(const string& b, const vector<int>& h, char p) const {
        return all_of(h.begin(), h.end(), [&](int i) { return b[i] == p; });
    }
    bool vang(const string& b, const vector<int>& h, char p) const {
        return none_of(h.begin(), h.end(), [&](int i) { return b[i] == p; });
    }

    bool dung(const string& b, int sau, double& diem) const {
        for (auto& h : hang)
            for (char p : {'X', 'O'})
                if (toan(b, h, p)) {
                    diem = p == 'X' ? 1 : -1;
                    return true;
                }
        diem = 0;
        if (b.find(' ') == string::npos) return true;
        if (sau > 0) return false;
        for (auto& h : hang) diem += (int)vang(b, h, 'O') - (int)vang(b, h, 'X');
        diem /= hang.size() + 1;
        return true;
    }

    double alpha_beta(string& b, bool la_X, int sau, bool cat, double alpha = -2, double beta = 2) {
        so_nut++;
        double diem;
        if (dung(b, sau, diem)) return diem;
        double tot = la_X ? -2 : 2;
        for (char& o : b) {
            if (o != ' ') continue;
            o = la_X ? 'X' : 'O';
            double v = alpha_beta(b, !la_X, sau - 1, cat, alpha, beta);
            o = ' ';
            if (la_X)
                alpha = max(alpha, tot = max(tot, v));
            else
                beta = min(beta, tot = min(tot, v));
            if (cat && beta <= alpha) break;
        }
        return tot;
    }
};

int main() {
    for (bool cat : {false, true}) {
        CoCaro g(4);
        string b(16, ' ');
        double v = g.alpha_beta(b, true, 3, cat);
        printf("%.4f %lld\n", v, g.so_nut);
    }
}
