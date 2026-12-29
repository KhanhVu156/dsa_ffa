use std::io;

trait Shape {
    fn name(&self) -> &str;
    fn twice_area(&self) -> u64;
}

struct Rect(u64, u64);
struct Square(u64);
struct Triangle(u64, u64);

impl Shape for Rect {
    fn name(&self) -> &str {
        "rect"
    }
    fn twice_area(&self) -> u64 {
        2 * self.0 * self.1
    }
}

impl Shape for Square {
    fn name(&self) -> &str {
        "square"
    }
    fn twice_area(&self) -> u64 {
        2 * self.0 * self.0
    }
}

impl Shape for Triangle {
    fn name(&self) -> &str {
        "tri"
    }
    fn twice_area(&self) -> u64 {
        self.0 * self.1
    }
}

fn parse(line: &str) -> Box<dyn Shape> {
    let mut it = line.split_whitespace();
    let kind = it.next().unwrap();
    let v: Vec<u64> = it.map(|x| x.parse().unwrap()).collect();
    match kind {
        "rect" => Box::new(Rect(v[0], v[1])),
        "square" => Box::new(Square(v[0])),
        _ => Box::new(Triangle(v[0], v[1])),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let shapes: Vec<Box<dyn Shape>> = input.lines().skip(1).map(parse).collect();
    let total: u64 = shapes.iter().map(|s| s.twice_area()).sum();
    let largest = shapes.iter().rev().max_by_key(|s| s.twice_area()).unwrap();
    println!("{total} {}", largest.name());
}
