use std::io;

fn crc16(data: &[u8]) -> u16 {
    let mut crc = 0xFFFF;
    for &x in data {
        crc ^= u16::from(x);
        for _ in 0..8 {
            crc = if crc & 1 == 1 { crc >> 1 ^ 0xA001 } else { crc >> 1 };
        }
    }
    crc
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let b: Vec<u8> = input.split_whitespace().map(|x| u8::from_str_radix(x, 16).unwrap()).collect();
    let (data, sent) = b.split_at(b.len() - 2);
    let right = crc16(data).to_le_bytes();
    if sent == right {
        println!("{} {}", b[0], b[1]);
    } else {
        println!("BAD {:02X} {:02X}", right[0], right[1]);
    }
}
