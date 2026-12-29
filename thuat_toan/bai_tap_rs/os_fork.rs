use std::io;

const M: u64 = 1_000_000_007;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut processes, mut printed) = (1, 0);
    for c in input.lines().nth(1).unwrap().trim().chars() {
        if c == 'F' {
            processes = processes * 2 % M;
        } else {
            printed = (printed + processes) % M;
        }
    }
    println!("{printed}");
}
