use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let safe: HashSet<&str> = lines.next().unwrap().split_whitespace().collect();
    let mut open: BTreeMap<u32, &str> = BTreeMap::new();
    let mut last = 0;
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let id: u32 = w[1].parse().unwrap();
        if w[0] == "call" {
            open.insert(id, w[2]);
            last = last.max(id);
        } else {
            open.remove(&id);
        }
    }
    for (id, tool) in &open {
        println!("{} {id}", if safe.contains(tool) { "RETRY" } else { "CHECK" });
    }
    if open.is_empty() {
        println!("CLEAN");
    }
    println!("NEXT {}", last + 1);
}
