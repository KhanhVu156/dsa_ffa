use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let hex = &input.trim()[1..];
    let b: Vec<u8> =
        (0..hex.len() / 2).map(|i| u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).unwrap()).collect();
    let (sum, data) = b.split_last().unwrap();
    let right = data.iter().fold(0u8, |s, x| s.wrapping_add(*x)).wrapping_neg();
    if *sum == right {
        println!("{} {} {}", b[0], u16::from_be_bytes([b[1], b[2]]), b[3]);
    } else {
        println!("BAD {right:02X}");
    }
}
