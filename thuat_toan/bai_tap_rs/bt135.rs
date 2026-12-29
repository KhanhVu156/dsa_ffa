use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.split('\n').collect();
    println!("{}", lines[0].replace(lines[1], lines[2]));
}
