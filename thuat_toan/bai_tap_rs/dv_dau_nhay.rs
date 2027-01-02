use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let values: HashMap<&str, &str> = lines.by_ref().take(n).filter_map(|l| l.split_once('=')).collect();
    let get = |name: &str| values.get(name).copied().unwrap_or("");
    let mut args: Vec<&str> = Vec::new();
    for word in lines.next().unwrap().split(' ') {
        if let Some(name) = word.strip_prefix("\"$") {
            args.push(get(name.trim_end_matches('"')));
        } else if let Some(name) = word.strip_prefix('$') {
            args.extend(get(name).split_whitespace());
        } else {
            args.push(word);
        }
    }
    println!("{}", args.len());
    for a in args {
        println!("[{a}]");
    }
}
