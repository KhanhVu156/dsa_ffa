use std::collections::HashMap;
use std::io;

#[derive(Default)]
struct Stock {
    items: HashMap<String, u64>,
}

impl Stock {
    fn add(&mut self, name: &str, count: u64) {
        *self.items.entry(name.to_string()).or_default() += count;
    }

    // Err holds how many are missing.
    fn take(&mut self, name: &str, count: u64) -> Result<(), u64> {
        let have = self.items.get(name).copied().unwrap_or(0);
        if have < count {
            return Err(count - have);
        }
        self.items.insert(name.to_string(), have - count);
        Ok(())
    }

    fn total(&self) -> u64 {
        self.items.values().sum()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut stock = Stock::default();
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        let count = p[2].parse().unwrap();
        if p[0] == "IN" {
            stock.add(p[1], count);
        } else if let Err(missing) = stock.take(p[1], count) {
            println!("SHORT {missing}");
        }
    }
    println!("{}", stock.total());
}
