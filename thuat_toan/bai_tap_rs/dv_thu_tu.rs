use std::collections::{HashMap, HashSet};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let needs: HashMap<&str, Vec<&str>> = lines
        .by_ref()
        .take(n)
        .filter_map(|l| l.split_once(':'))
        .map(|(t, first)| (t, first.split_whitespace().collect()))
        .collect();
    let mut learned = HashSet::new();
    let mut ok = true;
    for topic in lines.next().unwrap().split_whitespace() {
        let missing: Vec<&str> =
            needs.get(topic).into_iter().flatten().copied().filter(|t| !learned.contains(t)).collect();
        if !missing.is_empty() {
            ok = false;
            println!("{topic} NEEDS {}", missing.join(" "));
        }
        learned.insert(topic);
    }
    if ok {
        println!("OK");
    }
}
