use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.split('\n').collect();
    let (left, right) = lines[0].split_at(lines[2].trim().parse().unwrap());
    println!("{left}{}{right}", lines[1]);
}
