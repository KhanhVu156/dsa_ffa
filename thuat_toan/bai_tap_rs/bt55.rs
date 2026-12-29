use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let x: f64 = input.trim().parse().unwrap();
    let mut y = 1.0;
    while (y * y - x).abs() > 1e-9 * x {
        y = (y + x / y) / 2.0;
    }
    println!("{y:.4}");
}
