#include <iostream>
#include <string>
using namespace std;

bool ke_tiep(string& x) {
    int i = (int)x.size() - 1;
    while (i >= 0 && x[i] == '1') x[i--] = '0';
    if (i < 0) return false;
    x[i] = '1';
    return true;
}

int main() {
    string x(4, '0');
    do cout << x << "\n";
    while (ke_tiep(x));
}
