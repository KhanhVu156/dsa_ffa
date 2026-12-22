#include <iostream>
#include <string>
using namespace std;

string fizz_buzz(int i) {
    string s;
    if (i % 3 == 0) s += "Fizz";
    if (i % 5 == 0) s += "Buzz";
    return s.empty() ? to_string(i) : s;
}

int main() {
    for (int i = 1; i <= 30; i++) cout << fizz_buzz(i) << "\n";
}
