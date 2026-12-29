use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, beta) = (v[0], v[1]);
    let (mut loss, mut right) = (0.0, 0);
    for p in v[2..].chunks(4) {
        let h = beta * ((p[0] - p[1]) - (p[2] - p[3]));
        loss += (-h).max(0.0) + (-h.abs()).exp().ln_1p();
        right += u32::from(h > 0.0);
    }
    println!("{:.4} {right}/{n}", loss / n);
}
