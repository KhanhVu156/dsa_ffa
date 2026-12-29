use std::io;

struct Debouncer {
    limit: u32,
    count: u32,
    state: bool,
}

impl Debouncer {
    // Some(new state) at the sample where the state changes.
    fn sample(&mut self, level: bool) -> Option<bool> {
        self.count = if level == self.state { 0 } else { self.count + 1 };
        if self.count < self.limit {
            return None;
        }
        self.count = 0;
        self.state = level;
        Some(level)
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (limit, samples) = input.split_once('\n').unwrap();
    let mut button = Debouncer { limit: limit.trim().parse().unwrap(), count: 0, state: false };
    let mut quiet = true;
    for (ms, x) in samples.trim().bytes().enumerate() {
        if let Some(level) = button.sample(x == b'1') {
            println!("{ms} {}", level as u8);
            quiet = false;
        }
    }
    if quiet {
        println!("NONE");
    }
}
