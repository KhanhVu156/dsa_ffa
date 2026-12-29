use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (layers, r) = (v[0], v[1]);
    let (mut lora, mut base) = (0, 0);
    for m in v[3..].chunks(2) {
        lora += layers * r * (m[0] + m[1]);
        base += layers * m[0] * m[1];
    }
    println!("{lora} {base} {:.3}", 100.0 * lora as f64 / base as f64);
    println!("{} {}", (2 * base).div_ceil(1 << 20), base.div_ceil(2 << 20));
}
