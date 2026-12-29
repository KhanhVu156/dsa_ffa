use std::io;

fn gcd(a: i64, b: i64) -> i64 {
    if a == 0 { b } else { gcd(b % a, a) }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    match gcd(v[0].abs(), v[1].abs()) {
        0 => println!("KHONG XAC DINH"),
        g => println!("{g}"),
    }
}
