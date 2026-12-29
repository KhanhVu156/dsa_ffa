use std::collections::{HashMap, HashSet};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let checks: Vec<Vec<&str>> = lines.by_ref().take(n).map(|l| l.split_whitespace().collect()).collect();
    // for each check: last verdict and the files touched since then
    let mut state: HashMap<&str, (bool, HashSet<&str>)> = HashMap::new();
    for line in lines.skip(1) {
        let words: Vec<&str> = line.split_whitespace().collect();
        if words[0] == "run" {
            state.insert(words[1], (words[2] == "pass", HashSet::new()));
        } else {
            state.values_mut().for_each(|s| {
                s.1.insert(words[1]);
            });
        }
    }
    let mut ready = true;
    for check in &checks {
        let text = match state.get(check[0]) {
            None => "NEVER".to_string(),
            Some((passed, touched)) => {
                let changed: Vec<&str> = check[1..].iter().copied().filter(|f| touched.contains(f)).collect();
                if !changed.is_empty() {
                    format!("STALE {}", changed.join(" "))
                } else {
                    if *passed { "OK" } else { "FAILED" }.to_string()
                }
            }
        };
        ready &= text == "OK";
        println!("{} {text}", check[0]);
    }
    println!("{}", if ready { "READY" } else { "NOT READY" });
}
