#include <algorithm>
#include <cctype>
#include <iostream>
#include <stack>
#include <string>
using namespace std;

class MinStack {
    stack<int> a, nho_nhat;

public:
    void push(int x) {
        a.push(x);
        nho_nhat.push(nho_nhat.empty() ? x : min(x, nho_nhat.top()));
    }
    void pop() {
        a.pop();
        nho_nhat.pop();
    }
    int lay_min() const { return nho_nhat.top(); }
};

class HangDoiHaiNganXep {
    stack<int> vao, ra;

public:
    void them(int x) { vao.push(x); }
    int lay() {
        if (ra.empty())
            while (!vao.empty()) {
                ra.push(vao.top());
                vao.pop();
            }
        int x = ra.top();
        ra.pop();
        return x;
    }
};

bool doi_xung(const string& s) {
    string t;
    for (char c : s)
        if (c != ' ') t += tolower(c);
    stack<char> st;
    for (size_t i = 0; i < t.size() / 2; i++) st.push(t[i]);
    for (size_t i = (t.size() + 1) / 2; i < t.size(); i++) {
        if (st.top() != t[i]) return false;
        st.pop();
    }
    return true;
}

int main() {
    MinStack m;
    m.push(5);
    m.push(1);
    cout << m.lay_min() << " ";
    m.pop();
    cout << m.lay_min() << "\n";

    HangDoiHaiNganXep q;
    for (int x : {1, 2, 3}) q.them(x);
    for (int i = 0; i < 3; i++) cout << q.lay() << " ";
    cout << "\n" << doi_xung("Able was I ere I saw Elba") << "\n";
}
