use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut ways = vec![0u128; v[1] + 1];
    ways[0] = 1;
    for &c in &v[2..] {
        for s in c..=v[1] {
            ways[s] += ways[s - c];
        }
    }
    println!("{}", ways[v[1]]);
}
