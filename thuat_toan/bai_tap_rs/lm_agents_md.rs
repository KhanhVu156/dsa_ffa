use std::collections::BTreeMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut rules = Vec::new();
    for line in lines.by_ref().take(n) {
        let (folder, pair) = line.split_once(' ').unwrap();
        let (key, value) = pair.split_once('=').unwrap();
        let depth = if folder == "." { 0 } else { folder.split('/').count() };
        rules.push((depth, folder, key, value));
    }
    // stable: rules of the same folder keep their input order
    rules.sort_by_key(|r| r.0);
    for path in lines.skip(1) {
        let mut active = BTreeMap::new();
        for (depth, folder, key, value) in &rules {
            if *depth == 0 || path.strip_prefix(folder).is_some_and(|rest| rest.starts_with('/')) {
                active.insert(key, value);
            }
        }
        let shown: Vec<String> = active.iter().map(|(k, v)| format!("{k}={v}")).collect();
        println!("{}", if shown.is_empty() { "-".to_string() } else { shown.join(" ") });
    }
}
