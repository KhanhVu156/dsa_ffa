use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut tails: Vec<i64> = Vec::new();
    for &x in &v[1..] {
        let i = tails.partition_point(|t| *t < x);
        if i == tails.len() {
            tails.push(x);
        } else {
            tails[i] = x;
        }
    }
    println!("{}", tails.len());
}
