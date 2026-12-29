use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut score: HashMap<&str, f64> = HashMap::new();
    for line in lines.take(head[0]) {
        for (i, doc) in line.split_whitespace().enumerate() {
            *score.entry(doc).or_default() += 1.0 / (61 + i) as f64;
        }
    }
    let mut order: Vec<(i64, &str)> = score.iter().map(|(d, s)| (-(s * 1e6).round() as i64, *d)).collect();
    order.sort();
    for (s, doc) in order.into_iter().take(head[1]) {
        println!("{doc} {:.6}", -s as f64 / 1e6);
    }
}
