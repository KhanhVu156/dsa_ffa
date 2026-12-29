use std::io;

fn pow_mod(base: u64, mut e: u64, m: u64) -> u64 {
    let m = u128::from(m);
    let (mut b, mut r) = (u128::from(base) % m, 1 % m);
    while e > 0 {
        if e & 1 == 1 {
            r = r * b % m;
        }
        b = b * b % m;
        e >>= 1;
    }
    r as u64
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (p, g, a, other) = (v[0], v[1], v[2], v[3]);
    let mine = pow_mod(g, a, p);
    if 1 < other && other < p - 1 {
        println!("{mine} {}", pow_mod(other, a, p));
    } else {
        println!("{mine} REJECT");
    }
}
