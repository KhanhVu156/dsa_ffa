use std::io;

struct Additive {
    a: u64,
    b: u64,
}

impl Iterator for Additive {
    type Item = u64;

    fn next(&mut self) -> Option<u64> {
        let x = self.a;
        (self.a, self.b) = (self.b, self.a + self.b);
        Some(x)
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let small = || Additive { a: v[0], b: v[1] }.take_while(|x| *x <= v[2]);
    let even: u64 = small().filter(|x| x % 2 == 0).sum();
    println!("{even} {}", small().count());
}
