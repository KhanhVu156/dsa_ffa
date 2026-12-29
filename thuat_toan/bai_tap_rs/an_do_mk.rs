use std::collections::{HashMap, HashSet};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let mut number = || it.next().unwrap().parse::<u64>().unwrap();
    let (_, k, window) = (number(), number() as usize, number());
    let log: Vec<&str> = it.collect();
    let mut failed: HashMap<&str, Vec<u64>> = HashMap::new();
    let mut blocked = HashSet::new();
    for e in log.chunks_exact(3) {
        let (t, ip) = (e[0].parse::<u64>().unwrap(), e[1]);
        if blocked.contains(ip) {
            continue;
        }
        let times = failed.entry(ip).or_default();
        if e[2] == "OK" {
            times.clear();
            continue;
        }
        times.retain(|x| t - x < window);
        times.push(t);
        if times.len() >= k {
            println!("{t} {ip}");
            blocked.insert(ip);
        }
    }
    if blocked.is_empty() {
        println!("NONE");
    }
}
