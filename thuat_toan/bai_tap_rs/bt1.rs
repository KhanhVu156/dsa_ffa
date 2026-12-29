use std::f64::consts::PI;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let s: f64 = input.trim().parse().unwrap();
    let r = (s / (4.0 * PI)).sqrt();
    println!("{:.4}", 4.0 / 3.0 * PI * r.powi(3));
}
