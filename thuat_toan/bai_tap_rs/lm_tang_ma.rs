use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let layers: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let mut clean = true;
    for line in lines.skip(1) {
        let (a, b) = line.split_once(' ').unwrap();
        let (domain, mine) = a.split_once('.').unwrap();
        let (other, theirs) = b.split_once('.').unwrap();
        let end = if domain == other { layers.iter().position(|l| *l == mine).unwrap() } else { 1 };
        let allowed = &layers[..end];
        if !allowed.contains(&theirs) {
            clean = false;
            let list = if allowed.is_empty() { "none".into() } else { allowed.join(" ") };
            println!("{a} must not import {b}; allowed: {list}");
        }
    }
    if clean {
        println!("OK");
    }
}
