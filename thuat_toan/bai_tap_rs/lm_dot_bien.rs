use std::io;

fn show(label: &str, items: Vec<String>) {
    println!("{label} {}", if items.is_empty() { "-".to_string() } else { items.join(" ") });
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let m: usize = lines.next().unwrap().split_whitespace().nth(1).unwrap().parse().unwrap();
    let tests: Vec<(&str, u128)> = lines
        .map(|l| l.split_once(' ').unwrap())
        .map(|(name, row)| (name, row.bytes().enumerate().map(|(j, c)| u128::from(c == b'1') << j).sum()))
        .collect();
    let union =
        |skip: usize| tests.iter().enumerate().filter(|(i, _)| *i != skip).fold(0, |acc, (_, t)| acc | t.1);
    let all = union(usize::MAX);
    println!("{}/{m}", all.count_ones());
    show("SURVIVED", (0..m).filter(|j| all >> j & 1 == 0).map(|j| j.to_string()).collect());
    show(
        "REDUNDANT",
        (0..tests.len()).filter(|&i| union(i) == all).map(|i| tests[i].0.to_string()).collect(),
    );
}
