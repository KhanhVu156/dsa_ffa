#include <iostream>
#include <string>
#include <vector>
using namespace std;

string xau_con_chung_dai_nhat(const string& a, const string& b) {
    size_t best = 0, ket = 0;
    vector<size_t> truoc(b.size() + 1, 0);
    for (size_t i = 1; i <= a.size(); i++) {
        vector<size_t> moi(b.size() + 1, 0);
        for (size_t j = 1; j <= b.size(); j++)
            if (a[i - 1] == b[j - 1]) {
                moi[j] = truoc[j - 1] + 1;
                if (moi[j] > best) best = moi[j], ket = i;
            }
        truoc = moi;
    }
    return a.substr(ket - best, best);
}

int main() {
    string x = xau_con_chung_dai_nhat("GeeksforGeeks", "GeeksQuiz");
    cout << x.size() << " " << x << "\n";
}
