use std::io;

// None for every malformed name; get() never reads outside the packet.
fn name(packet: &[u8], mut at: usize) -> Option<String> {
    let mut labels = Vec::new();
    let mut jumped = Vec::new();
    loop {
        match *packet.get(at)? {
            0 => return Some(labels.join(".")),
            n @ 0xC0.. => {
                let to = usize::from(n & 0x3F) << 8 | usize::from(*packet.get(at + 1)?);
                if to >= at || jumped.contains(&at) {
                    return None;
                }
                jumped.push(at);
                at = to;
            }
            64.. => return None,
            n => {
                let end = at + 1 + usize::from(n);
                labels.push(str::from_utf8(packet.get(at + 1..end)?).ok()?);
                at = end;
            }
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (at, hex) = input.split_once('\n').unwrap();
    let hex = hex.trim();
    let packet: Vec<u8> =
        (0..hex.len() / 2).map(|i| u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).unwrap()).collect();
    println!("{}", name(&packet, at.trim().parse().unwrap()).unwrap_or("INVALID".into()));
}
