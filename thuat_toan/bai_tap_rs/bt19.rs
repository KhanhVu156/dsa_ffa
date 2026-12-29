use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let seconds = |t: &[i64]| t[0] * 3600 + t[1] * 60 + t[2];
    let t = (seconds(&v[3..]) - seconds(&v[..3])).abs();
    println!("{} {} {}", t / 3600, t % 3600 / 60, t % 60);
}
