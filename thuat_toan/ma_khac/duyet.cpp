#include <iostream>
#include <queue>
#include <stack>
#include <vector>
using namespace std;

using DoThi = vector<vector<int>>;

vector<int> dfs(const DoThi& ke, int s) {
    vector<bool> tham(ke.size(), false);
    vector<int> thu_tu;
    stack<int> st;
    st.push(s);
    while (!st.empty()) {
        int u = st.top();
        st.pop();
        if (tham[u]) continue;
        tham[u] = true;
        thu_tu.push_back(u);
        for (auto it = ke[u].rbegin(); it != ke[u].rend(); ++it)
            if (!tham[*it]) st.push(*it);
    }
    return thu_tu;
}

vector<int> bfs(const DoThi& ke, int s, vector<int>& d) {
    d.assign(ke.size(), -1);
    d[s] = 0;
    vector<int> thu_tu;
    queue<int> q;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        thu_tu.push_back(u);
        for (int v : ke[u])
            if (d[v] == -1) {
                d[v] = d[u] + 1;
                q.push(v);
            }
    }
    return thu_tu;
}

int main() {
    DoThi ke = {{1, 2}, {0, 3, 4}, {0, 5}, {1, 6}, {1, 6}, {2, 6, 7}, {3, 4, 5, 7}, {5, 6}};
    vector<int> d;
    for (int u : dfs(ke, 0)) cout << u << " ";
    cout << "\n";
    for (int u : bfs(ke, 0, d)) cout << u << " ";
    cout << "\n";
    for (int kc : d) cout << kc << " ";
    cout << "\n";
}
