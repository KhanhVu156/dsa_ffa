use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u32 = input.trim().parse().unwrap();
    let x = (1..=n).map(f64::from).fold(0.0, |x: f64, k| (k + x).powf(1.0 / (k + 1.0)));
    println!("{x:.4}");
}
