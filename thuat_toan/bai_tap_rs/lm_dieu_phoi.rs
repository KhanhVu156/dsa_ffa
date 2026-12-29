use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let tasks: Vec<(&str, u32, &str)> = input
        .lines()
        .skip(1)
        .filter_map(|l| {
            let w: Vec<&str> = l.split_whitespace().collect();
            (w.len() == 3).then(|| (w[0], w[1].parse().unwrap(), w[2]))
        })
        .collect();
    let mut span: HashMap<&str, (u32, u32)> = HashMap::new();
    loop {
        let before = span.len();
        for &(name, time, wait) in &tasks {
            let ends: Option<Vec<u32>> =
                wait.split(',').filter(|w| *w != "-").map(|w| span.get(w).map(|s| s.1)).collect();
            if let Some(ends) = ends {
                let start = ends.into_iter().max().unwrap_or(0);
                span.insert(name, (start, start + time));
            }
        }
        if span.len() == before {
            break;
        }
    }
    if span.len() < tasks.len() {
        println!("CYCLE");
        return;
    }
    let finish = span.values().map(|s| s.1).max().unwrap();
    let alone: u32 = tasks.iter().map(|t| t.1).sum();
    let busy =
        span.values().map(|x| span.values().filter(|y| y.0 <= x.0 && x.0 < y.1).count()).max().unwrap();
    println!("{finish} {alone} {busy}");
}
