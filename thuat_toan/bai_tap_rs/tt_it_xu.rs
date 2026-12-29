use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut best: Vec<Option<u32>> = vec![Some(0)];
    for s in 1..=v[1] {
        let ways = v[2..].iter().filter(|c| **c <= s).filter_map(|c| best[s - c]);
        best.push(ways.min().map(|n| n + 1));
    }
    println!("{}", best[v[1]].map_or(-1, i64::from));
}
