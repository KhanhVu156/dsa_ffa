use std::io;

// Counts in thousandths of a token, so no floating point is needed.
struct Bucket {
    full: u64,
    per_ms: u64,
    level: u64,
    last: u64,
}

impl Bucket {
    fn allow(&mut self, now: u64) -> bool {
        self.level = self.full.min(self.level + (now - self.last) * self.per_ms);
        self.last = now;
        let ok = self.level >= 1000;
        if ok {
            self.level -= 1000;
        }
        ok
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let full = v[0] * 1000;
    let mut bucket = Bucket { full, per_ms: v[1], level: full, last: 0 };
    let out: String = v[3..].iter().map(|&t| if bucket.allow(t) { '1' } else { '0' }).collect();
    println!("{out}");
}
