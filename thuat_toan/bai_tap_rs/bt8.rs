use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (a, b, c) = (v[0], v[1], v[2]);
    let (x, y) = (a as f64, b as f64);
    let delta = b * b - 4 * a * c;
    match (a, b, c) {
        (0, 0, 0) => println!("VO SO NGHIEM"),
        (0, 0, _) => println!("VO NGHIEM"),
        (0, _, _) => println!("{:.4}", -c as f64 / y),
        _ if delta < 0 => println!("VO NGHIEM"),
        _ if delta == 0 => println!("{:.4}", -b as f64 / (2.0 * x)),
        _ => {
            let root = (delta as f64).sqrt();
            let (x1, x2) = ((-y - root) / (2.0 * x), (-y + root) / (2.0 * x));
            println!("{:.4} {:.4}", x1.min(x2), x1.max(x2));
        }
    }
}
