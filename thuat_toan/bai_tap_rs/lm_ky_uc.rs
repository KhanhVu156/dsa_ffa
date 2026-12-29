use std::collections::BTreeSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let query: BTreeSet<&str> = lines.next().unwrap().split_whitespace().collect();
    let mut found: Vec<(i64, usize, String)> = lines
        .take(head[0])
        .enumerate()
        .map(|(i, line)| {
            let w: Vec<&str> = line.split_whitespace().collect();
            let shared = query.iter().filter(|q| w[2..].contains(q)).count();
            let score = 0.995f64.powf(w[0].parse().unwrap())
                + w[1].parse::<f64>().unwrap() / 10.0
                + shared as f64 / query.len() as f64;
            (-(score * 1000.0).round_ties_even() as i64, i, w[2..].join(" "))
        })
        .collect();
    found.sort();
    for (s, _, text) in &found[..head[1]] {
        println!("{:.3} {text}", -s as f64 / 1000.0);
    }
}
