use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut passed, mut total) = (0, 0);
    for line in input.lines().skip(1).filter(|l| !l.is_empty()) {
        let mut words = line.split_whitespace();
        let name = words.next().unwrap();
        let m: HashMap<&str, &str> = words.filter_map(|p| p.split_once('=')).collect();
        let number = |k: &str| m.get(k).map(|v| v.parse::<u64>().unwrap());
        let digest = m.get("image").and_then(|i| i.rsplit_once("@sha256:")).map_or("", |x| x.1);
        let pinned = digest.len() == 64 && digest.bytes().all(|c| matches!(c, b'0'..=b'9' | b'a'..=b'f'));
        let secret =
            |k: &str| k.starts_with("env.") && ["PASSWORD", "TOKEN", "SECRET"].iter().any(|w| k.contains(w));
        let faults = [
            ("IMAGE", !pinned),
            ("REPLICAS", number("replicas").unwrap_or(1) < 2),
            ("REQUESTS", !m.contains_key("cpu.request") || !m.contains_key("memory.request")),
            ("LIMIT", number("memory.limit").is_none_or(|l| l < number("memory.request").unwrap_or(0))),
            ("PROBE", !m.contains_key("probe")),
            ("ROOT", m.get("nonroot") != Some(&"true")),
            ("SECRET", m.iter().any(|(k, v)| secret(k) && !v.starts_with("ref:"))),
        ];
        let bad: Vec<&str> = faults.iter().filter(|f| f.1).map(|f| f.0).collect();
        total += 1;
        if bad.is_empty() {
            passed += 1;
            println!("{name} DEPLOY");
        } else {
            println!("{name} BLOCKED {}", bad.join(" "));
        }
    }
    println!("{passed}/{total}");
}
