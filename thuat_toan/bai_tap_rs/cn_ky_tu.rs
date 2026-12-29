use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let s = input.trim_end();
    let count = |test: fn(char) -> bool| s.chars().filter(|&c| test(c)).count();
    let upper = count(|c| c.is_ascii_uppercase());
    let lower = count(|c| c.is_ascii_lowercase());
    let digits = count(|c| c.is_ascii_digit());
    println!("{upper} {lower} {digits} {}", s.len() - upper - lower - digits);
}
