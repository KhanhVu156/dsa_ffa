#include <deque>
#include <iostream>
#include <stack>
#include <vector>
using namespace std;

vector<int> max_cua_so_truot(const vector<int>& a, int k) {
    deque<int> dq;
    vector<int> kq;
    for (int i = 0; i < (int)a.size(); i++) {
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();
        if (i >= k - 1) kq.push_back(a[dq.front()]);
    }
    return kq;
}

vector<int> phan_tu_lon_hon_ke_tiep(const vector<int>& a) {
    vector<int> kq(a.size(), -1);
    stack<int> st;
    for (int i = 0; i < (int)a.size(); i++) {
        while (!st.empty() && a[st.top()] < a[i]) {
            kq[st.top()] = a[i];
            st.pop();
        }
        st.push(i);
    }
    return kq;
}

int main() {
    vector<int> a = {1, 3, -1, -3, 5, 3, 6, 7};
    for (int v : max_cua_so_truot(a, 3)) cout << v << " ";
    cout << "\n";
    for (int v : phan_tu_lon_hon_ke_tiep(a)) cout << v << " ";
    cout << "\n";
}
