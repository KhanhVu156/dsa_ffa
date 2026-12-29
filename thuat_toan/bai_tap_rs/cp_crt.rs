use std::io;

// Inverse of a modulo m with the extended Euclidean algorithm.
fn inverse(a: i128, m: i128) -> i128 {
    let (mut r0, mut r1, mut s0, mut s1) = (a % m, m, 1, 0);
    while r1 != 0 {
        let q = r0 / r1;
        (r0, r1) = (r1, r0 - q * r1);
        (s0, s1) = (s1, s0 - q * s1);
    }
    s0.rem_euclid(m)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i128> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let (mut x, mut product) = (0, 1);
    for p in v.chunks_exact(2) {
        let (m, a) = (p[0], p[1]);
        x += product * ((a - x) * inverse(product, m)).rem_euclid(m);
        product *= m;
    }
    println!("{x}");
}
