use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|s| s.bytes().rev().map(|c| c - b'0'));
    let (mut a, mut b) = (it.next().unwrap(), it.next().unwrap());
    let (mut out, mut carry) = (Vec::new(), 0);
    loop {
        let (x, y) = (a.next(), b.next());
        if x.is_none() && y.is_none() && carry == 0 {
            break;
        }
        let sum = x.unwrap_or(0) + y.unwrap_or(0) + carry;
        out.push(char::from(b'0' + sum % 2));
        carry = sum / 2;
    }
    println!("{}", out.iter().rev().collect::<String>());
}
