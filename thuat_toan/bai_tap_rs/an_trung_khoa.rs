use std::io;

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.lines().collect();
    let (a, b) = (unhex(lines[0]), unhex(lines[1]));
    // The key cancels out: a ^ b is the XOR of both plain texts.
    let out: String =
        a.iter().zip(&b).zip(lines[2].bytes()).map(|((x, y), z)| char::from(x ^ y ^ z)).collect();
    println!("{out}");
}
