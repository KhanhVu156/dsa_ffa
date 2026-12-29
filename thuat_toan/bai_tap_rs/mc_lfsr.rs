use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (start, bits) = input.split_once('\n').unwrap();
    let mut x = u16::from_str_radix(start.trim(), 16).unwrap();
    let mut errors = 0;
    for b in bits.trim().bytes() {
        errors += u32::from(u16::from(b - b'0') != x & 1);
        let new = (x ^ x >> 2 ^ x >> 3 ^ x >> 5) & 1;
        x = x >> 1 | new << 15;
    }
    println!("{errors} {x:04X}");
}
