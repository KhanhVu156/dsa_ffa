#include <algorithm>
#include <cstdio>
#include <map>
#include <string>
#include <vector>
using namespace std;

const vector<string> NHAN = {"N", "V"};
const double pi[] = {0.7, 0.3};
const double A[2][2] = {{0.3, 0.7}, {0.6, 0.4}};
map<string, double> B[2] = {{{"tôi", 0.4}, {"ăn", 0.05}, {"cơm", 0.4}}, {{"tôi", 0.1}, {"ăn", 0.5}, {"cơm", 0.02}}};

int main() {
    vector<string> cau = {"tôi", "ăn", "cơm"};
    int L = cau.size();
    vector<vector<double>> f(L, vector<double>(2, 0));
    vector<vector<int>> tu(L, vector<int>(2, 0));
    for (int t = 0; t < 2; t++) f[0][t] = pi[t] * B[t][cau[0]];
    for (int i = 1; i < L; i++)
        for (int t = 0; t < 2; t++)
            for (int s = 0; s < 2; s++) {
                double p = f[i - 1][s] * A[s][t] * B[t][cau[i]];
                if (p > f[i][t]) {
                    f[i][t] = p;
                    tu[i][t] = s;
                }
            }

    int t = f[L - 1][0] >= f[L - 1][1] ? 0 : 1;
    double xac_suat = f[L - 1][t];
    vector<string> day;
    for (int i = L - 1; i >= 0; i--) {
        day.push_back(NHAN[t]);
        t = tu[i][t];
    }
    reverse(day.begin(), day.end());
    for (auto& n : day) printf("%s ", n.c_str());
    printf("%.5f\n", xac_suat);
}
