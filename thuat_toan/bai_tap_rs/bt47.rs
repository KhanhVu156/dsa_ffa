use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    let sum: u64 = if n % 2 == 1 { (1..=n).sum() } else { (2..=n).step_by(2).sum() };
    println!("{sum}");
}
