#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int bam_xau(const string& s, int m) {
    int h = 0;
    for (unsigned char c : s) h = (h * 31 + c) % m;
    return h;
}

int main() {
    const vector<int> khoa = {54, 26, 93, 17, 77, 31, 44, 55, 20, 65};
    const int m = 11;

    vector<vector<int>> chuoi(m);
    int va_cham = 0;
    for (int k : khoa) {
        auto& o = chuoi[k % m];
        if (find(o.begin(), o.end(), k) != o.end()) continue;
        va_cham += !o.empty();
        o.push_back(k);
    }
    for (auto& o : chuoi) {
        for (int k : o) cout << k << " ";
        cout << "\n";
    }
    cout << va_cham << "\n";

    vector<int> bang(m, -1);
    va_cham = 0;
    for (int k : khoa) {
        int i = k % m;
        while (bang[i] != -1 && bang[i] != k) {
            va_cham++;
            i = (i + 1) % m;
        }
        bang[i] = k;
    }
    for (int k : bang) cout << k << " ";
    cout << "\n" << va_cham << "\n" << bam_xau("hello", 101) << "\n";
}
