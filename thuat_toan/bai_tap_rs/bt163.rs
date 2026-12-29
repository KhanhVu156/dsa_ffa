use std::io;

fn power(x: f64, n: u32) -> f64 {
    if n == 0 {
        return 1.0;
    }
    let half = power(x, n / 2);
    half * half * if n % 2 == 1 { x } else { 1.0 }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (x, n) = input.trim().split_once(' ').unwrap();
    let (x, n): (f64, i32) = (x.parse().unwrap(), n.trim().parse().unwrap());
    let p = power(x, n.unsigned_abs());
    println!("{:.6}", if n < 0 { 1.0 / p } else { p });
}
