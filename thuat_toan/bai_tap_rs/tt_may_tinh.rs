use std::io;
use std::iter::Peekable;
use std::str::Bytes;

type Input<'a> = Peekable<Bytes<'a>>;
// sum = product { (+|-) product }
fn sum(s: &mut Input) -> i64 {
    let mut x = product(s);
    while let Some(op) = s.next_if(|c| matches!(c, b'+' | b'-')) {
        let y = product(s);
        x = if op == b'+' { x + y } else { x - y };
    }
    x
}
// product = atom { * atom }
fn product(s: &mut Input) -> i64 {
    let mut x = atom(s);
    while s.next_if_eq(&b'*').is_some() {
        x *= atom(s);
    }
    x
}
// atom = number | ( sum )
fn atom(s: &mut Input) -> i64 {
    if s.next_if_eq(&b'(').is_some() {
        let x = sum(s);
        s.next();
        return x;
    }
    let mut x = 0;
    while let Some(c) = s.next_if(u8::is_ascii_digit) {
        x = x * 10 + i64::from(c - b'0');
    }
    x
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    println!("{}", sum(&mut input.trim().bytes().peekable()));
}
