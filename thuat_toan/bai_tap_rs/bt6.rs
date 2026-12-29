use std::io;
use std::mem::swap;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut a, mut b, mut c) = (v[0], v[1], v[2]);
    if a > b {
        swap(&mut a, &mut b);
    }
    if b > c {
        swap(&mut b, &mut c);
    }
    if a > b {
        swap(&mut a, &mut b);
    }
    println!("{a} {b} {c}");
}
