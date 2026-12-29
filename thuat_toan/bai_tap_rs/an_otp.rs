use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (hex, d) = input.split_once('\n').unwrap();
    let mac: Vec<u8> = (0..20).map(|i| u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).unwrap()).collect();
    let digits: usize = d.trim().parse().unwrap();
    let at = usize::from(mac[19] & 0x0F);
    let x = u32::from_be_bytes(mac[at..at + 4].try_into().unwrap()) & 0x7FFF_FFFF;
    println!("{:0digits$}", x % 10u32.pow(digits as u32));
}
