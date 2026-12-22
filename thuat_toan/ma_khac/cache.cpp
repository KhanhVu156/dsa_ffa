#include <algorithm>
#include <climits>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

int mo_phong_cache(const string& yeu_cau, int k, const string& chien_luoc, const string& ban_dau) {
    string o = ban_dau;
    map<char, int> vao, dung, dem;
    for (int i = 0; i < (int)o.size(); i++) {
        vao[o[i]] = dung[o[i]] = i - (int)o.size();
        dem[o[i]] = 1;
    }
    int truot = 0;
    for (int t = 0; t < (int)yeu_cau.size(); t++) {
        char x = yeu_cau[t];
        dem[x]++;
        if (o.find(x) != string::npos) {
            dung[x] = t;
            continue;
        }
        truot++;
        if ((int)o.size() == k && chien_luoc == "FWF") o.clear();
        if ((int)o.size() < k) {
            o += x;
        } else {
            auto diem = [&](char p) {
                if (chien_luoc == "FIFO") return vao[p];
                if (chien_luoc == "LIFO") return -vao[p];
                if (chien_luoc == "LRU") return dung[p];
                if (chien_luoc == "LFU") return dem[p];
                size_t ke = yeu_cau.find(p, t + 1);
                return ke == string::npos ? INT_MIN : -(int)ke;
            };
            *min_element(o.begin(), o.end(), [&](char a, char b) { return diem(a) < diem(b); }) = x;
        }
        vao[x] = dung[x] = t;
    }
    return truot;
}

int main() {
    for (string c : {"FIFO", "LIFO", "LRU", "LFU", "LFD", "FWF"})
        cout << c << " " << mo_phong_cache("aadebbacfdeafbec", 3, c, "abc") << "\n";
}
