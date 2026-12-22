#include <cctype>
#include <cmath>
#include <iostream>
#include <sstream>
#include <stack>
#include <string>
using namespace std;

int uu_tien(char c) {
    if (c == '^') return 3;
    if (c == '*' || c == '/') return 2;
    if (c == '+' || c == '-') return 1;
    return 0;
}

string trung_to_sang_hau_to(const string& bt) {
    string ra;
    stack<char> st;
    auto lay_ra = [&] {
        ra += st.top();
        ra += ' ';
        st.pop();
    };
    for (size_t i = 0; i < bt.size(); i++) {
        char c = bt[i];
        if (isdigit(c)) {
            while (i < bt.size() && isdigit(bt[i])) ra += bt[i++];
            ra += ' ';
            i--;
        } else if (c == '(') {
            st.push(c);
        } else if (c == ')') {
            while (st.top() != '(') lay_ra();
            st.pop();
        } else if (uu_tien(c) > 0) {
            while (!st.empty() && (uu_tien(st.top()) > uu_tien(c) || (uu_tien(st.top()) == uu_tien(c) && c != '^')))
                lay_ra();
            st.push(c);
        }
    }
    while (!st.empty()) lay_ra();
    return ra;
}

long long tinh_hau_to(const string& hau_to) {
    stack<long long> st;
    istringstream in(hau_to);
    string t;
    while (in >> t) {
        if (isdigit(t[0])) {
            st.push(stoll(t));
            continue;
        }
        long long b = st.top();
        st.pop();
        long long a = st.top();
        st.pop();
        if (t == "+") st.push(a + b);
        if (t == "-") st.push(a - b);
        if (t == "*") st.push(a * b);
        if (t == "/") st.push(a / b);
        if (t == "^") st.push(llround(pow(a, b)));
    }
    return st.top();
}

int main() {
    string hau_to = trung_to_sang_hau_to("3 + 4 * 2 - ( 1 + 1 )");
    cout << hau_to << "\n" << tinh_hau_to(hau_to) << "\n";
}
