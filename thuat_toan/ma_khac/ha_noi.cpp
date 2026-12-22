#include <iostream>
using namespace std;

void thap_ha_noi(int n, char a, char b, char c) {
    if (n == 0) return;
    thap_ha_noi(n - 1, a, c, b);
    cout << n << " " << a << " " << c << "\n";
    thap_ha_noi(n - 1, b, a, c);
}

int main() {
    thap_ha_noi(3, 'A', 'B', 'C');
}
