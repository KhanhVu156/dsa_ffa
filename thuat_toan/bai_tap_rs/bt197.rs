use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let d = v[0];
    println!("{} {} {}", d | 1 << v[1], d & !(1 << v[2]), d ^ 1 << v[3]);
}
