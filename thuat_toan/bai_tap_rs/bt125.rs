use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let numbers: Vec<Vec<u32>> =
        input.split_whitespace().map(|s| s.bytes().rev().map(|c| u32::from(c - b'0')).collect()).collect();
    let (a, b) = (&numbers[0], &numbers[1]);
    let mut out = vec![0; a.len() + b.len()];
    for (i, x) in a.iter().enumerate() {
        for (j, y) in b.iter().enumerate() {
            out[i + j] += x * y;
        }
    }
    for i in 1..out.len() {
        out[i] += out[i - 1] / 10;
        out[i - 1] %= 10;
    }
    let text: String = out.iter().rev().map(|d| d.to_string()).collect();
    println!("{}", text.trim_start_matches('0'));
}
