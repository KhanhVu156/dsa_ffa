use std::collections::HashMap;
use std::io;

const LOOSE: [&str; 4] = ["set_false_path", "set_multicycle_path", "set_clock_groups", "set_disable_timing"];

fn clocks<'a>(lines: &[&'a str]) -> HashMap<&'a str, i64> {
    let periods = lines.iter().filter_map(|l| l.strip_prefix("create_clock ")?.split_once(' '));
    periods.map(|(name, p)| (name, p.trim().parse().unwrap())).collect()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let mut read = || -> Vec<&str> {
        let n = lines.next().unwrap().trim().parse().unwrap();
        lines.by_ref().take(n).collect()
    };
    let (old, new) = (read(), read());
    let (before, after) = (clocks(&old), clocks(&new));
    let mut out = Vec::new();
    for line in &new {
        let words: Vec<&str> = line.split_whitespace().collect();
        if words[0] == "create_clock" {
            if let Some(&was) = before.get(words[1]).filter(|&&was| was < after[words[1]]) {
                out.push(format!("SLOWER {} {was} {}", words[1], after[words[1]]));
            }
        } else if LOOSE.contains(&words[0]) && !old.contains(line) {
            out.push(format!("ADDED {line}"));
        }
    }
    for line in &old {
        let words: Vec<&str> = line.split_whitespace().collect();
        let gone =
            if words[0] == "create_clock" { !after.contains_key(words[1]) } else { !new.contains(line) };
        if gone && !LOOSE.contains(&words[0]) {
            out.push(format!("REMOVED {line}"));
        }
    }
    println!("{}", if out.is_empty() { "CLEAN".to_string() } else { out.join("\n") });
}
