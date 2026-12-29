use std::collections::BTreeSet;
use std::io;

fn norm(name: &str) -> String {
    let mut out = String::new();
    for c in name.chars() {
        if !matches!(c, '-' | '_' | '.') {
            out.push(c.to_ascii_lowercase());
        } else if !out.ends_with('-') {
            out.push('-');
        }
    }
    out
}

fn distance(a: &str, b: &str) -> usize {
    let mut row: Vec<usize> = (0..=b.len()).collect();
    for (i, x) in a.bytes().enumerate() {
        let mut diagonal = row[0];
        row[0] = i + 1;
        for (j, y) in b.bytes().enumerate() {
            let next = (diagonal + usize::from(x != y)).min(row[j] + 1).min(row[j + 1] + 1);
            diagonal = row[j + 1];
            row[j + 1] = next;
        }
    }
    row[b.len()]
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let approved: BTreeSet<String> = lines.next().unwrap().split_whitespace().map(norm).collect();
    for name in lines.next().unwrap().split_whitespace() {
        let n = norm(name);
        if approved.contains(&n) {
            println!("{name} OK");
        } else if let Some(near) = approved.iter().find(|a| distance(a, &n) == 1) {
            println!("{name} TYPO {near}");
        } else {
            println!("{name} BLOCK");
        }
    }
}
