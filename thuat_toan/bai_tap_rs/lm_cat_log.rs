use std::collections::HashSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let k: usize = lines.next().unwrap().split_whitespace().nth(1).unwrap().parse().unwrap();
    let lines: Vec<&str> = lines.collect();
    let mut seen = HashSet::new();
    let mut keep = vec![false; lines.len()];
    for (i, line) in lines.iter().enumerate() {
        if line.starts_with("ERROR ") && seen.insert(line) {
            let end = (i + k + 1).min(lines.len());
            keep[i.saturating_sub(k)..end].fill(true);
        }
    }
    if seen.is_empty() {
        println!("NO ERROR");
        return;
    }
    let mut skipped = 0;
    for (i, line) in lines.iter().enumerate() {
        if !keep[i] {
            skipped += 1;
            continue;
        }
        if skipped > 0 {
            println!("[skipped {skipped}]");
            skipped = 0;
        }
        println!("{}: {line}", i + 1);
    }
    if skipped > 0 {
        println!("[skipped {skipped}]");
    }
}
