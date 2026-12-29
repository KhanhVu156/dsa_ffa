use std::io;

fn gcd(a: i64, b: i64) -> i64 {
    if b == 0 { a.abs() } else { gcd(b, a % b) }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let g = gcd(v[0], v[1]) * v[1].signum();
    match (v[0] / g, v[1] / g) {
        (top, 1) => println!("{top}"),
        (top, bottom) => println!("{top}/{bottom}"),
    }
}
