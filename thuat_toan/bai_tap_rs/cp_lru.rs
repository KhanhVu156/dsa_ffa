use std::collections::{BTreeMap, HashMap};
use std::io;

// The key with the smallest time stamp is the least recently used one.
struct Lru {
    size: usize,
    now: u64,
    items: HashMap<u64, (u64, u64)>, // key -> (value, last used)
    order: BTreeMap<u64, u64>,       // last used -> key
}

impl Lru {
    fn touch(&mut self, key: u64, value: u64) {
        self.now += 1;
        if let Some((_, old)) = self.items.insert(key, (value, self.now)) {
            self.order.remove(&old);
        }
        self.order.insert(self.now, key);
    }

    fn get(&mut self, key: u64) -> Option<u64> {
        let (value, _) = *self.items.get(&key)?;
        self.touch(key, value);
        Some(value)
    }

    fn put(&mut self, key: u64, value: u64) {
        self.touch(key, value);
        if self.items.len() > self.size {
            if let Some((_, old)) = self.order.pop_first() {
                self.items.remove(&old);
            }
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let size = lines.next().unwrap().split_whitespace().next().unwrap().parse().unwrap();
    let mut cache = Lru { size, now: 0, items: HashMap::new(), order: BTreeMap::new() };
    for line in lines {
        let v: Vec<u64> = line.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
        if line.starts_with("GET") {
            match cache.get(v[0]) {
                Some(x) => println!("{x}"),
                None => println!("-1"),
            }
        } else {
            cache.put(v[0], v[1]);
        }
    }
}
