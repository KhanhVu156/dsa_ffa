use std::io;

struct Additive {
    a: u64,
    b: u64,
}

impl Iterator for Additive {
    type Item = u64;

    fn next(&mut self) -> Option<u64> {
        todo!()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let numbers = Additive { a: v[0], b: v[1] };
    println!("{}", numbers.take(5).count());
}
