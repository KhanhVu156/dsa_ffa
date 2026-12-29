use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut reach, mut calls) = (1.0f64, 0.0f64);
    for line in input.lines().skip(1) {
        let (p, tries) = line.split_once(' ').unwrap();
        let p: f64 = p.parse().unwrap();
        let tries: i32 = tries.trim().parse().unwrap();
        let done = 1.0 - (1.0 - p).powi(tries);
        // geometric series: 1 + q + ... + q^(r-1) = (1 - q^r) / p
        calls += reach * done / p;
        reach *= done;
    }
    println!("{reach:.6} {calls:.6}");
}
