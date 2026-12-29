use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let nums = |s: &str| s.split_whitespace().map(|x| x.parse::<f64>().unwrap()).collect::<Vec<_>>();
    let q = nums(lines.next().unwrap());
    let norm = |v: &[f64]| v.iter().map(|x| x * x).sum::<f64>();
    let mut found: Vec<(i64, &str)> = lines
        .take(head[0])
        .map(|line| {
            let (name, rest) = line.split_once(' ').unwrap();
            let v = nums(rest);
            let size = (norm(&q) * norm(&v)).sqrt();
            let dot: f64 = q.iter().zip(&v).map(|(a, b)| a * b).sum();
            let sim = if size > 0.0 { (1000.0 * dot / size).round_ties_even() as i64 } else { 0 };
            (-sim, name)
        })
        .collect();
    found.sort();
    for (sim, name) in &found[..head[1]] {
        println!("{name} {:.3}", -sim as f64 / 1000.0);
    }
}
