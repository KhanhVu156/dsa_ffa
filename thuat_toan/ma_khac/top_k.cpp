#include <algorithm>
#include <functional>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int top_k_lua_chon(vector<int>& a, int k) {
    int so_sanh = 0;
    for (int i = 0; i < k; i++) {
        int m = i;
        for (int j = i + 1; j < (int)a.size(); j++) {
            so_sanh++;
            if (a[j] > a[m]) m = j;
        }
        swap(a[i], a[m]);
    }
    return so_sanh;
}

int main() {
    const int k = 5;
    vector<int> diem;
    for (int i = 1; i <= 1000; i++) diem.push_back(i * 7919 % 10007);

    vector<int> a = diem;
    int so_sanh = top_k_lua_chon(a, k);
    for (int i = 0; i < k; i++) cout << a[i] << " ";
    cout << so_sanh << "\n";

    sort(diem.begin(), diem.end(), greater<int>());
    for (int i = 0; i < k; i++) cout << diem[i] << " ";
    cout << "\n";
}
