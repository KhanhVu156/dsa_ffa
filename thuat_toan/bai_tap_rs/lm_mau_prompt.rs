use std::collections::{BTreeSet, HashMap};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let m: usize = lines.next().unwrap().trim().parse().unwrap();
    let values: HashMap<&str, &str> = lines.by_ref().take(m).map(|l| l.split_once('=').unwrap()).collect();
    let mut rest = lines.next().unwrap();
    let (mut out, mut missing) = (String::new(), BTreeSet::new());
    while let Some(at) = rest.find("{{") {
        out += &rest[..at];
        rest = &rest[at + 2..];
        let name = rest.find("}}").map(|end| &rest[..end]);
        match name.filter(|x| !x.is_empty() && x.bytes().all(|c| c.is_ascii_lowercase() || c == b'_')) {
            Some(name) => {
                match values.get(name) {
                    Some(v) => out += v,
                    None => {
                        missing.insert(name);
                    }
                }
                rest = &rest[name.len() + 2..];
            }
            None => out += "{{",
        }
    }
    if missing.is_empty() {
        println!("{out}{rest}");
    } else {
        println!("MISSING {}", missing.into_iter().collect::<Vec<_>>().join(" "));
    }
}
