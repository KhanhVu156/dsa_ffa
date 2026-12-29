use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let (a, b) = (&v[1..=n], &v[n + 2..]);
    match a.windows(b.len()).position(|w| w == b) {
        Some(i) => println!("{i}"),
        None => println!("-1"),
    }
    match a.iter().rfind(|x| **x < 0) {
        Some(x) => println!("{x}"),
        None => println!("KHONG CO"),
    }
}
