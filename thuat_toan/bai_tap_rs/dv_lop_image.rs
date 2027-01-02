use std::collections::{BTreeMap, BTreeSet};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let layers: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut view: BTreeMap<&str, u32> = BTreeMap::new();
    let mut stored: BTreeSet<&str> = BTreeSet::new();
    let mut total = 0;
    for _ in 0..layers {
        let n: usize = lines.next().unwrap().trim().parse().unwrap();
        let (gone, files): (Vec<_>, Vec<_>) =
            lines.by_ref().take(n).filter_map(|l| l.split_once(' ')).partition(|e| e.0 == "-");
        for (_, path) in gone {
            view.retain(|p, _| {
                p.strip_prefix(path).is_none_or(|rest| !rest.is_empty() && !rest.starts_with('/'))
            });
        }
        for (path, size) in files {
            let size: u32 = size.parse().unwrap();
            view.insert(path, size);
            stored.insert(path);
            total += size;
        }
    }
    println!("VISIBLE {}\nDOWNLOAD {total}", view.values().sum::<u32>());
    let leaks: Vec<&str> = stored.into_iter().filter(|p| !view.contains_key(p)).collect();
    if leaks.is_empty() {
        println!("CLEAN");
    }
    for path in leaks {
        println!("LEAK {path}");
    }
}
