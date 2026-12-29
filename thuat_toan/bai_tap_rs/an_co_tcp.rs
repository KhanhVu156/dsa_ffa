use std::io;

const FIN: u8 = 1;
const SYN: u8 = 2;
const RST: u8 = 4;
const ACK: u8 = 16;
const NAMES: [(u8, &str); 6] =
    [(FIN, "FIN"), (SYN, "SYN"), (RST, "RST"), (8, "PSH"), (ACK, "ACK"), (32, "URG")];

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for word in input.split_whitespace() {
        let x = u8::from_str_radix(word, 16).unwrap();
        let has = |flags: u8| x & flags == flags;
        let set: Vec<&str> = NAMES.iter().filter(|(bit, _)| has(*bit)).map(|(_, name)| *name).collect();
        let odd = set.is_empty() || has(SYN | FIN) || has(SYN | RST) || has(FIN) && !has(ACK);
        let text = if set.is_empty() { "-".into() } else { set.join(" ") };
        println!("{text}{}", if odd { " ODD" } else { "" });
    }
}
