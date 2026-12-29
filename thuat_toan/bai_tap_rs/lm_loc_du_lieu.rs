use std::collections::HashSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap().to_lowercase();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let sets: Vec<HashSet<&str>> =
        lines.take(head[0] + head[1]).map(|l| l.split_whitespace().collect()).collect();
    let (tests, samples) = sets.split_at(head[0]);
    let close = |a: &HashSet<&str>, b: &HashSet<&str>| {
        100 * a.intersection(b).count() >= head[2] * a.union(b).count()
    };
    let mut kept: Vec<usize> = vec![];
    for (i, s) in samples.iter().enumerate() {
        if let Some(j) = tests.iter().position(|t| close(s, t)) {
            println!("LEAK {}", j + 1);
        } else if let Some(j) = kept.iter().find(|&&j| close(s, &samples[j])) {
            println!("DUP {}", j + 1);
        } else {
            println!("KEEP");
            kept.push(i);
        }
    }
    println!("{}", kept.len());
}
