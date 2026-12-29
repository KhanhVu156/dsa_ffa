use std::collections::HashMap;
use std::io;

#[derive(Default)]
struct Stock {
    items: HashMap<String, u64>,
}

impl Stock {
    // Choose &self or &mut self for each method.
    fn add(&mut self, name: &str, count: u64) {
        todo!()
    }

    // Err holds how many are missing.
    fn take(&mut self, name: &str, count: u64) -> Result<(), u64> {
        todo!()
    }

    fn total(&self) -> u64 {
        todo!()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut stock = Stock::default();
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        let count: u64 = p[2].parse().unwrap();
        // Call add or take, print SHORT when take fails.
    }
    println!("{}", stock.total());
}
