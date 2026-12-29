use std::io;

fn decode(gaps: &[u32]) -> Option<(u8, u8)> {
    let mut x = 0u32;
    for (i, t) in gaps.iter().enumerate() {
        if t.abs_diff(1687) <= 200 {
            x |= 1 << i;
        } else if t.abs_diff(562) > 200 {
            return None;
        }
    }
    let [address, not_address, command, not_command] = x.to_le_bytes();
    (address == !not_address && command == !not_command).then_some((address, command))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let gaps: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    match decode(&gaps) {
        Some((address, command)) => println!("{address:02X} {command:02X}"),
        None => println!("ERROR"),
    }
}
