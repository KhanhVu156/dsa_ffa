use std::collections::BTreeSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap().to_lowercase();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let docs: Vec<Vec<&str>> = lines.by_ref().take(n).map(|l| l.split_whitespace().collect()).collect();
    let query: BTreeSet<&str> = lines.next().unwrap().split_whitespace().collect();
    let average = docs.iter().map(Vec::len).sum::<usize>() as f64 / n as f64;
    let mut score = vec![0.0; n];
    for w in query {
        let df = docs.iter().filter(|d| d.contains(&w)).count() as f64;
        let idf = (1.0 + (n as f64 - df + 0.5) / (df + 0.5)).ln();
        for (d, s) in docs.iter().zip(&mut score) {
            let tf = d.iter().filter(|&&x| x == w).count() as f64;
            *s += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * d.len() as f64 / average));
        }
    }
    let mut found: Vec<(i64, usize)> = (0..n)
        .filter(|&i| score[i] > 0.0)
        .map(|i| (-(score[i] * 1000.0).round_ties_even() as i64, i + 1))
        .collect();
    found.sort();
    for (s, i) in &found {
        println!("{i} {:.3}", -s as f64 / 1000.0);
    }
    if found.is_empty() {
        println!("NONE");
    }
}
