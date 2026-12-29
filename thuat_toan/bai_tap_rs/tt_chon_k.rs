use std::io;

fn count(a: &[i64], k: i64, sum: i64) -> u64 {
    match a.split_first() {
        _ if k == 0 => (sum == 0) as u64,
        None => 0,
        Some((x, rest)) => count(rest, k - 1, sum - x) + count(rest, k, sum),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    println!("{}", count(&v[3..], v[1], v[2]));
}
