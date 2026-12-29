use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (k, ops) = input.split_once('\n').unwrap();
    let k: i64 = k.trim().parse().unwrap();
    let extra: i64 = ops.trim().chars().map(|c| if c == 'P' { 1 } else { -1 }).sum();
    println!("{} {} {}", (extra - k).max(0), (-extra).max(0), extra.clamp(0, k));
}
