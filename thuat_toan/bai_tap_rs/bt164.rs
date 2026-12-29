use std::io;
use std::ops::{Add, Div, Mul, Sub};

#[derive(Clone, Copy)]

struct Complex {
    re: f64,
    im: f64,
}

impl Add for Complex {
    type Output = Self;
    fn add(self, o: Self) -> Self {
        Complex { re: self.re + o.re, im: self.im + o.im }
    }
}

impl Sub for Complex {
    type Output = Self;
    fn sub(self, o: Self) -> Self {
        Complex { re: self.re - o.re, im: self.im - o.im }
    }
}

impl Mul for Complex {
    type Output = Self;
    fn mul(self, o: Self) -> Self {
        Complex { re: self.re * o.re - self.im * o.im, im: self.re * o.im + self.im * o.re }
    }
}

impl Div for Complex {
    type Output = Self;
    fn div(self, o: Self) -> Self {
        let m = o.re * o.re + o.im * o.im;
        Complex { re: (self.re * o.re + self.im * o.im) / m, im: (self.im * o.re - self.re * o.im) / m }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (a, b) = (Complex { re: v[0], im: v[1] }, Complex { re: v[2], im: v[3] });
    for z in [a + b, a - b, a * b, a / b] {
        println!("{:.4} {:.4}", z.re, z.im);
    }
}
