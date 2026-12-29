use std::cmp::Ordering;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut low, mut high) = (1, v[0]);
    loop {
        let guess = (low + high) / 2;
        print!("{guess} ");
        match guess.cmp(&v[1]) {
            Ordering::Less => low = guess + 1,
            Ordering::Greater => high = guess - 1,
            Ordering::Equal => break,
        }
    }
    println!();
}
