#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<int> lis_n2(const vector<int>& a) {
    int n = a.size();
    vector<int> f(n, 1), tu(n, -1);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++)
            if (a[j] < a[i] && f[j] + 1 > f[i]) {
                f[i] = f[j] + 1;
                tu[i] = j;
            }
    int k = max_element(f.begin(), f.end()) - f.begin();
    vector<int> day;
    for (; k != -1; k = tu[k]) day.push_back(a[k]);
    reverse(day.begin(), day.end());
    return day;
}

int lis_nlogn(const vector<int>& a) {
    vector<int> duoi;
    for (int v : a) {
        auto it = lower_bound(duoi.begin(), duoi.end(), v);
        if (it == duoi.end())
            duoi.push_back(v);
        else
            *it = v;
    }
    return duoi.size();
}

int main() {
    vector<int> a = {3, 10, 2, 1, 20, 4, 6, 21, 8};
    vector<int> day = lis_n2(a);
    cout << day.size() << "\n";
    for (int v : day) cout << v << " ";
    cout << "\n" << lis_nlogn(a) << "\n";
}
