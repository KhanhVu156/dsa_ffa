use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let digits: Vec<u64> = input.trim().bytes().map(|c| u64::from(c - b'0')).collect();
    let back = digits.iter().rev().fold(0, |x, d| x * 10 + d);
    println!(
        "{}\n{}\n{}\n{}\n{back}",
        digits.len(),
        digits[digits.len() - 1],
        digits[0],
        digits.iter().sum::<u64>()
    );
}
