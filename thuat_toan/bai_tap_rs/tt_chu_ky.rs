use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let s = input.trim().as_bytes();
    let n = s.len();
    let mut pi = vec![0; n];
    for i in 1..n {
        let mut k: usize = pi[i - 1];
        while k > 0 && s[i] != s[k] {
            k = pi[k - 1];
        }
        pi[i] = k + (s[i] == s[k]) as usize;
    }
    let period = n - pi[n - 1];
    let period = if n.is_multiple_of(period) { period } else { n };
    println!("{} {}", &input.trim()[..period], n / period);
}
