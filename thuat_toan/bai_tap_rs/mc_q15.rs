use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        let (a, b): (i32, i32) = (p[1].parse().unwrap(), p[2].parse().unwrap());
        let x = if p[0] == "ADD" { a + b } else { (a * b + (1 << 14)) >> 15 };
        let y = x.clamp(i16::MIN.into(), i16::MAX.into());
        println!("{y}{}", if x == y { "" } else { " SAT" });
    }
}
