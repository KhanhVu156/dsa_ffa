use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let today = lines.next().unwrap();
    let mut read = |sep: char| -> Vec<(&str, &str)> {
        let n: usize = lines.next().unwrap().parse().unwrap();
        lines.by_ref().take(n).map(|l| l.split_once(sep).unwrap()).collect()
    };
    let want: BTreeMap<&str, &str> = read('=').into_iter().collect();
    let have: BTreeMap<&str, &str> = read('=').into_iter().collect();
    let waived = read(' ');
    let keys: BTreeSet<&str> = want.keys().chain(have.keys()).copied().collect();
    let drift: Vec<&str> = keys.into_iter().filter(|k| want.get(k) != have.get(k)).collect();
    for key in &drift {
        let word = match waived.iter().find(|w| w.0 == *key) {
            None => "DRIFT",
            Some(w) if today <= w.1 => "WAIVED",
            Some(_) => "EXPIRED",
        };
        println!("{word} {key} {} want {}", have.get(key).unwrap_or(&"-"), want.get(key).unwrap_or(&"-"));
    }
    let stale: Vec<&str> = waived.iter().map(|w| w.0).filter(|k| !drift.contains(k)).collect();
    for key in &stale {
        println!("STALE {key}");
    }
    if drift.is_empty() && stale.is_empty() {
        println!("IN SYNC");
    }
}
