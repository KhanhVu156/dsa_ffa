use std::io;

fn longer<'a>(a: &'a str, b: &'a str) -> &'a str {
    if b.len() > a.len() { b } else { a }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut best = "";
    for line in input.lines().skip(1) {
        if let Some((a, b)) = line.split_once(' ') {
            let w = longer(a, b.trim());
            println!("{w}");
            best = longer(best, w);
        }
    }
    println!("{best}");
}
