use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut best, mut start, mut run) = (0, None, 0);
    for (i, c) in input.trim().bytes().enumerate() {
        run = if c == b'0' { run + 1 } else { 0 };
        if run > best {
            best = run;
            start = Some(i + 1 - run);
        }
    }
    match start {
        Some(i) => println!("{best} {i}"),
        None => println!("0 -1"),
    }
}
