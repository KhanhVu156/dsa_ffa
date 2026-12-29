use std::io;

struct Fenwick(Vec<i64>);

impl Fenwick {
    fn add(&mut self, mut i: usize, x: i64) {
        while i < self.0.len() {
            self.0[i] += x;
            i += i & i.wrapping_neg();
        }
    }

    fn sum(&self, mut i: usize) -> i64 {
        let mut s = 0;
        while i > 0 {
            s += self.0[i];
            i &= i - 1;
        }
        s
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    it.next();
    let mut tree = Fenwick(vec![0; n + 1]);
    for i in 1..=n {
        tree.add(i, it.next().unwrap().parse().unwrap());
    }
    while let (Some(op), Some(a), Some(b)) = (it.next(), it.next(), it.next()) {
        let (a, b): (usize, i64) = (a.parse().unwrap(), b.parse().unwrap());
        if op == "C" {
            tree.add(a, b);
        } else {
            println!("{}", tree.sum(b as usize) - tree.sum(a - 1));
        }
    }
}
