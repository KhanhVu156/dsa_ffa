use std::collections::BTreeSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rows: Vec<Vec<&str>> = input.lines().map(|l| l.split_whitespace().collect()).collect();
    let (a, b) = (&rows[0], &rows[1]);
    let n = a.len() as f64;
    let count = |v: &[&str], x: &str| v.iter().filter(|y| **y == x).count() as f64;
    let same = a.iter().zip(b).filter(|(x, y)| x == y).count() as f64;
    let labels: BTreeSet<&str> = a.iter().copied().collect();
    let chance: f64 = labels.iter().map(|x| count(a, x) * count(b, x)).sum();
    print!("{:.1} ", 100.0 * same / n);
    if chance == n * n {
        println!("UNDEFINED");
    } else {
        // + 0.0 turns -0.0 into 0.0
        println!("{:.3}", (same * n - chance) / (n * n - chance) + 0.0);
    }
}
