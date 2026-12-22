#include <iostream>
#include <optional>
#include <vector>
using namespace std;

class HangDoiVong {
    vector<int> a;
    int dau = 0, so = 0;

public:
    explicit HangDoiVong(int n) : a(n) {}

    bool them(int x) {
        if (so == (int)a.size()) return false;
        a[(dau + so) % a.size()] = x;
        so++;
        return true;
    }

    optional<int> lay() {
        if (so == 0) return nullopt;
        int x = a[dau];
        dau = (dau + 1) % a.size();
        so--;
        return x;
    }

    void in() const { cout << dau << " " << so << "\n"; }
};

int main() {
    HangDoiVong q(5);
    for (int x = 1; x <= 6; x++) {
        q.them(x);
        q.in();
    }
    q.lay();
    q.in();
    q.them(6);
    q.in();
}
