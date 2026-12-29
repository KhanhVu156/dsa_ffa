use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (values, pair) = v.split_at(v.len() - 2);
    let (low, high) = (pair[0].min(pair[1]), pair[0].max(pair[1]));
    // The common ancestor is the first inserted value between the two.
    println!("{}", values.iter().find(|x| (low..=high).contains(x)).unwrap());
}
