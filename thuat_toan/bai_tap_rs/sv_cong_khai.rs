use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let block: HashMap<&str, &str> = lines.by_ref().take(n).map(|l| l.split_once(' ').unwrap()).collect();
    let mut found = vec![];
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        if (w[2] != "public" && w[3] != "public") || w[4] == "public" {
            continue;
        }
        let level = match (block[w[0]], w[4]) {
            ("on", _) => 2,
            (_, "personal") => 0,
            _ => 1,
        };
        found.push((level, format!("{} {}/{}", ["CRITICAL", "HIGH", "LATENT"][level], w[0], w[1])));
    }
    found.sort_by_key(|f| f.0);
    for (_, line) in &found {
        println!("{line}");
    }
    if found.is_empty() {
        println!("CLEAN");
    }
}
