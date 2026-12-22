#include <iostream>
#include <string>
using namespace std;

void thu(string& x, int mo, int dong, int m) {
    if (mo == m && dong == m) {
        cout << x << "\n";
        return;
    }
    if (mo < m) {
        x.push_back('(');
        thu(x, mo + 1, dong, m);
        x.pop_back();
    }
    if (dong < mo) {
        x.push_back(')');
        thu(x, mo, dong + 1, m);
        x.pop_back();
    }
}

int main() {
    string x;
    thu(x, 0, 0, 3);
}
