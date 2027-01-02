use std::collections::HashSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rows: Vec<Vec<&str>> =
        input.lines().filter(|l| !l.is_empty()).map(|l| l.split_whitespace().collect()).collect();
    let n: usize = rows[0][0].parse().unwrap();
    let (rules, packets) = rows[1..].split_at(n);
    let mut known = HashSet::new();
    for p in packets {
        let (direction, proto, src, dst) = (p[0], p[1], p[2], p[3]);
        if known.contains(&(proto, src, dst)) || known.contains(&(proto, dst, src)) {
            println!("ESTABLISHED");
            continue;
        }
        let port = dst.split_once(':').unwrap().1;
        let rule = rules.iter().find(|r| r[1] == direction && r[2] == proto && (r[3] == "*" || r[3] == port));
        if rule.is_some_and(|r| r[0] == "accept") {
            known.insert((proto, src, dst));
            println!("NEW");
        } else {
            println!("DROP");
        }
    }
}
