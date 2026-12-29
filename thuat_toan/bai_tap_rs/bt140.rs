use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let digits = input
        .trim()
        .bytes()
        .rev()
        .filter(|c| *c != b'-')
        .map(|c| if c.is_ascii_digit() { u32::from(c - b'0') } else { 10 });
    let sum: u32 = (1..).zip(digits).map(|(i, d)| i * d).sum();
    println!("{}", if sum.is_multiple_of(11) { "YES" } else { "NO" });
}
