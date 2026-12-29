use std::cmp::Reverse;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut people: Vec<(Reverse<i64>, &str)> = input
        .lines()
        .skip(1)
        .filter_map(|l| l.split_once(' '))
        .map(|(name, score)| (Reverse(score.trim().parse().unwrap()), name))
        .collect();
    people.sort_unstable();
    let mut rank = 0;
    for (i, (score, name)) in people.iter().enumerate() {
        if i == 0 || people[i - 1].0 != *score {
            rank = i + 1;
        }
        println!("{rank} {name}");
    }
}
