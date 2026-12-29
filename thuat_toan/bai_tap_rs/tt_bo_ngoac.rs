use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut open, mut extra) = (0, 0);
    for c in input.trim().chars() {
        match c {
            '(' => open += 1,
            _ if open > 0 => open -= 1,
            _ => extra += 1,
        }
    }
    println!("{}", open + extra);
}
