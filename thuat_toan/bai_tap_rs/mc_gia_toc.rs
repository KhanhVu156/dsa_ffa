use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let b: Vec<u8> = input.split_whitespace().map(|x| u8::from_str_radix(x, 16).unwrap()).collect();
    for pair in b.chunks_exact(2) {
        let x = i16::from_be_bytes([pair[0], pair[1]]);
        println!("{x} {}", i32::from(x) * 1000 / 16384);
    }
}
