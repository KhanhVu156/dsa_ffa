use std::cmp::Reverse;
use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let mut next = || it.next().unwrap();
    let budget: u32 = next().parse().unwrap();
    let p: usize = next().parse().unwrap();
    let h: usize = next().parse().unwrap();
    let mut size = HashMap::new();
    for _ in 0..p {
        let name = next();
        size.insert(name, next().parse::<u32>().unwrap());
    }
    let mut hits: HashMap<&str, (u32, u32)> = HashMap::new();
    for _ in 0..h {
        let hit = hits.entry(next()).or_default();
        hit.0 = hit.0.max(next().parse().unwrap());
        hit.1 += 1;
    }
    let mut order: Vec<_> = hits.into_iter().collect();
    order.sort_by_key(|&(name, (score, _))| (Reverse(score), name));
    let mut used = 0;
    for (name, (score, count)) in order {
        if used + size[name] <= budget {
            used += size[name];
            println!("{name} {score} {count}");
        }
    }
    println!("USED {used}");
}
