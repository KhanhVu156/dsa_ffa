use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    match (v[0], v[1]) {
        (0, 0) => println!("VO SO NGHIEM"),
        (0, _) => println!("VO NGHIEM"),
        (a, b) => println!("{:.4}", -b as f64 / a as f64),
    }
}
