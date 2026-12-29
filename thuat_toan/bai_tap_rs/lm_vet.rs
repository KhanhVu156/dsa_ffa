use std::cmp::Reverse;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let spans: Vec<(&str, &str, i32, i32)> = input
        .lines()
        .skip(1)
        .map(|l| l.split_whitespace().collect::<Vec<_>>())
        .filter(|w| w.len() == 4)
        .map(|w| (w[0], w[1], w[2].parse().unwrap(), w[3].parse().unwrap()))
        .collect();
    let mut rows = vec![];
    for &(name, _, a, b) in &spans {
        let mut children: Vec<(i32, i32)> =
            spans.iter().filter(|s| s.1 == name).map(|s| (s.2, s.3)).collect();
        children.sort();
        let (mut own, mut reach) = (b - a, a);
        for (x, y) in children {
            own -= (y - x.max(reach)).max(0);
            reach = reach.max(y);
        }
        rows.push((Reverse(own), name, b - a));
    }
    rows.sort();
    for (Reverse(own), name, length) in rows {
        println!("{name} {length} {own}");
    }
}
