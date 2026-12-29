use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut sum = 0;
    let mut bad = 0;
    for line in input.lines().skip(1) {
        match line.trim().parse::<i64>() {
            Ok(x) => sum += x,
            Err(_) => bad += 1,
        }
    }
    println!("{sum} {bad}");
}
