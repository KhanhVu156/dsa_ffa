use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut stack: Vec<(i64, i64)> = Vec::new(); // (value, smallest so far)
    for line in input.lines().skip(1) {
        match line.split_once(' ') {
            Some((_, x)) => {
                let x = x.trim().parse().unwrap();
                stack.push((x, stack.last().map_or(x, |top| top.1.min(x))));
            }
            None if line == "POP" => {
                stack.pop();
            }
            None => match stack.last() {
                Some((_, low)) => println!("{low}"),
                None => println!("RONG"),
            },
        }
    }
}
