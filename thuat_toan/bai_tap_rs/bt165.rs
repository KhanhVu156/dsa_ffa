use std::fmt;
use std::io;

fn gcd(a: i64, b: i64) -> i64 {
    if b == 0 { a.abs() } else { gcd(b, a % b) }
}

struct Fraction {
    top: i64,
    bottom: i64,
}

impl Fraction {
    fn new(top: i64, bottom: i64) -> Self {
        let g = gcd(top, bottom) * bottom.signum();
        Fraction { top: top / g, bottom: bottom / g }
    }
}

impl fmt::Display for Fraction {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        if self.bottom == 1 { write!(f, "{}", self.top) } else { write!(f, "{}/{}", self.top, self.bottom) }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (a, b, c, d) = (v[0], v[1], v[2], v[3]);
    for (top, bottom) in [(a * d + c * b, b * d), (a * d - c * b, b * d), (a * c, b * d), (a * d, b * c)] {
        println!("{}", Fraction::new(top, bottom));
    }
}
