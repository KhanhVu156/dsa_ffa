use std::collections::BTreeMap;
use std::io;

fn inside(path: &str, parent: &str) -> bool {
    path.strip_prefix(parent).is_some_and(|rest| rest.is_empty() || rest.starts_with('.'))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut values: BTreeMap<&str, &str> = BTreeMap::new();
    for (path, value) in input.lines().filter_map(|l| l.split_once('=')) {
        values.retain(|p, _| !inside(p, path) && !inside(path, p));
        if value != "null" {
            values.insert(path, value);
        }
    }
    if values.is_empty() {
        println!("EMPTY");
    }
    for (path, value) in values {
        println!("{path}={value}");
    }
}
