#include <iostream>
#include <stack>
#include <string>
using namespace std;

class SoanThao {
    u32string van_ban;
    stack<u32string> hoan_tac, lam_lai;

    void luu() {
        hoan_tac.push(van_ban);
        lam_lai = {};
    }

public:
    void go(const u32string& s) {
        luu();
        van_ban += s;
    }

    void xoa(size_t k) {
        luu();
        van_ban.resize(van_ban.size() - min(k, van_ban.size()));
    }

    void undo() {
        if (hoan_tac.empty()) return;
        lam_lai.push(van_ban);
        van_ban = hoan_tac.top();
        hoan_tac.pop();
    }

    void redo() {
        if (lam_lai.empty()) return;
        hoan_tac.push(van_ban);
        van_ban = lam_lai.top();
        lam_lai.pop();
    }

    void in() const {
        for (char32_t c : van_ban) {
            if (c < 0x80)
                cout << (char)c;
            else if (c < 0x800)
                cout << (char)(0xC0 | c >> 6) << (char)(0x80 | (c & 0x3F));
            else
                cout << (char)(0xE0 | c >> 12) << (char)(0x80 | (c >> 6 & 0x3F)) << (char)(0x80 | (c & 0x3F));
        }
        cout << "\n";
    }
};

int main() {
    SoanThao s;
    s.go(U"xin");
    s.in();
    s.go(U" chào");
    s.in();
    s.undo();
    s.in();
    s.redo();
    s.in();
    s.xoa(3);
    s.in();
    s.undo();
    s.in();
}
