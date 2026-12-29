use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    // The stack holds the start of the current group, then the open brackets.
    let (mut stack, mut best) = (vec![0], 0);
    for (i, c) in (1..).zip(input.trim().chars()) {
        if c == '(' {
            stack.push(i);
            continue;
        }
        stack.pop();
        match stack.last() {
            Some(start) => best = best.max(i - start),
            None => stack.push(i),
        }
    }
    println!("{best}");
}
