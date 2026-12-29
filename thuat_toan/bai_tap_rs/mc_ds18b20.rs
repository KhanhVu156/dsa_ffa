use std::io;

fn crc8(data: &[u8]) -> u8 {
    data.iter().fold(0, |crc, x| (0..8).fold(crc ^ x, |c, _| if c & 1 == 1 { c >> 1 ^ 0x8C } else { c >> 1 }))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let b: Vec<u8> = input.split_whitespace().map(|x| u8::from_str_radix(x, 16).unwrap()).collect();
    if crc8(&b) != 0 {
        println!("CRC ERROR");
    } else {
        println!("{:.4}", f64::from(i16::from_le_bytes([b[0], b[1]])) / 16.0);
    }
}
