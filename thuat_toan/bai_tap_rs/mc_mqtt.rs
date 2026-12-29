use std::io;

fn encode(mut x: u32) -> Vec<u8> {
    let mut out = Vec::new();
    loop {
        let low = (x & 127) as u8;
        x >>= 7;
        if x == 0 {
            out.push(low);
            return out;
        }
        out.push(low | 128);
    }
}

fn decode(bytes: &[u8]) -> Option<u32> {
    let mut x = 0;
    for (i, &b) in bytes.iter().take(4).enumerate() {
        x |= u32::from(b & 127) << (7 * i);
        if b < 128 {
            return Some(x);
        }
    }
    None
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1) {
        let mut it = line.split_whitespace();
        if it.next() == Some("ENC") {
            let hex: Vec<String> =
                encode(it.next().unwrap().parse().unwrap()).iter().map(|b| format!("{b:02X}")).collect();
            println!("{}", hex.join(" "));
        } else {
            let bytes: Vec<u8> = it.map(|x| u8::from_str_radix(x, 16).unwrap()).collect();
            match decode(&bytes) {
                Some(x) => println!("{x}"),
                None => println!("ERROR"),
            }
        }
    }
}
