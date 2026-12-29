use std::io;

fn decode(mut b: &[u8]) -> Option<Vec<u8>> {
    if b.contains(&0) {
        return None;
    }
    let mut out = Vec::new();
    while let [code, rest @ ..] = b {
        let (block, tail) = rest.split_at_checked(usize::from(*code) - 1)?;
        out.extend(block);
        if *code < 255 && !tail.is_empty() {
            out.push(0);
        }
        b = tail;
    }
    Some(out)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let b: Vec<u8> = input.split_whitespace().map(|x| u8::from_str_radix(x, 16).unwrap()).collect();
    match decode(&b) {
        None => println!("ERROR"),
        Some(data) if data.is_empty() => println!("-"),
        Some(data) => {
            let hex: Vec<String> = data.iter().map(|x| format!("{x:02X}")).collect();
            println!("{}", hex.join(" "));
        }
    }
}
