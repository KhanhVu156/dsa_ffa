use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    for c in v[1..].chunks(3) {
        let n = c[0];
        let m = n.min(c[1] + c[2]);
        println!("{} {}", n * (n + 1) / 2, m * (m + 1) / 2 + (n - m) * m);
    }
}
