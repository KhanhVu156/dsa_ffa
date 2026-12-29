use std::io;

fn gcd(a: u128, b: u128) -> u128 {
    if b == 0 { a } else { gcd(b, a % b) }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u128> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    println!("{}", v[1..].iter().fold(1, |l, &t| l / gcd(l, t) * t));
}
