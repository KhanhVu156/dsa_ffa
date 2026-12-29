use std::io;

fn encode(x: u32) -> Vec<u8> {
    let low = |shift: u32| 0x80 | (x >> shift & 0x3F) as u8;
    match x {
        0..0x80 => vec![x as u8],
        0x80..0x800 => vec![0xC0 | (x >> 6) as u8, low(0)],
        0x800..0x10000 => vec![0xE0 | (x >> 12) as u8, low(6), low(0)],
        _ => vec![0xF0 | (x >> 18) as u8, low(12), low(6), low(0)],
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for word in input.split_whitespace() {
        let x = u32::from_str_radix(word, 16).unwrap();
        let hex: Vec<String> = encode(x).iter().map(|b| format!("{b:02X}")).collect();
        println!("{}", hex.join(" "));
    }
}
