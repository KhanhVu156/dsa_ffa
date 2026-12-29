use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn prefix(p: &[u8]) -> Vec<usize> {
    let mut pi = vec![0; p.len()];
    for i in 1..p.len() {
        let mut k = pi[i - 1];
        while k > 0 && p[i] != p[k] {
            k = pi[k - 1];
        }
        pi[i] = k + (p[i] == p[k]) as usize;
    }
    pi
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&str> = input.split_whitespace().collect();
    let m = words[1].len();
    // # is in neither string, so a prefix never grows beyond the pattern.
    let pi = prefix(format!("{}#{}", words[1], words[0]).as_bytes());
    let found: Vec<usize> = (m..pi.len()).filter(|&i| pi[i] == m).map(|i| i - 2 * m).collect();
    println!("{}", if found.is_empty() { "KHONG CO".into() } else { join(&found) });
}
