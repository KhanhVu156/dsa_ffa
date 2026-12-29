use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, k, term, committed) = (v[0], v[1], v[2], v[3]);
    let terms = &v[4..4 + k];
    let mut matched = v[4 + k..].to_vec();
    matched.sort_unstable();
    // At least half + 1 machines hold every entry up to the median.
    let index = (committed + 1..=matched[n / 2]).rev().find(|&i| terms[i - 1] == term);
    println!("{}", index.unwrap_or(committed));
}
