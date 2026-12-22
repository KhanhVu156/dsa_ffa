#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> bang_lps(const string& p) {
    vector<int> lps(p.size(), 0);
    for (size_t i = 1, j = 0; i < p.size(); i++) {
        while (j > 0 && p[i] != p[j]) j = lps[j - 1];
        if (p[i] == p[j]) j++;
        lps[i] = j;
    }
    return lps;
}

vector<int> kmp(const string& t, const string& p, int& so_sanh) {
    vector<int> lps = bang_lps(p), kq;
    size_t j = 0;
    for (size_t i = 0; i < t.size(); i++) {
        while (true) {
            so_sanh++;
            if (t[i] == p[j]) {
                j++;
                break;
            }
            if (j == 0) break;
            j = lps[j - 1];
        }
        if (j == p.size()) {
            kq.push_back(i + 1 - j);
            j = lps[j - 1];
        }
    }
    return kq;
}

vector<int> ngay_tho(const string& t, const string& p, int& so_sanh) {
    vector<int> kq;
    for (size_t i = 0; i + p.size() <= t.size(); i++) {
        size_t j = 0;
        while (j < p.size() && (so_sanh++, t[i + j] == p[j])) j++;
        if (j == p.size()) kq.push_back(i);
    }
    return kq;
}

vector<int> rabin_karp(const string& t, const string& p, int& bao_gia) {
    const int CO_SO = 256, MOD = 101;
    int m = p.size(), n = t.size(), h = 1, hp = 0, ht = 0;
    for (int i = 1; i < m; i++) h = h * CO_SO % MOD;
    for (int i = 0; i < m; i++) {
        hp = (hp * CO_SO + p[i]) % MOD;
        ht = (ht * CO_SO + t[i]) % MOD;
    }
    vector<int> kq;
    for (int i = 0; i + m <= n; i++) {
        if (hp == ht) {
            if (t.compare(i, m, p) == 0)
                kq.push_back(i);
            else
                bao_gia++;
        }
        if (i + m < n) ht = (((ht - t[i] * h) % MOD + MOD) * CO_SO + t[i + m]) % MOD;
    }
    return kq;
}

int main() {
    const string t = "abcabdabcabcabdabcabdabd", p = "abcabd";
    for (auto ham : {kmp, ngay_tho, rabin_karp}) {
        int dem = 0;
        for (int vi_tri : ham(t, p, dem)) cout << vi_tri << " ";
        cout << dem << "\n";
    }
}
