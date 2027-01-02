use std::collections::BTreeMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut full: Vec<u32> = Vec::new();
    let mut waiting: BTreeMap<&str, usize> = BTreeMap::new();
    for line in lines.take(head[0]) {
        let p: Vec<&str> = line.split_whitespace().collect();
        let (recv, send): (u64, u64) = (p[1].parse().unwrap(), p[2].parse().unwrap());
        if p[0] == "LISTEN" && recv >= send {
            full.push(p[3].rsplit_once(':').unwrap().1.parse().unwrap());
        }
        if p[0] == "CLOSE-WAIT" {
            *waiting.entry(p[4]).or_default() += 1;
        }
    }
    full.sort_unstable();
    let mut leaks: Vec<(&str, usize)> = waiting.into_iter().filter(|&(_, c)| c >= head[1]).collect();
    leaks.sort_by_key(|&(_, c)| std::cmp::Reverse(c));
    if full.is_empty() && leaks.is_empty() {
        println!("HEALTHY");
    }
    for port in full {
        println!("FULL {port}");
    }
    for (name, count) in leaks {
        println!("LEAK {name} {count}");
    }
}
