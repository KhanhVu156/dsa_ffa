use std::collections::*;
use std::io::*;

struct Test {
    field: String,
    mods: Vec<String>,
    values: Vec<String>,
}

fn holds(block: &[Test], event: &HashMap<&str, String>) -> bool {
    !block.is_empty()
        && block.iter().all(|t| {
            let have = event.get(t.field.as_str()).map_or("", |s| s.as_str());
            let has = |m: &str| t.mods.iter().any(|x| x == m);
            let hit = |v: &String| {
                if has("endswith") {
                    have.ends_with(v)
                } else if has("startswith") {
                    have.starts_with(v)
                } else if has("contains") {
                    have.contains(v)
                } else {
                    have == v
                }
            };
            if has("all") { t.values.iter().all(hit) } else { t.values.iter().any(hit) }
        })
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let (mut selection, mut filter) = (vec![], vec![]);
    for line in lines.by_ref().take(n) {
        let w: Vec<&str> = line.splitn(3, ' ').collect();
        let mut names = w[1].split('|').map(String::from);
        let test = Test {
            field: names.next().unwrap(),
            mods: names.collect(),
            values: w[2].to_lowercase().split(',').map(String::from).collect(),
        };
        if w[0] == "selection" { selection.push(test) } else { filter.push(test) }
    }
    let mut alerts = 0;
    for (i, line) in lines.skip(1).enumerate() {
        let event: HashMap<&str, String> =
            line.split(';').map(|p| p.split_once('=').unwrap()).map(|(k, v)| (k, v.to_lowercase())).collect();
        let word = if !holds(&selection, &event) {
            "-"
        } else if holds(&filter, &event) {
            "FILTERED"
        } else {
            alerts += 1;
            "ALERT"
        };
        println!("{} {word}", i + 1);
    }
    println!("{alerts}");
}
