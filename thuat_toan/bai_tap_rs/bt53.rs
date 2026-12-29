use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let x: f64 = input.trim().parse().unwrap();
    let (mut term, mut sum, mut k) = (x, 0.0, 1.0);
    while term.abs() > 1e-9 {
        sum += term;
        term *= -x * x / ((k + 1.0) * (k + 2.0));
        k += 2.0;
    }
    println!("{sum:.4}");
}
