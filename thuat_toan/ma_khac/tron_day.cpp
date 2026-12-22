#include <iostream>
#include <vector>
using namespace std;

vector<int> tron_hai_day(const vector<int>& a, const vector<int>& b) {
    vector<int> c;
    size_t i = 0, j = 0;
    while (i < a.size() && j < b.size())
        c.push_back(a[i] <= b[j] ? a[i++] : b[j++]);
    while (i < a.size()) c.push_back(a[i++]);
    while (j < b.size()) c.push_back(b[j++]);
    return c;
}

int main() {
    for (int v : tron_hai_day({1, 4, 9, 12}, {2, 3, 10, 15, 20})) cout << v << " ";
    cout << "\n";
}
