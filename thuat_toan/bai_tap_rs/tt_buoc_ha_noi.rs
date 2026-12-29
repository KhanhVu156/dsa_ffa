use std::cmp::Ordering;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut n, mut k) = (v[0], v[1]);
    let (mut from, mut to, mut via) = ('A', 'C', 'B');
    loop {
        let middle = 1 << (n - 1);
        match k.cmp(&middle) {
            Ordering::Equal => return println!("{n} {from} {to}"),
            Ordering::Less => (to, via) = (via, to),
            Ordering::Greater => {
                k -= middle;
                (from, via) = (via, from);
            }
        }
        n -= 1;
    }
}
