#include <iostream>
#include <map>
#include <stack>
#include <string>
using namespace std;

bool kiem_tra_ngoac(const string& bieu_thuc) {
    const map<char, char> mo_dong = {{')', '('}, {']', '['}, {'}', '{'}};
    stack<char> st;
    for (char c : bieu_thuc) {
        if (c == '(' || c == '[' || c == '{') {
            st.push(c);
        } else if (mo_dong.count(c)) {
            if (st.empty() || st.top() != mo_dong.at(c)) return false;
            st.pop();
        }
    }
    return st.empty();
}

int main() {
    for (string s : {"{[(a+b)*c]-[d/(e-f)]}", "([)]", "((a)"}) cout << kiem_tra_ngoac(s) << " ";
    cout << "\n";
}
