use std::io;

fn gcd(a: u64, b: u64) -> u64 {
    if b == 0 { a } else { gcd(b, a % b) }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let side = gcd(v[0], v[1]);
    println!("{}", (v[0] / side) * (v[1] / side));
}
