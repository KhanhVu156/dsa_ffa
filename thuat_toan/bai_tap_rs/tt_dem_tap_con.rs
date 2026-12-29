use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut ways = vec![0u64; v[1] + 1];
    ways[0] = 1;
    for &x in &v[2..] {
        for s in (x..=v[1]).rev() {
            ways[s] += ways[s - x];
        }
    }
    println!("{}", ways[v[1]]);
}
