use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[1..];
    let count = |x: &i64| a.iter().filter(|y| *y == x).count();
    // max_by_key keeps the last of equals and min_by_key the first.
    let most = a.iter().rev().max_by_key(|x| count(x)).unwrap();
    let least = a.iter().min_by_key(|x| count(x)).unwrap();
    println!("{most} {}\n{least} {}", count(most), count(least));
}
