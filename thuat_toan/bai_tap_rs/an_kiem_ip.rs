use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let hex = input.trim();
    let words: Vec<u32> = (0..10).map(|i| u32::from_str_radix(&hex[4 * i..4 * i + 4], 16).unwrap()).collect();
    let mut sum: u32 = words.iter().sum::<u32>() - words[5]; // word 5 is the checksum itself
    while sum > 0xFFFF {
        sum = (sum & 0xFFFF) + (sum >> 16);
    }
    let right = !sum & 0xFFFF;
    if right == words[5] {
        println!("OK");
    } else {
        println!("BAD {right:04x}");
    }
}
