use std::collections::{BTreeMap, BTreeSet};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let flags: Vec<bool> = lines.next().unwrap().split_whitespace().map(|x| x == "on").collect();
    let maps: Vec<BTreeMap<&str, &str>> =
        lines.take(3).map(|l| l.split_whitespace().filter_map(|p| p.split_once('=')).collect()).collect();
    let (git, last, cluster) = (&maps[0], &maps[1], &maps[2]);
    let mut quiet = true;
    for name in git.keys().chain(cluster.keys()).collect::<BTreeSet<_>>() {
        let action = match (git.get(name), cluster.get(name)) {
            (Some(_), None) => "CREATE",
            (None, _) if !last.contains_key(name) => continue,
            (None, _) => {
                if flags[0] {
                    "DELETE"
                } else {
                    "ORPHAN"
                }
            }
            (wish, now) if wish == now => continue,
            (wish, _) => {
                if flags[1] || last.get(name) != wish {
                    "UPDATE"
                } else {
                    "DRIFT"
                }
            }
        };
        quiet = false;
        println!("{action} {name}");
    }
    if quiet {
        println!("SYNCED");
    }
}
