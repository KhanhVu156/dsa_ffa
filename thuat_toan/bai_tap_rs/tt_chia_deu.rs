use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let total: usize = v[1..].iter().sum();
    let mut reachable = vec![false; total + 1];
    reachable[0] = true;
    for &x in &v[1..] {
        for s in (x..=total).rev() {
            reachable[s] |= reachable[s - x];
        }
    }
    println!("{}", (0..=total).filter(|&s| reachable[s]).map(|s| total.abs_diff(2 * s)).min().unwrap());
}
