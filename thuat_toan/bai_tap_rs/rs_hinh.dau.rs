use std::io;

trait Shape {
    fn name(&self) -> &str;
    fn twice_area(&self) -> u64;
}

struct Rect(u64, u64);

impl Shape for Rect {
    fn name(&self) -> &str {
        "rect"
    }
    fn twice_area(&self) -> u64 {
        2 * self.0 * self.1
    }
}

// Add Square and Triangle here.

fn parse(line: &str) -> Box<dyn Shape> {
    let mut it = line.split_whitespace();
    let kind = it.next().unwrap();
    let v: Vec<u64> = it.map(|x| x.parse().unwrap()).collect();
    match kind {
        "rect" => Box::new(Rect(v[0], v[1])),
        _ => todo!(),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let shapes: Vec<Box<dyn Shape>> = input.lines().skip(1).map(parse).collect();
    let total: u64 = shapes.iter().map(|s| s.twice_area()).sum();
    println!("{total}");
}
