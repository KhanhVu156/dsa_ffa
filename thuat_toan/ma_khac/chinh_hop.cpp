#include <iostream>
#include <vector>
using namespace std;

const int n = 3, k = 2;
vector<int> x(k + 1);
vector<bool> used(n + 1, false);

long long so_chinh_hop() {
    long long kq = 1;
    for (int i = 0; i < k; i++) kq *= n - i;
    return kq;
}

void thu(int i) {
    if (i > k) {
        for (int j = 1; j <= k; j++) cout << x[j] << " ";
        cout << "\n";
        return;
    }
    for (int v = 1; v <= n; v++)
        if (!used[v]) {
            x[i] = v;
            used[v] = true;
            thu(i + 1);
            used[v] = false;
        }
}

int main() {
    cout << so_chinh_hop() << "\n";
    thu(1);
}
