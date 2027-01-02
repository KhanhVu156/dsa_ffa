use std::collections::{BTreeMap, BTreeSet};
use std::io;

type Things<'a> = BTreeMap<&'a str, BTreeMap<&'a str, &'a str>>;

fn read<'a>(lines: &mut std::str::Lines<'a>) -> Things<'a> {
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut out = Things::new();
    for line in lines.take(n) {
        let mut words = line.split_whitespace();
        out.insert(words.next().unwrap(), words.filter_map(|p| p.split_once('=')).collect());
    }
    out
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let force: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let state = read(&mut lines);
    let config = read(&mut lines);
    let (mut add, mut change, mut destroy) = (0, 0, 0);
    for name in state.keys().chain(config.keys()).collect::<BTreeSet<_>>() {
        match (state.get(name), config.get(name)) {
            (None, _) => {
                add += 1;
                println!("+ {name}");
            }
            (_, None) => {
                destroy += 1;
                println!("- {name}");
            }
            (Some(old), Some(new)) => {
                let keys: BTreeSet<&str> = old.keys().chain(new.keys()).copied().collect();
                let diff: Vec<&str> = keys.into_iter().filter(|k| old.get(k) != new.get(k)).collect();
                if diff.iter().any(|k| force.contains(k)) {
                    add += 1;
                    destroy += 1;
                    println!("-/+ {name} {}", diff.join(" "));
                } else if !diff.is_empty() {
                    change += 1;
                    println!("~ {name} {}", diff.join(" "));
                }
            }
        }
    }
    println!("Plan: {add} to add, {change} to change, {destroy} to destroy.");
}
