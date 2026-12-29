use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (clock, baud) = (v[0], v[1]);
    let brr = (clock + baud / 2) / baud;
    let error = (clock.abs_diff(brr * baud) * 100) as f64 / (brr * baud) as f64;
    println!("{brr} {error:.2} {}", if error <= 2.0 { "OK" } else { "BAD" });
}
