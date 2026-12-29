use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (a, b, s, u, o, c) = (v[0], v[1], v[2], v[3], v[4], v[5]);
    let own = (u * a + o * b) * c;
    let plain = own + s * a * c;
    let cached = 20 * own + s * a * (25 + 2 * (c - 1));
    println!("{:.4} {:.4}", plain as f64 / 1e6, cached as f64 / 2e7);
    println!("{}", if s > 0 { "2" } else { "NEVER" });
}
