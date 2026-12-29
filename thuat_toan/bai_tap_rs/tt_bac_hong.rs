use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut ways = vec![0u128; v[0] + 1];
    ways[0] = 1;
    for i in 1..=v[0] {
        if !v[2..].contains(&i) {
            ways[i] = ways[i - 1] + if i > 1 { ways[i - 2] } else { 0 };
        }
    }
    println!("{}", ways[v[0]]);
}
