use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let mut allowed: Vec<BTreeSet<&str>> = vec![lines.next().unwrap().split_whitespace().collect()];
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let i = w[1].parse::<usize>().unwrap() - 1;
        match w[0] {
            "fork" => allowed.push(allowed[i].clone()),
            "limit" => allowed[i].retain(|c| w[2..].contains(c)),
            _ => println!("{} {} {}", w[1], w[2], if allowed[i].contains(w[2]) { "ok" } else { "EPERM" }),
        }
    }
    for (i, calls) in allowed.iter().enumerate() {
        let list: Vec<&str> = calls.iter().copied().collect();
        println!("{}: {}", i + 1, if list.is_empty() { "none".into() } else { list.join(" ") });
    }
}
