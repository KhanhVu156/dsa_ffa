#include <algorithm>
#include <cctype>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

string chuan(const string& s) {
    string kq;
    for (unsigned char c : s)
        if (!isspace(c)) kq += tolower(c);
    sort(kq.begin(), kq.end());
    return kq;
}

bool la_dao_chu(const string& a, const string& b) { return chuan(a) == chuan(b); }

vector<vector<string>> nhom_dao_chu(const vector<string>& tu) {
    unordered_map<string, size_t> vi_tri;
    vector<vector<string>> nhom;
    for (auto& w : tu) {
        auto [it, moi] = vi_tri.try_emplace(chuan(w), nhom.size());
        if (moi) nhom.emplace_back();
        nhom[it->second].push_back(w);
    }
    return nhom;
}

int main() {
    cout << la_dao_chu("Listen", "Silent") << "\n";
    for (auto& nhom : nhom_dao_chu({"eat", "tea", "tan", "ate", "nat", "bat"})) {
        for (auto& w : nhom) cout << w << " ";
        cout << "\n";
    }
}
