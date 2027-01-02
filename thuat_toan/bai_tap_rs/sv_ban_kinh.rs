use std::collections::*;
use std::io::*;

fn show(set: &BTreeSet<&str>) -> String {
    if set.is_empty() { "none".into() } else { set.iter().copied().collect::<Vec<_>>().join(" ") }
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut rows: Vec<Vec<&str>> = text.lines().skip(1).map(|l| l.split_whitespace().collect()).collect();
    let mut machines: BTreeSet<&str> = rows.pop().unwrap().into_iter().collect();
    let mut rounds = 0;
    let secrets = loop {
        let pick = |kind: &str, from: &BTreeSet<&str>| -> BTreeSet<&str> {
            rows.iter().filter(|r| r[0] == kind && from.contains(r[1])).map(|r| r[2]).collect()
        };
        let secrets = pick("stores", &machines);
        let size = machines.len();
        machines.extend(pick("opens", &secrets));
        if machines.len() == size {
            break secrets;
        }
        rounds += 1;
    };
    println!("ROTATE {}\nREBUILD {}\nROUNDS {rounds}", show(&secrets), show(&machines));
}
